# Licences

Tenu par `conformite`. Une source ou une dépendance sans licence vérifiée ne peut pas être fusionnée.

## Code repris

| Élément | Licence | Mention | Vérifié le |
| --- | --- | --- | --- |
| Europe-Civilization (`third_party/europe-civilization/`), commit 3172d78 | MIT | © Andrej Karpathy (usaciv, moteur et graphismes), © Mathieu Astruc et contributeurs (adaptation européenne) | 2026-12-13 |

## Données

Voir `docs/spec/70-licences.md` et `docs/spec/02-elasticites-et-sources.md`. Points ouverts : limites
GISCO (© EuroGeographics) à remplacer par IGN Admin Express pour la France ; conditions DVF ;
OpenFisca (AGPL) gardé hors du code du jeu.

## Dépendances

À compléter par `devops` (`cargo deny`, `pip-licenses`, `license-checker`). Les licences ci-dessous sont celles
déclarées dans les métadonnées des paquets installés ; `conformite` les vérifie (T3). Les dépendances
transitives seront contrôlées par outil (`license-checker`, `cargo deny`) en CI.

### Web (`web/package.json`, dépendances directes)

| Paquet | Version | Licence | Usage |
| --- | --- | --- | --- |
| preact | 11.3.0 | MIT | Interface |
| @preact/signals | 2.12.0 | MIT | État réactif |
| vite | 8.4.2 | MIT | Construction (dev) |
| @preact/preset-vite | 2.10.6 | MIT | Plugin Vite (dev) |
| typescript | 6.0.3 | Apache-2.0 | Compilation (dev) |
| eslint, @eslint/js | 10.17.0, 10.0.1 | MIT | Lint (dev) |
| typescript-eslint | 8.75.0 | MIT | Lint (dev) |
| globals | 17.15.0 | MIT | Lint (dev) |
| vitest | 5.1.2 | MIT | Tests unitaires (dev) |
| @playwright/test | 1.66.0 | Apache-2.0 | Tests navigateurs (dev) |
| @types/node | 22.x | MIT | Types (dev) |

### Python (dépendances du pipeline)

Ajoutées par `data-engineer` (T8, 2026-12-13) ; licences lues dans les métadonnées PyPI et dans le fichier
`LICENSE` du paquet installé. À confirmer par `conformite`.

| Paquet | Version | Licence | Usage |
| --- | --- | --- | --- |
| pyarrow | 26.0.1 | Apache-2.0 | Intermédiaires Parquet du pipeline (`data/interim/`) |
| xlrd | 2.0.2 | BSD-3-Clause (© Stephen John Machin, Lingfo Pty Ltd) et licence BSD de même nature pour une partie ancienne (© David Giffin) | Lecture des tableaux `.xls` de l'IRCOM |
| numpy | 2.5.5 | BSD-3-Clause (paquet) ; la roue déclare `BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0` pour les composants embarqués (OpenBLAS compris, BSD-3-Clause) | Tirage et calage de la population synthétique (`pipeline/population/`, data-scientist, J0-T9, 2026-12-14) |

### Python (groupe dev)

| Paquet | Version | Licence | Usage |
| --- | --- | --- | --- |
| maturin | 1.16.0 | MIT OR Apache-2.0 | Construction du module Python du moteur (dev) |

### Outils Rust installés (hors dépôt, non redistribués)

| Outil | Version | Licence (déclarée) | Usage |
| --- | --- | --- | --- |
| cargo-deny | 0.22.3 | MIT OR Apache-2.0 | Contrôle des licences Rust |
| wasm-bindgen-cli | 0.2.130 | MIT OR Apache-2.0 | Liaisons WASM (version fixée par l'ADR 0003) |

## Vérification conformite (2026-12-13)

Tenue par `conformite`. Chaque ligne indique ce qui a été lu. « Non vérifié » = la page de licence n'a pas
pu être ouverte ou ne portait pas de licence : aucune licence supposée n'est notée comme vérifiée.

### Licence Ouverte 2.0 (socle des sources françaises)

- Texte lu le 2026-12-13 (dépôt officiel Etalab, `LO.md`, identique au PDF officiel
  https://static.data.gouv.fr/resources/licence-ouverte-2-0/20260909-072646/etalab-licence-ouverte-v2.0.pdf) :
  https://github.com/etalab/licence-ouverte/blob/master/LO.md
- Obligations : mentionner la source (a minima le nom du concédant) et la date de dernière mise à jour ; la
  mention ne doit ni conférer un caractère officiel à la réutilisation ni suggérer une caution du concédant ;
  ne pas induire en erreur sur le contenu, la source et la date. Usage commercial permis, redistribution des
  données dérivées permise. Compatible CC BY et ODC-BY.
- Conséquence pour le jeu : un écran « Sources » (Almanach) avec concédant, URL et date de mise à jour ;
  jamais de logo DGFiP, Insee ou IGN (voir aussi l'interdiction des logos Insee ci-dessous).

### Sources de données du J0

| Source | Page portant la licence (lue le 2026-12-13) | Licence | Obligations et restrictions | Verdict |
| --- | --- | --- | --- | --- |
| DGFiP, « L'impôt sur le revenu par collectivité territoriale (IRCOM) » | https://www.data.gouv.fr/datasets/limpot-sur-le-revenu-par-collectivite-territoriale-ircom (métadonnées via l'API data.gouv.fr du même jeu : licence `fr-lo`, organisation « Ministères économiques et financiers », dernière modification 2026-05-26 ; 22 fichiers 2004-2025, mise à jour annuelle) | Licence Ouverte (Etalab) ; l'identifiant `fr-lo` correspond à la version 1.0 sur data.gouv.fr, la 2.0 étant `lov2` | Mention de la source et de la date ; la version 1.0 est compatible avec la 2.0 (texte 2.0 lu, section « Compatibilité »). Le texte de la 1.0 n'a pas été relu : ses conditions (paternité et date) sont les mêmes à ma connaissance, à confirmer | OK sous conditions : mention et date ; relever dans le registre l'identifiant de licence exact du fichier retenu |
| DGFiP, statistiques nationales de l'IR (publication des statistiques de l'impôt sur le revenu) | Remplacé par les 16 classeurs d'impots.gouv.fr ci-dessous (ligne suivante) | Voir ligne suivante | Voir ligne suivante | Voir ligne suivante |
| DGFiP, 16 classeurs statistiques d'impots.gouv.fr : PAR_003 national (https://www.impots.gouv.fr/node/25518, `dgfip-ir-deciles-rfr-part`), taux marginal (node/25519, `dgfip-ir-taux-marginal`), 14 PAR_003 régionaux (node/25521 à 25534, `dgfip-ir-deciles-rfr-part-<région>`), source du pipeline `dgfip_ir_stats` ; extraits versionnés dans `validation/donnees/` | Mentions légales : https://www.impots.gouv.fr/mentions-legales, rubrique « Réutilisation de l'information et des liens » (lue le 2026-12-14 par conformite) : « Sauf mention explicite de propriété intellectuelle détenue par des tiers », les informations du site sont « proposées sous licence ouverte Etalab 2.0 ». Les pages des nœuds servent directement le classeur .xlsx (aucune page HTML, aucune mention de licence propre, ni dans le classeur lisible) : la licence du site s'applique donc, sans mention contraire | Licence Ouverte Etalab 2.0 : https://www.etalab.gouv.fr/licence-ouverte-open-licence/ (texte 2.0 lu pour l'IRCOM) | Libres reproduction, redistribution, adaptation, usage commercial, à condition de mentionner la paternité (source) et la date de dernière mise à jour. Les mentions légales n'imposent pas de formule propre. Exclusions : éléments graphiques et logo DGFiP (propriété de la DGFiP, copie et adaptation interdites) ; ne pas imbriquer les pages du site en iframe (sans objet : les données sont téléchargées) ; ne pas suggérer un aval de la DGFiP. Aucun contenu tiers signalé dans ces classeurs | OK sous conditions (les 16 classeurs : conforme). Mention exigée : « Source : DGFiP, statistiques de l'impôt sur le revenu (impots.gouv.fr), mise à jour du <date du classeur> » (ex. 07/04/2026 pour PAR_003 national), licence Etalab 2.0. Écran Sources : une ligne par classeur ou par lot, avec date. Aucun logo. Les extraits de `validation/donnees/` doivent garder la source dans leurs métadonnées |
| Insee, Filosofi (tableaux régionaux publiés) | Conditions générales Insee : https://www.insee.fr/fr/information/2008466 (« Mentions légales et crédits »). Page du produit consultée : https://www.insee.fr/fr/statistiques/7655475 (carreaux 200 m, Filosofi 2019) : elle ne porte pas de licence propre, seulement l'exigence d'un avis de licence, de la mention obligatoire, du titre du produit et de la date | Licence Ouverte 2.0 « sauf mention contraire » (Insee, page 2008466) | Source : « Source : Insee » + date de mise à jour ; titre du produit (Filosofi) ; interdiction de reproduire les logos et marques de l'Insee ; ne pas présenter de façon trompeuse | OK sous conditions pour la LO 2.0 générale ; la page exacte des tableaux régionaux n'a pas été ouverte (URL non fournie dans le registre) : à confirmer par `verificateur-sources` |
| IGN, Admin Express COG-CARTO | Métadonnées data.gouv.fr du jeu IGN : https://www.data.gouv.fr/datasets/admin-express-admin-express-cog-admin-express-cog-carto-admin-express-cog-carto-pe-admin-express-cog-carto-plus-pe (licence `lov2`, organisation IGN, dernière modification 2026-11-23). Pages IGN https://geoservices.ign.fr/adminexpress (redirige vers cartes.gouv.fr) et https://cartes.gouv.fr/rechercher-une-donnee/dataset/IGNF_ADMIN-EXPRESS : contenu non exploitable par l'outil (page applicative) | Licence Ouverte 2.0 | Mention : « IGN » + édition (date) du produit ; pas de logo IGN. Le COG-CARTO est une version généralisée, donc adaptée aux cartes de jeu | OK sous conditions : mention et date d'édition ; licence lue sur la métadonnée publique de l'éditeur, non sur la page cartes.gouv.fr (non lisible) |
| Natural Earth (pays voisins) | https://www.naturalearthdata.com/about/terms-of-use/ | Domaine public (« All versions of Natural Earth raster + vector map data found on this website are in the public domain ») | Aucune attribution requise (« Made with Natural Earth » facultatif). Certaines données de tiers (Washington Post, JRC, XNR, IMA) sont sous licence limitée à la création d'un fond de carte mondial : ne prendre que les couches culturelles de base (admin 0, côtes) | OK. Réserve : les frontières de Natural Earth contiennent des choix géopolitiques ; neutralité à consulter pour les tracés contestés (hors France) |
| France Stratégie, 2 publications : `france-strategie-pdv-dividendes-2020` (Point de vue, 20 oct. 2022, PDF strategie-plan.gouv.fr), `france-strategie-fiscalite-capital-3e-rapport-2021` (3e rapport du comité d'évaluation, copie DILA sur vie-publique.fr) ; `france-strategie-isf-2023` (même copie DILA) concernée par la même analyse | Mentions légales : https://www.strategie-plan.gouv.fr/mentions-legales (strategie.gouv.fr redirige en 301 vers ce domaine ; lue le 2026-12-14 par conformite, via lecture automatique de la page) : « les contenus de ce site sont proposés sous licence etalab-2.0 », sauf propriété intellectuelle de tiers signalée (photographies et illustrations de tiers) ; © Haut-commissariat à la Stratégie et au Plan 2026. La même page demande une autorisation préalable pour reproduire une page du site, avec la mention « Droits réservés » : cette clause vise la reproduction de pages, en tension avec la licence ; elle n'est pas lue comme restreignant la réutilisation de données. Vie-publique.fr (DILA) : page « Utiliser nos contenus » https://www.vie-publique.fr/utiliser-nos-contenus (licence Ouverte 2.0 ; source, date, contenu non altéré ; logos et marques Vie publique exclus) connue seulement par un résumé de moteur de recherche : la page et les mentions légales du site sont protégées par un contrôle JavaScript et n'ont pas pu être lues. Aucun avis de licence relevé dans les PDF eux-mêmes (non relu par conformite) | Licence Ouverte Etalab 2.0 (texte lu, voir plus haut) pour le site de France Stratégie ; non établie pour la copie vie-publique.fr | Mention : « Source : France Stratégie, <titre>, <date>, licence Ouverte 2.0 » avec date de publication ; ne pas suggérer l'aval de France Stratégie ; ne pas copier les graphiques ni le texte ; pas de logo. Les faits et chiffres bruts ne sont pas protégés en soi (seule la forme, l'expression, l'est) : quelques valeurs relevées sur un graphique, avec leur provenance, ne reproduisent ni le texte ni le graphique | Point de vue 2022 (PDF du site France Stratégie) : OK sous conditions (mention, date, pas de graphique ni de texte). 3e rapport 2021 et rapport ISF 2023 (copies vie-publique.fr) : OK sous conditions pour copier quelques valeurs avec provenance en citant l'URL officielle de France Stratégie et la copie DILA ; une reprise du texte ou des graphiques est refusée tant que la page « Utiliser nos contenus » n'est pas lue en entier |
| BCE, « Key ECB interest rates » (`bce-taux-directeurs`) | https://www.ecb.europa.eu/services/disclaimer/html/index.en.html (rubrique Copyright, lue le 2026-12-14) | Copyright BCE ; réutilisation libre sous conditions (pas la Licence Ouverte) | Citer la BCE comme source ; reproduire fidèlement ; indiquer toute modification (calcul, désaisonnalisation) ; pas de cadrage des liens ; noms et logos protégés. Aucune décision de réutilisation distincte pour les statistiques sur la page | OK sous conditions. Mention : « Source : BCE, taux directeurs, consulté le <date> » ; valeurs reprises sans logo |
| Insee, IPLA Notaires-Insee (`insee-ipla-indicateur`) | https://www.insee.fr/fr/information/2008466 (lue le 2026-12-14) ; page de l'indicateur sans licence | Licence Ouverte 2.0 sauf mention contraire | « Source : Insee » (et Notaires) + date de mise à jour ; sens non altéré ; pas de logo Insee | OK sous conditions ; la page BDM des séries n'a pas été lue : à confirmer par `data-engineer` à l'extraction (mention contraire éventuelle) |
| SDES, Sit@del2 séries mensuelles (`sdes-sitadel-series-mensuelles`) | https://www.data.gouv.fr/datasets/689c42f628fdf2cb0222b772/ (API, licence `fr-lo`, lue le 2026-12-14) | Licence Ouverte 1.0 (`fr-lo`) | Mention de la source (SDES) et de la date ; millésime et date d'extraction à consigner | OK sous conditions (mention, date) |
| DGFiP, DVF (`dgfip-dvf`) | https://www.data.gouv.fr/datasets/demandes-de-valeurs-foncieres (lue le 2026-12-14) ; texte LO 2.0 : https://www.etalab.gouv.fr/licence-ouverte-open-licence | Licence Ouverte 2.0 (`lov2`) + conditions d'utilisation | Mention source et date. Pas de réidentification indirecte des personnes (LPF R112 A-3) ; pas d'indexation par les moteurs de recherche externes. Au dépôt : ne jamais versionner les fichiers bruts (adresses, parcelles, dates), seulement des agrégats (indice, médiane par zone et mois, effectif minimal par cellule, aucune cellule identifiant un bien) ; hors dépôt public, archive brute locale ou stockage non indexé. Au jeu : agrégats seulement, aucune transaction ni adresse. Les CGU (lien « Modalités d'utilisation ») n'ont pas été lues en entier | OK sous conditions ; CGU complètes à lire avant tout téléchargement du brut |
| DGFiP, IRCOM 2021 revenus 2020 (`dgfip-ircom-2021-revenus-2020`) | https://www.data.gouv.fr/datasets/limpot-sur-le-revenu-par-collectivite-territoriale-ircom (API, `fr-lo`, 2026-12-14) | Licence Ouverte 1.0 (`fr-lo`) | Source et date ; agrégats (pas de données individuelles) | OK sous conditions (mention, date) |
| DGFiP Statistiques n° 7 (`dgfip-statistiques-07-ir-2020`) | https://www.impots.gouv.fr/mentions-legales (lue le 2026-12-14) | Licence Ouverte Etalab 2.0 | Source et date ; aucun logo DGFiP | OK sous conditions (mention, date) |

Rappel hors J0 : limites GISCO (© EuroGeographics) interdites pour la France (`70-licences.md`) ; DVF,
OpenFisca (AGPL) et microdonnées inchangés (voir section « Données »).

### Code repris : mentions

- `third_party/europe-civilization/LICENSE` : MIT, « Copyright (c) 2026 Andrej Karpathy » et « Copyright (c) 2026
  the europeciv contributors (Europe adaptation) ». Le dépôt amont est https://github.com/lmveprog/Europe-Civilization
  (page lue le 2026-12-13 : MIT, port de usaciv de Karpathy, adaptation créditée à Mathieu Astruc).
- `README.md` à la racine porte les deux mentions (Karpathy ; Astruc et contributeurs).
- **Constat : le `LICENSE` à la racine ne porte que « FranckGaleck and contributors »** : il n'y a ni Karpathy ni
  Astruc, alors que `70-licences.md` l'exige. Tant que `third_party/` est conservé tel quel avec son `LICENSE`, la
  condition MIT est respectée pour ce dossier ; dès que du code en est porté dans `pipeline/` ou `web/src/carte/`
  (cas prévu par `PROVENANCE.md`), la mention doit figurer dans le `LICENSE` racine (ou un `NOTICE`). Modification
  à faire par `devops` ou le manager (hors de mon périmètre), proposition de texte :
  « Portions Copyright (c) 2026 Andrej Karpathy (usaciv) ; Copyright (c) 2026 Mathieu Astruc and the europeciv
  contributors (Europe-Civilization), MIT ; voir third_party/europe-civilization/LICENSE ».
- Graphismes : `PROVENANCE.md` indique que les images et les données construites ne sont pas copiées. Le dossier
  `web/` ne contient aucun fichier image, police ou audio (recherche png, jpg, svg, woff, ttf, mp3, ogg : aucun) ;
  l'art est procédural (JS, `web/js/render/art/`, emblèmes SVG générés en code), donc couvert par la licence MIT
  du code (« moteur et graphismes » © Karpathy). Aucune marque ni terme « Civilization » de tiers trouvé dans le
  code. Seule question : le nom du dépôt contient « Civilization » ; il ne doit pas apparaître dans le jeu
  publié ni dans son titre (marque d'un tiers). Le jeu publié ne doit pas non plus se présenter comme
  « Europe-Civilization ».

### Dépendances prévues du J0 (licences lues sur les registres officiels le 2026-12-13)

Licences des paquets directs, lues dans les métadonnées de crates.io (API), du registre npm et de PyPI. Les
licences des dépendances transitives ne sont vérifiées que par les outils de CI (`cargo deny`, `license-checker`,
`pip-licenses`) : cette liste n'en tient pas lieu.

| Écosystème | Paquet (version lue) | Licence | Verdict |
| --- | --- | --- | --- |
| Rust (https://crates.io) | wasm-bindgen 0.2.130 | MIT OR Apache-2.0 | OK |
| Rust | pyo3 0.30.1 | MIT OR Apache-2.0 | OK |
| Rust | libm 0.2.16 | MIT | OK |
| Rust | serde 1.0.230 ; serde_json 1.0.157 | MIT OR Apache-2.0 | OK |
| Rust | postcard 2.0.0-rc.5 | MIT OR Apache-2.0 | OK (version candidate : stabilité à voir par `architecte`, pas un sujet de licence) |
| Rust | blake3 1.8.9 | CC0-1.0 OR Apache-2.0 OR Apache-2.0 WITH LLVM-exception | OK (choisir Apache-2.0 ou CC0) |
| Rust | rand_core 0.10.1 ; rand_xoshiro 0.8.2 | MIT OR Apache-2.0 | OK |
| Rust | miniz_oxide 0.9.1 | MIT OR Zlib OR Apache-2.0 | OK |
| npm (https://www.npmjs.com) | vite 8.4.2 ; preact 11.3.0 ; @preact/signals 2.12.0 ; eslint 10.17.0 ; typescript-eslint 8.75.0 ; vitest 5.1.2 | MIT | OK |
| npm | typescript 7.0.2 ; @playwright/test 1.66.0 | Apache-2.0 | OK (Apache-2.0 : conserver les fichiers NOTICE si le paquet est redistribué ; ce sont des outils de build et de test, non livrés) |
| npm (transitive) | caniuse-lite 1.0.30001833 | CC-BY-4.0 | OK sous conditions : outil de build uniquement (non livré dans le jeu) ; si une copie est embarquée dans un livrable, attribution CC BY 4.0 requise |
| Python (https://pypi.org) | maturin 1.16.0 | MIT OR Apache-2.0 | OK |
| Python | pyyaml 6.0.4 | MIT | OK |
| Python | jsonschema 4.26.0 | MIT | OK |
| Python | pyarrow 26.0.1 | Apache-2.0 | OK |
| Python | polars 2.2.0 | MIT (texte lu dans le champ licence PyPI, © Ritchie Vink ; portions © NVIDIA, mêmes termes) | OK ; préférer pyarrow seul si le besoin est minimal (moins de dépendances) |

### Liste d'autorisations proposée (pour `deny.toml`, `license-checker`, `pip-licenses`)

Principe (`70-licences.md`) : permissives seulement ; copyleft fort interdit ; MPL-2.0 au cas par cas.

À autoriser sans examen :
- `MIT`, `Apache-2.0`, `Apache-2.0 WITH LLVM-exception`, `BSD-2-Clause`, `BSD-3-Clause`, `ISC`, `Zlib`, `0BSD`
  (permissives usuelles : mentions de copyright à conserver).
- `Unicode-3.0` (données Unicode de `unicode-ident`, nombreux dans l'arbre Rust ; permissive, mention
  de copyright à conserver). L'ancienne `Unicode-DFS-2016` est de même nature : l'accepter seulement si `cargo deny`
  la signale.
- `CC0-1.0` (dédicace au domaine public, p. ex. choix de blake3, `tinyvec`).
- `BlueOak-1.0.0` (permissive, présente dans l'arbre npm).
- `Python-2.0` (licence PSF d'`argparse` embarqué par certains outils ESLint ; permissive).

À autoriser par exception motivée, par paquet :
- `CC-BY-4.0` : seulement pour `caniuse-lite` (outil de build, données de compatibilité navigateurs ; attribution si livré). Pas de règle globale.
- `MPL-2.0` : cas par cas (copyleft de fichier, compatible MIT tant que les fichiers MPL ne sont pas modifiés ;
  p. ex. `webpki-roots` ou `lightningcss`) ; l'ajout exige une ligne ici avec le paquet.

À refuser : `GPL-*`, `AGPL-*`, `LGPL-*` (liens statiques en WASM), `SSPL`, `BUSL`, `CC-BY-NC*`, `CC-BY-SA*`,
licences sans identifiant ou « UNKNOWN » (toute sortie « UNKNOWN » bloque la CI jusqu'à lecture du texte).
OpenFisca (AGPL) reste hors du code du jeu.

### Points à remonter à l'humain

1. `LICENSE` racine sans les mentions Karpathy et Astruc : à compléter avant toute diffusion du code porté
   (voir « Code repris »).
2. Le registre des sources doit fixer l'URL exacte et la licence de chaque fichier (IRCOM : `fr-lo` en 1.0 ;
   Filosofi régional) ; ces deux lignes restent « OK sous conditions » tant que `verificateur-sources` ne
   l'a pas fait. (Statistiques nationales de l'IR : point levé par conformite le 2026-12-14, voir la ligne
   des 16 classeurs d'impots.gouv.fr.)
3. Avant diffusion (hors périmètre J0, rappel) : conformité des partis (`content/partis.yaml`), absence de
   sondage réel, devoir de réserve et déclaration de cumul d'activités si le jeu devient rémunéré : décisions
   de l'humain, non évaluées ici.

### Contrôle en CI (`make licences`, devops, 2026-12-13)

- Rust : `engine/deny.toml` (liste d'autorisations ci-dessus, aucune exception). Npm : `license-checker-rseidelsohn`
  lancé par `npx`, sans dépendance ajoutée. Python : `pip-licenses` lancé par `uvx`, sans dépendance ajoutée.
- Exceptions par paquet, à valider par `conformite` : npm `caniuse-lite` (CC-BY-4.0) et `lightningcss*` (MPL-2.0,
  fichiers non modifiés, dépendance de vite, outil de build non livré) ; Python `xlrd` (métadonnée « BSD » sans
  variante, BSD-3-Clause lu dans le paquet) ; `typing_extensions` (PSF-2.0, permissive) est autorisée.
