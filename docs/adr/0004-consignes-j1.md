# ADR 0004 — Consignes du jalon 1 « Budget 2028 » (première partie : décisions de l'humain et reprise d'IR-REC)

- Statut : acceptée (partie 1) ; le plan complet du J1 sera ajouté en partie 2 après les consultations
  de l'architecte et du directeur de jeu, et soumis à l'accord de l'humain.
- Date : 2026-12-14
- Auteur : manager
- Références : `docs/spec/80-jalons.md`, `docs/spec/design.md` §15, `docs/ROADMAP.md` (prérequis du J1),
  ADR 0002 (décisions 13 à 16), `validation/diagnostics/IR-REC-2026-12-14.md`,
  `docs/neutralite/revue-fin-j0.md` (R1).

## Décisions de l'humain (14 décembre 2026, design.md §15)

1. **Rythme** : accepté. `10-vision-et-jouabilite.md` dit désormais : un mois ordinaire en 1 à 3 minutes,
   un temps fort en 5 à 20 minutes, une année en 80 à 100 minutes, un mandat en 6 à 10 heures.
2. **Finir une partie (critère du J1)** : option légère. Les 5 testeurs extérieurs finissent sans aide
   le tutoriel et la première année complète (environ 2 heures) ; `80-jalons.md` est modifié. Le rythme
   de la partie de 3 ans sera testé au J2-J3. Le critère « partie de 3 ans jouable sans erreur » reste.
3. **Famille choisie, arbres ouverts** : accepté. Le joueur choisit sa famille politique et ses
   objectifs ; tous les arbres sont ouverts ; « voie » désigne un arbre et le robot qui le joue.
4. **Études et nœud C1** : lecture (a). Les études sont ouvertes à tous dès le début ; C1 les rend plus
   rapides et permet d'en mener deux à la fois. `20-modele-economique.md` n'est pas modifié.

## Reprise d'IR-REC, première tâche du J1 (procédure fixée avant tout calcul)

1. **Contrôle du sommet pré-enregistré.** `econometre`, qui n'a pas construit la population, choisit une
   grandeur de contrôle de la part des revenus hors barème au sommet de la distribution, tirée d'une
   source publiée **hors impôt** (ni l'impôt au barème, ni le prélèvement forfaitaire, ni aucun autre
   impôt), avec sa tolérance. Il l'écrit et le manager la commite **avant** toute nouvelle construction
   de population et tout calcul d'impôt. S'il n'existe aucune source de ce type, il l'écrit et la
   procédure passe directement au point 4.
2. **Une seule passe de correction** par `data-scientist`, jugée sur ce contrôle et sur les contrôles
   existants, sans regarder l'impôt ni les témoins ; IR-REC.yaml reste gelé (cible, marges, témoins).
3. **Revalidation** par `econometre` : verdict de la règle de `60-validation.md`, sans ajustement.
4. **Si IR-REC reste rouge**, il devient explicitement un épisode de **calibrage** rouge documenté, et la
   validation de FIS-001 et de la population passe par un épisode distinct, préparé sans avoir vu son
   résultat (IR-2020 ou QF-2013, choisi par `econometre`). Aucune troisième passe sur IR-REC.
5. `validation/jalon_courant.yaml` passe à 1 seulement après le point 3 (ou 4), avec une décision écrite
   dans `validation/decisions.yaml` si un épisode bloquant reste rouge.
6. **Condition d'exposition** (neutralité R1, directeur de jeu) : le levier du barème de l'IR, le PFU,
   le régime des impatriés et les gagnants et perdants par décile ou par région ne sont montrés aux
   testeurs qu'avec IR-REC vert, ou avec le biais chiffré du sommet affiché.
