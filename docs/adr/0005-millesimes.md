# ADR 0005 — Paquets de validation par millésime : paramètres légaux et population d'une autre année

- Statut : accepté (2026-12-14)
- Auteur : architecte (tâche J1-IR2020-1), consulté : manager
- Lecteurs qui en dépendent : `dev-moteur`, `data-engineer`, `data-scientist`, `econometre`, `eco-fiscalite`,
  `verificateur-sources`, `qa`, `dev-interface`
- Références : ADR 0003 (D2, D8, D11, D12, D13, D15 ; A1, A3, A4a-4, A4a-15), ADR 0004 (partie 2, point 6 ;
  point 7, bloc `J1-IR2020`), `validation/episodes/IR-2020.yaml` (gelé le 2026-12-14),
  `validation/preenregistrement/IR-REC-sommet.md` § 13, `docs/DATA_CONTRACTS.md`, `validation/ir_rec.py`,
  `validation/runner.py`, `engine/crates/api/src/donnees.rs`, `pipeline/build/params.py`,
  `pipeline/population/__init__.py`, `tools/registres.py`, `web/vite.config.ts`.

## Contexte

IR-REC reste rouge (ADR 0004, point 6). La validation de FIS-001 et de la population passe donc par l'épisode
IR-2020, gelé : impôt au barème des revenus 2020, calculé avec la législation de 2020 sur une population de 2020
construite par la même procédure que celle de 2024. Il faut pouvoir charger dans le moteur un jeu de paramètres
légaux et une population d'une autre année que le millésime du jeu. Deux obstacles sont relevés par T0.4 :

1. `Donnees::depuis_octets` refuse un paramètre légal d'un autre millésime que celui de `menages.json`
   (D8 : « un seul millésime par paquet ») ;
2. `params.json` exige des identifiants uniques. Les 37 paramètres légaux de 2020 portent les mêmes identifiants
   que ceux de 2024 (FIS-001 les lit par identifiant) : ils entreraient en collision dans `params/registre/`.

Constat de départ. Le premier obstacle n'en est pas un : la règle de D8 est la bonne. Un paquet mêlant la
législation de 2020 et une population de 2024 serait un faux calcul. Le problème est seulement qu'il n'existe
qu'**un** paquet. La règle à garder est « un millésime par paquet » ; ce qui manque, c'est un second paquet, et
un moyen de garantir qu'il ne sert jamais à une partie.

Contraintes : ne rien changer au paquet de jeu ni à son empreinte (les références d'A3 et les sauvegardes d'A4a-15
restent valides) ; ne pas toucher à l'épisode gelé ; même chemin de calcul que l'évaluateur d'IR-REC, pour que les
deux épisodes portent les mêmes biais de définition (exigence de la définition d'IR-2020) ; ne pas gêner la
tranche B (Etat v2), qui travaille en parallèle sur les mêmes fichiers du moteur.

## Décision

### 1. Un paquet de validation par millésime, hors de `data/jeu/`

- Un **paquet de validation** est un paquet au sens de D11, avec un seul millésime (D8 inchangé), qui ne sert
  qu'à un évaluateur de `validation/`. Il est distinct des anciens paquets de jeu que D11 prévoit dans des
  sous-dossiers de `data/jeu/` : ceux-là restent jouables, un paquet de validation ne l'est jamais.
- Il vit dans `validation/paquets/<millesime>/`, **jamais sous `data/jeu/`**, qui est le `publicDir` de Vite et
  donc livré au navigateur. Pour IR-2020 : `validation/paquets/2020/params.json`, versionné.
- Les autres fichiers du paquet sont :
  - `territoires.json` : celui de `data/jeu/`, lu tel quel (identifiants NUTS 2024 sans contours ; les marges de
    2020 sont déjà rangées sur les 14 territoires du jeu par l'IRCOM 2021) ;
  - `menages.json` : **non versionné**, construit en mémoire par l'évaluateur pour chaque graine de 1 à 30, comme
    pour IR-REC. Une population de 2020 versionnée n'apporterait rien : aucune partie ne la lit, et l'ensemble de
    30 graines se reconstruit à partir de fichiers versionnés.
- Règle générale : un fichier du paquet que le millésime ne change pas pour les mécanismes évalués est pris dans
  `data/jeu/` tel quel. Un fichier ajouté plus tard au paquet de jeu (par exemple le 4e fichier d'A4b) suit cette
  règle, sauf si son contenu dépend du millésime ; l'ADR qui l'ajoute le dit.

### 2. Paramètres d'un autre millésime : `params/millesimes/<millesime>/`

- Les paramètres légaux de 2020 vivent dans `params/millesimes/2020/*.yaml`, avec **les mêmes identifiants** que
  ceux de `params/registre/`. Un identifiant désigne une notion de la loi ; son millésime est une propriété du
  fichier. Il n'y a ni suffixe ni identifiant daté, et FIS-001 n'a rien à changer.
- L'unicité des identifiants s'entend **par paquet**, non sur tout `params/`. Règles contrôlées par
  `tools/registres.py` (dans `make check`) pour `params/millesimes/<a>/` :
  1. chaque entrée valide le schéma `parametre.schema.json` et les règles des paramètres légaux
     (`controler_parametre_legal`) ; `nature: legal` seulement ; `millesime` égal au nom du dossier `<a>` ;
  2. aucun doublon à l'intérieur du dossier ;
  3. l'ensemble des identifiants est **exactement** celui des paramètres de nature `legal` de `params/registre/`.
     Un paramètre en plus ou en moins signale une structure légale différente : il faut amender la fiche, pas le
     contourner ;
  4. les sources citées existent dans `sources/registre.yaml`.
  Le contrôle des doublons entre dossiers (`controler_dossiers_parametres`) ne s'applique pas à `millesimes/`.
- Le statut `a_verifier` est permis pendant la préparation (pour que `make check` reste vert). C'est
  l'évaluateur qui refuse de juger, avec le verdict « non évalué » et un motif écrit, tant qu'un paramètre légal du
  paquet n'a pas le statut `source` (préalable 1 de l'épisode).
- Le paquet de jeu ne lit jamais `params/millesimes/` : `SOUS_DOSSIERS` de `pipeline/build/params.py` et
  `SOUS_DOSSIERS_PARAMETRES` de `tools/registres.py` restent `("registre", "jeu")`.

### 3. Construction par le pipeline

- `python -m pipeline params` reste inchangé et produit `data/jeu/params.json`, **octet pour octet identique** à
  aujourd'hui.
- `python -m pipeline params --millesime 2020` (ou un constructeur `params_millesimes` qui parcourt
  `params/millesimes/*/` ; le choix du nom revient à `data-engineer`) produit `validation/paquets/2020/params.json` :
  - la liste de `data/jeu/params.json`, dans laquelle chaque entrée de nature `legal` est **remplacée** par
    l'entrée de même identifiant de `params/millesimes/2020/` (tous ses champs, `fichier` valant
    `millesimes/2020/<nom>.yaml`). Les entrées de nature `monde` et `jeu` sont reprises telles quelles, parce que
    la création d'une `Partie` en a besoin (calendrier et ressources après B3) ;
  - à la racine, un champ **`"usage": "validation"`** (point 4), placé après `version_format` ;
  - tri par `id`, même sérialisation que `data/jeu/params.json`.
- `make data-check` vérifie : le fichier existe pour chaque dossier de `params/millesimes/`, il est à jour, il
  porte `usage: validation`, chaque entrée légale a le millésime du dossier, et les entrées non légales sont
  identiques à celles de `data/jeu/params.json`. Il vérifie aussi qu'**aucun fichier sous `data/jeu/` ne porte
  `usage`** ni d'entrée dont le `fichier` commence par `millesimes/`.
- Copies hors ligne des données de 2020 (préalable 3 de l'épisode) : `validation/donnees/2020/`, **mêmes noms et
  même format** que les fichiers de 2024 pour les tableaux qui existent dans les deux millésimes (`episode` vaut
  `IR-2020`), plus ceux que seul IR-2020 demande (déciles de RFR par part du n° 7). Les fichiers de 2024 restent à
  la racine de `validation/donnees/` : les déplacer ne servirait à rien et toucherait le travail en cours.
- Population de 2020 : `pipeline.population.Entrees.charger` accepte déjà ses chemins en argument (données,
  épisode, `params.json`, territoires, structure). L'évaluateur appelle
  `Entrees.charger(donnees=validation/donnees/2020, episode=validation/episodes/IR-2020.yaml,
  params_json=validation/paquets/2020/params.json, structure=<structure a priori de 2020>)`, et le millésime écrit
  dans `menages.json` vient de la structure, comme aujourd'hui. **Aucun code propre à 2020** : seules les entrées
  changent, comme l'exige la définition gelée. Tout écart de procédure est écrit avant le premier calcul de
  l'impôt de 2020 et approuvé par le manager. L'absence de marge de parts est déjà écrite au gel.

### 4. Chargement par le moteur : le jeu ne peut pas construire un paquet de validation

Amende D15 (champ facultatif à la racine de `params.json`) et complète D12 et A4a-4.

- `params.json` reçoit un champ racine facultatif `usage`, qui vaut `"jeu"` ou `"validation"`. **Absent, il vaut
  `jeu`** : aucun fichier de `data/jeu/` ni des fixtures ne change. Une autre valeur donne `DonneesInvalides`
  (`params.json`). `version_format` reste 1, puisque le champ est facultatif et que son absence garde le
  comportement actuel.
- `Donnees::depuis_octets(menages, params, territoires)` (inchangée en signature) **refuse** un paquet
  `usage: validation`, avec `DonneesInvalides { fichier: "params.json", detail }`, où `detail` cite l'usage et le
  millésime (« paquet de validation du millésime 2020 : réservé aux évaluateurs »). Tous les chemins du jeu
  passent par cette fonction dans les liaisons : `new Partie`, `Partie.charger` et `Partie.rejouer` en WASM et
  en Python.
- `Donnees::depuis_octets_validation(menages, params, territoires)`, sous
  `#[cfg(any(test, feature = "acces-test"))]`, fait les mêmes lectures et les mêmes contrôles. Elle **exige**
  `usage: validation` : un évaluateur ne juge donc jamais par erreur le paquet du jeu sous l'étiquette d'un autre
  millésime. Le code est commun ; seule la règle sur `usage` diffère.
- La règle de D8 « un seul millésime par paquet » reste en vigueur dans les deux fonctions. Un mélange de
  millésimes (population de 2020 et législation de 2024, ou l'inverse) reste refusé partout.
- L'usage n'entre **pas** dans la forme canonique hachée (`Contenu`). Il est porté par `Donnees` à côté de
  l'empreinte, avec un accesseur `Donnees::usage()`. Il ne change aucun calcul, et `depuis_octets` refuse tout
  paquet de validation : aucune sauvegarde ne peut donc citer l'empreinte d'un tel paquet.
- `Partie` ne change pas. `Partie::creer(donnees, graine)` accepte toute `Donnees`. Comme le jeu n'a aucun moyen
  de construire une `Donnees` de validation, le refus se fait en un seul point.
- **Liaison Python** : méthode statique `Partie.pour_evaluation(menages, params, territoires, graine)`, qui
  appelle `Partie::creer(Donnees::depuis_octets_validation(…)?, graine)`. Elle n'existe qu'avec la fonction
  `acces-test`, déjà activée par la configuration maturin selon A4a-4 ; si B3 ne l'a pas encore créée,
  dev-moteur la crée dans les termes d'A4a-4. Le reste de l'API Python est inchangé. L'évaluateur lit
  `agregat_national`, `sorties_foyers` et `agregats_territoires` à l'état initial, comme l'évaluateur d'IR-REC :
  **même chemin de calcul**.
- **Liaison WASM** : aucune nouvelle fonction. `f27-wasm` n'active jamais `acces-test` (A4a-4), donc
  `depuis_octets_validation` n'y est pas compilée.
- Aucune nouvelle variante d'`ErreurMoteur` : `DonneesInvalides` suffit, puisque l'interface ne reçoit jamais de
  paquet de validation (point 1).

### 5. Empreintes et références (règle d'A3)

| Objet | Effet de cet ADR |
| --- | --- |
| `empreinte_donnees` du paquet de jeu (`data/jeu/`) et des fixtures | **Inchangée** : aucun octet de ces fichiers ne change, et `usage` n'est pas haché |
| `engine/tests/reference/partie_j0.json` et `tests/determinisme/banc_j0.json` (A3-2) | **Inchangés**. S'il fallait en régénérer un pour faire passer ce travail, ce serait un défaut à corriger, jamais un motif de régénération (A3-2) |
| Sauvegardes de référence et `SHA256SUMS` (A4a-15) | Inchangées. La disposition d'`Etat`, de `Commande` et de `CorpsSauvegarde` ne change pas, donc pas d'incrément de `version_format` et aucune interférence avec la v2 de B3 |
| `data/jeu/params.json` | Identique octet pour octet (contrôlé, point 3) |
| `validation/paquets/2020/params.json` | Nouveau fichier versionné. Son sha256 change dès que `params/registre` (entrées non légales), `params/jeu` ou `params/millesimes/2020` changent : on le reconstruit (`make data-check` l'exige). Les entrées non légales n'entrent pas dans le calcul de FIS-001 à l'état initial |
| Empreinte d'un paquet de 2020 | Une par graine (la population change avec la graine). N'est comparée à aucune référence. Le rapport d'IR-2020 cite le sha256 de `validation/paquets/2020/params.json` et l'empreinte du paquet de la graine 1, à des fins de traçabilité |

Aucune règle de gel d'IR-2020 n'est touchée : cet ADR ne modifie ni `validation/episodes/IR-2020.yaml`, ni le
pré-enregistrement. Il met en œuvre les préalables 2 et 3 de la note de l'épisode, et le cadre des préalables 1,
4 et 5.

### 6. Tests qui prouvent qu'un paquet de 2020 ne peut pas se charger dans une partie

| # | Test | Où, par qui | Critère |
| --- | --- | --- | --- |
| 1 | Refus par le chemin du jeu | `cargo test` (api), dev-moteur | Un paquet dérivé des fixtures avec `usage: validation` (millésimes cohérents) est refusé par `depuis_octets` avec `DONNEES_INVALIDES` sur `params.json`, et le message cite l'usage. Le refus porte donc sur l'usage, pas sur le millésime. `usage` absent ou `"jeu"` : accepté ; valeur inconnue : refusée |
| 2 | Exigence du chemin d'évaluation | `cargo test`, dev-moteur | `depuis_octets_validation` refuse `usage` absent ou `"jeu"`, et accepte `"validation"` |
| 3 | Même calcul | `cargo test`, dev-moteur | Pour un même contenu, avec et sans `usage: validation` : même `empreinte_donnees`, même empreinte d'état au mois 0, mêmes octets d'`agregat_national` et de `sorties_foyers` |
| 4 | Millésimes mêlés | `cargo test` (test existant étendu), dev-moteur | Législation d'un millésime et population d'un autre : refusées par les **deux** fonctions |
| 5 | Absent de WASM | test Node du module WASM (`web/src/moteur/`), dev-moteur avec dev-interface | `new Partie(...)` sur un paquet `usage: validation` lève une erreur `DONNEES_INVALIDES: …` ; `Partie.charger` aussi ; aucune propriété `pourEvaluation` ni équivalent sur la classe exportée. Contrôle de `cargo metadata` d'A4a-19 : `f27-wasm` n'active pas `acces-test` |
| 6 | Hôte Python | pytest (`tests/moteur/`), dev-moteur | Avec `validation/paquets/2020/params.json` (une fixture de même forme tant qu'il n'existe pas) et une population de millésime 2020 (fixture dérivée, sans reconstruire la population) : `Partie(...)` et `Partie.charger(...)` sont refusés, `Partie.pour_evaluation(...)` est accepté. `data/jeu/menages.json` avec les paramètres de 2020 est refusé par les deux (millésimes) |
| 7 | Paquet de jeu propre | `make data-check` et `tests/pipeline/`, data-engineer | `data/jeu/params.json` identique à la construction sans millésime ; aucun fichier de `data/jeu/` ne porte `usage` ni d'entrée venue de `millesimes/` ; le paquet de 2020 est à jour, `usage: validation`, ensemble des identifiants légaux identique à celui du registre, entrées non légales identiques |
| 8 | Aucun appel depuis le jeu ou les robots | `make check` (contrôle textuel, data-engineer avec devops) | Ni `pour_evaluation`, ni `pourEvaluation`, ni `depuis_octets_validation`, ni `validation/paquets` sous `web/src/` et `playtest/`. Même mécanisme que le contrôle `acces_test` d'A4a-4 |
| 9 | Références intactes | CI, qa | `partie_j0.json`, `banc_j0.json` et les sauvegardes de référence passent **sans régénération** dans la PR qui livre ce travail |

## Alternatives écartées

- **Un seul `params.json` multi-millésime**, avec une clé `(id, millesime)` et une sélection par le moteur selon
  le millésime de `menages.json`. Cette option change le contrat D15 et la lecture du moteur, et met les valeurs de
  2020 dans le paquet livré au navigateur. Elle change aussi l'empreinte du paquet de jeu, donc `banc_j0.json`,
  sans aucun gain pour le jeu. Écartée.
- **Identifiants datés** (`fiscal.ir.2020.bareme…`). FIS-001 lit des identifiants fixes : il faudrait une table de
  correspondance dans le moteur ou dans la fiche, pour chaque millésime. Écartée.
- **Surcharge de législation dans l'API** (`Donnees::avec_legislation(octets)`, ou une commande qui remplace la
  législation). C'est une nouvelle fonction dans les trois liaisons et de la logique de fusion dans le moteur. Il
  serait aussi plus difficile de prouver qu'elle reste hors du jeu, puisqu'une commande de jeu pourrait y mener.
  Écartée.
- **Séparation physique seule** (paquet hors de `data/jeu/`, aucune règle dans le moteur). C'est la plus simple,
  mais rien n'empêcherait de passer ces octets à `new Partie` : la garantie ne tiendrait qu'à une convention. Les
  quelque trente lignes du point 4 en font une propriété du moteur, qu'on peut tester. Retenue en plus du point 4,
  pas à sa place.
- **Marqueur haché, ou écrit dans `menages.json`**. S'il était haché, il changerait l'empreinte des paquets
  existants. Dans `menages.json`, il obligerait la population construite en mémoire à le porter. Dans
  `params.json`, il est porté par un fichier versionné et contrôlé. Et toute population de 2020 associée aux
  paramètres de 2024 est déjà refusée par la règle des millésimes.
- **Évaluation hors de `Partie`** (fonction pure qui applique FIS-001 à des `Donnees`). C'est plus léger, mais le
  chemin diffère de celui d'IR-REC, alors que la définition gelée exige les mêmes biais dans les deux épisodes.
  Écartée.
- **Déplacer les données de 2024 dans `validation/donnees/2024/`** pour la symétrie. Cela touche des fichiers lus
  par d'autres agents en ce moment, sans rien apporter. On pourra le faire plus tard, par une PR mécanique.

**Réversibilité.** Abandonner IR-2020 revient à supprimer `params/millesimes/`, `validation/paquets/`,
`validation/donnees/2020/`, le champ `usage` et une fonction sous fonction de compilation. Le paquet de jeu et
l'état n'auront jamais changé.

## Conséquences

Découpage, dans l'ordre. Les étapes 1 et 2 peuvent avancer en parallèle. La rédaction des valeurs de 2020 par
econometre (3a) peut commencer tout de suite, puisque rien ne lit `params/millesimes/` avant l'étape 2.

1. **dev-moteur** : le point 4 (champ `usage`, `depuis_octets_validation` sous `acces-test`,
   `Partie.pour_evaluation` en Python) et les tests 1 à 6 du point 6. Il passe en premier parce que tout le reste en
   dépend pour charger un paquet. **Coordination avec B3** : les deux touchent `donnees.rs` et les fonctions
   de `crates/py`. Le manager ordonne les deux tâches dans la même branche (ce travail avant B3 ou juste après), et
   l'intégrateur rebase ; aucun changement de disposition d'`Etat` ici. Il met à jour D12 dans
   `docs/DATA_CONTRACTS.md` (section « API du moteur ») pour la méthode Python.
2. **data-engineer** : le point 3. Cela comprend la construction de `validation/paquets/<a>/params.json`, les contrôles
   de `make data-check` (test 7), les règles de `params/millesimes/` dans `tools/registres.py` (point 2), le
   contrôle textuel du test 8 avec devops, les copies de `validation/donnees/2020/` (préalable 3) et
   `docs/DATA_CONTRACTS.md` (champ `usage` de `params.json`, `params/millesimes/`, `validation/paquets/`,
   `validation/donnees/2020/`). Le test 7 utilise un dossier de millésime de fixture tant que les valeurs de 2020
   ne sont pas inscrites.
3. **econometre** :
   a. avec `eco-fiscalite`, qui propose, et `verificateur-sources`, qui vérifie : il inscrit les 37 paramètres
      légaux de 2020 dans `params/millesimes/2020/fiscalite_ir.yaml`, selon la liste du rapport J1-T0.1b. Ils
      passent au statut `source` avant toute évaluation (préalable 1) ;
   b. une fois l'étape 4 faite, il écrit l'évaluateur d'IR-2020 (préalable 5) dans `validation/`. Il réutilise le
      code d'`ir_rec.py` ; un module commun est permis s'il ne change aucune sortie d'IR-REC, ce que vérifie un
      test de non-régression sur le rapport. L'évaluateur charge par `Partie.pour_evaluation`, rend « non évalué »
      avec un motif tant qu'un paramètre légal du paquet n'a pas le statut `source`, vérifie que chaque
      population porte le millésime 2020 et cite les empreintes du point 5. Il ne change ni le verdict ni le
      champ `bloquant_des`.
4. **data-scientist**, entre les étapes 2 et 3b. Ce n'est pas l'un des trois agents du brief, mais la population
   relève de son périmètre (`docs/equipe.md`) : le manager décide s'il la confie à data-scientist ou s'il la fait
   relire par lui. Il s'agit de la structure a priori de 2020 et du chargement de 2020 par `Entrees.charger`, sans
   code propre à 2020 (préalable 4). Il fournit aussi la liste écrite des écarts de procédure, à faire approuver par
   le manager avant le premier calcul de l'impôt de 2020.
5. **qa** : le test 9 à la PR qui livre ce travail.
6. **manager** : il prévient les lecteurs listés en tête. Le bloc `J1-IR2020` (ADR 0004, point 7) se livre quand
   les étapes 1 à 4 sont fusionnées.

Risques suivis :

- Une structure légale de 2020 différente de celle de 2024 serait détectée par la règle 3 du point 2. Il faudrait
  alors un amendement de FIS-001, pas un contournement.
- Le point 1 ne suffira pas si un fichier ajouté au paquet par A4b est nécessaire à la création d'une `Partie` et
  dépend du millésime (par exemple un historique initial). A4b dira alors si le paquet de validation reprend
  celui du jeu ou en reçoit une version propre.
- Le temps de `make valider` double à peu près, avec 30 populations de plus. dev-perf le mesure si la CI dépasse
  son budget.
