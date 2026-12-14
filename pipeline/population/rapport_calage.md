# Rapport de calage de la population synthétique (graine 1, millésime 2024)

Produit par `uv run python -m pipeline population` (data-scientist, J0-T9, corrections C2 à C4, passe
J1-T0.3 de la reprise d'IR-REC) ; ne pas éditer à la main.
Fichier : `data/jeu/menages.json`, sha256 `20f1a9d7455c39b11a00ad7200212fbbc4f2db3c48b3ff47eead4668b7c8e22c`.
Méthode : `pipeline/population/README.md`. Marges : `validation/episodes/IR-REC.yaml` (gelé), appliquées
telles quelles ; l'impôt n'entre dans aucune marge (ADR 0002-D3). Les témoins par taux marginal ne
peuvent être comparés qu'avec FIS-001 (T12) : aucun ajustement n'en est tiré.

## Écarts par marge

Écart relatif maximal des poids calés (arrondis au centième) aux cibles ; marge 6 : écart relatif des parts
moyennes du dixième à la valeur publiée.

| Marge | Contraintes | Écart maximal | Tolérance | Contrainte la plus éloignée |
| --- | --- | --- | --- | --- |
| 1. `foyers_territoire_tranche_rfr` | 112 | -0,000136 % | 1 % | FRM, tranche 3 |
| 2. `rfr_territoire_tranche_rfr` | 112 | -0,000918 % | 1 % | FRE, tranche 8 |
| 3. `hauts_revenus_national` | 36 | 0,007809 % | 5 % | RFR 7 000 001 à 8 000 000 € |
| 4. `salaires_territoire` | 28 | 0,000027 % | 2 % | FRM salaires |
| 5. `pensions_territoire` | 28 | 0,000038 % | 2 % | FRM pensions |
| 6. `parts_par_dixieme_rfr_par_part` | 9 | 0,000002 % | 2 % | dixième 2 |

## Ensemble des graines 1 à 30 : contrôle du sommet, contrôles hors impôt et marges

Chaque grandeur est mesurée sur les 30 populations des graines 1 à 30 (même plan de sondage,
même construction). Verdict : règle de `docs/spec/60-validation.md` appliquée par `validation/verdict.py`
(médiane dans la fourchette et intervalle à 80 %, [q10 ; q90], qui la recoupe ; bornes incluses).
**Aucune grandeur d'impôt, aucun témoin et aucune sortie d'impôt de FIS-001 n'est lu ni calculé** : RFR
et parts sont ceux de la construction (`fiscal.py`, équations 1 à 7 de FIS-001, sans liquidation).

### Contrôle du sommet pré-enregistré (S)

S = part des cases 2DC, 2TR, 3VG et 3UA dans le RFR du groupe G1 (0,1 % des parts classées par RFR par
part), mesurée selon le § 5 de `validation/preenregistrement/IR-REC-sommet.md` : numérateur
Σ f w Σ_p α_p m_p, montants par poste du complément (`Resultat.postes_complement`), α_p calculé depuis
`decl2042_cases.json`. Fourchette du § 4 (bloc `preenregistrement` de
`validation/donnees/ir_rec_sommet.json`) : borne basse 0,55 × min(1, ᾱ / 0,96), borne haute 0,73. La mesure
officielle est celle d'econometre (T0.4, `validation/ir_rec.py`) ; celle-ci sert au rapport de la passe.
**S n'a servi à régler aucun paramètre de la population** (§ 11.1 : le sommet tient avec la structure du
J0, il n'a pas été modifié).

| Grandeur | Graine 1 | Médiane | Intervalle à 80 % | Minimum ; maximum | Fourchette | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| S (%) | 62,44 | 60,93 | 59,34 ; 61,87 | 58,97 ; 62,44 | 49,96 à 73 | **tenu** |
| S, fourchette sans facteur de mesure (%) | 62,44 | 60,93 | 59,34 ; 61,87 | 58,97 ; 62,44 | 55 à 73 | tenu (informatif) |
| ᾱ | 0,872083 | 0,872083 | — | — | — | — |
| Foyers synthétiques dans G1 | 235 | 241,0 | — | 229 ; 258 | — | — |

Borne basse : 0,55 × 0,872083 / 0,96 = 49,96 %, arrondie à 50 % dans le pré-enregistrement ; le verdict est le même avec l'une ou
l'autre. Le poste `capitaux_et_plus_values` porte les quatre cases et d'autres éléments (α < 1) : la mesure
lui attribue la proportion nationale α, ce qui sous-estime S d'un facteur compris entre 0,91 et 1 (§ 4).

### Contrôles hors impôt (C2 à C4)

| Code | Contrôle | Relevé | Tolérance | Médiane | Intervalle à 80 % | Graines dans la tolérance | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C2 | complément de RFR, résidents (Σ poids × complément) | 144,998 Md€ | ± 2 % | 145,604 Md€ | 145,449 ; 145,775 | 30/30 | réussi |
| C2 | salaires imposables + S1 + S2 + S4 + S5 : écart maximal à IRCOM par territoire (marge 4) | 0 (écart) | ± 2 % | -0,0000 % | -0,0000 ; 0,0001 | 30/30 | réussi |
| C3 | effectif du dixième 1 aux bornes publiées | 10,00 % | 10 % ± 1 point | 10,55 % | 10,35 ; 10,61 | 30/30 | réussi |
| C3 | effectif du dixième 2 aux bornes publiées | 10,00 % | 10 % ± 1 point | 9,11 % | 8,65 ; 9,46 | 20/30 | réussi |
| C3 | effectif du dixième 3 aux bornes publiées | 10,00 % | 10 % ± 1 point | 10,86 % | 10,53 ; 11,37 | 17/30 | réussi |
| C3 | effectif du dixième 4 aux bornes publiées | 10,00 % | 10 % ± 1 point | 9,77 % | 9,39 ; 9,96 | 30/30 | réussi |
| C3 | effectif du dixième 5 aux bornes publiées | 10,00 % | 10 % ± 1 point | 9,24 % | 8,86 ; 9,55 | 22/30 | réussi |
| C3 | effectif du dixième 6 aux bornes publiées | 10,00 % | 10 % ± 1 point | 9,51 % | 9,00 ; 9,89 | 26/30 | réussi |
| C3 | effectif du dixième 7 aux bornes publiées | 10,00 % | 10 % ± 1 point | 10,45 % | 9,97 ; 10,85 | 30/30 | réussi |
| C3 | effectif du dixième 8 aux bornes publiées | 10,00 % | 10 % ± 1 point | 9,92 % | 9,49 ; 10,21 | 30/30 | réussi |
| C3 | effectif du dixième 9 aux bornes publiées | 10,00 % | 10 % ± 1 point | 10,18 % | 9,68 ; 10,49 | 30/30 | réussi |
| C3 | effectif du dixième 10 aux bornes publiées | 10,00 % | 10 % ± 1 point | 10,65 % | 10,30 ; 10,90 | 30/30 | réussi |
| C3 | RFR moyen par part du dixième 1 (effectif égal) | 0,310 k€ | ± 3 % | 0,313 k€ | 0,287 ; 0,331 | 13/30 | réussi |
| C3 | RFR moyen par part du dixième 2 (effectif égal) | 5,030 k€ | ± 3 % | 5,267 k€ | 5,193 ; 5,390 | 2/30 | **échec** |
| C3 | RFR moyen par part du dixième 3 (effectif égal) | 9,510 k€ | ± 3 % | 9,511 k€ | 9,461 ; 9,584 | 30/30 | réussi |
| C3 | RFR moyen par part du dixième 4 (effectif égal) | 12,680 k€ | ± 3 % | 12,565 k€ | 12,478 ; 12,655 | 30/30 | réussi |
| C3 | RFR moyen par part du dixième 5 (effectif égal) | 15,510 k€ | ± 3 % | 15,548 k€ | 15,440 ; 15,612 | 30/30 | réussi |
| C3 | RFR moyen par part du dixième 6 (effectif égal) | 18,210 k€ | ± 3 % | 18,435 k€ | 18,344 ; 18,539 | 30/30 | réussi |
| C3 | RFR moyen par part du dixième 7 (effectif égal) | 21,110 k€ | ± 3 % | 21,357 k€ | 21,204 ; 21,415 | 30/30 | réussi |
| C3 | RFR moyen par part du dixième 8 (effectif égal) | 24,860 k€ | ± 3 % | 25,170 k€ | 24,925 ; 25,338 | 30/30 | réussi |
| C3 | RFR moyen par part du dixième 9 (effectif égal) | 31,020 k€ | ± 3 % | 31,634 k€ | 31,438 ; 31,881 | 29/30 | réussi |
| C3 | RFR moyen par part du dixième 10 (effectif égal) | 67,310 k€ | ± 3 % | 66,551 k€ | 66,174 ; 66,951 | 30/30 | réussi |
| C4 | parts moyennes du dernier centième (RFR par part > 89,68 k€) | 1,73 parts | ± 5 % | 1,70 parts | 1,63 ; 1,77 | 24/30 | réussi |
| C4 | parts moyennes du dernier millième (RFR par part > 301,76 k€) | 1,82 parts | ± 5 % | 1,81 parts | 1,69 ; 1,92 | 21/30 | réussi |

### Marges de calage (IR-REC.yaml, gelé)

Écart relatif maximal de chaque marge, en valeur absolue, graine par graine.

| Marge | Médiane | Intervalle à 80 % | Maximum | Tolérance | Verdict |
| --- | --- | --- | --- | --- | --- |
| 1. `foyers_territoire_tranche_rfr` | 0,0002 % | 0,0001 % ; 0,0003 % | 0,0003 % | 1 % | réussi |
| 2. `rfr_territoire_tranche_rfr` | 0,0009 % | 0,0006 % ; 0,0017 % | 0,0030 % | 1 % | réussi |
| 3. `hauts_revenus_national` | 0,0093 % | 0,0045 % ; 0,0100 % | 0,0158 % | 5 % | réussi |
| 4. `salaires_territoire` | 0,0000 % | 0,0000 % ; 0,0001 % | 0,0001 % | 2 % | réussi |
| 5. `pensions_territoire` | 0,0000 % | 0,0000 % ; 0,0001 % | 0,0001 % | 2 % | réussi |
| 6. `parts_par_dixieme_rfr_par_part` | 0,0000 % | 0,0000 % ; 0,0000 % | 0,0000 % | 2 % | réussi |

## Contrôles hors impôt de la graine 1 (corrections C2 à C4 du diagnostic d'IR-REC)

Structure a priori contrôlée, **pas des marges de calage** (ADR 0002, décisions 13 et 14). Relevés :
`validation/donnees/decl2042_cases.json` (complément de RFR, coefficients de l'annexe
`docs/mecanismes/annexes/FIS-001-rfr.md`) et `validation/donnees/par003_rfr_dixiemes.json` (PAR_003
national, non-résidents compris). RFR moyen par part : Σ poids × RFR / Σ poids × parts, sur les dixièmes
du modèle à effectif pondéré égal ; effectifs et parts du sommet : bornes publiées. Ni l'impôt ni les
témoins n'ont été calculés pour construire ou régler la population.

| Code | Contrôle | Relevé | Modèle | Tolérance | Dans la tolérance |
| --- | --- | --- | --- | --- | --- |
| C2 | complément de RFR, résidents (Σ poids × complément) | 144,998 Md€ | 145,592 Md€ | ± 2 % | oui |
| C2 | salaires imposables + S1 + S2 + S4 + S5 : écart maximal à IRCOM par territoire (marge 4) | 0 (écart) | 0,00 % | ± 2 % | oui |
| C3 | effectif du dixième 1 aux bornes publiées | 10,00 % | 10,73 % | 10 % ± 1 point | oui |
| C3 | effectif du dixième 2 aux bornes publiées | 10,00 % | 8,63 % | 10 % ± 1 point | **non** |
| C3 | effectif du dixième 3 aux bornes publiées | 10,00 % | 11,77 % | 10 % ± 1 point | **non** |
| C3 | effectif du dixième 4 aux bornes publiées | 10,00 % | 9,03 % | 10 % ± 1 point | oui |
| C3 | effectif du dixième 5 aux bornes publiées | 10,00 % | 9,14 % | 10 % ± 1 point | oui |
| C3 | effectif du dixième 6 aux bornes publiées | 10,00 % | 9,67 % | 10 % ± 1 point | oui |
| C3 | effectif du dixième 7 aux bornes publiées | 10,00 % | 10,35 % | 10 % ± 1 point | oui |
| C3 | effectif du dixième 8 aux bornes publiées | 10,00 % | 10,19 % | 10 % ± 1 point | oui |
| C3 | effectif du dixième 9 aux bornes publiées | 10,00 % | 9,69 % | 10 % ± 1 point | oui |
| C3 | effectif du dixième 10 aux bornes publiées | 10,00 % | 10,79 % | 10 % ± 1 point | oui |
| C3 | RFR moyen par part du dixième 1 (effectif égal) | 0,310 k€ | 0,314 k€ | ± 3 % | oui |
| C3 | RFR moyen par part du dixième 2 (effectif égal) | 5,030 k€ | 5,159 k€ | ± 3 % | oui |
| C3 | RFR moyen par part du dixième 3 (effectif égal) | 9,510 k€ | 9,480 k€ | ± 3 % | oui |
| C3 | RFR moyen par part du dixième 4 (effectif égal) | 12,680 k€ | 12,526 k€ | ± 3 % | oui |
| C3 | RFR moyen par part du dixième 5 (effectif égal) | 15,510 k€ | 15,574 k€ | ± 3 % | oui |
| C3 | RFR moyen par part du dixième 6 (effectif égal) | 18,210 k€ | 18,415 k€ | ± 3 % | oui |
| C3 | RFR moyen par part du dixième 7 (effectif égal) | 21,110 k€ | 21,309 k€ | ± 3 % | oui |
| C3 | RFR moyen par part du dixième 8 (effectif égal) | 24,860 k€ | 25,024 k€ | ± 3 % | oui |
| C3 | RFR moyen par part du dixième 9 (effectif égal) | 31,020 k€ | 31,875 k€ | ± 3 % | oui |
| C3 | RFR moyen par part du dixième 10 (effectif égal) | 67,310 k€ | 66,880 k€ | ± 3 % | oui |
| C4 | parts moyennes du dernier centième (RFR par part > 89,68 k€) | 1,73 parts | 1,73 parts | ± 5 % | oui |
| C4 | parts moyennes du dernier millième (RFR par part > 301,76 k€) | 1,82 parts | 1,86 parts | ± 5 % | oui |

Part des non-résidents retirée des relevés nationaux (zone ET d'IRCOM) : 0,34 % pour
les postes de salaires, 0,29 % pour les pensions, 0,52 % (part du RFR)
pour les autres postes ; 0,72 % pour les nombres de déclarations.

### Complément de RFR par poste (résidents, Md€)

| Poste | Groupes de l'annexe | Relevé | Population calée |
| --- | --- | --- | --- |
| heures_supplementaires | S1 | 21,757 | 21,757 |
| prime_partage_valeur | S2 | 2,278 | 2,278 |
| salaires_etrangers_et_impatries | S4+S5 | 3,423 | 3,423 |
| salaires_exoneres_hors_ircom | S3+S6+S7+E1 | 0,251 | 0,251 |
| pensions_exonerees_et_capital | P1+P2 | 1,696 | 1,696 |
| epargne_retraite | C1 | 9,589 | 9,589 |
| micro_versement_liberatoire | I1 | 6,613 | 6,613 |
| independants_autres | I2+I3+I4 | 3,484 | 3,484 |
| capitaux_et_plus_values | K1+K2+K3+K4+K5+K6+K7+K8+K9+V1+V2+V3+V4+V5+V6+V7 | 95,905 | 96,500 |

Salaires (Md€, résidents) : imposables passés à FIS-001 899,681 (cases de salaires imposables de la déclaration n° 2042 : 899,879, informatif) ; S1, S2, S4, S5 déclarés 27,709 (relevé 27,709) ; somme calée sur IRCOM (marge 4) 927,390.

### Grandeurs hors impôt sans tolérance (informatif)

- effectif du dernier centième aux bornes publiées (%) : 0,96
- RFR moyen par part du dernier centième (k€ ; publié 216,35) : 220,88
- part du complément dans le RFR du dernier centième (%) : 54,54
- effectif du dernier millième aux bornes publiées (%) : 0,11
- RFR moyen par part du dernier millième (k€ ; publié 896,81) : 823,56
- part du complément dans le RFR du dernier millième (%) : 79,88
- foyers à RFR nul (%) : 0,00
- foyers à RFR inférieur à 1 000 € (%) : 9,03

## Fusions de cellules (règle gelée : moins de 10 foyers synthétiques)

Aucune : chaque cellule territoire × tranche compte au moins 10 foyers synthétiques.

## Poids

| Indicateur | Valeur |
| --- | --- |
| Foyers synthétiques (un par ménage) | 5000 (dont 555 au-delà de 100 000 € de RFR) |
| Foyers représentés (somme des poids) | 41 337 236 |
| Poids minimal | 1,19 |
| Poids maximal | 32 268,68 |
| Poids moyen | 8 267,4 |
| Coefficient de variation des poids | 0,575 |
| Effectif équivalent de Kish (Σw)² / Σw² | 3 756 |
| Rapport poids calé / poids de sondage : min, max | 0,200 ; 5,000 |
| Strates du plan de sondage | 270 |
| Écart maximal du RFR recalculé à sa cible de tirage | 0 € |
| Foyers dont le poste des capitaux absorbe une marche de l'abattement d'âge (retrait ; ajout) | 1 ; 75 |

Calage logit borné, essais successifs : bornes [0.2, 5.0] : convergé en 9 itérations.

## Structure a priori après calage (informatif, hors marges)

Parts pondérées de la population calée, comparées aux relevés de la déclaration n° 2042 (revenus 2024,
champ national, non-résidents compris) qui ont servi de structure a priori. Aucun calage sur ces grandeurs.

| Grandeur | Population calée | Relevé 2042 |
| --- | --- | --- |
| couples | 36,0 % | 31,4 % |
| veufs | 8,4 % | 9,2 % |
| divorcés | 15,6 % | 16,4 % |
| case T | 5,6 % | 4,7 % |
| case L | 3,8 % | 3,3 % |
| enfants à charge par foyer | 0,407 | 0,412 |
| parts moyennes (tous foyers) | 1,631 | 1,630 |
| déclarant 2 salarié | 18,2 % | 15,4 % |
| déclarant 2 pensionné | 12,4 % | 10,4 % |

La ligne « parts moyennes » compare à la moyenne nationale publiée (1,63, tableau PAR_003, onglet a2024,
non-résidents compris), qui n'est pas une marge.

## Détail des marges 3 à 6

| Marge | Contrainte | Cible | Obtenu | Écart |
| --- | --- | --- | --- | --- |
| 3 | foyers 100 001 à 200 000 € | 1 107 282,98 | 1 107 282,95 | -0,000002 % |
| 3 | RFR 100 001 à 200 000 € | 144 638 556 190,83 | 144 638 553 209,30 | -0,000002 % |
| 3 | foyers 200 001 à 300 000 € | 162 173,43 | 162 173,43 | -0,000002 % |
| 3 | RFR 200 001 à 300 000 € | 38 676 005 354,61 | 38 676 004 829,26 | -0,000001 % |
| 3 | foyers 300 001 à 400 000 € | 54 052,52 | 54 052,50 | -0,000031 % |
| 3 | RFR 300 001 à 400 000 € | 18 469 615 816,78 | 18 469 610 404,15 | -0,000029 % |
| 3 | foyers 400 001 à 500 000 € | 26 542,34 | 26 542,35 | 0,000023 % |
| 3 | RFR 400 001 à 500 000 € | 11 783 097 457,50 | 11 783 100 386,39 | 0,000025 % |
| 3 | foyers 500 001 à 600 000 € | 14 413,21 | 14 413,20 | -0,000072 % |
| 3 | RFR 500 001 à 600 000 € | 7 834 777 998,58 | 7 834 772 400,94 | -0,000071 % |
| 3 | foyers 600 001 à 700 000 € | 8 483,15 | 8 483,15 | 0,000034 % |
| 3 | RFR 600 001 à 700 000 € | 5 465 855 939,01 | 5 465 857 156,96 | 0,000022 % |
| 3 | foyers 700 001 à 800 000 € | 5 763,30 | 5 763,30 | 0,000020 % |
| 3 | RFR 700 001 à 800 000 € | 4 292 443 530,71 | 4 292 444 363,69 | 0,000019 % |
| 3 | foyers 800 001 à 900 000 € | 4 111,54 | 4 111,55 | 0,000316 % |
| 3 | RFR 800 001 à 900 000 € | 3 474 352 533,19 | 3 474 363 530,98 | 0,000317 % |
| 3 | foyers 900 001 à 1 000 000 € | 2 970,99 | 2 970,98 | -0,000253 % |
| 3 | RFR 900 001 à 1 000 000 € | 2 804 887 269,63 | 2 804 879 975,12 | -0,000260 % |
| 3 | foyers 1 000 001 à 2 000 000 € | 11 393,58 | 11 393,57 | -0,000116 % |
| 3 | RFR 1 000 001 à 2 000 000 € | 15 359 702 690,22 | 15 359 681 222,38 | -0,000140 % |
| 3 | foyers 2 000 001 à 3 000 000 € | 2 976,94 | 2 976,94 | -0,000114 % |
| 3 | RFR 2 000 001 à 3 000 000 € | 7 156 801 591,70 | 7 156 788 622,04 | -0,000181 % |
| 3 | foyers 3 000 001 à 4 000 000 € | 1 328,16 | 1 328,16 | 0,000040 % |
| 3 | RFR 3 000 001 à 4 000 000 € | 4 533 541 208,72 | 4 533 548 323,44 | 0,000157 % |
| 3 | foyers 4 000 001 à 5 000 000 € | 675,99 | 675,99 | -0,000219 % |
| 3 | RFR 4 000 001 à 5 000 000 € | 2 993 519 365,29 | 2 993 511 910,15 | -0,000249 % |
| 3 | foyers 5 000 001 à 6 000 000 € | 451,65 | 451,65 | -0,000804 % |
| 3 | RFR 5 000 001 à 6 000 000 € | 2 452 196 766,76 | 2 452 179 598,38 | -0,000700 % |
| 3 | foyers 6 000 001 à 7 000 000 € | 295,81 | 295,80 | -0,002810 % |
| 3 | RFR 6 000 001 à 7 000 000 € | 1 909 916 216,40 | 1 909 864 463,11 | -0,002710 % |
| 3 | foyers 7 000 001 à 8 000 000 € | 178,68 | 178,69 | 0,007745 % |
| 3 | RFR 7 000 001 à 8 000 000 € | 1 323 895 196,63 | 1 323 998 574,20 | 0,007809 % |
| 3 | foyers 8 000 001 à 9 000 000 € | 155,85 | 155,84 | -0,003413 % |
| 3 | RFR 8 000 001 à 9 000 000 € | 1 313 486 806,11 | 1 313 438 911,02 | -0,003646 % |
| 3 | foyers 9 000 001 € et plus | 689,89 | 689,89 | 0,000215 % |
| 3 | RFR 9 000 001 € et plus | 16 533 114 746,32 | 16 532 952 223,29 | -0,000983 % |
| 4 | FR1 foyers salariés | 5 331 058,00 | 5 331 057,96 | -0,000001 % |
| 4 | FR1 salaires | 229 068 732 384,00 | 229 068 726 188,08 | -0,000003 % |
| 5 | FR1 foyers pensionnés | 1 854 589,00 | 1 854 589,00 | 0,000000 % |
| 5 | FR1 pensions | 59 391 333 397,00 | 59 391 328 764,89 | -0,000008 % |
| 4 | FRB foyers salariés | 961 855,00 | 961 855,04 | 0,000004 % |
| 4 | FRB salaires | 31 353 575 996,00 | 31 353 578 306,43 | 0,000007 % |
| 5 | FRB foyers pensionnés | 592 687,00 | 592 687,06 | 0,000010 % |
| 5 | FRB pensions | 16 399 427 559,00 | 16 399 429 224,72 | 0,000010 % |
| 4 | FRC foyers salariés | 1 022 346,00 | 1 022 345,95 | -0,000005 % |
| 4 | FRC salaires | 34 327 933 848,00 | 34 327 929 361,35 | -0,000013 % |
| 5 | FRC foyers pensionnés | 666 093,00 | 666 092,95 | -0,000008 % |
| 5 | FRC pensions | 17 853 467 822,00 | 17 853 466 524,20 | -0,000007 % |
| 4 | FRD foyers salariés | 1 232 781,00 | 1 232 780,98 | -0,000002 % |
| 4 | FRD salaires | 39 791 416 382,00 | 39 791 415 124,88 | -0,000003 % |
| 5 | FRD foyers pensionnés | 764 848,00 | 764 848,08 | 0,000010 % |
| 5 | FRD pensions | 20 750 385 348,00 | 20 750 387 281,72 | 0,000009 % |
| 4 | FRE foyers salariés | 2 197 973,00 | 2 197 972,96 | -0,000002 % |
| 4 | FRE salaires | 70 388 022 188,00 | 70 388 016 419,01 | -0,000008 % |
| 5 | FRE foyers pensionnés | 1 183 145,00 | 1 183 145,03 | 0,000003 % |
| 5 | FRE pensions | 30 388 483 334,00 | 30 388 482 561,40 | -0,000003 % |
| 4 | FRF foyers salariés | 2 066 058,00 | 2 066 058,00 | 0,000000 % |
| 4 | FRF salaires | 72 292 536 081,00 | 72 292 554 895,48 | 0,000026 % |
| 5 | FRF foyers pensionnés | 1 182 251,00 | 1 182 250,95 | -0,000004 % |
| 5 | FRF pensions | 32 416 065 149,00 | 32 416 063 779,37 | -0,000004 % |
| 4 | FRG foyers salariés | 1 471 830,00 | 1 471 830,01 | 0,000001 % |
| 4 | FRG salaires | 49 717 167 523,00 | 49 717 164 082,47 | -0,000007 % |
| 5 | FRG foyers pensionnés | 848 152,00 | 848 151,94 | -0,000007 % |
| 5 | FRG pensions | 23 555 022 646,00 | 23 555 019 888,36 | -0,000012 % |
| 4 | FRH foyers salariés | 1 282 681,00 | 1 282 681,03 | 0,000002 % |
| 4 | FRH salaires | 42 336 821 560,00 | 42 336 822 589,29 | 0,000002 % |
| 5 | FRH foyers pensionnés | 827 240,00 | 827 239,99 | -0,000001 % |
| 5 | FRH pensions | 23 366 037 621,00 | 23 366 037 581,38 | -0,000000 % |
| 4 | FRI foyers salariés | 2 313 183,00 | 2 313 182,98 | -0,000001 % |
| 4 | FRI salaires | 73 235 365 147,00 | 73 235 367 389,55 | 0,000003 % |
| 5 | FRI foyers pensionnés | 1 520 906,00 | 1 520 905,92 | -0,000005 % |
| 5 | FRI pensions | 41 463 883 096,00 | 41 463 881 013,33 | -0,000005 % |
| 4 | FRJ foyers salariés | 2 300 487,00 | 2 300 487,03 | 0,000001 % |
| 4 | FRJ salaires | 71 090 426 687,00 | 71 090 429 280,71 | 0,000004 % |
| 5 | FRJ foyers pensionnés | 1 429 348,00 | 1 429 347,99 | -0,000001 % |
| 5 | FRJ pensions | 37 482 161 057,00 | 37 482 160 506,83 | -0,000001 % |
| 4 | FRK foyers salariés | 3 189 228,00 | 3 189 228,05 | 0,000002 % |
| 4 | FRK salaires | 118 403 848 307,00 | 118 403 842 056,92 | -0,000005 % |
| 5 | FRK foyers pensionnés | 1 691 846,00 | 1 691 845,95 | -0,000003 % |
| 5 | FRK pensions | 47 143 251 286,00 | 47 143 249 843,06 | -0,000003 % |
| 4 | FRL foyers salariés | 2 073 556,00 | 2 073 556,09 | 0,000004 % |
| 4 | FRL salaires | 68 736 516 307,00 | 68 736 519 605,29 | 0,000005 % |
| 5 | FRL foyers pensionnés | 1 228 493,00 | 1 228 492,98 | -0,000002 % |
| 5 | FRL pensions | 33 311 251 399,00 | 33 311 250 376,27 | -0,000003 % |
| 4 | FRM foyers salariés | 131 813,00 | 131 812,99 | -0,000008 % |
| 4 | FRM salaires | 4 045 959 105,00 | 4 045 960 198,78 | 0,000027 % |
| 5 | FRM foyers pensionnés | 82 505,00 | 82 505,00 | 0,000000 % |
| 5 | FRM pensions | 2 025 397 568,00 | 2 025 398 330,57 | 0,000038 % |
| 4 | FRY foyers salariés | 781 569,00 | 781 568,96 | -0,000005 % |
| 4 | FRY salaires | 22 601 242 927,00 | 22 601 241 539,87 | -0,000006 % |
| 5 | FRY foyers pensionnés | 301 934,00 | 301 934,01 | 0,000003 % |
| 5 | FRY pensions | 6 139 606 205,00 | 6 139 606 571,11 | 0,000006 % |
| 6 | dixième 2 | 1,86 | 1,86 | 0,000002 % |
| 6 | dixième 3 | 1,74 | 1,74 | 0,000001 % |
| 6 | dixième 4 | 1,67 | 1,67 | 0,000001 % |
| 6 | dixième 5 | 1,70 | 1,70 | 0,000000 % |
| 6 | dixième 6 | 1,59 | 1,59 | 0,000000 % |
| 6 | dixième 7 | 1,55 | 1,55 | -0,000000 % |
| 6 | dixième 8 | 1,55 | 1,55 | 0,000000 % |
| 6 | dixième 9 | 1,55 | 1,55 | -0,000002 % |
| 6 | dixième 10 | 1,60 | 1,60 | 0,000001 % |

Niveaux résolus de la structure a priori (voir structure_a_priori.yaml) : niveau_couple = 0,6092 ; niveau_veuf = 0,0412 ; p_enfant_couple_non_retraite = 0,6863 ; p_enfant_seul_non_retraite = 0,1176 ; niveau_case_l = 0,0246 ; p_declarant2_salaires = 0,7259 ; p_declarant2_pensions = 0,9313 ; presence_heures_supplementaires = 0,3799 ; presence_prime_partage_valeur = 0,0622 ; niveau_presence_salaires_etrangers_et_impatries = -6,0931 ; niveau_presence_pensions_exonerees_et_capital = -5,8620 ; niveau_presence_epargne_retraite = -2,7085 ; presence_micro_versement_liberatoire = 0,0525 ; niveau_presence_independants_autres = -5,1683 ; taux_heures_supplementaires = 0,0660 ; taux_prime_partage_valeur = 0,0449 ; taux_salaires_etrangers_et_impatries = 0,5697 ; taux_salaires_exoneres_hors_ircom = 0,0003 ; taux_pensions_exonerees_et_capital = 1,4020 ; taux_epargne_retraite = 0,0500 ; taux_micro_versement_liberatoire = 0,5135 ; taux_independants_autres = 0,1098 ; niveau_capitaux = 2,3231.
