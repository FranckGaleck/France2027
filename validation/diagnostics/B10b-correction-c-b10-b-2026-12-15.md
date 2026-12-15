# B10b : correction C-B10-b, verdict de la passe unique (2026-12-15, data-scientist, tâche J1-B10b)

- Règles appliquées, fixées avant tout calcul : `validation/preenregistrement/B10-sommet-ir.md` (§ 3 et § 4, C-B10-b),
  `validation/specifications/rendement-d-un-point.yaml` (RDT-IR-T5, gelé dans 585cde6), décision de l'humain du
  2026-12-14 (`validation/decisions.yaml`, ADR 0006 point 32) : une seule reconstruction, **aucune autre passe**.
- Code : commits 512da65 et 31fd29b (marges 7 et 8 dans `pipeline/population/`), interrupteur
  `plan.marges_tranches_quotient` de `pipeline/population/structure_a_priori.yaml`, **laissé à `false`** dans le dépôt.
  Tous les chiffres « après » ci-dessous sont obtenus avec cet interrupteur à `true`, sans autre changement : la
  reconstruction groupée de la phase C retrouvera les mêmes valeurs au bit près si `params.json` et les données ne
  changent pas.
- `data/jeu/menages.json`, `data/jeu/params.json` et les références de déterminisme ne sont **pas** modifiés.
- Sorties complètes : `B10b-biais-sommet-ir.json` (B10 et RDT, même format que B10), `B10b-ir-rec.json` (rapport
  d'IR-REC du runner), `B10b-population.json` (`analyses/c_b10_b_population.py` : marges, contrôles hors impôt,
  poids, avant et après, graine par graine).

## 1. Ce qui a été appliqué, exactement

| Point | Contenu | Origine |
| --- | --- | --- |
| Marges ajoutées | foyers par tranche de quotient R / N (même règle entière que la sortie `tranche_marginale` de FIS-001), tranches 1 à 5 | pré-enregistrement, § 4, C-B10-b |
| Source | `validation/donnees/taux_marginal_2024.json` (copie de `dgfip-ir-taux-marginal`, onglet 2024, colonne « Nombre de foyers ») ; seuils lus dans les libellés et contrôlés contre `params.json` (11 497, 29 315, 83 823, 180 294 €) | registre, déjà présent |
| Tolérances | 2 % pour les tranches 1 à 3 (marge 7), 5 % pour les tranches 4 et 5 (marge 8) | pré-enregistrement, § 4 |
| Non-résidents | le tableau garde environ 89 000 non-résidents (41 426 564 foyers publiés contre 41 337 236 résidents d'IRCOM) : chaque tranche est multipliée par 41 337 236 / 41 426 564 (− 0,22 %) | règle de construction écrite **avant le calcul**, calquée sur la marge 3 d'IR-REC (prorata) ; nécessaire, sinon les marges 7 et 8 contredisent le total des marges 1 et le calage n'a pas de solution |
| Résolution | la tranche dépend de R = RFR − complément, et le partage du complément est résolu avec les poids calés : calage et partage sont répétés (toujours depuis les poids de sondage) jusqu'à ce que le partage ne déplace plus aucun foyer, ou qu'il redonne un classement déjà vu (un foyer au bord d'un seuil) ; les écarts sont ensuite recontrôlés sur le classement final | méthode de calcul, sans paramètre réglé |

Rien d'autre : aucune marge de plus, aucune borne de calage changée (toutes les graines calent dans [0,2 ; 5]), aucune
hypothèse de la structure a priori touchée, aucune grandeur d'impôt lue pendant la construction.

## 2. Population : marges et foyers par tranche (30 graines, médiane [q10 ; q90])

Rapport foyers du modèle / foyers publiés (publié non-résidents compris, comme B10 ; le plafond atteignable est donc
0,998). Avant : population actuelle (mesure du pipeline, identique à celle du moteur dans B10).

| Tranche | Publié | Avant | Classe avant | Après | Classe après |
| --- | --- | --- | --- | --- | --- |
| 0 % | 13 132 148 | 1,043 [1,031 ; 1,057] | négligeable | 0,998 [0,998 ; 0,998] | négligeable |
| 11 % | 20 930 797 | 1,004 [0,991 ; 1,010] | négligeable | 0,998 [0,998 ; 0,998] | négligeable |
| 30 % | 6 868 031 | 0,930 [0,915 ; 0,948] | affiché | 0,998 [0,998 ; 0,998] | négligeable |
| 41 % | 434 112 | **0,611** [0,551 ; 0,670] | injouable | 0,998 [0,998 ; 0,998] | négligeable (par construction) |
| 45 % | 61 476 | **0,448** [0,397 ; 0,562] | injouable | 0,998 [0,998 ; 0,998] | négligeable (par construction) |

```
Foyers par tranche, modèle / publié (médiane, 30 graines)       | = 1,00
          0,0       0,2       0,4       0,6       0,8       1,0 |
 0 %  av  ##################################################|##
      ap  ##################################################|
11 %  av  ##################################################|
      ap  ##################################################|
30 %  av  ##############################################    |
      ap  ##################################################|
41 %  av  ##############################                    |
      ap  ##################################################|
45 %  av  ######################                            |
      ap  ##################################################|
```

Toutes les marges sont tenues sur les 30 graines (écart maximal, toutes graines confondues) : marges 1 à 6 d'IR-REC au
plus 0,016 % (marge 3) ; marge 7 au plus 0,16 % ; marge 8 au plus 0,19 % (un foyer au bord d'un seuil dans les graines
à cycle). Le point fixe demande 3 calages en médiane (de 3 à 9).

Coût en poids : effectif de Kish 3 623 en médiane (avant 3 738), couples 35,7 % (avant 35,8 %).

## 3. Contrôles hors impôt existants : **non tenus**

Règle du pré-enregistrement (§ 4, grandeur de contrôle de C-B10-b) : « contrôles hors impôt existants tenus ». Règle de
verdict de `validation/verdict.py` sur les 30 graines. Mesure du pipeline, identique à celle du moteur (rapport
`B10b-ir-rec.json`).

| Contrôle | Relevé | Tolérance | Avant | Après |
| --- | --- | --- | --- | --- |
| C4 parts moyennes du dernier centième | 1,73 | ± 5 % | 1,704 [1,632 ; 1,765] réussi | **1,484** [1,406 ; 1,540], 0/30 : **échec** |
| C4 parts moyennes du dernier millième | 1,82 | ± 5 % | 1,813 [1,690 ; 1,921] réussi | **1,645** [1,507 ; 1,796], 6/30 : **échec** |
| C3 effectif du dixième 8 | 10 % | ± 1 point | 9,92 [9,49 ; 10,21] réussi | **8,74** [8,44 ; 9,16], 6/30 : **échec** |
| C3 effectif du dixième 9 | 10 % | ± 1 point | 10,18 [9,68 ; 10,49] réussi | **11,02** [10,61 ; 11,38], 14/30 : **échec** |
| C3 RFR par part du dixième 9 | 31,02 k€ | ± 3 % | 31,63 [31,44 ; 31,88] réussi | **32,10** [31,97 ; 32,22], 3/30 : **échec** |
| C3 RFR par part du dixième 2 | 5,03 k€ | ± 3 % | 5,27 [5,19 ; 5,39] échec | 5,16 [5,06 ; 5,28], 17/30 : réussi |
| Contrôle du sommet S | 50 à 73 % | — | 60,93 % [59,34 ; 61,87] tenu | 59,90 % [58,75 ; 61,24] tenu |
| C2 complément de RFR | 145,0 Md€ | ± 2 % | 145,60 réussi | 144,65 réussi |
| Segments lisibles sur les 30 graines | — | ≥ 50 foyers, Kish ≥ 40 | tous | `couples_regions_d10` sous le seuil sur 3 graines (2, 9, 24 : Kish de 36,0 à 39,97) ; lisible sur la graine 1 |

Les autres contrôles C2 à C4 restent réussis. **Lecture** : le calage atteint les foyers des tranches à 41 % et 45 %
en déplaçant le poids, à RFR donné (marges 2 et 3), vers des foyers à moins de parts, dont le quotient est plus haut.
Les parts du dernier centième tombent de 14 % sous la valeur publiée (PAR_003), et les dixièmes 8 et 9 se déforment.
Le biais n'est pas retiré : il passe des foyers par tranche aux parts du sommet. **Selon sa propre règle, C-B10-b est
en échec.**

## 4. IR-REC (verdict sans autre passe)

| | Médiane | Intervalle à 80 % | Graine 1 | Cible | Verdict |
| --- | --- | --- | --- | --- | --- |
| Avant (J1, 2026-12-14) | 94,070 Md€ | 93,651 à 94,511 | 94,489 | 94,979 à 100,854 | échec |
| **Après C-B10-b** | **95,337 Md€ (− 2,6 %)** | **94,965 à 95,761** | 95,032 | 94,979 à 100,854 | **réussi** |

Ce vert n'est pas une validation. Les cinq témoins d'IR-REC sont devenus des marges : ils sont « dans la fourchette » par
construction (− 0,2 %, l'écart des non-résidents), et le pré-enregistrement écrit que la correction « retire aux
témoins leur valeur de vérification ». Répartitions informatives : Île-de-France − 15,4 % (avant − 16,8 %) ; dixième 10
− 8,3 % d'impôt par part ; dixième 8 − 3,0 % et dixième 9 + 4,7 % d'impôt par part (rapport du runner). Selon la décision
de l'humain, ce verdict ne donne lieu à aucune autre passe. Pour qu'il devienne le verdict officiel d'IR-REC, il faut
encore la nouvelle version d'`IR-REC.yaml` (voir § 8).

## 5. IR-2020 (gelé) : **non évalué**

`validation/runner.py --episode IR-2020` rend « non évalué » : aucun évaluateur. Les préalables 1, 2, 4 et 5 de
l'épisode (paramètres légaux de 2020 dans `params/millesimes/2020/`, paquet `validation/paquets/2020/params.json`,
structure a priori de 2020, évaluateur) ne sont pas livrés (ADR 0005, étapes 1 à 4). La validation par IR-2020 prévue
par le pré-enregistrement est donc impossible aujourd'hui. Question de procédure à trancher **avant** le premier calcul
de 2020 (econometre, manager) : la définition gelée d'IR-2020 impose « les mêmes règles de calage » que la population
de 2024. Si C-B10-b est adoptée, la population de 2020 serait calée sur `taux_marginal_2020.json`, c'est-à-dire sur les
cinq témoins d'IR-2020. Le code le permet (un interrupteur par structure de millésime), mais ce choix ne m'appartient pas.

## 6. RDT-IR-T5 (rendement d'un point à 45 %, fourchette gelée 99 à 189 M€) : **échec**

| | + 1 point : médiane [q10 ; q90] | − 1 point | Asymétrie | Verdict |
| --- | --- | --- | --- | --- |
| Avant | 59,3 M€ [51,8 ; 64,6] | 59,3 M€ | 0,0 % | échec |
| **Après** | **69,1 M€ [55,9 ; 74,7]** | 69,1 M€ | 0,0 % | **échec** |

Il y a deux fois plus de foyers à 45 % (27 526 → 61 343), mais le rendement ne gagne que 17 %. Les foyers ajoutés sont
proches du seuil : leur revenu au-delà de 180 294 € par part est faible. Le RFR de la tranche passe de 29,0 à 39,9 Md€,
ses droits simples de 4,05 à 6,61 Md€ (impôt net publié 12,54 Md€, autre définition). C'est cohérent avec le biais
connu du complément de RFR trop concentré au sommet (`pipeline/population/README.md`, « Biais connus ») : R est trop
bas par rapport au RFR chez les plus hauts revenus, et un calage des poids ne peut pas changer la part de R dans le RFR
d'un foyer. C'est une interprétation, que ce calcul ne teste pas.

## 7. B10 complet (`validation/b10.py`, 30 graines)

Rendement d'un point (+ 1 point, médiane, M€) : 11 % 4 450 (avant 4 506) ; 30 % 1 818 (1 848) ; 41 % 257 (210) ; 45 %
69 (59). RDT-IR-T2 : 4,45 Md€ pour 1,17 à 3,07 Md€, **échec** (avant 4,51). Impôt total : 0,974 de la cible (avant 0,961).

Impôt par dixième (modèle / publié, médiane [q10 ; q90]) :

| Dixième | Avant | Après |
| --- | --- | --- |
| 6 | 0,901 [0,863 ; 0,977] | 0,911 [0,867 ; 0,976] |
| 7 | 1,024 [0,970 ; 1,081] | 1,012 [0,964 ; 1,051] |
| 8 | 0,978 [0,920 ; 1,016] | **0,852** [0,802 ; 0,888] |
| 9 | 1,026 [0,960 ; 1,060] | **1,152** [1,103 ; 1,199] |
| 10 | 0,946 [0,925 ; 0,959] | 0,948 [0,928 ; 0,965] |

Impôt par territoire : Île-de-France 0,846 [0,826 ; 0,872] (avant 0,832) ; les huit territoires surimposés le restent
(Centre-Val de Loire 1,133, Pays de la Loire 1,138, Bretagne 1,129, Normandie 1,110…). L'écart régional de la carte n'est
pas réduit. Les dixièmes 8 et 9, justes avant la correction, deviennent « affichés » (− 15 % et + 15 %).

## 8. Ce qui peut s'ouvrir (règles gelées, § 3 du pré-enregistrement et règle de la CI)

| Taux | Foyers (classe) | Contrôle de rendement | Conclusion |
| --- | --- | --- | --- |
| 11 % | 0,998 (négligeable) | RDT-IR-T2 **échec** (référence composite, règle de nouvelle référence en cours dans `decisions.yaml`) | **fermé** |
| 30 % | 0,998 (négligeable ; avant 0,930, affiché) | RDT-IR-T3 **non évaluable** (aucune référence gelée) | **fermé** |
| 41 % | 0,998 (négligeable par construction : c'est une marge) | RDT-IR-T4 **non évaluable** | **fermé** |
| 45 % | 0,998 (négligeable par construction) | RDT-IR-T5 **échec** (69 M€ pour 99 à 189) | **fermé** |

**Aucun taux du barème ne s'ouvre.** Pour 41 % et 45 %, la classe « négligeable » n'apporte plus rien : la grandeur
est calée. Le seul contrôle indépendant disponible (RDT-IR-T5) échoue, et C-B10-b échoue aussi à son propre contrôle de
population (§ 3). Pour 11 % et 30 %, la population n'a jamais été en cause : ce qui manque, c'est une référence de
rendement (B10, § 6).

Avis (la décision revient à l'humain et au manager) : adopter C-B10-b dans la reconstruction groupée n'ouvre aucun taux.
Cela ajouterait des biais nouveaux et chiffrés : parts du dernier centième à − 14 %, impôt des dixièmes 8 et 9 à − 15 %
et + 15 %, un segment illisible sur 3 graines sur 30. En contrepartie, IR-REC passe au vert, sans valeur de
validation. Je recommande de laisser l'interrupteur à `false`. Le code reste prêt si la décision est contraire.

## 9. Besoins relayés (hors de mon périmètre)

- **econometre** : si C-B10-b est adoptée, il faut une nouvelle version d'`validation/episodes/IR-REC.yaml`, où les témoins
  par taux marginal deviennent des marges 7 et 8, avec leurs tolérances et la règle du prorata. Il faut aussi trancher la
  question du § 5 pour IR-2020.
- **data-engineer** : `validation/donnees/taux_marginal_2024.json` porte `"usage": "témoins"`. Le champ passe à
  « marges » si C-B10-b est adoptée.
- **qa** (reconstruction groupée, si adoption) : passer `plan.marges_tranches_quotient` à `true`, puis lancer
  `uv run python -m pipeline population`, qui régénère `menages.json`, `rapport_calage.md` et `rapport_segments.md`.
  Régénérer ensuite `banc_j0.json` et `params.json` dans le même commit. Les tests de `tests/pipeline/test_population.py`
  suivent déjà l'interrupteur. Le segment `couples_regions_d10` devra être revu (fusion selon la règle de
  `segments.yaml`).

## 10. Limites

- Mesures statiques, sans comportement, comme B10 et RDT-IR-T5.
- Le prorata des non-résidents est une hypothèse de construction. Les placer tous dans la tranche à 0 %, comme le
  suggère la note d'IR-REC, ne changerait les cibles des tranches 4 et 5 que de 0,22 %.
- Les foyers publiés par tranche comprennent une partie des non-résidents ; l'impôt net publié par tranche est d'une
  autre définition.
