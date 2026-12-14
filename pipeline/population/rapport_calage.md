# Rapport de calage de la population synthétique (graine 1, millésime 2024)

Produit par `uv run python -m pipeline population` (data-scientist, J0-T9) ; ne pas éditer à la main.
Fichier : `data/jeu/menages.json`, sha256 `074916899f0d372e918bb75e27089261fee9df6ee141d2c2a68736065f7da279`.
Méthode : `pipeline/population/README.md`. Marges : `validation/episodes/IR-REC.yaml` (gelé), appliquées
telles quelles ; l'impôt n'entre dans aucune marge (ADR 0002-D3). Les témoins par taux marginal ne
peuvent être comparés qu'avec FIS-001 (T12) : aucun ajustement n'en est tiré.

## Écarts par marge

Écart relatif maximal des poids calés (arrondis au centième) aux cibles ; marge 6 : écart relatif des parts
moyennes du dixième à la valeur publiée.

| Marge | Contraintes | Écart maximal | Tolérance | Contrainte la plus éloignée |
| --- | --- | --- | --- | --- |
| 1. `foyers_territoire_tranche_rfr` | 112 | 0,000215 % | 1 % | FRM, tranche 2 |
| 2. `rfr_territoire_tranche_rfr` | 112 | 0,000835 % | 1 % | FR1, tranche 8 |
| 3. `hauts_revenus_national` | 36 | 0,019093 % | 5 % | RFR 7 000 001 à 8 000 000 € |
| 4. `salaires_territoire` | 28 | 0,000017 % | 2 % | FRF salaires |
| 5. `pensions_territoire` | 28 | 0,000024 % | 2 % | FRM foyers pensionnés |
| 6. `parts_par_dixieme_rfr_par_part` | 9 | -0,000001 % | 2 % | dixième 8 |

## Fusions de cellules (règle gelée : moins de 10 foyers synthétiques)

Aucune : chaque cellule territoire × tranche compte au moins 10 foyers synthétiques.

## Poids

| Indicateur | Valeur |
| --- | --- |
| Foyers synthétiques (un par ménage) | 5000 (dont 555 au-delà de 100 000 € de RFR) |
| Foyers représentés (somme des poids) | 41 337 236 |
| Poids minimal | 1,05 |
| Poids maximal | 27 915,10 |
| Poids moyen | 8 267,4 |
| Coefficient de variation des poids | 0,578 |
| Effectif équivalent de Kish (Σw)² / Σw² | 3 748 |
| Rapport poids calé / poids de sondage : min, max | 0,200 ; 5,000 |
| Strates du plan de sondage | 270 |
| Écart maximal du RFR recalculé à sa cible de tirage (marches de l'abattement d'âge) | 2 702 € |

Calage logit borné, essais successifs : bornes [0.2, 5.0] : convergé en 13 itérations.

## Structure a priori après calage (informatif, hors marges)

Parts pondérées de la population calée, comparées aux relevés de la déclaration n° 2042 (revenus 2024,
champ national, non-résidents compris) qui ont servi de structure a priori. Aucun calage sur ces grandeurs.

| Grandeur | Population calée | Relevé 2042 |
| --- | --- | --- |
| couples | 34,8 % | 31,4 % |
| veufs | 8,5 % | 9,2 % |
| divorcés | 15,8 % | 16,4 % |
| case T | 5,3 % | 4,7 % |
| case L | 3,6 % | 3,3 % |
| enfants à charge par foyer | 0,421 | 0,412 |
| parts moyennes (tous foyers) | 1,627 | 1,630 |
| déclarant 2 salarié | 16,7 % | 15,4 % |
| déclarant 2 pensionné | 12,2 % | 10,4 % |
| complément de RFR (Md€) | 92,999 | 94,956 |

La ligne « parts moyennes » compare à la moyenne nationale publiée (1,63, tableau PAR_003, onglet a2024,
non-résidents compris), qui n'est pas une marge.

## Détail des marges 3 à 6

| Marge | Contrainte | Cible | Obtenu | Écart |
| --- | --- | --- | --- | --- |
| 3 | foyers 100 001 à 200 000 € | 1 107 282,98 | 1 107 282,94 | -0,000003 % |
| 3 | RFR 100 001 à 200 000 € | 144 638 556 190,83 | 144 638 551 262,22 | -0,000003 % |
| 3 | foyers 200 001 à 300 000 € | 162 173,43 | 162 173,41 | -0,000014 % |
| 3 | RFR 200 001 à 300 000 € | 38 676 005 354,61 | 38 675 998 884,03 | -0,000017 % |
| 3 | foyers 300 001 à 400 000 € | 54 052,52 | 54 052,51 | -0,000013 % |
| 3 | RFR 300 001 à 400 000 € | 18 469 615 816,78 | 18 469 613 928,91 | -0,000010 % |
| 3 | foyers 400 001 à 500 000 € | 26 542,34 | 26 542,33 | -0,000052 % |
| 3 | RFR 400 001 à 500 000 € | 11 783 097 457,50 | 11 783 091 256,38 | -0,000053 % |
| 3 | foyers 500 001 à 600 000 € | 14 413,21 | 14 413,22 | 0,000067 % |
| 3 | RFR 500 001 à 600 000 € | 7 834 777 998,58 | 7 834 783 258,58 | 0,000067 % |
| 3 | foyers 600 001 à 700 000 € | 8 483,15 | 8 483,16 | 0,000152 % |
| 3 | RFR 600 001 à 700 000 € | 5 465 855 939,01 | 5 465 864 029,17 | 0,000148 % |
| 3 | foyers 700 001 à 800 000 € | 5 763,30 | 5 763,31 | 0,000193 % |
| 3 | RFR 700 001 à 800 000 € | 4 292 443 530,71 | 4 292 451 563,76 | 0,000187 % |
| 3 | foyers 800 001 à 900 000 € | 4 111,54 | 4 111,55 | 0,000316 % |
| 3 | RFR 800 001 à 900 000 € | 3 474 352 533,19 | 3 474 363 794,46 | 0,000324 % |
| 3 | foyers 900 001 à 1 000 000 € | 2 970,99 | 2 970,98 | -0,000253 % |
| 3 | RFR 900 001 à 1 000 000 € | 2 804 887 269,63 | 2 804 880 379,35 | -0,000246 % |
| 3 | foyers 1 000 001 à 2 000 000 € | 11 393,58 | 11 393,56 | -0,000204 % |
| 3 | RFR 1 000 001 à 2 000 000 € | 15 359 702 690,22 | 15 359 672 956,29 | -0,000194 % |
| 3 | foyers 2 000 001 à 3 000 000 € | 2 976,94 | 2 976,95 | 0,000222 % |
| 3 | RFR 2 000 001 à 3 000 000 € | 7 156 801 591,70 | 7 156 821 505,13 | 0,000278 % |
| 3 | foyers 3 000 001 à 4 000 000 € | 1 328,16 | 1 328,18 | 0,001546 % |
| 3 | RFR 3 000 001 à 4 000 000 € | 4 533 541 208,72 | 4 533 608 460,32 | 0,001483 % |
| 3 | foyers 4 000 001 à 5 000 000 € | 675,99 | 675,99 | -0,000219 % |
| 3 | RFR 4 000 001 à 5 000 000 € | 2 993 519 365,29 | 2 993 511 030,28 | -0,000278 % |
| 3 | foyers 5 000 001 à 6 000 000 € | 451,65 | 451,65 | -0,000804 % |
| 3 | RFR 5 000 001 à 6 000 000 € | 2 452 196 766,76 | 2 452 178 257,51 | -0,000755 % |
| 3 | foyers 6 000 001 à 7 000 000 € | 295,81 | 295,79 | -0,006191 % |
| 3 | RFR 6 000 001 à 7 000 000 € | 1 909 916 216,40 | 1 909 798 438,81 | -0,006167 % |
| 3 | foyers 7 000 001 à 8 000 000 € | 178,68 | 178,71 | 0,018938 % |
| 3 | RFR 7 000 001 à 8 000 000 € | 1 323 895 196,63 | 1 324 147 974,52 | 0,019093 % |
| 3 | foyers 8 000 001 à 9 000 000 € | 155,85 | 155,83 | -0,009830 % |
| 3 | RFR 8 000 001 à 9 000 000 € | 1 313 486 806,11 | 1 313 357 000,15 | -0,009883 % |
| 3 | foyers 9 000 001 € et plus | 689,89 | 689,94 | 0,007463 % |
| 3 | RFR 9 000 001 € et plus | 16 533 114 746,32 | 16 534 225 149,96 | 0,006716 % |
| 4 | FR1 foyers salariés | 5 331 058,00 | 5 331 058,12 | 0,000002 % |
| 4 | FR1 salaires | 229 068 732 384,00 | 229 068 759 755,98 | 0,000012 % |
| 5 | FR1 foyers pensionnés | 1 854 589,00 | 1 854 588,98 | -0,000001 % |
| 5 | FR1 pensions | 59 391 333 397,00 | 59 391 334 995,55 | 0,000003 % |
| 4 | FRB foyers salariés | 961 855,00 | 961 854,99 | -0,000001 % |
| 4 | FRB salaires | 31 353 575 996,00 | 31 353 575 751,61 | -0,000001 % |
| 5 | FRB foyers pensionnés | 592 687,00 | 592 687,00 | 0,000000 % |
| 5 | FRB pensions | 16 399 427 559,00 | 16 399 428 321,93 | 0,000005 % |
| 4 | FRC foyers salariés | 1 022 346,00 | 1 022 345,99 | -0,000001 % |
| 4 | FRC salaires | 34 327 933 848,00 | 34 327 932 739,20 | -0,000003 % |
| 5 | FRC foyers pensionnés | 666 093,00 | 666 092,93 | -0,000011 % |
| 5 | FRC pensions | 17 853 467 822,00 | 17 853 466 409,88 | -0,000008 % |
| 4 | FRD foyers salariés | 1 232 781,00 | 1 232 781,03 | 0,000002 % |
| 4 | FRD salaires | 39 791 416 382,00 | 39 791 413 536,41 | -0,000007 % |
| 5 | FRD foyers pensionnés | 764 848,00 | 764 848,03 | 0,000004 % |
| 5 | FRD pensions | 20 750 385 348,00 | 20 750 386 384,90 | 0,000005 % |
| 4 | FRE foyers salariés | 2 197 973,00 | 2 197 973,02 | 0,000001 % |
| 4 | FRE salaires | 70 388 022 188,00 | 70 388 020 507,36 | -0,000002 % |
| 5 | FRE foyers pensionnés | 1 183 145,00 | 1 183 145,03 | 0,000003 % |
| 5 | FRE pensions | 30 388 483 334,00 | 30 388 484 042,06 | 0,000002 % |
| 4 | FRF foyers salariés | 2 066 058,00 | 2 066 057,98 | -0,000001 % |
| 4 | FRF salaires | 72 292 536 081,00 | 72 292 548 716,07 | 0,000017 % |
| 5 | FRF foyers pensionnés | 1 182 251,00 | 1 182 250,97 | -0,000003 % |
| 5 | FRF pensions | 32 416 065 149,00 | 32 416 064 986,03 | -0,000001 % |
| 4 | FRG foyers salariés | 1 471 830,00 | 1 471 830,00 | 0,000000 % |
| 4 | FRG salaires | 49 717 167 523,00 | 49 717 159 507,19 | -0,000016 % |
| 5 | FRG foyers pensionnés | 848 152,00 | 848 152,02 | 0,000002 % |
| 5 | FRG pensions | 23 555 022 646,00 | 23 555 023 343,97 | 0,000003 % |
| 4 | FRH foyers salariés | 1 282 681,00 | 1 282 680,95 | -0,000004 % |
| 4 | FRH salaires | 42 336 821 560,00 | 42 336 820 748,96 | -0,000002 % |
| 5 | FRH foyers pensionnés | 827 240,00 | 827 240,03 | 0,000004 % |
| 5 | FRH pensions | 23 366 037 621,00 | 23 366 038 184,13 | 0,000002 % |
| 4 | FRI foyers salariés | 2 313 183,00 | 2 313 183,00 | 0,000000 % |
| 4 | FRI salaires | 73 235 365 147,00 | 73 235 364 246,11 | -0,000001 % |
| 5 | FRI foyers pensionnés | 1 520 906,00 | 1 520 905,96 | -0,000003 % |
| 5 | FRI pensions | 41 463 883 096,00 | 41 463 880 894,60 | -0,000005 % |
| 4 | FRJ foyers salariés | 2 300 487,00 | 2 300 486,94 | -0,000003 % |
| 4 | FRJ salaires | 71 090 426 687,00 | 71 090 427 485,00 | 0,000001 % |
| 5 | FRJ foyers pensionnés | 1 429 348,00 | 1 429 347,97 | -0,000002 % |
| 5 | FRJ pensions | 37 482 161 057,00 | 37 482 159 766,64 | -0,000003 % |
| 4 | FRK foyers salariés | 3 189 228,00 | 3 189 228,02 | 0,000001 % |
| 4 | FRK salaires | 118 403 848 307,00 | 118 403 861 490,23 | 0,000011 % |
| 5 | FRK foyers pensionnés | 1 691 846,00 | 1 691 845,98 | -0,000001 % |
| 5 | FRK pensions | 47 143 251 286,00 | 47 143 249 395,45 | -0,000004 % |
| 4 | FRL foyers salariés | 2 073 556,00 | 2 073 556,06 | 0,000003 % |
| 4 | FRL salaires | 68 736 516 307,00 | 68 736 522 846,75 | 0,000010 % |
| 5 | FRL foyers pensionnés | 1 228 493,00 | 1 228 492,97 | -0,000002 % |
| 5 | FRL pensions | 33 311 251 399,00 | 33 311 249 747,96 | -0,000005 % |
| 4 | FRM foyers salariés | 131 813,00 | 131 812,98 | -0,000015 % |
| 4 | FRM salaires | 4 045 959 105,00 | 4 045 958 696,81 | -0,000010 % |
| 5 | FRM foyers pensionnés | 82 505,00 | 82 505,02 | 0,000024 % |
| 5 | FRM pensions | 2 025 397 568,00 | 2 025 397 735,57 | 0,000008 % |
| 4 | FRY foyers salariés | 781 569,00 | 781 569,06 | 0,000008 % |
| 4 | FRY salaires | 22 601 242 927,00 | 22 601 245 527,77 | 0,000012 % |
| 5 | FRY foyers pensionnés | 301 934,00 | 301 934,02 | 0,000007 % |
| 5 | FRY pensions | 6 139 606 205,00 | 6 139 606 489,36 | 0,000005 % |
| 6 | dixième 2 | 1,86 | 1,86 | -0,000001 % |
| 6 | dixième 3 | 1,74 | 1,74 | -0,000001 % |
| 6 | dixième 4 | 1,67 | 1,67 | -0,000001 % |
| 6 | dixième 5 | 1,70 | 1,70 | -0,000001 % |
| 6 | dixième 6 | 1,59 | 1,59 | -0,000000 % |
| 6 | dixième 7 | 1,55 | 1,55 | 0,000000 % |
| 6 | dixième 8 | 1,55 | 1,55 | -0,000001 % |
| 6 | dixième 9 | 1,55 | 1,55 | -0,000000 % |
| 6 | dixième 10 | 1,60 | 1,60 | 0,000001 % |

Niveaux résolus de la structure a priori (voir structure_a_priori.yaml) : niveau_couple = -0,5654 ; niveau_veuf = 0,0415 ; p_enfant_couple_non_retraite = 0,6937 ; p_enfant_seul_non_retraite = 0,1169 ; niveau_case_l = 0,0247 ; p_declarant2_salaires = 0,6953 ; p_declarant2_pensions = 0,9347 ; niveau_complement = 2,1815.
