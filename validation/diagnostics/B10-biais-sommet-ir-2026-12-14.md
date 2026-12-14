# B10 : biais du sommet de la population sur l'IR (2026-12-14, econometre, tâche J1-B10)

- Règles fixées avant le calcul et commitées avant lui (commit 585cde6) :
  - `validation/preenregistrement/B10-sommet-ir.md` : mesure, forme affichable, classes de jouabilité, corrections ;
  - `validation/specifications/rendement-d-un-point.yaml` : fourchettes RDT-IR-T5 et RDT-IR-T2.
- Calcul : `validation/b10.py`, 30 graines (1 à 30), population inchangée, paramètres du registre. Graine 1 :
  94,489 Md€, égale à la population versionnée ; médiane de l'impôt 94,070 Md€, égale au verdict d'IR-REC du J1.
- Sortie complète (médianes, q10, q90 de chaque groupe ; entrées affichables avec leur texte) :
  `validation/diagnostics/B10-biais-sommet-ir.json`.
- Aucune passe sur IR-REC, aucun réglage. Les verdicts ci-dessous sont ceux de la règle gelée, sans ajustement.

## 1. Par tranche marginale

Foyers : médiane des 30 graines [q10 ; q90] ; publié : `dgfip-ir-taux-marginal`, onglet 2024. Impôt du modèle :
droits simples. Impôt publié : impôt net du même tableau, **autre définition** (après réductions et crédits),
donné pour l'ordre de grandeur seulement.

| Tranche | Foyers, modèle | Foyers, publié | Rapport [bande] | RFR, modèle (Md€) | Impôt, modèle (Md€) | Impôt net publié (Md€) | Rendement d'un point, modèle (M€) | Classe (§ 3 du pré-enregistrement) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 % | 13 694 747 | 13 132 148 | 1,043 [1,031 ; 1,057] | 155,7 | 0,0 | − 0,60 | 4 758 (taux porté à 1 %) | négligeable |
| 11 % | 21 005 779 | 20 930 797 | 1,004 [0,991 ; 1,010] | 671,9 | 21,52 | 12,66 | 4 506 (− 1 point : 4 515) | négligeable |
| 30 % | 6 384 324 | 6 868 031 | 0,930 [0,915 ; 0,948] | 451,1 | 58,02 | 48,86 | 1 848 (− 1 point : 1 840) | affiché |
| 41 % | 265 141 | 434 112 | **0,611** [0,551 ; 0,670] | 59,1 | 10,47 | 17,79 | 210,5 (− 1 point : 210,4) | **injouable** |
| 45 % | 27 526 | 61 476 | **0,448** [0,397 ; 0,562] | 29,0 | 4,05 | 12,54 | 59,3 (− 1 point : 59,3) | **injouable** |

Le RFR par tranche marginale n'est pas publié. Asymétrie entre + 1 et − 1 point : au plus 0,2 % (tranche 11 %, décote).

## 2. Contrôle du rendement d'un point (fourchettes gelées avant ce calcul)

| Contrôle | Modèle, + 1 point : médiane [q10 ; q90] | − 1 point (valeur absolue) | Fourchette au millésime 2024 | Asymétrie | Verdict |
| --- | --- | --- | --- | --- | --- |
| RDT-IR-T5 (45 %) | 59,3 M€ [51,8 ; 64,6] | 59,3 M€ | 99 à 189 M€ | 0,0 % | **échec** |
| RDT-IR-T2 (11 %) | 4,506 Md€ [4,473 ; 4,545] | 4,515 Md€ | 1,17 à 3,07 Md€ | 0,2 % | **échec** |
| RDT-IR-T3 (30 %), RDT-IR-T4 (41 %) | 1,848 Md€ ; 210,5 M€ | — | aucune référence | — | non évaluable |

Lecture :

- **45 %** : le rendement du modèle vaut 0,54 fois la borne basse transportée (110 M€ avant la marge de méthode) et
  0,34 fois la borne haute (172 M€) : le modèle sous-estime l'effet d'un facteur **1,9 à 2,9**. Avec le rapport
  des foyers (0,45) et celui de l'impôt (droits simples du modèle 4,05 Md€ contre 12,54 Md€ d'impôt net publié,
  facteur 3,1, autre définition), le « facteur 2 à 3 » annoncé est confirmé.
- **41 %** : facteur 1,6 sur les foyers (1/0,611), 1,7 sur l'impôt (autre définition, qui va dans le même sens :
  l'impôt net est en général inférieur aux droits simples).
- **11 %** : le modèle donne 4,5 Md€ par point, au-dessus de la fourchette « ordre de grandeur ». La référence est
  composite : la réforme de 2020 (− 3 points) a aussi relevé une partie de l'impôt par la décote et l'abaissement
  des seuils des tranches à 30 % et 41 % (Fipeco, p. 7-8) ; son coût net par point (1,8 Md€) est donc inférieur au
  rendement d'un point du seul taux. C'est une explication probable, non une preuve : **le verdict reste un échec**.
  Le rapport des foyers de la tranche (1,004) ne signale aucun biais de population dans cette tranche.

## 3. Par dixième national de RFR par part (bornes publiées du PAR_003 national)

Rapports modèle / publié (médianes) ; publié : PAR_003 national, non-résidents compris ; impôt au barème.
Rendement d'un point : part de chaque dixième dans le rendement d'un point de la tranche indiquée (M€, médiane).

| Dixième | Foyers | RFR | Impôt (modèle / publié, Md€) | 11 % | 30 % | 41 % | 45 % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 1,052 | 1,296 | 0,00 / 0,06 | 0 | 0 | 0 | 0 |
| 2 | 0,909 | 0,969 | 0,00 / 0,08 | 0 | 0 | 0 | 0 |
| 3 | 1,084 | 1,085 | 0,00 / 0,00 | 0 | 0 | 0 | 0 |
| 4 | 0,975 | 0,974 | 0,00 / 0,00 | 1 | 0 | 0 | 0 |
| 5 | 0,922 | 0,921 | 0,29 / 0,42 | 135 | 0 | 0 | 0 |
| 6 | 0,949 | 0,953 | 1,78 / 1,98 | 516 | 0 | 0 | 0 |
| 7 | 1,043 | 1,042 | 4,67 / 4,56 | 813 | 14 | 0 | 0 |
| 8 | 0,989 | 0,986 | 8,10 / 8,28 | 965 | 77 | 0 | 0 |
| 9 | 1,016 | 1,018 | 16,53 / 16,12 | 1 029 | 287 | 0 | 0 |
| 10 | 1,063 | 1,021 | 63,05 / 66,61 (0,946) | 1 059 | 1 472 | 208 | 59 |

Le biais est concentré dans le dixième 10 (− 5,4 % d'impôt) et, à l'intérieur, dans le dernier centième : c'est là
que tombe tout le point des tranches à 41 % et 45 %. Les « gagnants et perdants » par dixième sont justes en
structure pour les tranches à 11 % et 30 % ; pour 41 % et 45 %, le montant attribué au dixième 10 est sous-estimé
dans les rapports du § 2.

## 4. Par territoire (foyers et RFR calés : rapport 1,000)

| Territoire | Impôt, rapport [bande] | Impôt modèle / publié (Md€) | 11 % | 30 % | 41 % | 45 % (M€) |
| --- | --- | --- | --- | --- | --- | --- |
| Île-de-France (FR1) | **0,832** [0,810 ; 0,847] | 27,36 / 32,88 | 929 | 540 | 97 | 39 |
| Centre-Val de Loire (FRB) | 1,134 [1,079 ; 1,219] | 3,03 / 2,67 | 166 | 56 | 5 | 0 |
| Bourgogne-Franche-Comté (FRC) | 1,048 [1,000 ; 1,102] | 3,25 / 3,11 | 180 | 63 | 4 | 0 |
| Normandie (FRD) | 1,100 [1,024 ; 1,151] | 3,75 / 3,41 | 213 | 70 | 5 | 1 |
| Hauts-de-France (FRE) | 1,055 [1,014 ; 1,092] | 6,04 / 5,72 | 344 | 116 | 8 | 1 |
| Grand Est (FRF) | 0,967 [0,945 ; 1,005] | 6,90 / 7,13 | 363 | 136 | 11 | 2 |
| Pays de la Loire (FRG) | 1,131 [1,085 ; 1,197] | 4,53 / 4,01 | 259 | 89 | 6 | 1 |
| Bretagne (FRH) | 1,125 [1,071 ; 1,171] | 4,26 / 3,79 | 236 | 79 | 7 | 1 |
| Nouvelle-Aquitaine (FRI) | 1,044 [0,988 ; 1,071] | 7,18 / 6,88 | 407 | 136 | 9 | 1 |
| Occitanie (FRJ) | 1,033 [0,989 ; 1,084] | 6,80 / 6,58 | 383 | 131 | 10 | 1 |
| Auvergne-Rhône-Alpes (FRK) | 0,986 [0,954 ; 1,010] | 12,00 / 12,17 | 578 | 242 | 24 | 4 |
| Provence-Alpes-Côte d'Azur (FRL) | 0,937 [0,897 ; 0,999] | 7,22 / 7,70 | 365 | 145 | 13 | 2 |
| Corse (FRM) | 1,071 [0,945 ; 1,180] | 0,46 / 0,43 | 21 | 9 | 1 | 0 |
| Outre-mer (FRY) | 0,953 [0,882 ; 1,059] | 1,37 / 1,44 | 65 | 34 | 4 | 0 |

Sur la carte des gagnants et perdants, l'Île-de-France est sous-imposée de 17 % et huit territoires sont
surimposés de 4 à 13 % : un écart régional de l'ordre de 10 à 30 points de pourcentage entre l'Île-de-France et
les autres, à afficher avec la carte (une valeur, sa bande et le texte neutre de l'entrée
`territoire_….impot_euros` du fichier JSON).

## 5. Quelles tranches sont jouables

| Taux | Biais (classe) | Contrôle de rendement | Conclusion selon les règles gelées |
| --- | --- | --- | --- |
| 0 % (seuil) | négligeable | pas de contrôle | hors levier de la démo |
| 11 % | négligeable | RDT-IR-T2 en **échec** (référence composite) | fermé tant que le contrôle n'est pas réussi |
| 30 % | affiché (− 7 %) | **non évaluable** | fermé tant qu'aucune référence n'est gelée |
| 41 % | **injouable** (− 39 % de foyers) | non évaluable | fermé |
| 45 % | **injouable** (− 55 % de foyers, rendement 2 à 3 fois trop faible) | RDT-IR-T5 en **échec** | fermé |

Avec les règles telles qu'elles sont gelées, **aucun taux du barème n'est ouvrable aujourd'hui**. Les tranches à
41 % et 45 % le sont pour une raison de modèle (biais de population). Les tranches à 11 % et 30 % le sont pour
une raison de références (chiffrage composite, absence de chiffrage d'un point du seul taux) : leur population
n'est pas en cause (rapports 1,004 et 0,930).

## 6. Correction possible avant le 15 février (pré-enregistrement B10, § 4)

- **Tranches à 11 % et 30 %** : pas de correction de population nécessaire. Il faut une référence publiée du
  rendement d'un point du seul taux. Comme le modèle a maintenant calculé ces rendements, la référence doit être
  choisie **sans regarder ces valeurs**, par une règle écrite avant la recherche : par exemple, le premier
  chiffrage officiel d'une variation d'un point du seul taux (évaluation préalable, rapport parlementaire,
  Trésor, DLF), relevé par verificateur-sources ou eco-fiscalite, quelle que soit sa valeur. Décision du manager
  à écrire dans `validation/decisions.yaml`.
- **Tranches à 41 % et 45 %** : la seule correction efficace est **C-B10-b**, qui fait des foyers par tranche de
  quotient du tableau du taux marginal (des nombres de foyers, pas un impôt) des marges de calage. Elle dégèle
  IR-REC (ses témoins deviennent des marges) : seule une décision écrite de l'humain le permet. Pour tenir le gel,
  la décision doit tomber **avant le 15 janvier**, afin d'entrer dans la reconstruction groupée de la phase C. La
  validation passe alors par IR-2020 (impôt, autre millésime) et par RDT-IR-T5 (source hors du jeu de calage).
  Sans cette décision, 41 % et 45 % restent fermés pour la démo, et le biais du dixième 10 et de l'Île-de-France
  est affiché sur les écrans de gagnants et perdants.
- **C-B10-a** (population plus grande au sommet) réduit la bande (q10 à q90 de 0,40 à 0,56 pour 45 %), pas le
  biais. **C-B10-c** et **C-B10-d** sont écartées (§ 4 du pré-enregistrement).

## 7. Limites

- Foyers publiés par tranche : non-résidents en partie compris (0,7 % au plus) ; impôt net publié : autre
  définition que les droits simples.
- Le rendement d'un point est statique (aucun comportement) : c'est la grandeur de la source de RDT-IR-T5.
- Les rapports des dixièmes 1 à 4 sont sans objet pour l'impôt (impôt publié presque nul).
- `validation/b10.py` lit l'impôt net dans `data/interim/` (non versionné) : sans ce dossier, la colonne vaut
  `null` ; les autres valeurs viennent des copies versionnées de `validation/donnees/`.
