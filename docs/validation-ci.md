# Validation économique en CI : épisodes bloquants

Règle (ADR 0004, T0.5) : un épisode est bloquant à partir de la PR qui le livre, et tous le sont à la clôture du jalon.

## Au quotidien (PR et `main`)

`make valider` tourne dans le job `valider` de `.github/workflows/ci.yml`.

- Un épisode sans `bloquant_des` est bloquant dès que son jalon est atteint (`jalon_courant`).
- Un épisode avec `bloquant_des: J1-C5` (motif `^J[0-9]+-[A-Za-z0-9-]+$`, schéma `schemas/episode.schema.json`) est évalué et
  rapporté, mais non bloquant, tant que `J1-C5` ne figure pas dans `livraisons` de `validation/jalon_courant.yaml`.
- **C'est la PR qui livre une phase ou un bloc qui ajoute sa référence à `livraisons`** (liste vide par défaut, contrôlée par
  `make check`). À partir de cette PR, les épisodes concernés bloquent.

## À la clôture d'un jalon

`make valider VALIDER_ARGS=--cloture` (runner `--cloture`) rend tout épisode sélectionné bloquant, `bloquant_des` ignoré.
La CI l'active dans deux cas :

1. **Tag `j*`** (par exemple `j1`) poussé par l'intégrateur : le workflow CI se lance sur le tag.
2. **PR de clôture** portant l'étiquette `cloture-jalon` : l'ajout de l'étiquette relance la CI avec `--cloture`
   (retirer l'étiquette la relance sans).

Une décision écrite (`validation/decisions.yaml`) couvre toujours un échec, comme avant. Rien ne change tant que `livraisons`
est vide et que `jalon_courant` vaut 0.
