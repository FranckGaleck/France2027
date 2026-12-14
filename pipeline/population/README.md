# Population synthétique (`pipeline/population/`)

Produit `data/jeu/menages.json` (contrat : ADR 0003-D15, colonnes de foyers de FIS-001) : 5 000 foyers
fiscaux résidents, un foyer par ménage (ADR 0002-D5), hauts revenus sur-représentés avec des poids
(ADR 0002-D4), calés sur les six marges gelées d'IR-REC (`validation/episodes/IR-REC.yaml`). Auteur :
data-scientist (J0-T9 ; corrections C2 à C4 du diagnostic `validation/diagnostics/IR-REC-2026-12-14.md`,
2026-12-14). Ce document décrit la méthode ; le contrat de `menages.json` est dans `docs/DATA_CONTRACTS.md`.

## Commandes et API

| Usage | Appel |
| --- | --- |
| Population versionnée (graine 1) et rapport de calage | `uv run python -m pipeline population` |
| Contrôles (taille, contrat, cohérence, reproduction, marges, chargement par le moteur) | `make data-check` (`population.check`) |
| Population pour une graine (ensemble de validation d'IR-REC) | `population.construire(graine, entrees=None)` |

```python
from pipeline import population

entrees = population.Entrees.charger()  # à charger une fois pour tout l'ensemble
for graine in range(1, 31):
    r = population.construire(graine, entrees)  # r.document (dict), r.octets() (menages.json), r.rapport
    # r.salaires_exoneres : S1, S2, S4, S5 déclarés par foyer (ordre du fichier), pour la marge 4
    # r.rapport["controles"] : contrôles hors impôt C2 à C4 (controles.Controle)
```

`construire` ne lit que des fichiers versionnés : `validation/donnees/ircom_regions.json`,
`ircom_national.json`, `par003_parts_dixiemes.json`, `decl2042_cases.json` (complément de RFR) et
`par003_rfr_dixiemes.json` (contrôles hors impôt seulement) (copies hors ligne de data-engineer),
`validation/episodes/IR-REC.yaml` (tolérances), `data/jeu/params.json` (paramètres de FIS-001),
`data/jeu/territoires.json` et `structure_a_priori.yaml`. Elle tourne sans cache ni réseau (CI). Seule
la graine 1 est versionnée (ADR 0002-D9) ; les autres tirages ne sont pas écrits sur disque.

Durée : 0,5 à 0,9 s par population sur la machine de développement (un fil BLAS), 18 s pour les
graines 1 à 30, toutes calées avec les premières bornes [0,2 ; 5] (mesure du 2026-12-14).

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

## Biais connus et limites

- **Structure familiale et âge** : aucune marge publiée au millésime 2024 (décision du manager, IR-REC non
  dégelé). La seule contrainte est la marge de parts par dixième ; après calage (graine 1), la part des
  couples (36,0 %) dépasse le relevé 2042 (31,4 %), celle des divorcés est un peu plus basse (15,6 % contre
  16,4 %), à parts moyennes égales (1,631 contre 1,63 publié). L'âge de 65 ans et plus est une hypothèse sans source
  (n'agit que sous 28 170 € de revenu net global).
- **Complément de RFR trop concentré au sommet** (sens connu) : il fait 55 % du RFR au dernier centième et
  80 % au dernier millième, contre environ 40 % et 65 % pour l'assiette au prélèvement forfaitaire tirée de
  PAR_003 (indicateur indicatif, `validation/diagnostics/IR-REC-2026-12-14.md`, section 5.3). Le poste des
  capitaux garde la forme du J0 (pente 1,5, estimée), qu'aucun contrôle hors impôt ne permet de vérifier.
  Effets relevés par la validation : le décile 10 est sous-imposé (−8,6 %), les tranches à 41 % et 45 %
  comptent trop peu de foyers, l'Île-de-France est sous-imposée de 16,8 %. Une hausse ou une baisse des
  tranches hautes aurait donc un effet mécanique **sous-estimé**.
- **Trop de couples** (sens connu) : 36,0 % des foyers de la population corrigée (graine 1, après calage),
  contre 31,4 % relevés dans la déclaration n° 2042, soit environ 15 % de trop en effectif. Les leviers liés
  au couple (demi-part, parts de base d'un couple) seraient donc **surévalués** d'environ 15 % en effectif
  de foyers touchés.
- **Contrôles C3 et C4 non indépendants** : la forme du couple et la loi de la première tranche ont été
  choisies sur une grille d'après ces contrôles (médiane des graines 1 à 8). Leur respect n'est donc pas une
  vérification indépendante de la population ; seuls l'impôt et les témoins, jamais regardés pendant ce
  choix, le sont.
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
