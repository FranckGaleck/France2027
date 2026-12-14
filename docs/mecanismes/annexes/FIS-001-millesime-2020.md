# Annexe de FIS-001 : paramètres légaux du millésime 2020 (revenus 2020, déclaration 2021)

Auteur : eco-fiscalite, 2026-12-14 (tâche J1-IR2020-2). Document de travail pour l'épisode IR-2020
(`validation/episodes/IR-2020.yaml`, gelé le 2026-12-14). Rien n'est écrit dans `params/` : l'emplacement des
paramètres d'un autre millésime sera fixé par l'ADR 0005 (architecte). Les 37 identifiants sont ceux de
`params/registre/fiscalite_ir.yaml` (millésime 2024) ; **aucun identifiant nouveau n'est nécessaire**.

Je n'ai lancé ni la population, ni le moteur, ni le calcul de l'impôt de 2020. Le contrôle du § 3 recalcule
des barèmes publiés par la DGFiP hors du moteur. Il n'utilise aucune sortie du modèle, aucune population et
aucune grandeur de la cible d'IR-2020.

## 1. Sources ouvertes et mode d'accès (2026-12-14)

| Abréviation | Entrée du registre | Document | Accès |
| --- | --- | --- | --- |
| **L10** | `bofip-boi-ir-liq-20-10-2021` | BOI-IR-LIQ-20-10, version du 30/03/2021 (barème des revenus 2020) | BOFiP en ligne, version datée |
| **L20** | `bofip-boi-ir-liq-20-20-20-2021` | BOI-IR-LIQ-20-20-20, version du 30/03/2021 (plafonnement du quotient familial) | BOFiP en ligne, version datée |
| **L30** | `bofip-boi-ir-liq-20-20-30-2021` | BOI-IR-LIQ-20-20-30, version du 30/03/2021 (décote) | BOFiP en ligne, version datée |
| **L30b** | `bofip-boi-ir-liq-20-20-30-2020` | BOI-IR-LIQ-20-20-30, version du 15/05/2020 (décote et réduction de 20 %, revenus 2019) | BOFiP en ligne, version datée |
| **BA40** | `bofip-boi-ir-base-40-2021` | BOI-IR-BASE-40, version du 30/03/2021 (abattement des personnes âgées ou invalides) | BOFiP en ligne, version datée |
| **BR35** | `bofip-boi-bareme-000035-2021` | BOI-BAREME-000035, version du 04/05/2021 (déduction de 10 %, colonnes 2019 et 2020) | BOFiP en ligne, version datée |
| **B21** | `dgfip-brochure-ir-2021-calcul` | Brochure pratique IR 2021 (revenus 2020), « Calcul de l'impôt », p. 351 à 364 | **Copie archivée** (voir ci-dessous) |
| **B21S** | `dgfip-brochure-ir-2021-salaires` | Même brochure, « Traitements et salaires », p. 91 à 118 | Copie archivée |
| **B21P** | `dgfip-brochure-ir-2021-pensions` | Même brochure, « Pensions », p. 119 à 124 | Copie archivée |
| **AM21** | `dgfip-brochure-ir-2021-aide-memoire` | Même brochure, aide-mémoire des années 2017 à 2020, p. 55 à 66 | Copie archivée |
| **N21** | `dgfip-brochure-ir-2021-nouveautes` | Même brochure, « Nouveautés », p. 47 | Copie archivée |
| **TM** | `dgfip-ir-taux-marginal` (existante) | Classeur « par taux marginal », onglet `2020` | Copie déjà relevée au J0 |

**Brochure 2021 retirée du site.** impots.gouv.fr répond 404 pour tout le dossier `ir_2021` (seules les
brochures des années non prescrites restent en ligne). J'ai lu les PDF archivés par la Wayback Machine
d'Internet Archive. Leur contenu est celui de la DGFiP : pied de page de la fiche n° 2041-FDC « 2020TIR276
2021-01 », titre « Barème de l'impôt sur les revenus de 2020 ». Empreintes SHA-256 des fichiers lus :

| Fichier (instantané Wayback) | SHA-256 |
| --- | --- |
| `21-calcul_impot_351a364.pdf` (20240716014125) | `dcec128d33ef542d64d0a64f65298b35467603d702df7a39516e68e20528ad02` |
| `06-traitements_salaires_91a118.pdf` (20220302172406) | `9a7910a5716be32b658fc2f6b35720259022c8ca1fc1874b46d6270538b2777b` |
| `07-pensions_119a124.pdf` (20220302052102) | `701599b8c489929f6ee2bd28d55badd59b70dd8b32aded049de75e20f254073a` |
| `aide_memoire.pdf` (20220308060031) | `cfd4b2add4e8f9ce5c277c6be2b4501bc9253da76d8610b23b124f80eaf8aa0b` |
| `nouveautes.pdf` (20220302052309) | `7234f75b770b0183c3d3f99fbaf4536fcec3240a20f18e7c7c5f285af32fa168` |

Chaque valeur du tableau du § 2 est aussi écrite dans un document du BOFiP encore en ligne, sauf
l'abattement sur les pensions (taux, minimum et plafond), les règles de parts et la réfaction outre-mer. Pour
ces valeurs, les seules sources ouvertes sont des copies archivées (B21, B21P, AM21). Le § 3 les recoupe en
partie (les parts et le barème).

**Légifrance** répond 403 avec une page de défi Cloudflare (tentative unique du 2026-12-14). Rien n'a été
contourné. Les relevés à faire à la main sont au § 6.

## 2. Les 37 paramètres au millésime 2020

Tous les paramètres ont la nature `legal` et la distribution `fixe`, avec basse = centrale = haute (valeur
légale, ADR 0003-D8). Ils sont **lus** par moi dans les sources citées, le 2026-12-14. Le statut proposé est
`a_verifier`, jusqu'au contrôle de verificateur-sources ; les articles du CGI et des lois restent non ouverts.
La colonne 2024 sert de comparaison.

| Identifiant | 2020 | 2024 | Source principale (§ ou page) | Recoupements | Statut |
| --- | --- | --- | --- | --- | --- |
| `fiscal.ir.bareme.tranche_1.seuil` | 0 | 0 | L10 § 40 (« n'excédant pas 10 084 euros ») | B21 p. 353 tableau 5 ; B21 p. 362 rubrique 5 | lue, a_verifier |
| `fiscal.ir.bareme.tranche_1.taux` | 0 | 0 | L10 § 40 | B21 p. 353 tableau 5 | lue, a_verifier |
| `fiscal.ir.bareme.tranche_2.seuil` | 10 084 | 11 497 | L10 § 40 | B21 p. 353 tableau 5 et exemple ; p. 362 ; TM onglet 2020 ; § 3 | lue, a_verifier |
| `fiscal.ir.bareme.tranche_2.taux` | 0,11 | 0,11 | L10 § 40 | B21 p. 353, 362 ; TM | lue, a_verifier |
| `fiscal.ir.bareme.tranche_3.seuil` | 25 710 | 29 315 | L10 § 40 | B21 p. 353, 362 ; TM ; § 3 | lue, a_verifier |
| `fiscal.ir.bareme.tranche_3.taux` | 0,30 | 0,30 | L10 § 40 | B21 p. 353, 362 ; TM | lue, a_verifier |
| `fiscal.ir.bareme.tranche_4.seuil` | 73 516 | 83 823 | L10 § 40 | B21 p. 353, 362 ; TM ; § 3 | lue, a_verifier |
| `fiscal.ir.bareme.tranche_4.taux` | 0,41 | 0,41 | L10 § 40 | B21 p. 353, 362 ; TM | lue, a_verifier |
| `fiscal.ir.bareme.tranche_5.seuil` | 158 122 | 180 294 | L10 § 40 | B21 p. 353, 362 ; TM ; § 3 | lue, a_verifier |
| `fiscal.ir.bareme.tranche_5.taux` | 0,45 | 0,45 | L10 § 40 | B21 p. 353, 362 ; TM | lue, a_verifier |
| `fiscal.ir.qf.parts_base_personne_seule` | 1 | 1 | B21 p. 351 tableau 1 | B21 p. 362 rubrique 4 | lue, a_verifier |
| `fiscal.ir.qf.parts_base_couple` | 2 | 2 | B21 p. 351 tableau 1 | B21 p. 362 | lue, a_verifier |
| `fiscal.ir.qf.majoration_enfant_rang_1_2` | 0,5 | 0,5 | B21 p. 351 tableau 1 (mariés : 2,5 puis 3 parts ; personne seule, case T : 2 puis 2,5) | B21 p. 362 | lue, a_verifier |
| `fiscal.ir.qf.majoration_enfant_rang_3_plus` | 1 | 1 | B21 p. 351 tableau 1 (mariés : 4, puis 5 parts ; « en ajoutant une part ») | B21 p. 362 | lue, a_verifier |
| `fiscal.ir.qf.majoration_parent_isole` | 0,5 | 0,5 | B21 p. 351 tableau 1, renvoi 6 | B21 p. 362 renvoi e | lue, a_verifier |
| `fiscal.ir.qf.majoration_ancien_parent_isole` | 0,5 | 0,5 | B21 p. 351 tableau 1, renvoi 2 (case L : 1,5 part) | B21 p. 355 (« case L : 1,5 part ») | lue, a_verifier |
| `fiscal.ir.qf.plafond_demi_part` | 1 570 | 1 791 | L20 § 40 | B21 p. 352, 363 ; AM21 p. 55 ; § 3 | lue, a_verifier |
| `fiscal.ir.qf.plafond_parent_isole` | 3 704 | 4 224 | L20 § 70 | B21 p. 353, 363 ; AM21 p. 55 ; § 3 | lue, a_verifier |
| `fiscal.ir.qf.plafond_ancien_parent_isole` | 938 | 1 069 | L20 § 100 | B21 p. 353, 363 ; AM21 p. 55 ; § 3 | lue, a_verifier |
| `fiscal.ir.qf.reduction_complementaire_veuf` | 1 748 | 1 993 | L20 § 210 | B21 p. 353, 363 (ligne D) ; AM21 p. 55 ; § 3 | lue, a_verifier |
| `fiscal.ir.decote.plafond_personne_seule` | 779 | 889 | L30 § 1 et § 40 | B21 p. 353, 363 (rubrique 7) ; AM21 p. 65 note 6 ; § 3 | lue, a_verifier |
| `fiscal.ir.decote.plafond_couple` | 1 289 | 1 470 | L30 § 1 et § 40 | idem | lue, a_verifier |
| `fiscal.ir.decote.taux` | 0,4525 | 0,4525 | L30 § 40 (« 45,25 % pour l'imposition des revenus de 2020 ») | idem | lue, a_verifier |
| `fiscal.ir.outre_mer.gmr.taux` | 0,30 | 0,30 | B21 p. 354 (« Contribuables domiciliés dans les DOM ») | B21 p. 363 ; AM21 p. 65 | lue, a_verifier |
| `fiscal.ir.outre_mer.gmr.plafond` | 2 450 | 2 450 | B21 p. 354 | B21 p. 363 ; AM21 p. 65 (2 450 € en 2018, 2019 et 2020) | lue, a_verifier |
| `fiscal.ir.outre_mer.guyane_mayotte.taux` | 0,40 | 0,40 | B21 p. 354 | B21 p. 363 ; AM21 p. 65 | lue, a_verifier |
| `fiscal.ir.outre_mer.guyane_mayotte.plafond` | 4 050 | 4 050 | B21 p. 354 | B21 p. 363 ; AM21 p. 65 | lue, a_verifier |
| `fiscal.ir.abattement_salaires.taux` | 0,10 | 0,10 | BR35 § 70 (« déduction forfaitaire de 10 % ») | B21S p. 110 ; B21 p. 361 | lue, a_verifier |
| `fiscal.ir.abattement_salaires.minimum` | 442 | 504 | BR35 § 70, colonne « Montant 2020 » | B21S p. 110 ; B21 p. 361 (« au minimum de 442 € ») ; AM21 p. 55 ; BOI-BAREME-000035 du 23/05/2022, colonne 2020 | lue, a_verifier |
| `fiscal.ir.abattement_salaires.plafond` | 12 652 | 14 426 | BR35 § 70, colonne « Montant 2020 » | B21S p. 110 (par membre du foyer) ; B21 p. 361 ; AM21 p. 55 ; BOI-BAREME-000035 du 23/05/2022 | lue, a_verifier |
| `fiscal.ir.abattement_pensions.taux` | 0,10 | 0,10 | B21P p. 121 (« Abattement de 10 % ») | B21 p. 361 | lue, a_verifier |
| `fiscal.ir.abattement_pensions.minimum` | 394 | 450 | B21P p. 121 (« 394 € pour chacun des titulaires ») | B21 p. 361 ; AM21 p. 55 | lue, a_verifier |
| `fiscal.ir.abattement_pensions.plafond` | 3 858 | 4 399 | B21P p. 121 (« 3 858 € par foyer ») | B21 p. 361 ; AM21 p. 55 | lue, a_verifier |
| `fiscal.ir.abattement_age.seuil_1` | 15 340 | 17 510 | BA40 § 60 | B21 p. 352, 362 ; AM21 p. 65 | lue, a_verifier |
| `fiscal.ir.abattement_age.montant_1` | 2 448 | 2 796 | BA40 § 60 | B21 p. 352, 362 ; AM21 p. 65 | lue, a_verifier |
| `fiscal.ir.abattement_age.seuil_2` | 24 690 | 28 170 | BA40 § 60 | B21 p. 352, 362 ; AM21 p. 65 | lue, a_verifier |
| `fiscal.ir.abattement_age.montant_2` | 1 224 | 1 398 | BA40 § 60 | B21 p. 352, 362 ; AM21 p. 65 | lue, a_verifier |

**Indexation.** L10 (remarque du § 40) écrit que l'article 2 de la loi n° 2020-1721 du 29 décembre 2020
indexe les tranches de 0,2 % (prévision de l'IPC hors tabac de 2020 par rapport à 2019). Les colonnes 2019 et
2020 d'AM21 et de BR35 vont dans ce sens, sans que la loi soit ouverte : 1 567 → 1 570, 441 → 442,
12 627 → 12 652, 393 → 394, 3 850 → 3 858. Le taux de la décote (45,25 %) et la réfaction outre-mer ne sont pas
indexés.

**Valeurs proches à ne pas confondre** (relevées dans les mêmes sources, hors des 37) :
- la réduction complémentaire des **invalides et anciens combattants**, 1 565 € (L20 § 150, B21 p. 352) ;
- l'abattement par enfant marié rattaché, 5 959 € (AM21 p. 55) ;
- le seuil de mise en recouvrement, 61 € (B21 p. 354).
Les 1 748 € de la réduction des veufs sont distincts des 1 565 €.

**Seuils de la décote, dérivés.** Ce ne sont pas des paramètres (FIS-001, remarque de l'équation 13). L30 § 1
écrit 1 722 € et 2 849 € ; B21 p. 353 et AM21 p. 65 écrivent 1 721 € et 2 848 €. L'écart d'un euro vient de la
convention d'écriture du seuil. Il n'a pas d'effet sur la formule : avec `DEC = arr(779 − 0,4525 × I₃)`, la
décote est nulle dès que `I₃ ≥ 1 721`.

## 3. Contrôle de cohérence : les barèmes de lecture directe de la DGFiP (B21 p. 355 à 360)

La brochure publie, pour les revenus 2020, l'impôt « par lecture directe » en fonction du revenu imposable et du
nombre de parts, plafonnement du quotient familial et décote compris (B21 p. 355). J'ai recalculé chaque ligne
hors du moteur, en arithmétique rationnelle exacte. Le calcul suit les équations 8 à 14 de FIS-001 avec les
valeurs du § 2, sans réduction de 20 % et sans réfaction outre-mer. Il couvre cinq catégories :
- case L, 1,5 part (p. 355) ;
- personnes seules, de 1 à 5 parts (p. 356) ;
- parents isolés, de 2 à 5 parts (p. 357) ;
- veufs avec enfant, de 2,5 à 5 parts (p. 358) ;
- mariés ou pacsés, de 2 à 5 parts (p. 359-360).

Résultat : **558 lignes, 3 315 cellules, aucun écart.**

Le contrôle distingue bien les valeurs. Une seule valeur modifiée suffit à créer des lignes en écart :

| Valeur modifiée | Lignes en écart |
| --- | --- |
| borne de la tranche 2 : 10 083 au lieu de 10 084 | 138 |
| plafond par demi-part : 1 567 (valeur de 2019) | 319 |
| plafond du parent isolé : 3 697 (2019) | 81 |
| plafond de la case L : 935 | 107 |
| réduction des veufs : 0 au lieu de 1 748 | 79 |
| décote personne seule : 777 (texte initial de la loi de finances pour 2020) | 174 |
| décote couple : 1 286 (idem) | 52 |

Le barème, les quatre plafonds du quotient familial, les deux plafonds de la décote et l'ordre des corrections
sont donc confirmés par une source indépendante du texte. Ce contrôle ne teste pas les six paramètres de
parts : le nombre de parts y est donné par l'en-tête de chaque colonne. Il ne teste pas non plus les trois
abattements ni la réfaction outre-mer. Ces valeurs reposent sur la lecture du texte : le tableau 1 et la fiche
de la p. 362 pour les parts, deux à quatre sources concordantes pour chacune des autres.

Deux contrôles plus petits :
- les constantes du tableau 5 de B21 p. 353 se déduisent exactement des bornes et des taux :
  1 109,24 = 0,11 × 10 084 ; 5 994,14 = 1 109,24 + 0,19 × 25 710 ; 14 080,90 = 5 994,14 + 0,11 × 73 516 ;
  20 405,78 = 14 080,90 + 0,04 × 158 122 ;
- les libellés de l'onglet `2020` de TM portent les mêmes bornes (10 084, 25 710, 73 516, 158 122 €).

**Anomalie de la source, sans effet sur les paramètres.** Le tableau 6 (seuils d'imposition) et le tableau 7
(seuils de mise en recouvrement) de B21 p. 354 s'écartent de 1 à 5 € des barèmes de lecture directe de la
même brochure dès 1,5 part. Exemple : le couple à 2 parts devient imposable à 28 237 € dans le barème de
lecture directe (p. 359 : « 28 236 → 0 ; 28 237 → 1 ») ; le tableau 6 écrit 28 235. Leur pas de 5 041,5 € par
demi-part ne correspond pas à la borne de 10 084 €. Les barèmes de lecture directe, eux, concordent avec les
paramètres à toutes les cellules. Le même recalcul appliqué au tableau 6 de la brochure 2025 donne un décalage
constant (+ 1 €) pour toutes les parts, ce qui relève d'une convention d'écriture. Ces tableaux de seuils ne
doivent pas servir de cas de test pour 2020.

## 4. Écart de structure avec FIS-001 : aucun pour les revenus 2020

**Conclusion : la chaîne de calcul de FIS-001 (équations 1 à 14, ordre des corrections, arrondis) s'applique
sans modification aux revenus 2020 ; seules les valeurs des 37 paramètres changent.** Éléments examinés :

1. **Réduction d'impôt de 20 % sous condition de revenus (CGI art. 197, I-4-b).** Elle s'appliquait encore
   aux revenus 2019. L30b, II § 80 à 100, la décrit :
   - champ : RFR inférieur à 21 249 € pour la première part, 42 498 € pour un couple ;
   - taux : 20 % de l'impôt après plafonnement, réfaction outre-mer et décote, dégressif entre 19 176 € et
     21 249 € (personne seule) ;
   - imputation : sur l'impôt au barème.
   La remarque du § 80 écrit que « le troisième alinéa du b du 3° du I de l'article 2 de la loi n° 2019-1479
   du 28 décembre 2019 de finances pour 2020 abroge la réduction d'impôt […] à compter de l'imposition des
   revenus de l'année 2020 ». N21 p. 47 le confirme : « la réduction d'impôt sous condition de revenu est
   supprimée (elle est intégrée dans le barème). (LF 2020) ». La fiche de calcul des revenus 2020 (B21
   p. 363) ne la contient plus : `I → I1 → I2 → I3 → décote → « impôt avant réductions d'impôt »`, la même
   suite que FIS-001. Le § 3 reproduit d'ailleurs 3 315 cellules sans elle.
   Deux phrases de la brochure 2021 la citent encore :
   - B21 p. 353, sur le tableau 5 : « avant application […] de la réduction d'impôt sous condition de
     revenu » ;
   - N21 p. 52, à propos du taux du prélèvement à la source.
   Ce sont des restes de rédaction, contredits par la fiche de calcul, par L30 (le § 80 à 100 est « retiré »
   dans la version du 30/03/2021) et par les barèmes de lecture directe. Je n'ai pas ouvert la loi qui a créé
   cette réduction : sa date de création n'est pas établie ici.
2. **Décote des revenus 2020** (L30 § 1, § 40 ; B21 p. 353 et 363) : `DEC = 779 € (célibataire, divorcé,
   veuf) ou 1 289 € (imposition commune) − 45,25 % × impôt`, limitée au montant de l'impôt. Elle porte sur
   l'impôt après plafonnement et, outre-mer, après la réfaction (L30 § 10 et § 30). Elle ne dépend pas du
   nombre de parts (B21 p. 353). C'est exactement l'équation 13 de FIS-001.
   - **Première année de cette forme.** Pour les revenus 2019, la décote valait `1 208 € ou 1 990 € − 3/4 ×
     impôt` (L30b § 40). La loi de finances pour 2020 l'a remplacée à partir des revenus 2020 par
     777 € / 1 286 € et 45,25 % (remarque de L30b § 40). L'article 2 de la loi de finances pour 2021 a ensuite
     indexé ces montants à 779 € / 1 289 €.
   - **Plafond des veufs.** Un veuf qui garde le quotient conjugal (enfant à charge) reçoit le plafond de la
     personne seule, 779 € (L30 § 70). C'est la règle de FIS-001 (plafond couple si et seulement si
     `sit = M`).
3. **Plafonnement et réductions complémentaires** (L20 ; B21 p. 363, lignes A à I2). Les références sont les
   mêmes que dans FIS-001 : 1 part pour les personnes seules et les veufs, 2 parts pour les couples. Le parent
   isolé reçoit 3 704 € pour les deux premières demi-parts, plus 1 570 € par demi-part suivante ; la case L,
   938 €. La réduction des veufs vaut `H = min(1 748, A − I − B)`. L'équation 9 de FIS-001 ne change pas.
4. **Réfaction outre-mer** (B21 p. 354 et 363). Elle s'applique après plafonnement et réductions
   complémentaires, avant la décote : même ordre que FIS-001.
5. **Abattements** (B21S p. 110, B21P p. 121, BA40 § 60). La déduction de 10 % s'applique par membre du
   foyer, avec un minimum et un plafond. L'abattement de 10 % sur les pensions a un minimum par bénéficiaire et
   un plafond par foyer. L'abattement des personnes âgées a deux paliers et il est doublé si les deux
   conjoints remplissent les conditions. Ce sont les équations 1, 2 et 5 de FIS-001.
6. **Arrondis** (B21 p. 354) : à l'euro le plus proche, 0,50 € compté pour 1 €. Même règle que FIS-001.

**Attention pour un éventuel épisode des revenus 2019 ou antérieurs.** Leur structure diffère : décote à
3/4 et réduction de 20 % après la décote, avec un seuil de RFR qui ferait entrer `revenu_fiscal_reference_euros`
dans le calcul de l'impôt. Il faudrait alors modifier FIS-001 : une équation de réduction après la décote, et ses
paramètres (taux, seuils de RFR, majorations par demi-part et par quart de part, largeur de la zone dégressive). Les revenus 2020 sont le premier millésime compatible avec la structure actuelle.

**Différences de 2020 qui ne touchent pas la structure, mais les entrées de la population** (N21 p. 47).
Elles sont à transmettre à data-scientist et à econometre pour la construction de la population de 2020.
Elles ne changent ni les équations ni les 37 paramètres :
- heures supplémentaires et complémentaires travaillées du 16/03 au 10/07/2020 exonérées dans la limite de
  7 500 € (deuxième loi de finances rectificative pour 2020, art. 4). Elles vont dans `complement_rfr_euros`,
  comme les autres salaires exonérés ;
- prime exceptionnelle de pouvoir d'achat (exonérée dans la limite de 1 000 € ou 2 000 €) et primes Covid des
  agents publics et des établissements de santé, exonérées. Même traitement ;
- majoration des revenus non adhérents à un centre de gestion agréé ramenée de 25 % à 20 % pour les revenus
  2020 (loi de finances pour 2021, art. 34). Elle est incluse dans `autres_revenus_nets_euros` tels que
  déclarés ;
- aides du fonds de solidarité exonérées. Hors de `R`.

## 5. Cas types publiés pour l'oracle (revenus 2020)

Montants publiés par la DGFiP (droits simples après plafonnement et décote), en métropole. `R` est le revenu
net imposable : les cas portent sur les équations 7 à 14, pas sur les abattements.

| Cas | Foyer | Parts | `R` (€) | Droits simples publiés (€) | Source | Élément testé |
| --- | --- | --- | --- | --- | --- | --- |
| CT20-01 | Personne seule | 1 | 16 000 | 167 | B21 p. 356 | Décote personne seule |
| CT20-02 | Personne seule | 1 | 200 000 | 69 594 | B21 p. 356 | Tranche à 45 % |
| CT20-03 | Couple sans enfant | 2 | 28 236 / 28 237 | 0 / 1 | B21 p. 359 | Décote couple, seuil |
| CT20-04 | Couple, 2 enfants | 3 | 54 000 | 2 505 (impôt brut 2 612, p. 353) | B21 p. 359 et p. 353 | Barème et décote couple |
| CT20-05 | Couple sans enfant | 2 | 260 000 | 78 438 | B21 p. 359 | Tranche à 45 % |
| CT20-06 | Parent isolé, 1 enfant | 2 | 83 000 | 16 245 | B21 p. 357 | Plafond parent isolé 3 704 € |
| CT20-07 | Parent isolé, 1 / 2 / 3 enfants | 2 / 2,5 / 3 | 41 000 | 2 602 / 1 737 / 938 | B21 p. 357 | Parent isolé et décote |
| CT20-08 | Veuf, 1 enfant | 2,5 | 59 100 | 5 278 | B21 p. 358 | Réduction des veufs, 1 748 € (saturée) |
| CT20-09 | Case L | 1,5 | 30 000 | 2 068 | B21 p. 355 | Plafond case L, 938 € |
| CT20-10 | Couple, exemple de décote | — | — | impôt 2 140 → décote 321 → 1 819 | B21 p. 353 | Formule de la décote couple |

Calcul de CT20-08, pour le relecteur :
- `I = Imp(59 100 ; 2,5) = 3 728` ;
- `A = Imp(59 100 ; 1) = 11 736` ;
- `B = 1 570 × 3 = 4 710`, d'où `I₁ = 7 026` ;
- `H = min(1 748 ; 7 026 − 3 728) = 1 748`, d'où `I₂ = 5 278` ;
- pas de décote.

Ces dix cas, et les 3 315 cellules du § 3, peuvent servir de cas de non-régression pour le chargement des
paramètres de 2020 dans le moteur. Je n'ai pas lancé OpenFisca (aucun appel réseau dans les tests ; oracle
hors de ma tâche).

## 6. À relever à la main sur Légifrance (accès automatisé refusé)

1. Loi n° 2020-1721 du 29 décembre 2020 de finances pour 2021, **article 2** : indexation de 0,2 % ; valeurs
   10 084 / 25 710 / 73 516 / 158 122 € ; 1 570, 3 704, 938, 1 565 et 1 748 € ; décote 779 / 1 289 € ;
   abattement de l'article 157 bis (15 340 / 2 448 €, 24 690 / 1 224 €). Identifiant JORFTEXT à relever.
2. Loi n° 2019-1479 du 28 décembre 2019 de finances pour 2020, **article 2, I, 3°, b** : taux de 11 %,
   nouvelle décote (777 / 1 286 €, 45,25 %), abrogation du b du 4 du I de l'article 197 à partir des revenus
   2020. Identifiant JORFTEXT à relever.
3. CGI, **article 197** dans sa version applicable à l'imposition des revenus de 2020 (I-1 barème, I-2
   plafonds, I-3 outre-mer, I-4 décote ; absence du I-4-b) : identifiant LEGIARTI et dates de vigueur.
4. CGI, **article 83, 3°** et **article 158, 5-a** : versions applicables aux revenus 2020 (442 / 12 652 € ;
   394 / 3 858 €), ou texte qui fixe l'indexation de ces montants.
5. CGI, **articles 157 bis, 194 et 195** : versions applicables aux revenus 2020.
6. Facultatif : BOI-IR-LIQ-20-30-10 (réfaction outre-mer), version en vigueur pour les revenus 2020, pour
   avoir une source en ligne de ces quatre valeurs en plus des copies archivées.
