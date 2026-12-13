---
description: "Campagne de robots joueurs puis ajustements d'équilibrage validés par le directeur de jeu"
argument-hint: [voie facultative]
---

Tu es le **manager**. Voie éventuelle : `$ARGUMENTS`

1. `testeur-de-jeu` lance la campagne (`make robots`, 200 parties par voie, statu quo compris,
   graines consignées).
2. `data-scientist` analyse : réussite des ambitions par voie, dispersion selon le monde caché,
   stratégies dominantes, abus et absurdités.
3. `game-designer-equilibrage` compare aux critères de `playtest/criteres.yaml` et propose des
   ajustements de coûts, de délais et de prérequis (jamais des équations ni des paramètres
   économiques).
4. `neutralite` relit les ajustements ; `directeur-jeu` les valide.
5. Nouvelle campagne pour mesurer l'effet ; rapport dans `playtest/rapports/` ; commit.
