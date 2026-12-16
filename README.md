# France2027

Jeu de gestion politique et économique de la France contemporaine. Le joueur gouverne la France à
partir de juin 2027, dans une économie ouverte, face à des voisins qui réagissent, à l'Union
européenne, à l'IA et aux marchés. Chaque effet chiffré vient d'un moteur de simulation
déterministe, calibré sur les données publiques et testé sur des réformes passées ; ce qui n'est pas
sourcé est affiché comme hypothèse de jeu. Aucun LLM dans le jeu.

Le projet est développé par une équipe d'agents Claude Code pilotée par un manager.

- Spécification : `docs/spec/00-index.md`
- Équipe et méthode : `CLAUDE.md`, `AGENTS.md`, `docs/equipe.md`
- Roadmap : `docs/ROADMAP.md`

## Démarrer

```bash
uv sync
make check
claude            # puis /jalon 0
```

### Prérequis locaux hors dépôt

Ubuntu/Debian ou WSL2. `[obligatoire]` : sans lui `make test` ou `make lint` échoue ; `[facultatif]` : confort ou
contrôles que la CI refait de toute façon.

| Prérequis | Commande exacte | Statut |
| --- | --- | --- |
| Compilateur C | `sudo apt install build-essential` (sans droits : lien `cc` vers un compilateur dans `~/.local/bin`) | obligatoire (maturin, dépendances Rust) |
| uv (Python 3.12) | `curl -LsSf https://astral.sh/uv/install.sh \| sh` puis `uv sync` | obligatoire |
| Rust | `curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs \| sh` ; la chaîne est épinglée par `engine/rust-toolchain.toml` | obligatoire |
| Cible WASM | `rustup target add wasm32-unknown-unknown` (déjà tirée par `rust-toolchain.toml`) | obligatoire pour `make wasm`, `make test`, `make lint` |
| wasm-bindgen-cli | `cargo install wasm-bindgen-cli --version 0.2.130 --locked` (même version que la dépendance `wasm-bindgen`) | obligatoire |
| Node 22 | `source ~/.nvm/nvm.sh && nvm install && nvm use` (version dans `.nvmrc`), puis `cd web && npm ci` | obligatoire |
| Navigateurs Playwright | `cd web && npx playwright install chromium firefox webkit` | obligatoire pour `make e2e` seulement |
| Bibliothèques système de Playwright | `cd web && sudo npx playwright install-deps chromium firefox webkit` | obligatoire pour `make e2e` seulement |
| cargo-deny | `cargo install cargo-deny --locked` | facultatif (`make licences`, refait par la CI) |
| wasm-pack | `cargo install wasm-pack --locked` | facultatif : le dépôt utilise `cargo` et `wasm-bindgen` directement, pas wasm-pack |
| wasm-opt (binaryen) | voir « wasm-opt » ci-dessous | facultatif, non activé |

- Sans droits administrateur pour Playwright : extraire les bibliothèques dans un dossier utilisateur et lancer avec
  `LD_LIBRARY_PATH=$HOME/.local/pwlibs/usr/lib/x86_64-linux-gnu make e2e`.
- Dans un shell non interactif, ajouter `~/.cargo/bin` et le `bin` de Node 22 au `PATH` (`make` ne source pas nvm).
- Commandes utiles : `make wasm` (moteur en WebAssembly), `make py` (module Python, à relancer après chaque
  `uv sync` qui le désinstalle), `make dev` (serveur de l'interface), `make e2e`, `make licences`,
  `make check-commits` (messages de commit de la branche depuis `main`).
- Worktree git d'une tâche : `make worktree-init` (réutilise npm, cargo, WASM, module Python et caches de données du
  dépôt principal, sans réseau). Sans toucher `web/` : `make test-sans-web`. Voir `docs/equipe.md`.
- Deux suites e2e en parallèle : le port de `vite preview` et le dossier de build se règlent par variables
  d'environnement, `F2027_PORT_E2E` (défaut `4173`) et `F2027_DIST` (défaut `dist`), par exemple
  `F2027_PORT_E2E=4174 F2027_DIST=dist-b make e2e`. Les dossiers `web/dist-*/` sont ignorés par git.
- Messages de commit : `type(portée): description`, portée obligatoire, types `feat fix docs test chore refactor perf`.
  `ci` n'est pas un type : on écrit `chore(ci): ...`. La CI contrôle les seuls commits de la PR (fusions ignorées).
- `F2027_EXIGER_MOTEUR=1` fait échouer au lieu de sauter les tests qui exigent le moteur construit (pytest et vitest) ;
  `make test` et la CI le posent.

#### wasm-opt (évalué au J1, non activé)

Mesure sur le moteur du J1 (binaryen 132, `-Oz`, flags de fonctionnalités explicites) : `moteur_bg.wasm` passe de
563 256 à 454 145 octets (-19 %), de 194 837 à 183 950 octets en gzip (-5,6 %). Avec le `.wasm` optimisé, vitest, le
banc natif et les e2e `banc` et `moteur` (Chromium, Firefox) passent à l'identique ; `tests/determinisme/banc_j0.json`
est inchangé. Il n'est pas activé : le gain réseau compressé est faible, et il ajoute un outil à épingler. Pour
l'essayer : installer le paquet npm `binaryen` (Apache-2.0) hors dépôt (`npm i binaryen` dans un dossier temporaire),
puis `wasm-opt -Oz --enable-bulk-memory --enable-sign-ext --enable-nontrapping-float-to-int
--enable-mutable-globals --enable-reference-types --enable-multivalue entrée.wasm -o sortie.wasm`. Jamais `--fast-math`.

## Licences

Code sous licence MIT. Le code repris d'Europe-Civilization (`third_party/europe-civilization/`)
garde ses mentions : © Andrej Karpathy (usaciv) et © Mathieu Astruc et contributeurs. Les données
gardent leurs propres licences : `docs/licenses.md`.
