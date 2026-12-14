# Rapport de validation économique — ab2c4dfad224

Produit par `make valider` (`validation/runner.py`) ; ne pas éditer à la main. Règle de verdict : `docs/spec/60-validation.md` (médiane de l'ensemble dans la fourchette et intervalle à 80 % qui la recoupe ; quantiles empiriques, interpolation linéaire).

- Commit : `ab2c4dfad224`
- Jalon courant : 0
- Moteur : 0.1.0
- Graines : 1 à 30 (30 populations)

## Synthèse

| Épisode | Usage | Cible | Médiane | Intervalle à 80 % | Graine 1 | Verdict | Décision écrite |
| --- | --- | --- | --- | --- | --- | --- | --- |
| IR-REC | calibrage | 94,979 à 100,854 Md€ | 94,070 | 93,651 à 94,511 | 94,489 | **échec** | docs/adr/0002-consignes-j0.md (décision 16) ; validation/diagnostics/IR-REC-2026-12-14.md |

Conclusion : **échec couvert par décision écrite (IR-REC)**

## IR-REC — Recettes de l'impôt sur le revenu à l'état initial

Grandeur : Impôt au barème (droits simples) des foyers fiscaux résidents, revenus 2024, et sa répartition informative par dixième de RFR par part.

Usage : calibrage (jalon 0). IR-REC est un contrôle comptable du barème et de la population, pas une validation indépendante : la population est calée sur les revenus et les parts qui déterminent l'essentiel de l'impôt au barème (ADR 0002-D3). Seul le total est bloquant ; témoins et répartitions sont informatifs au J0 (ADR 0002-D2).

| Cible | Médiane | Intervalle à 80 % | Min. – max. | Graine 1 (population versionnée) | Verdict |
| --- | --- | --- | --- | --- | --- |
| 94,979 à 100,854 Md€ (centrale 97,917) | 94,070 Md€ (-3,9 %) | 93,651 à 94,511 Md€ | 92,824 – 94,803 | 94,489 Md€ | **échec** |

Ensemble : 30 populations, graines 1 à 30 (`pipeline.population.construire`), moteur créé avec la même graine, état initial. Médiane dans la fourchette : non ; intervalle à 80 % qui la recoupe : non. Population versionnée reproduite à l'octet par le pipeline (graine 1) : oui. Écart maximal entre l'agrégat national du moteur et la somme pondérée des foyers : 0,00 €.

### Témoins : foyers par tranche marginale (hors calage, informatifs au J0)

Classement par le quotient R / N (sortie `tranche_marginale` de FIS-001). Publié : tableau du taux marginal, onglet 2024 (non-résidents en partie compris, voir l'épisode).

| Témoin | Tranche | Publié | Fourchette gelée | Médiane | Intervalle à 80 % | Écart médiane | Graine 1 | Droits simples de la tranche (médiane) | Statut |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `foyers_taux_marginal_0` | 1 (0 %) | 13 132 148 | 12 475 541 à 13 788 755 | 13 694 747 | 13 537 916 à 13 876 305 | +4,3 % | 13 943 176 | 0,00 Md€ | dans la fourchette |
| `foyers_taux_marginal_11` | 2 (11 %) | 20 930 797 | 19 884 257 à 21 977 337 | 21 005 779 | 20 742 493 à 21 140 010 | +0,4 % | 20 634 475 | 21,52 Md€ | dans la fourchette |
| `foyers_taux_marginal_30` | 3 (30 %) | 6 868 031 | 6 387 269 à 7 348 793 | 6 384 324 | 6 284 195 à 6 514 271 | -7,0 % | 6 451 633 | 58,02 Md€ | hors fourchette |
| `foyers_taux_marginal_41` | 4 (41 %) | 434 112 | 390 701 à 477 523 | 265 141 | 239 390 à 291 043 | -38,9 % | 267 067 | 10,47 Md€ | hors fourchette |
| `foyers_taux_marginal_45` | 5 (45 %) | 61 476 | 52 255 à 70 697 | 27 526 | 24 413 à 34 557 | -55,2 % | 40 885 | 4,05 Md€ | hors fourchette |

### Répartition informative par territoire (impôt au barème, tableaux PAR_003 régionaux)

| Territoire | Publié (Md€) | Médiane (Md€) | Intervalle à 80 % | Écart médiane | Graine 1 |
| --- | --- | --- | --- | --- | --- |
| FR1 | 32,880 | 27,360 | 26,624 à 27,843 | -16,8 % | 27,492 |
| FRB | 2,669 | 3,027 | 2,881 à 3,253 | +13,4 % | 3,076 |
| FRC | 3,105 | 3,254 | 3,106 à 3,423 | +4,8 % | 3,328 |
| FRD | 3,410 | 3,752 | 3,492 à 3,924 | +10,0 % | 3,797 |
| FRE | 5,722 | 6,036 | 5,800 à 6,245 | +5,5 % | 6,053 |
| FRF | 7,130 | 6,897 | 6,740 à 7,169 | -3,3 % | 7,035 |
| FRG | 4,010 | 4,534 | 4,351 à 4,799 | +13,1 % | 4,793 |
| FRH | 3,792 | 4,265 | 4,062 à 4,440 | +12,5 % | 4,191 |
| FRI | 6,880 | 7,182 | 6,797 à 7,370 | +4,4 % | 7,039 |
| FRJ | 6,581 | 6,795 | 6,506 à 7,133 | +3,3 % | 6,898 |
| FRK | 12,168 | 11,997 | 11,607 à 12,295 | -1,4 % | 11,379 |
| FRL | 7,700 | 7,218 | 6,908 à 7,694 | -6,3 % | 7,368 |
| FRM | 0,428 | 0,459 | 0,405 à 0,506 | +7,1 % | 0,514 |
| FRY | 1,442 | 1,374 | 1,272 à 1,527 | -4,7 % | 1,526 |

### Répartition informative par dixième national de RFR par part (PAR_003 national, onglet a2024)

Bornes publiées (k€ de RFR par part, arrondies à 10 €), non-résidents compris dans le tableau publié : chaque dixième publié contient 10 % des foyers. Médianes de l'ensemble. La colonne des parts est une marge de calage (marge 6) ; celle de l'impôt est informative (même tableau, pas un test indépendant).

| Dixième | Bornes (k€/part) | Part des foyers | Parts publiées | Parts modèle | Impôt par part publié (€) | Impôt par part modèle (€) | Écart | RFR par part modèle (€) | Complément par part modèle (€) | Impôt du dixième modèle (Md€) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | — – 1,97 | 10,5 % | 1,53 | 1,50 | 10 | 0 | -100,0 % | 398 | 12 | 0,00 |
| 2 | 1,97 – 7,64 | 9,1 % | 1,86 | 1,86 | 10 | 0 | -100,0 % | 5 391 | 208 | 0,00 |
| 3 | 7,64 – 11,25 | 10,9 % | 1,74 | 1,74 | 0 | 0 | — | 9 499 | 353 | 0,00 |
| 4 | 11,25 – 14,13 | 9,8 % | 1,67 | 1,67 | 0 | 0 | — | 12 675 | 474 | 0,00 |
| 5 | 14,13 – 16,88 | 9,2 % | 1,70 | 1,70 | 60 | 45 | -25,3 % | 15 487 | 614 | 0,29 |
| 6 | 16,88 – 19,60 | 9,5 % | 1,59 | 1,59 | 300 | 287 | -4,3 % | 18 210 | 759 | 1,78 |
| 7 | 19,60 – 22,77 | 10,5 % | 1,55 | 1,55 | 710 | 698 | -1,7 % | 21 089 | 861 | 4,67 |
| 8 | 22,77 – 27,31 | 9,9 % | 1,55 | 1,55 | 1 290 | 1 271 | -1,5 % | 24 800 | 1 143 | 8,10 |
| 9 | 27,31 – 35,88 | 10,2 % | 1,55 | 1,55 | 2 510 | 2 527 | +0,7 % | 31 037 | 1 441 | 16,53 |
| 10 | 35,88 – — | 10,7 % | 1,60 | 1,60 | 10 050 | 8 949 | -11,0 % | 64 741 | 15 122 | 63,05 |

### Grandeurs hors impôt de la population (diagnostic)

| Grandeur | Publié | Médiane | Intervalle à 80 % | Écart médiane | Graine 1 | Référence |
| --- | --- | --- | --- | --- | --- | --- |
| Foyers représentés | 41 337 236 foyers | 41 337 236 foyers | 41 337 236 à 41 337 236 | +0,00 % | 41 337 236 | IRCOM 2025, foyers résidents (marge 1, calée) |
| Revenu fiscal de référence | 1 367,900 Md€ | 1 367,901 Md€ | 1 367,900 à 1 367,901 | +0,00 % | 1 367,900 | IRCOM 2025, RFR des résidents (marge 2, calée) |
| Salaires au sens d'IRCOM (imposables + S1, S2, S4, S5) | 927,390 Md€ | 927,390 Md€ | 927,390 à 927,390 | +0,00 % | 927,390 | IRCOM 2025, salaires des résidents (marge 4, calée sur salaires imposables + S1, S2, S4, S5) |
| Salaires imposables (déclarants 1 et 2) | — | 899,680 Md€ | 899,680 à 899,681 | — | 899,681 | salaires imposables passés à FIS-001 (annexe FIS-001-rfr, § 7, règle 2) |
| Pensions (déclarants 1 et 2) | 391,686 Md€ | 391,686 Md€ | 391,686 à 391,686 | -0,00 % | 391,686 | IRCOM 2025, pensions des résidents (marge 5, calée) |
| Complément de RFR (RFR − R) | 144,998 Md€ | 145,604 Md€ | 145,449 à 145,775 | +0,42 % | 145,592 | déclaration n° 2042, groupes S1 à E1 de l'annexe FIS-001-rfr × coefficients, part des non-résidents retirée (structure a priori contrôlée, non calée) |
| Revenu net imposable (R) | — | 1 222,297 Md€ | 1 222,126 à 1 222,452 | — | 1 222,308 | aucun total publié dans les copies hors ligne |
| Autres revenus nets (résidu) | — | 70,450 Md€ | 69,989 à 71,146 | — | 70,261 | résidu de construction, sans total publié |
| Parts moyennes par foyer | — | 1,628 parts | 1,622 à 1,632 | — | 1,631 | PAR_003 national : 1,63 (non-résidents compris), hors copies hors ligne |

Foyers à droits simples positifs (médiane) : 20 860 432 (intervalle à 80 % : 20 713 095 à 20 992 402). Aucun total publié de cette grandeur ; IRCOM compte 19 555 809 foyers résidents à impôt net positif, après réductions et crédits : autre définition, informative.

### Contrôles hors impôt des corrections C2 à C4 (structure de la population, ni marges ni témoins)

Tolérances fixées par `validation/diagnostics/IR-REC-2026-12-14.md` avant la correction. Mesures sur les sorties du moteur (RFR, parts) et les colonnes du fichier ; relevés de `validation/donnees/` (`decl2042_cases.json` avec les coefficients de l'annexe `docs/mecanismes/annexes/FIS-001-rfr.md`, `par003_rfr_dixiemes.json`, `ircom_regions.json`). Effectif égal : déciles du modèle à poids égal.

| Code | Contrôle | Relevé | Médiane | Intervalle à 80 % | Tolérance | Tirages dans la tolérance | Médiane dans la tolérance |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C2 | complément de RFR des résidents (Σ poids × complément) | 144,998 Md€ | 145,604 | 145,449 à 145,775 | ± 2 % | 30 sur 30 | oui |
| C2 | salaires imposables + S1, S2, S4, S5 : écart maximal à IRCOM par territoire (marge 4) | 0,00 % | -0,00 | -0,00 à 0,00 | ± 2 % | 30 sur 30 | oui |
| C3 | effectif du dixième 1 aux bornes publiées | 10,00 % | 10,55 | 10,35 à 10,61 | 10 % ± 1 point | 30 sur 30 | oui |
| C3 | effectif du dixième 2 aux bornes publiées | 10,00 % | 9,11 | 8,65 à 9,46 | 10 % ± 1 point | 20 sur 30 | oui |
| C3 | effectif du dixième 3 aux bornes publiées | 10,00 % | 10,86 | 10,53 à 11,37 | 10 % ± 1 point | 17 sur 30 | oui |
| C3 | effectif du dixième 4 aux bornes publiées | 10,00 % | 9,77 | 9,39 à 9,96 | 10 % ± 1 point | 30 sur 30 | oui |
| C3 | effectif du dixième 5 aux bornes publiées | 10,00 % | 9,24 | 8,86 à 9,55 | 10 % ± 1 point | 22 sur 30 | oui |
| C3 | effectif du dixième 6 aux bornes publiées | 10,00 % | 9,51 | 9,00 à 9,89 | 10 % ± 1 point | 26 sur 30 | oui |
| C3 | effectif du dixième 7 aux bornes publiées | 10,00 % | 10,45 | 9,97 à 10,85 | 10 % ± 1 point | 30 sur 30 | oui |
| C3 | effectif du dixième 8 aux bornes publiées | 10,00 % | 9,92 | 9,49 à 10,21 | 10 % ± 1 point | 30 sur 30 | oui |
| C3 | effectif du dixième 9 aux bornes publiées | 10,00 % | 10,18 | 9,68 à 10,49 | 10 % ± 1 point | 30 sur 30 | oui |
| C3 | effectif du dixième 10 aux bornes publiées | 10,00 % | 10,65 | 10,30 à 10,90 | 10 % ± 1 point | 30 sur 30 | oui |
| C3 | RFR moyen par part du dixième 1 (effectif égal) | 0,310 k€ | 0,313 | 0,287 à 0,331 | ± 3 % | 13 sur 30 | oui |
| C3 | RFR moyen par part du dixième 2 (effectif égal) | 5,030 k€ | 5,267 | 5,193 à 5,390 | ± 3 % | 2 sur 30 | **non** |
| C3 | RFR moyen par part du dixième 3 (effectif égal) | 9,510 k€ | 9,511 | 9,461 à 9,584 | ± 3 % | 30 sur 30 | oui |
| C3 | RFR moyen par part du dixième 4 (effectif égal) | 12,680 k€ | 12,565 | 12,478 à 12,655 | ± 3 % | 30 sur 30 | oui |
| C3 | RFR moyen par part du dixième 5 (effectif égal) | 15,510 k€ | 15,548 | 15,440 à 15,612 | ± 3 % | 30 sur 30 | oui |
| C3 | RFR moyen par part du dixième 6 (effectif égal) | 18,210 k€ | 18,435 | 18,344 à 18,539 | ± 3 % | 30 sur 30 | oui |
| C3 | RFR moyen par part du dixième 7 (effectif égal) | 21,110 k€ | 21,357 | 21,204 à 21,415 | ± 3 % | 30 sur 30 | oui |
| C3 | RFR moyen par part du dixième 8 (effectif égal) | 24,860 k€ | 25,170 | 24,925 à 25,338 | ± 3 % | 30 sur 30 | oui |
| C3 | RFR moyen par part du dixième 9 (effectif égal) | 31,020 k€ | 31,634 | 31,438 à 31,881 | ± 3 % | 29 sur 30 | oui |
| C3 | RFR moyen par part du dixième 10 (effectif égal) | 67,310 k€ | 66,551 | 66,174 à 66,951 | ± 3 % | 30 sur 30 | oui |
| C4 | parts moyennes du dernier centième (RFR par part > 89,68 k€) | 1,73 parts | 1,70 | 1,63 à 1,77 | ± 5 % | 24 sur 30 | oui |
| C4 | parts moyennes du dernier millième (RFR par part > 301,76 k€) | 1,82 parts | 1,81 | 1,69 à 1,92 | ± 5 % | 21 sur 30 | oui |
