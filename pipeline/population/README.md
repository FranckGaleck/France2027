# Population synthétique (`pipeline/population/`)

Produit `data/jeu/menages.json` (contrat : ADR 0003-D15, colonnes de foyers de FIS-001) : 5 000 foyers
fiscaux résidents, un foyer par ménage (ADR 0002-D5), hauts revenus sur-représentés avec des poids
(ADR 0002-D4), calés sur les six marges gelées d'IR-REC (`validation/episodes/IR-REC.yaml`). Auteur :
data-scientist (J0-T9). Ce document décrit la méthode ; le contrat de `menages.json` est dans `docs/DATA_CONTRACTS.md`.

## Commandes et API

| Usage | Appel |
| --- | --- |
| Population versionnée (graine 1) et rapport de calage | `uv run python -m pipeline population` |
| Contrôles (taille, contrat, cohérence, marges, chargement par le moteur) | `make data-check` (`population.check`) |
| Population pour une graine (ensemble de validation d'IR-REC) | `population.construire(graine, entrees=None)` |

```python
from pipeline import population

entrees = population.Entrees.charger()  # à charger une fois pour tout l'ensemble
for graine in range(1, 31):
    r = population.construire(graine, entrees)  # r.document (dict), r.octets() (menages.json), r.rapport
```

`construire` ne lit que des fichiers versionnés : `validation/donnees/ircom_regions.json`,
`ircom_national.json`, `par003_parts_dixiemes.json` (copies hors ligne de data-engineer),
`validation/episodes/IR-REC.yaml` (tolérances), `data/jeu/params.json` (paramètres de FIS-001),
`data/jeu/territoires.json` et `structure_a_priori.yaml`. Elle tourne sans cache ni réseau (CI). Seule
la graine 1 est versionnée (ADR 0002-D9) ; les autres tirages ne sont pas écrits sur disque.

Durée : environ 0,4 à 0,7 s par population sur la machine de développement (un fil BLAS), 16 à 19 s
pour 30 graines ; une graine sur trente (la 18) passe par le second jeu de bornes et prend 2,6 s.

## Déterminisme

Un seul générateur `numpy.random.Generator(PCG64(graine))`, aucune dépendance à l'heure, ordre des
tirages fixe. Les poids calés sont arrondis au centième après un calage poussé à 1e-12 en écart relatif :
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
   [9 M€, 450 M€] (plafond de construction) de moyenne publiée.
3. **Structure a priori** (`structure_a_priori.yaml`) : présence et montants de salaires et pensions,
   autres revenus, complément de RFR, situation familiale, enfants, cases T et L, âge, partage entre
   déclarants, zone de réfaction outre-mer. Valeurs publiées (« relevés ») de la déclaration n° 2042
   (`dgfip-ir-declarations-2042-nat`, revenus 2024, statut `verifiee` le 2026-12-14 par verificateur-sources) et d'IRCOM hors marges
   (composition des tranches fines nationales, foyers des cinq DOM par tranche) ; formes non publiées en
   hypothèses `estime`, chacune avec sa méthode. Les niveaux des hypothèses sont résolus à chaque tirage
   pour que la population a priori reproduise le relevé cité (rapport : « niveaux résolus »).
4. **Montants** : salaires et pensions bruts déduits de leurs parts nettes ; autres revenus au barème =
   résidu entier calculé par bissection pour que le RFR recalculé par les équations 1 à 6 de FIS-001
   (`fiscal.py`, entiers exacts, ADR 0003-A1) égale la cible. Les marches de l'abattement des personnes
   âgées rendent quelques valeurs inaccessibles : le RFR retenu reste alors dans la tranche tirée.
5. **Calage** (`calage.py`) : méthode logit bornée de Deville et Särndal (CALMAR) résolue par Newton, sur
   325 contraintes (112 + 112 + 36 + 28 + 28 + 9), bornes du rapport poids calé / poids de sondage
   [0,2 ; 5], élargies à [0,05 ; 20] puis [0,01 ; 100] si nécessaire, puis raking non borné. La marge 6
   (rapport parts / foyers) s'écrit Σ w 1[dixième] (parts − p̄) = 0. Les foyers sont classés par le RFR et
   les parts **recalculés** (sorties de FIS-001), jamais par les cibles de tirage.

### Marges appliquées (IR-REC.yaml, gelé)

| Marge | Niveau | Tolérance |
| --- | --- | --- |
| 1. foyers par territoire × tranche de RFR | 112 cellules | 1 % |
| 2. RFR par territoire × tranche | 112 cellules | 1 % |
| 3. foyers et RFR des tranches fines nationales > 100 000 €, non-résidents retirés au prorata | 18 tranches × 2 | 5 % |
| 4. foyers salariés et salaires (déclarants 1 + 2) par territoire | 14 × 2 | 2 % |
| 5. foyers pensionnés et pensions par territoire | 14 × 2 | 2 % |
| 6. parts moyennes par dixième national de RFR par part | dixièmes 2 à 10 | 2 % |

Le texte d'IR-REC.yaml annonce « 17 tranches » pour la marge 3, mais le filtre qu'il fixe (rangs 8 à 25
de `national`) en donne 18, dont la somme égale bien les 1 403 940 foyers résidents annoncés : les 18
tranches sont appliquées. Règle de fusion (cellule de moins de 10 foyers synthétiques fusionnée avec la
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
positifs, zone outre-mer si et seulement si le territoire est `outre_mer`) ; écart de chaque marge à sa
tolérance gelée, recalculé depuis le fichier ; chargement par le moteur (`france2027_moteur.Partie`,
`NOTE` si le module n'est pas construit) ; revenu imposable, RFR et parts de `fiscal.py` identiques à ceux
du moteur (`NOTE` tant que le moteur ne publie pas ces sorties).

## Biais connus et limites

- **Structure familiale et âge** : aucune marge publiée au millésime 2024 (décision du manager, IR-REC non
  dégelé). La seule contrainte est la marge de parts par dixième ; après calage, la part des couples
  (34,8 %) dépasse le relevé 2042 (31,4 %), celle des divorcés est un peu plus basse (15,8 % contre 16,4 %),
  à parts moyennes égales (1,627 contre 1,63 publié). L'âge de 65 ans et plus est une hypothèse sans source
  (n'agit que sous 28 170 € de revenu net global).
- **Complément de RFR** : tous les revenus de capitaux et plus-values des cases 2DC à 3VZ sont mis hors
  barème, y compris ceux imposés au barème sur option (case 2OP) : l'impôt au barème du modèle en est
  légèrement abaissé (sens connu).
- **Charges déductibles** nettées dans les autres revenus (colonne à 0) : une réforme des charges n'aurait
  pas d'effet au J0.
- **Composition des hauts revenus** : proportions nationales des tranches fines, appliquées à tous les
  territoires.
- **Non-résidents** : hors champ (marges résidentes) ; le prorata de la marge 3 est une hypothèse de
  construction gelée dans IR-REC.
- **Poids** : rapport poids calé / poids de sondage dans [0,2 ; 5] pour la graine 1 ; effectif équivalent
  de Kish ≈ 3 750 sur 5 000 ; poids minimal ≈ 1 (foyers des tranches les plus hautes).
- Les témoins par taux marginal ne sont comparés qu'avec FIS-001 (T12) ; aucun réglage n'en est tiré.
