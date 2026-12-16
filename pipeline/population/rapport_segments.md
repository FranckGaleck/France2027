# Segments de population : effectifs et part du dernier dixième

Produit par `uv run python -m pipeline population` (data-scientist, J1-B0) ; ne pas éditer à la main.
Population : `data/jeu/menages.json` (graine 1), sha256 `9c8ee73a8e33f2ce3c535318dc1d008799f8702ac07fbc7566bc4314a42f17cb`. Définitions :
`pipeline/population/segments.yaml` ; méthode : `pipeline/population/README.md`, section « Segments ».

Le segment est **dérivé** des colonnes existantes (source principale de revenu, composition du foyer,
territoire, dixième national de RFR par part aux bornes publiées de PAR_003) : aucun tirage, aucune
repondération ; poids, RFR et parts sont ceux de la population calée. Aucun impôt n'est calculé.

Dispersion : graines 1 à 30 de la population (même construction que l'ensemble d'IR-REC). « Part » :
Σ poids du segment / Σ poids. « Kish min » : plus petit effectif équivalent (Σw)² / Σw² sur les graines.
« Dernier dixième » : part pondérée des foyers du segment dont le RFR par part est au moins 35 880 €.

| # | Segment | Règle | Foyers synthétiques, graine 1 [min ; max] | Foyers représentés, graine 1 (millions) | Part, graine 1 [q10 ; q90] | Kish min | Dernier dixième, graine 1 (médiane ; max) | R1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Salariés d'outre-mer (`outremer_salaries`) | Territoire d'outre-mer ; source principale salaires. | 132 [125 ; 137] | 0,75 | 1,83 % [1,75 ; 1,83] | 85 | 9,9 % (8,6 ; 10,9) | non |
| 2 | Retraités et autres foyers d'outre-mer (`outremer_retraites_autres`) | Territoire d'outre-mer ; source principale pensions ou autres revenus. | 67 [62 ; 74] | 0,56 | 1,36 % [1,35 ; 1,43] | 46 | 4,5 % (4,5 ; 8,6) | non |
| 3 | Retraités seuls aux revenus modestes (`retraites_seuls_d1_3`) | Métropole ; source principale pensions ; un déclarant ; dixièmes 1 à 3. | 133 [119 ; 156] | 1,33 | 3,23 % [3,05 ; 3,66] | 95 | 0,0 % (0,0 ; 0,0) | non |
| 4 | Retraités seuls aux revenus intermédiaires (`retraites_seuls_d4_6`) | Métropole ; source principale pensions ; un déclarant ; dixièmes 4 à 6. | 236 [223 ; 269] | 2,06 | 4,97 % [4,81 ; 5,47] | 199 | 0,0 % (0,0 ; 0,0) | non |
| 5 | Retraités seuls aux revenus supérieurs (`retraites_seuls_d7_9`) | Métropole ; source principale pensions ; un déclarant ; dixièmes 7 à 9. | 261 [240 ; 273] | 2,52 | 6,10 % [5,71 ; 6,20] | 229 | 0,0 % (0,0 ; 0,0) | non |
| 6 | Couples de retraités aux revenus modestes (`retraites_couples_d1_3`) | Métropole ; source principale pensions ; couple ; dixièmes 1 à 3. | 122 [97 ; 138] | 0,92 | 2,24 % [1,95 ; 2,45] | 80 | 0,0 % (0,0 ; 0,0) | non |
| 7 | Couples de retraités aux revenus intermédiaires (`retraites_couples_d4_6`) | Métropole ; source principale pensions ; couple ; dixièmes 4 à 6. | 130 [106 ; 140] | 1,59 | 3,84 % [3,39 ; 3,91] | 102 | 0,0 % (0,0 ; 0,0) | non |
| 8 | Couples de retraités aux revenus supérieurs (`retraites_couples_d7_9`) | Métropole ; source principale pensions ; couple ; dixièmes 7 à 9. | 117 [109 ; 140] | 1,32 | 3,20 % [3,17 ; 3,66] | 102 | 0,0 % (0,0 ; 0,0) | non |
| 9 | Retraités du dernier dixième de revenu (`retraites_d10`) | Métropole ; source principale pensions ; dixième 10. | 244 [225 ; 262] | 1,12 | 2,72 % [2,56 ; 3,03] | 160 | 100,0 % (100,0 ; 100,0) | oui (critère de revenu au dernier dixième) |
| 10 | Salariés seuls sans enfant des régions, revenus modestes (`salaries_regions_seuls_d1_3`) | Régions hors Île-de-France ; source principale salaires ; un déclarant ; sans enfant ; dixièmes 1 à 3. | 183 [148 ; 189] | 2,18 | 5,27 % [4,86 ; 5,41] | 124 | 0,0 % (0,0 ; 0,0) | non |
| 11 | Salariés seuls sans enfant des régions, revenus intermédiaires (`salaries_regions_seuls_d4_6`) | Régions hors Île-de-France ; source principale salaires ; un déclarant ; sans enfant ; dixièmes 4 à 6. | 323 [320 ; 372] | 3,04 | 7,35 % [7,35 ; 7,91] | 291 | 0,0 % (0,0 ; 0,0) | non |
| 12 | Salariés seuls sans enfant des régions, revenus supérieurs (`salaries_regions_seuls_d7_9`) | Régions hors Île-de-France ; source principale salaires ; un déclarant ; sans enfant ; dixièmes 7 à 9. | 386 [367 ; 407] | 3,68 | 8,89 % [8,70 ; 9,28] | 346 | 0,0 % (0,0 ; 0,0) | non |
| 13 | Parents seuls salariés des régions, revenus modestes (`parents_seuls_regions_d1_3`) | Régions hors Île-de-France ; source principale salaires ; un déclarant ; au moins un enfant ; dixièmes 1 à 3. | 92 [60 ; 95] | 0,83 | 2,00 % [1,52 ; 1,96] | 52 | 0,0 % (0,0 ; 0,0) | non |
| 14 | Parents seuls salariés des régions, revenus intermédiaires et supérieurs (`parents_seuls_regions_d4_9`) | Régions hors Île-de-France ; source principale salaires ; un déclarant ; au moins un enfant ; dixièmes 4 à 9. | 70 [60 ; 80] | 0,76 | 1,83 % [1,66 ; 2,04] | 55 | 0,0 % (0,0 ; 0,0) | non |
| 15 | Couples salariés sans enfant des régions, revenus modestes et intermédiaires (`couples_regions_sans_enfant_d1_6`) | Régions hors Île-de-France ; source principale salaires ; couple ; sans enfant ; dixièmes 1 à 6. | 101 [78 ; 132] | 1,15 | 2,78 % [2,51 ; 3,35] | 72 | 0,0 % (0,0 ; 0,0) | non |
| 16 | Couples salariés sans enfant des régions, revenus supérieurs (`couples_regions_sans_enfant_d7_9`) | Régions hors Île-de-France ; source principale salaires ; couple ; sans enfant ; dixièmes 7 à 9. | 97 [68 ; 99] | 0,99 | 2,38 % [1,67 ; 2,18] | 60 | 0,0 % (0,0 ; 0,0) | non |
| 17 | Familles salariées des régions (un ou deux enfants), revenus modestes (`familles_regions_d1_3`) | Régions hors Île-de-France ; source principale salaires ; couple ; un ou deux enfants ; dixièmes 1 à 3. | 151 [128 ; 169] | 1,11 | 2,69 % [2,50 ; 2,88] | 108 | 0,0 % (0,0 ; 0,0) | non |
| 18 | Familles salariées des régions (un ou deux enfants), revenus intermédiaires (`familles_regions_d4_6`) | Régions hors Île-de-France ; source principale salaires ; couple ; un ou deux enfants ; dixièmes 4 à 6. | 123 [101 ; 143] | 1,21 | 2,92 % [2,68 ; 3,22] | 95 | 0,0 % (0,0 ; 0,0) | non |
| 19 | Familles salariées des régions (un ou deux enfants), revenus supérieurs (`familles_regions_d7_9`) | Régions hors Île-de-France ; source principale salaires ; couple ; un ou deux enfants ; dixièmes 7 à 9. | 113 [101 ; 127] | 1,07 | 2,59 % [2,44 ; 2,85] | 95 | 0,0 % (0,0 ; 0,0) | non |
| 20 | Familles nombreuses salariées des régions (`familles_nombreuses_regions`) | Régions hors Île-de-France ; source principale salaires ; couple ; trois enfants ou plus ; dixièmes 1 à 9. | 92 [71 ; 119] | 0,51 | 1,23 % [1,07 ; 1,44] | 45 | 0,0 % (0,0 ; 0,0) | non |
| 21 | Salariés seuls des régions, dernier dixième de revenu (`salaries_regions_seuls_d10`) | Régions hors Île-de-France ; source principale salaires ; un déclarant ; dixième 10. | 407 [384 ; 423] | 1,31 | 3,17 % [2,95 ; 3,28] | 299 | 100,0 % (100,0 ; 100,0) | oui (critère de revenu au dernier dixième) |
| 22 | Couples salariés des régions, dernier dixième de revenu (`couples_regions_d10`) | Régions hors Île-de-France ; source principale salaires ; couple ; dixième 10. | 93 [79 ; 116] | 0,59 | 1,43 % [1,43 ; 1,72] | 47 | 100,0 % (100,0 ; 100,0) | oui (critère de revenu au dernier dixième) |
| 23 | Salariés seuls d'Île-de-France, revenus modestes et intermédiaires (`salaries_idf_seuls_d1_6`) | Île-de-France ; source principale salaires ; un déclarant ; dixièmes 1 à 6. | 109 [96 ; 113] | 1,52 | 3,68 % [3,44 ; 3,79] | 86 | 0,0 % (0,0 ; 0,0) | non |
| 24 | Salariés seuls d'Île-de-France, revenus supérieurs (`salaries_idf_seuls_d7_9`) | Île-de-France ; source principale salaires ; un déclarant ; dixièmes 7 à 9. | 84 [80 ; 99] | 0,93 | 2,24 % [2,26 ; 2,63] | 77 | 0,0 % (0,0 ; 0,0) | non |
| 25 | Couples salariés d'Île-de-France, hors dernier dixième (`couples_idf_d1_9`) | Île-de-France ; source principale salaires ; couple ; dixièmes 1 à 9. | 156 [147 ; 170] | 1,74 | 4,21 % [4,04 ; 4,48] | 130 | 0,0 % (0,0 ; 0,0) | non |
| 26 | Salariés d'Île-de-France, dernier dixième de revenu (`salaries_idf_d10`) | Île-de-France ; source principale salaires ; dixième 10. | 173 [151 ; 174] | 0,83 | 2,00 % [1,66 ; 1,93] | 76 | 100,0 % (100,0 ; 100,0) | oui (critère de revenu au dernier dixième) |
| 27 | Foyers au revenu très faible ou nul, sans salaire ni pension principal (`autres_revenus_d1`) | Métropole ; source principale autres revenus (ou aucun revenu) ; dixième 1. | 165 [148 ; 183] | 2,24 | 5,41 % [5,23 ; 5,81] | 138 | 0,0 % (0,0 ; 0,0) | non |
| 28 | Indépendants et revenus du patrimoine, revenus modestes (`autres_revenus_d2_3`) | Métropole ; source principale autres revenus ; dixièmes 2 à 3. | 125 [110 ; 147] | 1,58 | 3,82 % [3,51 ; 4,01] | 86 | 0,0 % (0,0 ; 0,0) | non |
| 29 | Indépendants et revenus du patrimoine, revenus intermédiaires et supérieurs (`autres_revenus_d4_9`) | Métropole ; source principale autres revenus ; dixièmes 4 à 9. | 158 [123 ; 187] | 1,41 | 3,40 % [3,31 ; 3,96] | 110 | 0,0 % (0,0 ; 0,0) | non |
| 30 | Indépendants et revenus du patrimoine, dernier dixième de revenu (`autres_revenus_d10`) | Métropole ; source principale autres revenus ; dixième 10. | 357 [344 ; 378] | 0,51 | 1,24 % [1,04 ; 1,30] | 66 | 100,0 % (100,0 ; 100,0) | oui (critère de revenu au dernier dixième) |

Total, graine 1 : 5000 foyers synthétiques, 41,337 millions de foyers représentés
(partition : chaque foyer est dans un et un seul segment). Segments couverts par R1 : 5 sur
30, 10,55 % des foyers représentés à la graine 1 (médiane 10,41 %).

**Lisibilité** (au moins 50 foyers synthétiques et un effectif de Kish d'au
moins 40 sur chaque graine) : tous les segments, sur toutes les graines.

**Couverture par R1** (revue de neutralité, D2 : critère de revenu au dernier dixième, ou plus de
50 % des foyers en poids dans ce dixième) : le champ `couvert_r1` de segments.yaml égale la règle sur chaque graine.
