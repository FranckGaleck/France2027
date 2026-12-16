## Stack technique

Rester sur le web, mais pas sur le JavaScript du dépôt pour le moteur : interface en TypeScript, carte Canvas 2D reprise du dépôt, moteur en Rust compilé en WebAssembly et en module Python. Un moteur de jeu (Godot, Unity) n'apporte rien à un jeu fait de tableaux, de graphiques, de texte et d'une carte 2D, et coûte la productivité des agents sur l'interface.

### Critères

1. Déterminisme bit à bit entre navigateurs et avec les tests.
2. Un seul moteur pour le jeu, la suite de validation et le calibrage (pas deux implémentations qui divergent).
3. Productivité des agents Claude Code et détection des erreurs à la compilation.
4. Qualité d'une interface très riche en données.
5. Distribution : navigateur d'abord, application de bureau (Steam) ensuite.
6. Coût de retour en arrière.

### Options comparées

| Option | Déterminisme | Un seul moteur | Agents | Interface data | Distribution | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| Tout en JavaScript, comme le dépôt | Faible : les fonctions mathématiques du navigateur peuvent différer d'un moteur à l'autre ; contournable par une bibliothèque maison | Le calibrage Python doit appeler Node | Bons, mais pas de types | Bonne | Web, bureau via Tauri | Rejeté pour le moteur ; gardé pour la carte |
| Interface TypeScript, moteur TypeScript | Moyen (bibliothèque mathématique maison, règle de lint) | Calibrage via un processus Node | Très bons | Très bonne | Web, bureau | **Repli** si Rust ralentit trop au J0 |
| **Interface TypeScript, moteur Rust → WASM et Python** | **Fort** (bibliothèque `libm`, pas de flottants approximatifs) | **Oui** : le même code dans le navigateur et dans pytest via PyO3 | Bons ; le compilateur attrape beaucoup d'erreurs, et les unités typées empêchent de mélanger euros et pourcentages | Très bonne | Web, bureau via Tauri | **Recommandé** |
| Interface TypeScript, moteur Python via Pyodide | Bon | Oui | Très bons, et c'est ton langage | Très bonne | Téléchargement de 10 Mo et plus, lent au démarrage | Rejeté (budget de téléchargement) |
| Godot | Moyen | Non (GDScript, calibrage séparé) | Moyens | Faible pour les tableaux et graphiques | Export web limité à WebGL 2, et les projets C# ne s'exportent pas sur le web en 2026 ([comparatif Cinevva](https://app.cinevva.com/guides/unity-godot-playcanvas-web)) | Rejeté |
| Unity | Moyen | Non | Moyens | Moyenne | Export web le plus lourd | Rejeté |

### Composants retenus

| Couche | Choix | Remarque |
| --- | --- | --- |
| Moteur | Rust (édition 2024), `wasm-bindgen` pour le web, PyO3 et maturin pour Python | Exécuté dans un Web Worker |
| Interface | TypeScript, Vite, Preact avec signaux | API de React (bien connue des agents) pour 4 Ko |
| Graphiques | Bibliothèque légère (uPlot ou Observable Plot) | Choix final par l'agent interface au J1 |
| Carte | Canvas 2D du dépôt, porté en modules TypeScript | Passage à WebGL seulement si le budget de 60 images/s n'est pas tenu |
| Pipeline de données | Python 3.12, uv, polars et duckdb, pyarrow | Architecture du dépôt conservée |
| Calibrage et validation | Python : pytest, statsmodels, le moteur via PyO3 | Rapports en Markdown et graphiques |
| Fichiers de contenu | YAML validés par schémas JSON | Paramètres, règles, événements, textes |
| Tests navigateur | Playwright (Chromium, Firefox, WebKit) | Déterminisme et fumée |
| Bureau | Tauri, ou Electron en repli, selon l'étude de l'ADR 0007, point 8, tranchée par l'ADR 0009 | Même application web derrière l'interface `Hote` (ADR 0007) |

### Point de décision

À la fin du J0, l'architecte compare le temps passé sur le moteur Rust au reste. Si l'outillage (compilation WASM, liaisons Python) a coûté plus d'un tiers du jalon, on bascule sur le repli TypeScript avant d'écrire le premier modèle d'économie.
