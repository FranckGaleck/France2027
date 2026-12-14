# Pré-enregistrement : contrôle du sommet de la distribution pour la reprise d'IR-REC

- Auteur : econometre (tâche J1-T1, ADR 0004, procédure de reprise d'IR-REC, point 1)
- Date : 2026-12-14
- Statut : écrit **avant** toute nouvelle construction de population et tout calcul d'impôt. Pendant cette
  tâche je n'ai lancé ni la population, ni le moteur, ni `make valider`, et je n'ai lu aucune sortie
  d'impôt ni aucun témoin du modèle. Ce que je savais du modèle en écrivant : les chiffres du diagnostic
  (`validation/diagnostics/IR-REC-2026-12-14.md`, § 5.3), à savoir un complément de 55 % et 80 % du RFR
  au dernier centième et au dernier millième. Je connaissais aussi l'indicateur tiré du prélèvement
  forfaitaire (environ 40 % et 65 %). Cet indicateur est exclu : il n'a servi ni au choix de la grandeur,
  ni au calcul de la cible, ni à la tolérance. La cible ci-dessous découle uniquement des formules et des
  entrées publiées du § 3.
- Après le commit de ce texte par le manager, rien n'y change sans décision écrite dans
  `validation/decisions.yaml`.

## 1. Grandeur retenue

**S = part des revenus du capital éligibles au PFU dans le revenu fiscal de référence des foyers les plus
aisés, au-delà du 99,9e centile des parts fiscales classées par RFR par part (groupe noté G1).**

- Revenus du capital éligibles au PFU : dividendes (case 2DC), produits de placement à revenu fixe (2TR),
  plus-values mobilières de droit commun (3VG) et plus-values avec abattement renforcé, avant abattement
  (3UA). Ces quatre catégories sont celles de la source. Leurs masses nationales publiées (graphique 1
  de la note de 2022, tableau 26 du rapport final) égalent à 0,1 Md€ près les montants de ces cases dans
  la déclaration n° 2042 : en 2020, 23,62 / 4,17 / 11,37 / 3,69 Md€ (source : 23,6 / 4,2 / 11,4 / 3,7) ;
  en 2021, 33,56 / 4,18 / 19,29 / 5,73 Md€ (source : 33,5 / 4,2 / 19,3 / 5,7).
- Dénominateur : le RFR, d'après la note du graphique 9 du troisième rapport : « la part des revenus du
  capital est calculée en rapportant au revenu fiscal de référence les revenus du capital taxables au PFU
  (dividendes, plus-values mobilières et intérêts) ».
- Classement : RFR par part ; « chaque groupe de revenu contient le même nombre de parts fiscales »
  (note du graphique 4). G1 est donc le dernier millième des parts, pas des foyers.

C'est un revenu, pas un impôt. La source le mesure sur les déclarations (POTE) sans calculer aucun impôt.
Ce n'est ni l'impôt au barème, ni le prélèvement forfaitaire, ni un autre impôt.

## 2. Source, page et valeur publiée

| Élément | Source (registre) | Page ou tableau | Valeur publiée |
| --- | --- | --- | --- |
| S en 2020 | `france-strategie-pdv-dividendes-2020` (Dherbécourt, Point de vue, 20 octobre 2022) | p. 7, graphique 4 et sa « Lecture » | **54 %** (écrit dans la lecture) |
| S en 2017, 2018 et 2019 | même graphique | p. 7, graphique 4 (lecture du graphique) | environ 45 %, 58 %, 56 % |
| S par fractile de 99 à 99,9, en 2020 | même graphique | p. 7, graphique 4 (lecture du graphique) ; texte : « entre 7 % à 25 % » | 7,2 / 8,1 / 8,6 / 9,6 / 10,6 / 12,1 / 14,9 / 18,1 / 24,6 % |
| Définition du dénominateur ; profil 2017-2019 de D1 à > 99,9 | `france-strategie-fiscalite-capital-3e-rapport-2021` | p. 81 (page 83 du PDF), graphique 9 et sa note | RFR ; 2018 et 2019 : « plus de 55 % du revenu fiscal de référence des 0,1 % les plus aisés, contre 45 % en 2017 » |
| Décomposition de la hausse des revenus du 0,1 % entre 2020 et 2021 | `france-strategie-isf-2023` (rapport final, octobre 2023 ; copie de vie-publique.fr, voir § 8) | p. 191, texte, et p. 192, graphique 54a | revenu du 0,1 % : + 37 % ; 44 % de la hausse dus aux plus-values de droit commun, 36 % aux dividendes |
| Masses nationales des quatre cases, 2017 à 2024 ; salaires 1AJ + 1BJ | `dgfip-ir-declarations-2042-nat` (API, années 2020, 2021, 2024) | cases 2DC, 2TR, 3VG, 3UA, 1AJ, 1BJ | 2020 : 42,85 Md€ ; 2021 : 62,76 ; 2024 : 84,08 (`validation/donnees/decl2042_cases.json`) ; salaires 654,5 / 681,3 / 791,2 Md€ |

Pour les fractiles, les valeurs ont été relevées en pixels sur le graphique (rendu à 260 dpi) : une
graduation de 10 points y mesure 111 pixels, d'où une précision d'environ 0,5 point. Pour G1, la lecture
donne 53,8 %, ce qui recoupe les 54 % écrits.

## 3. Passage au millésime 2024 (fixé ici, avant tout calcul)

La source s'arrête en 2020. Entre 2020 et 2024, la masse des quatre cases a presque doublé (× 1,96). Une
cible 2024 égale à 54 % serait donc biaisée vers le bas. Je la transporte en 2024 avec une formule à
groupe fixe :

S' = S · k / (S · k + (1 − S) · g),

où k est la croissance du capital éligible détenu par G1 et g celle de ses autres revenus. La formule
est contrôlée sur la seule période publiée à concentration stable : de 2019 à 2020, elle prédit 54,5 %
pour 54 % publiés.

- **Route A (base 2020)**. S = 54 % ± 0,5. k est la moyenne des croissances nationales par catégorie de
  2020 à 2024 (dividendes × 2,123 ; plus-values de droit commun × 1,652 ; plus-values renforcées × 1,282 ;
  intérêts × 2,501), pondérée par la composition du capital de G1 en 2020. Cette composition n'est pas
  publiée : trois variantes encadrent la valeur centrale (dividendes / plus-values de droit commun /
  plus-values renforcées / intérêts = 0,51 / 0,36 / 0,11 / 0,02 au centre ; 0,60 / 0,30 / 0,08 / 0,02 ;
  0,42 / 0,44 / 0,12 / 0,02). Un facteur de concentration (0,9 ; 1 ; 1,15) multiplie k. Il traduit le
  fait que la hausse peut avoir été plus ou moins concentrée au sommet que la masse nationale ; de 2017
  à 2019, elle l'a été davantage. g vaut 1,05, 1,21 ou 1,40, la valeur centrale étant la croissance des
  salaires déclarés.
- **Route B (base 2021)**. La part 2021 est tirée de la décomposition publiée de la hausse 2020-2021 :
  S₂₁ = (0,54 + 0,37 × (0,80 + x)) / 1,37, avec x ∈ [0 ; 0,08] la part de la hausse due aux plus-values
  renforcées et aux intérêts. On obtient S₂₁ entre 61,0 et 63,2 %. Le passage de 2021 à 2024 suit la
  même formule, avec les croissances nationales de 2021 à 2024 (dividendes × 1,494 ; plus-values de
  droit commun × 0,974 ; plus-values renforcées × 0,825 ; intérêts × 2,495), les mêmes facteurs de
  concentration et g ∈ {1,00 ; 1,16 ; 1,30}.

Résultats, sur la grille complète de chaque route (81 combinaisons) :

| Route | Centre | Minimum | Maximum |
| --- | --- | --- | --- |
| A (2020) | 64,4 % | 57,4 % | 71,6 % |
| B (2021) | 63,5 % | 56,7 % | 71,2 % |

Les deux routes se recoupent. Valeur centrale retenue : **64 %**. Enveloppe : **56,7 % à 71,6 %**.

## 4. Fourchette et tolérance

| Composante | Effet | Traitement |
| --- | --- | --- |
| Précision de la source | 54 % arrondi au point : ± 0,5 point | dans la grille (S de 53,5 à 54,5 %) |
| Extrapolation 2020 ou 2021 → 2024 | de 56,7 à 71,6 % | enveloppe des deux routes |
| Champ : non-résidents | POTE les comprend (la source ne le précise pas) ; le modèle ne les a pas. Au-delà de 100 000 € de RFR, ils représentent 0,7 % des foyers et 1,1 % du RFR (IRCOM, zone ET) : au plus ± 1 point | + 1 point de chaque côté |
| Bruit d'échantillonnage du sommet | G1 compte environ 230 à 260 foyers synthétiques. Le ratio est dominé par les tranches au-delà de 1 M€ (166 foyers synthétiques, poids de 28 à 380). Ordre de grandeur : 1,5 à 2,5 points d'écart-type d'une graine à l'autre, environ 0,4 point sur la médiane de 30 graines | couvert par la règle de verdict (médiane et intervalle à 80 %), pas ajouté à la fourchette |
| Mesure : poste des capitaux non ventilé (§ 5, α < 1) | voir ci-dessous | borne basse abaissée |

**Fourchette de S (part vraie) : 55 % à 73 %**, bornes incluses : enveloppe de 56,7 à 71,6 %, plus
1 point de champ de chaque côté, arrondie vers l'extérieur.

**Fourchette appliquée à la mesure du § 5 :**

- si le numérateur ne provient que de postes dont α_p = 1, c'est-à-dire si la population porte, par
  foyer, un poste propre aux quatre cases : **55 % à 73 %** ;
- sinon, la borne basse vaut 55 % × min(1, ᾱ / 0,96), où ᾱ est le rapport du numérateur mesuré sur G1 à
  la somme, sur G1, des montants des postes qui y contribuent. Avec la structure actuelle (un seul poste
  `capitaux_et_plus_values`, α = 0,872083), cela donne **50 % à 73 %**.
  Raison : la mesure attribue à chaque foyer la proportion nationale α des quatre cases dans le poste.
  Or, au sommet, les autres éléments du poste (assurance-vie K4 à K7, plus-values immobilières V3) sont
  moins présents. La part vraie des quatre cases dans le poste y vaut donc φ > α, avec φ ≤ 0,96 (V5 et
  V7 sont des éléments du sommet). La mesure sous-estime alors S d'un facteur α / φ compris entre 0,91
  et 1 ; la borne haute n'est pas touchée.

**Pouvoir de détection.** La fourchette est large : elle ne signale qu'un écart de plus de 9 à 14 points
autour du centre de 64 %. Un contrôle tenu montre que la part du capital au sommet n'est pas grossièrement
fausse ; il ne montre pas qu'elle est juste. Ventiler le poste (premier cas ci-dessus) resserre la
fourchette de 5 points.

## 5. Règle de mesure dans le modèle

1. **Ensemble** : les 30 populations des graines 1 à 30, construites par `pipeline.population.construire`
   après la passe de correction, comme pour IR-REC.
2. **Champ** : tous les foyers de la population (résidents), avec leurs poids calés w_i. Les non-résidents
   ne sont ni ajoutés ni simulés (§ 4).
3. **Parts et RFR** : `parts_fiscales` (N_i) et `revenu_fiscal_reference_euros` (RFR_i), sorties de
   FIS-001 sur la population.
4. **Classement** : par q_i = RFR_i / N_i décroissant ; à égalité, par identifiant de foyer croissant.
5. **Groupe G1** : on parcourt les foyers dans cet ordre jusqu'à ce que le cumul de w_i · N_i atteigne
   0,1 % de Σ w_i · N_i sur toute la population. Le foyer qui franchit le seuil n'entre que pour la
   fraction f_i des parts qui manque ; f_i = 1 pour les foyers précédents.
6. **Numérateur** : Σ_{G1} f_i · w_i · A_i, où A_i = Σ_p α_p · m_{p,i}. Ici, m_{p,i} est le montant (en
   euros) du poste p du complément de RFR du foyer i, et α_p est la part, dans le relevé du poste p, des
   cases 2DC, 2TR, 3VG et 3UA. α_p se calcule depuis `validation/donnees/decl2042_cases.json` et les
   coefficients de `structure_a_priori.yaml` : α_p = (somme des montants de ces cases parmi les groupes de
   p) / (somme des montants retenus de tous les groupes de p). Le retrait des non-résidents ne change pas
   α_p, car il est uniforme par nature et les quatre cases sont de nature « autres ». Structure actuelle :
   α vaut 84 075 172 235 / 96 407 317 400 = 0,872083 pour `capitaux_et_plus_values`, et 0 pour les autres
   postes. Si la passe crée un poste dont les groupes ne contiennent que ces quatre cases, son α_p vaut 1.
   La règle s'applique alors sans changement.
7. **Dénominateur** : Σ_{G1} f_i · w_i · RFR_i.
8. **Statistique** : S_graine = numérateur / dénominateur, puis ᾱ = numérateur / Σ_{G1} f_i · w_i ·
   Σ_{p : α_p > 0} m_{p,i}, qui fixe la borne basse (§ 4).
9. **Verdict** : règle de `docs/spec/60-validation.md`, appliquée par `validation/verdict.py` (médiane des
   30 valeurs dans la fourchette, intervalle [q10 ; q90] qui la recoupe, bornes incluses). « Tenu »
   ou « non tenu », sans ajustement. La valeur de la population versionnée (graine 1) est rapportée à
   côté.
10. **Ce que la mesure ne lit jamais** : l'impôt, les témoins, IR-REC.yaml (hors définitions), PAR_003
    (colonnes d'impôt).

## 6. Indicateurs rapportés sans verdict

Lors de la revalidation (T0.4), econometre rapporte, sans verdict et sans fourchette, la même part
mesurée (§ 5) sur les neuf fractiles de 99 à 99,9 des parts. À côté figurent les valeurs 2020 du § 2
(de 7,2 à 24,6 %) et le profil 2019 du graphique 9 du troisième rapport. Je n'en fais pas un contrôle :
de 2017 à 2019, la part y est restée stable sous la médiane du 1 % alors que les masses augmentaient de
30 % (troisième rapport, p. 81). La formule à groupe fixe ne s'y applique donc pas, et je n'ai pas de
transport fiable vers 2024. Ces indicateurs ne servent pas de critère à la passe de correction.

## 7. Sources examinées et écartées

| Source | Ce qu'elle publie | Raison de l'écart |
| --- | --- | --- |
| IRCOM 2025, `national.xls` (`dgfip-ircom-2025-revenus-2024`) | salaires et pensions par tranche fine de RFR au-delà de 100 000 € | grandeur hors impôt, mais déjà entrée de la construction (`composition_revenu`) : elle n'est pas indépendante, et elle ne sépare pas le complément des revenus au barème hors salaires et pensions (BIC, BNC, fonciers) |
| PAR_003 national (`dgfip-ir-deciles-rfr-part`) | RFR moyen par part et parts par dixième, centième, millième ; le reste est de l'impôt | aucune colonne de composition du revenu hors impôt |
| Déclaration n° 2042 nationale (`dgfip-ir-declarations-2042-nat`) | montants nationaux par case, sans répartition | sert déjà au relevé du complément (C2) ; utilisée ici pour α et pour le transport (§ 3) |
| data.economie.gouv.fr (catalogue « impôt sur le revenu », 5 jeux) | aucun jeu de cases par tranche de RFR | — |
| Insee, *France, portrait social* 2025, éclairage « Entre 2003 et 2022, le revenu des plus aisés… », figure 2 ; DGFiP Analyses n° 08 (janvier 2025), tableau 4 | revenus de capitaux mobiliers : 47,0 % du revenu du 0,1 % en 2022 (19,63 Md€) | les plus-values mobilières sont exclues du revenu (DGFiP Analyses n° 08, encadré 1) ; classement par revenu brut global **par foyer**, et non par RFR par part ; dénominateur sans les plus-values. Le modèle ne sépare pas les plus-values des revenus de capitaux mobiliers : grandeur non reproductible |
| France Stratégie, concentration par montant (0,1 % des foyers recevant le plus de dividendes : 62 % des dividendes en 2020 et 2021 ; tableau 26) | concentration de chaque catégorie, foyers classés par le montant de **cette** catégorie | autre classement que le RFR ; le modèle n'a qu'un poste agrégé ; la concentration de l'agrégat n'est pas publiée |
| Insee ERFS, comptes distribués (DINA) | revenus du patrimoine par niveau de vie | classement par individu et par niveau de vie ; revenus imputés (assurance-vie, livrets) hors du RFR ; autre champ |
| Indicateur tiré de PAR_003 (impôt forfaitaire moyen / 12,8 %) | assiette approchée du prélèvement forfaitaire | impôt : exclu par l'ADR 0004 |

## 8. Limites, et une décision qui revient au manager

- Cible transportée, et non publiée pour 2024 : la seule valeur publiée est celle de 2020 (54 %). Le
  transport repose sur des hypothèses écrites (§ 3), choisies avant tout calcul, et la fourchette en
  couvre l'enveloppe. **Au manager de dire** si ce contrôle transporté suffit au point 2 de l'ADR 0004.
  S'il juge que non, la procédure passe au point 4.
- La décomposition 2020-2021 vient du rapport final du comité, lu dans la copie de vie-publique.fr
  (https://www.vie-publique.fr/files/rapport/pdf/292639.pdf, 7 764 613 octets, sha256
  fe3d8a87c4a8a5046a7771eff96ed63fc2c65eeada506e41166077eda2ce519e, pages 186 à 192). L'URL de l'entrée
  `france-strategie-isf-2023` renvoie « Page non trouvée » (vérifié le 2026-12-14) : à corriger par
  verificateur-sources. Je n'ai pas changé cette entrée.
- Si la passe de correction règle la forme du poste des capitaux sur ce contrôle, ce dernier devient une
  contrainte de construction, comme C3 et C4, et n'est plus une vérification indépendante. Seuls
  l'impôt et les témoins le restent.

## 9. Si IR-REC reste rouge (point 4 de l'ADR 0004)

Choix proposé : **IR-2020**, de préférence à QF-2013. Les mêmes séries existent pour les revenus 2020
(PAR_003 onglet a2020, taux marginal 2020, IRCOM 2021, déclaration n° 2042 de 2020). Surtout, la
grandeur de ce pré-enregistrement y devient un contrôle du même millésime : 54 % publiés, sans
transport, avec une fourchette réduite à la précision de la source, au champ et à la mesure, soit
environ ± 2 à 3 points. Il en irait de même pour les neuf fractiles de 99 à 99,9 (§ 2). Cible, marges et
témoins d'IR-2020 seraient à extraire et à geler avant toute construction ; rien n'en a été calculé ici.

## 10. Besoins des autres agents (à relayer par le manager)

**data-engineer : `validation/donnees/ir_rec_sommet.json`** (format des autres fichiers du dossier : `format`,
`version_format`, `titre`, `episode: IR-REC`, `usage: contrôle du sommet pré-enregistré (jamais une
marge)`, `provenance`, `colonnes`, `lignes`) :

1. Provenance :
   - (a) note de 2022 :
     https://www.strategie-plan.gouv.fr/files/files/Publications/Points%20de%20vue/2022-10-20%20-%20Point%20de%20vue%20Gros%20dividendes%20-%20Plus-values/FS-2022-PDV_Distribution%20dividendes%20en%202020_20oct.pdf
     (834 704 octets, sha256 9470859437bf1a620e1a9ebe73f3c3da20ad2ed6e02b4e2f7b2d1d558caea4e1), p. 7 ;
   - (b) troisième rapport : https://www.vie-publique.fr/files/rapport/pdf/281944.pdf (4 338 744 octets,
     sha256 0803fbc4f94dde1291fce67e75697570801d130e1407fcd038b315db8736b817), p. 81 ;
   - (c) rapport final, copie du § 8, p. 191 ;
   - (d) exports de `ir-declarations-2042-nat` pour les années 2020 et 2021 (même requête que pour 2024,
     avec `annee=date'2020'` et `date'2021'`), avec leur sha256.
2. Lignes de la série publiée : S au-delà de 99,9 pour 2017 à 2020 (54 % écrit pour 2020 ; les autres
   années et les neuf fractiles de 2020 en lecture du graphique, avec un champ `nature: ecrit |
   lecture_graphique`, sans arrondir mes lectures).
3. Masses 2020 et 2021 des cases 2DC, 2TR, 3VG, 3UA, 1AJ et 1BJ (2024 est déjà dans
   `decl2042_cases.json`, mais 1AJ et 1BJ n'y sont pas : à ajouter dans le nouveau fichier).
4. Bloc `preenregistrement` : fourchette de S 0,55 à 0,73, borne basse de 0,55 × min(1, ᾱ / 0,96), renvoi
   à ce fichier. Ce sont des valeurs de ce texte, et non de la source : data-engineer les recopie sans
   les modifier.

**data-scientist (passe T0.3)** : rendre accessibles à la validation, par foyer et dans l'ordre des foyers
de `menages.json`, les montants de chaque poste du complément de RFR (m_{p,i}, en euros). La méthode est
la même que pour `salaires_exoneres`, qui sort de `construire` sans entrer dans `menages.json`.
Recommandation, qui reste son choix : un poste propre aux cases 2DC, 2TR, 3VG et 3UA (α = 1), ce qui
resserre la fourchette (§ 4).

**econometre (T0.4)** : implémenter le § 5 dans `validation/ir_rec.py` (section « Contrôles hors impôt »),
tester G1 sur une population jouet dont le résultat se calcule à la main, puis rapporter le verdict.

## 11. Décision du manager (2026-12-14, avant tout calcul)

1. **Le contrôle transporté est accepté** pour le point 2 de l'ADR 0004 : la grandeur est un revenu (pas un
   impôt), la source est publiée et ouverte, le transport et la fourchette sont fixés ici avant tout calcul, et
   la règle de mesure est mécanique. Sa faiblesse est écrite et acceptée : il ne détecte qu'un écart de plus
   de 9 à 14 points autour de 64 %. S'il est tenu, la passe de correction n'a pas à modifier le sommet : elle
   s'en tient aux autres contrôles hors impôt, sans réglage supplémentaire.
2. **Épisode de repli : IR-2020** (point 4 de l'ADR 0004). Sa cible, ses marges et ses témoins sont extraits
   et gelés **avant** la passe de correction de la population, et sa grandeur du sommet (54 % en 2020) est
   déclarée dès maintenant comme **contrôle de validation** d'IR-2020 : elle ne sert à aucun réglage.
3. Après la passe, le README de la population dira si ce contrôle a servi à régler la forme du poste des
   capitaux ; dans ce cas, il n'est plus une vérification indépendante (comme C3 et C4).
