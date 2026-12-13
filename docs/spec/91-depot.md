## Préparation du dépôt

Dès que tu valides cette spec et que tu crées le dépôt privé, je le prépare en une PR : arborescence, spec découpée, `CLAUDE.md` et `AGENTS.md`, agents et commandes adaptés d'Apollon, outils et CI. Le code d'Europe-Civilization entre par une copie datée de son commit, avec ses mentions de licence, plutôt qu'un fork, pour pouvoir le recadrer librement.

### Arborescence

```
.claude/            agents/, commands/ (roadmap, jalon, bilan-agents, mecanisme, valider, equilibrer), metrics/journal.jsonl
.github/workflows/  ci.yml, nightly.yml
docs/               spec/ (un fichier par domaine), mecanismes/, cas/, ux/, adr/, neutralite/, sources/, veille/,
                    equipe.md, ROADMAP.md, DATA_CONTRACTS.md, licenses.md
engine/             workspace Rust : crates core, econ, polit, ue, jeu, api, wasm, py
params/             registre des paramètres, ecoles/, jeu/
rules/              institutions/, ue/
content/            arbres/, decrets/, textes/, partis.yaml, personnages/
events/             crises et événements (YAML et Ink)
sources/            registre.yaml
pipeline/           sources/, build/, core/, population/, check.py
calibrage/          scripts de calibrage
validation/         episodes/, runner, rapports/
playtest/           bots/, criteres.yaml, rapports/
analyses/           analyses des parties de robots
web/                application TypeScript (src/carte, src/ui, src/theme), e2e/
assets/             icônes et illustrations
perf/               mesures, profils, historique
tools/              agent_stats.py, check_tracabilite.py, check_sources.py
third_party/        europe-civilization/ (code repris, LICENSE d'origine)
```

### Contenu de `CLAUDE.md` et `AGENTS.md`

- Lire `docs/spec/00-index.md` puis les seuls fichiers de spec liés à la tâche ; ne travailler que sur le jalon demandé.
- La session principale joue le manager ; table des agents et commandes, comme dans Apollon.
- Règles du moteur : aucune constante économique en dur, aucune fonction mathématique du navigateur, unités typées, annotation `#[mecanisme]` obligatoire.
- Règles de contenu : aucune personne réelle, aucun chiffre sans source ou sans étiquette d'hypothèse.
- Commandes : `make test`, `make lint`, `make valider`, `make data`, `make data-check`, `make perf`, `make agents-stats`, `make wasm`, `make dev`.
- `make test` et `make valider` doivent passer avant de rendre la main.

### CI

| Déclencheur | Vérifications |
| --- | --- |
| Chaque PR | `cargo fmt`, `clippy`, `cargo test` ; compilation WASM ; tests Python (pipeline et validation rapide) ; tests TypeScript ; Playwright de fumée et de déterminisme sur Chromium, Firefox et WebKit ; `check_tracabilite.py` ; schémas de `params/`, `rules/`, `content/`, `events/` ; test des fragments de texte (aucun emplacement vide) ; licences des dépendances ; budget de performance |
| Chaque nuit | Suite de validation complète ; campagne de robots joueurs (200 parties par voie) avec rapport d'équilibrage ; vérification des liens de `sources/registre.yaml` |
| Fin de jalon | Les deux, plus les revues de l'architecte, du directeur de jeu et de la neutralité, et une mesure de performance sur ta machine |

### Ce dont j'aurai besoin

1. Ta validation de cette spec, ou tes corrections en commentaires.
2. Le nom du dépôt privé, une fois créé, et l'accès pour cette session.
3. Les mêmes règles qu'Apollon pour les PR (je suppose : je peux fusionner moi-même au début, pushes avec ton compte FranckGaleck) ; dis-moi si c'est différent ici.
4. La configuration de ta machine (processeur, mémoire, carte graphique, navigateur) : elle devient la machine de référence du budget de performance.

Le premier `/jalon 0` part ensuite de cette PR fusionnée.
