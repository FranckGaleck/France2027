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
