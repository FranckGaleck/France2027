# AGENTS.md — règles pour tous les agents

## Règles

- Lire `docs/spec/00-index.md` et les fichiers de spec de son domaine avant toute tâche ; ne
  travailler que sur le jalon demandé ; ce qui dépasse va dans `docs/ROADMAP.md`.
- **Aucun chiffre sans source.** Toute valeur économique vit dans `params/` avec sa source
  (entrée de `sources/registre.yaml`, page ou tableau) ou le statut `hypothese_de_jeu`.
- **Aucune constante économique en dur** dans `engine/` ou `web/` : tout passe par `params/`.
- **Aucun mécanisme codé sans fiche validée** dans `docs/mecanismes/`. Le code porte
  l'annotation `#[mecanisme("ID")]` (Rust) ou `# mecanisme: ID` (Python).
- **Déterminisme** : aucun aléa hors des flux du moteur, aucune dépendance à l'heure, aucune
  fonction mathématique du navigateur (`Math.exp`, `Math.log`, `Math.pow`…) dans le moteur.
- **Neutralité** : les mêmes équations pour une hausse et une baisse ; aucune voie gagnante par
  construction ; aucun effet de jeu qui ne passe pas par le moteur ; vocabulaire descriptif.
- **Aucune personne réelle** dans le contenu du jeu ; partis selon `content/partis.yaml`.
- **Pas de LLM dans le jeu.** Les textes sont des fragments écrits à l'avance (`content/textes/`).
- **Aucun appel réseau dans les tests.** `make test` doit passer avant de rendre la main.

## Commandes

| Commande | Rôle |
| --- | --- |
| `make check` | Vérifications rapides : schémas, traçabilité, sources, tests des outils |
| `make test` | `make check` puis tests du moteur, du pipeline et de l'interface quand ils existent |
| `make lint` | ruff (Python), clippy (Rust), eslint (TypeScript) quand ils existent |
| `make valider` | Suite de validation économique (à partir du J0, quand le moteur existe) |
| `make data` / `make data-check` | Pipeline de données et contrôles |
| `make perf` | Mesures du budget de performance |
| `make agents-stats` | Tableau de performance des agents |

## Conventions

- Python 3.12 géré par uv ; `uv.lock` versionné. Rust édition 2024. TypeScript strict.
- Fichiers de contenu en YAML, validés par les schémas de `schemas/`.
- Messages de commit : `type(portée): description` (feat, fix, docs, test, chore, refactor, perf), portée
  obligatoire ; la CI s'écrit `chore(ci)` ; contrôle : `make check-commits`.
- **Identité git** : les commits sont à l'identité git locale de l'humain. Aucun agent ne modifie cette identité :
  pas de `git config user.*`, pas de `--author`, pas de `-c user.name` ni de `-c user.email`. Aucun message de commit
  ou de PR ne contient de ligne `Co-Authored-By` ni la mention « Generated with Claude Code ».
- Un agent ne modifie un fichier hors de son périmètre que si son brief le prévoit.
