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
  construits de façon déterministe (deux `make data` sur le même cache donnent les mêmes octets ;
  `sources.json` reprend les dates de téléchargement du manifeste, donc change après un `fetch --force`).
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
| `python -m pipeline <source>` | fetch + process d'une source (`dgfip_ircom`, `dgfip_ir_stats`, `dgfip_ir_2042`, `insee_filosofi`, `ign_admin_express`, `natural_earth`) |
| `python -m pipeline <constructeur>` | build d'un constructeur (`params`, `territoires`, `carte`, `validation`, `ir_rec_sommet`, `population`, `almanach`) ; `params` ne lit que `params/` ; `validation` écrit `validation/donnees/` ; `ir_rec_sommet` écrit `validation/donnees/ir_rec_sommet.json` depuis le cache de `dgfip_ir_2042` ; `population` (= l'ancienne commande `python -m pipeline population`) ne lit que des fichiers versionnés |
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
| `dgfip_ir_stats` | 16 classeurs d'impots.gouv.fr : `nid_25518_ir_deciles_rfr_par_part.xlsx` (PAR_003 national, onglet `a2024`), `nid_25519_ir_taux_marginal.xlsx` (onglet `2024`), `nid_25521…25534_ir_deciles_rfr_par_part_<région>.xlsx` (PAR_003 régionaux, onglet `2024`) | Licence Ouverte Etalab 2.0 | une entrée par classeur : `dgfip-ir-deciles-rfr-part`, `dgfip-ir-taux-marginal`, `dgfip-ir-deciles-rfr-part-<région>` (champ `registre` du manifeste) |
| `dgfip_ir_2042` | `ir-declarations-2042-nat-2024.json` : export JSON de data.economie.gouv.fr, jeu `ir-declarations-2042-nat` filtré sur `annee = 2024` (1 213 cases, mise à jour du 07/04/2026) | Licence Ouverte Etalab 2.0 (clause générale du portail) | `dgfip-ir-declarations-2042-nat` (sha256 de l'export cité dans la note) |
| `insee_bdm` | 6 réponses SDMX de la BDM de l'Insee (`bdm.insee.fr/series/sdmx/data/`) : `cnt_pib.xml` (`CNT-2020-PIB-EQB-RF`), `cnt_secteurs.xml` (`CNT-2020-CSI`), `cnt_branches.xml` (`CNT-2020-CB`), `dette_apu.xml` (`DETTE-TRIM-APU-2020`), `emploi_regional.xml` (`TCRED-EMPLOI-SALARIE-TRIM`), `chomage_ipc.xml` (idbanks 001688527 et 011814630) ; depuis 2009 (2011 pour l'emploi régional), comptes publiés jusqu'à 2026T3 | Licence Ouverte 2.0 (Insee), à confirmer par conformite pour le service SDMX | `insee-bdm-cnt-2020`, `insee-bdm-dette-trim-apu-2020`, `insee-bdm-emploi-chomage-ipc` (champ `registre` du manifeste) |
| `insee_comptes` | `T_8200_2025_fr.xlsx` et `T_8200_1959_2019_fr.zip` (comptes de patrimoine, tableau 8.200, base 2020), `ECRT2022_EC1.xlsx` (projection de population active 2022-2070), `TF206.csv` (Budget de famille 2017, coefficients budgétaires par décile) | Licence Ouverte 2.0 (Insee) | `insee-cna-2020-patrimoine-t8200`, `insee-projection-population-active-2022`, `insee-bdf-2017-depenses` (tableau TF206) ; `insee-comptes-apu-2025` pour les tableaux 3.201 à 3.217 (fusions de J1-C1-3c) |
| `bce_irs` | `irs_FR.csv`, `irs_DE.csv` : taux longs harmonisés à 10 ans (série IRS de la BCE, `M.<pays>.L.L40.CI.0000.EUR.N.Z`), mensuels depuis 2009-01 | Conditions de réutilisation de la BCE (citer, reproduire fidèlement, signaler les modifications), à confirmer par conformite | `bce-irs-taux-longs-fr-de-2009` |

`dgfip_ircom` lit l'intermédiaire de `ign_admin_express` (attribut `after`) pour la table officielle
départements → régions. Une source qui réunit plusieurs classeurs (`dgfip_ir_stats`) inscrit l'entrée du
registre de chacun dans son manifeste (`registre`, et `page` : l'adresse node/<n> qui redirige vers le fichier).
`dgfip_ir_2042` refuse dans `process()` un export dont le sha256 diffère de celui de la note du registre (le
portail peut republier le jeu ; un nouvel export repasse par verificateur-sources). Son `fetch()` télécharge
aussi, une fois, les exports des revenus 2020 et 2021 (`ir-declarations-2042-nat-2020.json`, 144 655 octets,
sha256 `504e0553…66b5` ; `ir-declarations-2042-nat-2021.json`, 193 110 octets, sha256 `cd4409d7…03b6` ; même
requête, `annee=date'2020'` et `date'2021'` ; empreintes complètes figées dans `HISTORIQUE`). `process()` ne les
lit pas : ils ne servent qu'au constructeur `ir_rec_sommet` (contrôle de validation), n'ont pas d'intermédiaire et
ne figurent pas dans l'Almanach, qui ne cite que les fichiers des données du jeu.

Les réponses SDMX de la BDM portent un horodatage (`Prepared`) : leur sha256 change à chaque requête. Le
manifeste d'`insee_bdm` inscrit donc aussi `empreinte_contenu`, sha256 des séries (attributs triés) et des
observations ; c'est elle que cite la note du registre. Une valeur absente (`NaN` ou vide) est lue `null`.

### Constructeurs (`pipeline/build/*.py`)

Chaque module déclare `REQUIRES` (intermédiaires lus), `PRODUCES`, `build()` et
`check(jeu_dir) -> [(niveau, message)]`, niveau parmi `OK`, `NOTE`, `ALERTE`, `ECHEC` ; `LIT` (facultatif)
décrit pour `list` les fichiers versionnés lus par un constructeur sans intermédiaire. Règles du check :
ne lire que `jeu_dir` (et, s'ils existent, les intermédiaires et le cache, sinon `NOTE`) ; un check qui lève
compte comme `ECHEC` ; un fichier du jeu absent est un `ECHEC`. Ordre de construction : celui du tableau
ci-dessous (`population` après `params`, `territoires` et `validation`, dont il lit les sorties ; `macro` après
`population`, dont il lit `menages.json` ; `params_millesimes` après `macro`, dont il lit le `trimestre_depart` de
chaque paquet de validation).

| Constructeur | Écrit | Contrôles principaux |
| --- | --- | --- |
| `params` | `params.json` | schéma `parametre.schema.json`, tri, `nature` et `fichier` présents, champs réservés (`indexation`, champs d'étude, `serie`), `contraintes_tirage` (schéma `contraintes.schema.json`, `a` et `b` dans `P`), ni `usage` ni entrée venue de `millesimes/`, **à jour avec `params/`** |
| `territoires` | `territoires.json` | 14 territoires, ordre, codes COG et noms contre la couche IGN, à jour avec la nomenclature |
| `carte` | `carte.json` | longueurs, bornes, cohérence pays/territoire, chaque territoire et encart a des cases, cadres d'encart sans terre de la carte principale, contours de chaque région, taille ≤ 1,5 Mo |
| `validation` | `validation/donnees/*.json` (hors `data/jeu/`), 9 fichiers | voir « Données de validation » : en-tête de provenance, entrées du registre, valeurs de la cible égales à celles relevées dans le registre, sommes des tranches = totaux, cible et témoins dans les fourchettes gelées d'IR-REC, contrôles hors impôt du diagnostic (RFR par part, cases 2042, foyers imposés), à jour avec les intermédiaires, ≤ 80 ko par fichier |
| `ir_rec_sommet` | `validation/donnees/ir_rec_sommet.json` (hors `data/jeu/`) | voir « `ir_rec_sommet.json` » : provenances (a) à (d) complètes et sous Licence Ouverte 2.0, empreinte citée dans la note du registre (`ALERTE` sinon), série publiée identique au pré-enregistrement, masses en euros entiers, recoupées avec le pré-enregistrement et `decl2042_cases.json`, bloc `preenregistrement` cohérent (`ALERTE` s'il est en attente), à jour avec le cache, ≤ 80 ko |
| `population` | `menages.json` | voir « `menages.json` » : taille, contrat D15, colonnes de FIS-001 et colonne `segment`, cohérence de la fiche, graine 1, chaque marge d'IR-REC recalculée depuis le fichier dans sa tolérance gelée, segments (partition, recalcul, lisibilité, couverture par R1), chargement par le moteur, RFR et parts identiques à ceux du moteur |
| `macro` | `macro.json`, `validation/paquets/2012/macro.json`, `validation/paquets/2020/macro.json`, `validation/paquets/2012/population_ir.json` | voir « Entrées du cœur macro » : format, millésime égal à celui de `menages.json`, `trimestre_depart` égal au calendrier, invariants I2 à I7 sur les comptes de départ, dette sur PIB recalculée égale au ratio publié à 0,15 point, historique (≥ 8 trimestres) et scénario (≥ 52 trimestres) consécutifs, 10 branches dont les parts somment à 1, segments dans l'ordre de `menages.json`, entrées du registre, à jour avec les intermédiaires, ≤ 0,2 Mo par fichier ; données de J1-C1-3b : contenus en importations dans ]0, 1[ et importations induites = importations, parts de détention de somme 1, `rho_cal`, recettes et dépenses typées qui bouclent sur 4 × les totaux de départ, transferts internes versés = reçus, `null` toujours motivé par sa nature, tranches de salaire contiguës avec les bornes 1,0 / 1,3 / 1,6 / 2,0 / 2,5 / 3,5 Smic, parts de somme 1 et moyenne égale à la moyenne publiée |
| `params_millesimes` | `validation/paquets/<a>/params.json` (hors `data/jeu/`), un par dossier complet de `params/millesimes/` | voir « Paquets de validation par millésime » : `usage: validation`, entrées légales du millésime du dossier, entrées non légales identiques à `data/jeu/params.json` sauf le calendrier, dérivé de `trimestre_depart` ; à jour avec `params/` ; un dossier incomplet est noté (`NOTE`) et son paquet ne doit pas exister ; aucun `params.json` de paquet sans dossier |
| `b10` | `B10-biais-sommet-ir.json` | voir « `B10-biais-sommet-ir.json` » : à jour avec `validation/diagnostics/B10-biais-sommet-ir.json`, identifiants uniques, rapport = modèle / publié et dans sa bande, classe conforme aux seuils du § 3 (injouable permis en plus si le contrôle RDT de la tranche échoue), textes non vides, ≤ 0,1 Mo |
| `almanach` (dernier) | `sources.json` | licence, mention, millésime, entrée du registre, sha256 identiques au manifeste du cache, fichiers = fichiers utilisés, taille ≤ 0,1 Mo |

## Fichiers du jeu (`data/jeu/`, versionnés)

| Fichier | Constructeur | Taille (J0) | Budget | Lu par |
| --- | --- | --- | --- | --- |
| `menages.json` | `population` (code de `data-scientist`, `pipeline/population/`) | 604 ko (478 ko avant J1-B0, + 126 ko pour la colonne `segment`) | 1,5 Mo en JSON (plafond du check) ; 0,3 Mo en binaire au J1 (`53-pipeline.md`) | moteur, validation |
| `params.json` | `params` | 61 ko | 0,5 Mo (avec `rules/`, `events/`, `content/`) | moteur |
| `territoires.json` | `territoires` | 2 ko | 0,8 Mo | moteur, interface |
| `carte.json` | `carte` | 212 ko | 1,5 Mo | interface (`dev-carte`) seulement |
| `sources.json` | `almanach` | 34 ko (24 ko avant J1-C1-3b) | 0,1 Mo | interface (Almanach) |
| `macro.json` | `macro` | 106 ko (69 ko avant J1-C1-3b) ; paquet 2012 : 101 ko | 0,2 Mo (plafond du check) | moteur (à partir de J1-C1), interface (historique) |
| `B10-biais-sommet-ir.json` | `b10` | 40 ko | 0,1 Mo (plafond du check) | interface (biais affiché à côté des leviers du barème) |
| `evenements.json` (ADR 0003-A5, EV-D) | `evenements` | à mesurer | 0,3 Mo | moteur |

Le moteur ne lit que `menages.json`, `params.json` et `territoires.json` (ADR 0003, D11 et D15), reçus en
octets de l'hôte ; il n'ouvre aucun fichier. S'y ajoutent `macro.json` (A4b, point 15, J1-C1) et
`evenements.json` (A5, point 9, EV-M1), dans l'ordre fixé par A5 : `menages`, `params`, `territoires`, `macro`,
`evenements`.

### `menages.json` (`format: "france2027.menages"`)

Population synthétique du jeu : 5 000 foyers fiscaux **résidents**, un foyer par ménage (ADR 0002 D5),
revenus 2024, hauts revenus sur-représentés avec des poids (ADR 0002 D4), calés sur les six marges gelées
d'IR-REC. Code et méthode : `pipeline/population/` (`data-scientist`, J0-T9), décrits dans
`pipeline/population/README.md` ; écarts aux marges : `pipeline/population/rapport_calage.md` (régénéré à
chaque construction, ne pas éditer). Construit par le constructeur `population` (`make data`). Contrat de
l'ADR 0003 D15 : stockage **en colonnes** (un tableau par variable, de même longueur dans une table).

**Version de référence** : graine 1, 603 876 octets, sha256
`9c8ee73a8e33f2ce3c535318dc1d008799f8702ac07fbc7566bc4314a42f17cb` (2026-12-14, J1-B0 : ajout de la colonne
`segment`, seul changement). Sans cette colonne (dernière ligne de `colonnes_foyers` et tableau `foyers.segment`
retirés, puis `population.octets`), le fichier redonne au bit près la version précédente : 478 348 octets, sha256
`20f1a9d7455c39b11a00ad7200212fbbc4f2db3c48b3ff47eead4668b7c8e22c` (population corrigée après le premier verdict
d'IR-REC : complément de RFR de l'annexe FIS-001, salaires imposables seuls, commit 61cb573). Poids, colonnes de
FIS-001, RFR, parts et impôt sont donc inchangés ; l'empreinte des données du moteur change, car elle couvre
toutes les colonnes de foyers (ADR 0003, D11).

| Clé | Type | Contenu |
| --- | --- | --- |
| `format`, `version_format` | texte, entier | `"france2027.menages"`, `1` |
| `millesime` | entier | `2024` : année des revenus (celle des marges et de la cible d'IR-REC) |
| `graine_population` | entier | `1` : seule population versionnée (ADR 0002 D9) |
| `methode` | texte | renvoi vers le README, le rapport de calage et cette section |
| `menages.id` | u32[] | `1` à `n`, strictement croissant |
| `menages.territoire` | texte[] | `id` de `territoires.json` (14 territoires, NUTS 2024) |
| `menages.poids` | f64[] > 0 | foyers représentés ; arrondis au centième, au moins 0,01 ; somme = foyers résidents d'IRCOM (41 337 236 à l'arrondi près) |
| `colonnes_foyers` | liste | les 13 colonnes de FIS-001 ci-dessous puis `segment`, dans cet ordre : `{nom, type, valeurs?}`, `type` parmi `entier`, `euros_entiers`, `booleen`, `code` (liste fermée `valeurs`) ; identique à `population.COLONNES` (= `COLONNES_FIS001` + `COLONNE_SEGMENT`) |
| `foyers.id` | u32[] | égal à `menages.id` au J0 |
| `foyers.menage` | u32[] | indice (base 0) dans `menages` : `0` à `n − 1` au J0 |
| `foyers.<colonne>` | selon `colonnes_foyers` | voir le tableau suivant |

Colonnes de foyers (entrées de FIS-001, `docs/mecanismes/FIS-001.md`, section « Entrées », fiche validée),
dans l'ordre du fichier. Montants : euros courants **entiers**, annuels, revenus 2024.

| Colonne | Type | Unité, valeurs, contrainte contrôlée |
| --- | --- | --- |
| `situation_familiale` | `code` | `celibataire`, `marie_pacse`, `divorce_separe`, `veuf` |
| `nb_enfants_charge` | `entier` | enfants à charge (cases F et J), 0 à 12 |
| `parent_isole` | `booleen` | case T ; vrai seulement si `celibataire` ou `divorce_separe` et au moins un enfant |
| `ancien_parent_isole` | `booleen` | case L ; vrai seulement hors `marie_pacse` et sans enfant ; jamais vrai avec `parent_isole` |
| `nb_declarants_65_ans_ou_plus` | `entier` | 0 à 2 si `marie_pacse`, 0 à 1 sinon |
| `salaires_declarant1_euros` | `euros_entiers` | ≥ 0, **salaires imposables seuls** (case 1AJ et assimilées), avant déduction de 10 % ; sans les salaires exonérés S1, S2, S4, S5 de l'annexe FIS-001-rfr.md, qui sont dans `complement_rfr_euros` |
| `salaires_declarant2_euros` | `euros_entiers` | ≥ 0 ; 0 hors `marie_pacse` ; salaires imposables seuls (case 1BJ et assimilées) |
| `pensions_declarant1_euros` | `euros_entiers` | ≥ 0, avant abattement de 10 % (case 1AS) |
| `pensions_declarant2_euros` | `euros_entiers` | ≥ 0 ; 0 hors `marie_pacse` (case 1BS) |
| `autres_revenus_nets_euros` | `euros_entiers` | signe quelconque : résidu qui ramène le RFR recalculé à sa cible de tirage |
| `charges_deductibles_euros` | `euros_entiers` | ≥ 0 ; **0 pour tous les foyers au J0** (charges nettées dans les autres revenus, biais documenté) |
| `complement_rfr_euros` | `euros_entiers` | ≥ 0 : tous les éléments du RFR hors revenu imposé au barème `R` (CGI art. 1417 IV), soit les 31 groupes S1 à E1 de `docs/mecanismes/annexes/FIS-001-rfr.md` (§ 2 : revenus exonérés, revenus à taux proportionnel ou libératoire, abattements et charges réintégrés) ; RFR = R + complément |
| `zone_outre_mer` | `code` | `metropole`, `guadeloupe_martinique_reunion`, `guyane_mayotte` ; ≠ `metropole` si et seulement si le territoire a `outre_mer: true` |

Colonne hors FIS-001 (J1-B0, `data-scientist`), dernière du fichier :

| Colonne | Type | Unité, valeurs, contrainte contrôlée |
| --- | --- | --- |
| `segment` | `code` | 30 identifiants, dans l'ordre de `pipeline/population/segments.yaml` (`outremer_salaries` … `autres_revenus_d10`) ; noms affichables, règles d'appartenance, fusions et champ `couvert_r1` dans ce fichier. **Dérivée** des colonnes ci-dessus, du territoire et du dixième national de RFR par part aux bornes publiées (PAR_003, celles de la marge 6 ; RFR et parts de FIS-001) : aucun tirage, aucun poids. Chaque foyer est dans un et un seul segment. Fixée à la construction : ne suit pas les réformes jouées. Lue par le futur bloc opinion (rejet prévu par segment, design § 6.1) et l'interface (« Gagnants et perdants » par segment) ; FIS-001 ne la lit pas |

* **Ordre** : ménages triés par territoire (ordre de `territoires.json`), puis RFR recalculé croissant, puis
  rang de tirage ; `id` attribués dans cet ordre. Foyers dans l'ordre des ménages. Le moteur refuse un
  fichier non trié par `id` ou par `(menage, id)`.
* **Borne des montants** : le moteur refuse (`DonneesInvalides`) toute colonne `euros_entiers` d'un foyer
  au-delà de 2^49 € en valeur absolue (borne technique de FIS-001, ADR 0003-A3).
* **Aucun `null`** : toutes les colonnes sont des entrées de FIS-001, sauf `segment` (dérivée) ; aucune n'est imputée au sens du
  pipeline, mais les colonnes sans marge publiée (situation, enfants, âge, partage entre déclarants,
  complément de RFR) suivent la structure a priori de `pipeline/population/structure_a_priori.yaml`,
  relevés de la déclaration n° 2042 (`dgfip-ir-declarations-2042-nat`, via `decl2042_cases.json`) et
  hypothèses marquées `estime` avec leur méthode. Ce sont des foyers **synthétiques**, aucun n'est un foyer réel.
* **Sérialisation** (`population.octets`) : en-tête, une ligne par colonne, UTF-8, saut de ligne final ;
  octets identiques d'une exécution à l'autre et quel que soit le nombre de fils BLAS.
* **Provenance** : n'entrent que des fichiers versionnés, sans cache ni réseau :
  `validation/donnees/ircom_regions.json`, `ircom_national.json`, `par003_parts_dixiemes.json` (copies hors
  ligne d'IRCOM 2025 et de PAR_003, marges), `decl2042_cases.json` (montants du complément de RFR, multipliés
  par les coefficients de l'annexe FIS-001-rfr.md, et salaires exonérés S1, S2, S4, S5) et
  `par003_rfr_dixiemes.json` (contrôles hors impôt seulement : RFR par part des dixièmes, parts du dernier
  centième et du dernier millième), tous décrits dans la section « Données de validation » ;
  `validation/episodes/IR-REC.yaml` (marges et tolérances gelées), `data/jeu/params.json` (paramètres de
  FIS-001), `data/jeu/territoires.json` et `structure_a_priori.yaml`. Les sources primaires sont celles de
  `sources.json` (IRCOM, PAR_003, déclarations n° 2042). L'impôt n'entre dans aucune marge (ADR 0002 D3).
* **Marge 4 (salaires par territoire)** : les salaires d'IRCOM sont comparés aux salaires imposables du
  fichier **plus** les salaires exonérés déclarés S1, S2, S4, S5 (heures supplémentaires, prime de partage,
  salaires étrangers, impatriés), qui ne sont pas une colonne de FIS-001 (annexe FIS-001-rfr.md, note a et
  règle 2 du § 7).
* **Reproductibilité** : `make data` reconstruit le fichier à l'identique (vérifié : deux `make data`
  successifs laissent `data/jeu/` inchangé). Il change si l'une des entrées ci-dessus change (en
  particulier un paramètre de FIS-001 dans `params/` : RFR et parts sont recalculés) ; le test
  `tests/pipeline/test_population.py::test_fichier_versionne_reproduit` échoue alors tant que le fichier
  n'est pas reconstruit et revu.

Contrôles (`population.check`, lancé par `make data-check`) :

| Contrôle | Niveau en cas d'écart |
| --- | --- |
| Taille ≤ 1 500 000 octets | `ECHEC` |
| En-tête, longueurs des tables, `id` strictement croissants, un foyer par ménage, poids > 0, territoires connus | `ECHEC` |
| `colonnes_foyers` identique à FIS-001 puis `segment` ; chaque colonne présente, sans `null`, du bon type, codes dans la liste | `ECHEC` |
| Contraintes de cohérence de FIS-001 (cases T et L, déclarant 2 hors couple, bornes, montants ≥ 0, zone outre-mer) | `ECHEC` |
| `graine_population` = 1 | `ECHEC` |
| Fichier identique octet pour octet à la reconstruction de la graine 1 (`construire(1, e).octets()`) | `ECHEC` (la marge 4 n'est alors pas vérifiée) |
| Écart de chaque marge d'IR-REC (1 à 6), **recalculé depuis le fichier**, dans sa tolérance gelée (1 %, 1 %, 5 %, 2 %, 2 %, 2 %) ; marge 4 avec les salaires exonérés S1, S2, S4, S5 repris de la reconstruction de la graine 1 | `ECHEC` |
| `segments.yaml` est une partition du domaine des variables dérivées (vérification exhaustive) | `ECHEC` |
| Colonne `segment` identique à la règle de `segments.yaml` recalculée depuis le fichier | `ECHEC` |
| Chaque segment lisible à la graine 1 (au moins 50 foyers synthétiques, effectif de Kish d'au moins 40) ; les graines 1 à 30 sont rapportées dans `pipeline/population/rapport_segments.md` | `ECHEC` |
| Champ `couvert_r1` de chaque segment égal à la règle D2 de la revue de neutralité (critère de revenu au dernier dixième, ou plus de la moitié des foyers en poids dans ce dixième), graine 1 | `ECHEC` |
| Chargement par le moteur (`france2027_moteur.Partie`) | `ECHEC` ; `NOTE` si le module n'est pas construit (`make py`) |
| Revenu imposable, RFR et parts de `fiscal.py` identiques aux sorties de FIS-001 du moteur | `ECHEC` ; `NOTE` si le moteur ne les publie pas |

**API Python pour la validation** (ensemble de graines d'IR-REC ; aucune autre graine n'est écrite sur disque) :

```python
from pipeline import population

e = population.Entrees.charger()          # fichiers versionnés ci-dessus, à charger une fois
for g in range(1, 31):
    r = population.construire(g, e)       # déterministe pour (g, entrées) ; environ 0,5 s
    octets = r.octets()                   # contenu de menages.json pour la graine g, à passer au moteur
    exo = r.salaires_exoneres             # S1 + S2 + S4 + S5 déclarés par foyer, ordre du fichier (marge 4)
    postes = r.postes_complement          # {poste: [euros par foyer]}, ordre du fichier (contrôle du sommet)
    # r.document : dict ; r.rapport : écarts aux marges, poids, effectif de Kish, contrôles hors impôt,
    # r.rapport["sommet"] : S mesuré selon IR-REC-sommet.md § 5 (controles.Sommet)
```

`r.postes_complement` (passe J1-T0.3, IR-REC-sommet.md § 10) : montant en euros de chacun des neuf postes du
complément de RFR (`structure_a_priori.yaml`, `complement_rfr.postes`, dans cet ordre), par foyer et dans
l'ordre des foyers de `menages.json`. Ce ne sont pas des colonnes de FIS-001 ni du fichier : comme
`salaires_exoneres`, ils sortent de `construire`. Pour chaque foyer, la somme des postes égale
`complement_rfr_euros`. La part α_p des cases 2DC, 2TR, 3VG et 3UA dans chaque poste est
`Poste.alpha` (`e.postes`) : 0,872083 pour `capitaux_et_plus_values`, 0 pour les autres. La mesure de S
(`controles.part_sommet`) et l'ensemble des 30 graines avec verdict (`population.ensemble`) sont décrits
dans `pipeline/population/README.md`.

`population.segments.depuis_document(doc, territoires, legislation, bornes)` renvoie le segment et le dixième de
chaque foyer d'un document (même règle que la construction ; `bornes` = `e.marges.bornes_parts`).
`population.verifier_document(doc, territoires)` renvoie la liste des erreurs de contrat (vide si conforme) ;
`population.ecarts_document(doc, e, salaires_exoneres=None)` l'écart relatif maximal par marge, recalculé
depuis le fichier ; **sans le troisième argument, la marge 4 n'est pas recalculée** (absente du résultat) :
passer `r.salaires_exoneres` de la même graine. `construire(1, e).octets()` égale les octets de
`data/jeu/menages.json`.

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
* Champs facultatifs de l'ADR 0003-A4b (points 22 et 23), au schéma depuis J1-C1-3b ; la construction et le check
  refusent un champ porté par un paramètre qui n'y a pas droit :
  * `indexation` : `prix`, `smic` ou `aucune` (défaut si absent), paramètres `legal` seulement ; `smic` est refusé
    jusqu'à la fiche du SMIC (J1-C3) ;
  * `question_etude` : identifiant `^[a-z][a-z0-9_]{2,63}$` (ADR 0003-A6, point 2), paramètres de `P` seulement
    (`monde`, distribution non fixe) ; une question est l'ensemble des paramètres qui portent le même identifiant ;
  * `exclusion_etude` (A6, point 2) : raison de l'exclusion, au moins 20 caractères, reprise dans le tableau de
    JEU-001 ; paramètres de `P` seulement ; exclut `question_etude` ;
  * `localisation_c2` : liste non vide, sans doublon, de variables publiées du point 13
    (`pib.croissance_trimestrielle`, `chomage.taux`, `prix.inflation`, `apu.solde_part_pib`, `apu.dette_part_pib`,
    `taux.prime_de_risque` ; `pib.croissance_annuelle`, dérivée de publication, est hors de `V_C2`), paramètres de
    `P` seulement.

  Contrôle 1 (`make check`, `tools/registres.py`) : tout paramètre de `P` lu par un mécanisme implémenté (cité
  dans `parametres:` d'une fiche `implementee` ou `validee-donnees`) porte **exactement un** champ parmi
  `question_etude` et `exclusion_etude` ; les autres peuvent les porter à l'avance. Filtre 2 (constructeur
  `params`, vérifié par `make data-check`) : `question_etude` et `localisation_c2` ne sont recopiés que pour les
  paramètres lus par un mécanisme implémenté ; `exclusion_etude` n'est **jamais** recopié.
* Unités du CO2 (ADR 0003-A6, point 3), en fin de l'énumération du schéma : `tonnes_co2` (masse de dioxyde de
  carbone émise par la combustion d'énergies fossiles, flux sur la période du champ qui la porte ; aucune valeur
  légale) et `euros_par_tonne_co2` (euros courants par tonne, pas légal 0,01 €/t, valeur légale ≥ 0). Le moteur
  actuel refuse une unité inconnue au chargement : aucun paramètre ne les porte avant la PR de C1-4, qui décommente
  `fiscal.energie.carbone.taux` (`euros_par_tonne_co2`, `legal`, `indexation: aucune`) avec les variantes de
  `Unite` et `Valeur`. Les émissions de `macro.json` seront en `tonnes_co2` par trimestre, déclarées dans
  `unites`.
* Champ facultatif `serie` (ADR 0005-A1, point 2), paramètres `legal` seulement : modèle d'identifiant d'une série
  de longueur variable, qui contient une fois `<k>` (motif `^[a-z0-9_.]*<k>[a-z0-9_.]*$`), par exemple
  `fiscal.ir.bareme.tranche_<k>.taux`. L'`id` est le modèle où `<k>` vaut un entier `k ≥ 1` sans zéro en tête. La
  **famille** est la partie du modèle avant `<k>`. Contrôles de `tools/registres.py` (`make check`), pour
  `params/registre/` et chaque `params/millesimes/<a>/` : série contiguë de 1 à `n` ; même longueur pour les séries
  d'une famille ; un identifiant qui correspond au modèle d'une série déclarée porte `serie`. Non lu par le moteur,
  non haché ; une série se lit par `TableParametres::serie_indexee`, jamais avec un nombre d'éléments écrit dans le
  code.
* Le paquet du jeu ne porte jamais `usage` ni d'entrée dont le `fichier` commence par `millesimes/` (check).
* Clé racine **`contraintes_tirage`** (ADR 0003-A6, point 1), après `parametres` : `params/ecoles/contraintes.yaml`
  (schéma `schemas/contraintes.schema.json`) réduit à `{id, a, relation, b}`, trié par `id` ; liste vide si le
  fichier n'existe pas. `relation` vaut `superieur_ou_egal` (`θ_a ≥ θ_b`), seule relation au J1. Elle décrit, avec
  les corrélations, la loi jointe de `P` : le tirage du monde caché et celui des membres rejettent un vecteur qui
  viole une contrainte (au plus 64 essais, puis les centrales). Le YAML porte aussi `fiche`, `statut`, `sources` et
  `note` (effet mesuré sur les moyennes, pour `neutralite`), non recopiés. Contrôles de `make check`
  (`tools/registres.py`, `controler_contraintes`) : identifiants uniques, `a ≠ b`, `a` et `b` dans `P` (nature
  `monde`, distribution non fixe) et de même unité, **centrales** conformes, probabilité d'acceptation de toutes
  les contraintes ≥ 0,5 sous les lois marginales et `C = I` (quadrature de Simpson exacte sur les lois
  triangulaires et uniformes ; TRA-001 R1 : 0,983), fiche existante qui liste `a` et `b`, sources au registre. Le
  moteur lit la clé à partir de C1-4 ; avant, il l'ignore et ne la hache pas.
* Clé racine **`textes_prepares`** (ADR 0003-A7, point 7), après `contraintes_tirage` : les textes de
  `content/textes_prepares/*.yaml` dont le paramètre et l'écart sont fixés, réduits à
  `{id, cle_ordre, parametre, delta}` (schéma `schemas/textes_prepares.schema.json`), triés par `id`. `parametre`
  est un paramètre légal du paquet ; `delta` (> 0, dans l'unité du paramètre, sourcé dans le YAML) est l'écart dont
  l'effet mécanique au départ égale l'enveloppe `E`. Le moteur forme les lots « en vigueur ± delta », ramenés au
  pas, et les range par la règle de parité sur `cle_ordre`. **Liste vide** tant que la paire de juillet 2027
  attend `E` et ses paramètres (TRA-001, MAC-001 ; `parametres: a_fixer_par_la_fiche`) ; le schéma du YAML lui-même
  sera fixé alors avec `game-designer-systemes`.

### Paquets de validation par millésime (`validation/paquets/<a>/`, ADR 0005 et amendement A1)

Un paquet de validation est complet et d'un seul millésime (D8). Il vit hors de `data/jeu/` et n'est lu que par
les évaluateurs de `validation/` (`Partie.pour_evaluation`).

| Paquet | `params.json` | `macro.json` | Population | Autres fichiers |
| --- | --- | --- | --- | --- |
| `2020` (IR-2020) | `params/millesimes/2020/`, quand le dossier est complet | départ janvier 2021, `trimestre_depart` 2020T4, millésime 2020 | construite en mémoire pour chaque graine (`validation/donnees/2020`) | `territoires.json`, `evenements.json` de `data/jeu/` |
| `2012` (CICE) | `params/millesimes/2012/`, y compris la législation de l'IR de 2012 (barème à 6 tranches) | départ janvier 2013, `trimestre_depart` 2012T4, millésime 2012 | population de 2020 ramenée aux revenus de 2012 (`population_ir.json`), millésime 2012 | idem |

**`params/millesimes/<a>/*.yaml`** : mêmes identifiants que `params/registre/` ; unicité par paquet. Règles de
`tools/registres.py` (`make check`) : (1) schéma, règles des paramètres légaux, `nature: legal` seulement,
`millesime` égal à `<a>` ; (2) aucun doublon dans le dossier ; (3) identifiants légaux **hors séries** et
**modèles** de séries égaux à ceux du registre, longueur d'une famille libre (`n ≥ 1`) ; (4) sources présentes au
registre (vérifiées, avec page, pour le statut `source`). Un identifiant en plus est toujours refusé ; un
identifiant manquant est refusé dès que `validation/paquets/<a>/params.json` existe, et seulement signalé
(`AVERTISSEMENT`) tant que le dossier est en préparation. Un instrument absent une année porte sa valeur neutre
(0), jamais un identifiant absent.

**`validation/paquets/<a>/params.json`** (constructeur `params_millesimes`) : la liste de `data/jeu/params.json`
dont **toutes** les entrées `legal` sont remplacées par celles du dossier (`fichier` : `millesimes/<a>/<nom>.yaml`) ;
entrées `monde` et `jeu` reprises telles quelles, sauf `jeu.calendrier.depart_annee` et
`jeu.calendrier.depart_mois`, **dérivés** de `trimestre_depart` du `macro.json` du paquet (le mois qui suit ce
trimestre : 2012T4 donne janvier 2013) ; mêmes clés racines, plus `"usage": "validation"` après `version_format` ;
tri par `id`, même sérialisation. Le constructeur refuse un dossier incomplet. Contrôle : `tests/tools/test_millesime_paquet.py`
(millésime de `macro.json`, de `population_ir.json` et des entrées légales ; calendrier dérivé ; `usage`).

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

### `B10-biais-sommet-ir.json` (`format: "france2027.b10_biais_sommet_ir"`)

Écarts du sommet de l'IR entre le modèle et les données publiées, que l'interface affiche à côté des leviers du
barème (pré-enregistrement `validation/preenregistrement/B10-sommet-ir.md`, § 2 et 3). Extraction, sans calcul ni
arrondi, de `validation/diagnostics/B10-biais-sommet-ir.json` (écrit par `validation/b10.py`) ; le moteur ne le lit
pas, il n'entre pas dans l'empreinte du paquet.

```json
{"format": "france2027.b10_biais_sommet_ir", "version_format": 1, "titre": "…", "regles": "…",
 "seuils": {"negligeable": [0.95, 1.05], "affiche": [0.8, 1.25]}, "nombre_graines": 30,
 "origine": {"fichier": "validation/diagnostics/B10-biais-sommet-ir.json", "sha256": "…"},
 "affichage": [{"id": "tranche_1.foyers", "niveau": "tranche", "groupe": "tranche_1", "grandeur": "foyers",
                "unite": "foyers", "modele": 0.0, "publie": 0.0, "rapport": 1.04, "bande": [1.03, 1.06],
                "classe": "negligeable", "texte": "…"}],
 "controles_rendement": {"RDT-IR-T5": {"id": "RDT-IR-T5", "groupe": "tranche_5", "statut": "evaluable",
                         "fourchette_2024": [99.0, 189.0], "mediane_plus": 0.0,
                         "mediane_moins_valeur_absolue": 0.0, "verdict": "échec"}}}
```

* `affichage` : toutes les entrées du diagnostic, dans son ordre (tranches, dixièmes, territoires, total).
  `rapport` est la médiane sur les graines de modèle / publié ; `bande` va du 10e au 90e centile ; `classe` vaut
  `negligeable`, `affiche` ou `injouable` (§ 3) ; `texte` est le fragment affiché, le même dans les deux sens.
* `seuils` : ceux de `validation/b10.py` (hypothèses de jeu soumises à la neutralité).
* `controles_rendement` : résumé des contrôles RDT-IR-* (rendement d'un point du barème). Le check signale par une
  `NOTE` un contrôle en échec dont la tranche n'est pas classée `injouable` (au J1 : RDT-IR-T2, statut
  `ordre_de_grandeur`, hors de la règle du § 3, qui ne retient que RDT-IR-T5).
* À reconstruire (`python -m pipeline b10`) après chaque nouveau diagnostic : le check échoue sinon.

### `sources.json` (`format: "france2027.sources"`)

```json
{"format": "france2027.sources", "version_format": 1, "sources": [
  {"id": "dgfip_ircom", "titre": "…", "editeur": "…", "page": "https://…", "licence": "…", "mention": "…",
   "registre": "dgfip-ircom-2025-revenus-2024", "millesime": "IRCOM 2025, revenus 2024", "description": "…",
   "utilise_pour": ["…"], "fichiers": [{"chemin": "…", "url": "https://…", "sha256": "…", "octets": 18181698,
   "recupere_le": "2026-12-13T…+00:00", "empreinte_contenu": "(services web seulement)",
   "registre": "(source à plusieurs classeurs seulement)"}]}]}
```

Seuls les fichiers réellement lus par `process()` sont cités. `mention` est le texte à afficher dans l'écran
Almanach (Licence Ouverte : concédant et date ; aucun logo). `registre` renvoie à `sources/registre.yaml` ;
un fichier peut porter sa propre entrée `registre` quand la source réunit plusieurs classeurs (`dgfip_ir_stats`).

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

Colonnes de tranche. Fichier `national/national.xls` (onglet `nat`) : 7 tranches jusqu'à 100 000 € (rangs 0 à 6),
la ligne `sous_total` (rang 7), puis 18 tranches au-delà (rangs 8 à 25)
(100 001 à 200 000 … plus de 9 000 000), soit **25 lignes `tranche`** qui partitionnent le total ; les lignes
`total` (rang 26, 41 635 259 foyers) et `dont_non_residents` (rang 27, DINR, incluse dans le total). Secret statistique : quelques cellules `nb_foyers_imposes` et `rfr_foyers_imposes_euros` des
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

### `dgfip_ir_stats` (tableaux statistiques de l'IR, revenus 2024, 6e émission)

Seuls les onglets du millésime 2024 sont lus. Les valeurs restent **dans l'unité publiée** (milliers d'euros,
milliers ou millions de foyers) et **à la précision du fichier** (la cible d'IR-REC en dépend) ; la mention
d'unité de chaque onglet (« (nombres en … - … milliers d'euros) ») est lue et contrôlée. « . » et « n.s » (non
significatif) deviennent `null`. Contrôles de `process()` : dixièmes 1 à 10 présents, bornes contiguës, titre
de l'onglet régional conforme à la région attendue, cinq taux marginaux 0 / 11 / 30 / 41 / 45 %, somme des
tranches de taux marginal = TOTAL.

Colonnes communes `zone` (`FR` pour le tableau national, sinon territoire du jeu), `registre` (entrée du
registre du classeur), `onglet` (`a2024` national, `2024` régionaux).

#### `dgfip_ir_stats/par003` (167 lignes = 13 au national + 14 tableaux régionaux × 11)

| Colonne | Type | Unité | Libellé source | Description |
| --- | --- | --- | --- | --- |
| `ligne` | texte | | 1re colonne | `1` à `10`, `dernier_centieme`, `dernier_millieme` (national seulement), `ensemble` (« Moyenne pour l'ensemble ») |
| `dixieme` | entier | | Numéro du dixième | 1 à 10 ; `null` hors dixièmes |
| `borne_inferieure_keuros`, `borne_superieure_keuros` | réel | k€ de RFR par part | Borne inférieure / supérieure du dixième de RFR par part | `null` pour le dixième 1 (inférieure), le dixième 10 (supérieure) et l'ensemble |
| `parts_moyen` | réel | parts | Nombre de parts moyen | |
| `rfr_moyen_par_part_keuros` | réel | k€ par part | RFR moyen par part | |
| `impot_bareme_moyen_par_part_keuros` | réel | k€ par part | Impôt au barème moyen par part | grandeur de la cible d'IR-REC (droits simples) |
| `impot_forfaitaire_moyen_par_part_keuros` | réel | k€ par part | Impôt forfaitaire et impositions additionnelles moyens par part | |
| `cehr_moyen_par_part_keuros` | réel | k€ par part | CEHR moyenne par part | |
| `rici_moyen_par_part_keuros` | réel | k€ par part | RICI (hors PFU) moyen par part | |
| `ir_net_moyen_par_part_keuros` | réel | k€ par part | IR net moyen par part | |

#### `dgfip_ir_stats/par003_effectifs` (15 lignes)

| Colonne | Type | Description |
| --- | --- | --- |
| `libelle` | texte | « Nombre de foyers » (national) ou « Nombre de redevables » (régionaux), foyers imposés ou non |
| `valeur` | réel | effectif publié, dans l'unité `unite` |
| `unite` | texte | `millions` (national, 41,64) ou `milliers` (régionaux, pleine précision) |

#### `dgfip_ir_stats/taux_marginal` (6 lignes)

| Colonne | Type | Unité | Description |
| --- | --- | --- | --- |
| `rang` | entier | | 0 à 4 (tranches), 5 (TOTAL) |
| `quotient_libelle` | texte | | libellé exact (« Inférieur ou égal à 11 497 € »…) |
| `niveau` | texte | | `tranche` ou `total` |
| `tranche_marginale` | entier | | 1 à 5, comme la sortie `tranche_marginale` de FIS-001 ; `null` pour le total |
| `taux_marginal` | réel | fraction | tel que stocké dans le fichier (`0.30000000000000004` pour 30 %) ; `null` pour le total |
| `nb_foyers_milliers` | réel | milliers de foyers | foyers au barème (les 209 000 foyers au taux minimum, non-résidents, sont exclus par la DGFiP) |
| `impot_net_millions_euros` | réel | M€ | impôt net de rôle après crédits d'impôt (note 3) : **pas** des droits simples |

### `dgfip_ir_2042` (déclarations n° 2042 nationales, revenus 2024)

Agrégats nationaux publiés (non-résidents compris, déduit par le registre de l'égalité 0AM + 0AO + 0AC + 0AD
+ 0AV = total d'IRCOM, 41 635 259 foyers). Contrôles de `process()` : sha256 = registre, 1 213 cases toutes
de l'année 2024, codes uniques, `nombre` et `montant` entiers (pas d'arrondi silencieux), situations = total
IRCOM, somme des 11 cases du complément de RFR du J0 = 94 955 813 546 € (valeur relevée au registre).

#### `dgfip_ir_2042/cases` (1 213 lignes, triées par case)

| Colonne | Type | Unité | Libellé source | Description |
| --- | --- | --- | --- | --- |
| `case` | texte | | `nom` | code de la case (`1AJ`, `0XX`…), en majuscules |
| `libelle` | texte | | `libelle` | libellé publié, espaces réduits |
| `nombre` | entier | déclarations | `nombre` | déclarations où la case est renseignée ; `null` si absent |
| `montant` | entier | euros | `montant` | montant déclaré ; pour les cases d'effectifs (enfants 0CF, 0DJ…) un nombre de personnes, pour une case à cocher (2OP) le nombre de cases cochées, selon le libellé ; `null` si absent, jamais zéro |

### `insee_bdm` (BDM de l'Insee, comptes nationaux trimestriels base 2020, dette, emploi, chômage, prix)

Sélection des séries par leurs attributs (`pipeline/build/macro.py`, `Bdm.une`) : une sélection qui ne trouve pas
exactement une série non arrêtée lève une erreur. Les idbanks utilisés sont cités dans les `sources` de
`macro.json`.

#### `insee_bdm/series` (2 298 lignes)

Les séries arrêtées de `emploi_regional.xml` (196 séries départementales le 2026-12-15) sont écartées dès
l'intermédiaire, avec leurs observations (J1-C1-3c) ; ailleurs, `arretee` reste une colonne et le constructeur filtre.

| Colonne | Type | Unité | Libellé source | Description |
| --- | --- | --- | --- | --- |
| `idbank` | texte |  | IDBANK | Identifiant Insee de la série (10 chiffres). |
| `fichier` | texte |  |  | Fichier du cache (data/cache/insee_bdm/) qui contient la série. |
| `flux` | texte |  | (flux SDMX) | Flux de la BDM, ou SERIES_BDM pour une requête par idbank. |
| `titre` | texte |  | TITLE_FR | Libellé Insee de la série. |
| `frequence` | texte |  | FREQ | T (trimestrielle), A (annuelle) ou M (mensuelle). |
| `indicateur` | texte |  | INDICATEUR | Indicateur Insee (par exemple CNT-EQUILIBRE_PIB). |
| `operation` | texte |  | OPERATION | Opération de comptabilité nationale (SEC 2010), ou null. |
| `secteur` | texte |  | SECT-INST | Secteur institutionnel (S11…S2 ; S13111, S1313… pour la dette), ou null. |
| `compte` | texte |  | COMPTE | R (ressource reçue), E (emploi versé), SO (solde), ou null. |
| `valorisation` | texte |  | VALORISATION | V (prix courants), L (volume chaîné), SO, ou null. |
| `produit` | texte |  | CNA_PRODUIT | Branche ou agrégat de branches (A17-…, D-CNT…), ou null. |
| `naf` | texte |  | NAF2 | Branche de l'emploi salarié régional (A17-…, A5-…), ou null. |
| `instrument` | texte |  | DETTE_MAASTRICHT_INTRUMENTS | Instrument de dette (F, F3…), ou null. |
| `nature` | texte |  | NATURE | VALEUR_ABSOLUE, TAUX, INDICE… |
| `correction` | texte |  | CORRECTION | CVS, CVS-CJO ou BRUT. |
| `unite` | texte |  | UNIT_MEASURE | EUROS, INDIVIDUS, POURCENT… |
| `puissance` | texte |  | UNIT_MULT | Puissance de 10 de l'unité (6 = millions). |
| `zone` | texte |  | REF_AREA | FE (France), FR-D976 (France hors Mayotte), R11… (région), D971… |
| `arretee` | booleen |  | SERIE_ARRETEE | Série arrêtée (plus mise à jour). |
| `derniere_maj` | texte |  | LAST_UPDATE | Date de dernière mise à jour de la série par l'Insee. |

#### `insee_bdm/observations` (152 026 lignes)

| Colonne | Type | Unité | Libellé source | Description |
| --- | --- | --- | --- | --- |
| `idbank` | texte |  | IDBANK | Série. |
| `periode` | texte |  | TIME_PERIOD | Période : AAAA-Qn, AAAA-MM ou AAAA. |
| `valeur` | reel | unité et puissance de la série | OBS_VALUE | Valeur publiée, à pleine précision ; null si absente (jamais zéro). |

### `insee_comptes` (comptes de patrimoine, projection de population active, Budget de famille)

#### `insee_comptes/patrimoine` (72 lignes : fins 2012 et 2025, 6 secteurs et S1, F actif, F passif, B90)

| Colonne | Type | Unité | Libellé source | Description |
| --- | --- | --- | --- | --- |
| `annee` | entier | année | Année | Fin d'année du compte de patrimoine. |
| `secteur` | texte |  | REF_SECTOR | Secteur institutionnel (S1, S11… S2). |
| `code` | texte |  | INSTR_ASSET | F (total des actifs ou des passifs financiers) ou B90. |
| `cote` | texte |  |  | actif (1re ligne F), passif (2e ligne F) ou solde (B90). |
| `libelle` | texte |  | Classe d'actifs passifs | Libellé Insee de la ligne. |
| `valeur_milliards` | reel | milliards d'euros | (cellule) | Encours en fin d'année ; null si la cellule est vide (jamais zéro). |

#### `insee_comptes/population_active` (96 lignes, 1975 à 2070)

| Colonne | Type | Unité | Libellé source | Description |
| --- | --- | --- | --- | --- |
| `annee` | entier | année | (1re colonne) | Année. |
| `observee_milliers` | reel | milliers | Population active observée | Moyenne annuelle ; null après 2021. |
| `projetee_milliers` | reel | milliers | Population active simulée | Projection 2022-2070, scénario central, moyenne annuelle. |

#### `insee_comptes/budget_famille` (671 lignes : postes × 11 (déciles 1 à 10 et ensemble))

| Colonne | Type | Unité | Libellé source | Description |
| --- | --- | --- | --- | --- |
| `poste` | texte |  | NOMENCLATURE2 | Poste Coicop (01 à 12, sous-postes à 3 chiffres, CTOTALE). |
| `decile` | texte |  | DECUC | Décile de niveau de vie (1 à 10) ou ensemble. |
| `coefficient` | reel | part | COEFF_BUDG | Coefficient budgétaire publié en %, divisé par 100. |

### `bce_irs` (taux longs harmonisés de la BCE)

#### `bce_irs/taux_longs` (430 lignes)

| Colonne | Type | Unité | Libellé source | Description |
| --- | --- | --- | --- | --- |
| `pays` | texte |  | REF_AREA | FR ou DE. |
| `mois` | texte |  | TIME_PERIOD | Mois (AAAA-MM). |
| `taux` | reel | part | OBS_VALUE | Taux publié en %, divisé par 100 ; null si absent. |

### Sources de validation (`SOURCES_VALIDATION`, hors de l'Almanach du jeu)

Trois sources inscrites dans `pipeline/sources/__init__.py` sous `SOURCES_VALIDATION` : `fetch`, `process` et
`python -m pipeline <source>` les connaissent (`BY_ID`), mais elles ne servent pas au jeu et `sources.json` ne les
cite pas. Le constructeur `validation_2020` lit leurs fichiers bruts dans le cache ; leurs intermédiaires ne
servent qu'au contrôle. Chaque fichier est figé par son sha256 (constante du module, égale à la note du registre
quand elle en cite une) : un fichier republié fait échouer `process()`.

#### `dgfip_ircom_2020/national` (28 lignes) et `dgfip_ircom_2020/regions` (135 lignes = 15 zones × 9)

IRCOM 2021, revenus 2020 (`dgfip-ircom-2021-revenus-2020`, archive de 16 913 774 octets, sha256
`e13e73e4…14849`). Mêmes colonnes que `dgfip_ircom/national` et `dgfip_ircom/regions` (`rang`, `tranche_libelle`,
`niveau`, bornes, mesures, `cellules_secretes` ; `zone_ircom`, `libelle_zone`, `cog_region`, `territoire`), lues
par les mêmes fonctions. Différence de mise en page : `national.xls` à la racine de l'archive, les tableaux
régionaux dans l'archive incluse `regional.zip`. Zone `ET` (b31.xls, non-résidents) : `territoire` et
`cog_region` null ; contrôlée égale à la ligne « Dont non-résidents (DRESG) » du national.

#### `dgfip_stat_ir/valeurs` (34 lignes)

Cellules lues dans les classeurs DGFiP Statistiques n° 7 (`dgfip-statistiques-07-ir-2020`), n° 41
(`dgfip-statistiques-41-ir-2024`) et n° 53 (`dgfip-statistiques-53-ir-2025`) : graphique 1 (colonne « Impôt au
barème » des n° 41 et 53 ; ligne 2020 du n° 7), tableau 2 (ligne « Total » des n° 41 et 53 ; déciles de 2020 du
n° 7), tableau 3 du n° 7 (total des crédits et réductions d'impôt).

| Colonne | Type | Unité | Libellé source | Description |
| --- | --- | --- | --- | --- |
| `publication` | entier | | | 7, 41 ou 53 |
| `registre` | texte | | | entrée de `sources/registre.yaml` du classeur |
| `fichier` | texte | | | classeur lu dans `data/cache/dgfip_stat_ir/` |
| `onglet` | texte | | (nom de l'onglet) | `Graphique 1`, `Tableau 2`, `Tableau 3` |
| `ligne` | texte | | (1re colonne utile) | année (`2025(**)`), décile, `Total`… tel que publié |
| `entete` | texte | | (en-tête) | en-tête publié, et sous-en-tête pour le tableau 2 |
| `valeur` | reel | voir `unite` | | valeur à pleine précision ; `null` pour « n.s. », jamais zéro |
| `unite` | texte | | | `Md€`, `Md€ (variation sur un an)`, `euros`, `% (sur un an)`, `euros de RFR par part`. Le tableau 2 des n° 41 et 53 dit « Montant (en Md€) » mais la cellule contient des euros : `unite` vaut `euros` (contrôlé : montant ≥ 10⁹) |

#### `dgfip_dvf/archives` (1 ligne par archive)

Demandes de valeurs foncières (`dgfip-dvf`). **Le fichier brut ne quitte jamais `data/cache/dgfip_dvf/`**
(ignoré par git) : il contient des données à caractère personnel (adresse, parcelle, prix de chaque mutation),
sous les conditions générales d'utilisation de la DGFiP (aucune réidentification, aucune indexation ; usage
limité à la transparence des marchés fonciers et immobiliers). L'intermédiaire ne décrit que l'archive, sans
aucune valeur par bien. Archive du second semestre 2021 (`valeursfoncieres-2021-s2.txt.zip`, mise à jour du jeu du
2026-10-12, 46 916 061 octets, sha256 `1ea3f6dde2502ce91597c9fa545e6d801b956faa081a59230ee4b5e8e1a6098d`, sha1
égal à la somme publiée par data.gouv.fr `96e904ce…c97c896`), téléchargée le 2026-12-14 parce que le jeu ne garde
que les cinq dernières années ; les CGU et la notice descriptive du jeu sont gardées à côté. Les agrégats de
TAUX-2022 (par zone et par mois, avec un effectif minimal par cellule) viendront en phase C.

| Colonne | Type | Unité | Libellé source | Description |
| --- | --- | --- | --- | --- |
| `fichier` | texte | | | archive dans `data/cache/dgfip_dvf/` |
| `membre` | texte | | | fichier texte de l'archive |
| `periode` | texte | | | `2021-S2` |
| `lignes` | entier | lignes | | lignes de données (une par lot ou bien d'une mutation) |
| `date_mutation_min` | texte | date ISO | `Date mutation` | plus ancienne date de mutation (contrôlée dans la période) |
| `date_mutation_max` | texte | date ISO | `Date mutation` | plus récente date de mutation |
| `colonnes` | texte | | (en-tête) | en-tête du fichier, champs séparés par une barre verticale |

### Colonnes disponibles pour les marges, la cible et les témoins (pour `econometre`, T7)

| Besoin | Table | Colonnes | Remarque |
| --- | --- | --- | --- |
| Foyers par tranche de RFR, national | `dgfip_ircom/national` | `nb_foyers`, `rfr_euros` par ligne `tranche` (25) | détail fin des hauts revenus, utile au sur-échantillonnage (ADR 0002 D4) |
| Foyers par tranche et par territoire | `dgfip_ircom/regions` | idem, 8 tranches × 13 régions + `DM` (FRY) | non-résidents (`ET`) hors territoires |
| Foyers imposés | `national`, `regions` | `nb_foyers_imposes`, `rfr_foyers_imposes_euros` | quelques cellules secrètes au national |
| Revenus d'activité et de remplacement | `national`, `regions` | `nb_foyers_salaires`, `salaires_euros`, `nb_foyers_pensions`, `pensions_euros` | montants bruts de la déduction de 10 % |
| Impôt | `national`, `regions` | `impot_net_euros` | à ne pas mettre dans les marges (ADR 0002 D3) ; impôt net de rôle, différent des droits simples |
| Ordre de grandeur du niveau de vie | `insee_filosofi/regions` | `niveau_vie_median_euros`, `d1_…`, `d9_…` | Filosofi 2023 ; millésime et concept différents de l'IRCOM 2024 |

## Données de validation (`validation/donnees/`, versionnées)

Copies hors ligne, produites par `python -m pipeline validation` (constructeur `pipeline/build/validation.py`)
à partir des intermédiaires `dgfip_ircom`, `dgfip_ir_stats` et `dgfip_ir_2042`, pour que `make valider` et la
construction de la population tournent en CI sans réseau ni cache. Seules les lignes et colonnes que demande
`validation/episodes/IR-REC.yaml`, ou son diagnostic (grandeurs de contrôle hors impôt des corrections C2 à C4,
`validation/diagnostics/IR-REC-2026-12-14.md`), sont copiées ; ce sont des tableaux publiés, aucune microdonnée.
Lecteurs : `validation/` (econometre) et la population synthétique (`data-scientist`, voir
`pipeline/population/README.md` ; son contrat sera reporté ici après sa livraison).

**Format** (JSON, UTF-8, lisible sans pyarrow) : un objet

| Clé | Contenu |
| --- | --- |
| `format`, `version_format` | `"france2027.validation.<nom du fichier sans .json>"`, `1` |
| `titre`, `episode`, `usage` | description ; `"IR-REC"` ; `cible`, `marges de calage`, `marge de calage`, `répartition informative …`, `témoins`, `contrôle de la structure a priori …` ou `diagnostic informatif …` |
| `provenance` | liste d'objets `{registre, url, sha256, octets, fichier, [membre], onglet}` : entrée de `sources/registre.yaml`, URL téléchargée, empreinte et taille du fichier source (manifeste du cache), membre d'archive et onglet lus ; `membres` (liste) pour les 15 classeurs régionaux de l'IRCOM ; pour l'export 2042, `onglet` vaut `export JSON` et `filtre` donne le filtre de l'export |
| `extraction` | intermédiaire et filtre appliqués |
| `colonnes` | `{nom: unité et sens}`, dans l'ordre des clés de chaque ligne |
| `lignes` | liste d'objets, une ligne de texte par ligne de données |

`null` = pas de donnée (bornes ouvertes, zone sans territoire), jamais zéro ; les colonnes de mesure n'en
contiennent pas (contrôlé). Valeurs dans l'unité publiée et à la précision de l'intermédiaire.

| Fichier | Lignes | Colonnes | Usage dans IR-REC |
| --- | --- | --- | --- |
| `ir_rec_cible.json` | 14 territoires, ordre du jeu | `territoire`, `registre`, `noeud`, `redevables_milliers`, `parts_moyen`, `impot_bareme_moyen_par_part_keuros` | cible : Σ `redevables_milliers` × 1 000 × `parts_moyen` × `impot_bareme_moyen_par_part_keuros` × 1 000 = 97 916 768 935 € ; 14 provenances (onglet `2024`) |
| `ircom_regions.json` | 135 = 15 zones (13 régions, `DM`, `ET`) × (8 tranches + total) | `zone_ircom`, `libelle_zone`, `cog_region`, `territoire`, `rang`, `tranche_libelle`, `niveau`, bornes, `nb_foyers`, `rfr_euros`, `nb_foyers_salaires`, `salaires_euros`, `nb_foyers_pensions`, `pensions_euros` | marges par territoire et tranche, salaires, pensions ; `ET` sert à retirer les non-résidents des hauts revenus |
| `ircom_national.json` | rangs 7 à 27 du national (sous-total > 100 000 €, 18 tranches, total, non-résidents) | `rang`, `tranche_libelle`, `niveau`, bornes, `nb_foyers`, `rfr_euros` | marge des hauts revenus |
| `par003_parts_dixiemes.json` | dixièmes 1 à 10 (national, `a2024`) | `dixieme`, `borne_inferieure_keuros`, `borne_superieure_keuros`, `parts_moyen` | marge des parts |
| `par003_impot_dixiemes.json` | dixièmes 1 à 10 (national, `a2024`) | `dixieme`, bornes, `impot_bareme_moyen_par_part_keuros` | répartition informative, jamais une marge |
| `taux_marginal_2024.json` | 5 tranches du barème | `rang`, `tranche_marginale`, `quotient_libelle`, `taux_marginal`, `nb_foyers_milliers` | témoins |
| `par003_rfr_dixiemes.json` | 13 : dixièmes 1 à 10, `dernier_centieme`, `dernier_millieme`, `ensemble` (national, `a2024`) | `ligne`, `dixieme`, bornes, `parts_moyen`, `rfr_moyen_par_part_keuros` (aucune colonne d'impôt) | contrôle de la structure a priori (corrections C3 et C4 : RFR par part des dixièmes, parts au sommet) ; jamais une marge (ADR 0002, décision 14) |
| `decl2042_cases.json` | 170 cases de la déclaration n° 2042, chacune dans un seul `groupe` : les 31 groupes `S1` à `S7`, `P1`, `P2`, `K1` à `K9`, `V1` à `V7`, `I1` à `I4`, `C1`, `E1` de l'annexe `docs/mecanismes/annexes/FIS-001-rfr.md` (§ 2, éléments du RFR hors revenu imposé au barème ; montants déclarés, avant les coefficients de l'annexe ; `I1` en recettes avant abattements) ; `quotient_et_option_bareme` (0XX, 2OP, annexe § 4 et § 5) ; `salaires_imposables` (24 cases du contrôle des salaires) ; `exclusions` (cases écartées par l'annexe, § 3 et § 6 : 2CH, 2UU, 3VA, 3WP, 3WH, 3WG, 3SG, 3SL, 1UZ, 1WZ) | `case`, `groupe`, `libelle`, `nombre`, `montant` | contrôle du complément de RFR (correction C2) et entrée de la structure a priori de la population (montants du complément, salaires exonérés de la marge 4) ; jamais une marge ; aucune case d'impôt |
| `ircom_imposes.json` | 135, mêmes lignes que `ircom_regions.json` | `zone_ircom`, `territoire`, `rang`, `tranche_libelle`, `niveau`, `nb_foyers_imposes`, `rfr_foyers_imposes_euros` | diagnostic informatif (« foyers imposés » au sens d'IRCOM, distincts des droits simples positifs de FIS-001) ; jamais une marge ni un témoin |

Contrôles du `check()` (passent sans cache) : présence et format de chaque fichier, ≤ 80 ko chacun ;
provenance complète, entrée du registre existante (`NOTE` si non vérifiée), sha256 présent dans la note du
registre quand elle en cite (`ALERTE` sinon) et égal au manifeste du cache s'il existe ; clés de chaque ligne =
`colonnes`, mesures non nulles ; cible : ordre des territoires, valeurs égales à celles relevées à pleine
précision dans les notes du registre, somme dans la fourchette gelée d'IR-REC ; IRCOM : somme des tranches =
total par zone, total national = somme des 15 zones, tranches > 100 000 € = sous-total, écart entre foyers
résidents d'IRCOM et redevables de la cible < 0,01 % (`ALERTE` au-delà) ; PAR_003 : dixièmes 1 à 10, bornes
contiguës et identiques dans les deux fichiers, parts dans [1, 3] ; taux marginal : chaque effectif dans la
fourchette de son témoin d'IR-REC ; RFR par part : 13 lignes dans l'ordre, bornes et parts des dixièmes
identiques à `par003_parts_dixiemes.json`, RFR moyen de chaque dixième dans ses bornes, sommet cohérent
(bornes et RFR moyens croissants du dixième 10 au dernier millième), moyenne des dixièmes pondérée par les
parts à 2 % de la ligne d'ensemble (`ALERTE` au-delà ; 0,10 % mesuré) ; déclaration 2042 : cases et groupes
identiques à la liste du constructeur, chaque case dans un seul groupe, valeurs ≥ 0, somme des 11 cases du J0
(réparties entre groupes de l'annexe et `exclusions`) = 94 955 813 546 €, 2OP `montant` = `nombre`
(`ALERTE`), salaires imposables + `S1` + `S2` + `S4` + `S5` à 0,5 % des salaires d'IRCOM (`ALERTE` au-delà ;
0,021 % mesuré) ; le message `OK` donne le montant déclaré de chaque groupe du complément ; foyers
imposés : 15 zones × 9 lignes, somme des tranches = total, chaque ligne présente dans `ircom_regions.json`
avec au plus autant de foyers imposés que de foyers (et de RFR). Si les intermédiaires et le cache existent, les fichiers doivent être
identiques octet pour octet à une reconstruction (sinon `ECHEC` : relancer `python -m pipeline validation`).

### `ir_rec_sommet.json` (constructeur `pipeline/build/ir_rec_sommet.py`)

Données du contrôle du sommet d'IR-REC, selon le § 10 de `validation/preenregistrement/IR-REC-sommet.md`.
Usage : « contrôle du sommet pré-enregistré (jamais une marge) ». Produit par `python -m pipeline ir_rec_sommet`,
qui ne lit aucun intermédiaire : les trois exports de la déclaration n° 2042 (2020, 2021, 2024) sont lus dans
`data/cache/dgfip_ir_2042/` après contrôle de leur sha256 ; les valeurs de France Stratégie sont des constantes du
module, recopiées du pré-enregistrement (ce sont des nombres lus dans des PDF). Même en-tête que les autres fichiers
du dossier (`format` = `france2027.validation.ir_rec_sommet`, `version_format`, `titre`, `episode`, `usage`,
`provenance`, `extraction`, `colonnes`, `lignes`), plus un bloc `preenregistrement`.

**Provenance** : six objets, d'identifiants `a`, `b`, `c` (publications de France Stratégie : `registre`, `titre`,
`auteur`, `date`, `url` officielle sur strategie-plan.gouv.fr, `sha256`, `octets`, `fichier`, `pages`, `usage`,
`licence`, `mention`, et pour `b` et `c` une `copie_dila` {`url`, `sha256`, `octets`, `note`} sur vie-publique.fr ;
`b` et `c` ont en plus une liste `valeurs` des nombres cités, sans ligne dans le tableau) et `d2020`, `d2021`,
`d2024` (exports de l'API : `registre`, `url`, `sha256`, `octets`, `fichier`, `recupere_le`, `onglet`, `filtre`,
`licence`, `mention`). Aucun texte, aucune légende ni aucun graphique n'est copié (docs/licenses.md).

**Lignes** (27) : 13 lignes `serie_publiee` (part S au-delà de 99,9 de 2017 à 2020 ; neuf centièmes de 99 à 99,9
en 2020) et 14 lignes `masse_2042` (2DC, 2TR, 3VG, 3UA, 1AJ, 1BJ pour 2020 et 2021 ; 1AJ et 1BJ pour 2024).

| Colonne | Unité et sens |
| --- | --- |
| `bloc` | `serie_publiee` ou `masse_2042` |
| `annee` | année des revenus |
| `groupe` | centiles de parts classées par RFR par part (`> 99,9` = G1, `99-99,1` … `99,8-99,9`) ou code de la case |
| `libelle` | libellé publié de la case dans l'export de l'année ; `null` pour la série |
| `valeur` | pourcent du RFR (série, recopiée sans arrondi) ou euros entiers (masse, telle que publiée) |
| `unite` | `pourcent du RFR` ou `euros` |
| `nombre` | déclarations où la case est renseignée ; `null` pour la série |
| `nature` | `ecrit` (nombre écrit dans la source ou dans l'export) ou `lecture_graphique` (relevé en pixels par econometre) |
| `precision` | demi-largeur d'incertitude dans l'unité de `valeur` (0,5 point pour la série) ; `null` si non publiée |
| `source` | identifiant de provenance |
| `page` | page imprimée et élément de la source ; `null` pour un export |

**Bloc `preenregistrement`** : valeurs du texte du pré-enregistrement (non de la source), recopiées sans
modification (§ 4, inchangées par l'erratum du § 12, commit d98d5f9 ; renvoi aux § 4, 10, 12 et 13), en fraction :
`statut` (`recopie` ; `en_attente` si le constructeur n'a pas de valeurs, les champs suivants valant alors `null`),
`renvoi`, `fourchette_s` {`basse` 0,55, `haute` 0,73, `bornes_incluses`}, `borne_basse_mesure` {`facteur` 0,55,
`alpha_reference` 0,96, `formule`, `structure_actuelle` {`alpha` 0,872083, `borne_basse` 0,50}} (borne basse
appliquée quand le poste des capitaux est mélangé, § 4), `enveloppe_transportee` {`basse` 0,5665, `haute` 0,7186,
`centre` 0,646} (§ 12.2, pour information).

Contrôles du `check()` (passent sans cache) : format, titre, épisode, usage ; provenances `a`, `b`, `c`, `d2020`,
`d2021`, `d2024` dans cet ordre, champs complets, sha256 et taille valides, licence Licence Ouverte 2.0, entrée du
registre existante, empreinte (officielle ou copie) citée dans sa note (`ALERTE` sinon : à reporter par
verificateur-sources), sha256 des exports égal au manifeste du cache s'il existe ; clés de chaque ligne =
`colonnes` ; série identique aux valeurs du constructeur, en pourcent, dans ]0, 100[, G1 de 2017 à 2020 avec 2020
`ecrit`, centièmes de 2020 croissants, dans [7 ; 25] ± 0,5 et sous G1 ; masses : cases et années attendues, en
euros, entiers positifs, chaque case du capital égale à 0,005 Md€ près aux valeurs du § 1 du pré-enregistrement,
1AJ + 1BJ à 0,05 Md€ près des 654,5 / 681,3 / 791,2 Md€ du § 2, 1AJ et 1BJ de 2024 identiques à
`decl2042_cases.json` ; bloc `preenregistrement` présent avec renvoi (`ALERTE` s'il est en attente ; s'il est
recopié : 0 < basse < haute < 1, facteur ≤ basse, borne basse de la structure actuelle = facteur × min(1, α /
α_ref) arrondie au centième, enveloppe ± 1 point dans la fourchette et centre dans l'enveloppe, bloc identique au
constructeur) ; si le cache existe, fichier identique octet pour
octet à une reconstruction. Mesuré le 2026-12-14 : capital éligible au PFU 42 840 825 325 € (2020) et
62 763 924 893 € (2021) ; salaires 1AJ + 1BJ 654 470 927 507 €, 681 272 000 000 € (1AJ et 1BJ de 2021 publiés en
millions entiers) et 791 151 189 668 € ; 16,9 ko.

### Données de validation de 2020 (`validation/donnees/2020/`, constructeur `pipeline/build/validation_2020.py`)

Copies hors ligne de l'épisode `validation/episodes/IR-2020.yaml` (préalable 3), rangées selon l'ADR 0005
(point 3) : **même nom et même format** que le fichier de 2024 pour un tableau publié dans les deux millésimes,
avec `episode` = `IR-2020` ; les fichiers propres à IR-2020 portent l'année dans leur nom. Produites par
`python -m pipeline validation_2020`, qui ne lit aucun intermédiaire : fichiers bruts du cache
(`dgfip_ircom_2020`, `dgfip_stat_ir`, `dgfip_ir_stats` onglet 2020, `dgfip_ir_2042` export 2020, `dgfip_ircom`
national), chacun après contrôle de son sha256, et `validation/donnees/ir_rec_cible.json`. Même en-tête que les
fichiers de 2024 (`format`, `version_format`, `titre`, `episode`, `usage`, `provenance`, `extraction`, `colonnes`,
`lignes`).

| Fichier | Lignes | Colonnes | Usage dans IR-2020 |
| --- | --- | --- | --- |
| `ircom_regions.json` | 135 = 15 zones × 9 | celles de `ircom_regions.json` de 2024 | marges par territoire et tranche, salaires, pensions ; zone `ET` (non-résidents) gardée, `territoire` et `cog_region` null |
| `ircom_national.json` | rangs 7 à 27 | celles de 2024 | marge des hauts revenus ; ligne `dont_non_residents` (DRESG) |
| `taux_marginal_2020.json` | 5 tranches | celles de `taux_marginal_2024.json` | témoins (onglet 2020 du classeur nid_25519) ; nom daté comme celui de 2024 |
| `decl2042_cases.json` | 170 cases, mêmes groupes et même ordre que 2024 | celles de 2024 | structure a priori de 2020 et contrôle du complément de RFR ; une case absente de l'export de 2020 a `libelle`, `nombre` et `montant` null (12 cases : 1AD à 1DD, 1PB à 1PE, 1BQ, 5SB, 5ZA, 5IX), listée dans `extraction` ; libellés de 2020 tels que publiés (158 diffèrent de 2024 : certaines cases ont changé de sens, à interpréter par eco-fiscalite) |
| `dgfip_stat07_deciles_2020.json` | 10 : déciles 1 à 9, `moyenne` | `ligne`, `decile` (null pour la moyenne), `rfr_par_part_euros` | témoins de déciles de RFR par part (n° 7, tableau 2) |
| `ir_2020_cible.json` | 20 valeurs publiées | `id`, `role`, `source`, `onglet`, `ligne`, `colonne`, `valeur`, `unite` | cible : valeurs du chaînage, plus un bloc `chainage` |

`ir_2020_cible.json` : `role` vaut `chainage`, `route_controle`, `non_residents`, `champ` ou
`ordre_de_grandeur` ; `source` renvoie à un objet de `provenance` (`n53`, `n41`, `n07`, `ircom2021`, `ircom2025`,
`ir_rec` ; ce dernier désigne `validation/donnees/ir_rec_cible.json`, avec son sha256 et sans URL ni registre).
Le bloc `chainage` (`renvoi`, `formule`, `valeurs_ecrites` {`valeur`, `texte`}, `fourchette`) est **recopié** du
texte gelé de l'épisode ; le constructeur ne calcule aucune cible.

Contrôles du `check()` (passent sans cache) : présence, format, titre, épisode, usage, ≤ 80 ko ; provenance
complète, entrée du registre existante (`NOTE` si non vérifiée ou licence à confirmer), sha256 cité dans la note
du registre quand elle en cite (`ALERTE` sinon), égal au manifeste du cache s'il existe ; clés = `colonnes`,
mesures non nulles ; IRCOM : 15 zones × 9, somme des tranches = total (foyers, RFR, salaires, pensions), zone ET
sans territoire, territoires = ceux du jeu, total national = somme des 15 zones, DRESG = zone ET, tranches
> 100 000 € = sous-total ; taux marginal : tranches 1 à 5, taux 0 / 11 / 30 / 41 / 45 %, chaque effectif dans la
fourchette de son témoin, libellé égal à celui du témoin (`ALERTE`) ; déclaration 2042 : cases et groupes de
`CASES_2042`, case absente entièrement null et citée dans `extraction`, valeurs ≥ 0, salaires imposables + S4
(cases 1AC à 1DC) à 0,5 % des salaires d'IRCOM 2021 (`ALERTE` au-delà ; 0,003 % mesuré). La définition dépend du
millésime (`SALAIRES_COMPRIS_IRCOM`, note du 2026-12-15 d'IR-2020) : la colonne « Traitements et salaires »
d'IRCOM 2021 ne comprend ni S1 (heures supplémentaires exonérées) ni S5, alors qu'en 2024 la règle reste
imposables + S1, S2, S4, S5 ; chaque règle appliquée à l'autre millésime échoue (0,728 % et 2,70 %, testé),
`NOTE` des cases absentes et des libellés changés ; déciles : 1 à 9 strictement croissants, égaux aux valeurs
écrites dans les témoins de l'épisode ; cible : bloc `chainage` identique au constructeur, fourchette égale à la
cible gelée, chaque valeur écrite présente dans le texte de l'épisode, et le calcul écrit dans l'épisode, refait
sur les valeurs publiées, redonne chaque valeur écrite à son arrondi (`ECHEC` au-delà ; demi-unité de la dernière
décimale écrite, 0,001 Md€ pour les deux routes de contrôle, double arrondi relevé dans la même note). Si le cache existe, fichiers identiques octet pour octet à une reconstruction. Mesuré le 2026-12-14 :
102,2 ko au total ; cible refaite 81,4377 Md€ pour 81,438 écrit ; route de contrôle du n° 41 refaite
82,1455 Md€ pour 82,146 écrit (dans la tolérance de 0,001 Md€).

## API du moteur (`f27-api`, ADR 0003-A4a, points 10, 13 et 17)

Section tenue par `dev-moteur` (B3). Formes JSON échangées entre le moteur et ses hôtes (Worker de
l'interface, Python, robots). Règles communes :

* **Clés toujours présentes** : un champ sans valeur vaut `null` (ou `[]` pour une liste), jamais absent ;
  une clé inconnue dans une **entrée** (lot, commande) est refusée (`COMMANDE_INVALIDE`).
* **Unités** : un nombre est dans l'unité du registre du paramètre qu'il porte (`part` en fraction de 0 à 1,
  `euros` en euros courants), et l'unité est écrite à côté (`"unite"`). Les ressources de jeu (capital
  politique, capacité administrative, places à l'ordre du jour) sont des **entiers** (A4a, point 14). La mise
  en forme pour le joueur (pourcentages, arrondis d'affichage) relève de l'interface.
* **Indices de mois** : entier `k` (`Etat.mois`), 0 à la création ; l'état d'indice `k` est le début du mois de
  jeu `k + 1` (A4a, point 1). Une date affichable est un objet `{"annee": 2027, "mois": 6}` ; un trimestre
  civil est `{"annee": 2027, "trimestre": 2}`.
* **Empreintes** : 64 caractères hexadécimaux minuscules.
* Les octets binaires (`contextePrevision`, résultats par membre) sont du postcard opaque : l'hôte les
  transporte sans les lire. Depuis A4b (point 8), le contexte porte `cle_conseillers` et non la graine.
* **Paramètres de jeu lus par le moteur** (`params.json`, nature `jeu`, unité `entier`) :
  `jeu.calendrier.depart_annee` (2000 à 2100) et `jeu.calendrier.depart_mois` (1 à 12) sont **exigés** à la
  création d'une partie (`DONNEES_INVALIDES` sinon, sans valeur de repli) ; `jeu.publication.delai_trimestres`,
  s'il existe, vaut 1 ; `jeu.conseillers.nb_membres` (entier) et `jeu.conseillers.quantile_bas` /
  `quantile_haut` (`part`) règlent l'ensemble : sans eux, l'ensemble est vide et une prévision est refusée
  (`PREVISION_INCOHERENTE`). Unités nouvelles du registre : `entier`, `booleen` (0 ou 1),
  `capital_politique`, `capacite_administrative`, `places_ordre_du_jour` (entiers exacts).
* **Ajouts d'A4b** (ADR 0003-A4b ; à coder en B3b et J1-C1) :
  * `jeu.calendrier.indice_bilan` (12) et `jeu.calendrier.indice_fin` (36), unité `entier`, exigés à la
    création, avec `0 < indice_bilan ≤ indice_fin` (point 5). Ils remplacent les constantes `INDICE_BILAN` et
    `INDICE_FIN` de `f27-core`.
  * Champs facultatifs lus en plus sur une entrée de `params.json` (`data-engineer` les ajoute au schéma et à la
    section `params.json`) :
    * `question_etude` (identifiant de question, paramètres de `P` seulement) ;
    * `localisation_c2` (liste d'identifiants de variables publiées) ;
    * `indexation` (`prix`, `smic` ou `aucune`, paramètres légaux seulement ; `smic` est refusé tant que la fiche
      du SMIC n'est pas implémentée).
  * Clés racines nouvelles de `params.json` : `leviers`, `correlations` et `bornes_legales` (forme ci-dessous,
    section « Entrées du cœur macro »).

### `Lot` (entrée et sortie)

```json
{"nature": "TexteOrdinaire",
 "changements": [{"id": "fiscal.ir.bareme.tranche_2.taux", "valeur": 0.12}]}
```

* `nature` : `Base`, `TexteBudgetaire`, `TexteOrdinaire`, `TexteRectificatif`, `Retrait`, `Decret`,
  `Historique` (ajouts en fin). `Base` et `Historique` servent aux prévisions : une commande qui les porte
  est refusée (`COMMANDE_INVALIDE`).
* **Forme canonique** (rendue par le moteur, par exemple dans `immediat`) : changements triés par `id`
  (ordre des octets), sans doublon (un doublon est refusé : `COMMANDE_INVALIDE`), valeurs ramenées au pas de la
  loi (ADR 0003-A1). `empreinte_lot` = BLAKE3 (contexte `france2027 2026-12 lot`) du postcard du lot
  canonique. La date d'effet n'est jamais fournie par l'hôte.

### Commandes (entrée)

`{"type": …}`, champs exacts, `deny_unknown_fields` (un champ `prix` est refusé) :

| `type` | Champs | Effet |
| --- | --- | --- |
| `FixerParametreLegal` | `id`, `valeur` | Commande de banc du J0 (erreurs du J0 conservées) |
| `Deposer` | `lot` | Le texte entre dans la file parlementaire au pas ; prix débité au pas |
| `LancerEtude` | `question` | Étude lancée au pas (rang et mois de rendu fixés au pas) |
| `Terminer` | — | Clôture (indices `indice_bilan` et `indice_fin`, ou après une défaite) ; n'ajoute aucune empreinte. **A4b** : refusée par `COMMANDES_EN_ATTENTE` si une commande attend dans la file ; à `indice_fin`, c'est la seule commande acceptée (les autres et `avancerMois` : `HORS_CALENDRIER`, contrainte `calendrier.fin`). **A5** : refusée par `EVENEMENT_EN_ATTENTE` si une carte attend son choix (garde : aucune carte ne s'affiche à ces indices) |
| `ChoisirOption` (A5, point 4) | `carte`, `occurrence`, `option` | Choix d'une option d'une carte affichée (événement ou décret) ; prix débité et effets appliqués au pas. Refus, dans l'ordre : `PARTIE_TERMINEE`, `EVENEMENT_INCONNU`, `CHOIX_DEJA_FAIT`, `OPTION_INDISPONIBLE`, refus de la commande portée, `RESSOURCE_INSUFFISANTE` (`date_possible: null`). Définitif une fois accepté |

**A5** : `avancerMois` est refusé par `EVENEMENT_EN_ATTENTE` (contrainte `cartes.en_attente`) tant qu'une carte de
`vueJoueur().cartes.en_attente` n'a pas de `ChoisirOption` dans la file. Aucun choix n'est fait à la place du joueur
ou du robot.

### `Prix` (sortie de `appliquer`, `prix`, `prixImmediat`)

```json
{"capital_politique": {"base": 0, "rejet_prevu": 0, "ralliement": 0, "option": 0, "engagement": 0, "total": 0},
 "capacite": {"points": 0, "debut": null, "liberation": null},
 "places": {"nombre": 0, "jusqu_a": null},
 "depense_euros": 0.0,
 "complet": true,
 "repli": false}
```

* Entiers pour les trois ressources ; `total = base + rejet_prevu + ralliement + option + engagement`.
* **A5, point 4** : `option` est le coût propre d'une option de carte (paramètre, ou conversion du R gardé avec la
  mesure) ; `engagement`, le coût de rupture d'un engagement (carte de décret) ; tous deux valent 0 pour les autres
  commandes. `repli` vaut `true` quand le coût de l'option de repli a été ramené au capital projeté. Le prix ordinaire
  d'une commande portée par l'option remplit les autres champs.
* `capacite.debut` et `capacite.liberation`, `places.jusqu_a` : indices de mois, ou `null`.
* `prixImmediat` rend `complet: false` et `rejet_prevu: null` (bandeau partiel, sans ensemble).
* Le prix rendu par `appliquer` est celui qui est rangé au journal et débité au pas, à l'unité près.
* B3a : aucune fiche `POL-` ni valeur de B2 n'est encore validée ; toutes les composantes valent 0. La forme
  ne changera pas quand elles seront remplies.
* A4b, point 4 : en B3b, `base`, `capacite` et `places` sont lus dans `params/jeu/ressources.yaml`. `rejet_prevu`
  vaut 0 pour tout lot, dans les deux sens, tant que POL-001 n'est pas `validee`.

### `Refus` (erreur de code `REFUS`)

WASM : message `REFUS: ` suivi de ce JSON ; Python : attribut `refus` (un `dict`) de l'exception.

```json
{"motif": "HORS_BORNE", "parametre": "fiscal.ir.bareme.tranche_2.taux", "contrainte": "unite.part",
 "detail": "une part est comprise entre 0 et 1", "valeur_demandee": 1.2,
 "admissible": {"min": 0.0, "max": 1.0, "quantum": 0.0001}, "unite": "part", "parametres": [],
 "ressource": null, "requis": null, "disponible": null, "date_possible": null, "question": null}
```

* `motif` (liste fermée, ajouts en fin) : `HORS_BORNE`, `INCOHERENCE`, `PARAMETRE_INCONNU`,
  `PARAMETRE_NON_MODIFIABLE`, `RESSOURCE_INSUFFISANTE`, `CAPACITE_ETUDES_PLEINE`, `QUESTION_INCONNUE`,
  `HORS_CALENDRIER`, `LOT_VIDE`, `PARTIE_TERMINEE`, puis `COMMANDES_EN_ATTENTE` (A4b, point 9), puis
  `EVENEMENT_INCONNU`, `OPTION_INDISPONIBLE`, `CHOIX_DEJA_FAIT`, `EVENEMENT_EN_ATTENTE` (A5, point 4).
* **A5** : deux clés en fin, toujours présentes : `"cartes": [{"id": "e2", "occurrence": 4}]` (`[]` si sans objet ;
  pour `EVENEMENT_EN_ATTENTE`, toutes les cartes en attente) et `"option": null` (l'option demandée, pour
  `OPTION_INDISPONIBLE`).
* Levier fermé (A4b, point 19) : `PARAMETRE_NON_MODIFIABLE` avec `contrainte: "levier.ferme"`, même `detail` à la
  hausse et à la baisse ; `bornes` rend ce même refus.
* `contrainte` : identifiant stable de la règle (`unite.part`, `unite.positif`, `quantum`,
  `coherence.FIS-001`, `calendrier.terminer`…) ; `detail` : phrase en français pour le débogage.
* `admissible` : intervalle rendu par `bornes` pour ce paramètre avec ce brouillon (`HORS_BORNE` et
  `INCOHERENCE`), sinon `null`. `quantum` vaut `null` pour une unité sans pas.
* `parametres` : identifiants en cause (pour `INCOHERENCE`, le paramètre modifié et celui que la contrainte
  cite).
* `RESSOURCE_INSUFFISANTE` : `ressource` (`capital_politique`, `capacite_administrative`,
  `places_ordre_du_jour`), `requis`, `disponible` (entiers), `date_possible` (indice de mois ou `null`).
* Une commande refusée n'entre pas au journal et ne change rien. La même forme vaut à la hausse et à la baisse.

### `Bornes` (sortie de `bornes(id, lotJson)`)

```json
{"id": "fiscal.ir.bareme.tranche_2.seuil", "unite": "euros", "quantum": 1.0, "valeur_courante": 11497.0,
 "min": 1.0, "max": 29314.0,
 "contraintes": [
   {"id_contrainte": "coherence.FIS-001", "borne": "min", "parametres": ["fiscal.ir.bareme.tranche_1.seuil"],
    "detail": "…"},
   {"id_contrainte": "coherence.FIS-001", "borne": "max", "parametres": ["fiscal.ir.bareme.tranche_3.seuil"],
    "detail": "…"}]}
```

* `valeur_courante` : valeur dans le brouillon si le brouillon la change, sinon valeur en vigueur.
* **Contrat** : toute valeur quantifiée de `[min, max]` est acceptée avec ce brouillon (les autres changements
  du brouillon étant fixés) ; `min − quantum` et `max + quantum` sont refusés par un `Refus` `HORS_BORNE` ou
  `INCOHERENCE` dont `contrainte` et `parametres` sont ceux de l'entrée de `contraintes` de la même borne.
  Une borne sans contrainte au-delà (fin du domaine représentable) n'a pas d'entrée.

### `Immediat` (sortie de `immediat(lotJson)`)

```json
{"lot": {"nature": "TexteOrdinaire", "changements": [...]}, "empreinte_lot": "…",
 "regles": [{"id": "fiscal.ir.bareme.tranche_2.taux", "unite": "part", "avant": 0.11, "apres": 0.12}],
 "refus": null,
 "effet_mecanique": {
   "nature": "mecanique_avant_comportements",
   "recettes_ir_avant_euros": 0.0, "recettes_ir_apres_euros": 0.0, "variation_recettes_euros": 0.0,
   "foyers_gagnants": 0.0, "foyers_perdants": 0.0,
   "par_segment": [{"segment": "…", "foyers_representes": 0.0, "foyers_gagnants": 0.0,
                    "foyers_perdants": 0.0, "variation_euros": 0.0}]},
 "prix": {"…": "Prix, complet: false"}}
```

* Montants annuels en euros (année pleine), sommés dans l'ordre des foyers (ADR 0003-D7) ; nombres de foyers
  représentés (pondérés). Gagnant : impôt en baisse ; perdant : impôt en hausse.
* `par_segment` : un objet par valeur de la colonne `segment` des foyers (B0), dans l'ordre de sa liste
  `valeurs` ; `[]` tant que la colonne n'existe pas.
* Si `refus` n'est pas `null`, `effet_mecanique` vaut `null`.

### `Prevision` (sortie de `prevoir`, `integrerPrevision`, `previsionEnCache`)

```json
{"empreinte_contexte": "…", "empreinte_lot": "…", "horizon": "Ans3", "membres": 30,
 "quantile_bas": 0.1, "quantile_haut": 0.9,
 "series": [{"variable": "recettes_ir_euros", "unite": "euros", "nature": "mecanique_avant_comportements",
             "points": [{"trimestre": {"annee": 2027, "trimestre": 3},
                         "mediane": 0.0, "bas": 0.0, "haut": 0.0}]}]}
```

* `horizon` : `Ans3` (12 trimestres), `Ans10` (40 trimestres), `BilanAnnee`.
* Chaque point est l'**effet** (variante moins référence, même membre, mêmes chocs) : médiane et quantiles
  de type 7 (`quantile_bas`, `quantile_haut` lus dans les réglages) sur les membres, dans l'ordre 1 à M.
* Phase B : seul l'effet mécanique de FIS-001 existe ; tous les membres donnent la même valeur et les bandes
  sont dégénérées (`bas = mediane = haut`), étiquetées `mecanique_avant_comportements`.
* **A4b, point 24 (J1-C1)** : chaque point porte en plus `"reference": {"mediane": …, "bas": …, "haut": …}`, qui
  sont les **niveaux** de la référence (lot de base) sur les membres. Les champs d'effet sont inchangés. Les séries
  macro (identifiants du tableau des variables publiées ci-dessous) portent `nature: "prevision_ensemble"`.
* Livré par J1-C1-4 : avec un paquet qui a `macro.json`, `Ans3` et `Ans10` rendent `recettes_ir_euros` puis les
  sept variables publiées, dans l'ordre de `VariablesPubliees`, unité `part`. Chaque membre projette depuis l'état
  publié de départ avec `θ_m` et ses chocs `ChocMembre` ; le lot s'applique à la législation en vigueur sur tout
  l'horizon (dates d'effet avec la procédure parlementaire). `BilanAnnee` ne rend encore que `recettes_ir_euros`.
* `previsionEnCache` rend `null` si la prévision n'est pas en cache.
* Résultat par membre : octets opaques ; `resumeMembre(octets)` rend
  `{"m": 1, "empreinte_contexte": "…", "empreinte_lot": "…", "horizon": "Ans3"}`.

### `VueJoueur` (sortie de `vueJoueur`, seule entrée des robots)

```json
{"mois": 0, "date": {"annee": 2027, "mois": 6}, "trimestre": {"annee": 2027, "trimestre": 2},
 "rang_dans_trimestre": 3, "mois_de_resultats": false, "graine": "0000-01ZB", "terminee": false,
 "legislation": [{"id": "fiscal.ir.bareme.tranche_1.seuil", "unite": "euros", "valeur": 0.0}],
 "ressources": {"capital_politique": 0, "capacite_administrative": 0, "places_ordre_du_jour": 0},
 "parlement": {"textes": [{"numero": 1, "lot": {"…": "Lot"}, "etape": "Depose", "depose_a": 0}]},
 "etudes": {"en_cours": [], "rendues": []},
 "publications": {"historique_initial": [], "publiees": [], "provisoires": []},
 "conseillers": {"membres": 30, "revision": 0},
 "agregat_national": {"…": "comme agregatNational"},
 "objectifs": [{"id": "…", "atteint": false, "mois_atteint": null}]}
```

* Lecture **publique** : ne dépend pas du monde caché (A4a, point 4). `date` et `trimestre` sont ceux du mois
  de jeu `mois + 1`.
* **Ajouts d'A4b** (point 19) :
  * `"leviers": [{"id": "…", "parametres": ["…"], "etiquette": "effet_mecanique"}]`, qui liste les **seuls**
    leviers exposés : un levier fermé en est absent ;
  * `"banc": false`, qui vaut `true` si le journal contient une commande `FixerParametreLegal`.
* **Livré par J1-C1-4** (A4b, point 19 ; A7, points 1, 2 et 7), clés en fin :
  * `"leviers"` : `[{"id", "parametres", "etiquette"}]`, leviers exposés seulement (un levier fermé est absent ;
    `[]` : tous fermés) ; `null` si `params.json` n'a pas la clé `leviers` (aucune liste, aucun filtre, comportement
    du J0) ;
  * `"banc"` : booléen ;
  * `"textes_prepares"` : `[{"texte": "<id>", "sens": "baisse" | "hausse", "lot": {…Lot, nature
    "TexteRectificatif"}}]`, dans l'ordre d'affichage (textes par `cle_ordre`, puis sens, croissants pour une graine
    paire, décroissants pour une graine impaire). Valeur du lot : en vigueur ± `delta`, ramenée au pas de la loi
    (euro le plus proche du pas). `[]` sans texte préparé ;
  * `publications.publiees[]` reçoit en fin `"prevu": {"mediane", "bas", "haut"} | null` et
    `"position": "dans" | "au_dessus" | "au_dessous" | null`, qui compare la valeur en vigueur (`y⁽²⁾` sinon
    `y⁽¹⁾`) à la bande, bornes incluses dans `dans`. La bande est calculée au 3e mois du trimestre, **avant** la
    publication et le recalage, sur la projection du trimestre par chaque membre depuis l'état publié de départ, avec
    les législations publiques des trois mois. Elle est rangée en fin de la section 11
    (`ecarts: Vec<(variable, trimestre, BandePrevue)>`, avec `etat_publie_depart` juste avant). `null` sans membre ni
    quantiles de bande ;
  * `publications.depuis_lancement` : un élément par variable publiée qui a un historique initial (`[]` sans
    `macro.json`), dans l'ordre de `VariablesPubliees`,
    `{"id", "unite": "part", "reference": {"valeur", "trimestre"}, "derniere": {"valeur", "trimestre",
    "mois_publication"} | null, "variation": … | null}` (forme d'A7, point 1).
* `previsionsAPreparer` (A7, point 7) : base `Ans3`, puis, aux indices 0 et 1, les lots de `textes_prepares` dans
  l'ordre d'affichage (horizon `Ans3`), puis base `Ans10`. La clé du cache des prévisions est
  `(empreinte_contexte, empreinte_lot, horizon)`. Le cache est vidé à chaque `avancerMois` et à chaque `charger`.
* Indices du calendrier (A4b, point 5) : `jeu.calendrier.indice_bilan` et `jeu.calendrier.indice_fin` (unité
  `entier`) sont lus quand le paquet les porte, avec le contrôle `0 < indice_bilan ≤ indice_fin` à la création
  (`DONNEES_INVALIDES` sinon). Absents : 12 et 36, écart toléré jusqu'à leur inscription dans `params/jeu/`.
* Refus du dépôt : un lot de nature `TexteBudgetaire` déposé hors du mois civil
  `jeu.calendrier.texte_budgetaire_mois_depot` est refusé `HORS_CALENDRIER`, avec la contrainte
  `calendrier.texte_budgetaire`. Sans ce réglage, aucune contrainte.
* **Ajouts d'A5** (point 8) : `"cartes": {…}` et `"faits": […]`, forme dans « Socle des cartes » ci-dessous.
* **Ajout de l'ADR 0010-A1** (point 5) : `"objectifs"`, état des objectifs de lancement.
  * Un élément par objectif déclaré au lancement, dans l'ordre de déclaration. La liste est vide tant que la
    section 21 (`lancement`) n'est pas remplie.
  * `atteint` passe à `true` au premier mois où le moteur mesure l'objectif atteint, sur une valeur publiée : c'est
    le mois où il verse le gain ponctuel de capital. Il ne revient jamais à `false`.
  * `mois_atteint` : indice de ce mois (entier), ou `null`.
  * Rangé en section 21 (`objectifs: Vec<(IdObjectif, Option<Mois>)>`, en fin de `Lancement`). Lecture publique,
    couverte par le test d'aveuglement.
  * Les états « en cours » et « manqué » de l'écran de bilan se déduisent de `atteint` et de `terminee`.

### Journal (sortie de `journal`)

`[{"mois": 0, "commande": {"type": "…", …}, "prix": {"…": "Prix"}}, …]` : commandes acceptées, dans l'ordre
d'application, avec le prix rangé au journal (`CommandeValidee`).

### `previsionsAPreparer`

`[{"lot": {"nature": "Base", "changements": []}, "horizon": "Ans3"}, {"lot": …, "horizon": "Ans10"}]` : dans
l'ordre de préparation : base `Ans3`, lot de chaque option qui en porte un, pour chaque carte en attente (ordre des
occurrences, puis ordre d'affichage des options ; A5, point 4), demandes de groupe, base `Ans10`. Une variante s'intègre après la base de son horizon (`PREVISION_INCOHERENTE` sinon).

### Révélation et écart au statu quo (après `Terminer` seulement, sinon `PARTIE_EN_COURS`)

`revelation` :

```json
{"parametres": [{"id": "comportement.eri.top1", "unite": "sans_dimension", "theta": 0.21, "z": -0.4,
                 "quantile_dans_loi_des_conseillers": 0.34}],
 "erreurs_de_prevision": []}
```

* `theta` : valeur tirée du monde caché ; `quantile_dans_loi_des_conseillers` : `Φ((z − μ) / √Σ)` dans la loi
  courante des conseillers (`null` si le paramètre n'y figure pas). `erreurs_de_prevision` : vide en B3a.

`ecartReelStatuQuo` :
`{"mois": 12, "recettes_ir_partie_euros": …, "recettes_ir_statu_quo_euros": …, "ecart_recettes_ir_euros": …}`
(même graine, aucune commande ; B3a : recettes de l'IR seulement).

### Méthodes des hôtes (WASM en camelCase, Python en snake_case)

| Méthode | Entrée | Sortie |
| --- | --- | --- |
| `appliquer`, `prix`, `prixImmediat` | commande JSON | `Prix` |
| `bornes` | `id`, brouillon (`Lot` JSON) | `Bornes` |
| `immediat` | `Lot` JSON | `Immediat` |
| `vueJoueur` | — | `VueJoueur` |
| `contextePrevision`, `empreinteContexte` | — | octets ; empreinte hexadécimale |
| `prevoirMembre` (fonction libre) | contexte (octets), `m` (1 à M), `Lot` JSON, horizon | octets du membre |
| `resumeMembre` (fonction libre) | octets du membre | résumé JSON |
| `integrerPrevision` | `Lot`, horizon, membres 1 à M dans l'ordre (WASM : octets concaténés et `Uint32Array` des longueurs ; Python : liste de `bytes`) | `Prevision` |
| `prevoir`, `previsionEnCache` | `Lot`, horizon | `Prevision` (ou `null`) |
| `terminer`, `estTerminee` | — | `Prix` ; booléen |
| `revelation`, `ecartReelStatuQuo` | — | JSON ci-dessus |
| `bancMath` (fonction libre) | — | `{"sorties": [...], "empreinte": "…"}`, référence `engine/tests/reference/banc_math.json` |
| `baseDeReference` (A4b, point 22) | — | `Lot` (`TexteBudgetaire`) : changements à la législation en vigueur, seuls les paramètres légaux indexés « prix » dont la valeur bouge, multipliés par `1 + π̂` puis ramenés au pas de la loi (euro le plus proche du pas). `π̂` : médiane sur les membres de la **référence** de `prix.inflation` (glissement annuel) au 4e trimestre de l'année du texte, dans la prévision de base `Ans3` (calculée si absente du cache). Année du texte : celle qui suit le prochain mois de dépôt `jeu.calendrier.texte_budgetaire_mois_depot` (mois joué compris), ou l'année qui suit le mois joué sans ce réglage ; au-delà de l'horizon, dernier trimestre prévu. Lot vide sans cœur ou sans paramètre indexé (J1-C1-4) |
| `contexte_programme` (Python, fonctionnalité `acces-test` seulement ; A4b, point 24) | `menages`, `params`, `territoires`, graine, programme JSON `[{"mois_effet": n, "changements": [{"id", "valeur"}]}]`, `macro_json` facultatif | octets du contexte de prévision de l'état de création, programme trié par mois d'effet dans `base_connue`. Dans `prevoir_membre`, la législation d'un mois de jeu `j` est la législation en vigueur, plus chaque application de `base_connue` de `mois_effet ≤ j`, puis le lot. Programme vide : octets de `contextePrevision` à la création (J1-C1-4) |
| `contexteCarte` (A5, point 8) | `carte`, `occurrence` | contexte complet de la carte, différé compris : `[{"nom", "type", "valeur"}]` |
| constructeur, `charger`, `rejouer` (A5, point 9) | `menages`, `params`, `territoires`, `macro`, `evenements` (octets, dans cet ordre ; `macro` vide accepté avant J1-C1), puis graine ou sauvegarde | `Partie` |
| Livré par J1-C1-4 (en attendant A5, point 9) | constructeur `(menages, params, territoires, graine, macro?)`, `charger(sauvegarde, menages, params, territoires, macro?)`, `rejouer(…, macro?)` : `macro` (octets de `macro.json` v2) en **dernier argument facultatif**, pour garder les appels existants ; absent : paquet sans cœur, comportement du J0. Python : mot-clé `macro_json=None` | `Partie` |

`choix_statu_quo` (A5, point 7) n'existe qu'en Rust et en Python : jamais en WASM.

L'accès de test au monde caché (`acces_test_monde_cache`, JSON `{"ids", "z", "theta"}`) n'existe que dans le
module Python construit avec la fonction `acces-test` ; il n'est jamais compilé en WASM.

### Entrées du cœur macro (ADR 0003-A4b, J1-C1)

Section fixée par l'architecte. `data-engineer` en reporte les fichiers dans le tableau « Fichiers du jeu » et
dans `make data-check` quand il les construit.

**`macro.json`** (`format: "france2027.macro"`, `version_format` 1) : 4e fichier du paquet, inclus dans son
empreinte, lu en octets. Constructeur `macro` (`pipeline/build/macro.py`). Il existe un `macro.json` pour le jeu
(`data/jeu/`) et un pour chaque paquet de validation (`validation/paquets/2012/`, épisode CICE ;
`validation/paquets/2020/`, IR-2020).

```json
{"format": "france2027.macro", "version_format": 1, "millesime": 2026,
 "trimestre_depart": {"annee": 2027, "trimestre": 1},
 "etat_depart": {"…": "champs nommés d'EtatMacro (MAC-001, FIN-001), unités du registre"},
 "historique_initial": [
   {"trimestre": {"annee": 2025, "trimestre": 2}, "nature": "observe",
    "valeurs": [{"id": "pib.croissance_trimestrielle", "valeur": 0.003}]},
   {"trimestre": {"annee": 2027, "trimestre": 1}, "nature": "scenario", "valeurs": ["…"]}],
 "scenario_exogene": [{"trimestre": {"annee": 2027, "trimestre": 2}, "valeurs": [{"id": "…", "valeur": 0.0}]}],
 "branches": [{"id": "…", "libelle": "…", "valeur_ajoutee_euros": 0, "emploi": 0, "remunerations_euros": 0,
               "part_emploi_territoire": [0.0]}],
 "segments": [{"segment": "…", "part_energie_fossile": 0.0}],
 "sources": [{"champ": "etat_depart.…", "id": "…", "tableau": "…"}]}
```

* `millesime` : égal à celui de `menages.json`, sinon `DONNEES_INVALIDES` (D8). Un paquet sans `macro.json` est
  refusé à partir de J1-C1.
* `trimestre_depart` : trimestre qui précède celui du départ (`jeu.calendrier.depart_*`), sinon
  `DONNEES_INVALIDES` (A4a, point 12).
* `etat_depart` : chaque champ d'`EtatMacro`, nommé ; aucun champ manquant ni inconnu. Montants **trimestriels**
  en euros courants ; volumes en euros de l'année de base du paquet ; indices de prix égaux à 1 au trimestre de
  base. Les comptes de départ satisfont les invariants `I2` à `I7`, contrôlés par `make data-check`.
* `historique_initial` : au moins 8 trimestres consécutifs, qui finissent à `trimestre_depart`. Les variables sont
  celles du tableau ci-dessous, sauf les dérivées de publication (`pib.croissance_annuelle`), que le moteur calcule
  à la création et que `macro.json` ne porte pas. `nature` vaut `observe` (valeur publiée) ou `scenario` (ADR 0004, partie 3,
  point 3) ; l'interface affiche cette marque.
* `scenario_exogene` : un objet par trimestre, consécutifs, de `trimestre_depart + 1` à au moins 52 trimestres
  plus loin. Identifiants fixés par MAC-001 (demande mondiale, prix importés et de l'énergie, taux allemand à
  10 ans…).
* `branches` : 10 branches, dans l'ordre de la nomenclature retenue par MAC-001 ; `part_emploi_territoire` est
  dans l'ordre des territoires de `territoires.json`, et sa somme vaut 1. Elles ne servent qu'à la ventilation
  affichée (`simplification_de_jeu`).
* `segments` : une ligne par segment, dans l'ordre de la liste `valeurs` de la colonne `segment` de
  `menages.json`. Les colonnes sont fixées par les fiches.
* Toute valeur a une source (`sources`, entrée de `sources/registre.yaml`) ou le statut `scenario`.

**Variables publiées** (identifiants stables, ordre de `VariablesPubliees`, ajouts en fin) :

| Identifiant | Unité | Grandeur (définition exacte dans la fiche) |
| --- | --- | --- |
| `pib.croissance_trimestrielle` | `part` | Volume, `t` sur `t − 1` |
| `chomage.taux` | `part` | Au sens du BIT, moyenne du trimestre |
| `prix.inflation` | `part` | Glissement annuel de l'indice des prix à la consommation |
| `apu.solde_part_pib` | `part` | Au sens de Maastricht, cumul de 4 trimestres |
| `apu.dette_part_pib` | `part` | Au sens de Maastricht, fin de trimestre |
| `taux.prime_de_risque` | `part` | Écart entre l'OAT et le Bund à 10 ans, moyenne du trimestre |
| `pib.croissance_annuelle` | `part` | Volume, `t` sur `t − 4` ; dérivée de publication (ADR 0010-A1, point 4) |

**Dérivées de publication** (ADR 0010-A1, point 4). `pib.croissance_annuelle` n'a ni tirage ni révision propres. Le
moteur la calcule par une seule fonction de `f27-conseil` :
`Π_{k = 3, 2, 1, 0} (1 + g_{t−k}) − 1`, où `g` est `pib.croissance_trimestrielle` **de la même série**.
* Le produit se fait dans cet ordre, en `Ratio`.
* La même fonction sert pour chaque série :
  * la série réelle `y*` ;
  * les publications : pour chaque trimestre, la valeur en vigueur, `y⁽²⁾` si elle est publiée, sinon `y⁽¹⁾` ;
  * les provisoires `ê` ;
  * les projections des membres : publications jusqu'à `t`, projection ensuite ;
  * l'historique initial : chaque trimestre précédé de trois autres, soit 5 valeurs pour 8 trimestres.
* Nature : `observe` si les quatre valeurs trimestrielles le sont, sinon `scenario`.
* Aucune clé de tirage `Revision` ni `Provisoire` pour elle : les tirages des autres variables ne changent pas.
* Hors de `V_C2`. Présente dans `VueJoueur.publications` et dans `Prevision` (`nature: "prevision_ensemble"`).
* Livrée par J1-C1-4.

**Clés ajoutées à `params.json`** (construites par `params` depuis `params/`) :

```json
{"leviers": [{"id": "allegements_cotisations", "parametres": ["…"], "fiche": "TRA-001", "episode": "CICE",
              "biais": null, "etiquette": "valide", "expose": false}],
 "correlations": [{"a": "…", "b": "…", "rho": -0.3, "statut": "hypothese_de_jeu", "sources": []}],
 "bornes_legales": [{"parametre": "…", "min": 0.15, "max": null, "id_contrainte": "ue.directive_tva.taux_normal_min",
                     "source": {"id": "…", "page": "…"}}]}
```

* `leviers` (depuis `params/jeu/leviers.yaml`) :
  * `etiquette` vaut `valide`, `calibre_non_valide`, `effet_mecanique` ou `simplification_de_jeu` ;
  * un paramètre légal appartient à un levier au plus ;
  * `expose` n'est changé que par le manager ;
  * contrôle `tools/leviers.py` en CI contre `validation/rapports/<commit>.json` (A4b, point 19).
* `correlations` (depuis `params/ecoles/correlations.yaml`) : `a < b` (ordre des octets), paramètres de `P`,
  `|rho| < 1`. Une liste vide donne C = I. Si `C` n'est pas définie positive : `DONNEES_INVALIDES`.
* `bornes_legales` (depuis `rules/bornes.yaml`) : `min` et `max` sont dans l'unité du paramètre, ou `null`.
  `evaluer_lot` et `bornes` les lisent et refusent par `HORS_BORNE`, avec `contrainte` égale à `id_contrainte`.

**Unités ajoutées** (en fin) : `tonnes_co2` et `euros_par_tonne_co2` (levier carbone, A4b, point 20). Les types
internes `EurosVolume` et `IndicePrix` ne sont pas des unités du registre.

**Instabilité** (A4b, point 21) : `trimestre` reçoit `opinion.instabilite` au début de chacun des trois mois. Tant
que la fiche `POL-` n'est pas implémentée, cette entrée vaut 0.

**Erreur ajoutée** : `INVARIANT_COMPTABLE` (`{invariant, trimestre, ecart}`), à la suite de `CALCUL_NUMERIQUE`. C'est
un bogue de modèle, sans repli.

#### `macro.json` tel que construit (J1-C1-3, `data-engineer`)

Le constructeur `macro` (`pipeline/build/macro.py`, calculs de J1-C1-3b dans `pipeline/build/macro_donnees.py`)
lit `insee_bdm`, `insee_comptes`, `bce_irs`, `eurostat`, `cor`, `dgfip_is`, `data/jeu/menages.json`, `data/jeu/territoires.json` et `params/jeu/calendrier.yaml`. Il n'a aucune constante
économique. Les comptes publiés vont jusqu'à 2026T3 : le départ du jeu (2027T1) n'est pas publié.

**Règles de construction**

* Trimestre de base : `trimestre_depart`. Les volumes sont en euros de ce trimestre, donc le volume et la valeur du
  PIB y sont égaux. Les indices de prix y valent 1.
* Comptes de départ :
  * si `trimestre_depart` est publié (paquet 2012), ce sont ses comptes ;
  * sinon, c'est la moyenne des 4 derniers trimestres publiés, multipliée par
    `PIB valeur(trimestre_depart) / PIB valeur moyen de ces 4 trimestres`.
  Tous les flux ont le même facteur, ce qui conserve les identités publiées. Le PIB en volume et son déflateur
  sont prolongés jusqu'au départ, chacun au rythme moyen géométrique de ses 8 derniers trimestres publiés.
  Chaque déflateur suit la même règle.
* Emploi et chômage au départ : derniers trimestres publiés, maintenus. La population active est déduite :
  `emploi total / (1 − taux de chômage)`. Ainsi, I7 tient avec le taux publié.
* Dette au départ : dette de Maastricht publiée (2026T2), moins les capacités de financement des APU des
  trimestres suivants (I6, sans ajustement stock-flux).
  * `dette` : par sous-secteur de FIN-001 (`apuc` = État + ODAC, `asso`, `apul`), publiés au même trimestre.
    `ecart_consolidation` est l'écart à la dette consolidée de départ (flux internes et trimestres de raccord),
    sans répartition inventée.
* Patrimoines financiers nets : actifs financiers moins passifs financiers du tableau 8.200 à la fin de la dernière
  année publiée avant le départ (2025 pour le jeu, 2012 pour le paquet). On y ajoute les capacités de
  financement des trimestres suivants (I3, sans réévaluation).
* Écarts de publication : les séries sont publiées au million près. L'écart de l'identité du PIB (I4) est porté
  par `variation_stocks`. L'écart de la somme des capacités de financement (I2) est porté par le reste du monde,
  et celui de `recettes − dépenses − solde des APU` par `autres_depenses`. Les trois montants sont inscrits dans
  `comptes_depart.ecarts_publication`. Le check refuse un écart supérieur à 10⁻⁴ du PIB du trimestre.
* Tous les montants sont en euros entiers. Les invariants sont vérifiés à 10⁻⁹ du PIB nominal du trimestre
  (A4b, point 17).

**Champs ajoutés au gabarit de l'architecte**

* `dernier_trimestre_publie` : dernier trimestre publié.
* `unites` : rappel des unités.
* `comptes_depart`, avec :
  * `pib_valeur` ;
  * `demande` : composantes en valeur, dont `variation_stocks` ;
  * `capacites_financement` des 4 secteurs ;
  * `ecarts_publication` ;
  * `administrations` : `recettes` par ligne, avec `autres_recettes` = TOTR − somme des lignes (I5) ;
    `depenses` par ligne, avec `autres_depenses` ; `total_recettes`, `total_depenses`, `impots_publies` ;
  * `taux_epargne_menages` : B8G / (B6 + D8) des ménages S14 + S15 ;
  * `secteurs` : toutes les opérations en euros des comptes trimestriels, clé `<opération>_<compte>`, avec `R`
    pour reçu, `E` pour versé et `SO` pour solde. Les secteurs sont sommés : ménages = S14 + S15,
    entreprises = S11 + S12, administrations = S13, reste du monde = S2.
* `raccords` : les données qui permettent au check de refaire I3 et I6, à savoir la dette publiée, son ratio au
  PIB publié et les capacités de financement des trimestres de raccord.
* Dans `historique_initial` et `scenario_exogene`, chaque valeur porte sa propre `nature`.
* Chaque entrée de `sources` porte `nature` (`observe`, `scenario`, `derive` ou `estime`) et `methode`.
* Blocs ajoutés par J1-C1-3b : `coefficients`, `tableau_entrees_sorties`, `finances_publiques`,
  `tranches_salaires` (section suivante).

**`etat_depart`**

Liste du brouillon de MAC-001, plus 7 champs :
* `consommation_apu`, `investissement_apu`, `variation_stocks` : nécessaires à I4 ;
* `salaire_moyen_public` ;
* `dette_apu` (total consolidé, à côté de `dette` par sous-secteur) ;
* `taux_allemand_10_ans`, `prime_de_risque`.

Particularités :
* les listes de 4 valeurs (PIB, prix, `solde_4_trimestres`) vont de `t0 − 3` à `t0` ;
* `salaire_moyen` est le salaire brut trimestriel par salarié hors APU ;
* `taux_apparent` vaut les intérêts versés (D41) sur 4 trimestres, divisés par la dette moyenne des 4 fins de
  trimestre (définition de FIN-001) ;
* `solde_4_trimestres` : capacité de financement des APU des 4 derniers trimestres ;
* `productivite_tendancielle` vaut 1 au départ.

Les noms suivent le brouillon de MAC-001 et, pour la dette, le contrat de FIN-001 (`dette`, `taux_apparent`,
`solde_4_trimestres`). Le moteur refuse un champ inconnu : la liste est à figer avec `eco-macro` et
`eco-fiscalite` quand les fiches seront validées.

**Données demandées par les fiches** : fournies par J1-C1-3b (section « Données de calage de MAC-001, FIN-001 et
TRA-001 » ci-dessous), sauf celles que cette section marque `null`.

**`historique_initial`**

* Croissance du PIB en volume chaîné.
* Chômage BIT, France hors Mayotte.
* Inflation : glissement annuel des moyennes trimestrielles de l'IPC base 2025.
* Solde et dette des APU rapportés au PIB des 4 derniers trimestres.
* Prime de risque : moyenne trimestrielle de l'écart OAT − Bund.

Un trimestre vaut `observe` si toutes ses valeurs le sont. Le dernier trimestre publié des comptes (2026T3) vaut
donc `scenario` : sa dette n'est pas encore publiée.

**`scenario_exogene`**

Sept identifiants, dans l'ordre (les trois derniers ajoutés par J1-C1-3b, en fin) :

| Identifiant | Jeu | Paquet 2012 |
| --- | --- | --- |
| `demande_mondiale.croissance` | `null` (`sentier_reference`) | `null` (`sentier_reference`) |
| `prix_etrangers.croissance` | `null` (`sentier_reference`) | `observe` : déflateur des importations, tant qu'il est publié |
| `population_active` | `projection` | `observe` : emploi / (1 − chômage), puis projection |
| `taux_allemand_10_ans` | dernier trimestre complet maintenu (`scenario`) | `observe` |
| `retraites_effectifs.indice` | `projection` (COR) | `estime` (rythme 2002-2025 du COR) |
| `apul.depenses` | `null` (`sentier_reference`) | `estime` : annuel publié / 4, jusqu'à 2025 |
| `apul.recettes` | `null` (`sentier_reference`) | `estime` : annuel publié / 4, jusqu'à 2025 |

Notes :
* `null` de nature `sentier_reference` : aucune donnée. Le moteur prend la valeur du sentier de référence de
  MAC-001 (paramètre de `params/`), jamais zéro.
* Projection de population active : projection Insee 2022 (scénario central), interpolée en log entre les milieux
  d'années, puis raccordée au niveau de départ.
* `retraites_effectifs.indice` : `N^ret_t / N^ret_0` de FIN-001, égal à 1 au départ. Chaque année croît au taux
  annuel moyen de sa sous-période (COR, rapport annuel 2026, tableau 2.1), interpolation log-linéaire entre milieux
  d'années. Nature `projection` pour les taux de la projection du COR (à partir de 2025), `estime` pour le taux
  moyen observé 2002-2025 (paquet 2012 : moyenne de période, pas le rythme annuel effectif).
* `apul.*` : montants **trimestriels** (annuel publié / 4, tableau 3.205). Jeu : aucune donnée après le départ,
  le moteur prend le sentier de référence (APUL exogènes de FIN-001).
* Natures permises dans `scenario_exogene` : `observe`, `scenario`, `projection`, `estime`, `sentier_reference`.

**`branches`**

* A10 de la NAF rév. 2 (`AZ`, `BE`, `FZ`, `GI`, `JZ`, `KZ`, `LZ`, `MN`, `OQ`, `RU`), regroupement des A17 des
  comptes trimestriels.
* Valeurs : valeur ajoutée, emploi en personnes physiques et rémunérations.
* `part_emploi_territoire` : part de chaque territoire dans l'emploi **salarié** régional de fin de trimestre.
  Mayotte n'y figure pas. Il s'agit d'une `simplification_de_jeu`.

**`segments`**

* `parts_dixiemes`, `parts_cinquiemes` : répartition pondérée des foyers du segment entre dixièmes de RFR par part.
* `part_energie_logement` : poste 045 de TF206, pondéré par ces parts.
* `part_utilisation_vehicules` : poste 072 de TF206, pondéré de même.
* `part_energie_fossile` : somme des deux postes, statut `estime`. C'est un majorant, qui comprend l'électricité
  et l'entretien des véhicules. FIN-001 le remplacera.

Les dixièmes de RFR par part sont assimilés aux déciles de niveau de vie de l'enquête.

**Paquet 2012** (`validation/paquets/2012/`, hors de `data/jeu/`)

* `macro.json` : millésime 2012 et `trimestre_depart` 2012T4 (départ en janvier 2013). Les segments sont ceux de
  `menages.json` de 2024 (biais déclaré). Le paquet 2020 a le sien (`validation/paquets/2020/macro.json`,
  millésime 2020, `trimestre_depart` 2020T4, départ en janvier 2021 ; ADR 0005-A1, point 5), même constructeur.
* `population_ir.json` (`format: "france2027.population_ir"`) : indices de revenu nominal de 2012 sur 2020,
  calculés sur les sommes annuelles des comptes trimestriels des ménages (S14).
  * `salaires` : D11 reçus. Le fichier donne aussi `indice_par_salarie`.
  * `pensions` : D621 + D622 reçues, qui comprennent le chômage et les indemnités journalières.
  * `autres` : B2 de S14A, plus D41, D42, D44 et D45 reçus.

  Chaque indice cite ses séries. La population de 2020 est celle d'ADR 0005, à savoir `validation/donnees/2020` et
  `validation/paquets/2020/params.json`, ramenée aux revenus de 2012 ; la législation est celle de l'IR de 2012
  (`params/millesimes/2012/`, champ `regle` ; ADR 0005-A1, point 1). Le biais déclaré figure dans le fichier.
  `econometre` a retenu l'indice agrégé (`C1-recalage-et-tirages.md`, § 4).

#### Données de calage de MAC-001, FIN-001 et TRA-001 (J1-C1-3b, `data-engineer`)

Natures des valeurs (chaque valeur porte la sienne) : `observe`, `derive` (calcul comptable sur des valeurs
publiées), `estime` (hypothèse de forme ou proxy, méthode écrite à côté), `projection`, et pour les `null` :
`sentier_reference`, `a_relever` (la source existe mais le pipeline ne la lit pas : PDF, site fermé aux agents ; un
humain ou l'économiste de la fiche relève la valeur), `non_publie` (aucune source ouverte), `non_isole` (la grandeur
est comprise dans une autre ligne publiée). `null` n'est jamais un zéro ; le check refuse un `null` sans l'une de
ces quatre natures, et une valeur avec l'une d'elles.

**Sources intermédiaires ajoutées**

| Table | Colonnes | Fichier figé |
| --- | --- | --- |
| `eurostat/tes` | `annee`, `flux` (`TOTAL`, `DOM`, `IMP`), `ligne`, `colonne`, `valeur` (M€) | `naio_10_cp1700`, France, 2012 et 2022 |
| `eurostat/dette_detenteurs` | `annee`, `detenteur` (secteur ESA), `valeur` (M€) | `gov_10dd_ggd`, France, 2019 à 2025 |
| `cor/retraites` | `debut`, `fin`, `croissance_annuelle` | rapport annuel 2026, tableau 2.1 |
| `dgfip_is/benefice_imposable` | `annee`, `taux`, `milliards` | DGFiP Statistiques n° 39, graphique 2 |
| `insee_comptes/apu_comptes` | `tableau`, `secteur`, `cote`, `rang`, `libelle`, `code`, `annee`, `valeur_milliards` | tableaux 3.201, 3.202, 3.205, 3.212 |
| `insee_comptes/impots` | `rang`, `libelle`, `niveau`, `annee`, `valeur_milliards` | tableau 3.217 |
| `insee_comptes/apu_fonctions` | `tableau`, `secteur`, `operation`, `fonction`, `annee`, `valeur_milliards` | tableaux 3.301, 3.302, 3.305, 3.306 |
| `insee_comptes/salaires_quantiles`, `insee_comptes/smic` | `annee`, `indicateur`, `euros` | séries longues EQTP08 et SMIC35 (jusqu'à 2023) |
| `insee_comptes/salaires_centiles` | `annee`, `centile`, `euros_mensuels` | Insee Première n° 2079, tableau complémentaire 3 (2024) |

**`coefficients`** (MAC-001), chaque entrée `{valeur, nature, methode, …}` :

* `contenus_importations` : `mu_C`, `mu_H`, `mu_I`, `mu_G`, `mu_GI`, `mu_X`. Tableau entrées-sorties symétrique
  de la dernière année publiée au plus tard au millésime (2022 pour le jeu, 2012 pour le paquet), 65 produits.
  `μ_u = (M_u + m·(I − A_d)⁻¹·f_u) / F_u` : importations directes de l'emploi `u`, plus importations intermédiaires
  induites par sa part intérieure, sur l'emploi total aux prix d'acquisition. `mu_C` (P3_S14 + P3_S15) et `mu_X`
  (P6) sont `derive` ; `mu_I`, `mu_GI` (FBCF de tous les secteurs, non ventilée), `mu_H` (FBCF en produits de la
  construction, aux prix de base) et `mu_G` (dépense de consommation des APU, et non leurs seuls achats) sont
  `estime`. Le choix de base pour `mu_G` revient à `eco-macro`.
* `part_revenus_distribues` (`AUT`, `derive`) : (D41 + D42 + D44 + D45 reçus par les ménages + B2 de S14A) /
  (B2 de S11 + S12 + B2 de S14A), au trimestre de départ.
* `parts_detention_dette` : `menages`, `entreprises`, `reste_du_monde`, dernière fin d'année publiée au plus tard au
  départ (2025). `menages` comprend les sociétés non financières (majorant), `entreprises` les sociétés financières.
  Paquet 2012 : `null`, `non_publie` (ventilation publiée pour la France à partir de 2020).
* `rho_cal` (`derive`) : `variation_stocks / pib_valeur` de `comptes_depart`.

`tableau_entrees_sorties` porte, pour chaque emploi final, le total, les importations directes et indirectes, et le
contrôle : la somme des importations induites par les six emplois finals égale les importations (à 10⁻⁴ près).

**FIN-001** (dans `etat_depart`). Montants **annuels**, en euros, au niveau du départ : structure de la dernière
année annuelle publiée au départ (2025 pour le jeu, 2012 pour le paquet), multipliée par
`4 × total trimestriel de départ / total annuel de cette année` (un facteur pour les recettes, un pour les dépenses,
dans `finances_publiques`). Ainsi `Σ / 4` égale exactement `comptes_depart.administrations.total_recettes` et
`total_depenses` ; les arrondis vont à `autres_prelevements` et à `depenses.autres.ecart_consolidation`.

* `recettes_observees` : `tva` (D211), `csg`, `is` et `ir` (avant crédits d'impôt), `accises_energetiques` (TICPE,
  TICGN, autres taxes sur l'énergie ; hors TICFE), `cotisations_sociales` (effectives), `composante_carbone`
  (`null`, `non_isole` : comprise dans les accises), `autres_prelevements` (total des recettes − lignes).
* `assiettes_legales` :
  * `csg.activite`, `csg.remplacement`, `csg.patrimoine` : `null`, `a_relever` (REPSS, PDF) ;
  * `tva.taux_normal` : `null`, `a_relever` (Trésor-Éco n° 371, inaccessible aux agents) ;
  * `is.taux_normal`, `is.taux_reduit` : bénéfice imposable à 25 % et à 15 % (DGFiP, 2024) × facteur des recettes
    depuis 2024, `derive` ; paquet 2012 : `null`, `non_publie` (série publiée depuis 2018) ;
  * `carbone.emissions_tonnes_co2` : `null`, `a_relever`.
* `depenses[θ][k]`, θ ∈ {`remunerations`, `achats`, `investissement`, `pensions`, `transferts_actifs`, `autres`,
  `interets`}, k ∈ {`apuc`, `asso`, `apul`, `ecart_consolidation`} :
  * `remunerations` = D1 ; `achats` = P2 + D632 ; `investissement` = acquisitions moins cessions d'actifs non
    financiers ; `pensions` = D62 des fonctions 10.2 et 10.3 ; `transferts_actifs` = D62 − pensions ;
    `autres` = D3 + D7 hors D73 + D9 + D29 + D4 hors D41 + D5 ; `interets` = D41 ;
  * `apuc` = tableau 3.202 (État et ODAC), `asso` = 3.212, `apul` = 3.205 ; `ecart_consolidation` = APU
    consolidées − somme des sous-secteurs (flux internes, sans répartition inventée).
* `transferts_internes[k]` : `verses` (D73 versés) et `recus` (D73 hors D733 + D733 reçus) ; leurs sommes sont égales
  (contrôle à 0,5 %).
* `depense_chomage` : D62 de la fonction 10.5 des APU.
* `finances_publiques.apul` : dépenses et recettes des APUL au départ, capacité de financement publiée de l'année.
* `segments[].part_consommation_taux_normal` : `null`, `part_consommation_taux_normal_statut: "a_relever"`. La table
  poste de consommation → taux de TVA revient à `eco-fiscalite`.

**`tranches_salaires`** (TRA-001)

Convention (relais du manager, la même pour les barèmes d'`eco-fiscalite`) : les bornes sont des multiples du
**Smic horaire brut** de l'année, rapporté au salaire horaire brut. Faute de salaires horaires bruts publiés par
centile, le rapport est estimé par celui du salaire net annuel en équivalent temps plein au Smic net annuel
(35 heures) de la même année (`estime`) : il suppose un taux de cotisations salariales uniforme le long de la
distribution.

* Bornes : 0 ; 1,0 à 2,0 par pas de 0,1 ; 2,25 ; 2,5 ; 2,75 ; 3,0 ; 3,25 ; 3,5 ; tranche ouverte (18 tranches). Le
  check exige au moins 1,0, 1,3, 1,6, 2,0, 2,5 et 3,5.
* Par tranche : `borne_basse_smic`, `borne_haute_smic` (`null` pour la dernière), `salaire_moyen_smic`,
  `part_emploi` (EQTP), `part_masse_salariale`, `part_non_qualifies` (`null`, `non_publie` : aucune source ouverte
  ne croise tranche de salaire et qualification ; le contrôle R2 de TRA-001 n'est pas calculable).
* Année : dernière année des séries longues au plus tard au millésime (2023 pour le jeu, 2012 pour le paquet).
* Méthode : centiles 5 à 99 de 2024 (Insee Première n° 2079) recalés sur D1, Q1, D5, Q3, D9, C95 et C99 de l'année
  par un rapport interpolé linéairement entre ancres ; répartition linéaire entre centiles ; les 5 % du bas au 5e
  centile ; le 1 % du haut à la moyenne qui ferme la moyenne publiée.
* Champ : salariés du privé, apprentis et stagiaires compris, hors agriculture et particuliers employeurs.
* Contrôles : sommes des parts à 1, `Σ part_emploi × salaire_moyen_smic` = `salaire_moyen_smic` publié, chaque
  moyenne dans sa tranche, tranches contiguës.

#### `macro.json` version 2 : ce que lit le moteur (J1-C1-4, `dev-moteur`, contrat figé pour `data-engineer`)

`version_format` passe à **2**. Le moteur lit `macro.json` en 4e argument facultatif de `Donnees` (WASM : 4e
argument de `chargerDonnees` ; Python : `macro=` nommé) ; sans lui, la partie n'a pas de cœur macro (comportement
du J0 et des fixtures). Il refuse la version 1 (`DONNEES_INVALIDES`, « version_format 2 attendu »).

**Blocs lus.** Le moteur lit `millesime`, `trimestre_depart`, `historique_initial`, `scenario_exogene`, `branches`,
`segments`, `tranches_salaires.tranches` et le nouveau bloc **`coeur`**. Les autres blocs (`etat_depart` de la v1,
`comptes_depart`, `raccords`, `coefficients`, `tableau_entrees_sorties`, `finances_publiques`, `sources`, `unites`)
restent pour `make data-check` et l'affichage ; le moteur les ignore. Dans `coeur`, toute clé inconnue ou manquante
est refusée. Nombres JSON simples (aucun `{valeur, nature}` dans `coeur`) : la nature et la méthode de chaque
valeur vont dans `sources`, clé `champ: "coeur.<chemin>"`. Montants et volumes **trimestriels**, **non arrondis**.
**Règle d'écriture des flottants de `coeur`** (décision du manager) : chaque flottant est écrit dans sa
représentation la plus courte qui se relit à l'identique (`repr` d'un `float` Python, `Display` d'un `f64` Rust),
jamais arrondi à un nombre fixe de décimales : le moteur vérifie I4 en `t0` à 10⁻⁹ près du PIB, ce qu'un arrondi à
10⁻⁸ de `rho_cal` ne permet pas. Le test du moteur sur I4 en `t0` relit les valeurs ainsi écrites.

```json
{"coeur": {
  "etat": {"pib_volume": [0, 0, 0, 0], "pib_valeur": [0, 0, 0, 0], "consommation": 0,
           "investissement_menages": 0, "investissement_entreprises": 0, "exportations": 0, "importations": 0,
           "prix_hors_taxes": [0, 0, 0, 1], "prix_consommation": [0, 0, 0, 1], "prix_etrangers": 1,
           "salaire_moyen": [0, 0], "chomage_taux": [0, 0], "emploi_salarie_marchand": 0, "emploi_non_salarie": 0,
           "emploi_public": [0, 0], "population_active": [0, 0], "achats_publics_volume": 0,
           "investissement_public_volume": 0, "excedent_brut_exploitation": 0,
           "patrimoine_financier_net": {"menages": 0, "entreprises": 0, "administrations": 0, "reste_du_monde": 0},
           "dette_apu": 0, "solde_apu": [0, 0, 0, 0], "prime_de_risque": 0},
  "ebe_precedent": 0,
  "contenus": {"mu_c": 0, "mu_h": 0, "mu_i": 0, "mu_g": 0, "mu_gi": 0, "mu_x": 0},
  "mu_p": 0, "part_revenus_distribues": 0, "rho_cal": 0,
  "taux_epargne_depart": 0, "taux_epargne_reference": 0,
  "calage": {"ecart_consommation_apu": 0, "ecart_investissement_apu": 0, "ecart_ebe": 0, "delta_cal": null,
             "taux_employeur_publie": 0, "remuneration_publique_par_tete": 0, "part_salaire_brut_public": 0},
  "finances": {"taux_salarie_marchand": 0, "taux_salarie_public": 0, "taux_tva": 0, "taux_accises": 0,
               "impots_production": 0, "subventions": 0, "pensions": 0, "transferts": 0, "taux_apparent": 0,
               "parts_detention": {"menages": 0, "entreprises": 0, "reste_du_monde": 0},
               "capacite_financement_apu": 0}}}
```

**`coeur.etat`** : `EtatMacro` de MAC-001 en `t0 = trimestre_depart`, sans `trimestre` (c'est `trimestre_depart`)
ni les deux champs que le moteur calcule (`revenu_disponible_pondere`, `log_taux_employeur_tranches`). Listes du
plus ancien au plus récent ; listes de 4 : `t0 − 3` à `t0` ; listes de 2 : `t0 − 1` et `t0`.

| Champ | Unité | Définition |
| --- | --- | --- |
| `pib_volume` | euros de `t0` | `Y`, volume chaîné ramené au niveau de `t0` |
| `pib_valeur` | euros | PIB en valeur ; `pib_valeur[3] = pib_volume[3]` |
| `consommation`, `investissement_menages`, `investissement_entreprises`, `exportations`, `importations` | euros de `t0` | `C` (P3 des ménages et ISBLSM), `I^h`, `I^f` (FBCF des SNF et SF, EI comprises hors logement), `X`, `M` en `t0` |
| `prix_hors_taxes` | indice | déflateur de `Y^m`, 1 en `t0` |
| `prix_consommation` | indice | déflateur de `C`, 1 en `t0` |
| `prix_etrangers` | indice | déflateur des importations, 1 en `t0` |
| `salaire_moyen` | euros par tête | `W` : salaire brut **trimestriel** par salarié des branches marchandes (D11 / emploi salarié marchand) |
| `chomage_taux` | part | `U` |
| `emploi_salarie_marchand`, `emploi_non_salarie` | personnes | `N^m`, `N^ns` en `t0` |
| `emploi_public` | personnes | `N^pub` |
| `population_active` | personnes | `PA = (N^m + N^pub + N^ns) / (1 − U)` en `t0` (I7) |
| `achats_publics_volume`, `investissement_public_volume` | euros de `t0` | `G^ach` (P2 + D632 des APU), `G^inv` (P51 des APU) |
| `excedent_brut_exploitation` | euros | `EBE_{t0}` des sociétés et EI (B2 + B3 de S11, S12 et S14A) |
| `patrimoine_financier_net` | euros | patrimoines financiers nets en fin de `t0`, quatre secteurs (somme nulle à 10⁻⁹ du PIB près) |
| `dette_apu` | euros | dette de Maastricht en fin de `t0` |
| `solde_apu` | euros | capacité de financement des APU, `t0 − 3` à `t0` |
| `prime_de_risque` | part | OAT − Bund à 10 ans, moyenne de `t0` |

**Autres clés de `coeur`**

* `ebe_precedent` (euros) : `EBE_{t0−1}`, même champ que `excedent_brut_exploitation` ; il fait `AUT_{t0} = α EBE_{t0−1}`.
* `contenus` : `μ` de MAC-001, section 6, valeurs de `coefficients.contenus_importations`. `mu_g` est **sur la base
  des achats publics `G^ach`** : c'est `coefficients.contenus_importations.mu_G_achats`
  (`μ_G^ach = μ_G^{P3} × consommation_apu / G^ach`, conversion tranchée par `eco-macro` en J1-C1-M3, environ
  0,242), jamais le `mu_G` de la v1.
* `mu_p` (part) : `μ_P` de MAC-001, section 1, part des consommations intermédiaires importées dans les coûts de la
  production marchande (TES, même année que les contenus). **Absent de la v1.**
* `part_revenus_distribues` : `α_AUT`, valeur de la v1. `rho_cal` : `ρ^cal` **recalculé à pleine précision**, tel
  que `(C + I^h + I^f + G^cons + G^FBCF + X − M) / (1 − ρ^cal) = Y` en `t0`.
* `taux_epargne_depart` (part) : `s̄_0`, taux d'épargne des ménages au départ (valeur de
  `comptes_depart.taux_epargne_menages`). `taux_epargne_reference` (part) : `s̄^{2017}`, taux d'épargne de
  l'ensemble des ménages dans la source des taux par cinquième de MAC-001 (même source que `s_q`). **Absent de la
  v1.** Donnée observée (Insee) : elle vit dans `macro.json` avec sa source, pas dans `params/`.
* `calage` (ADR 0003-A8, points 6 et 8 ; valeurs de `t0`, volumes = valeurs puisque les prix valent 1) :
  * `remuneration_publique_par_tete` (euros par tête) : `w^pub_0` = D1 des APU / `N^pub` ;
  * `part_salaire_brut_public` (part) : D11 / D1 des APU ;
  * `ecart_consommation_apu` : P3 des APU − `w^pub_0 N^pub` − `G^ach` ;
  * `ecart_investissement_apu` : FBCF des APU publiée dans l'identité du PIB − `G^inv` (0 si c'est la même) ;
  * `taux_employeur_publie` (part) : `τ^pub`, cotisations employeurs (D12) des branches marchandes / masse
    salariale brute marchande (`W N^m`) ;
  * `ecart_ebe` : `EBE_{t0}` publié − [`pib_valeur − (D1 des APU + ecart_consommation_apu) − W N^m (1 + τ^pub) −
    (impots_production − subventions)`] (le crédit sur salaires vaut 0 en `t0` tant que FIS-006 n'est pas branché) ;
  * `delta_cal` : `δ^cal` de TRA-001, `null` tant que les barèmes de FIS-006 ne sont pas validés (le moteur le lit
    comme 0 sans barèmes et refuse `null` avec barèmes).
* `finances` (grandeurs du départ pour le fournisseur « FIN-001 non branché », montants **trimestriels**) :
  * `taux_salarie_marchand`, `taux_salarie_public` (parts) : cotisations salariales et CSG sur salaires / salaires
    bruts, marchands et publics ;
  * `taux_tva` : TVA sur la consommation des ménages / consommation hors TVA ; `taux_accises` : accises
    énergétiques / consommation hors taxes ;
  * `impots_production` (D29 + D21 hors TVA, versés par les entreprises), `subventions` (D3 reçues) ;
  * `pensions` (D62 des fonctions 10.2 et 10.3, `/ 4`), `transferts` (autres D62 et D63 aux ménages, `/ 4`) ;
  * `taux_apparent` (part, annuel) : valeur de la v1 ;
  * `parts_detention` : `coefficients.parts_detention_dette`, somme 1 ;
  * `capacite_financement_apu` : B9 des APU en `t0` (égal à `etat.solde_apu[3]`).

**Blocs existants lus par le moteur**

* `scenario_exogene` : pour chaque trimestre, `demande_mondiale.croissance` et `prix_etrangers.croissance` (part
  ou `null` de nature `sentier_reference` : le moteur prend `g_A/4 + g_PA,t` et `π^e` aux valeurs centrales),
  `population_active` (personnes, jamais `null`), `taux_allemand_10_ans` (part), `retraites_effectifs.indice`
  (`null` lu comme 1). Les autres identifiants sont ignorés. Au moins 52 trimestres.
* `historique_initial` : les six variables de `V_C2` par identifiant ; un trimestre est `observe` si toutes ses
  valeurs le sont. Le dernier point est `trimestre_depart`.
* `branches` : `id`, `valeur_ajoutee_euros`, `emploi` ; le moteur en tire les parts (affichage seulement).
* `segments` : ordre de `menages.json` ; le moteur lit `segment`, `parts_cinquiemes` (5 parts, somme 1) et la
  nouvelle colonne **`part_transferts`** (part du segment dans `finances.transferts`, somme 1 sur les segments ;
  **absente de la v1**). Les parts `ω^sal_s`, `ω^pen_s`, `ω^aut_s` ne sont pas dans `macro.json` : le moteur les
  calcule sur la population (`salaires_declarant*`, `pensions_declarant*`, `autres_revenus_nets_euros`, colonne
  `segment`, pondérées par `poids`, sommées dans l'ordre des foyers).
* `tranches_salaires.tranches` : `borne_basse_smic`, `borne_haute_smic` (`null` pour la dernière),
  `salaire_moyen_smic` (`r_k`), `part_emploi` (`n_k`), `part_masse_salariale` (`m_k`) ; sommes à 1 à 10⁻⁶ près.

**Contrôles du moteur au chargement** (`DONNEES_INVALIDES`, message qui nomme la clé) : indices de prix égaux à 1
en `t0` ; `pib_valeur[3] = pib_volume[3]` ; I7 en `t0` ; `rho_cal < 1` ; parts de tranches et de segments ; I4 en
`t0` à 10⁻⁹ près ; historique qui finit à `trimestre_depart` ; scénario consécutif depuis `trimestre_depart + 1`.

### Sauvegarde, version de format 2

Même enveloppe qu'au J0 (magique, `version_format` = 2, zlib de postcard). Le journal range des
`CommandeValidee` (commande et prix) ; l'instantané est l'`Etat` v2 à 21 sections. **A5, point 3** : la section 19
s'appelle `cartes` et se remplit ; `ChoisirOption` et les champs ajoutés à `Prix` changent la disposition, qui reste
la v2 jusqu'à la fusion du J1 sur `main` (A4a, point 15) ; `partie_j0_v2.sav` est régénérée par EV-M1. Une sauvegarde de version 1
est refusée (`VERSION_INCOMPATIBLE`), sans migration avant la bêta. Le rejeu compare aussi chaque prix recalculé
au prix rangé (`REJEU_DIVERGENT` au premier écart).

### Socle des cartes (ADR 0003-A5)

Section fixée par l'architecte. `data-engineer` (EV-D) tient la partie « `evenements.json` » à jour avec son
constructeur ; `dev-moteur` (EV-M1) précise les formes de sortie sans changer leurs clés.

**`evenements.json`** (`format: "france2027.evenements"`, `version_format` 1) : 5e fichier du paquet, inclus dans
son empreinte (en fin de la forme hachée), lu en octets. Constructeur `evenements`
(`pipeline/build/evenements.py`), depuis `content/evenements/<ensemble>/*.yaml` et `content/decrets/*.yaml`.

```json
{"format": "france2027.evenements", "version_format": 1,
 "ensemble": {"id": "demo", "max_par_mois": "jeu.evenements.max_par_mois",
              "priorites": ["e4", "e4_k3", "e2"], "capacites": ["socle.evenements", "crise.k3_absente"]},
 "cartes": [
  {"id": "e2", "categorie": "evenement", "chaine": "ministre",
   "entree": {"exige": ["socle.evenements"], "facultatif": []},
   "declencheur": {"type": "tirage_mensuel", "condition": {"tous": []}, "probabilite": "jeu.…",
                   "cle_tirage": "e2", "par_objet": false, "occurrences": "une_par_partie", "objet": null,
                   "delai_min_mois": null, "report": "si_condition_tient"},
   "issues": null,
   "contexte": [{"nom": "sujet", "type": "variable", "source": "tirage.enumeration", "genre_entite": null,
                 "valeurs": ["conflit_interets", "cumul_fonctions"], "cle_tirage": "e2/sujet", "differe": false}],
   "options": [{"id": "soutenir", "cle_ordre": null, "si_issue": null, "disponible_si": null,
                "cout": {"capital_politique": "jeu.…"}, "repli": false, "effets": [], "suites": [], "recit": false}],
   "ordre_options": "fixe",
   "statu_quo": "enquete"}]}
```

* `cartes` : triées par `id` (ordre des octets) ; `id` unique, ASCII minuscule. `categorie` : `evenement` ou
  `decret` (ajouts en fin). Les conditions, effets, suites et issues gardent la forme du schéma des cartes
  (`schemas/`, EV-S), sans les champs de documentation.
* **Aucun champ de texte ni de documentation** : `textes`, `intention`, `symetrie`, `emprunt_au_genre`,
  `lecture_publique`, `limites`, `questions`, `note`, `etiquette`, `statut`, `valide_par` restent dans les YAML. Les
  clés de texte suivent la convention d'ADR 0008 (`evenements.<id>.titre`, `.options.<option>`,
  `.simplification`).
* **Aucun nombre** hors de `version_format` : toute valeur est un identifiant de `params/` (nature `jeu`), résolu
  et contrôlé au chargement (unité selon l'usage : A5, point 9).
* `cle_tirage` : chaîne unique dans l'ensemble ; `par_objet: true` quand le moteur ajoute `/<objet>`.
* `differe` : `true` pour une source de contexte qui demande une prévision (`prevision.*`,
  `ecart.trajectoire_solde`) ; jamais dans une condition.
* `statu_quo` : id d'option, ou objet `{"<issue>": "<option>"}` pour une carte à issues.
* `ensemble.capacites` : capacités déclarées de la partie (`regles.yaml`) ; le moteur refuse une capacité qu'il ne
  sert pas, et `crise.k3` avec `crise.k3_absente`.
* Un ensemble vide (`"priorites": [], "cartes": []`) est valide : fixtures de test.
* `make data-check` : schéma, contrôles du chargeur reproduits (paramètres, unités, cycles, clés, `statu_quo`),
  `ALERTE` pour une carte au statut autre que `valide`, constructions déterministes, taille ≤ 0,3 Mo.

**`VueJoueur.cartes`** :

```json
{"en_attente": [
   {"id": "e2", "categorie": "evenement", "occurrence": 4, "mois": 5, "objet": null, "issue": null,
    "origine": null,
    "contexte": [{"nom": "ministre", "type": "entite", "valeur": {"genre_entite": "personnage", "id": "…"},
                  "differe": false},
                 {"nom": "solde_prevu", "type": "taux", "valeur": null, "differe": true}],
    "options": [{"id": "soutenir", "recit": false, "repli": false, "effets_interface": []},
                {"id": "enquete", "recit": false, "repli": false, "effets_interface": []}],
    "choix": null}],
 "marqueurs": [{"id": "affaire_ouverte", "origine": {"id": "e2", "occurrence": 4}, "debut": 6, "fin": 9,
                "objet": null, "cout_a_echeance": null, "probabilite_mensuelle": 0.083}],
 "engagements": [{"decret": "d2", "option_engagee": "…", "echeance": 5, "origine": {"id": "e9", "occurrence": 3}}],
 "historique": [{"id": "e1", "categorie": "evenement", "occurrence": 1, "mois": 1, "objet": null, "issue": null,
                 "option": "etude"}]}
```

* `en_attente` : cartes affichées à l'indice courant, par `occurrence` ; `options` : options **disponibles**, dans
  l'ordre d'affichage, sans présélection ; `effets_interface` : effets `interface.*` de l'option, avec leurs
  arguments ; `choix` : option déjà choisie dans la file, sinon `null`.
* Valeurs de contexte : types d'ADR 0008, point 3.3, plus `variable` (chaîne) ; une valeur différée vaut `null`
  ici et se lit par `contexteCarte`.
* `marqueurs` : `cout_a_echeance` (entier, ou `null`) est le coût débité à la fin si la condition du marqueur n'est
  pas remplie ; `probabilite_mensuelle` (`part`, ou `null`) est celle de la suite en fenêtre liée au marqueur
  (`affaire_ouverte`), pour que le risque se lise (§9.1 de `systeme.md`).
* Prix des options : `prix({"type": "ChoisirOption", …})`, jamais dans la vue.

**`VueJoueur.faits`** (A5, point 8) :

```json
[{"mois": 1, "type": "carte.choix", "objet": "e1#1",
  "valeurs": [{"nom": "categorie", "type": "variable", "valeur": "evenement"},
              {"nom": "carte", "type": "variable", "valeur": "e1"},
              {"nom": "option", "type": "variable", "valeur": "etude"}]},
 {"mois": 7, "type": "texte.issue", "objet": "t3",
  "valeurs": [{"nom": "nature", "type": "variable", "valeur": "TexteBudgetaire"},
              {"nom": "issue", "type": "variable", "valeur": "adopte"},
              {"nom": "ecart_voix", "type": "entier", "valeur": 12}]}]
```

* `mois` : indice où le fait devient public. Tri : `mois`, rang du `type` dans la liste fermée d'A5 (point 8 :
  `carte.choix`, `texte.issue`, `texte.non_depose`, `texte.decision_cc`, `censure.vote`, `ministre.depart`,
  `ministre.nomination`, `mobilisation`, `crise.ouverture`, `crise.issue`, ajouts en fin), puis `objet`. Les
  valeurs de chaque type sont dans le tableau d'A5, point 8.
* Calculée à la lecture depuis les sections publiques ; jamais rangée dans l'état. Un type dont la source n'est pas
  encore codée est absent.

## Hôte (ADR 0007 et ADR 0010)

Section fixée par l'architecte. Formes que l'hôte (`web/src/hote/`, `web/src/partage/`) écrit, lit ou met dans
une URL. Le moteur n'en voit que la graine, après `normaliserGraine`. Toute modification passe par un amendement
de l'ADR 0010, avec la revue de `neutralite` pour ce qui sort dans une URL ou sur une carte.

### Code de partie

`<S>-<N>-<GGGG>-<GGGG>`, par exemple `B28-7-0000-01ZB`. Forme canonique :
`^([A-Z][A-Z0-9]{1,3})-([1-9][0-9]{0,5})-([0-9A-HJKMNP-TV-Z]{4})-([0-9A-HJKMNP-TV-Z]{4})$`.

* `S` : code de scénario de la liste fermée du build (`web/src/partage/scenarios.ts`). `B28` ↔ `budget2028`.
  Un code inconnu fait rejeter le code.
* `N` : numéro de build de `/v/N/` (ADR 0007, point 3.1), entier de 1 à 999 999.
* Graine : texte canonique de D5 (ADR 0003). La saisie manuelle est tolérante (casse, espaces, règles de
  `normaliserGraine`) ; l'affichage et les URL sont toujours canoniques.

### Lien de défi

`<site>/v/<N>/#/defi/<code>[/<bilan>]`, où `<site>` est une constante du build. Le fragment entier (de `#` à la fin)
fait **au plus 80 caractères** et suit exactement :
`^#/defi/<code canonique>(?:/1[0-9A-HJKMNP-TV-Z]+)?$`. Tout écart fait rejeter le lien en entier, sans afficher son
contenu (ADR 0010, point 3.5). Le `N` du code est égal au `N` du chemin ; sinon, rejet.

### Bilan annoncé (`<bilan>`, version 1)

* **Octets** : `o_0 = 16 × issue + mois`, où `issue` vaut 0 (mois 12 atteint) ou 1 (défaite K1) et `mois` va de 0 à
  12. Puis, pour chaque indicateur de `BILAN_V1` dans l'ordre, un entier signé de 16 bits en complément à deux,
  gros-boutiste :
  * unité `part` : `Math.round(valeur × 10 000)`, soit des centièmes de point. L'opération est exacte et identique
    dans tous les moteurs JavaScript. La valeur est bornée à [−32 767, 32 767] ;
  * ressource entière : la valeur, bornée de même ;
  * `−32 768` : indicateur pas encore publié.
* `BILAN_V1` (au plus 6 identifiants, fixés par le directeur de jeu) : identifiants du tableau « Variables publiées »
  ou ressources de `VueJoueur`, lus au dernier mois dans les publications **publiées**. Aucune autre source n'est
  permise.
* **`BILAN_V1` = [`pib.croissance_annuelle`, `chomage.taux`, `prix.inflation`, `apu.dette_part_pib`]**, dans cet
  ordre, soit `n = 4` (annexe `j1-perimetre-demo.md` §12.2 ; ADR 0010-A1, point 3). Aucune ressource. Toute autre
  liste crée la version `2`.
* **Texte** : `1` (version), puis les octets en base 32 de Crockford (bits de poids fort d'abord, complétés par des
  zéros jusqu'à un multiple de 5, sans symbole de remplissage), puis 2 symboles de contrôle.
  * Contrôle : `c = (Σ_{i ≥ 0} (i + 1) × b_i) mod 1021` sur la suite `b = [1, o_0, o_1, …]`, écrit sur 10 bits.
  * Longueur exacte : `1 + ⌈8 × (1 + 2n) / 5⌉ + 2` symboles pour `n` indicateurs, soit **18 pour `BILAN_V1`**
    (`n = 4`) et 24 pour la borne `n = 6`. Le fragment le plus long fait alors 47 caractères, sous la borne de 80.
* **Rejet** : version inconnue, longueur inexacte, bits de remplissage non nuls, contrôle faux, `issue > 1`,
  `mois > 12`.
* Forme décodée, gardée dans l'en-tête de sauvegarde et le classement local :
  `{"version": 1, "issue": "mois_12", "mois": 12, "valeurs": [{"id": "pib.croissance_annuelle", "valeur": 80},
  {"id": "chomage.taux", "valeur": 734}, …]}`, où `valeur` vaut `null` pour `−32 768`.

### Graines des défis hebdomadaires et prédéfinis

* `semaine` : semaine ISO 8601 de la date UTC, `AAAA-Wss`. Elle est lue par `Hote.horloge`, jamais dans
  `web/src/moteur/`.
* Graine hebdomadaire : les 40 premiers bits, gros-boutistes, de
  `SHA-256("france2027 defi hebdo v1\n" + scenario + "\n" + semaine)`, où `scenario` est l'identifiant long
  (`budget2028`).
* Graine d'un défi prédéfini : les 40 premiers bits, gros-boutistes, de
  `SHA-256("france2027 defi predefini v1\n" + scenario + "\n" + id_defi)`.
* Vecteurs : `2026-W53` → `FH4B-M7XJ` ; `2027-W01` → `G4EX-9X8G` ; `2027-W19` → `Y47R-2GES` ; `2027-W24` →
  `4K7R-Z2Q9`. Les dates du 28 décembre 2026 au 3 janvier 2027 tombent en `2026-W53`, et le 4 janvier 2027 en
  `2027-W01`.

### `EnteteSauvegarde` (ADR 0007, point 2.2), champ ajouté

`"defi": null` ou
`{"nature": "lien" | "hebdo" | "predefini", "code": "B28-7-0000-01ZB", "bilan_annonce": {…} | null,
"semaine": "2027-W19" | null, "id_defi": "…" | null, "critere": "objectifs:dette_sous_seuil" | null}`.

C'est l'hôte qui le tient, hors du fichier du moteur. `critere` (ADR 0010-A1, point 2) est le critère de
classement choisi au début de l'essai, ou `null` si l'essai n'est rangé dans aucun classement.

### IndexedDB `france2027`, version 2

* `sauvegardes` et `meta` : sans changement (ADR 0007, point 2.1).
* `defis` (ajouté ; forme de l'ADR 0010-A1, point 2) : clé `cle = code + "|" + (semaine ou "-") + "|" + critere`.
  * `critere` (ASCII) : `objectifs:<id>[+<id>]`, les objectifs déclarés triés dans l'ordre des octets, ou
    `procedure:<id_defi>`. Les critères sont une liste fermée, en données. Aucun critère ne porte sur un indicateur
    seul ni sur une ressource.
  * Valeur :

    ```json
    {"cle": "B28-7-Y47R-2GES|2027-W19|objectifs:dette_sous_seuil", "nature": "hebdo",
     "code": "B28-7-Y47R-2GES", "semaine": "2027-W19", "id_defi": null,
     "critere": "objectifs:dette_sous_seuil", "prochain_numero": 4,
     "essais": [{"numero": 3, "issue": "mois_12", "mois": 12, "objectifs_declares": ["dette_sous_seuil"],
                 "reussi": true, "departage": [7], "bilan": {"…": "bilan décodé"},
                 "joue_le": "<date ISO lue par l'hôte>"}]}
    ```

  * `departage` : liste d'entiers, comparée dans l'ordre lexicographique, la plus petite d'abord (un critère où
    « plus grand vaut mieux » range l'opposé). `reussi` et `departage` sont rendus par `evaluerCritere`, qui ne lit
    que la `VueJoueur` du dernier mois et le journal.
  * **Classement calculé à la lecture**, jamais rangé : essais réussis par `departage` croissant, puis par `numero`
    décroissant ; puis les autres, par `numero` décroissant. `joue_le` ne sert qu'à l'affichage, jamais à l'ordre.
  * `bilan` : le bilan affiché à la fin de l'essai (forme décodée de `BILAN_V1`), pour la carte comparée seulement.
  * Au plus 100 essais par clé : au-delà, l'essai de plus petit `numero` est retiré.
  * Aucune version 2 n'a été publiée : cette forme remplace la précédente sans migration. Rien n'est envoyé.

### `versions.json` et `versions-anterieures.json`

Entrée par build `N` (ADR 0007, point 3.3) :
`{"n": 7, "version_jeu": "0.4.0", "version_format": 2, "empreinte_donnees": "…", "wasm": "f27_wasm_bg.<hash>.wasm",
"publiee_le": "2027-05-04"}`.

* `wasm` (ajouté) : nom haché du `.wasm` servi.
* Deux builds sont **compatibles** pour un défi si et seulement si `wasm` et `empreinte_donnees` sont égaux
  (ADR 0010, point 3.3).
* Chaque build embarque `versions-anterieures.json`, avec les entrées 1 à `N`, lui compris.
