# Annexe de FIS-001 : éléments du revenu fiscal de référence hors revenu imposé au barème (revenus 2024)

Auteur : eco-fiscalite, 2026-12-14 (tâche C1 du diagnostic `validation/diagnostics/IR-REC-2026-12-14.md`).
Usage : table de référence de la correction C2 (data-scientist), qui étend le relevé `complement_rfr_euros`
de `pipeline/population/structure_a_priori.yaml`. Aucune valeur d'impôt ni aucun témoin n'a servi à
l'établir : la liste découle de la définition légale, les montants de l'export de la déclaration n° 2042.

## 1. Définition retenue

Le revenu fiscal de référence (RFR) est « égal au montant net des revenus et plus-values retenus pour le calcul
de l'impôt sur le revenu (après application du quotient aux revenus exceptionnels ou différés […]), majoré du
montant » d'une liste fermée d'éléments (brochure pratique IR 2025, p. 326, qui renvoie à CGI art. 1417 IV et
à BOI-IF-TH-10-50-30-20). La note 6 de la même page précise que les revenus « retenus » comprennent les revenus
soumis au barème **et** les revenus et plus-values imposés à un taux proportionnel (sauf l'exit tax).

Pour FIS-001 : `RFR = R + C`, où `R` est le revenu net imposable au barème (équation 6) et `C =
complement_rfr_euros` regroupe **tout ce qui est dans le RFR sans être dans R** :

1. les revenus imposés à un taux proportionnel ou par un prélèvement libératoire (PFU, prélèvement de 7,5 %,
   versement libératoire des micro-entrepreneurs, plus-values immobilières…) ;
2. les revenus exonérés que l'article 1417 IV ajoute (heures supplémentaires, prime de partage de la valeur,
   salaires exonérés de source étrangère, impatriés, bénéfices exonérés des régimes zonés…) ;
3. les abattements et charges que l'article 1417 IV ajoute (abattement de 40 % sur les dividendes au barème,
   abattements pour durée de détention et abattement fixe des dirigeants, cotisations d'épargne retraite
   déduites).

Textes : brochure pratique IR 2025 (sources ouvertes le 2026-12-14, entrées `dgfip-brochure-ir-2025-*` du
registre, statut `a_verifier`) ; CGI art. 1417 IV (`cgi-art-1417`) et BOFiP BOI-IF-TH-10-50-30-20
(`bofip-boi-if-th-10-50-30-20`) **non ouverts** : Légifrance refuse l'accès automatisé, la section du BOFiP
(§ 100 et suivants) n'est pas servie ; à vérifier par un humain.

Montants : `dgfip-ir-declarations-2042-nat` (vérifiée), export du 2026-12-14, sha256 f61726323b78…d157,
revenus 2024, **national, non-résidents compris** (la source ne publie pas la part des résidents par case ;
les non-résidents font 0,72 % des foyers et 0,52 % du RFR dans IRCOM). Md€ = milliards d'euros.

## 2. Table des éléments retenus

Colonnes : **Décl.** = somme des nombres de déclarations où les cases du groupe sont remplies (un foyer
peut compter plusieurs fois) ; **coef.** = part du montant déclaré qui entre dans le RFR ; **RFR** = montant déclaré × coef. ;
**IRCOM** = l'élément est-il compris dans les montants de salaires (930,512 Md€) ou de pensions
(392,816 Md€) d'IRCOM, sur lesquels la population est calée ; **fichier** = présence des cases dans
`validation/donnees/decl2042_cases.json` (« non » = à ajouter à `CASES_2042`, `pipeline/build/validation.py`).

| Groupe | Élément (fondement cité par la brochure) | Cases n° 2042 | Catégorie | Décl. | Déclaré (Md€) | Coef. | RFR (Md€) | IRCOM | Source (brochure 2025) | Fichier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1 | Heures supplémentaires et complémentaires, jours de repos et RTT monétisés exonérés (art. 81 quater ; LFR 2022 art. 5) | 1GH, 1HH, 1IH, 1JH | salaires | 12 845 079 | 21,831 | 1 | 21,831 | oui, salaires (inférence a) | p. 104 ; p. 326 | oui |
| S2 | Prime de partage de la valeur exonérée (loi 2022-1158) | 1AD, 1BD, 1CD, 1DD | salaires | 2 192 621 | 2,286 | 1 | 2,286 | oui, salaires (a) | p. 104-105 ; p. 326 | oui |
| S3 | Pourboires exonérés (LF 2022 art. 5) | 1PB, 1PC, 1PD, 1PE | salaires | 7 120 | 0,026 | 1 | 0,026 | probablement non (b) | p. 104 ; p. 326 | oui |
| S4 | Salaires exonérés de source étrangère et des salariés détachés (art. 81 A ; conventions) | 1AC, 1BC, 1CC, 1DC | salaires | 66 983 | 2,511 | ≈ 0,9 (c) | ≈ 2,260 | oui, salaires, pour le brut (a) | p. 112 ; p. 326 | oui |
| S5 | Revenus exonérés des impatriés (art. 155 B) | 1DY, 1EY | salaires | 19 161 | 1,175 | 1 | 1,175 | oui, salaires (a) | p. 97, p. 111 ; p. 326 | oui |
| S6 | Salaires exonérés des agents d'assurance en ZFU-TE (art. 93-1 ter, 44 octies A) | 1AQ, 1BQ | salaires | 119 | 0,002 | 1 | 0,002 | probablement non (b) | p. 111 ; p. 326 | **non** |
| S7 | Droits d'un CET ou jours de congé affectés à l'épargne retraite d'entreprise (art. 81, 18°) | 1SM, 1DN | salaires | 22 042 | 0,045 | 1 | 0,045 | probablement non (b) | p. 111 ; p. 326 | **non** |
| P1 | Pensions exonérées de source étrangère (conventions) | 1AH, 1BH, 1CH, 1DH | pensions | 22 629 | 0,384 | ≈ 0,9 (c) | ≈ 0,346 | indéterminé (d) | p. 112 ; p. 326 | oui |
| P2 | Pensions de retraite en capital au prélèvement de 7,5 % (art. 163 bis II), après abattement spécifique de 10 % non plafonné | 1AT, 1BT, 1CT, 1DT | pensions | 35 734 | 1,506 | 0,9 | 1,355 | indéterminé (d) | p. 114 ; p. 326 | **non** |
| K1 | Dividendes ouvrant droit à l'abattement de 40 % (PFU ; ou abattement de 40 % seul si option 2OP, voir § 5) | 2DC, 2FU | capitaux | 11 520 147 | 50,309 | 1 (e) | 50,309 | non | p. 123 ; p. 326 | oui |
| K2 | Intérêts et produits de placement à revenu fixe, prêts participatifs (PFU) | 2TR, 2TT | capitaux | 12 272 333 | 10,451 | 1 (e) | 10,451 | non | note 6 p. 326 ; p. 119-120 | 2TT **non** |
| K3 | Autres revenus distribués (PFU) | 2TS | capitaux | 572 985 | 1,349 | 1 (e) | 1,349 | non | note 6 p. 326 ; p. 123 | oui |
| K4 | Revenus au prélèvement libératoire : assurance-vie de 8 ans et plus (2DH) et de moins de 8 ans (2XX), versements avant le 27.9.2017 ; autres prélèvements libératoires (2EE) | 2DH, 2XX, 2EE | capitaux | 989 656 | 4,927 | 1 | 4,927 | non | p. 121, p. 128, p. 132 ; p. 326 | 2XX **non** |
| K5 | Assurance-vie de 8 ans et plus, versements depuis le 27.9.2017 (PFU 7,5 % ou 12,8 %) | 2VV, 2WW (pas 2UU, qui en est le total) | capitaux | 748 285 | 0,521 | ≤ 1 (f) | ≤ 0,521 | non | note 6 p. 326 ; p. 127-128 | **non** |
| K6 | Assurance-vie de moins de 8 ans, versements depuis le 27.9.2017 (PFU) | 2ZZ | capitaux | 660 627 | 0,910 | 1 (e) | 0,910 | non | note 6 p. 326 ; p. 127 | oui |
| K7 | Produits des plans d'épargne retraite, sortie en capital (PFU) | 2TZ | capitaux | 92 937 | 0,216 | 1 (e) | 0,216 | non | note 6 p. 326 ; p. 114 | **non** |
| K8 | Bons et contrats de capitalisation étrangers au PFU ou déjà soumis au prélèvement libératoire | 2VM, 2VO, 2VP | capitaux | 1 288 | 0,021 | 1 | 0,021 | non | formulaire 2042 C | **non** |
| K9 | Revenus de capitaux exonérés des impatriés (50 %, art. 155 B) | 2DM | capitaux | 4 539 | 0,057 | 1 | 0,057 | non | p. 133 ; p. 326 | oui |
| V1 | Plus-values de cession de valeurs mobilières, **avant** abattement pour durée de détention | 3VG | capitaux | 200 368 | 18,777 | 1 | 18,777 | non | p. 136, p. 138 | oui |
| V2 | Plus-values des dirigeants partant à la retraite ou à abattement renforcé, **avant** abattement (art. 150-0 D ter, 150-0 D 1 quater) | 3UA | capitaux | 11 485 | 4,734 | 1 | 4,734 | non | p. 136, p. 139 | oui |
| V3 | Plus-values immobilières (art. 150 U à 150 UD), montant net imposé | 3VZ | capitaux | 219 801 | 1,674 | 1 | 1,674 | non | p. 152 ; p. 326 | oui |
| V4 | Actifs numériques (12,8 %), gain de clôture anticipée du PEA, profits sur instruments financiers | 3AN, 3VT, 3PI | capitaux | 25 813 | 0,382 | 1 (e) | 0,382 | non | note 6 p. 326 ; formulaire 2042 C | **non** |
| V5 | Gains de cession de bons de souscription de parts de créateur d'entreprise et gains taxables à 18, 30 ou 41 % | 3SJ, 3SK, 3TJ, 3VD, 3VI, 3VF | capitaux | 4 301 | 0,397 | 1 | 0,397 | non | note 6 p. 326 ; formulaire 2042 C | **non** |
| V6 | Produits et plus-values exonérés des structures de capital-risque ; plus-values exonérées des impatriés (50 %) | 3VC, 3VQ | capitaux | 9 911 | 0,152 | 1 | 0,152 | non | p. 141 ; p. 326 | oui |
| V7 | Plus-values dont le report a expiré en 2024 (avant abattement) et complément de prix | 3SB, 3WE, 3WN, 3XN, 3WI, 3WJ (pas 3WP, compris dans 3WN et 3XN) | capitaux | 1 239 | 1,531 | 1 | 1,531 | non | p. 142, p. 144 | **non** |
| I1 | Micro-entrepreneurs au versement libératoire (art. 151-0) : bénéfice après abattement de 71 % (ventes), 50 % (services), 34 % (BNC) | 5TA, 5UA, 5VA ; 5TB, 5UB, 5VB ; 5TE, 5UE, 5VE | indépendants | 852 167 | 13,093 (recettes) | 0,29 ; 0,50 ; 0,66 (g) | 6,647 | non | p. 158-159 ; p. 326 | oui |
| I2 | Bénéfices exonérés des régimes zonés et des entreprises nouvelles ou innovantes (art. 44 sexies à 44 septdecies ; formulaire : « art. 1417, IV, b ») | BIC : 5KB, 5LB, 5MB, 5KN, 5LN, 5MN, 5NB, 5OB, 5NN, 5ON, 5PN ; BNC : 5QB, 5RB, 5SB, 5HP, 5IP, 5JP, 5HK, 5JK, 5TH, 5UH, 5VH ; BA : 5HB, 5IB, 5XA, 5YA, 5ZA | indépendants | 104 270 | 2,539 | 1 | 2,539 | non | p. 158, p. 162 ; p. 326 | 5HB, 5IB, 5KB, 5LB, 5QB, 5RB oui ; les 21 autres **non** |
| I3 | Plus-values professionnelles à 12,8 % et produits des inventeurs à 10 % (taux proportionnels) | 5HE, 5IE, 5HR, 5IR, 5HX, 5IX, 5KE, 5LE, 5KQ, 5LQ, 5KV, 5LV, 5NE, 5OE, 5NQ, 5QD, 5RD, 5SO, 5NT, 5TC | indépendants | 13 871 | 0,959 | 1 | 0,959 | non | note 6 p. 326 | **non** |
| I4 | Abattement de 50 % des jeunes artistes de la création plastique (art. 93-9) | 5QL, 5RL | indépendants | 407 | 0,004 | 1 | 0,004 | non | p. 326 | **non** |
| C1 | Cotisations d'épargne retraite déduites (art. 163 quatervicies) | 6NS, 6NT, 6NU, 6QS, 6QT, 6QU, 6RS, 6RT, 6RU | charges déduites | 2 827 762 | 9,639 | ≤ 1 (h) | ≤ 9,639 | non | p. 326 | oui |
| E1 | Autres revenus exonérés par convention et revenus des fonctionnaires internationaux (taux effectif) | 8TI | autres | 23 019 | 0,180 | 1 | 0,180 | non | p. 112 ; p. 326 | **non** |
| | **Total** | | | | | | **≈ 145,70** | | | |

Sous-totaux du RFR par catégorie (Md€, national) : salaires 27,62 ; pensions 1,70 ; capitaux 96,41 ;
indépendants 10,15 ; charges déduites 9,64 ; autres 0,18.

Notes :
- (a) **Inférence chiffrée, pas écrite par la source** (diagnostic, § 3.1) : salaires imposables (1AJ à 1DJ,
  1AP à 1DP, 1AA à 1DA, 1AF à 1DF, 1AG à 1DG, 1GB à 1JB : 902,909 Md€) + S1 + S2 + S4 + S5 (27,803 Md€)
  = 930,712 Md€, contre 930,512 Md€ dans IRCOM (+0,02 %).
- (b) La somme (a) dépasse déjà IRCOM de 0,20 Md€ ; y ajouter S3, S6, S7 (0,07 Md€) l'éloignerait encore.
  Montants négligeables.
- (c) Retenus après déduction de 10 % ou frais réels (1AE à 1CE, 0,045 Md€) pour les salaires, après
  abattement de 10 % pour les pensions (brochure p. 112) : appliquer les équations 1 et 2 de FIS-001 à ces
  montants. 0,9 est l'ordre de grandeur, pas la règle.
- (d) La somme des pensions d'IRCOM se retrouve à 0,02 % près par plusieurs combinaisons de cases, avec ou
  sans 1AH et 1AT (par exemple 1AS + 1AL + 1AM + 1AZ + 1AW + 1AR + 1AH, à 0,015 %, ou 1AS + 1AL + 1AM + 1AZ
  + 1AT, à 0,04 %) : l'appartenance ne peut pas être tranchée. Effet au plus 1,9 Md€ de pensions, sans effet
  sur `R` total (voir § 4).
- (e) Coefficient 1 sans option 2OP ; avec option, la part imposée au barème passe dans `R` (§ 5).
- (f) Le RFR retient ces produits après l'abattement annuel de 4 600 € ou 9 200 € (brochure p. 127 : imputé
  d'abord sur 2CH, puis 2DH, puis ces produits) ; l'article 1417 IV ne réintègre pas cet abattement (absent
  de la liste p. 326). Le montant net n'est pas publié : 0,521 Md€ est une borne haute (moyenne de 700 € par
  déclaration, sous l'abattement).
- (g) Abattement minimal de 305 € par activité ignoré (effet négligeable). Plafond d'éligibilité : RFR de
  2022 ≤ 27 478 € par part, majoré de 50 % par demi-part (p. 158-159), à respecter par C2.
- (h) Les cases portent les cotisations versées ; la déduction est limitée au plafond (cases 6PS à 6PU, non
  relevées) : 9,639 Md€ est une borne haute du montant déduit, donc réintégré.

## 3. Cases examinées et écartées (ne pas ajouter au complément)

| Cases | Montant (Md€) | Raison | Source |
| --- | --- | --- | --- |
| 2CH | 1,947 | **Retiré des 11 cases du J0.** Produits d'assurance-vie de 8 ans et plus, versements avant le 27.9.2017, sans prélèvement libératoire : « soumis au barème » après l'abattement de 4 600 / 9 200 € ; ils sont dans `R`, pas dans le complément. L'abattement n'est pas réintégré au RFR. | p. 127 |
| 2YY, 2GO | 0,042 ; 0,029 | Imposés au barème (ancien régime de l'assurance-vie de moins de 8 ans ; structures à régime privilégié) : dans `R` | p. 121 (formulaire) |
| 2UU | 0,515 | Total prérempli que le contribuable répartit en 2VV et 2WW : double compte de K5 | p. 128 |
| 3SG, 3SL, 3VA, 3TK | 4,249 (3SG + 3SL + 3VA) | Abattements déjà compris dans 3VG et 3UA, déclarés **avant** abattement : double compte | p. 138-139 |
| 3WP | 0,634 | Montant après abattement des plus-values dont le report a expiré : compris dans 3WN et 3XN (avant abattement), double compte | p. 144 |
| 3WH, 3WG | 22,173 ; 6,518 | Plus-values de 2024 placées en report d'imposition (art. 150-0 B ter) : « pas retenue pour la détermination du RFR de l'année de réalisation de l'apport » | p. 143 |
| 3WA, 3WM, 3XA, 3XM | — | Plus-values en sursis de paiement (exit tax) : exclues par la note 6 | p. 326 |
| 3VW | 0,049 | Plus-value exonérée (première cession d'un logement) : « pas prise en compte pour le RFR » | p. 152 |
| 3VH | 1,444 | Moins-value de l'année : 3VG est déjà net des moins-values ; ne pas la soustraire une seconde fois | p. 136 |
| 3SE | 0,093 | Non-résidents : hors du champ de la population | p. 141 |
| 1UZ, 1WZ, 1VZ | 0,639 | Abattements sur gains d'acquisition d'actions gratuites (art. 80 quaterdecies, 200 A) : absents de la liste p. 326, qui ne cite que les abattements de l'art. 150-0 D et 150-0 D ter sur les plus-values de cession. **À trancher sur Légifrance** ; écartés au J0, biais ≤ 0,64 Md€ | p. 326 |
| 5HM, 5IM, 5JM ; 5HG ; 5HY | 0,296 ; 0,372 ; 0,933 | Abattement des jeunes agriculteurs, plus-values professionnelles exonérées soumises aux seules contributions sociales, revenus soumis aux seules contributions sociales : absents de la liste p. 326 | p. 326 |
| 1TT, 1UT, 1TZ, 1NX, 1OX, 1NY, 1OY, 3VJ, 3VK | 1,420 | Gains imposés au barème selon les règles des salaires : dans `R` (résidu `autres_revenus_nets_euros`) | formulaire 2042 C |
| 1AI à 1DI | 1,132 | Capital de PER imposé au barème sans abattement de 10 % : dans `R` | p. 114 |
| 2BH, 2CG, 2DF, 2DG, 2DI, 3VN, 8TR, 8TQ, 8TH, 8TV, 8TX | 62,968 (2BH + 2CG + 2DF) | Assiettes des prélèvements sociaux, informatives : revenus déjà déclarés ailleurs, double compte | formulaire 2042 C |
| 8TK | 23,108 | Revenus étrangers déjà déclarés dans les cases de revenus (1AF, 1AG…) pour le crédit d'impôt égal à l'impôt français : double compte | formulaire 2042 C |
| 2CK, 3WR, 3WS, 3WT, 3TA, 8TN, 8TA | — | Montants d'impôt ou de crédit : jamais dans le RFR, jamais dans la population | — |
| 6DE, 6EL, 6EM, 6GU, 6GP, 6GI, 6GJ, 6DD, 6EU, 6DG | — | Charges déductibles **non** réintégrées au RFR (CSG déductible, pensions alimentaires…) : restent déduites de `R` et du RFR | p. 326 (absentes de la liste) |
| 0XX | 2,662 | Revenus au quotient : traitement au § 4, aucun montant au complément | p. 325-326 |

## 4. Revenus au quotient (0XX) : tranché

La brochure (p. 325, « Précision », et p. 326) est explicite : le RFR retient le revenu exceptionnel ou différé
**pour son montant divisé par le coefficient** (4 pour un revenu exceptionnel ; nombre d'années d'échéance
plus un pour un revenu différé). Le RFR publié contient donc `Q / n`, pas `Q` : au plus 1,33 Md€ (`n` = 2), et
0,67 Md€ si tout `Q` relevait du coefficient 4 ; la source ne publie pas la répartition.

**Règle retenue : aucun montant de 0XX dans le complément.** `Q / n` reste dans `R` (il y arrive par le résidu
`autres_revenus_nets_euros`, puisque le RFR cible le contient). FIS-001 le soumet une fois au barème :
`Imp(R + Q/n) − Imp(R)`, quand la loi (art. 163-0 A, exemple p. 324-325) prélève `n × [Imp(R + Q/n) − Imp(R)]`
et nomme le résultat « droits simples ». Raison du choix : la règle légale de l'assiette (le RFR contient
`Q / n`) est respectée ; parmi les deux traitements possibles sans système du quotient, c'est celui qui
s'écarte le moins de l'impôt légal (mettre `Q / n` au complément annule l'impôt sur ces revenus).

Biais, de sens connu : si la cible d'IR-REC comprend l'impôt des revenus au quotient (ce que suggère le terme
« droits simples » de la brochure ; question 3 de FIS-001), le modèle est **plus bas** d'environ
`(n − 1) × [Imp(R + Q/n) − Imp(R)]`, soit de l'ordre de `(1 − 1/n) × t × Q` au taux marginal `t` ; si la cible ne
le comprend pas, le modèle est **plus haut** de `Imp(R + Q/n) − Imp(R)` ≈ `t × Q / n`. Dans les deux cas,
au plus quelques dixièmes de milliard. La base n'est jamais 2,66 Md€.

## 5. Option pour le barème (2OP) : tranché pour le J0

2 540 106 foyers cochent 2OP (6,1 % des foyers). Avec l'option, tous leurs revenus de capitaux et plus-values
de K1 à K6, V1, V2, V4 passent au barème ; seuls restent hors de `R` l'abattement de 40 % sur 2DC et 2FU, les
abattements 3SG et 3SL et l'abattement fixe 3VA (réintégrés au RFR, p. 123, p. 138-139, p. 326) ; 2DH, 2XX et
2EE restent au prélèvement libératoire.

**Règle retenue au J0 : tous les foyers sont traités comme sans option** (montants entiers au complément).
La source ne croise pas 2OP avec les montants : imputer l'option demanderait une règle de choix (par exemple
selon le taux marginal) qui ferait dépendre la population du barème, ce que le J0 évite. Biais de sens connu :
`R` est sous-estimé, et le complément surestimé, de la part imposée au barème des revenus de capitaux des
foyers optants (au plus 60 % de leurs dividendes et 100 % de leurs intérêts et plus-values nettes
d'abattement) ; l'impôt du modèle est donc **plus bas**. Montant non publié. Extension proposée pour le J1 :
variable `option_bareme_capitaux` imputée, avec la répartition ci-dessus.

## 6. Relecture des 11 cases du J0

| Case | Verdict |
| --- | --- |
| 2DC, 2FU | Gardées. Disjointes (2FU : PEA non coté, hors 2DC, p. 123). Montant brut, abattement de 40 % compris (option : § 5). |
| 2TR, 2TS | Gardées (PFU). |
| 2CH | **Retirée** : imposée au barème (§ 3). −1,947 Md€. |
| 2DH, 2EE | Gardées (prélèvement libératoire, explicitement retenu pour le RFR, p. 128 et p. 132). |
| 2ZZ | Gardée (PFU 12,8 %). |
| 3VG, 3UA | Gardées, disjointes : « Ne déclarez pas ligne 3VG […] uniquement ligne 3UA » (p. 136). Déclarées avant abattement, ce que le RFR retient (p. 138-139) : n'ajouter ni 3SG, ni 3SL, ni 3VA. |
| 3VZ | Gardée (p. 152). |
| Manquants dans le même domaine | 2XX, 2VV, 2WW, 2TT, 2TZ, 2VM, 2VO, 2VP, 2DM, 3AN, 3VT, 3PI, 3SJ, 3SK, 3TJ, 3VD, 3VI, 3VF, 3VC, 3VQ, 3SB, 3WE, 3WN, 3XN, 3WI, 3WJ : +3,40 Md€ (table du § 2). |

## 7. Bilan et règles pour C2

| Agrégat (national, non-résidents compris) | Md€ |
| --- | --- |
| Complément du J0 (11 cases) | 94,956 |
| moins 2CH | −1,947 |
| plus les éléments du diagnostic (S1, S2, S4, S5, P1, C1, I1), S4 et P1 après 10 % | +44,18 |
| plus les autres éléments de la table | +8,51 |
| **Complément retenu (point central)** | **≈ 145,70** |
| Fourchette | de 145,70 − 0,52 (f) − part de (h) non déduite − part 2OP au barème (§ 5) à 145,70 + 0,64 (1UZ, 1WZ) |

Règles pour la population :
1. `C` de chaque foyer est la somme de ses éléments du § 2 ; `R = RFR − C` (inchangé).
2. **Les éléments dont la colonne IRCOM dit « oui » sont retirés des salaires passés à FIS-001** :
   `salaires_declarant_i_euros` ne contient que les salaires imposables (1AJ et assimilées, définition du
   contrat de données) ; la marge de salaires d'IRCOM se compare à salaires imposables + S1 + S2 + S4 (brut)
   + S5. Sinon FIS-001 applique la déduction de 10 % à des sommes exonérées.
3. Pensions : 1AH et 1AT restent dans le complément ; la question de leur présence dans IRCOM (note d) ne
   change pas `R` total (le résidu compense) et ne déplace au plus que 1,9 Md€ entre pensions et résidu.
4. Les montants du § 2 incluent les non-résidents : le contrôle de C2 (« Σ poids × complément = relevé
   étendu, résidents, à 2 % ») doit retirer leur part ; la source ne la donne pas par case.
5. Contraintes de répartition sourcées : heures supplémentaires exonérées plafonnées à 7 500 € par personne
   (p. 104) ; versement libératoire réservé aux foyers sous le plafond de RFR de l'avant-dernière année (g) ;
   S1, S2, S4, S5 n'existent que chez des salariés ; P1, P2 chez des pensionnés ; I1 à I4 chez des
   indépendants. Le reste de la répartition est une hypothèse de construction (`estime`) de data-scientist.
6. Contrôle : la correction se juge sur `C`, jamais sur l'impôt obtenu ni sur les témoins (ADR 0002,
   décision 13).
