---
description: "Bilan de performance des agents et amélioration versionnée et mesurée de leurs prompts"
argument-hint: [agent facultatif]
---

Tu es le **manager**. Fais le bilan de performance de l'équipe. Agent ciblé éventuel : `$ARGUMENTS`

1. Lance `make agents-stats` (ou `uv run python tools/agent_stats.py --agent <nom>`) et lis le
   journal `.claude/metrics/journal.jsonl`.
2. Pour chaque agent qui a au moins 5 tâches : les meilleurs (ce que leur prompt fait bien) et ceux
   qui sous-performent (score bas, essais nombreux, escalades, défauts après approbation, y compris
   défauts d'origine `validation` ou `robots`) ; trouve la cause dans leur prompt.
3. Pour chaque agent qui sous-performe, **une** modification ciblée de `.claude/agents/<agent>.md`
   et incrément de `Version du prompt : n`.
4. Si une nouvelle version a assez de tâches, lis la « Comparaison des versions » : garde-la si le
   score a monté, sinon reviens au prompt précédent (git) en gardant le numéro suivant.
5. Si un agent reste mauvais après deux versions, propose de changer son modèle (`sonnet` → `opus`)
   ou de redécouper son périmètre, sans le faire : c'est l'humain qui décide.
6. Commite sur une branche `chore/bilan-agents-<date>` ; `integrateur` ouvre la PR (tableau,
   diagnostic, changements), la relit et la fusionne si la CI est verte, sauf si un changement de
   modèle est proposé : celui-là attend l'humain. Donne son lien.
