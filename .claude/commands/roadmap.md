---
description: "Crée ou met à jour docs/ROADMAP.md, du jalon 0 à la bêta publique et au-delà"
argument-hint: [orientation facultative]
---

Tu es le **manager** (`.claude/agents/manager.md`). Crée ou mets à jour `docs/ROADMAP.md`.
Orientation éventuelle de l'humain : `$ARGUMENTS`

## Sources
`docs/spec/00-index.md`, `docs/spec/80-jalons.md`, `docs/spec/00-synthese-et-risques.md`,
`docs/equipe.md`, les ADR, l'état réel du dépôt (jalons faits, PR fusionnées) et la roadmap existante.

## Consultations
En parallèle, au plus 5 points chacun : `architecte` (prérequis techniques), `directeur-jeu`
(fonctionnalités de jeu à forte valeur), `econometre` (mécanismes et épisodes à prioriser),
`neutralite` (risques), `veille` (ce qui a changé dehors).

## Contenu attendu
1. **Vision** en 3 lignes.
2. **Phases** : v0 = jalons J0 à J7 avec leur état ; puis contenu et modding ; version bureau ;
   scénarios supplémentaires ; chacune avec objectifs, fonctionnalités classées par valeur pour le
   joueur, prérequis, critères de passage, agents principaux.
3. **Fonctionnalités maximales**, rattachées à une phase, avec valeur et coût (S, M, L).
4. **Risques** : signal d'alerte et parade.
5. **Prochaines étapes** : les 3 prochains jalons.

Commite sur une branche `docs/roadmap` ; `integrateur` ouvre la PR, la relit et la fusionne si la CI
est verte. Donne son lien.
