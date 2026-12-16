# Revue économétrique des fiches du cœur macro et des leviers fiscaux (J1-C1-R1)

- Auteur : econometre, 2026-12-15. Aucun calcul du moteur : les seuls calculs sont la reproduction du tableau
  « Calage des vitesses » de MAC-001 (formules de la fiche) et l'arithmétique des cas chiffrés des fiches contre les
  fourchettes gelées de `validation/specifications/rendement-d-un-point.yaml`.
- Protocoles écrits avant calcul : `validation/preenregistrement/C1-recalage-et-tirages.md` (λ_P, agrégat de
  TRA-001, tirage conditionné, population 2012) et `validation/preenregistrement/C1-exposition-leviers.md`
  (règle 4 de D2, BIAIS-COMMUN).

## P0. Préalable commun à toutes les fiches

Tous les paramètres des fiches revues sont `a_verifier` ou `hypothese_de_jeu`, et toutes leurs sources sont
`a_verifier` au registre. `params/README.md` interdit `a_verifier` dans un mécanisme validé. Le passage à `validee`
suppose donc que `verificateur-sources` ait vérifié les sources et que j'inscrive les statuts `source`
(page relevée), ou que le manager écrive l'exception. Mes verdicts portent sur le contenu économétrique.

## 1. Paramètres tirés dans P

18 paramètres nouveaux dans `P` (13 MAC-001, 2 TRA-001, 3 FIN-001 : β_d, β_s, κ_I), sous le plafond de 25.
`macro.multiplicateur.depense.an1` (`elasticites_initiales.yaml`) est aussi dans `P` aujourd'hui sans être lu :
il sort de `P` à la PR de C1-4 (voir MULT-VARIANTES).

| Paramètre | Basse / centrale / haute | Loi | Statut | Contrôle |
| --- | --- | --- | --- | --- |
| λ_C | 0,16 / 0,33 / 0,53 | triang. | a_verifier | calage refait : 0,46 ; 0,89 ; 1,00 (Mésange 0,46 ; 0,85 ; 0,98) |
| χ_C | 0,0024 / 0,0048 / 0,0072 | triang. | a_verifier | centrale sourcée ; bornes ± 50 % à étiqueter hypothese_de_jeu dans `statut`, pas seulement en note |
| λ_N | 0,15 / 0,25 / 0,35 | triang. | a_verifier | calage refait : 0,40 ; 0,83 ; 0,99 |
| g_A | 0,004 / 0,007 / 0,010 | triang. | a_verifier | symétrique ; COR |
| λ_I | 0,05 / 0,085 / 0,15 | triang. | hypothese_de_jeu | calage refait : 1,77 ; 2,00 ; 1,35 |
| λ_X | 0,10 / 0,15 / 0,25 | triang. | a_verifier | calage refait : 0,79 ; 0,89 ; 0,98 |
| σ_X | 0,60 / 0,73 / 0,81 | triang. | a_verifier | OK |
| λ_M | 0,05 / 0,10 / 0,20 | triang. | a_verifier | forme réduite : 1,15 ; 1,10 ; 1,03 contre 1,25 ; 1,18 ; 1,04 (fuite sous-estimée, déclarée). **Préréglage keynésien inversé, retiré du registre** (ci-dessous) |
| σ_M | 0,29 / 0,35 / 0,44 | triang. | a_verifier | OK ; pas de préréglage (R-M1) |
| λ_P | 0,10 / 0,15 / 0,25 | triang. | hypothese_de_jeu | recalage sur le moteur assemblé (protocole § 1) |
| δ_D | 0,03 / 0,08 / 0,10 | triang. | a_verifier | OK |
| λ_W | 0,08 / 0,13 / 0,20 | triang. | hypothese_de_jeu | calage refait (chômage) : 0,30 ; 0,59 ; 0,92 |
| χ_W | 0,015 / 0,018 / 0,023 | triang. | a_verifier | OK |
| ε_bas | 0,30 / 0,68 / 1,00 | triang. | a_verifier | tirage conditionné ε_bas ≥ ε_haut (1,7 % de rejets) ; note mise à jour |
| ε_haut | 0,15 / 0,33 / 0,50 | triang. | a_verifier | idem |
| β_d | 0,01 / 0,03 / 0,06 | triang. | a_verifier | OK |
| β_s | 0 / 0,05 / 0,17 | triang. | hypothese_de_jeu | voir § 3 |
| κ_I | 0 / 0,0002 / 0,0008 | triang. | hypothese_de_jeu | OK (non identifié, borné) |

Lois : aucune normale tronquée (A4b, point 23). Asymétries des fourchettes (moyenne contre mode) : λ_P, λ_W, χ_W
penchent vers la lecture « offre », σ_X vers la lecture keynésienne ; elles viennent des valeurs publiées
(Mésange 2010 contre 2017), pas d'un choix. Rapporté pour la neutralité, sans correction.

**Écoles.** Aucune n'est retenue : `params/ecoles/` est vide (C = I), les préréglages ne déplacent qu'entre `basse`
et `haute`. Un défaut corrigé au registre : avec `a_M` = 1,17 > 1, un rappel lent des importations **prolonge**
la surréaction et augmente la fuite (1,16 ; 1,13 ; 1,07 pour λ_M = 0,05 contre 1,13 ; 1,05 ; 1,00 pour 0,20) :
« keynésienne : basse » allait contre la thèse. Préréglage retiré (commit `fix(params)`). σ_M : pas de préréglage
au registre, à retirer aussi de la fiche faute de thèse publiée (R-M1).

**Choc de productivité** (question 5 de MAC-001) : lire l'écart-type des résidus de l'équation d'emploi comme un
choc de productivité de niveau est une interprétation, pas une valeur publiée : statut `hypothese_de_jeu`.

## 2. Calage

- Protocole de recalage de λ_P : `C1-recalage-et-tirages.md`, § 1 (variante « cotisations employeurs », 1 point
  de PIB ex ante, monde central, grille 0,05 à 0,40, une passe, règle de décision écrite).
- `macro.multiplicateur.depense.an1` en témoin de MULT-VARIANTES : **avis favorable**. Fourchette ± 30 % retenue,
  avec règle des petites valeurs (|v| < 0,2 : même signe ou |médiane| < 0,1) et enveloppe avec e-mod.fr ; verdict
  sur les 12 cases à 1 et 2 ans et 5 sur 6 à 3 ans ; bloquant à J1-C2.

## 3. Prime de risque : β_s

**Valeur confirmée : β_s = 0,05** (5 pb par point de solde), fourchette [0 ; 0,17], loi triangulaire. Médiane des
tirages 0,069, moyenne 0,073.

- 0,17 (Baldacci et Kumar, p. 13) porte sur le niveau des taux d'un panel avec émergents : c'est une borne haute.
  Les estimations sur pays avancés seuls citées par la même source (9 à 12 pb, p. 7, note 12) ne sont lues que de
  seconde main.
- Double compte : β_d et β_s ne s'additionnent sans double compte que s'ils viennent de la **même** régression.
  La fiche prend β_d p. 16-17 et β_s p. 13 ; je n'ai pas pu vérifier que ce sont les mêmes spécifications.
- Règle fixée avant calcul : si `verificateur-sources` établit que le coefficient du déficit (p. 13) et celui de
  la dette (p. 16-17) sont estimés **ensemble** dans une même spécification, le mode passe à 0,09 (bas des
  estimations des pays avancés), bornes inchangées ; sinon 0,05 reste. Aucun autre motif de changement avant
  OAT-2024 (J5).

## 4. Épisodes créés (aucun calcul)

| Épisode | Cible | Marge (règle gelée) | Témoins | `bloquant_des` | Usage |
| --- | --- | --- | --- | --- | --- |
| MULT-VARIANTES | PIB à 1, 2, 3 ans, 6 variantes de Mésange (à confirmer) | [0,7 v ; 1,3 v] | emploi de 3 variantes ; multiplicateur an 1 [0,5 ; 1,5] | J1-C2 | validation |
| CHARGE-2022-2025 | D41 cumulé 2022-2025 (230,1 proposé) | [0,85 C ; 1,05 C] | D41 2024-2025, 2022-2023, dette fin 2025 | J1-C2 | validation |
| CSG-2018 | rendement brut de +1,7 point (étude d'impact, à relever) | transport g ∈ [0,02 ; 0,045], marge 5 % | valeur du point 2018 | J1-C2 | validation |
| TVA-2014 | rendement de +0,4 point du taux normal (évaluation préalable, à relever) | transport g ∈ [0,01 ; 0,04], marge 10 % | rendement d'un point (Fipeco) | J1-C2 | validation |
| IS-2018-2022 | coût mécanique 2022 (Insee DT 2025-18, à relever) | [0,85 V ; 1,15 V] | 11,1 Md€ du RESF | J1-C2 | validation |
| CARBONE-2018-RENDEMENT | 2,7 Md€ (I4CE p. 3, à vérifier) | [2,02 ; 2,97] Md€ après transport | exécution 2018 | J1-C2 | validation |
| CICE (existant) | inchangée | inchangée | inchangés ; lecture de plausibilité, ρ_bas varié | J1-C1 | calibrage |

Aucune répartition existante n'est changée ; les six nouveaux épisodes sont en validation.

## 5. Population 2012

Indice **agrégé**. Population de 2012 exigée si les verdicts des deux indices diffèrent, si leur écart de médiane
dépasse 17 000 emplois, ou si la médiane est à moins de deux fois cet écart d'une borne (§ 4 du protocole).

## 6. ADR 0005, règle 3, pour le paquet 2012

`params/millesimes/2012/` devra contenir **exactement** les identifiants `nature: legal` de `params/registre/` :
1. CSG (8), TVA (3), IS (3), facteurs de volume (6), carbone (1, quand il sera décommenté) : valeurs de 2012
   sourcées (CSG activité 7,5 %, pensions 6,6 / 3,8 / 0, patrimoine 8,2 % ; TVA 19,6 / 7 / 5,5 % ; IS 33 1/3 % ;
   carbone 0, composante créée en 2014 ; facteurs 1), à relever par eco-fiscalite et vérifier.
2. Barèmes de TRA-001 (taux employeur de droit commun, réduction générale, bandeaux, crédit CICE `c(r)`) : ils ne
   sont pas encore au registre. Le crédit doit exister au registre de 2024 avec la valeur 0 (CICE supprimé), sinon la
   règle 3 refuse le paquet 2012 qui le porte.
3. IR : A4b, point 15, prévoit « la législation de l'IR du paquet 2020 » dans le paquet 2012, ce que la règle 1
   (millésime = nom du dossier) et D8 refusent. Et le barème de 2012 a 6 tranches (taux de 5,5 %), celui de 2024 en a
   5 : la règle 3 refuse aussi. **Décision d'architecte demandée** : amendement de FIS-001 (nombre de tranches
   variable) ou exception écrite pour le paquet 2012.
4. Même règle pour `params/millesimes/2020/` : chaque paramètre légal ajouté par C1 doit y recevoir sa valeur de
   2020, sinon `make data-check` refusera le paquet d'IR-2020.

## 7. Rendement d'un point (contrôles gelés, non modifiés)

Arithmétique des cas chiffrés des fiches, fourchettes transportées au millésime 2024 (règle du fichier) :

| Levier | Contrôle | Fiche | Fourchette 2024 | Lecture |
| --- | --- | --- | --- | --- |
| FIS-002, CSG | RDT-CSG | 17,5 Md€ (trois assiettes) | 16,72 – 18,9 | dans la fourchette, mais circulaire (même tableau) ; contrôle indépendant : CSG-2018 |
| FIS-003, TVA | RDT-TVA-NORMAL | 7,5 Md€ (ΔR), 6,45 Md€ (solde) | brut 7,89 – 9,52 ; net 6,47 – 8,03 | **hors des deux** si la définition reste celle de la fiche (voir FIS-003) |
| FIS-004, IS | RDT-IS | 2,535 Md€ par point | 0,90 – 1,84 | **hors** : conflit de définition de la référence (RESF), à trancher (voir FIS-004) |
| FIS-005, carbone | RDT-CARBONE | 1,78 Md€ pour 10 €/t | 1,05 – 2,75 | dans la fourchette (ordre de grandeur) |
| TRA-001 | RDT-ALLEG-MALADIE, RDT-ALLEG-RG | barèmes absents du registre | — | non chiffrable avant inscription des barèmes |
| FIN-001, dépenses | RDT-POINT-INDICE, RDT-MINIMA ; RDT-EMPLOI-PUBLIC non évaluable | — | — | après C1-4 |

## 8. Verdicts par fiche

**MAC-001 : À CORRIGER**
1. « Lecture selon les écoles » : retirer λ_M et σ_M de la lecture keynésienne (sens inversé pour λ_M, aucune thèse
   publiée pour σ_M), et écrire la règle de R-M1 (une école ne déplace que les paramètres sur lesquels porte sa
   thèse publiée).
2. Statut de `macro.chocs.productivite.ecart_type` : `hypothese_de_jeu` (lecture d'un résidu d'emploi).
3. Bornes de χ_C : ± 50 % `hypothese_de_jeu`, à porter au statut ou à sourcer.
4. Paramètres : ajouter `question_etude` et `localisation_c2` au registre dès que le schéma les accepte (data-engineer),
   sans quoi le contrôle d'A4b point 23 échouera à C1-4.

**TRA-001 : OK pour validation** (après la revue d'eco-travail ; R1 inscrite au registre, R2 dans le protocole).
Préalable de C1-4, adressé à eco-fiscalite : inscrire les barèmes légaux (taux de droit commun, réduction générale,
bandeaux, crédit CICE à 0 en 2024) et les ajouter à `parametres:` de la fiche.

**FIN-001 : À CORRIGER**
1. TVA payée par les administrations : définir `B_n` (brute ou nette de la TVA des APU) avec FIS-003 et ne retirer
   `μ_apu` qu'une fois.
2. Prime : écrire la règle conditionnelle de β_s (§ 3).
3. Pointer CHARGE-2022-2025 (créé) dans `episodes:`.

**FIS-002 : À CORRIGER**
1. Ventiler l'assiette du remplacement par taux (au moins le taux normal des pensions), sinon CSG-2018 ne peut pas
   appliquer la hausse au seul taux normal.
2. R-F2a : limite du sommet pour `δ_p` et propriété « part de ΔR sur le dernier décile pour δ_a, δ_r, δ_p »
   (mesure : `C1-exposition-leviers.md`, § 1).
3. Doublon de source : `repss-financement-placss-2024` et `dss-repss-financement-placss-2024` (RDT-CSG) désignent
   le même rapport (verificateur-sources).

**FIS-003 : À CORRIGER**
1. Définition du rendement : si les 7,5 Md€ du Trésor sont **nets** de la TVA des administrations, alors
   ΔR brut = δ B_n / (1 − μ_apu) ≈ 8,72 Md€ et l'effet sur le solde vaut 7,5 Md€ ; les deux sont dans les fourchettes
   de RDT-TVA-NORMAL. Tel qu'écrit (ΔR = 7,5, solde 6,45), le levier sort des deux fourchettes.
2. Déclarer la grandeur comparée à RDT-TVA-NORMAL et à TVA-2014 (brute ou nette).

**FIS-004 : À CORRIGER**
1. R-F4 : la phrase « au-delà, la réponse n'est plus du second ordre » est contredite au bord même du domaine
   (écart de 17 à 22 % avec une semi-élasticité de 0,8 sans transposition) ; écrire le biais « bénéfices fixes »
   et renvoyer au chiffrage de `C1-exposition-leviers.md`, § 2.2.
2. Conflit avec RDT-IS : 2,535 Md€ par point (assiette DGFiP de 2024) contre 0,90 à 1,84 Md€ (11,1 Md€ du RESF pour
   8,33 points en 2022). L'assiette est la bonne grandeur pour un point ; la référence de RDT-IS (base et
   contrefactuel du RESF non publiés) est probablement d'une autre définition. Ni l'assiette ni la fourchette ne se
   règlent : le manager remplace la référence par décision écrite (voie du gel), par exemple par la cible
   d'IS-2018-2022 une fois relevée.

**FIS-005 : À CORRIGER**
1. `fiscal.energie.carbone.taux` est en commentaire au registre : une fiche `validee` dont un paramètre manque au
   registre fait échouer `make check` (traçabilité). Unité `euros_par_tonne_co2` au schéma d'abord (architecte,
   devops).
2. Millésime de l'assiette `E` : données de 2017-2018 dans un paquet de 2024 (D8) ; déclarer `E` comme projection
   sourcée du millésime du paquet ou la reprendre de données récentes (SDES).
3. Circularité : ne pas réviser `E` à partir de la p. 3 d'I4CE, page de la cible de CARBONE-2018-RENDEMENT.

## 9. Pour le manager

- `validation/specifications/rendement-d-un-point.yaml` n'est pas modifié. RDT-IS et, sans correction de FIS-003,
  RDT-TVA-NORMAL échoueront : décisions à prendre avant C1-4 plutôt qu'après.
- Champ de contrainte entre paramètres (tirage conditionné) : besoin envers devops et architecte.
- Doublons de sources à résoudre : `insee-g2017-04-mesange` / `mesange-2017` ; `repss-…` / `dss-repss-…`.

## 10. Suites de la vérification des sources J1-VS4 (2026-12-15, tâche J1-C1-R3)

### 10.1 Règle des statuts appliquée au registre

- `source` : centrale et bornes lues aux pages vérifiées (ou fourchette nulle, loi fixe). Une moyenne de deux valeurs
  lues compte comme lue (`macro.salaires.indexation_prix_impact`). La normalisation à 1 des facteurs de volume compte
  aussi comme lue, la source portant le montant de référence.
- `hypothese_de_jeu` : centrale fixée par le seul calage (convention de l'en-tête de `macro.yaml`), ou bornes de jeu,
  ou transposition non sourcée. C'est le cas de `λ_C`, `χ_C`, `λ_N`, `λ_X`, `λ_M`, du choc de productivité, des deux
  `ε`, de `β_d` et de la part des ménages dans l'assiette carbone. La centrale reste citée à sa page dans la note.
- `macro.prix.repercussion_taxes_produits` : `source`, étiqueté « convention comptable de Mésange » dans le libellé
  et la note.

### 10.2 Baldacci et Kumar, p. 17

Les +14 et +6 points de base sont en p. 17. Ils portent sur le **niveau** des taux à 10 ans quand le déficit initial
dépasse 2 % du PIB et la dette initiale 60 %. Ce ne sont pas des écarts avec l'Allemagne. Effets :
- valeurs de `β_d` et `β_s` : aucun ;
- lecture : toutes les grandeurs de la source sont des niveaux d'un panel avec émergents. Le facteur de
  transposition de 1 vers l'écart OAT-Bund est donc une hypothèse pour `β_d` comme pour `β_s`. `β_d` passe en
  `hypothese_de_jeu`, centrale 3 pb dans la fourchette publiée (3 à 5, p. 16) ;
- règle conditionnelle du § 3 : la vérification n'établit pas que le coefficient du déficit (p. 13, tableau 2,
  colonne 1) et l'élasticité à la dette (p. 16-17) viennent d'une même spécification. La colonne 1 contrôle la dette
  **initiale**, pas la variation de dette d'où vient `β_d`. Le mode reste 0,05. La p. 17 (2 à 4 pb par point de dette
  « par cohérence avec l'élasticité au déficit ») confirme le risque de double compte qui fonde ce mode bas ;
- FIN-001 (eco-fiscalite) écrit « au-delà de 60 % de dette, l'effet du déficit croît de 6 pb (p. 17) ». D'après
  verificateur-sources, c'est un effet sur le niveau du taux, pas sur la pente. La phrase est à reformuler dans
  FIN-001. Valeurs inchangées.

### 10.3 Fusions de sources proposées par verificateur-sources (non faites ; à faire par data-engineer)

| Fusion | Avis | Entrée conservée et condition |
| --- | --- | --- |
| `mesange-2017` → `insee-g2017-04-mesange` | acceptée | `insee-g2017-04-mesange` (vérifiée, PDF p. 2 : même étude). Changer la référence de `macro.multiplicateur.depense.an1` (pages déjà portées) |
| `repss-financement-placss-2024` ↔ `dss-repss-financement-placss-2024` | acceptée | `dss-repss-financement-placss-2024`, cité par les contrôles gelés RDT-CSG et RDT-ALLEG (pas de décision de gel à prendre). Changer la référence de `fiscal.csg.taux.activite` (p. 24) et `fiscal.csg.taux.patrimoine_placements` (p. 29), et la liste `sources:` de FIS-002 et FIN-001 |
| `bce-irs-taux-long-terme-fr-de` ↔ `bce-irs-taux-longs-fr-de-2009` | acceptée | l'identifiant lu par le pipeline, avec la fenêtre la plus longue (depuis 2009) ; les écarts relevés en note se gardent |
| `insee-bdf-2017-depenses` ↔ `insee-budget-famille-2017-tf206` | acceptée | les citations gardent le tableau (TF106 ou TF206) dans `page`, sans quoi le contrôle qui sépare cible et marges d'un épisode (même tableau) ne voit plus la différence |
| `insee-dette-maastricht-sous-secteur` / `insee-bdm-dette-trim-apu-2020` | pas de fusion | d'accord avec verificateur-sources : séries complémentaires (annuelle par sous-secteur et trimestrielle) |

### 10.4 Ce qui bloque encore `validee`, par fiche (paramètres et sources)

| Fiche | Paramètres `a_verifier` | Sources `a_verifier` citées | Autres préalables de la revue |
| --- | --- | --- | --- |
| MAC-001 | aucun (18 `source`, 12 `hypothese_de_jeu`) | `eurostat-sec-2010`, `keynes-1936-theorie-generale`, `lucas-sargent-1978-after-keynesian`, `insee-es348-crepon-desplatz-2001` (lectures d'école et règle `AUT`) | `question_etude` et `localisation_c2` au schéma |
| TRA-001 | aucun (4 `hypothese_de_jeu`) | `keynes-1936-theorie-generale`, `insee-es348-crepon-desplatz-2001` | barèmes légaux (taux de droit commun, réduction générale, bandeaux, crédit CICE à 0) à inscrire |
| FIN-001 | `fin.dette.maturite_moyenne` (AFT) | `aft-bulletin-mensuel-2026-07` | `B_n` brut ou net avec FIS-003 ; phrase de la p. 17 (10.2) |
| FIS-002 | les deux seuils d'exonération des pensions (millésime : seuils de 2026 lus pour un paramètre de 2024) | `css-art-l136-8`, `lfss-2026-art-12` (Légifrance) | ventilation de l'assiette par taux |
| FIS-003 | aucun | `tresor-eco-371-tva-2025` (assiette `B_n` de `macro.json`), `cgi-art-278` (Légifrance), `directive-2006-112-ce` (EUR-Lex) | grandeur brute de RDT-TVA-NORMAL (addendum A2) |
| FIS-004 | aucun | `cgi-art-219` (Légifrance), `directive-ue-2022-2523` (EUR-Lex) | décision sur RDT-IS (addendum A3) |
| FIS-005 | `fiscal.energie.carbone.taux` (encore en commentaire, unité absente du schéma) | `labandeira-labeaga-lopez-otero-2017` (ScienceDirect ; comportement non codé) | millésime de l'assiette `E` |

Hors fiche : `macro.multiplicateur.depense.an1` reste `a_verifier` jusqu'à la fusion Mésange.

## 11. Passage de MAC-001 et TRA-001 en `validee` (2026-12-15, tâche J1-C1-V1)

### 11.1 Paramètres

Aucun paramètre `a_verifier` dans les deux fiches : 30 paramètres de MAC-001 (18 `source`, 12 `hypothese_de_jeu`) et
4 de TRA-001 (`hypothese_de_jeu`), d'après `params/registre/macro.yaml`. La colonne « Statut » des tableaux des fiches,
restée à l'état du 2026-12-14, est alignée sur le registre (forme, sans changement de valeur).

`question_etude` et `localisation_c2` sont inscrits pour les 15 paramètres de `P` des deux fiches (13 et 2), tels que
les fiches les proposent : `consommation_des_menages` (λ_C, χ_C), `ajustement_de_l_emploi` (λ_N),
`productivite_tendancielle` (g_A), `investissement_des_entreprises` (λ_I), `exportations` (λ_X, σ_X), `importations`
(λ_M, σ_M), `formation_des_prix` (λ_P, δ_D), `formation_des_salaires` (λ_W, χ_W), `cout_du_travail_et_emploi` (ε_bas,
ε_haut). Aucune `exclusion_etude` n'est prévue : les fiches n'excluent aucun paramètre. Le champ sera ajouté au
schéma par data-engineer ; il n'y a rien à y inscrire pour ces 15 paramètres.

### 11.2 Sources de doctrine : règle SOURCES-FERMEES appliquée par analogie

Les quatre sources de J1-C1-M2 sont `a_verifier` : `keynes-1936-theorie-generale`,
`lucas-sargent-1978-after-keynesian`, `insee-es348-crepon-desplatz-2001`, `eurostat-sec-2010`.

La règle SOURCES-FERMEES (`validation/decisions.yaml`) laisse passer en `validee` une fiche dont un texte n'est pas
vérifié, quand **la valeur que lit le moteur** vient d'une source vérifiée et que la source non vérifiée est localisée.
L'analogie tient pour les trois sources de doctrine :
- elles ne portent **aucune valeur** : les centrales et les bornes des paramètres déplacés par une école (λ_C, χ_W,
  λ_W, λ_P, ε_bas, ε_haut) viennent de Mésange, d'e-mod.fr ou du COR, vérifiés, ou sont `hypothese_de_jeu` ;
- elles ne portent qu'une **direction** (le préréglage place le paramètre en `basse` ou en `haute`) ;
- elles sont localisées par chapitre et paragraphe (Keynes, édition sans pagination) ou par page (Lucas et Sargent,
  Crépon et Desplatz), avec l'empreinte SHA-256 des deux PDF.

Pour `eurostat-sec-2010`, l'analogie tient aussi, plus faiblement : la source ne porte pas de valeur mais l'ordre des
calculs de la section 9 (revenus distribués `AUT` avant IS), qui change la répartition des flux. Elle est localisée au
paragraphe et à la page (§ 8.26 à 8.30, p. 230 et 237, SHA-256). Ce choix est aussi celui que la revue de neutralité
demandait de trancher (section 3.2), et il ne dépend pas du sens d'une mesure.

**Ce qui reste à faire, sans bloquer `validee`** :
1. `verificateur-sources` vérifie les quatre sources (les sites sont ouverts aux agents : ce n'est pas un relevé
   humain). Un relevé contraire rouvre la fiche, comme le prévoit SOURCES-FERMEES.
2. Tant qu'elles ne sont pas vérifiées, ce qui lit les préréglages d'école (mode « monde choisi », classement de
   « l'école du monde » à la révélation, R-M2) n'est pas montré aux joueurs extérieurs. Cela ne touche pas le code de
   C1-4 ni la démo, qui ne montre pas ces écrans sans R-M1 et R-M2 (revue de neutralité, section 8).
3. Le miroir de λ_C pour la lecture de l'offre (Friedman, 1957) reste à ouvrir.

### 11.3 Contrôle R2 de TRA-001 (protocole `C1-recalage-et-tirages.md`, § 2)

La table des tranches est arrivée dans `data/jeu/macro.json` (`tranches_salaires`, 18 tranches, année 2023, forme
2024). La NOTE de data-engineer (« contrôle R2 non calculable ») vise une part de non-qualifiés par tranche ; le § 2
ne s'en sert pas : il calcule `n_bas = Σ n_k (1 − s_k)` sur les salaires moyens des tranches. Calcul fait le
2026-12-15, au monde central, sans moteur :

| Seuils (ρ_bas ; ρ_haut) | `n_bas` | `ε̄ = Σ n_k ε_k` | Lecture |
| --- | --- | --- | --- |
| 1,6 ; 2,5 (registre) | 71,1 % | 0,579 | hors de [26 % ; 36 %] : la règle 3 s'applique |
| 0,9 ; 1,8 (translation de −0,70, plus petite translation par pas de 0,05) | 33,4 % | 0,447 | dans [26 % ; 36 %] ; `ε̄` dans [0,40 ; 0,48] : **tenu** |

La règle 3 du § 2 fixe donc, sans choix, `ρ_bas = 0,9` et `ρ_haut = 1,8` SMIC (`hypothese_de_jeu`).

**Pas inscrit dans cette tâche**, pour une raison de calendrier seulement : les deux seuils sont dans `params.json`
et dans l'empreinte des données. Les changer maintenant forcerait une régénération des références de déterminisme,
que l'ADR 0003-A6 (point 5) veut unique, dans la PR de C1-4. Le résultat ne se rediscute pas : l'inscription se fait
telle quelle dans la PR de C1-4, avant toute évaluation du CICE et avant le recalage de λ_P.

**Pour eco-travail et eco-macro** (lecture, pas un réglage) : avec 0,9 SMIC, le seuil bas tombe sous le SMIC. Dans
cette table en équivalent temps plein, un tiers de l'emploi est sous 1,35 SMIC environ ; la part de non-qualifiés de
Mésange (31 %) correspond donc à des salaires plus bas que la zone « 1 à 1,6 SMIC » de la spec 02. TRA-001 doit le
dire dans R2 et R3 (la hiérarchie des élasticités porte alors sur 0,9 à 1,8 SMIC). Si eco-travail juge la
correspondance « non-qualifiés ↔ bas de la distribution » trop fragile, la fiche se corrige par amendement, pas par
un nouveau seuil choisi à la main.

### 11.4 Verdict econometre

**MAC-001 : favorable.** Les quatre points du § 8 sont faits : écoles (J1-C1-M2), choc de productivité et bornes de χ_C
en `hypothese_de_jeu` (J1-C1-R3), champs d'étude (11.1).

**TRA-001 : favorable**, avec R2 calculé (11.3) et la translation des seuils à inscrire dans la PR de C1-4.

### 11.5 Ce qui bloque encore `validee`

Le circuit (`docs/equipe.md` ; ADR 0003, tâche C1-1) demande aussi les revues de l'**architecte** et
d'**eco-fiscalite**, qui sont `en_attente` dans les deux fiches. Je ne les remplis pas à leur place. Les fiches restent
donc au statut `revue`. Le passage à `validee` est une ligne de chaque en-tête quand ces deux revues sont favorables :
- architecte : chaque équation dans la signature de `trimestre` (A4b, point 11), `EtatMacro` sans variable latente,
  `ExogenesTrimestre` (question ouverte 4 de MAC-001) ;
- eco-fiscalite : interface avec FIN-001 (prime de risque, `AUT` avant IS dans FIN-001 et FIS-004) et, pour TRA-001,
  les barèmes de FIS-006 (préalable du codage, pas de la fiche).
