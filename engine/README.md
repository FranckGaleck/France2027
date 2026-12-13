# Moteur de France2027

Moteur de simulation en Rust, fonction pure `état suivant = f(état, commandes, paramètres, graine)`, compilé en
natif, en WebAssembly et en module Python. Contrat : `docs/adr/0003-architecture-moteur-j0.md`.

| Crate | Rôle |
| --- | --- |
| `crates/core` (`f27-core`) | Unités typées, arrondis légaux, `libm`, graine et flux xoshiro256++, empreinte BLAKE3, erreurs |
| `crates/macros` (`f27-macros`) | Attribut `#[mecanisme("…")]` |
| `crates/econ` (`f27-econ`) | Mécanismes économiques (vide avant FIS-001) |
| `crates/api` (`f27-api`) | Paquet de données, état, commandes, pas mensuel, `Partie`, sauvegarde, agrégats, banc `libm` |
| `crates/wasm` (`f27-wasm`) | Liaison `wasm-bindgen`, sans logique |
| `crates/py` (`f27-py`) | Liaison PyO3, module `france2027_moteur`, sans logique |

## Commandes (depuis la racine du dépôt)

```sh
# Natif : membres par défaut, sans la crate py (D13)
(cd engine && cargo fmt --check && cargo clippy --workspace --all-targets -- -D warnings && cargo test)
(cd engine && cargo clippy -p f27-wasm --target wasm32-unknown-unknown -- -D warnings)

# WebAssembly : jamais --workspace avec la cible wasm32
(cd engine && cargo build -p f27-wasm --target wasm32-unknown-unknown --release)
wasm-bindgen --target web --out-dir web/src/moteur/pkg --out-name moteur \
  engine/target/wasm32-unknown-unknown/release/f27_wasm.wasm

# Python
uv run maturin develop --release -m engine/crates/py/Cargo.toml
F2027_EXIGER_MOTEUR=1 uv run pytest tests/moteur
```

## Tests de référence

- `tests/fixtures/` : petits fichiers synthétiques conformes à D15, sans valeur économique.
- `tests/reference/partie_j0.json` : graine, journal, empreintes attendues par mois, empreinte du banc `libm` ;
  lu par `cargo test`, pytest et (plus tard) Playwright. En cas d'écart, le test Rust affiche le contenu recalculé.
- `tests/sauvegardes/partie_j0_v1.sav` : sauvegarde conservée de la version de format 1 (D9).

Toute modification de ces fichiers est justifiée dans le message de commit.
