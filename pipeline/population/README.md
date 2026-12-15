# Population synthétique (`pipeline/population/`)

Produit `data/jeu/menages.json` (contrat : ADR 0003-D15, colonnes de foyers de FIS-001) : 5 000 foyers
fiscaux résidents, un foyer par ménage (ADR 0002-D5), hauts revenus sur-représentés avec des poids
(ADR 0002-D4), calés sur les six marges gelées d'IR-REC (`validation/episodes/IR-REC.yaml`). Auteur :
data-scientist (J0-T9 ; corrections C2 à C4 du diagnostic `validation/diagnostics/IR-REC-2026-12-14.md`,
2026-12-14 ; passe J1-T0.3 de la reprise d'IR-REC, 2026-12-14, voir « Passe J1-T0.3 » ; colonne `segment`,
J1-B0, voir « Segments »). Ce document décrit la méthode ; le contrat de `menages.json` est dans
`docs/DATA_CONTRACTS.md`.

## Commandes et API

| Usage | Appel |
| --- | --- |
| Population versionnée (graine 1) et rapport de calage | `uv run python -m pipeline population` |
| Contrôles (taille, contrat, cohérence, reproduction, marges, chargement par le moteur) | `make data-check` (`population.check`) |
| Population pour une graine (ensemble de validation d'IR-REC) | `population.construire(graine, entrees=None)` |
| Contrôles hors impôt, marges et contrôle du sommet sur les graines 1 à 30, avec verdict | `population.ensemble(graines, entrees)` |
| Segment de chaque foyer d'un document `menages.json` (règle de `segments.yaml`) | `segments.depuis_document(doc, territoires, legislation, bornes)` |

```python
from pipeline import population

entrees = population.Entrees.charger()  # à charger une fois pour tout l'ensemble
for graine in range(1, 31):
    r = population.construire(graine, entrees)  # r.document (dict), r.octets() (menages.json), r.rapport
    # r.salaires_exoneres : S1, S2, S4, S5 déclarés par foyer (ordre du fichier), pour la marge 4
    # r.postes_complement : {poste: euros par foyer} (ordre du fichier), somme = complement_rfr_euros
    # r.rapport["controles"] : contrôles hors impôt C2 à C4 (controles.Controle)
    # r.rapport["sommet"] : S, ᾱ et G1 du contrôle du sommet (controles.Sommet), mesure seulement
```

`construire` ne lit que des fichiers versionnés : `validation/donnees/ircom_regions.json`,
`ircom_national.json`, `par003_parts_dixiemes.json`, `decl2042_cases.json` (complément de RFR) et
`par003_rfr_dixiemes.json` (contrôles hors impôt seulement) (copies hors ligne de data-engineer),
`validation/episodes/IR-REC.yaml` (tolérances), `data/jeu/params.json` (paramètres de FIS-001),
`data/jeu/territoires.json` et `structure_a_priori.yaml`. Elle tourne sans cache ni réseau (CI). Seule
la graine 1 est versionnée (ADR 0002-D9) ; les autres tirages ne sont pas écrits sur disque.

Durée : 0,5 à 0,9 s par population sur la machine de développement (un fil BLAS), 18 s pour les
graines 1 à 30, toutes calées avec les premières bornes [0,2 ; 5] (mesure du 2026-12-14). Depuis la passe
J1-T0.3, `uv run python -m pipeline population` construit aussi les graines 1 à 30 pour le rapport
(`population.ensemble`) : environ 35 s en tout ; `make data-check` n'est pas ralenti (il ne reconstruit que
la graine 1).

## Déterminisme

Un seul générateur `numpy.random.Generator(PCG64(graine))`, aucune dépendance à l'heure, ordre des
tirages fixe ; chaque variable de foyer est tirée avec des uniformes stratifiées dans chaque strate (une
valeur par intervalle 1/n, permutée), comme le RFR. Les poids calés sont arrondis au centième après un calage poussé à 1e-12 en écart relatif :
le fichier est identique au bit près d'une exécution à l'autre et quel que soit le nombre de fils BLAS
(vérifié avec 1, 3 et tous les fils). Un écart entre machines n'est possible que si une fonction
mathématique de numpy (exp, log) diffère au dernier bit d'un processeur à l'autre et fait basculer un
arrondi ; le test `test_fichier_versionne_reproduit` le détecterait.

## Méthode

1. **Plan de sondage** (`construction.plan_de_sondage`), sans aléa. Cellules territoire × tranche de RFR
   jusqu'à 100 000 € : 15 foyers au moins, le reste réparti pour moitié comme les foyers et pour moitié
   comme le RFR publiés. Au-delà de 100 000 € : effectifs fixés pour chacune des 18 tranches fines
   nationales (150 foyers entre 100 001 et 200 000 €, 15 au moins dans chaque tranche au-delà de 700 000 €,
   25 au-delà de 9 M€), répartis entre territoires selon une estimation de la répartition territoire ×
   tranche fine (loi nationale inclinée pour retrouver le RFR moyen publié de chaque territoire, puis
   ajustement proportionnel itératif aux totaux publiés), avec au moins 12 hauts revenus par territoire.
   Poids de sondage = foyers de la strate / effectif tiré. 270 strates, 555 foyers au-delà de 100 000 €.
2. **RFR cible** : tirage stratifié de la fonction de répartition (une valeur par intervalle de
   probabilité 1/n, permuté) dans une loi exponentielle tronquée aux bornes de la tranche, de moyenne égale
   à la moyenne publiée de la cellule ; tranche ouverte au-delà de 9 M€ : loi de Pareto tronquée à
   [9 M€, 450 M€] (plafond de construction) de moyenne publiée. Première tranche (0 à 10 000 €, correction
   C3) : mélange de deux lois exponentielles tronquées, 51 % des foyers dans une loi de moyenne 400 €
   (RFR nul ou faible), le reste dans une loi dont la moyenne conserve celle de la cellule.
3. **Structure a priori** (`structure_a_priori.yaml`) : présence et montants de salaires et pensions,
   autres revenus, complément de RFR, situation familiale, enfants, cases T et L, âge, partage entre
   déclarants, zone de réfaction outre-mer. Couple (corrections C3 et C4) : probabilité
   0,55 × logistique(a + 3 × (ln max(r, 20 000) − ln 30 000)), constante sous 20 000 € de RFR, forte pente
   au-delà, plafonnée au sommet. Valeurs publiées (« relevés ») de la déclaration n° 2042
   (`dgfip-ir-declarations-2042-nat`, revenus 2024, statut `verifiee` le 2026-12-14 par verificateur-sources) et d'IRCOM hors marges
   (composition des tranches fines nationales, foyers des cinq DOM par tranche) ; formes non publiées en
   hypothèses `estime`, chacune avec sa méthode. Les niveaux des hypothèses sont résolus à chaque tirage
   pour que la population a priori reproduise le relevé cité (rapport : « niveaux résolus »).
4. **Montants** (`construction.repartir`) : salaires au sens d'IRCOM (imposables + S1, S2, S4, S5) et
   pensions bruts déduits de leurs parts nettes. **Complément de RFR** (correction C2) : neuf postes qui
   regroupent les 31 groupes de cases de l'annexe `docs/mecanismes/annexes/FIS-001-rfr.md` (§ 2), montants
   de `decl2042_cases.json` multipliés par les coefficients de l'annexe (145,70 Md€ au national), part des
   non-résidents retirée selon la nature du poste (144,998 Md€ pour les résidents). Chaque poste est porté
   par des foyers éligibles selon sa nature (heures supplémentaires, prime de partage, salaires étrangers et
   impatriés : salariés ; pensions exonérées et capital au prélèvement de 7,5 % : pensionnés ; épargne
   retraite : foyers non retraités ; versement libératoire, sous le plafond de 27 478 € de RFR par part, et
   bénéfices exonérés : foyers à autres revenus ; capitaux et plus-values : forme du J0, part logistique
   des autres revenus positifs), avec une présence tirée selon le nombre de déclarations des cases et un
   montant proportionnel à une base (salaires, pensions ou RFR), borné ; détail dans
   `structure_a_priori.yaml` (`complement_rfr`). Les salaires passés à FIS-001 sont les **salaires
   imposables seuls** (salaires d'IRCOM moins S1, S2, S4, S5 déclarés). Autres revenus au barème = résidu
   entier calculé par bissection pour que le RFR recalculé par les équations 1 à 6 de FIS-001
   (`fiscal.py`, entiers exacts, ADR 0003-A1) égale la cible ; aux marches de l'abattement des personnes
   âgées, l'écart est absorbé par le poste des capitaux (retrait si possible, sinon ajout) : le RFR
   recalculé égale toujours la cible.
5. **Calage** (`calage.py`) : méthode logit bornée de Deville et Särndal (CALMAR) résolue par Newton, sur
   325 contraintes (112 + 112 + 36 + 28 + 28 + 9), bornes du rapport poids calé / poids de sondage
   [0,2 ; 5], élargies à [0,05 ; 20] puis [0,01 ; 100] si nécessaire, puis raking non borné. La marge 6
   (rapport parts / foyers) s'écrit Σ w 1[dixième] (parts − p̄) = 0. Les foyers sont classés par le RFR et
   les parts **recalculés** (sorties de FIS-001), jamais par les cibles de tirage. Ordre : complément
   réparti avec les poids de sondage, calage, puis taux des postes du complément résolus avec les poids
   calés. Le partage du complément ne touche aucune colonne de calage (salaires d'IRCOM, pensions, RFR,
   parts) : un seul calage, et Σ poids × poste égale le relevé de chaque poste (au plus quelques dixièmes
   de pour cent d'écart sur le total, venant des marches de l'abattement d'âge).

### Marges appliquées (IR-REC.yaml, gelé)

| Marge | Niveau | Tolérance |
| --- | --- | --- |
| 1. foyers par territoire × tranche de RFR | 112 cellules | 1 % |
| 2. RFR par territoire × tranche | 112 cellules | 1 % |
| 3. foyers et RFR des tranches fines nationales > 100 000 €, non-résidents retirés au prorata | 18 tranches × 2 | 5 % |
| 4. foyers salariés et salaires (imposables + S1, S2, S4, S5 déclarés) par territoire | 14 × 2 | 2 % |
| 5. foyers pensionnés et pensions par territoire | 14 × 2 | 2 % |
| 6. parts moyennes par dixième national de RFR par part | dixièmes 2 à 10 | 2 % |

Règle de fusion (cellule de moins de 10 foyers synthétiques fusionnée avec la
tranche inférieure du territoire) : implémentée et écrite dans le rapport ; le plan de sondage la rend
inutile en pratique (aucune fusion sur les 30 premières graines).

Les marges 1 à 5 se calent sur les poids. La marge 6 porte sur des sorties de FIS-001 : au J0 les parts
(équation 7) et le RFR (équations 1 à 6) sont recalculés en Python par `fiscal.py`, testé contre les cas
types C1 à C16 de la fiche. Le `check()` les recoupe avec les sorties de FIS-001 du moteur dès que
celui-ci les publie (`Partie.sorties_foyers`) : identité exigée sur les 5 000 foyers (vérifiée le 2026-12-14
sur la version de travail de T12). **L'impôt n'est jamais calculé ici** et n'entre dans aucune marge (ADR 0002-D3).

## Contrôles (`check`)

Taille ≤ 1,5 Mo ; contrat D15 (en-tête, tri, longueurs, types, aucun `null`, colonnes et codes de
FIS-001) ; contraintes de cohérence de la fiche (cases T et L, déclarant 2 hors couple, bornes, montants
positifs, zone outre-mer si et seulement si le territoire est `outre_mer`) ; fichier identique à la
reconstruction de la graine 1 ; écart de chaque marge à sa tolérance gelée, recalculé depuis le fichier
(la marge 4 avec les salaires exonérés S1, S2, S4, S5 de la reconstruction, qui ne sont pas une colonne
de FIS-001) ; chargement par le moteur (`france2027_moteur.Partie`, `NOTE` si le module n'est pas
construit) ; revenu imposable, RFR et parts de `fiscal.py` identiques à ceux du moteur.

## Contrôles hors impôt (corrections C2 à C4)

Structure a priori contrôlée, **pas des marges** (ADR 0002, décisions 13 et 14) ; calculés par
`controles.mesurer` et écrits dans `rapport_calage.md` (tableau « relevé / modèle / tolérance ») :
complément de RFR des résidents à 2 % ; marge 4 dans sa tolérance ; effectifs des dixièmes de RFR par part
aux bornes publiées à 10 % ± 1 point ; RFR moyen par part (Σ RFR / Σ parts) des dixièmes à effectif
pondéré égal à 3 % ; parts moyennes du dernier centième (1,73) et du dernier millième (1,82) à 5 %
(`par003_rfr_dixiemes.json`). **Ni l'impôt ni les témoins n'ont été calculés** pour construire ou régler
la population.

Réglage, une seule passe : la forme du couple (pente, plafond, plancher) et la loi de la première tranche
(part et moyenne du RFR faible) ont été choisies sur une grille d'après la **médiane des graines 1 à 8**
de ces contrôles, pas d'après la graine 1, pour ne pas régler sur le bruit de tirage ; la pente du
complément (1,5) n'a aucun contrôle hors impôt et reste celle du J0. Bruit de tirage : avec 5 000 foyers,
un effectif de dixième varie d'environ ± 0,6 point d'une graine à l'autre et les parts du dernier millième
(environ 230 foyers synthétiques) de ± 0,2 part. Sur les graines 1 à 30 (2026-12-14), part des graines dans
la tolérance : complément, marge 4, effectifs des dixièmes 1, 4, 7 à 10, RFR par part des dixièmes 3 à 8 et
10 : 100 % ; RFR par part du dixième 9 : 97 % ; effectif du dixième 6 : 87 % ; parts du dernier centième :
80 % ; effectif du dixième 5 : 73 % ; parts du dernier millième : 70 % ; effectif du dixième 2 : 67 % ;
effectif du dixième 3 : 57 % ; RFR par part du dixième 1 : 43 % (médiane 0,313 k€ pour 0,31 publié) ; RFR
par part du dixième 2 : 7 % (médiane 5,27 k€ pour 5,03, + 4,7 %). Le dixième 2 reste trop haut avec toutes
les formes essayées (masse nulle exacte, loi uniforme ou exponentielle du RFR faible, plancher du couple de
1 000 à 40 000 €, gradient des enfants selon le revenu) : quand le premier dixième est juste, la première
tranche, dont la moyenne est publiée, place le reste de ses foyers trop près de 10 000 €.

## Passe J1-T0.3 : reprise d'IR-REC (ADR 0004, point 2)

Une seule passe, à l'aveugle sur l'impôt : pendant cette passe, ni l'impôt, ni les témoins d'IR-REC, ni
aucune sortie d'impôt de FIS-001 n'ont été lus ou calculés ; ni `make valider` ni le moteur n'ont été lancés.
RFR et parts sont ceux de la construction (`fiscal.py`, équations 1 à 7 de FIS-001, déjà utilisés par le
calage). La passe est jugée sur le contrôle du sommet pré-enregistré
(`validation/preenregistrement/IR-REC-sommet.md`, § 4, 5, 11 à 13) et sur les contrôles hors impôt
existants, en médiane et intervalle à 80 % sur les graines 1 à 30 (`validation/verdict.py`). Les tableaux
complets sont dans `rapport_calage.md`, section « Ensemble des graines 1 à 30 ».

**Résultat : la population est inchangée.** `data/jeu/menages.json` garde ses octets (478 348 octets, sha256
`20f1a9d7…c8e22c`, avant l'ajout de la colonne `segment` en J1-B0).

1. **Contrôle du sommet tenu avec la structure du J0.** S (part des cases 2DC, 2TR, 3VG et 3UA dans le RFR
   des 0,1 % de parts au plus haut RFR par part, § 5) : médiane 60,93 %, intervalle à 80 % [59,34 ; 61,87] %,
   graine 1 62,44 %, pour une fourchette de 50 à 73 % (borne basse 0,55 × ᾱ / 0,96 = 49,96 %, ᾱ = α =
   0,872083). Il tiendrait aussi dans la fourchette sans facteur de mesure (55 à 73 %). Le sommet n'est donc
   pas modifié (§ 11.1). **S n'a servi à régler aucun paramètre** : il reste une vérification indépendante,
   à la différence de C3 et C4. Sa faiblesse est écrite au § 4 et au § 12.2 : il ne détecte qu'un écart de
   plus de 8 points vers le haut ou de 15 points vers le bas autour du centre de 64,6 %.
2. **Montants par poste accessibles (§ 10).** `construire` rend `postes_complement` (euros par poste et par
   foyer, dans l'ordre de `menages.json`), comme `salaires_exoneres` ; `Poste.alpha` donne α_p. Cela ne
   touche pas la population.
3. **Pas de poste propre aux quatre cases (α = 1).** C'est le choix laissé par le § 10. Un tel poste demande
   une forme, par foyer, du partage entre les quatre cases et le reste du poste (assurance-vie K4 à K7,
   plus-values immobilières V3…). Aucune source hors impôt ne publie ce partage par niveau de RFR ; la seule
   grandeur qui le contraint au sommet est S lui-même. Le régler sur S ferait de S une contrainte de
   construction (§ 11.3) ; le fixer sans source modifierait le sommet alors qu'il tient (§ 11.1). La
   fourchette reste donc celle du poste mélangé (borne basse 50 %).
4. **Contrôles hors impôt existants** (C2 à C4, marges) : tous réussis sur l'ensemble des 30 graines, sauf le
   RFR moyen par part du dixième 2 (médiane 5,27 k€ pour 5,03 publiés, + 4,7 %, intervalle [5,19 ; 5,39],
   tolérance 3 %, 2 graines sur 30 dans la tolérance). C'est l'échec connu de la passe du J0 (« Contrôles hors
   impôt », ci-dessus) : toutes les formes essayées alors (masse nulle, loi du RFR faible, plancher du
   couple, gradient des enfants) le laissaient trop haut, et je n'ai pas de mécanisme sourcé nouveau. Refaire
   la grille sur C3 en ferait encore plus une contrainte de construction pour un gain incertain ; l'écart
   reste documenté et passe à la reconstruction groupée de la phase C.
5. **Réserve 5 (part des couples) non corrigée, cause identifiée.** Sur les 30 graines, la population a
   priori (poids de sondage) reproduit les relevés de la déclaration n° 2042 : 31,4 % de couples, 0,412
   enfant à charge par foyer ; elle n'a alors que **1,587 part par foyer** (intervalle [1,583 ; 1,601]). La
   marge 6 gelée (parts moyennes par dixième, PAR_003) en demande environ 1,63 : le calage comble l'écart
   surtout en relevant le poids des couples (35,8 % après calage, intervalle [35,4 ; 36,2] %), le nombre
   d'enfants restant juste (0,410). L'écart de 0,04 part par foyer correspond à des demi-parts que FIS-001
   ne modélise pas (invalidité, anciens combattants, résidence alternée : fiche FIS-001, dispositifs
   écartés). Il n'existe pas de correction hors impôt dans le périmètre de la passe : il faudrait une colonne
   de FIS-001 (contrat de `menages.json`) ou une autre marge 6, gelée dans IR-REC. Laissée à la
   reconstruction groupée de la phase C ; besoin relayé au manager : relevés des cases de demi-parts
   (0AP, 0AF, 0AW, 0AS, 0AG, 0CG, 0CR, 0CH…) par data-engineer, décision de FIS-001 par eco-fiscalite.
6. **Code** : modifications sans effet sur la population (sha256 inchangé), chacune avec sa raison :
   `controles.Poste.alpha` et `CASES_SOMMET` (α_p du § 5, point 6) ; `controles.part_sommet` (mesure de S,
   § 5, points 4 à 8, testée sur une population jouet calculée à la main) ; `Controle.basse` et
   `Controle.haute` (fourchette numérique de chaque contrôle, pour la règle de verdict sur l'ensemble) ;
   `Resultat.postes_complement` (§ 10) ; `population.ensemble` et la section « Ensemble des graines 1 à 30 »
   du rapport (livrable de la passe). Graine de construction 1 et plan de sondage inchangés.

## Correction C-B10-b (J1-B10b) : codée, désactivée

Marges 7 et 8 : foyers par tranche de quotient R / N du tableau DGFiP du taux marginal
(`validation/donnees/taux_marginal_<millésime>.json`), tolérances 2 % (tranches 0, 11 et 30 %) et 5 % (41 et 45 %),
selon `validation/preenregistrement/B10-sommet-ir.md` (§ 4) et la décision de l'humain du 2026-12-14. Non-résidents
retirés au prorata, comme pour la marge 3. La tranche dépend de R = RFR − complément, donc du partage du complément,
qui est résolu avec les poids calés. `construire` répète donc calage et partage jusqu'à un point fixe, ou jusqu'à un
cycle d'un foyer au bord d'un seuil ; les écarts sont recontrôlés sur le classement final. Interrupteur :
`plan.marges_tranches_quotient` dans `structure_a_priori.yaml`, à `false` : `menages.json` est inchangé au bit près.

Verdict de la passe unique (`validation/diagnostics/B10b-correction-c-b10-b-2026-12-15.md`) : les marges sont tenues,
mais les contrôles hors impôt C4 (parts du dernier centième 1,48 pour 1,73 publié) et C3 (dixièmes 8 et 9) échouent.
IR-REC passe au vert (95,337 Md€), sans valeur de validation. RDT-IR-T5 reste en échec (69 M€ pour 99 à 189 M€) et
IR-2020 n'est pas évaluable. Aucun taux du barème ne s'ouvre. L'adoption dans la reconstruction groupée relève de
l'humain et du manager.

## Segments (J1-B0)

Colonne `segment` de `menages.json` : 30 regroupements lisibles de foyers (spec 30, « Segments de
population »), sur lesquels se calcule le rejet prévu (`docs/spec/design.md`, § 6.1) et s'affiche le tableau
« Gagnants et perdants » par segment (§ 11.4). Définitions, règles d'appartenance, fusions et couverture par R1 :
`segments.yaml` ; code : `segments.py` ; effectifs et part du dernier dixième : `rapport_segments.md` (régénéré
par `uv run python -m pipeline population`, graines 1 à 30).

- **Dérivée, sans tirage ni repondération** (ADR 0004, B0). Le segment d'un foyer est une fonction
  déterministe de quatre variables calculées depuis ses colonnes : source principale de revenu (salaires,
  pensions ou autres revenus, le plus grand montant), composition (seul ou couple, nombre d'enfants),
  territoire (Île-de-France, autres régions, outre-mer) et dixième national de RFR par part aux bornes publiées
  de PAR_003, exactement comme la marge 6 (RFR et parts de `fiscal.py`, sans impôt). Les poids n'y entrent pas
  (test `test_segment_independant_des_poids`). `menages.json` ne change que par l'ajout de la colonne : retirée,
  le fichier redonne au bit près les octets précédents (sha256 `20f1a9d7…c8e22c`, vérifié le 2026-12-14). Le
  segment est fixé à la construction : une réforme jouée ne fait pas changer un foyer de segment.
- **Partition** : chaque combinaison du domaine (3 sources × 2 compositions × 13 nombres d'enfants ×
  3 territoires × 10 dixièmes) tombe dans un et un seul segment (`segments.verifier_partition`, testé et
  contrôlé par `check`).
- **Lisibilité et fusions** : au moins 50 foyers synthétiques et un effectif de Kish d'au moins 40 sur chacune
  des graines 1 à 30. Grille de départ fixée avant mesure (salariés : territoire × 5 compositions ; retraités et
  autres revenus : seul, couple ; outre-mer : 3 sources ; dixièmes 1 à 3, 4 à 6, 7 à 9 et 10) ; une cellule sous
  le seuil est fusionnée avec sa voisine du même groupe, jamais le dernier dixième avec un autre dixième.
  Chaque fusion est écrite dans `segments.yaml` (champ `fusion`) avec l'effectif minimal des cellules réunies.
  Résultat : 30 segments, tous lisibles sur les 30 graines (le plus petit : 60 foyers synthétiques, Kish 45).
- **Couverture par R1** (revue de neutralité de la phase A du J1, D2) : un segment est couvert si sa règle a
  un critère de dixième qui atteint le dixième 10, ou si plus de la moitié de ses foyers (en poids) y sont. Les
  5 segments du dernier dixième sont couverts (10,4 % des foyers en médiane) ; aucun autre segment ne dépasse
  11 % de foyers du dernier dixième sur les 30 graines (salariés d'outre-mer : 9,9 % à la graine 1). Le champ
  `couvert_r1` est contrôlé contre la règle sur chaque graine.
- **Limites.** La population n'a ni statut d'occupation du logement, ni type de commune, ni âge en classes,
  ni statut d'emploi, ni diplôme : les exemples de la spec qui en dépendent (« retraités locataires », « jeunes
  actifs des grandes villes », « indépendants ruraux ») ne sont pas constructibles avant la reconstruction
  groupée de la phase C. « Seul » désigne un foyer fiscal à un déclarant (une personne en union libre déclare
  seule) ; « retraités » désigne les foyers dont les pensions, retraites et rentes (case 1AS) sont la première
  source ; « indépendants et revenus du patrimoine » regroupe les foyers dont la première source n'est ni le
  salaire ni la pension (autres revenus nets positifs et complément de RFR). L'indicateur « 65 ans ou plus »
  n'est pas utilisé : c'est une hypothèse de construction liée aux pensions. Les dixièmes sont ceux du RFR par
  part (fiscal), pas du niveau de vie de l'Insee. Le dernier dixième garde le biais du sommet documenté plus
  bas : ses segments sont couverts par R1.

## Biais connus et limites

- **Structure familiale et âge** : aucune marge publiée au millésime 2024 (décision du manager, IR-REC non
  dégelé). La seule contrainte est la marge de parts par dixième ; après calage (graine 1), la part des
  couples (36,0 %) dépasse le relevé 2042 (31,4 %), celle des divorcés est un peu plus basse (15,6 % contre
  16,4 %), à parts moyennes égales (1,631 contre 1,63 publié). L'âge de 65 ans et plus est une hypothèse sans source
  (n'agit que sous 28 170 € de revenu net global).
- **Complément de RFR trop concentré au sommet** (sens connu) : il fait 55 % du RFR au dernier centième et
  80 % au dernier millième, contre environ 40 % et 65 % pour l'assiette au prélèvement forfaitaire tirée de
  PAR_003 (indicateur indicatif, `validation/diagnostics/IR-REC-2026-12-14.md`, section 5.3). Le poste des
  capitaux garde la forme du J0 (pente 1,5, estimée). Depuis la passe J1-T0.3, un contrôle hors impôt
  pré-enregistré la vérifie au dernier millième des parts : S, part des cases 2DC, 2TR, 3VG et 3UA dans le RFR
  de G1, médiane 60,9 % sur 30 graines pour une fourchette de 50 à 73 % (centre transporté 64,6 %) : **tenu**,
  sans réglage. Ce contrôle ne voit qu'un écart grossier (§ 4 du pré-enregistrement) et ne dit rien des
  fractiles de 99 à 99,9 (§ 6, rapportés par econometre sans verdict).
  Effets relevés par la validation : le décile 10 est sous-imposé (−8,6 %), les tranches à 41 % et 45 %
  comptent trop peu de foyers, l'Île-de-France est sous-imposée de 16,8 %. Une hausse ou une baisse des
  tranches hautes aurait donc un effet mécanique **sous-estimé**.
- **Trop de couples** (sens connu) : 36,0 % des foyers de la population corrigée (graine 1, après calage),
  contre 31,4 % relevés dans la déclaration n° 2042, soit environ 15 % de trop en effectif. Les leviers liés
  au couple (demi-part, parts de base d'un couple) seraient donc **surévalués** d'environ 15 % en effectif
  de foyers touchés. Cause (passe J1-T0.3, point 5) : la marge 6 demande environ 0,04 part par foyer de plus
  que n'en donnent les relevés de couples et d'enfants, faute des demi-parts d'invalidité, d'ancien
  combattant et de résidence alternée dans FIS-001 ; le calage les remplace par des couples.
- **RFR moyen par part du dixième 2 trop haut** (+ 4,7 % en médiane sur 30 graines, tolérance 3 %) : seul
  contrôle hors impôt en échec ; voir « Contrôles hors impôt » et la passe J1-T0.3, point 4.
- **Contrôles C3 et C4 non indépendants** : la forme du couple et la loi de la première tranche ont été
  choisies sur une grille d'après ces contrôles (médiane des graines 1 à 8). Leur respect n'est donc pas une
  vérification indépendante de la population ; seuls l'impôt et les témoins, jamais regardés pendant ce
  choix, le sont. **Le contrôle du sommet (S) reste indépendant** : la passe J1-T0.3 l'a mesuré sans rien
  régler dessus (le sommet tenait).
- **Complément de RFR** : tous les foyers sont traités sans option pour le barème (case 2OP, annexe § 5) ;
  les revenus au quotient restent dans le résidu au barème (annexe § 4) ; cotisations d'épargne retraite
  prises pour leur montant versé (borne haute du montant déduit, annexe note h) ; part des non-résidents
  retirée uniformément par nature, la source ne la publiant pas par case ; présence des postes rares
  (salaires étrangers et impatriés, pensions exonérées et capital, bénéfices exonérés) portée par quelques
  foyers synthétiques seulement. La correction des marches de l'abattement d'âge ajoute du complément de
  capitaux à quelques dizaines de foyers âgés (graine 1 : 75 foyers ; total + 0,4 % sur le complément).
- **Charges déductibles** autres que l'épargne retraite nettées dans les autres revenus (colonne à 0) : une
  réforme de ces charges n'aurait pas d'effet au J0.
- **Composition des hauts revenus** : proportions nationales des tranches fines, appliquées à tous les
  territoires.
- **Non-résidents** : hors champ (marges résidentes) ; le prorata de la marge 3 est une hypothèse de
  construction gelée dans IR-REC.
- **Poids** : rapport poids calé / poids de sondage dans [0,2 ; 5] pour la graine 1 ; effectif équivalent
  de Kish ≈ 3 750 sur 5 000 ; poids minimal ≈ 1 (foyers des tranches les plus hautes).
- Les témoins par taux marginal ne sont comparés qu'avec FIS-001 (T12) ; aucun réglage n'en est tiré.
