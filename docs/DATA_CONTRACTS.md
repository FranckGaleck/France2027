# Contrats de données

Contrat entre le pipeline (`pipeline/`), le moteur (`engine/`) et l'interface (`web/`) : chaque
fichier produit, son contenu, ses unités, ses lecteurs. Rédigé par `data-engineer` à partir du J0,
sur le modèle de `third_party/europe-civilization/docs/DATA_CONTRACTS.md`. Toute modification
d'un contrat est faite ici d'abord, puis des deux côtés, et `make data-check` doit rester vert.

## Conventions

* **`null` signifie « pas de donnée »**, jamais zéro ; un `0` est un vrai zéro. Une cellule couverte
  par le secret statistique est `null` et comptée (`cellules_secretes`). Le moteur refuse `null` dans une
  colonne dont il a besoin : le pipeline impute alors et marque la valeur `estime` avec sa méthode
  (aucune estimation au J0).
* **Montants** en euros courants **entiers**, annuels, du millésime indiqué ; colonnes suffixées `_euros`.
  Les montants publiés en milliers d'euros sont convertis (× 1 000, arrondi à l'euro).
* **Parts** en fractions de 0 à 1.
* **Identifiants officiels** : code officiel géographique (COG) millésimé pour les régions et départements,
  NUTS 2024 pour les territoires du jeu, ISO 3166 alpha-2 pour les pays.
* **Ordre** : tout ordre de liste qui sert d'indice est fixé et écrit ici (territoires, pays, cases).
* **Fichiers du jeu** : objet racine avec `format` et `version_format` (1) ; UTF-8 ; pas de NaN ;
  construits de façon déterministe (deux `make data` sur le même cache donnent les mêmes octets, sauf
  `sources.json` qui date les téléchargements).
* **Aucune microdonnée** : les communes de l'IRCOM restent dans `data/interim/` (non versionné) ; seuls
  des agrégats publiés ou des sommes par territoire sortent du pipeline.

## Pipeline

Flux : source → intermédiaire → constructeur → fichier vérifié (`docs/spec/53-pipeline.md`).
Architecture portée d'Europe-Civilization (MIT, © Andrej Karpathy, © Mathieu Astruc et contributeurs) :
chaque fichier porté le mentionne en tête.

| Commande | Effet |
| --- | --- |
| `make data` = `uv run python -m pipeline all` | fetch, process, build, puis check |
| `make data-check` = `uv run python -m pipeline check` | `check()` de chaque constructeur ; un `ECHEC` fait échouer |
| `python -m pipeline <source>` | fetch + process d'une source (`dgfip_ircom`, `insee_filosofi`, `ign_admin_express`, `natural_earth`) |
| `python -m pipeline <constructeur>` | build d'un constructeur (`params`, `territoires`, `carte`, `almanach`) ; `params` ne lit que `params/` |
| `python -m pipeline fetch\|process\|build [noms]`, `list` | étapes séparées |
| `--offline` | aucun accès réseau : un fichier absent du cache lève une erreur |

### Sources (`pipeline/sources/<id>.py`)

Une source par fournisseur. Classe `Source` avec `info = SourceInfo(id, titre, editeur, page, licence,
mention, registre, description, utilise_pour)` et `colonnes` (déclaration de chaque colonne de chaque
table intermédiaire : nom, type, unité, libellé exact de la source, description). Deux méthodes :

* `fetch(force)` télécharge dans `data/cache/<id>/` par `core/fetch.py`, qui inscrit dans
  `data/cache/<id>/manifest.json` l'URL, le sha256, la taille (`bytes`) et la date de récupération
  (`retrieved`) ; les réponses de service web dont un horodatage change à chaque requête (IGN) ont en plus
  `empreinte_contenu` (sha256 des entités, clés triées). Les URL sont figées sur un millésime : pas de
  découverte réseau à chaque exécution.
* `process()` renvoie les tables (listes de lignes) et les métadonnées (millésime, fichiers bruts utilisés,
  notes) ; `core/store.save_interim` écrit `data/interim/<id>/<table>.parquet` (zstd) et `meta.json`, et
  refuse une colonne non déclarée ou manquante. Les métadonnées de chaque champ Parquet portent l'unité, le
  libellé source et la description.

| Source | Fichier téléchargé (millésime) | Licence | Registre |
| --- | --- | --- | --- |
| `ign_admin_express` | Couches `region` (géométrie) et `departement` (attributs) d'`ADMINEXPRESS-COG-CARTO-PE.2025`, WFS de la Géoplateforme, GeoJSON WGS 84 (édition 2025-01-01, COG 2025) | Licence Ouverte 2.0 | `ign-admin-express-cog-carto-pe-2025` |
| `natural_earth` | `ne_10m_admin_0_countries.geojson`, étiquette v5.1.2 | Domaine public | `natural-earth-admin0-10m-v5-1-2` |
| `insee_filosofi` | `TCRD_022.xlsx` (Niveau de vie en 2023, comparaisons régionales), onglet REG | Licence Ouverte 2.0 (Insee) | `insee-filosofi-tcrd022-regions` |
| `dgfip_ircom` | `ircom-2025-revenus-2024.zip` (IRCOM 2025, revenus 2024) | Licence Ouverte (fr-lo) | `dgfip-ircom-2025-revenus-2024` |

`dgfip_ircom` lit l'intermédiaire de `ign_admin_express` (attribut `after`) pour la table officielle
départements → régions.

### Constructeurs (`pipeline/build/*.py`)

Chaque module déclare `REQUIRES` (intermédiaires lus), `PRODUCES`, `build()` et
`check(jeu_dir) -> [(niveau, message)]`, niveau parmi `OK`, `NOTE`, `ALERTE`, `ECHEC`. Règles du check :
ne lire que `jeu_dir` (et, s'ils existent, les intermédiaires et le cache, sinon `NOTE`) ; un check qui lève
compte comme `ECHEC` ; `menages.json` absent est une `NOTE` tant que la population synthétique (T9) n'existe pas.

| Constructeur | Écrit | Contrôles principaux |
| --- | --- | --- |
| `params` | `params.json` | schéma `parametre.schema.json`, tri, `nature` et `fichier` présents, **à jour avec `params/`** |
| `territoires` | `territoires.json` | 14 territoires, ordre, codes COG et noms contre la couche IGN, à jour avec la nomenclature |
| `carte` | `carte.json` | longueurs, bornes, cohérence pays/territoire, chaque territoire et encart a des cases, cadres d'encart sans terre de la carte principale, contours de chaque région, taille ≤ 1,5 Mo |
| `almanach` (dernier) | `sources.json` | licence, mention, millésime, entrée du registre, sha256 identiques au manifeste du cache, fichiers = fichiers utilisés, taille ≤ 0,1 Mo |

## Fichiers du jeu (`data/jeu/`, versionnés)

| Fichier | Constructeur | Taille (J0) | Budget | Lu par |
| --- | --- | --- | --- | --- |
| `menages.json` | population synthétique (T9, `data-scientist`) | — | 0,3 Mo (binaire au J1) | moteur |
| `params.json` | `params` | 50 ko | 0,5 Mo (avec `rules/`, `events/`, `content/`) | moteur |
| `territoires.json` | `territoires` | 2 ko | 0,8 Mo | moteur, interface |
| `carte.json` | `carte` | 212 ko | 1,5 Mo | interface (`dev-carte`) seulement |
| `sources.json` | `almanach` | 6 ko | 0,1 Mo | interface (Almanach) |

Le moteur ne lit que `menages.json`, `params.json` et `territoires.json` (ADR 0003, D11 et D15), reçus en
octets de l'hôte ; il n'ouvre aucun fichier.

### `menages.json` (`format: "france2027.menages"`)

Produit par la population synthétique (T9), pas par ce pipeline au J0. Contrat de l'ADR 0003 D15 :
stockage **en colonnes** (un tableau par variable, de même longueur dans une table).

| Clé | Type | Contenu |
| --- | --- | --- |
| `format`, `version_format` | texte, entier | `"france2027.menages"`, `1` |
| `millesime` | entier | année des revenus de la population (celle des marges et de la cible d'IR-REC) |
| `graine_population` | entier | graine du tirage versionné (une seule population versionnée, ADR 0002 D9) |
| `methode` | texte | renvoi vers cette section et vers le rapport de calage |
| `menages.id` | u32[] | strictement croissant |
| `menages.territoire` | texte[] | `id` de `territoires.json` |
| `menages.poids` | f64[] > 0 | ménages représentés (hauts revenus sur-échantillonnés, ADR 0002 D4) |
| `colonnes_foyers` | liste | description de chaque colonne variable des foyers : `{nom, type, valeurs?}`, `type` parmi `entier`, `euros_entiers`, `reel`, `booleen`, `code` (liste fermée `valeurs`) |
| `foyers.id` | u32[] | strictement croissant |
| `foyers.menage` | u32[] | indice (base 0) dans `menages`, non décroissant |
| `foyers.<colonne>` | selon `colonnes_foyers` | **à fixer par FIS-001** (eco-fiscalite) : catégories de revenus, situation familiale et ses codes, personnes à charge, cases de demi-parts (ou parts calculées). Proposition en cours de revue : `docs/mecanismes/FIS-001.md`, section « Entrées » (`variables_entree`) ; ce contrat sera recopié ici quand la fiche sera validée |

* Ménage et foyer sont deux tables dès le J0 ; au J0 un ménage a exactement un foyer (ADR 0002 D5). Le
  territoire et le poids sont portés par le ménage ; un foyer prend le poids de son ménage.
* Ordre : ménages triés par `id`, foyers par `(menage, id)` ; le moteur refuse un fichier non trié.
* `null` refusé dans une colonne déclarée en entrée par FIS-001 ; montants `_euros` entiers.
* Marges de calage, cible et témoin d'IR-REC : choisis par `econometre` (T7) dans les intermédiaires
  `dgfip_ircom/*` ci-dessous, gelés dans `validation/episodes/IR-REC.yaml` avant la construction.

### `params.json` (`format: "france2027.params"`)

```json
{"format": "france2027.params", "version_format": 1, "parametres": [
  {"id": "…", "libelle": "…", "unite": "…", "centrale": 0.2, "basse": 0.1, "haute": 0.3,
   "distribution": "triangulaire", "domaine_validite": "…", "statut": "a_verifier", "sources": [{"id": "…"}],
   "…": "tous les autres champs du YAML", "nature": "monde", "fichier": "registre/elasticites_initiales.yaml"}
]}
```

* Une entrée par paramètre de `params/registre/*.yaml` et `params/jeu/*.yaml`, avec **tous les champs** du
  YAML (schéma `schemas/parametre.schema.json`), validés à la construction.
* `nature` toujours explicite (`monde` si absente du YAML) ; `fichier` : chemin du YAML relatif à `params/`.
* Triée par `id` ; identifiants uniques entre les deux dossiers. Dates YAML écrites en texte `AAAA-MM-JJ`.
* Le moteur lit `id`, `unite`, `nature`, `centrale`, `basse`, `haute`, `distribution`, `statut`, `millesime`
  et ignore le reste. **`make data-check` échoue si `params.json` n'est pas à jour avec les YAML** :
  après toute modification de `params/`, lancer `uv run python -m pipeline params` (hors ligne, sans source).

### `territoires.json` (`format: "france2027.territoires"`)

```json
{"format": "france2027.territoires", "version_format": 1, "niveau": "region", "millesime_cog": 2025,
 "nomenclature_nuts": "NUTS 2024", "territoires": [
  {"id": "FR1", "nom": "Île-de-France", "nuts": "FR1", "cog_regions": ["11"], "outre_mer": false},
  {"id": "FRY", "nom": "Outre-mer", "nuts": "FRY", "cog_regions": ["01", "02", "03", "04", "06"], "outre_mer": true}]}
```

* 14 territoires : FR1, FRB, FRC, FRD, FRE, FRF, FRG, FRH, FRI, FRJ, FRK, FRL, FRM, FRY, dans cet ordre
  (régions métropolitaines par code COG croissant, puis l'outre-mer). Cet ordre fixe les indices internes du
  moteur et l'ordre des sommes nationales.
* Identifiants seulement, **sans contours** (ADR 0003 D11) : les contours sont dans `carte.json`.
* Source : `pipeline/nomenclatures/territoires.yaml` (table COG → NUTS 2024). Codes NUTS vérifiés le 2026-12-13
  sur la liste publiée par Eurostat (`NUTS_AT_2024.csv`) ; codes et noms COG contrôlés à chaque construction
  sur la couche régions IGN COG 2025.

### `carte.json` (`format: "france2027.carte"`)

Lu par l'interface seule. Tableaux compacts, une valeur par case.

| Clé | Contenu |
| --- | --- |
| `projection` | Lambert azimutale équivalente sur la sphère (rayon 6 371,0088 km) centrée sur `lon0` 2,5°, `lat0` 46,5° ; `x = (X_km − x_min_km) × unites_par_km`, `y = (y_max_km − Y_km) × unites_par_km` ; 2,5 unités par km (1 unité = 0,4 km), comme Europe-Civilization |
| `grille` | `rayon` 25 unités (10 km, environ 17 km d'un bord à l'autre, 260 km²), `colonnes` 123, `lignes` 128 (15 744 cases), `largeur`, `hauteur` en unités ; cases à sommet en haut, disposition « odd-r » : centre de (col, lig) en `x = √3·r·(col + 0,5·(lig & 1))`, `y = 1,5·r·lig` ; voisins dans l'ordre E, SE, SO, O, NO, NE ; indice = `lig × colonnes + col`. Identique à `pipeline/core/hexgrid.py` |
| `pays` | `[{code, nom}]` : la France est toujours l'indice 0, puis les pays présents par code ISO croissant |
| `territoires` | identifiants de `territoires.json`, **même ordre** |
| `cases.pays` | entier par case : indice dans `pays`, ou `-1` pour la mer |
| `cases.territoire` | entier par case : indice dans `territoires` pour une case française, `-1` sinon |
| `encarts` | `[{id, nom, cog_region, territoire: "FRY", cadre: [x0, y0, x1, y1], km_par_unite, fenetre_lon, fenetre_lat}]` : les cinq régions d'outre-mer, chacune dans un cadre posé en mer avec sa propre échelle |
| `contours` | `[{cog_region, nom, territoire, anneaux}]` : une entrée par région COG (18) ; `anneaux` = liste d'anneaux à plat `[x0, y0, x1, y1, …]` en unités de carte, arrondis à 0,1, règle pair-impair |
| `regles` | texte des règles de construction (terre, pays, territoire, encarts, contours), pour l'interface et l'Almanach |
| `sources` | identifiants des sources de `sources.json` utilisées |

Règles : une case est terre si au moins 4 de ses 7 points (centre et six points à 60 % du chemin vers les
sommets) sont dans une région IGN ou un pays Natural Earth ; pays et région majoritaires, le centre
départageant ; une case française côtière sans point dans une région prend la région la plus fréquente de ses
voisines françaises ; une case dont le centre est dans un cadre d'encart ne regarde que l'encart. Contours
simplifiés par Douglas-Peucker (tolérance 1 unité), îlots de moins de 25 unités² omis. Lacs, relief, villes et
couverture du sol : hors périmètre au J0 (`null` n'est pas utilisé : ces clés n'existent pas encore).

### `sources.json` (`format: "france2027.sources"`)

```json
{"format": "france2027.sources", "version_format": 1, "sources": [
  {"id": "dgfip_ircom", "titre": "…", "editeur": "…", "page": "https://…", "licence": "…", "mention": "…",
   "registre": "dgfip-ircom-2025-revenus-2024", "millesime": "IRCOM 2025, revenus 2024", "description": "…",
   "utilise_pour": ["…"], "fichiers": [{"chemin": "…", "url": "https://…", "sha256": "…", "octets": 18181698,
   "recupere_le": "2026-12-13T…+00:00", "empreinte_contenu": "(services web seulement)"}]}]}
```

Seuls les fichiers réellement lus par `process()` sont cités. `mention` est le texte à afficher dans l'écran
Almanach (Licence Ouverte : concédant et date ; aucun logo). `registre` renvoie à `sources/registre.yaml`.

## Intermédiaires (`data/interim/<source>/<table>.parquet`, non versionnés)

Chaque colonne ci-dessous est déclarée dans le code de la source ; `make test` vérifie que chacune figure ici.

### `ign_admin_express`

#### `ign_admin_express/regions` (18 lignes)

| Colonne | Type | Libellé source | Description |
| --- | --- | --- | --- |
| `code_insee` | texte | code_insee | Code COG de la région |
| `nom` | texte | nom_officiel | Nom officiel |
| `geometrie_geojson` | texte | (géométrie) | MultiPolygon GeoJSON, degrés WGS 84 (lon, lat) |

#### `ign_admin_express/departements` (101 lignes)

| Colonne | Type | Libellé source | Description |
| --- | --- | --- | --- |
| `code_insee` | texte | code_insee | Code COG du département (2A, 2B, 971…) |
| `nom` | texte | nom_officiel | Nom officiel |
| `code_region` | texte | code_insee_de_la_region | Code COG de sa région : table officielle de passage départements → régions |

### `natural_earth`

#### `natural_earth/pays`

| Colonne | Type | Libellé source | Description |
| --- | --- | --- | --- |
| `code` | texte | ISO_A2_EH | ISO 3166 alpha-2 (`ISO_A2_EH` comble les `-99` d'`ISO_A2`) |
| `code_a3` | texte | ADM0_A3 | Code à trois lettres |
| `nom` | texte | NAME_FR | Nom français |
| `fenetre` | texte | | `europe` ou identifiant d'encart (`FRY1`…`FRY5`) |
| `anneaux_json` | texte | (géométrie) | Anneaux découpés à la fenêtre, `[[[lon, lat], …], …]` |

### `insee_filosofi`

#### `insee_filosofi/regions` (15 lignes : 13 régions, La Réunion, France métropolitaine)

| Colonne | Type | Unité | Libellé source | Description |
| --- | --- | --- | --- | --- |
| `zone` | texte | | | `region` ou `france_metropolitaine` |
| `cog_region` | texte | | 1re colonne | Code COG ; `null` pour la France métropolitaine |
| `territoire` | texte | | | Territoire du jeu si la région le représente seule ; `null` pour La Réunion (FRY agrège cinq régions, sans valeur Filosofi publiée) |
| `libelle` | texte | | 2e colonne | Libellé Insee |
| `niveau_vie_median_euros` | euros | € par an et par unité de consommation | Niveau de vie médian | |
| `d1_niveau_vie_euros` | euros | idem | 1ᵉʳ décile du niveau de vie | |
| `d9_niveau_vie_euros` | euros | idem | 9ᵉ décile du niveau de vie | |
| `millesime` | entier | année | titre de l'onglet | 2023 au J0 |

Champ : France métropolitaine et La Réunion, personnes des ménages fiscaux en logement ordinaire à revenu
disponible positif ou nul. Usage : contrôle d'ordre de grandeur du calque (ADR 0002 D7), pas une marge.

### `dgfip_ircom` (IRCOM 2025, revenus 2024)

Toutes les tables par tranche partagent les colonnes suivantes (« colonnes de tranche ») :

| Colonne | Type | Unité | Libellé source | Description |
| --- | --- | --- | --- | --- |
| `rang` | entier | | | Rang de la ligne dans son bloc (ordre de publication) ; absent de `communes` |
| `tranche_libelle` | texte | | Revenu fiscal de référence par tranche (en euros) | Libellé exact |
| `niveau` | texte | | | `tranche` (les lignes `tranche` d'un bloc forment une partition du total), `sous_total` (« Plus de 100 000 dont: »), `total`, `dont_non_residents` |
| `borne_basse_euros` | euros | € de RFR | libellé | Borne basse lue dans le libellé ; `null` pour un total |
| `borne_basse_incluse` | booléen | | libellé | vrai pour « X à Y », faux pour « Plus de X » / « + de X » |
| `borne_haute_euros` | euros | € de RFR | libellé | Borne haute incluse ; `null` pour une tranche ouverte ou un total |
| `nb_foyers` | entier | foyers fiscaux | Nombre de foyers fiscaux | Déclarations déposées, imposées ou non |
| `rfr_euros` | euros | € | Revenu fiscal de référence des foyers fiscaux | |
| `impot_net_euros` | euros | € | Impôt net (total)* | Impôt émis par voie de rôle, net des restitutions (peut être négatif), hors PFU et prélèvements libératoires. **N'est pas** la grandeur cible d'IR-REC (droits simples, ADR 0002 D1) |
| `nb_foyers_imposes` | entier | foyers fiscaux | Nombre de foyers fiscaux imposés | Impôt final strictement positif |
| `rfr_foyers_imposes_euros` | euros | € | Revenu fiscal de référence des foyers fiscaux imposés | |
| `nb_foyers_salaires` | entier | foyers fiscaux | Traitements et salaires / Nombre de foyers concernés | |
| `salaires_euros` | euros | € | Traitements et salaires / Montant | Avant la déduction forfaitaire de 10 % |
| `nb_foyers_pensions` | entier | foyers fiscaux | Retraites et pensions / Nombre de foyers concernés | |
| `pensions_euros` | euros | € | Retraites et pensions / Montant | Avant la déduction forfaitaire de 10 % |
| `cellules_secretes` | entier | cellules | n.c. | Cellules de la ligne couvertes par le secret statistique (`null`) |

Tous les montants du fichier sont en milliers d'euros (mention lue dans chaque feuille) et convertis en euros
entiers. Les bornes des tranches viennent des libellés du fichier, jamais du code.

#### `dgfip_ircom/national` (28 lignes)

Colonnes de tranche. Fichier `national/national.xls` : 8 tranches jusqu'à 100 000 € puis 17 tranches au-delà
(100 001 à 200 000 … plus de 9 000 000), soit **25 lignes `tranche`** qui partitionnent le total ; une ligne
`sous_total` (« Plus de 100 000 dont: »), `total` (41 635 259 foyers), `dont_non_residents` (DINR, incluse
dans le total). Secret statistique : quelques cellules `nb_foyers_imposes` et `rfr_foyers_imposes_euros` des
tranches au-delà de 3 millions.

#### `dgfip_ircom/regions` (135 lignes = 15 zones × 9)

| Colonne | Type | Description |
| --- | --- | --- |
| `zone_ircom` | texte | Onglet du fichier régional : code COG de la région, `DM` (les cinq DOM) ou `ET` (non-résidents, B31) |
| `libelle_zone` | texte | Libellé après « REGION: » |
| `cog_region` | texte | Code COG ; `null` pour `DM` et `ET` |
| `territoire` | texte | Territoire du jeu ; `FRY` pour `DM` (contrôlé : somme des cinq départements 97x) ; `null` pour `ET` |

puis les colonnes de tranche (8 tranches et le total). La somme des 15 totaux est égale au total national.

#### `dgfip_ircom/departements` (909 lignes = 101 départements × 9)

| Colonne | Type | Description |
| --- | --- | --- |
| `dep_dgfip` | texte | Code de direction du fichier (`290`, `2A0`, `971`…) |
| `dep_cog` | texte | Code COG du département |
| `cog_region` | texte | Région COG (table officielle IGN) |
| `libelle` | texte | Libellé du fichier (« FINISTERE ») |

puis les colonnes de tranche : bloc de tête de chaque `departemental/<code>.xls` (total publié du département).
`dB31.xls` (non-résidents, en-têtes techniques) n'est pas lu : les non-résidents sont dans `regions` (`ET`) et
dans la ligne DINR nationale.

#### `dgfip_ircom/communes` (85 604 lignes, interne au pipeline)

| Colonne | Type | Description |
| --- | --- | --- |
| `dep_dgfip` | texte | Code de direction (`131` et `132` pour les Bouches-du-Rhône, `754`… pour Paris, `B31` pour les non-résidents) |
| `dep_cog` | texte | Code COG du département ; `null` pour B31 |
| `commune_dgfip` | texte | Numéro de commune dans la direction |
| `libelle` | texte | Nom de la commune |

puis les colonnes de tranche sans `rang`. Par tranche pour les grandes communes, ligne `Total` seule pour les
autres ; 63 815 cellules secrètes. Ne sort jamais du pipeline.

#### `dgfip_ircom/departements_depuis_communes` (101 lignes) et `dgfip_ircom/regions_depuis_communes` (18 lignes)

Agrégation communes → départements → régions des lignes `Total` des communes, par la table officielle
départements → régions d'IGN (`ign_admin_express/departements`).

| Colonne | Type | Description |
| --- | --- | --- |
| `dep_cog` | texte | (départements) Code COG du département |
| `cog_region` | texte | Code COG de la région |
| `territoire` | texte | Territoire du jeu (NUTS 2024) ; les cinq régions d'outre-mer ont `FRY` |
| `nb_departements` | entier | (régions) Départements sommés |
| `nb_communes` | entier | Communes sommées |
| `<mesure>` | comme ci-dessus | Somme des cellules publiées des neuf mesures (`nb_foyers` … `pensions_euros`) ; **minorée** si des cellules sont secrètes |
| `<mesure>_cellules_secretes` | entier | Nombre de communes dont la cellule est secrète, pour chaque mesure : `nb_foyers_cellules_secretes`, `rfr_euros_cellules_secretes`, `impot_net_euros_cellules_secretes`, `nb_foyers_imposes_cellules_secretes`, `rfr_foyers_imposes_euros_cellules_secretes`, `nb_foyers_salaires_cellules_secretes`, `salaires_euros_cellules_secretes`, `nb_foyers_pensions_cellules_secretes`, `pensions_euros_cellules_secretes` |

Écart maximal avec les totaux régionaux publiés : 0,02 % du nombre de foyers (Corse), dû au secret. Pour les
marges, préférer les tableaux publiés (`regions`, `national`) ; l'agrégation sert de contrôle et de base aux
niveaux que la DGFiP ne publie pas (au J1 : circonscriptions, zones d'emploi, par tables de passage officielles).

### Colonnes disponibles pour les marges, la cible et les témoins (pour `econometre`, T7)

| Besoin | Table | Colonnes | Remarque |
| --- | --- | --- | --- |
| Foyers par tranche de RFR, national | `dgfip_ircom/national` | `nb_foyers`, `rfr_euros` par ligne `tranche` (25) | détail fin des hauts revenus, utile au sur-échantillonnage (ADR 0002 D4) |
| Foyers par tranche et par territoire | `dgfip_ircom/regions` | idem, 8 tranches × 13 régions + `DM` (FRY) | non-résidents (`ET`) hors territoires |
| Foyers imposés | `national`, `regions` | `nb_foyers_imposes`, `rfr_foyers_imposes_euros` | quelques cellules secrètes au national |
| Revenus d'activité et de remplacement | `national`, `regions` | `nb_foyers_salaires`, `salaires_euros`, `nb_foyers_pensions`, `pensions_euros` | montants bruts de la déduction de 10 % |
| Impôt | `national`, `regions` | `impot_net_euros` | à ne pas mettre dans les marges (ADR 0002 D3) ; impôt net de rôle, différent des droits simples |
| Ordre de grandeur du niveau de vie | `insee_filosofi/regions` | `niveau_vie_median_euros`, `d1_…`, `d9_…` | Filosofi 2023 ; millésime et concept différents de l'IRCOM 2024 |
