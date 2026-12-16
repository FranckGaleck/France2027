# Pré-enregistrement B10 : mesure du biais du sommet sur l'IR, règle d'exposition et corrections possibles

- Auteur : econometre (tâche J1-B10, ADR 0006 point 5, ADR 0004 partie 1 point 6 et partie 2 « B10 »)
- Date : 2026-12-14
- Statut : écrit **avant** les calculs de B10 (aucun rendement d'un point du barème n'a été calculé dans le moteur,
  aucune grandeur par tranche, par décile ou par région autre que celles des rapports de validation déjà publiés
  n'a été produite). Ce que je savais en écrivant : le rapport de validation `cf6d5e6d05f5` (témoins par taux
  marginal, impôt par dixième et par territoire, contrôle du sommet et ses neuf fractiles) et les diagnostics
  d'IR-REC. Après le commit, rien n'y change sans décision écrite dans `validation/decisions.yaml`.
- Population : `menages.json` et la construction de `pipeline.population` **inchangées**. B10 mesure, il ne
  corrige rien. Aucune passe sur IR-REC.

## 1. Ce que B10 mesure (règle fixée avant calcul)

Ensemble : populations des graines 1 à 30 (`pipeline.population.construire`), moteur à l'état initial, paramètres
du registre (`pipeline.build.params.construire`). Pour chaque graine :

1. **Par tranche marginale** (sortie `tranche_marginale` 1 à 5 de FIS-001) : foyers Σw, RFR Σw·RFR, droits simples
   Σw·DS.
2. **Rendement d'un point de la tranche k** (k = 1 à 5) : différence des droits simples totaux entre le moteur avec
   le taux de la tranche k augmenté de 0,01 (puis diminué de 0,01, sauf la tranche 1 à 0 %) et le moteur à l'état
   initial, tous les autres paramètres inchangés. Ventilé par décile et par territoire (qui paie le point).
3. **Par dixième national de RFR par part** (bornes publiées du PAR_003 national, comme IR-REC) : foyers, RFR,
   droits simples, rendement d'un point de chaque tranche.
4. **Par territoire** (14 territoires) : foyers, RFR, droits simples, rendement d'un point de chaque tranche.

Valeurs publiées comparées (copies hors ligne de `validation/donnees/` et cache local des sources déjà au registre ;
aucune n'entre dans une construction) :

| Niveau | Grandeur publiée | Source (registre) | Définition |
| --- | --- | --- | --- |
| Tranche | foyers | `dgfip-ir-taux-marginal`, onglet 2024 | même définition que `tranche_marginale` ; non-résidents en partie compris (0,7 % au plus) |
| Tranche | impôt net | même tableau, colonne d'impôt net (millions d'euros) | **autre définition** (après réductions et crédits) : rapport informatif, jamais un témoin |
| Tranche | RFR | aucune | non publié par taux marginal |
| Tranche 5 | rendement d'un point | contrôle RDT-IR-T5 (`validation/specifications/rendement-d-un-point.yaml`) | fourchette gelée avant ce calcul |
| Dixième | foyers (10 % par construction), parts, RFR par part, impôt au barème par part | `dgfip-ir-deciles-rfr-part` (PAR_003 national, onglet a2024) | non-résidents compris |
| Territoire | foyers et RFR | `dgfip-ircom-2025-revenus-2024` | résidents |
| Territoire | impôt au barème | 14 tableaux régionaux du PAR_003 (cible d'IR-REC) | définition de la cible |

## 2. Forme affichable (contrat pour ux-designer et dev-interface)

Chaque écart est une entrée de `validation/diagnostics/B10-biais-sommet-ir.json` :

- `id`, `niveau` (tranche, dixième, territoire), `grandeur`, `unite` ;
- `modele` : médiane de l'ensemble ; `publie` : valeur publiée ;
- `rapport` : médiane du rapport modèle / publié sur les 30 graines ; `bande` : [q10 ; q90] de ce rapport ;
- `texte` : un texte neutre, **le même quel que soit le sens de la variation du levier**, qui ne nomme ni hausse ni
  baisse. Gabarit : « Dans le modèle, {grandeur} vaut {rapport en %} de la valeur publiée ({bande}). Tout
  changement de ce paramètre, dans un sens comme dans l'autre, a donc un effet calculé environ {rapport} fois
  celui qu'indiquent les données publiées. » La seconde phrase n'apparaît que pour les grandeurs qui commandent
  le rendement (foyers et RFR de la tranche, rendement d'un point).
- `classe` : selon le § 3.

Les nombres affichés viennent de ce fichier, versionné ; le pipeline le copie dans `data/jeu/` (data-engineer) :
aucune valeur n'est écrite à la main dans `web/`.

## 3. Règle de jouabilité d'un taux du barème (fixée avant calcul)

Pour la tranche k, on retient le rapport r_k = médiane (modèle / publié) des **foyers de la tranche** et, pour la
tranche 5, le verdict de RDT-IR-T5. Classes :

| Classe | Condition | Conséquence proposée |
| --- | --- | --- |
| négligeable | 0,95 ≤ r_k ≤ 1,05 | biais signalé dans la page Méthode |
| affiché | 0,80 ≤ r_k < 0,95 ou 1,05 < r_k ≤ 1,25 | taux jouable avec le biais affiché à côté du levier |
| injouable | r_k < 0,80 ou r_k > 1,25, ou contrôle RDT de la tranche en échec | taux fermé (même texte dans les deux sens) |

Ces seuils sont des **hypothèses de jeu** soumises à la neutralité : un effet faux de plus de 25 % sur le nombre de
foyers concernés change l'ordre de grandeur de ce que voit le joueur. Le contrôle du rendement d'un point (§ 5 de
la spécification) s'applique en plus : un taux à contrôle `non_evaluable` reste fermé par la règle de la CI.

## 4. Corrections possibles avant le 15 février, fixées avant calcul

Aucune n'est lancée par cette tâche. Chacune est écrite ici avec sa grandeur de contrôle, **avant** tout calcul.

| N° | Correction | Grandeur de contrôle (hors impôt) | Passe sur IR-REC ? | Avis |
| --- | --- | --- | --- | --- |
| C-B10-a | Population plus grande au sommet : quatre fois plus de foyers synthétiques au-delà de 100 000 € de RFR, mêmes marges, mêmes poids totaux par cellule | marges inchangées ; écart-type des foyers des tranches 4 et 5 d'une graine à l'autre divisé par au moins 1,7 | non : la forme de la population ne change pas, seul le bruit baisse ; IR-REC relancé en non-régression dans la reconstruction groupée de la phase C (ADR 0004) | réduit la bande, **pas le biais** : le biais des tranches 4 et 5 est structurel (intervalles à 80 % des témoins loin de leur fourchette, rapport `cf6d5e6d05f5`) |
| C-B10-b | Recalage sur une source hors impôt : les foyers par tranche de quotient du tableau du taux marginal (`dgfip-ir-taux-marginal`, onglet 2024 ; nombres de foyers, pas d'impôt) deviennent des marges de calage | foyers par tranche à 2 % (tranches 1 à 3) et à 5 % (tranches 4 et 5) ; contrôles hors impôt existants tenus | **oui** : les témoins d'IR-REC deviennent des marges ; IR-REC doit être dégelé par une nouvelle version, ce qu'une décision écrite de l'humain seule autorise (ADR 0004, point 4 ; diagnostic d'IR-REC, § 4, règle sur C3 et C4) | seule correction qui vise directement la base de chaque tranche ; elle retire aux témoins leur valeur de vérification ; validation ensuite par IR-2020 (impôt, autre millésime) et RDT-IR-T5 (source hors du jeu de calage) |
| C-B10-c | Répartition du complément de RFR entre les fractiles 99 à 99,9 réglée sur le profil publié de la part du capital (`france-strategie-pdv-dividendes-2020`, p. 7, graphique 4) | part du capital de chaque fractile, mesurée selon le § 5 du pré-enregistrement du sommet, dans [0,9 × valeur 2020 ; valeur 2020 transportée par la route A au centre × 1,1] | non sur le principe (grandeur hors impôt), mais c'est une passe sur la population après avoir vu le sens de l'écart | **écartée** : le pré-enregistrement du sommet (§ 6) établit que la formule de transport ne s'applique pas aux fractiles ; avec le transport central, le modèle est déjà dans une telle fourchette : le contrôle n'a pas de pouvoir |
| C-B10-d | Recalage à l'affichage (facteur par tranche appliqué au rendement montré) | — | non | **écartée** : un effet qui ne passe pas par le moteur est interdit (AGENTS.md, neutralité) |

Recommandation pour la démo : aucune correction de population avant le gel ; les taux classés « injouables » par le
§ 3 restent fermés ; les autres sont exposés avec le biais affiché, si leur contrôle RDT est réussi. C-B10-b est
soumise à l'humain : si elle est retenue, la décision doit tomber avant le 15 janvier pour entrer dans la
reconstruction groupée de la phase C et laisser le temps de la revalidation.

## Addendum (2026-12-15, econometre, J1-C1-V1) : lecture du § 3 pour la tranche à 11 %

Question posée par la NOTE du constructeur `pipeline/build/b10.py` (« RDT-IR-T2 en échec mais tranche_2 classée
négligeable ; § 3 : seul RDT-IR-T5 entre dans la règle ; à trancher par econometre »). Cet addendum ne change ni une
règle, ni un seuil, ni une classe : il dit comment le § 3 se lit.

**Lecture retenue : `tranche_2.foyers` reste `negligeable`.**

1. Le § 3 définit ses entrées dans sa première phrase : le rapport `r_k` des foyers de chaque tranche et, **pour la
   tranche 5 seulement**, le verdict de RDT-IR-T5. La condition « contrôle RDT de la tranche en échec » du tableau
   renvoie à ces entrées : elle ne vise que RDT-IR-T5. Au moment de l'écrire, RDT-IR-T5 était le seul contrôle
   `evaluable` d'un taux du barème ; RDT-IR-T2 était déjà `ordre_de_grandeur` (référence composite) et RDT-IR-T3 et
   RDT-IR-T4 `non_evaluable`.
2. La classe du § 3 dit la taille du biais de la population sur la base d'une tranche ; c'est ce que le texte affiché
   en reprend. Pour la tranche à 11 %, les foyers sont à 1,004 de la valeur publiée [0,991 ; 1,010] : rien ne
   justifie de dire au joueur que cette base est fausse de plus de 25 %.
3. L'échec de RDT-IR-T2 (4,51 Md€ par point contre 1,17 à 3,07 Md€) a une autre cause probable : la référence est un
   chiffrage composite de la réforme de 2020, qui a aussi abaissé le seuil de la tranche à 30 % et changé la décote
   (évaluation préalable du PLF 2025, p. 12 : le gain a été plafonné pour les foyers à 30 % et neutralisé à 41 % et
   45 %). Le chiffrage d'un point du seul taux de 11 % est donc attendu plus haut que 1,8 Md€. C'est une lecture, non
   testée.
4. La fermeture du taux ne passe pas par cette classe. Elle vient de deux règles qui s'appliquent déjà : la règle de
   la CI (`validation/specifications/rendement-d-un-point.md`, § 5, point 4 : un taux dont le contrôle échoue ou n'est
   pas évaluable reste à sa valeur légale) et la décision de l'humain du 2026-12-15 (taux par tranche fermés).

**Pour data-engineer** : la NOTE du constructeur peut devenir un message `OK` qui cite cet addendum (« RDT-IR-T2 en
échec : taux fermé par la règle de la CI, classe des foyers inchangée »). Le contrôle de cohérence ne change pas :
la classe `injouable` reste permise en plus pour une tranche dont le contrôle échoue, ce qui ne s'applique qu'à la
tranche 5.
