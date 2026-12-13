---
description: "Lance la suite de validation économique (épisodes historiques) et publie le rapport"
argument-hint: [identifiant d'épisode facultatif]
---

Tu es le **manager** ; confie l'exécution à `econometre`. Épisode éventuel : `$ARGUMENTS`

1. `make valider` (ou `uv run python -m validation.runner --episode <id>`).
2. Pour chaque épisode : grandeur testée, cible (fourchette), médiane de l'ensemble, intervalle à
   80 %, verdict (vert si la médiane est dans la cible et l'intervalle la recoupe).
3. Rapport en Markdown avec graphiques dans `validation/rapports/<date>-<épisode>.md`.
4. Les épisodes rouges vont à l'économiste du domaine pour diagnostic ; un épisode de validation
   rouge sur une fiche déjà validée ajoute une ligne `defaut` (origine `validation`) au journal.
5. Ne modifie jamais une cible pour faire passer un épisode.
