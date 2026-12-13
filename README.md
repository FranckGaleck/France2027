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

- **Rust** : `rustup` ; la chaîne est épinglée par `engine/rust-toolchain.toml` (cible `wasm32-unknown-unknown`
  incluse). Outils : `cargo install wasm-bindgen-cli --version 0.2.130 --locked` (la même version que la dépendance
  `wasm-bindgen`) et `cargo install cargo-deny --locked`.
- **Compilateur C** (requis par maturin et par certaines dépendances) : `sudo apt install build-essential`. Sans les
  droits administrateur, un contournement : un lien `cc` vers un compilateur existant dans `~/.local/bin`.
- **Node 22** : `source ~/.nvm/nvm.sh && nvm use` (version dans `.nvmrc`), puis `cd web && npm ci`.
- **Playwright** : `cd web && npx playwright install chromium firefox webkit`. WebKit exige des bibliothèques
  système : `sudo npx playwright install-deps webkit`. Sans ces droits, extraire les bibliothèques dans un dossier
  utilisateur et lancer les tests avec `LD_LIBRARY_PATH=$HOME/.local/pwlibs/usr/lib/x86_64-linux-gnu make e2e`.
- Commandes utiles : `make wasm` (moteur en WebAssembly), `make py` (module Python, à relancer après chaque
  `uv sync` qui le désinstalle), `make dev` (serveur de l'interface), `make e2e`, `make licences`.

## Licences

Code sous licence MIT. Le code repris d'Europe-Civilization (`third_party/europe-civilization/`)
garde ses mentions : © Andrej Karpathy (usaciv) et © Mathieu Astruc et contributeurs. Les données
gardent leurs propres licences : `docs/licenses.md`.
