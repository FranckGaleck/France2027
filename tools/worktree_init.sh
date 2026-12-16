#!/usr/bin/env bash
# Prépare un worktree git en réutilisant ce que le dépôt principal a déjà construit.
# Idempotent, sans réseau quand les caches suffisent, n'écrit jamais dans le dépôt principal.
# Variables : WORKTREE_PRINCIPAL (défaut : premier worktree de `git worktree list`),
#             WORKTREE_CARGO=copie|rien (défaut copie), WORKTREE_FORCE=1 (tout refaire).
set -euo pipefail

export PATH="$HOME/.cargo/bin:$HOME/.local/bin:$PATH"
cd "$(dirname "$0")/.."
ICI="$(pwd -P)"
PRINCIPAL="${WORKTREE_PRINCIPAL:-$(git worktree list --porcelain | sed -n '1s/^worktree //p')}"
FORCE="${WORKTREE_FORCE:-}"
CARGO_MODE="${WORKTREE_CARGO:-copie}"
UV="${UV:-uv}"

dit() { printf '  %-8s %s\n' "$1" "$2"; }

if [ "$ICI" = "$PRINCIPAL" ]; then
  echo "worktree-init : c'est le dépôt principal, rien à réutiliser." >&2
  exit 0
fi
[ -d "$PRINCIPAL" ] || { echo "dépôt principal introuvable : $PRINCIPAL" >&2; exit 1; }
echo "worktree-init : $ICI (réutilise $PRINCIPAL)"

# Empreinte du code qui produit le moteur compilé (WASM, module Python) : sources Rust, manifestes, params lus.
empreinte_moteur() {
  (cd "$1" && find engine -path engine/target -prune -o -type f \
      \( -name '*.rs' -o -name 'Cargo.toml' -o -name 'Cargo.lock' -o -name 'rust-toolchain.toml' -o -name 'pyproject.toml' \) \
      -print | LC_ALL=C sort | xargs sha1sum | sha1sum | cut -d' ' -f1)
}
# Sources du moteur plus récentes qu'un artefact du principal (artefact périmé : ne pas le réutiliser).
sources_plus_recentes() {
  find "$1/engine" -path "$1/engine/target" -prune -o -type f \( -name '*.rs' -o -name 'Cargo.toml' -o -name 'Cargo.lock' \) \
    -newer "$2" -print -quit
}
EMP_ICI="$(empreinte_moteur "$ICI")"
EMP_PRINC="$(empreinte_moteur "$PRINCIPAL")"
MOTEUR_IDENTIQUE=0
[ "$EMP_ICI" = "$EMP_PRINC" ] && MOTEUR_IDENTIQUE=1

# 1. npm : node_modules copié en liens durs depuis le dépôt principal si package-lock.json est identique.
#    (Pas de lien symbolique : vite et vitest écrivent dans node_modules/.vite, et Node résout les chemins réels.)
#    Sinon npm ci avec cache partagé, hors ligne si possible.
if [ -f web/package.json ]; then
  if [ -z "$FORCE" ] && [ -d web/node_modules ] && cmp -s web/package-lock.json web/node_modules/.f27-lock; then
    dit npm "node_modules à jour (inchangé)"
  elif [ -d "$PRINCIPAL/web/node_modules" ] && cmp -s web/package-lock.json "$PRINCIPAL/web/package-lock.json"; then
    rm -rf web/node_modules
    cp -al "$PRINCIPAL/web/node_modules" web/node_modules
    rm -rf web/node_modules/.vite web/node_modules/.cache
    cp web/package-lock.json web/node_modules/.f27-lock
    dit npm "node_modules reliés (liens durs) depuis le dépôt principal, aucun réseau"
  else
    CACHE_NPM="${F27_NPM_CACHE:-$HOME/.npm}"
    (cd web && { npm ci --prefer-offline --no-audit --no-fund --cache "$CACHE_NPM" --offline 2>/dev/null \
                 || npm ci --prefer-offline --no-audit --no-fund --cache "$CACHE_NPM"; })
    cp web/package-lock.json web/node_modules/.f27-lock
    dit npm "npm ci avec cache partagé $CACHE_NPM"
  fi
fi

# 2. Python : uv sync depuis le cache uv (liens durs), hors ligne si possible.
if [ -z "$FORCE" ] && [ -x .venv/bin/python ] && cmp -s uv.lock .venv/.f27-uvlock; then
  dit python "environnement à jour (inchangé)"
else
  $UV sync --offline 2>/dev/null || $UV sync
  cp uv.lock .venv/.f27-uvlock
  rm -f .venv/.f27-moteur   # uv sync retire le module du moteur : à réinstaller
  dit python "uv sync (cache uv)"
fi

# 3. cargo : copie du target/ du dépôt principal (sans incremental), jamais de target partagé.
if [ -f engine/Cargo.toml ]; then
  if [ "$CARGO_MODE" = "copie" ] && [ ! -d engine/target/debug ] && [ -d "$PRINCIPAL/engine/target" ]; then
    mkdir -p engine/target
    for d in debug release wasm32-unknown-unknown; do
      [ -d "$PRINCIPAL/engine/target/$d" ] && cp -a "$PRINCIPAL/engine/target/$d" engine/target/
    done
    cp -a "$PRINCIPAL/engine/target/CACHEDIR.TAG" engine/target/ 2>/dev/null || true
    find engine/target -name incremental -type d -prune -exec rm -rf {} +
    dit cargo "target/ copié du dépôt principal (sans incremental) : seuls les crates du projet se recompilent"
  elif [ -d engine/target/debug ]; then
    dit cargo "target/ déjà présent (inchangé)"
  else
    dit cargo "pas de cache cargo réutilisable : compilation complète au premier usage"
  fi
fi

# 4. WASM : réutilisé si le moteur est identique à celui du principal, sinon reconstruit s'il est périmé.
PKG=web/src/moteur/pkg
if [ -f web/package.json ] && [ -f engine/Cargo.toml ]; then
  if [ -z "$FORCE" ] && [ -f "$PKG/.f27-empreinte" ] && [ "$(cat "$PKG/.f27-empreinte")" = "$EMP_ICI" ]; then
    dit wasm "pkg à jour (inchangé)"
  elif [ "$MOTEUR_IDENTIQUE" = 1 ] && [ -f "$PRINCIPAL/$PKG/moteur_bg.wasm" ] \
       && [ -z "$(sources_plus_recentes "$PRINCIPAL" "$PRINCIPAL/$PKG/moteur_bg.wasm")" ]; then
    rm -rf "$PKG"; mkdir -p "$(dirname "$PKG")"
    cp -a "$PRINCIPAL/$PKG" "$PKG"
    echo "$EMP_ICI" > "$PKG/.f27-empreinte"
    dit wasm "pkg copié du dépôt principal (moteur identique)"
  else
    make --no-print-directory wasm
    echo "$EMP_ICI" > "$PKG/.f27-empreinte"
    dit wasm "reconstruit (moteur différent du principal ou pkg absent)"
  fi
fi

# 5. Module Python du moteur : même logique.
SP=$(.venv/bin/python -c 'import sysconfig;print(sysconfig.get_paths()["purelib"])')
SPP=$(cd "$PRINCIPAL" && .venv/bin/python -c 'import sysconfig;print(sysconfig.get_paths()["purelib"])' 2>/dev/null || true)
if [ -f engine/Cargo.toml ]; then
  if [ -z "$FORCE" ] && [ -f .venv/.f27-moteur ] && [ "$(cat .venv/.f27-moteur)" = "$EMP_ICI" ] && [ -d "$SP/france2027_moteur" ]; then
    dit moteur "module Python à jour (inchangé)"
  elif [ "$MOTEUR_IDENTIQUE" = 1 ] && [ -n "$SPP" ] && [ -d "$SPP/france2027_moteur" ] \
       && [ -z "$(sources_plus_recentes "$PRINCIPAL" "$(ls "$SPP"/france2027_moteur/*.so | head -1)")" ]; then
    rm -rf "$SP"/france2027_moteur "$SP"/france2027_moteur-*.dist-info
    cp -a "$SPP"/france2027_moteur "$SP"/
    cp -a "$SPP"/france2027_moteur-*.dist-info "$SP"/ 2>/dev/null || true
    echo "$EMP_ICI" > .venv/.f27-moteur
    dit moteur "module Python copié du dépôt principal (moteur identique)"
  else
    make --no-print-directory py
    echo "$EMP_ICI" > .venv/.f27-moteur
    dit moteur "reconstruit (maturin develop)"
  fi
fi

# 6. Caches de données du pipeline (non versionnés) : copiés, sans réseau. Jamais écrasés.
for d in data/cache data/interim; do
  if [ -d "$PRINCIPAL/$d" ]; then
    mkdir -p "$d"
    if [ -z "$(ls -A "$d" 2>/dev/null)" ]; then
      cp -a "$PRINCIPAL/$d"/. "$d"/
      dit donnees "$d copié du dépôt principal ($(du -sh "$d" | cut -f1))"
    else
      dit donnees "$d déjà présent (inchangé)"
    fi
  fi
done
echo "worktree-init : terminé."
