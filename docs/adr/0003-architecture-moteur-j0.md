# ADR 0003 — Architecture du moteur au J0 : crates, déterminisme, sauvegarde, API et contrats de données

- Statut : accepté
- Date : 2026-12-13
- Auteur : architecte (tâche 2 du J0), consulté : manager
- Lecteurs qui en dépendent : `dev-moteur` (T10), `data-engineer` (T8), `data-scientist` (T9),
  `eco-fiscalite` (T5), `dev-interface` (T13), `devops`, `qa`, `econometre`
- Références : `docs/spec/50-moteur.md`, `52-stack.md`, `53-pipeline.md`, `60-validation.md`, `91-depot.md` ;
  ADR 0002 (consignes et arbitrages du J0), cité « 0002-Dn » pour sa décision n.

## Contexte

Le J0 doit livrer un moteur Rust minimal (boucle de temps, générateur aléatoire, empreinte d'état, sauvegarde
et rejeu) compilé en WASM et en Python, et un mécanisme de bout en bout (FIS-001, barème de l'IR sur 5 000
foyers synthétiques) qui alimente la carte par région. Cinq agents travaillent en parallèle sur des parties qui
se touchent : il faut fixer par écrit, avant le code, les contrats entre couches. Principe directeur : le moteur
est une fonction pure, `état suivant = f(état, commandes, paramètres, graine)`, et c'est le même code qui tourne
dans le navigateur, dans pytest, dans la validation et, plus tard, dans les robots.

Les décisions sont numérotées (D1 à D16) pour être citées dans les rapports et les revues.

## Décisions

### D1. Workspace et crates

`engine/` est un workspace Cargo (édition 2024, `resolver = "3"`), `Cargo.lock` versionné.

| Dossier | Paquet (lib) | Rôle | Dépend de |
| --- | --- | --- | --- |
| `crates/core` | `f27-core` (`f27_core`) | Unités typées, arrondis légaux, mathématiques `libm`, graine et flux aléatoires, empreinte, sérialisation canonique, erreurs de base | serde, postcard, blake3, libm |
| `crates/macros` | `f27-macros` (`f27_macros`) | Proc-macro `#[mecanisme("ID")]` | syn, quote |
| `crates/econ` | `f27-econ` (`f27_econ`) | Mécanismes économiques (FIS-001 au J0) : fonctions pures sur les types de `core`, sans E/S ni état global | core, macros |
| `crates/api` | `f27-api` (`f27_api`) | Lecture du paquet de données, `Etat`, `Commande`, `pas_mensuel`, façade `Partie`, sauvegarde, agrégats, banc `libm` | core, econ, serde_json, miniz_oxide |
| `crates/wasm` | `f27-wasm` (`f27_wasm`) | Liaison `wasm-bindgen`, mince | api |
| `crates/py` | `f27-py` (module Python `france2027_moteur`) | Liaison PyO3, mince | api |

- Les paquets sont préfixés `f27-` : une crate nommée `core` masquerait la bibliothèque `core` de Rust.
- `default-members` = core, macros, econ, api, wasm (**sans py**), pour que `cargo test` et `cargo build` sans
  option ne demandent ni interpréteur ni libpython.
- Les liaisons `wasm` et `py` ne contiennent **aucune logique** : conversion de types et d'erreurs seulement.
  Toute logique dans une liaison n'existerait que dans un hôte et casserait « un seul moteur ».
- Les crates `polit`, `ue` et `jeu` de `91-depot.md` arrivent à partir du J1. Au J0, `Etat` et `pas_mensuel`
  vivent dans `f27-api` (module `moteur`) ; ils migreront dans `jeu` quand la politique arrivera, sans changer
  l'API publique de D12.
- La macro `#[mecanisme("FIS-001")]` vérifie à la compilation la forme `^[A-Z]+-\d{3}$`, ajoute une ligne de
  documentation renvoyant à `docs/mecanismes/<ID>.md` et rend l'item inchangé. Elle s'écrit **littéralement**
  `#[mecanisme("…")]` après `use f27_macros::mecanisme;` : `tools/check_tracabilite.py` cherche ce motif dans
  le texte, un chemin qualifié `#[f27_macros::mecanisme(…)]` lui échapperait.

### D2. Le moteur n'ouvre aucun fichier

Le moteur reçoit des **octets** (ou des structures déjà construites) fournis par l'hôte : `fetch` dans le Web
Worker, lecture de fichier dans Python. Aucun `std::fs`, `std::env`, horloge ni réseau dans `core`, `econ`, `api`,
`wasm`, `py` (contrôlé par `clippy.toml`, D6). Les fichiers lus au J0 vivent dans `data/jeu/` (0002-D9), versionnés.
Un utilitaire Python hors du module (par exemple `validation/moteur.py`) lit `data/jeu/` et passe les octets.

### D3. État sérialisable et canonique

- `Etat` et tout ce qu'il contient dérivent `Serialize`/`Deserialize` et n'utilisent **ni `HashMap` ni
  `HashSet`** (ordre d'itération non déterministe) : `Vec` indexés ou `BTreeMap`.
- Indices et compteurs en entiers de taille explicite (`u16`, `u32`, `u64`), jamais `usize` dans l'état.
- Aucun `f64` nu dans l'état : chaque flottant est porté par un type unitaire (D7).
- L'ordre des champs et des variantes est **gelé** par version de format : on n'ajoute une variante d'énumération
  qu'à la fin ; tout autre changement de `Etat` ou `Commande` incrémente `version_format` (D9) et ajoute une
  fonction de migration testée. (Point de départ de la règle : la fusion du J0, voir A3.)
- Contenu de `Etat` au J0 : `mois: Mois`, `graine: Graine`, `flux` (états des générateurs, D5), `legislation`
  (paramètres légaux, D8), `monde` (paramètres du monde et de jeu, D8), `population` (ménages et foyers, copiés
  du paquet à la création), `sorties` (résultats par foyer de FIS-001). Les agrégats ne sont pas dans l'état : ils
  sont recalculés à la demande par une fonction pure des sorties (D12).

### D4. Empreinte d'état

- `Empreinte([u8; 32])` = BLAKE3 en mode dérivation de clé, contexte `"france2027 2026-12 empreinte etat"`, sur
  les octets **postcard** de `Etat`. postcard 1.x a un format de fil spécifié : entiers en varint, chaînes et
  séquences préfixées par leur longueur, champs dans l'ordre de déclaration, flottants par leurs bits IEEE 754
  (`to_bits`, petit-boutiste).
- **NaN et infinis interdits** : les types unitaires refusent une valeur non finie à la sérialisation et à la
  désérialisation ; l'empreinte et la sauvegarde échouent alors avec `ErreurMoteur::ValeurNonFinie`. Les bits des
  NaN diffèrent d'une plateforme WASM à l'autre ; un NaN est toujours un bogue de modèle.
- Le zéro négatif est conservé tel quel (il est déterministe en IEEE 754).
- On ne hache **jamais** d'octets compressés (la sortie de miniz_oxide peut changer d'une version à l'autre).
- Affichage : 64 caractères hexadécimaux minuscules. L'empreinte est calculée à la création et après chaque
  `avancer_mois` ; la partie conserve la liste `empreintes[k]` (état au mois k, k = 0 à mois courant).
- Fichier de référence unique `engine/tests/reference/partie_j0.json` (graine, journal de commandes, empreinte
  attendue à chaque mois, empreinte du banc `libm`) lu par `cargo test`, pytest et Playwright. Toute
  modification de ce fichier est justifiée dans le message de commit. (Amendé par A3 : deux fichiers de
  référence, de rôles distincts.)

### D5. Aléa : graine de partie et flux nommés

**Graine de partie courte, affichable et saisissable.**

- Valeur : entier de **40 bits** (0 à 2^40 − 1, environ 1 100 milliards de parties), stocké en `u64`.
- Texte canonique : 8 symboles **base 32 de Crockford** (alphabet `0123456789ABCDEFGHJKMNPQRSTVWXYZ`), poids fort
  en tête, en deux groupes de 4 séparés par un tiret : `XXXX-XXXX`.
- Saisie : insensible à la casse ; espaces et tirets ignorés ; `O` lu `0`, `I` et `L` lus `1` ; `U` et tout autre
  caractère refusés ; exactement 8 symboles après nettoyage, sinon `ErreurMoteur::GraineInvalide`.
- Conversion : `valeur = Σ chiffre_i × 32^(7−i)`, i = 0 (gauche) à 7. Vecteurs de test : `0` ↔ `0000-0000`,
  `1` ↔ `0000-0001`, `2027` ↔ `0000-01ZB`, `2^40 − 1` ↔ `ZZZZ-ZZZZ` ; `o000 01zb` se normalise en `0000-01ZB`.
- Le moteur ne tire jamais sa propre graine : l'hôte en fournit une (l'interface tire 40 bits aléatoires hors de
  `web/src/moteur/` ; les robots et la validation utilisent des entiers fixés).

**Flux.** Générateur **xoshiro256++**, implémenté dans `f27-core` (une vingtaine de lignes, sans dépendance à
`rand`), vérifié contre les vecteurs de l'implémentation de référence (`rand_xoshiro` en dépendance de test
seulement).

- Graine d'un flux = BLAKE3 en mode dérivation de clé, contexte `"france2027 2026-12 flux xoshiro256++"`, sur
  `graine.to_le_bytes()` (8 octets) suivis du nom du flux en UTF-8 ; les 32 octets donnent les 4 mots d'état
  (`u64` petit-boutistes). Un état nul est impossible en pratique et refusé par assertion.
- Noms : ASCII `[a-z0-9_.]+`, déclarés dans une liste unique de `f27-core` (`flux::NOMS`). J0 : `monde`
  (tirage du monde caché, utilisé au J1), `evenements` (réservé), `banc.libm`. Ajouter un flux ne décale aucun
  autre ; renommer un flux change le jeu (nouvelle version de format).
- Réels : `(x >> 11) as f64 × 2^-53` (exact). Aucun autre générateur, aucune autre source d'aléa dans le moteur.

### D6. Mathématiques déterministes et règles de lint

- Fonctions transcendantes : **`libm` uniquement**, épinglée `libm = "=0.2.16"`, appelée seulement depuis
  `f27_core::math` (`exp`, `ln`, `pow`, `log1p`, `expm1`, à étendre au besoin). Autorisées en natif car exactes en
  IEEE 754 sur WASM et x86-64 : `+ − × ÷`, `sqrt`, `abs`, `floor`, `ceil`, `trunc`, `min`, `max`, `clamp`,
  `total_cmp`.
- `engine/clippy.toml` interdit (`disallowed-methods`) pour `f64` et `f32` : `exp`, `exp2`, `exp_m1`, `ln`,
  `ln_1p`, `log`, `log2`, `log10`, `powf`, `powi`, `cbrt`, `hypot`, `mul_add`, fonctions trigonométriques et
  hyperboliques, et `round` (D7) ; ainsi que `std::time::SystemTime::now`, `std::time::Instant::now`,
  `std::fs::*` (lecture et ouverture), `std::env::var`. `disallowed-types` : `std::collections::HashMap`,
  `std::collections::HashSet`. Seuls `f27_core::math` et `f27_core::arrondi` portent
  `#[allow(clippy::disallowed_methods)]`. dev-moteur vérifie par un essai volontaire que le lint se déclenche sur
  les méthodes des types primitifs ; s'il ne s'y applique pas, un contrôle textuel dans `tools/` (appelé par
  `make check`) prend le relais pour ces méthodes.
- Pas de `rayon` ni de fil d'exécution dans un pas ; pas de `-C target-cpu=native` ni d'option de calcul
  flottant approché (Rust ne contracte jamais en FMA de lui-même) ; pas de `wasm-opt --fast-math`.
- **Banc `libm` exporté** : `banc_libm()` calcule `exp`, `ln`, `pow`, `log1p`, `expm1` sur 4 096 entrées par
  fonction tirées du flux `banc.libm` de la graine 0 (domaines : `exp` et `expm1` sur [−50, 50], `ln` sur
  ]0, 10^6], `log1p` sur ]−1, 10], `pow` base ]0, 100] et exposant [−10, 10]) et renvoie les sorties et leur
  empreinte BLAKE3 (bits petit-boutistes, dans l'ordre). Playwright et pytest comparent cette empreinte à celle
  du fichier de référence : une divergence de `libm` se voit indépendamment du modèle.
- **Interface** (`web/`) : dans `web/src/moteur/**` (pont avec le Worker ; le dossier généré `pkg/` exclu),
  règle eslint `no-restricted-globals` sur `Math`, `Date` et `performance`, et `no-restricted-syntax` sur les
  opérateurs `**` et `**=`. Ailleurs dans `web/`, le calcul se limite à la mise en forme (arrondi d'affichage,
  échelles) : aucune grandeur économique n'est calculée hors du moteur.
- Risque connu côté Python : une bibliothèque native compilée en calcul approché peut activer le mode « flush
  to zero » du processeur pour tout le processus. Le test pytest de référence (D4) le détecterait ; la validation
  n'importe pas de telles bibliothèques dans le processus qui fait tourner le moteur.

### D7. Unités typées, arrondi légal, ordre de sommation

- Types unitaires (`f27_core::unites`), chacun un `f64` fini encapsulé : `Euros` (euros courants), `Taux`
  (fraction de 0 à 1, unité de registre `part`), `Points` (points de pourcentage), `Ratio` (`sans_dimension`,
  `par_point`), `PartsFiscales`, `Personnes`, `Poids`, `Annees` ; `Mois` est un `u32` (indice de mois depuis le
  début de la partie). Les euros constants arriveront avec un type distinct au J1.
- Opérations permises seulement si elles ont un sens : `Euros ± Euros`, `Euros × Taux → Euros`,
  `Euros × Ratio → Euros`, `Euros ÷ Euros → Ratio`, méthodes nommées pour le quotient familial
  (`Euros::par_part(PartsFiscales)`, `Euros::fois_parts(PartsFiscales)`). Pas de `impl Mul<f64>`, pas de
  `Deref`, pas de champ public ; `valeur()` sert à l'export et à la sérialisation. Euros + Taux ne compile pas.
- Arrondi légal **explicite** : `Euros::arrondir(Arrondi)` avec `Arrondi::{EuroInferieur, EuroSuperieur,
  EuroLePlusProche}` (`EuroLePlusProche` : la fraction 0,50 compte pour 1) ; d'autres modes s'ajoutent si une
  fiche les cite. La fiche FIS-001 dit, article de loi à l'appui, quel arrondi s'applique à quelle étape ; aucun
  `round()` implicite.
- Revenus du paquet en euros entiers `i64` ; conversion en `Euros` à la lecture, refusée au-delà de 2^53 en valeur
  absolue.
- **Ordre de sommation fixé** : somme séquentielle de gauche à droite à partir de `0.0`, en `f64`, sans
  compensation, dans l'ordre croissant des indices de foyers ; un seul passage remplit les accumulateurs par
  territoire. Les totaux nationaux sont la somme des totaux territoriaux **dans l'ordre de `territoires.json`**,
  pour que le total national affiché égale au bit près la somme des régions. Une aide `somme_ordonnee` sert
  partout ; le parallélisme ne se fait qu'entre membres d'un ensemble, jamais dans un pas.
- Médiane pondérée (calque de 0002-D7) : foyers triés par `(valeur, indice)` avec `total_cmp` ; médiane = première
  valeur pour laquelle le poids cumulé atteint la moitié du poids total. Les médianes nationales portent sur tous
  les foyers (une médiane ne s'additionne pas).

### D8. Paramètres légaux dans l'état, paramètres du monde à part

Champ `nature` du registre (ajouté au schéma, D14) :

| Nature | Exemples | Où | Modifiable |
| --- | --- | --- | --- |
| `legal` | Barème de l'IR, décote, plafond du quotient familial | `Etat.legislation` | Oui, par commande (D10) ; fait partie de l'empreinte et de la sauvegarde |
| `monde` (défaut) | Élasticités, multiplicateurs | `Etat.monde` | Non : fixé à la création. Au J0 on prend `centrale` ; le tirage par la graine (flux `monde`) arrive au J1 |
| `jeu` | Équilibrage | `Etat.monde` | Non ; ne touche jamais aux équations |

- Un paramètre légal a `distribution: fixe`, `basse = centrale = haute`, un `millesime` ou une `date_effet`, et
  un statut `source` (ou `a_verifier` tant qu'il est en revue), jamais `hypothese_de_jeu` (contrôlé par
  `tools/registres.py`). Un seul millésime par paquet, commun au barème, aux marges et à la cible (0002-D1).
- Paramètres **scalaires** seulement. Un vecteur légal s'écrit en paramètres indexés à partir de 1 et contigus,
  par exemple `fiscal.ir.bareme.tranche_<k>.seuil` et `fiscal.ir.bareme.tranche_<k>.taux` ; le moteur reconstruit
  le barème en lisant `k = 1, 2, …` et refuse un trou. Les identifiants exacts sont fixés par la fiche FIS-001.
- Accès typé : `legislation.euros("…")?`, `legislation.taux("…")?` ; une unité de registre qui ne correspond pas
  au type demandé est une erreur au chargement, pas en cours de partie.
- Vocabulaire fermé des unités du registre (schéma) : `euros`, `part`, `points`, `par_point`, `sans_dimension`,
  `parts_fiscales`, `personnes`, `annees`, `mois`. Ajouter une unité = amender cet ADR (une ligne) et le schéma.

### D9. Enveloppe de sauvegarde

```
octets 0 à 7   magique  "F2027SAV" (ASCII)
octets 8 et 9  version_format  u16 petit-boutiste (1 au J0)
octets 10…     zlib (miniz_oxide, niveau 6) de postcard(CorpsSauvegarde)

CorpsSauvegarde {
  version_moteur:    String,              // version du paquet f27-api
  empreinte_donnees: [u8; 32],            // D11
  graine:            u64,
  mois:              u32,
  empreinte_etat:    [u8; 32],            // empreinte de `instantane`, recontrôlée au chargement
  instantane:        Etat,
  journal:           Vec<(u32, Commande)>,// (mois, commande), mois croissant, ordre d'application
  empreintes:        Vec<[u8; 32]>,       // empreintes[k] = état au mois k, k = 0 ..= mois
}
```

- La magique et la version sont lues avant toute décompression : elles aiguillent vers la fonction de migration.
  Chaque version a sa migration testée et une sauvegarde de référence conservée (`engine/tests/sauvegardes/`).
- La sauvegarde contient l'instantané **et** le journal depuis le début (`50-moteur.md`). Cible : moins de 1 Mo ;
  au J0 la population de 5 000 foyers en représente l'essentiel.
- Le zlib porte sa somme de contrôle ; `empreinte_etat` détecte en plus un décodage incohérent.

### D10. Commandes et pas de temps

- `Commande` est une énumération sérialisable (postcard dans la sauvegarde, JSON à la frontière des hôtes avec
  `#[serde(tag = "type")]`). J0 : une seule variante, la **commande de banc**
  `FixerParametreLegal { id: String, valeur: f64 }`, exprimée dans l'unité du registre. JSON :
  `{"type": "FixerParametreLegal", "id": "fiscal.ir.bareme.tranche_2.taux", "valeur": 0.12}`.
- Validation à l'appel de `appliquer` : identifiant connu et de nature `legal`, valeur finie, `part` dans [0, 1].
  Les mêmes contrôles valent à la hausse et à la baisse (neutralité). Une commande refusée n'entre pas au journal.
- Sémantique : `appliquer` met la commande **en attente** et l'inscrit au journal avec le mois courant ;
  `avancer_mois` calcule `etat ← pas_mensuel(&etat, &en_attente, &donnees)`, vide la file et renvoie la nouvelle
  empreinte. L'empreinte ne change donc qu'au pas : c'est exactement `f(état, commandes, paramètres, graine)`.
- `pas_mensuel` au J0 : applique les commandes dans l'ordre (la dernière l'emporte pour un même identifiant),
  incrémente le mois, recalcule les sorties de FIS-001 (montants annuels) avec la législation courante. La création
  calcule déjà les sorties du mois 0. L'ordonnancement trimestriel du bloc économique se fera à l'intérieur de
  `pas_mensuel`, sans changer l'API.
- Pureté observable : l'implémentation peut travailler sur une copie modifiable si dev-perf le demande, tant que la
  fonction reste déterministe et sans effet de bord.

### D11. Paquet de données et son empreinte

- Trois fichiers lus au J0, dans `data/jeu/` : `menages.json`, `params.json`, `territoires.json` (D15).
- `Donnees::depuis_octets` les décode (serde_json avec la fonction `float_roundtrip`), contrôle leur cohérence et
  rejette toute anomalie avec `ErreurMoteur::DonneesInvalides { fichier, detail }`.
- `empreinte_donnees` = BLAKE3 (contexte `"france2027 2026-12 paquet"`) des octets postcard de la **forme
  canonique** des données que le moteur utilise (identifiants, unités, natures, valeurs, ménages, foyers,
  territoires), et non des octets JSON : corriger un libellé, une note ou l'indentation n'invalide pas les
  sauvegardes. L'intégrité brute des fichiers (sha256) relève du manifeste du pipeline.
- En conséquence, **les contours des régions ne vont pas dans `territoires.json`** : ils vivent dans un fichier
  lu par la seule interface (nom au choix de `data-engineer` et `dev-carte`).
- Une sauvegarde ne se charge qu'avec un paquet de même empreinte (`ErreurMoteur::PaquetDifferent` sinon). Un
  nouveau millésime de données est un nouveau paquet ; les anciens restent jouables (`53-pipeline.md`), dans des
  sous-dossiers de `data/jeu/` quand il y en aura plusieurs.

### D12. Contrat de l'API

**Rust (`f27_api`)** — signatures de référence ; dev-moteur peut ajouter des fonctions, pas changer celles-ci sans
amender l'ADR.

```rust
pub struct Graine(u64);           // 40 bits ; f27_core::alea
impl Graine {
    pub fn depuis_texte(texte: &str) -> Result<Graine, ErreurMoteur>;
    pub fn depuis_u64(valeur: u64) -> Result<Graine, ErreurMoteur>;   // refuse ≥ 2^40
    pub fn texte(&self) -> String;                                    // "XXXX-XXXX"
    pub fn valeur(&self) -> u64;
}

pub struct Donnees { /* forme canonique, immuable */ }
impl Donnees {
    pub fn depuis_octets(menages: &[u8], params: &[u8], territoires: &[u8]) -> Result<Donnees, ErreurMoteur>;
    pub fn empreinte(&self) -> Empreinte;
}

pub fn etat_initial(donnees: &Donnees, graine: Graine) -> Result<Etat, ErreurMoteur>;
pub fn pas_mensuel(etat: &Etat, commandes: &[Commande], donnees: &Donnees) -> Result<Etat, ErreurMoteur>;

pub struct Partie { /* donnees, etat, en_attente, journal, empreintes */ }
impl Partie {
    pub fn creer(donnees: Donnees, graine: Graine) -> Result<Partie, ErreurMoteur>;
    pub fn appliquer(&mut self, commande: Commande) -> Result<(), ErreurMoteur>;
    pub fn avancer_mois(&mut self) -> Result<Empreinte, ErreurMoteur>;
    pub fn mois(&self) -> Mois;
    pub fn graine(&self) -> Graine;
    pub fn empreinte(&self) -> Result<Empreinte, ErreurMoteur>;
    pub fn empreintes(&self) -> &[Empreinte];
    pub fn journal(&self) -> &[(Mois, Commande)];
    pub fn sauver(&self) -> Result<Vec<u8>, ErreurMoteur>;
    pub fn charger(sauvegarde: &[u8], donnees: Donnees) -> Result<Partie, ErreurMoteur>;
    pub fn rejouer(sauvegarde: &[u8], donnees: Donnees) -> Result<Partie, ErreurMoteur>;
    pub fn agregats_territoires(&self) -> Vec<AgregatTerritoire>;   // ordre de territoires.json
    pub fn agregat_national(&self) -> AgregatNational;
    pub fn sorties_foyers(&self) -> SortiesFoyers;                  // colonnes, ordre des foyers
}

pub fn banc_libm() -> BancLibm;        // { sorties: Vec<f64>, empreinte: Empreinte }
pub fn version_moteur() -> &'static str;
```

- `charger` restaure l'instantané (rapide) et remet en attente les commandes du journal datées du mois courant.
- `rejouer` repart de `etat_initial(donnees, graine)`, rejoue le journal mois par mois en comparant chaque
  empreinte à `empreintes[k]`, puis à `empreinte_etat` ; au premier écart :
  `ErreurMoteur::RejeuDivergent { mois, attendue, obtenue }`. Un rejeu avec une autre version du moteur peut
  diverger : l'hôte se rabat alors sur `charger`.
- `ErreurMoteur` : `DonneesInvalides`, `GraineInvalide`, `ParametreInconnu`, `ParametreNonLegal`,
  `ValeurHorsDomaine`, `ValeurNonFinie`, `SauvegardeInvalide`, `VersionIncompatible`, `PaquetDifferent`,
  `RejeuDivergent`. Chaque variante a un code stable (`code() -> &'static str`, par exemple
  `"PAQUET_DIFFERENT"`) et un message en français.

**Sorties lisibles par les hôtes (JSON, nombres en euros par an, non arrondis : l'arrondi d'affichage, par exemple à
100 € pour le calque, relève de l'interface).**

```json
// agregats_territoires : un objet par territoire, dans l'ordre de territoires.json
{"id": "FRK", "foyers_synthetiques": 412, "foyers_representes": 4123456.0,
 "revenu_apres_ir_median_euros": 27123.4, "ir_droits_simples_total_euros": 9.87e9}
// agregat_national : mêmes champs sans "id" ; total = somme des territoires (D7), médiane sur tous les foyers
// sorties_foyers : colonnes de même longueur, ordre des foyers du paquet
{"id": [..], "poids": [..], "ir_droits_simples_euros": [..], "revenu_apres_ir_euros": [..], "...": [..]}
```

Les deux indicateurs nommés sont ceux du J0 (cible d'IR-REC, 0002-D1 ; calque, 0002-D7) ; leur définition exacte
(ce qu'est « revenu après IR ») est dans la fiche FIS-001. FIS-001 peut ajouter des colonnes à `sorties_foyers`
(ses `variables_sortie`, par exemple le revenu fiscal de référence pour la répartition par tranche de 0002-D2) ;
renommer ou retirer une colonne est un changement de contrat.

**WASM (`f27-wasm`, module JS généré `moteur`)** : mêmes fonctions, noms en camelCase.

| Rust | TypeScript |
| --- | --- |
| `Partie::creer(Donnees::depuis_octets(m, p, t)?, Graine::depuis_texte(g)?)` | `new Partie(menages: Uint8Array, params: Uint8Array, territoires: Uint8Array, graine: string)` |
| `appliquer` | `appliquer(commandeJson: string): void` |
| `avancer_mois` | `avancerMois(): string` (empreinte hexadécimale) |
| `mois`, `graine`, `empreinte` | `mois(): number`, `graine(): string`, `empreinte(): string` |
| `Donnees::empreinte` | `empreinteDonnees(): string` |
| `sauver` | `sauver(): Uint8Array` |
| `charger`, `rejouer` | `Partie.charger(sauvegarde, menages, params, territoires)`, `Partie.rejouer(…)` (statiques) |
| `agregats_territoires`, `agregat_national`, `sorties_foyers` | `agregatsTerritoires(): string`, `agregatNational(): string`, `sortiesFoyers(): string` (JSON) |
| fonctions libres | `normaliserGraine(texte): string`, `graineTexte(valeur: number): string`, `bancLibm(): string` (JSON), `versionMoteur(): string` |

Les erreurs deviennent des `Error` JavaScript dont le message commence par le code (`"PAQUET_DIFFERENT: …"`).
L'unique instance de `Partie` vit dans le Web Worker ; le pont (`web/src/moteur/`) relaie des messages et du JSON
(contrat de messages laissé à `dev-interface`, T13). La libération explicite (`free()`) est à la charge du pont.

**Python (`f27-py`, module `france2027_moteur`)** : mêmes fonctions, noms en snake_case, `bytes` pour les octets,
`str` pour le JSON (l'appelant fait `json.loads`). `Partie(menages, params, territoires, graine)` accepte une
graine `str` ou `int` (< 2^40). Exception `ErreurMoteur` (sous-classe de `ValueError`) avec un attribut `code`.

### D13. Outillage WASM et Python

- **`wasm-bindgen-cli` épinglé à `0.2.130`**, identique à la dépendance `wasm-bindgen = "=0.2.130"` de
  `crates/wasm` (les deux doivent être égales au bit près, sinon la génération échoue). Installation en CI :
  `cargo install wasm-bindgen-cli --version 0.2.130 --locked` (mis en cache). Commande :
  `cargo build -p f27-wasm --target wasm32-unknown-unknown --release` puis
  `wasm-bindgen --target web --out-dir web/src/moteur/pkg --out-name moteur
  engine/target/wasm32-unknown-unknown/release/f27_wasm.wasm`. `web/src/moteur/pkg/` est généré, ignoré par git
  et exclu d'eslint. Monter de version = changer les deux nombres dans le même commit.
- **Pas de `wasm-pack`** : une couche de plus qui télécharge elle-même `wasm-bindgen` et `wasm-opt`, dont la
  maintenance a changé de mains depuis l'archivage de l'organisation rustwasm ; nous n'utilisons ni ses gabarits
  npm ni ses tests. `wasm-opt` n'est pas utilisé au J0 ; on le réexaminera au J1 pour le budget de téléchargement
  (jamais avec `--fast-math`).
- **Chaîne Rust épinglée** : `engine/rust-toolchain.toml`, canal `1.100.1`, composants `clippy` et `rustfmt`,
  cible `wasm32-unknown-unknown`. Dépendances au format figé épinglées en `=` : `libm = "=0.2.16"`,
  `postcard = "=1.2.0"` ; `blake3` (sortie fixée par sa spécification) et `miniz_oxide` (jamais haché) suivent
  `Cargo.lock`.
- **Python** : PyO3 0.30, maturin 1.16. La fonction `extension-module` de PyO3 est activée par la configuration
  maturin (`[tool.maturin] features` dans `engine/crates/py/pyproject.toml`), jamais dans les fonctions par défaut
  du `Cargo.toml`. Construction locale : `uv run maturin develop --release -m engine/crates/py/Cargo.toml`.
- **Règle de la CI : la crate `py` n'est jamais compilée en `wasm32`.** Concrètement : jamais
  `--workspace` avec `--target wasm32-unknown-unknown` (on nomme `-p f27-wasm`) ; `cargo test` sans `--workspace`
  (membres par défaut, donc sans `py`) ; `cargo clippy --workspace --all-targets -- -D warnings` sur l'hôte (il
  inclut `py`, l'interpréteur Python du runner suffit) plus `cargo clippy -p f27-wasm --target
  wasm32-unknown-unknown -- -D warnings` ; la liaison Python est testée par pytest après `maturin develop`, avec
  `F2027_EXIGER_MOTEUR=1` pour qu'un module absent fasse échouer la CI au lieu de sauter les tests.

### D14. Schémas du registre et des épisodes

- `schemas/parametre.schema.json` : champs optionnels `nature` (`monde` par défaut, `legal`, `jeu`), `millesime`
  (entier) et `date_effet` (date) ; `unite` devient un vocabulaire fermé (D8). Les 12 paramètres existants restent
  valides sans migration (tous de nature `monde` par défaut, unités déjà dans la liste).
- `schemas/episode.schema.json` : une référence de source est soit un identifiant (forme historique), soit un objet
  `{id, page, tableau, note}` ; nouveaux champs optionnels `definition`, `millesime`, `marges_calage` (liste de
  `{id, grandeur, niveau, source, tolerance, note}`), `temoins` (liste de `{id, grandeur, source, cible, note}`) et
  `gele_le`. Les 21 épisodes existants restent valides.
- `tools/registres.py` rend ces champs **obligatoires** pour un épisode de **calibrage** dont la **cible est
  extraite** et dont le **jalon est inférieur ou égal au jalon courant** (lu dans `validation/jalon_courant.yaml`,
  0 au J0, tenu par le manager). Il exige alors : `definition`, `millesime`, `gele_le`, au moins une marge et un
  témoin, une page ou un tableau pour chaque référence, des sources au statut `verifiee` ; et il refuse la
  circularité (0002-D3) : une marge prise dans le même tableau qu'une source de la cible, un témoin qui figure
  aussi dans les marges ou qui est pris dans un tableau de calage.
- Conséquence pour IR-REC : dès que `econometre` passe sa cible à `extraite`, l'épisode doit être complet et gelé ;
  `data-scientist` ne construit la population de référence qu'après ce gel (0002-D3), et le contrôle de
  `make check` le rend visible.

### D15. Contrats de données lus par le moteur au J0 (résumé)

`data-engineer` les détaille dans `docs/DATA_CONTRACTS.md` ; ce qui suit est le contrat minimal que le moteur
vérifie. Règles communes : objet racine avec `format` et `version_format` (1) ; `null` signifie « pas de donnée »
et est refusé dans une colonne dont le moteur a besoin (le pipeline impute et marque `estime`) ; montants en euros
courants **entiers**, annuels, du millésime du paquet, colonnes suffixées `_euros`.

**`menages.json`** (`format: "france2027.menages"`) : stockage **en colonnes** (un tableau par variable, toutes
de même longueur dans une table).

```json
{
  "format": "france2027.menages", "version_format": 1,
  "millesime": 2024, "graine_population": 1, "methode": "renvoi vers DATA_CONTRACTS.md",
  "menages": {
    "id":         [1, 2, 3],            // u32 strictement croissant
    "territoire": ["FR1", "FRK", "FRY"],// id de territoires.json
    "poids":      [812.5, 1204.0, 95.2] // f64 > 0 : ménages représentés (sur-échantillonnage des hauts revenus, 0002-D4)
  },
  "colonnes_foyers": [
    {"nom": "situation_familiale", "type": "code", "valeurs": ["…"]},
    {"nom": "revenu_…_euros", "type": "euros_entiers"}
  ],
  "foyers": {
    "id":      [1, 2, 3],               // u32 strictement croissant
    "menage":  [0, 1, 2],               // indice (base 0) dans la table menages, non décroissant
    "situation_familiale": ["…"],
    "revenu_…_euros": [31250, 0, 412000]
  }
}
```

- Ménage et foyer sont deux tables dès le J0 (0002-D5) : au J0 chaque ménage a exactement un foyer, mais le moteur
  accepte un ou plusieurs foyers par ménage. Le territoire et le poids sont portés par le **ménage** ; un foyer prend
  le poids de son ménage (convention Insee, qui restera vraie au J2).
- `colonnes_foyers` décrit chaque colonne variable : `type` parmi `entier`, `euros_entiers`, `reel`, `booleen`,
  `code` (avec la liste fermée `valeurs`). Le moteur vérifie la présence et le type des colonnes que FIS-001
  déclare en entrée.
- **Les variables fiscales exactes** (catégories de revenus, situation familiale et ses codes, personnes à charge,
  cases donnant des demi-parts, ou les parts déjà calculées) **sont fixées par la fiche FIS-001** (T5). Préférence
  de l'architecte : fournir ce qui permet de **calculer** les parts, pour qu'une réforme du quotient familial passe
  par le moteur.
- Ordre : ménages triés par `id`, foyers par `(menage, id)` ; le moteur refuse un fichier non trié (l'ordre fixe
  l'ordre de sommation, D7).
- JSON au J0 (5 000 foyers) ; un format binaire `menages.bin` pourra le remplacer au J1 derrière le même contrat
  logique et la même fonction `depuis_octets`.

**`params.json`** (`format: "france2027.params"`) : `{"format", "version_format", "parametres": [...]}`, une entrée
par paramètre de `params/registre/` et de `params/jeu/`, **avec tous les champs du registre** (schéma de
`parametre.schema.json`), `nature` toujours explicite (`monde` si absent du YAML), plus `fichier` (nom du YAML
d'origine) ; triée par `id`. Produit par le pipeline à partir des YAML validés ; `make data-check` vérifie qu'il
est à jour avec le registre. Le moteur lit `id`, `unite`, `nature`, `centrale`, `basse`, `haute`, `distribution`,
`statut` et `millesime`, et ignore le reste (les notes et libellés ne changent donc pas l'empreinte du paquet).

**`territoires.json`** (`format: "france2027.territoires"`) : identifiants seulement, sans contours (D11).

```json
{
  "format": "france2027.territoires", "version_format": 1,
  "niveau": "region", "millesime_cog": 2025, "nomenclature_nuts": "NUTS 2024",
  "territoires": [
    {"id": "FR1", "nom": "Île-de-France", "nuts": "FR1", "cog_regions": ["11"], "outre_mer": false},
    {"id": "FRY", "nom": "Outre-mer", "nuts": "FRY", "cog_regions": ["01", "02", "03", "04", "06"], "outre_mer": true}
  ]
}
```

- 14 territoires (0002-D6). L'identifiant de jeu est le **code NUTS 2024** : les 13 régions métropolitaines sont des
  NUTS 1 et l'outre-mer agrégé a lui aussi un code officiel (`FRY`, régions ultrapériphériques), ce qui évite un
  code inventé ; le lien avec les contours IGN se fait par `cog_regions` (code officiel géographique millésimé).
  `data-engineer` vérifie les codes et le millésime sur les nomenclatures publiées.
- Ordre : régions métropolitaines par code COG croissant, puis l'outre-mer ; cet ordre fixe les indices internes et
  l'ordre des sommes nationales (D7).

### D16. Calendrier au J0

Le moteur ne connaît qu'un indice de mois (`Mois`, 0 à la création). La date réelle de départ (année et mois) sera un
paramètre de nature `jeu` quand le document de design la fixera ; l'horizon de 15 ans (180 mois) n'est pas imposé
par le moteur au J0.

## Alternatives écartées

- **`HashMap` avec un hacheur déterministe** : possible, mais une erreur d'import réintroduit l'aléa ; l'interdiction
  par clippy est plus simple à faire respecter.
- **Empreinte sur les octets JSON ou sur la sauvegarde compressée** : dépend de la mise en forme ou de la version du
  compresseur ; postcard est compact, spécifié et déjà nécessaire pour la sauvegarde.
- **Graine sur 64 bits affichée en décimal ou en hexadécimal** : 16 à 20 caractères difficiles à dicter ; 40 bits
  suffisent largement pour des parties, et les ensembles de validation n'utilisent pas cette graine.
- **`rand` et `rand_xoshiro` en production** : changements d'API fréquents et dépendances transitives pour vingt
  lignes de code ; gardé en test comme référence.
- **Commandes appliquées immédiatement à l'état** : l'empreinte dépendrait du moment de l'appel dans le mois ; la file
  d'attente rend le pas strictement `f(état, commandes)`.
- **Population hors de l'état** (relue du paquet) : sauvegardes plus petites au J0, mais la population évoluera
  (âges, revenus, migrations) ; l'y mettre dès maintenant évite un changement de format au J2.
- **Identifiant de territoire = code COG** : l'outre-mer agrégé n'en a pas ; il aurait fallu un code maison.
- **`wasm-pack`** : voir D13.
- **Sérialisation sans copie (rkyv, bincode 2)** : plus rapide, mais format moins stable ou dépendant de
  l'alignement ; la performance n'est pas le goulot au J0 (5 000 foyers, budget de 20 ms par mois).

## Conséquences

- **dev-moteur (T10)** crée le workspace selon D1, D3 à D10 et D12, `clippy.toml`, `rust-toolchain.toml`, le fichier
  de référence `engine/tests/reference/partie_j0.json`, les tests unitaires (vecteurs de la graine, xoshiro256++,
  NaN refusé, aller-retour de sauvegarde, rejeu divergent détecté, symétrie de `FixerParametreLegal`) et les deux
  liaisons. Il sépare « outillage » et « logique » dans son rapport (0002-D11).
- **devops** adapte la CI et le `Makefile` à D13 : la ligne actuelle
  `cargo build --workspace --target wasm32-unknown-unknown` compilerait `py` en WASM et doit devenir `-p f27-wasm` ;
  `make wasm` passe de `wasm-pack` à `wasm-bindgen-cli` ; `make test` enchaîne `cargo test`, `maturin develop` et
  pytest ; `.gitignore` reçoit `web/src/moteur/pkg/`.
- **data-engineer (T8)** produit les trois fichiers de D15 dans `data/jeu/` et leurs entrées dans
  `docs/DATA_CONTRACTS.md`, sans contours dans `territoires.json`.
- **data-scientist (T9)** produit `menages.json` trié, avec poids de ménage ; ne construit la population de référence
  qu'après le gel d'IR-REC (D14).
- **eco-fiscalite (T5)** fixe dans FIS-001 : identifiants scalaires et indexés du barème (D8), unités parmi le
  vocabulaire fermé, `nature: legal` et `millesime`, colonnes d'entrée de `menages.json`, règles d'arrondi avec leur
  article, définition des sorties `ir_droits_simples_euros` et `revenu_apres_ir_euros`.
- **dev-interface (T13)** consomme l'API WASM de D12 dans le Worker et applique la règle eslint de D6.
- **econometre** complète `validation/episodes/IR-REC.yaml` avec les nouveaux champs avant de passer la cible à
  `extraite`.
- **manager** incrémente `validation/jalon_courant.yaml` à la clôture de chaque jalon.
- Toute modification de D3, D4, D5, D9, D12 ou D15 passe par un amendement de cet ADR ou un nouvel ADR, et le
  manager prévient les agents listés ci-dessus.
- Risques suivis : postcard ou serde qui changerait un octet (détecté par le fichier de référence) ; dérive de
  version entre `wasm-bindgen` et sa CLI (échec franc à la génération) ; taille de sauvegarde si la population
  grossit (mesurée par dev-perf au J1).

## Amendements

### A1 (2026-12-13) — Liquidation légale en arithmétique entière exacte (amende D7, D8, D10)

Revue de la fiche FIS-001 (question 2 de la fiche). **Constat mesuré** : avec le barème 2024, pour `R` entier de 0
à 399 999 € et `N` de 1 à 4 parts, le calcul en `f64` de la forme (8) de la fiche tombe sur 20 436 égalités
exactes à ,50 € et en arrondit **2 705 à tort vers le bas** (exemple : `N = 2,5`, `R = 182 516`, valeur exacte
37 668,50 €, donc 37 669 € légalement ; `f64` donne 37 668,499 999 999 99 et 37 668 €). Le défaut est donc
fréquent et visible sur la cible IR-REC comme sur les cas types.

**Décision.**

1. **Quantification des paramètres légaux** (complète D8), contrôlée au chargement (`DonneesInvalides`) et à
   `appliquer` (`ValeurHorsDomaine`), identique à la hausse et à la baisse : unité `euros` → euros entiers ;
   `part` → multiple de 0,0001 (un centième de point) ; `parts_fiscales` → multiple de 0,25. Une valeur est
   acceptée si `|x × q − k| ≤ 1e-9` pour l'entier `k` le plus proche (`q` = 1, 10 000 ou 4) ; l'état conserve
   la valeur **canonique** `k / q` (division `f64` correctement arrondie), pour que deux hôtes qui envoient
   `0.12` et `0.12000000000000001` produisent la même empreinte. Ces quanta sont ceux de la loi (taux publiés au
   centième de point au plus, montants en euros, quarts de part).
2. **Chaîne de liquidation en entiers** (complète D7) : toute étape qu'une fiche soumet à un arrondi légal se
   calcule en entiers exacts, non en `f64` : montants en euros entiers, parts en quarts de part, taux en
   dix-millièmes, produits et sommes intermédiaires en **millionièmes d'euro, type `i128`** (aucun dépassement
   possible pour des montants inférieurs à 2^53 €, D7). L'ordre de sommation à l'intérieur d'une liquidation
   devient indifférent. `f27_core` fournit : `Taux::en_dix_milliemes()`, `PartsFiscales::en_quarts()`,
   `Euros::en_entier()` (qui refusent une valeur non quantifiée) et un arrondi entier
   `Arrondi::appliquer_rationnel(numerateur: i128, denominateur: i128) -> i128` (dénominateur > 0, division
   euclidienne ; `EuroLePlusProche` = ⌊(2n + d) / 2d⌋). Le résultat revient en `Euros` (entier exact en `f64`).
   Les noms sont indicatifs ; le principe (aucun arrondi légal appliqué à un `f64` calculé) est le contrat.
3. **Hors liquidation, rien ne change** : poids, agrégats, médianes, comportements et paramètres du monde
   restent en `f64` selon D7 (somme ordonnée).
4. **Cohérence entre paramètres légaux** (complète D10) : la fiche liste les contraintes (bornes croissantes,
   séries indexées de même longueur, minimum ≤ plafond…) ; elles sont vérifiées au chargement et, à
   `appliquer`, sur la législation **projetée** (législation courante + commandes en attente + nouvelle
   commande). Une commande qui rendrait la législation incohérente est refusée (`ValeurHorsDomaine`) et
   n'entre pas au journal ; `pas_mensuel` ne peut donc jamais échouer pour incohérence. Déplacer tout un barème
   se fait dans l'ordre qui garde la cohérence ; une commande atomique sur plusieurs paramètres pourra être
   ajoutée en fin d'énumération au J1.

**Options écartées.** Arrondi intermédiaire au dix-millième d'euro puis arrondi légal (proposition de la fiche) :
exact seulement si la valeur vraie est un multiple de 0,0001 € — faux dès qu'un taux au centième de point
s'applique à des quarts de part (granularité 0,000 025 €) — et si l'erreur `f64` cumulée reste sous 0,000 05 €,
borne non démontrée ; il faudrait de toute façon la quantification du point 1. Calcul en centimes : la valeur
exacte a une granularité inférieure au centime. Crate décimale : une dépendance et un format de plus pour le
même résultat que des entiers.

**Conséquences.** dev-moteur ajoute les conversions et l'arrondi entier à `f27_core`, la quantification et la
cohérence projetée à la validation des paramètres ; les tests comparent FIS-001 à une référence Python en
`fractions.Fraction` sur une grille qui contient des égalités ,50. Le format de l'état ne change pas (les
paramètres restent des `f64` typés), donc pas de nouvelle `version_format`.

### A2 (2026-12-13) — Régularisations

- **D12** : `ErreurMoteur` comprend aussi `CommandeInvalide` (code `COMMANDE_INVALIDE`) pour un JSON de commande
  mal formé, ajoutée en fin d'énumération par dev-moteur.
- **D8, unités de jeu** (capital politique, capacité administrative, places parlementaires) : **pas au J0**.
  Aucune valeur du J0 ne les utilise, et une unité du schéma sans type dans `Unite` et `Valeur` ferait refuser
  le paquet par le moteur. Elles arrivent au J1, par un amendement qui fixe en même temps l'unité du schéma, son
  type dans `f27_core::unites` (ajout en fin d'énumération) et ses opérations permises, quand le document de
  design du J1 a fixé ces ressources.

### A3 (2026-12-14) — Régularisations de fin du J0 (amende D3, D4, D7, D9, D15)

Revue technique de fin du J0. Trois écarts au contrat ont été introduits pendant le jalon sans amendement. Ils
sont acceptés et écrits ici.

1. **Point de départ du format v1 (D3, D9).** Pendant le J0, les sorties de l'état sont devenues des colonnes
   typées (`ValeursSortie` : `Euros`, `PartsFiscales`, `Entier`, commit 5ebeaaf). Les octets postcard de `Etat`
   ont donc changé, sans incrément de `version_format`. C'est accepté pour trois raisons : aucune sauvegarde v1
   n'existait hors de la branche du jalon ; `main` n'avait pas de moteur ; la sauvegarde de référence
   `engine/tests/sauvegardes/partie_j0_v1.sav` a été régénérée dans le même commit. Le JSON des hôtes ne change
   pas (D12) : chaque colonne reste un tableau de nombres. **Le format v1 est celui de `Etat`, `Commande` et
   `CorpsSauvegarde` à la fusion du J0 sur `main`.** À partir de cette fusion, la règle de D3 s'applique sans
   exception : tout changement de la disposition de ces types passe en v2. Une sauvegarde de référence déjà
   fusionnée n'est jamais régénérée ; une nouvelle version ajoute son propre fichier `partie_j0_vN.sav`. La
   politique de migration pendant le développement (migrer ou refuser par `VersionIncompatible`) sera fixée
   au début du J1, par amendement, avant le premier changement de `Etat`.
2. **Deux fichiers de référence (D4).** « Fichier de référence unique » devient : deux fichiers, de rôles
   distincts, lus par tous les hôtes.

   | Fichier | Rôle | Données | Change quand |
   | --- | --- | --- | --- |
   | `engine/tests/reference/partie_j0.json` | Référence de contrat : empreintes mois par mois, banc `libm` | Fixtures `engine/tests/fixtures/` | Le moteur, le format de l'état ou les fixtures changent |
   | `tests/determinisme/banc_j0.json` (qa) | Déterminisme entre hôtes (natif, Python, Node, Chromium, Firefox, WebKit) sur 24 mois, avec refus, sauvegardes et reprises | Paquet de jeu réel `data/jeu/` | En plus des cas précédents, quand `data/jeu/` change |

   Règles. Toute modification de l'un des deux fichiers est justifiée dans le message de commit. Une
   modification de `banc_j0.json` sans changement de `data/jeu/` ni de `engine/` dans le même commit est
   suspecte et doit être expliquée. Une divergence entre hôtes ne se corrige **jamais** en régénérant un
   fichier de référence : c'est un défaut du moteur ou de la chaîne. Une divergence imputable à la chaîne WASM
   relève de la condition de révision 2 de l'ADR 0001.
3. **Borne technique des montants d'entrée de FIS-001 (D7, D15).** D7 refuse les montants de plus de 2^53 en
   valeur absolue. FIS-001 est plus strict : chaque montant d'entrée d'un foyer (`salaires_*`, `pensions_*`,
   `autres_revenus_nets_euros`, `charges_deductibles_euros`, `complement_rfr_euros`) est refusé au-delà de
   **2^49 €** en valeur absolue (`MONTANT_ENTREE_MAX`, `engine/crates/econ/src/fis001.rs`), avec
   `DonneesInvalides` au chargement de `menages.json`. Avec cette borne, toute somme de la liquidation reste
   sous 2^53 et revient en `Euros` sous forme d'entier exact. C'est une borne technique, pas une valeur
   économique, donc elle n'a pas sa place dans `params/`. Elle est la même pour tout foyer et dans les deux
   sens. Elle figure aussi dans `docs/DATA_CONTRACTS.md` (section `menages.json`) et dans le domaine de
   validité de FIS-001. Un mécanisme qui a besoin d'une autre borne la déclare dans sa fiche et dans cet ADR.
4. **Index.** `docs/adr/README.md` liste désormais les ADR acceptés et leurs amendements.

**Conséquences.** Aucun changement de code ni d'empreinte. À la fusion du J0, le manager prévient
`dev-moteur`, `qa`, `data-scientist` et `data-engineer` des points 1 à 3.

### A4a (2026-12-14) — Contrats du moteur pour la tranche B du J1 (amende D1, D3, D5, D6, D8, D9, D10, D12, D16 ; complète A1-4, A2, A3-1)

**Contexte.** Plan du J1, phase A, point 4 (`docs/adr/0004-consignes-j1.md`, partie 2), fiche `JEU-001` (section
« Contrat pour A4a », points 1 à 10), `docs/spec/design.md` révision 3 (§6.4.2, §6.4.3, §8, §11.1, §12.1),
mesures de `perf/rapport-j0.md`. Lecteurs : `dev-moteur` (B3), `dev-interface` (B4), `qa` (B8), `dev-perf` (B9),
`econometre` (JEU-001), `game-designer-systemes` (B2), `politologue` (B1), `data-engineer`. Chaque décision donne
l'option retenue, sa raison, ce qui la rendrait caduque et le moment où elle est codée (B3, B4, C ou D). Ce qui
relève d'A4b est seulement signalé (section 20). Les noms de types et de fonctions sont des contrats, sauf mention
« indicatif ».

#### 1. Calendrier (amende D16 ; B3)

- `Etat.mois = k` (`Mois`, `u32`) compte les mois simulés. Le pas `k → k+1` simule le **mois de jeu k+1** ; le
  mois de jeu 1 est le mois de départ. L'état d'indice k est donc « le début du mois de jeu k+1 » : c'est ce que
  l'interface affiche, et les commandes appliquées à l'indice k sont les décisions de ce mois.
- La date de départ est un paramètre de nature `jeu` en deux scalaires (D8) : `jeu.calendrier.depart_annee`
  (2027) et `jeu.calendrier.depart_mois` (6), unité `entier` (point 14), `hypothese_de_jeu`, inscrits par
  `game-designer-systemes` (B2). Ils sont lus à la création, contrôlés (mois de 1 à 12, année de 2000 à 2100,
  sinon `DonneesInvalides`) et copiés dans `Etat.calendrier`. Aucune date n'est écrite dans `web/`.
- `f27_core::calendrier` (nouveau module) : `MoisCivil { annee: u16, mois: u8 }`, `TrimestreCivil { annee: u16,
  trimestre: u8 }` (1 à 4, trimestres civils), `mois_civil(depart, numero_mois_de_jeu)`, `trimestre_de(MoisCivil)`,
  `rang_dans_trimestre(MoisCivil) -> u8` (1, 2 ou 3). Entiers seulement.
- Conséquences, avec juin 2027 : l'indice 0 est l'écran de lancement et le début de juin ; l'indice 12 est la fin
  de mai 2028 et le début de juin 2028, où s'ouvre le bilan d'étape (design §11.1) ; une partie du J1 s'arrête à
  l'indice 36.
- **Mois de résultats** : le premier mois de chaque trimestre civil (janvier, avril, juillet, octobre). C'est une
  règle du calendrier, pas une liste en paramètre : `jeu.publication.mois_resultats` disparaît de JEU-001 et
  `jeu.publication.delai_trimestres` vaut 1 et seulement 1 au J1 (tout autre valeur est refusée au chargement).
- **Pourquoi** : un seul indice entier dans l'état, une seule conversion vers la date, et la date de départ
  réglable sans toucher au code. **Caduque si** le jeu passe à un pas plus fin que le mois (calendrier au jour de
  `50-moteur.md`) : nouvel amendement.

#### 2. Trimestre agrégé des trois mois (B3 pour le cadre, C pour le contenu)

- L'économie réelle se calcule **une fois par trimestre civil**, dans le pas qui simule le troisième mois du
  trimestre, par une fonction pure unique `trimestre(…)` de `f27-econ` (signature détaillée par A4b). Ses entrées
  législatives sont les **trois législations mensuelles** du trimestre, chacune de poids 1/3 : la microsimulation
  est évaluée une fois par législation distincte (le plus souvent une seule) et la moyenne pondérée est faite
  dans l'ordre des mois.
- Les législations mensuelles du trimestre en cours se lisent dans `Etat.historique` (section 16 du point 3,
  publique) : législation initiale, puis changements datés. Il n'y a pas d'accumulateur législatif privé.
  `EconomieReelle` ne garde que des valeurs réelles (par exemple des flux mensuels réels, si une fiche en
  déclare).
- Trimestre de départ : si le mois de départ n'est pas le premier de son trimestre, les mois antérieurs (avril et
  mai 2027) comptent dans le trimestre avec la législation initiale. Le 2e trimestre 2027 est donc
  calculé avec le monde caché au pas `0 → 1`, et il est publié à l'indice 1 (juillet 2027), comme le veut le
  design §11.1.
- **La même fonction `trimestre`** sert à l'économie réelle (monde caché, chocs réels) et à chaque membre de
  l'ensemble (paramètres du membre, chocs du membre) : il y a un seul moteur, et l'écart entre réalité et
  prévision ne vient que des paramètres et des chocs.
- **Pourquoi** : changer une loi le dernier mois d'un trimestre ne pèse que pour un tiers de ce trimestre. Il n'y
  a donc pas d'effet de bord au changement de trimestre à exploiter, dans un sens comme dans l'autre. Le coût
  reste celui d'un trimestre. **Caduque si** un mécanisme validé exige une dynamique mensuelle de l'économie réelle
  (par exemple une crise de liquidité au mois) : la fiche le dit, et un amendement change ce point.
- L'opinion reste mensuelle (`POL-`). Elle lit le dernier trimestre réel clos et l'effet mécanique du mois
  (sorties de FIS-001 pour la législation du mois). Le détail relève de `POL-` et d'A4b.

#### 3. `Etat` v2 : sections, ordre et propriétaires (amende D3 et D8 ; JEU-001, point 1 ; B3)

L'ordre des sections ci-dessous est **gelé**. Une section nouvelle, une section déplacée ou des données qui
changent de section exigent un amendement. À l'intérieur d'une section, son propriétaire ajoute des champs **à la
fin** selon sa fiche validée : c'est un changement de disposition, qui suit la règle de version du point 15 mais
n'exige pas d'amendement.

| # | Champ | Type (crate) | Contenu | Propriétaire, moment |
| --- | --- | --- | --- | --- |
| 1 | `mois` | `Mois` (core) | Mois simulés | — |
| 2 | `graine` | `Graine` (core) | 40 bits | — |
| 3 | `flux` | `FluxAleatoires` (core) | États séquentiels des flux de `flux::NOMS` (point 5) | — |
| 4 | `legislation` | `TableParametres` (api) | Nature `legal` en vigueur ce mois | D8, A1 |
| 5 | `reglages` | `TableParametres` (api) | Nature `jeu`, et nature `monde` à distribution `fixe` (valeurs connues de tous) | Renommage de l'ancien `monde` |
| 6 | `calendrier` | `Calendrier` (core) | `depart: MoisCivil` | Point 1 |
| 7 | `monde_cache` | `MondeCache` (api, champs privés) | `ids`, `z*` et `θ*` des paramètres `monde` tirés (point 6) | JEU-001 ; lecture réservée (point 4) |
| 8 | `population` | `Population` (api) | Inchangé | D3 |
| 9 | `sorties` | `Sorties` (api) | Sorties de FIS-001 du mois | D3, A3 |
| 10 | `economie` | `EconomieReelle` (api, champs privés) | Trimestres réels `y*`, état macro réel, flux mensuels réels déclarés par une fiche | B3 : liste vide ; A4b : contenu macro |
| 11 | `publications` | `Publications` (conseil) | Historique initial, millésimes `y⁽¹⁾` et `y⁽²⁾` avec leur mois, estimations provisoires `ê`, état publié de départ des conseillers | JEU-001 |
| 12 | `conseillers` | `Conseillers` (conseil) | `μ`, `Σ` (triangle inférieur), membres `z_m`, `revision: u32`, projections du trimestre en cours par membre | JEU-001 |
| 13 | `etudes` | `Etudes` (conseil) | `en_cours`, `rendues`, `rangs` (liste triée par question) | JEU-001 |
| 14 | `ressources` | `Ressources` (api) | Capital politique, occupations de la capacité, places à l'ordre du jour (point 14) | B3 ; valeurs par B2 |
| 15 | `parlement` | `Parlement` (api) | File parlementaire minimale : textes déposés, étape, dates, calendrier d'application des textes adoptés | B3 ; `institutions-fr` |
| 16 | `historique` | `Historique` (api) | Changements de législation en vigueur, par mois : `Vec<(Mois, Vec<(id, valeur)>)>` | B3 ; sert au bilan (point 13) |
| 17 | `opinion` | `Opinion` (api, puis `polit`) | Variables d'état du bloc opinion | `POL-` (B1, C) |
| 18 | `arbres` | `Arbres` (api) | Nœuds débloqués, en préparation, drapeaux C1 et C2 | Phase D |
| 19 | `decrets` | `Decrets` (api) | Cartes affichées, options, choix | Phase D |
| 20 | `crises` | `Crises` (api) | Comptes à rebours, issues, défaite | Phase D |
| 21 | `lancement` | `Lancement` (api) | Famille et objectifs choisis à l'indice 0 | Phase D |

- Les sections 17 à 21 existent dès la v2, vides (une structure vide ne prend aucun octet en postcard). Le code
  de la phase D les **remplit** et ne crée aucune autre section : c'est la condition posée au plan.
- Règles de D3 inchangées : ni `HashMap` ni `HashSet`, entiers de taille explicite, aucun `f64` nu. Les réels
  latents (`z`, `μ`, `Σ`) sont des `Ratio`.
- **Pourquoi** : le monde caché et l'économie réelle non publiée sont isolés dans deux sections à champs privés.
  Les valeurs que tout le monde connaît (`reglages`) restent lisibles par les conseillers. Les sections réservées
  évitent les conflits de disposition entre les phases C et D. **Caduque si** la taille de la sauvegarde dépasse
  1 Mo : on sortirait alors du stockage les membres et les projections, recalculables (point 6).

#### 4. Aveuglement imposé par les crates et les types (amende D1 ; JEU-001, point 3 ; B3)

- Nouvelle crate **`crates/conseil`** (`f27-conseil`, `f27_conseil`), dépendant de `core` et `econ`, et plus tard
  de `polit` si cette crate est créée. Elle contient l'ensemble (tirage, retirage, mises à jour bayésiennes des
  études et de C2), les estimations provisoires, la prévision par membre et l'agrégation. `f27-api` dépend de
  `f27-conseil`. **Cargo interdit les cycles** : `f27-conseil` ne peut donc ni nommer `Etat`, ni `MondeCache`,
  ni `EconomieReelle`.
- `MondeCache` et `EconomieReelle` sont définis **uniquement** dans `f27-api`, avec des champs privés. On ne lit
  leur contenu que dans le module `api::reel`, qui regroupe le pas réel, la publication (économie et, plus tard,
  sondages de `POL-`), le signal des études et la révélation. C'est la liste fermée des lecteurs de JEU-001
  (règle d'aveuglement, points 2 et 3). Les accesseurs sont `pub(in crate::reel)`.
- `api::vue` contient la **seule** fonction qui construit les entrées des conseillers à partir de l'état :
  `contexte_prevision(&Etat) -> ContextePrevision`. Elle copie les sections 1, 2, 4, 5, 6, 8, 11, 12, 13 et 16,
  la partie publique de 14 et 15, et la base législative connue (lois adoptées et leur calendrier d'application). Elle ne
  lit jamais les sections 7 et 10. C'est le point de revue unique.
- **Ce que voit l'hôte.** Toute fonction de lecture exposée par les liaisons est classée **publique** ou
  **réelle**. Une lecture publique ne dépend pas du monde caché (effet mécanique, prévisions), ou n'en dépend
  qu'à travers une **observation** qu'une fiche prévoit et que le pas a déjà rangée dans l'état : publications,
  sondages de `POL-`, ressources, études rendues. Une lecture réelle (variables réelles non publiées, `θ*`) n'est servie qu'après
  `Terminer` (point 13) ou par l'accès de test Python. `agregats_territoires`, `agregat_national` et
  `sorties_foyers` restent publics tant qu'ils ne portent que l'effet mécanique de FIS-001. Une colonne qui
  dépendrait du monde caché les rendrait réels : leur fiche doit le dire, et l'interface passerait alors par une
  publication.
- Accès de test : `#[cfg(any(test, feature = "acces-test"))]`
  `api::reel::test::remplacer_monde_cache(&mut Etat, z: &[f64])` et `remplacer_economie(...)`. La liaison
  WASM n'active jamais `acces-test`. La liaison Python l'active (configuration maturin) et expose
  `Partie.acces_test_monde_cache()`, réservé aux tests et à l'analyse après partie. Un contrôle textuel de
  `make check` refuse tout appel à `acces_test` sous `playtest/robots/`. Les robots ne reçoivent que
  `vue_joueur()` (JSON) et rendent des commandes ; c'est le harnais qui détient la `Partie`.
- **Pourquoi** : la frontière d'une crate est vérifiée par le compilateur et ne coûte qu'un `Cargo.toml`. Une
  simple règle de visibilité de module laisserait passer `&Etat` en argument. **Caduque si** l'économie des
  membres demandait des variables réelles non observables : ce serait une faute de modèle, pas un motif pour
  ouvrir la frontière. L'état de départ des membres ne contient que des variables observables (A4b).

#### 5. Flux et tirages indexés (amende D5 ; JEU-001, point 2 ; B3)

- `flux::NOMS` devient `["monde", "evenements", "banc.libm", "chocs", "estimation", "ensemble"]` (ajout en fin
  seulement). Les états séquentiels des trois nouveaux noms existent dans `Etat.flux` mais ne servent pas.
- **Tirage indexé** (`f27_core::alea::tirage_indexe(graine, nom_flux, cle: &Cle) -> Xoshiro256pp`). Le
  sous-générateur est amorcé par BLAKE3 en dérivation de clé, avec le contexte
  `"france2027 2026-12 tirage indexe"`, sur `graine.to_le_bytes()` ‖ nom du flux en UTF-8 ‖ `0x00` ‖
  `postcard(cle)`. Les 32 octets donnent l'état du xoshiro256++ (comme D5). Pour une clé, on consomme les valeurs
  dans un ordre fixé par la fonction appelante. `Cle` est une énumération postcard dont les variantes ne
  s'ajoutent qu'en fin, et dont les identifiants sont des **chaînes stables**, pas des indices de liste :

  | Variante (indicatif pour les noms de champs) | Flux | Usage |
  | --- | --- | --- |
  | `Epsilon { parametre: String }` | `monde` | `ε_j` du monde caché |
  | `Choc { t: TrimestreCivil, type_choc: String }` | `chocs` | Chocs réels |
  | `ChocMembre { m: u16, t: TrimestreCivil, type_choc: String }` | `ensemble` | Chocs propres au membre m, de même loi que les chocs réels |
  | `Membres { revision: u32, parametre: String }` | `ensemble` | Permutation et uniformes de l'hypercube latin pour le paramètre |
  | `Provisoire { variable: String, t: TrimestreCivil, n: u8 }` | `estimation` | Bruit de `ê` |
  | `Revision { variable: String, t: TrimestreCivil }` | `estimation` | Bruit de `y⁽¹⁾` |
  | `Etude { question: String, rang: u32, parametre: String }` | `estimation` | Bruit du signal |
  | `Evenement { id: String, mois: u32 }` | `evenements` | Réservé à la phase D (décrets, crises) |

- Le monde caché, les chocs réels et tous les tirages de JEU-001 sont **indexés**, sans exception. Pas de flux
  `etudes` séparé : l'espace de clés suffit (variante acceptée par JEU-001). Les flux séquentiels ne servent plus
  qu'au banc `libm`.
- Uniformes : `uniforme_ouverte(x) = ((x >> 11) + 0,5) × 2⁻⁵³`, dans ]0, 1[ et jamais 0. Normale : `N = Φ⁻¹(u)`,
  une uniforme par tirage (point 7), sans méthode de rejet ni Box-Muller. Entier borné : `(x as u128 × n) >> 64`.
- **Pourquoi** : le bruit ne dépend ni des commandes ni de l'ordre des actions (même terme pour une mesure, la
  mesure opposée ou rien) ; relancer une étude rend le même signal ; ajouter une variable, un type de choc ou un
  paramètre ne décale aucun autre tirage ; le robot « statu quo » voit les mêmes chocs que le joueur (bilan,
  design §12). Le coût est d'un BLAKE3 par clé, environ 2 000 clés par prévision, moins d'une milliseconde.
  **Caduque si** un mécanisme a besoin d'un processus aléatoire dont l'état dépend du chemin. Il prendrait une clé
  par pas, sans flux séquentiel ; on ne rouvrirait les flux séquentiels que par amendement.

#### 6. Monde caché et loi des conseillers (JEU-001, points 1 et 6 ; B3)

- `P` = paramètres de nature `monde` à distribution non `fixe` présents dans `params.json`, triés par `id`. Les 12
  paramètres actuels y entrent, même ceux qu'aucun mécanisme n'utilise encore : c'est sans effet, et les questions
  d'étude sont listées à part dans JEU-001.
- Création : `ε_j = N(Epsilon{id_j})`, `z* = L ε` avec `L Lᵀ = C`. On prend `C = I` tant qu'A4b n'a pas fixé les
  corrélations par école. Puis `θ*_j = F_j⁻¹(Φ(z*_j))`.
- Loi des conseillers : `μ` (P réels) et `Σ` **dense**, rangée en triangle inférieur par lignes, soit
  `P(P+1)/2` réels. Au départ, `μ = 0` et `Σ = C`. Après une mise à jour, on recalcule seulement le triangle
  inférieur : la symétrie tient par construction. Si Cholesky rencontre un pivot `≤ 0`, l'erreur est
  `ErreurMoteur::CalculNumerique` (nouvelle variante) : c'est un bogue de modèle, sans repli silencieux.
- Membres : pour chaque paramètre j, on tire la permutation `π_j` (Fisher-Yates) et `M` uniformes avec la clé
  `Membres{revision, id_j}`. Ensuite `n_{m,j} = Φ⁻¹((π_j(m) − 1 + U_{m,j}) / M)` et `z_m = μ + L_Σ n_m`.
  **Pas d'Iman-Conover au J1** : la corrélation vient de la transformation linéaire, et le test de couverture de
  JEU-001 juge le résultat. L'ajouter plus tard changerait les tirages, donc la version de format. Les membres
  sont **stockés** dans l'état (`M × P` réels), pour qu'une divergence de Cholesky entre hôtes se voie dans
  l'empreinte dès le pas où elle apparaît.
- Taille : pour `P = 150`, `Σ` pèse 11 325 réels (91 Ko) et les membres 4 500 réels (36 Ko). Avec la sauvegarde
  de 196 Ko mesurée au J0, on reste sous 1 Mo. **Caduque si** `P > 150` ou si la sauvegarde dépasse 800 Ko : on
  passerait alors à `μ` plus un journal de mises à jour de rang faible (préférence de JEU-001), par amendement.
- `F_j⁻¹` au J1 : loi triangulaire (min = `basse`, mode = `centrale`, max = `haute`), forme fermée avec `sqrt` ;
  loi uniforme sur [`basse`, `haute`]. La loi normale tronquée attend la convention de son écart-type, que le
  schéma ne porte pas (A4b, avec `econometre`). Tant qu'elle n'est pas fixée, un paramètre `normale_tronquee` dans
  `P` est refusé au chargement (`DonneesInvalides`).

#### 7. Fonctions mathématiques déterministes (amende D6 ; JEU-001, point 7 ; B3)

- `f27_core::math` ajoute `erfc` (de `libm`, version épinglée inchangée), `phi(x) = 0,5 × erfc(−x / √2)` et
  `phi_inv(p)` (Wichura AS 241, PPND16 : polynômes rationnels, `ln` de `libm` et `sqrt`, précision relative
  d'environ 1e-16). `phi_inv` refuse `p ∉ ]0, 1[` avec `CalculNumerique`.
- `f27_core::lois` : `quantile_triangulaire`, `quantile_uniforme` (et la normale tronquée en A4b).
- `f27_core::algebre` : Cholesky sur le triangle inférieur rangé (boucles dans l'ordre des lignes, sommes
  internes avec `somme_ordonnee`) ; produits matrice-vecteur dans l'ordre des indices.
- `f27_core::stats` : quantile empirique de type 7, sur un tri par `(valeur.total_cmp, m)`. Les clés sont toutes
  distinctes, donc le résultat ne dépend pas de l'algorithme de tri.
- Banc : `banc_libm()` reste **inchangé**, pour que sa référence du J0 reste valable. Un nouveau `banc_math()`
  calcule `erfc`, `phi`, `phi_inv`, les deux quantiles et un Cholesky sur des matrices fixées, avec une empreinte
  propre, comparée entre les six hôtes de `banc_j0.json` (A3-2).
- **Pourquoi** : l'inversion ne demande qu'une uniforme par normale, ce qui est nécessaire à l'hypercube latin et
  au test du miroir des études ; AS 241 n'emploie que des opérations exactes en IEEE 754, plus `ln` de `libm`.
  **Caduque si** `banc_math` diverge entre hôtes : la condition de révision 2 de l'ADR 0001 s'appliquerait.

#### 8. Ordre de `pas_mensuel` (amende D10 ; JEU-001, point 4 ; B3, rempli en C et D)

Pas `k → k+1`, qui simule le mois de jeu k+1, de date `d` et de trimestre `t` :

1. refus si la partie est terminée (`ErreurMoteur::PartieTerminee`, nouvelle variante) ;
2. **commandes validées**, dans l'ordre du journal : débit exact des `Prix` (point 10), dépôts dans la file
   parlementaire, `LancerEtude` (rang et mois de rendu fixés), effets immédiats (décrets en phase D, commande de
   banc `FixerParametreLegal`) ;
3. **calendrier et Parlement** : avancement des procédures ; application des changements de législation dont la
   date d'effet est `d`, inscrits dans `historique` ;
4. **mois réel** : sorties de FIS-001 pour la législation du mois ; flux mensuels réels s'il y en a ;
5. si `d` est le 3e mois de `t` : **trimestre réel** `y*_t = trimestre(θ*, chocs réels de t, législations des
   trois mois, état réel)`. Si C2 est débloqué, la **projection de `t` par chaque membre** est recalculée en
   même temps, depuis l'état publié de départ, avec les trois législations et les chocs du membre : elle sert à
   l'étape 8 ;
6. si `d` est le 3e mois de `t` : **publication** de `y⁽¹⁾_t` (avec le bruit `Revision{v, t}` si les révisions
   sont actives), puis de `y⁽²⁾_{t−1} = y*_{t−1}`, et enregistrement de l'écart `y⁽¹⁾_t − ê_{t,3}` (point 12) ;
7. si publication : **recalage d'état** : l'état publié de départ des conseillers devient celui de `t` ;
8. si publication et C2 débloqué : **apprentissage C2** de `(μ, Σ)`, avec les projections de l'étape 5 (faites
   avant le recalage). L'ordre entre 7 et 8 ne change donc rien au résultat ;
9. **études rendues** ce mois-ci (mois de rendu = k+1) : signal lu dans `api::reel`, puis mise à jour bayésienne
   par question (ordre des identifiants), puis par rang ;
10. **retirage des membres**, une fois au plus, si `(μ, Σ)` a changé en 8 ou 9 (`revision += 1`) ;
11. **estimations provisoires** du trimestre `t'` qui contient le mois de jeu k+2 (celui que le joueur va
    jouer), avec `n' = rang_dans_trimestre`. Chaque membre projette `t'` depuis l'état publié de départ, avec les
    mois de `t'` déjà simulés, puis la législation connue (en vigueur, et adoptée avec une date d'effet) pour les
    mois restants. On calcule `ê_{v,t',n'} = méd_m + g κ_{n'} σ_v N(Provisoire{v, t', n'})`, et le résultat est
    stocké dans `publications` ;
12. **opinion** (`POL-`), puis **ressources** du mois : gain de capital politique, libération de capacité,
    places ;
13. `mois ← k+1`.

- Les étapes 5 (avec C2) et 11 exécutent l'ensemble **dans le pas, en séquence** : jamais de parallélisme dans
  un pas (D6). Leur coût est de 30 trimestres de membre, ou de 60 en fin de trimestre avec C2 (point 18). Une mémorisation pure des projections, par
  `(revision, état publié, législations du trimestre)`, gardée hors de l'état, est permise.
- **Pourquoi** : c'est l'ordre de JEU-001, complété par le calendrier, le mois réel et l'entrée exacte de C2.
  Stocker `ê` garde l'affichage de l'écart à la publication après un chargement, et le rend identique pour les
  robots. **Caduque si** le pas complet dépasse 1 s au 95e centile en WASM sur la machine de référence malgré la
  mémorisation : on passerait au repli du point 18.

#### 9. Prévision d'ensemble pure par membre, cache et Workers (JEU-001, point 8 ; B3 et B4)

```rust
// f27_conseil — signatures de contrat
pub struct ContextePrevision { /* postcard : mois, graine, calendrier, législation, historique, base connue,
    reglages, population, publications, conseillers (θ_m de chaque membre), études rendues */ }
pub enum Horizon { Ans3, Ans10, BilanAnnee }          // 12 trimestres, 40 trimestres, rejeu de l'année (point 13)
pub fn prevoir_membre(ctx: &ContextePrevision, m: u16, lot: &Lot, horizon: Horizon)
    -> Result<ResultatMembre, ErreurMoteur>;           // pure ; un seul scénario pour un membre
pub fn agreger(ctx: &ContextePrevision, lot: &Lot, horizon: Horizon,
               variantes: &[ResultatMembre], references: &[ResultatMembre])
    -> Result<Prevision, ErreurMoteur>;                // exige m = 1..M dans l'ordre et les mêmes empreintes
```

- `prevoir_membre` est une fonction pure de `(ctx, m, lot, horizon)`. Elle simule **un** scénario pour un
  membre, avec ses chocs `ChocMembre{m, …}`. Le résultat porte `m`, l'empreinte du contexte, l'empreinte du lot et
  l'horizon. La **référence** est le même calcul avec le lot de base (`NatureLot::Base`, sans changement). Les
  mêmes chocs servent pour la variante et pour la référence : ce sont des nombres aléatoires communs. L'effet par
  membre (variante moins référence) se calcule dans `agreger`.
- La `Partie` garde aussi, hors de l'état, les résultats par membre de la référence de chaque horizon. Elle les
  calcule en premier (`previsions_a_preparer`), et `integrer_prevision` les reprend : une variante ne coûte
  ensuite qu'une simulation par membre. Si la référence manque, `integrer_prevision` la refuse
  (`PrevisionIncoherente`) et `prevoir` la calcule. Pour `BilanAnnee`, la variante est le lot de nature
  `Historique` (législation effective mois par mois, tirée de `historique`) et la référence la législation
  initiale constante.
- `agreger` refuse un ensemble incomplet, désordonné ou mélangé (`ErreurMoteur::PrevisionIncoherente`, nouvelle
  variante). Médiane et quantiles suivent JEU-001 (`q_b`, `q_h` lus dans `reglages`). Les sommes sont faites dans
  l'ordre des membres. Aucun calcul ne se fait en JavaScript : le pont ne fait que remettre les résultats dans
  l'ordre de `m`.
- **Empreintes** : `empreinte_contexte` (BLAKE3, contexte `"france2027 2026-12 contexte prevision"`, sur postcard
  du contexte) et `empreinte_lot` (point 10). La clé de cache d'une prévision est `(empreinte d'état, empreinte du
  lot, horizon)`.
- **Cache** : `Partie` garde un cache des `Prevision` **hors de l'état**. Il n'est ni sauvegardé, ni haché, et il
  est vidé à chaque `avancer_mois` et à chaque `charger`. Il est rempli par `integrer_prevision` (résultats des
  Workers) ou par `prevoir` (calcul séquentiel). C'est une pure mémorisation : il ne change aucun résultat, il les
  rend instantanés (« version déjà prévue », design §6.4.2).
- **Navigateur (B4)** : un Worker « moteur » unique tient la `Partie` et sert l'immédiat (règles, bornes, effet
  mécanique, prix partiel) ; il ne calcule **jamais** de prévision quand le groupe existe. À côté, un **groupe de
  `K` Workers de prévision**, avec `K = min(4, max(2, ⌊hardwareConcurrency / 2⌋))`, chacun avec sa propre instance
  WASM. Après chaque `avancer_mois` ou `charger`, le Worker moteur produit `contexte_prevision()` (postcard,
  quelques centaines de Ko, population comprise) et le diffuse au groupe. Une demande de prévision ne transporte
  ensuite que le lot et l'horizon. Les membres sont distribués **un par un** (file dynamique) ; chaque résultat
  revient avec un petit résumé JSON qui sert aux points de progression. Quand les 30 sont arrivés, le pont appelle
  `integrerPrevision` sur le Worker moteur.
- **Annulation** : toute modification du brouillon annule la prévision en cours. Le groupe retire les membres pas
  encore commencés et ignore les résultats d'un lot périmé (contrôle par empreinte). Un membre déjà commencé finit
  en 50 à 150 ms. On ne tue pas de Worker.
- **Préparé pendant l'avance** : `Partie::previsions_a_preparer() -> Vec<(Lot, Horizon)>` (fonction pure de
  l'état) liste, dans l'ordre, la base `Ans3`, chaque option des cartes de décret affichées, chaque demande de
  groupe apparue, puis la base `Ans10`. L'hôte les calcule en arrière-plan dans cet ordre : c'est l'hôte qui
  orchestre, mais il ne choisit pas quoi prévoir.
- Pas de `SharedArrayBuffer` : des messages et des `ArrayBuffer` suffisent, sans exigence d'isolation
  inter-origines.
- Python et robots : `Partie.prevoir(lot, horizon)` séquentiel ; la fonction libre `prevoir_membre` est exposée
  pour les tests. Le parallélisme des robots se fait entre parties (processus).
- **Pourquoi** : parallèle par construction, déterministe parce que chaque membre est pur et que l'agrégation suit
  l'ordre des membres ; le Worker moteur reste libre pour les réponses à 0,1 s. **Caduque si** la mémoire des `K`
  instances fait dépasser 300 Mo (mesure de B9) : on réduirait `K` ou on partagerait la population, par amendement
  de ce point.

#### 10. `Lot`, commandes, prix, refus structurés et `bornes(id)` (amende D10 et D12 ; complète A1-4 ; JEU-001, point 5 ; B3)

**`Lot`** : `Lot { nature: NatureLot, changements: Vec<Changement { id: String, valeur: f64 }> }`, avec
`NatureLot = Base | TexteBudgetaire | TexteOrdinaire | TexteRectificatif | Retrait | Decret | Historique`, ajouts
en fin (`Base` et `Historique` servent aux prévisions ; une commande qui les porte est refusée par
`COMMANDE_INVALIDE`). Forme
canonique : changements triés par `id` (ordre des octets), sans doublon, valeurs ramenées au quantum (A1-1). Le
moteur canonise tout lot reçu. `empreinte_lot` = BLAKE3 (contexte `"france2027 2026-12 lot"`) de postcard du lot
canonique. La date d'effet se déduit de la nature et du calendrier, par le moteur, jamais par l'hôte.

**Commandes ajoutées en fin d'énumération** (JSON `{"type": …}`, D10) :

| Variante | JSON | Effet | Moment |
| --- | --- | --- | --- |
| `Deposer { lot }` | `{"type": "Deposer", "lot": {"nature": "TexteOrdinaire", "changements": [{"id": "…", "valeur": 0.12}]}}` | Le texte entre dans la file parlementaire ; le prix est débité au pas | B3 |
| `LancerEtude { question }` | `{"type": "LancerEtude", "question": "…"}` | Point 11 | B3 (machine), C (questions) |
| `Terminer` | `{"type": "Terminer"}` | Point 13 | B3 (porte), D (écrans) |

Les commandes de la phase D (décrets, nœuds, 49.3, session extraordinaire, ralliement, lancement) s'ajoutent en fin
d'énumération sans amendement, si elles suivent ce point : validation par le moteur, prix calculé par le moteur,
refus structurés.

**Prix et journal.** `Partie::prix(&Commande) -> Result<Prix, ErreurMoteur>` est la **seule** fonction de coût.
`Prix { capital_politique: { base, rejet_prevu, ralliement, total }, capacite: { points, debut, liberation },
places: { nombre, jusqu_a }, depense_euros, complet: bool }`, en unités de jeu entières (point 14). La part
« rejet prévu » vient de la `Prevision` du lot : le cache s'il est rempli, sinon un calcul séquentiel. Elle se
calcule ainsi : médiane sur les 30 membres de la part de perte pondérée, puis conversion de `params/jeu/` (design
§6.1). `Partie::prix_immediat(&Commande)` rend `complet = false` et `rejet_prevu = null` pour le bandeau partiel.
`appliquer` calcule `prix` (complet) et le contrôle contre les ressources **projetées** (ressources courantes moins
les prix en attente, comme la législation projetée d'A1-4). Il range ensuite `CommandeValidee { commande, prix }`
dans la file et dans le journal, et rend le `Prix`. `pas_mensuel` débite exactement ce `Prix`. L'hôte ne fournit
jamais de prix : un champ `prix` dans le JSON d'une commande est refusé (`COMMANDE_INVALIDE`, `deny_unknown_fields`).

**Refus structurés.** Nouvelle variante `ErreurMoteur::Refus { refus: Refus }`, de code `"REFUS"`. En WASM, le
message est `REFUS: ` suivi du JSON du refus ; en Python, l'exception porte l'attribut `refus` (un `dict`).

```json
{"motif": "HORS_BORNE", "parametre": "fiscal.ir.bareme.tranche_2.taux", "contrainte": "unite.part",
 "valeur_demandee": 1.2, "admissible": {"min": 0.0, "max": 1.0, "quantum": 0.0001}, "unite": "part",
 "ressource": null, "date_possible": null}
```

Motifs (liste fermée, ajouts en fin) : `HORS_BORNE`, `INCOHERENCE` (contrainte entre paramètres, avec les `id` en
cause), `PARAMETRE_INCONNU`, `PARAMETRE_NON_MODIFIABLE`, `RESSOURCE_INSUFFISANTE` (`ressource`, `requis`,
`disponible`, `date_possible`), `CAPACITE_ETUDES_PLEINE`, `QUESTION_INCONNUE`, `HORS_CALENDRIER` (par exemple
aucun texte en août), `LOT_VIDE`, `PARTIE_TERMINEE`. Les valeurs sont dans l'unité du registre, avec leur unité ;
la mise en forme pour le joueur relève de l'interface. Une commande refusée n'entre pas au journal et ne change
rien. La commande de banc `FixerParametreLegal` garde ses erreurs du J0 (`ValeurHorsDomaine`…), pour que les
fichiers de référence restent valables. Les commandes nouvelles n'emploient que `Refus`. La règle d'A1-4 (refus,
législation projetée, pas d'incohérence possible au pas) est inchangée ; seule la forme de l'erreur change.

**Bornes.** `Partie::bornes(id: &str, brouillon: &Lot) -> Result<Bornes, ErreurMoteur>` rend `{ id, unite,
quantum, valeur_courante, min, max, contraintes: [{ id_contrainte, borne: "min"|"max", parametres }] }`, les
autres paramètres du brouillon étant fixés. Les sources des bornes sont le domaine de l'unité, le quantum, les
contraintes de cohérence de la fiche, puis, en phase C, les bornes légales de `rules/` (contrat de données en
A4b). **Contrat** : toute valeur quantifiée de `[min, max]` est acceptée par la validation avec ce brouillon, et
toute valeur hors de l'intervalle est refusée avec `HORS_BORNE` ou `INCOHERENCE`, qui citent la même borne. Si
une contrainte ne donne pas d'intervalle, le moteur rend l'intervalle le plus large qui respecte ce contrat, et la
fiche le signale. L'interface peut donc refuser sans rien envoyer (design §6.4.1) : elle applique `bornes` et
reste d'accord avec le moteur, à la hausse comme à la baisse.

**Immédiat.** `Partie::immediat(&Lot) -> Result<Immediat, ErreurMoteur>` rend les règles avant et après, le refus
éventuel, l'effet mécanique (recettes ou dépenses en année pleine, gagnants et perdants mécaniques par segment, qui
dépend de la colonne `segment` de B0) avec `nature: "mecanique_avant_comportements"`, et le prix immédiat. Elle
ne fait qu'une passe de microsimulation, sans ensemble.

- **Pourquoi** : l'hôte ne calcule ni ne transmet aucun coût ; le cache rend le coût affiché identique au coût payé
  sans recalcul de 5 s au dépôt ; le prix rangé au journal garde le pas rapide et `f(état, commandes)` exact.
  **Caduque si** un coût devait dépendre d'un événement postérieur au dépôt (par exemple un coût payé à
  l'adoption) : ce serait une autre commande, avec son propre prix au moment de son application.

#### 11. Études (JEU-001, point 5 ; B3 pour la machine, C pour les questions)

- `LancerEtude { question }` : la question doit figurer dans la liste de JEU-001, portée par `reglages` en
  scalaires indexés (A4b pour le format exact ; les tests de B3 utilisent une liste de banc). Refus possibles :
  `QUESTION_INCONNUE`, `CAPACITE_ETUDES_PLEINE` (études en cours, y compris en attente, contre
  `simultanees_base` ou `simultanees_c1`), `RESSOURCE_INSUFFISANTE` si un coût en capital politique non nul est
  un jour fixé (il est nul au J1, design §8), `PARTIE_TERMINEE`. La dépense budgétaire passe par `FIN-` et ne
  provoque aucun refus.
- Lancée à l'indice k, l'étude reçoit au pas le rang `n = rangs[q] + 1` et le mois de rendu `k + D` (D = délai de
  base ou délai C1, lu au lancement) : son signal est intégré à l'étape 9 du pas qui mène à l'indice `k + D`, et il
  est visible à cet indice. Le signal est `s_j = z*_j + τ N(Etude{q, n, id_j})`. Il est rangé dans `rendues`, et
  la mise à jour se fait dans `f27-conseil` sur des nombres seulement.
- Conséquence de calendrier : une étude lancée à l'indice 0 avec D = 12 revient à l'indice 12, c'est-à-dire à
  l'ouverture du bilan d'étape, pas après (question 1 du rapport).

#### 12. Publications à l'état initial (JEU-001, point 10 ; B3 pour la règle, A4b pour les données)

- À l'indice 0, sont publiés tous les trimestres **antérieurs au trimestre de départ** : jusqu'au 1er trimestre
  2027 pour un départ en juin 2027. Ils viennent du paquet de données (`historique_initial`, format en A4b) et ne
  sont **pas révisés** en partie (`y⁽¹⁾ = y⁽²⁾` = valeur du paquet). Le moteur refuse un paquet dont l'historique
  ne s'arrête pas au trimestre qui précède celui du départ (`DonneesInvalides`).
- Première publication en partie : le 2e trimestre 2027, calculé au pas `0 → 1` et visible à l'indice 1 (juillet
  2027). Première révision : à l'indice 4 (octobre 2027).
- L'écart « estimation des conseillers » `y⁽¹⁾_t − ê_{t,3}` existe pour tout trimestre dont le 3e mois a été
  précédé d'une estimation. Pour le 2e trimestre 2027, `ê_{T2,3}` est calculée à la création (étape 11 jouée par
  `etat_initial`).
- Au J1, les trimestres antérieurs au départ sont un **scénario** (le 1er trimestre 2027 n'est pas encore connu) :
  `data-engineer` et `eco-macro` les construisent et les marquent comme tels (A4b).

#### 13. Clôture, révélation et lectures réservées (design §12.1 ; B3 pour la porte, D pour les écrans)

- `Commande::Terminer` est acceptée à l'indice 12 (bilan d'étape), à l'indice 36 ou après une défaite (section
  `crises`), et nulle part ailleurs (`HORS_CALENDRIER`). Elle **ne change pas l'état** : elle entre au journal au
  mois courant, n'ajoute aucune empreinte, et la `Partie` passe en lecture seule. `avancer_mois` renvoie alors
  `PartieTerminee`, et `appliquer` un refus `PARTIE_TERMINEE`. `charger` et `rejouer` restaurent la clôture à
  partir du journal.
- `Partie::revelation() -> Result<Revelation, ErreurMoteur>`, servie par `api::reel`, renvoie
  `ErreurMoteur::PartieEnCours` (nouvelle variante) avant `Terminer`. Contenu : `θ*`, la position de chaque `θ*_j`
  dans la loi courante des conseillers (quantile), les erreurs de prévision par canal. Le détail relève de JEU-001
  et des écrans de la phase D. L'interface ne lit jamais le monde caché autrement.
- `Partie::ecart_reel_statu_quo()` (après `Terminer` seulement) simule, dans le moteur, le robot « statu quo »
  sur la même graine et rend l'écart réel du design §12.1.
- **« Écart estimé par les conseillers »** (chemin « Continuer ») : retenu, **sans repli nécessaire**. C'est une
  prévision d'horizon `BilanAnnee`. Chaque membre rejoue les trimestres de la partie depuis l'historique initial,
  avec la loi courante des conseillers et ses propres chocs, une fois avec la législation réellement en vigueur
  mois par mois (section `historique`) et une fois avec la législation initiale constante. Le coût est de
  `2 × 30 × 4` trimestres de membre, du même ordre qu'une prévision à 3 ans (point 18). C'est une lecture
  publique : elle ne lit pas le monde caché. Repli du design (« écart annoncé pour la fin de partie ») si sa
  mesure dépasse 5 s au 95e centile.
- Limite connue, non traitée au J1 : la graine est affichée, donc un joueur peut sauvegarder avant `Terminer` et
  recharger, ou rejouer le même monde en statu quo. Le jeu local ne peut pas l'empêcher sans serveur. La
  révélation journalisée rend la chose visible dans une partie partagée.

#### 14. Unités de jeu (amende D8 ; complète A2 ; JEU-001, point 9 ; B3, valeurs par B2)

Vocabulaire du registre (schéma) et types de `f27_core::unites`, ajoutés en fin :

| Unité du registre | Type | Représentation | Opérations permises |
| --- | --- | --- | --- |
| `entier` | `Entier` | `i64`, quantum 1 | Comparaison ; sert aux comptes (membres, études simultanées), aux rangs, à l'année et au mois civils |
| `booleen` | `bool` | 0 ou 1 au registre | — (par exemple `jeu.publication.revisions_actives`) |
| `capital_politique` | `CapitalPolitique` | `i64`, quantum 1 | `+`, `−` contrôlés (plancher et plafond lus dans `reglages`), comparaison |
| `capacite_administrative` | `CapaciteAdministrative` | `i64`, quantum 1 | Idem ; occupation et libération |
| `places_ordre_du_jour` | `PlacesOrdreDuJour` | `i64`, quantum 1 | Idem |

- Ressources **entières** : un coût s'affiche et se paie sans arrondi caché. Toute conversion d'un réel en unité
  de jeu (rejet prévu, gain lié à la popularité) arrondit une seule fois, par
  `f27_core::arrondi::entier_le_plus_proche(x)` : au plus proche, la demie s'éloignant de zéro (symétrique autour
  de 0), écrit avec `trunc` et `abs`, sans `round` (D6). Un registre qui donne une valeur non entière à ces unités
  est refusé au chargement.
- Pas d'opération croisée : `CapitalPolitique + CapaciteAdministrative` ne compile pas, ni `Euros × Entier`.
  Les durées restent en `mois` (`DureeMois`).
- Une liste en paramètre s'écrit en scalaires indexés (D8). Le profil `κ` de JEU-001 devient
  `jeu.estimation.profil_mois_du_trimestre.mois_<k>` (k = 1 à 3, `sans_dimension`).
- **Caduque si** l'équilibrage exige des fractions de point (gain de 0,5 par mois) : on changerait le quantum
  (dixième de point) pour toutes les ressources à la fois, par amendement.

#### 15. Versions des sauvegardes (amende D9 ; complète A3-1 ; B3)

- `version_format` augmente **à chaque fusion sur `main`** qui change la disposition de `Etat`, de `Commande`, de
  `CommandeValidee`, de `CorpsSauvegarde` ou de la clé `Cle` (point 5). Sur une branche, la version reste
  « celle de `main` + 1 » tant que la disposition bouge. La v2 est celle de la PR de la phase B.
- **Avant la bêta, aucune migration** : une sauvegarde d'une autre version est refusée par `VersionIncompatible`,
  proprement (aucune panique, message lisible), et l'interface propose une nouvelle partie. Dès la bêta, chaque
  version a sa migration testée, comme D9 le prévoit.
- Une sauvegarde de référence par version : `engine/tests/sauvegardes/partie_j0_vN.sav` (nom d'A3-1), jamais
  régénérée une fois fusionnée. Son sha256 est figé dans `engine/tests/sauvegardes/SHA256SUMS`, et un test le
  contrôle. Un test charge la référence de la version courante et vérifie que chaque référence plus ancienne est
  refusée par `VersionIncompatible`.
- `CorpsSauvegarde` v2 : `journal: Vec<(u32, CommandeValidee)>` (prix compris) ; les autres champs sont inchangés.
- `rejouer` recalcule tout, prix compris (prévisions séquentielles : lent, réservé au débogage et à `qa`). Une
  commande refusée au rejeu ou un prix différent donne `RejeuDivergent { mois }`, ce qui corrige le défaut noté à la
  fin du J0. `charger` reste le chemin rapide.
- **Pourquoi** : pas de migration à écrire pendant que tout bouge, un refus franc plutôt qu'un chargement faux,
  et une trace figée de chaque format. **Caduque** à la bêta, comme prévu.

#### 16. Télémétrie de test et sections réservées (conditions de l'architecte ; B4, B8, D)

- La télémétrie de test (P7, P8) vit **côté hôte** (Worker ou interface). Elle n'écrit rien dans `Etat` ni dans
  le journal, n'appelle aucune fonction qui modifie la partie, est désactivée par défaut, et ne fait aucun appel
  réseau dans les tests. Elle n'a aucun point d'accroche dans le moteur.
- Le code de la phase D ne remplit que les sections 17 à 21 du point 3 (et ajoute ses commandes en fin
  d'énumération, point 10). Tout autre changement de disposition de `Etat` exige un amendement.

#### 17. API ajoutée (complète D12)

| Rust (`Partie` sauf mention) | TypeScript (WASM) | Python | Classe |
| --- | --- | --- | --- |
| `appliquer(c) -> Result<Prix, _>` (modifié) | `appliquer(json): string` (prix JSON) | `appliquer(json) -> str` | — |
| `journal() -> &[(Mois, CommandeValidee)]` (modifié) | `journal(): string` | id. | publique |
| `pas_mensuel(&Etat, &[CommandeValidee], &Donnees)` (modifié) | — | — | — |
| `prix`, `prix_immediat`, `bornes`, `immediat` | `prix(json)`, `prixImmediat(json)`, `bornes(id, lotJson)`, `immediat(lotJson)` | id. en snake_case | publique |
| `contexte_prevision() -> Vec<u8>`, `empreinte_contexte()` | `contextePrevision(): Uint8Array` | id. | publique |
| `f27_conseil::prevoir_membre` (fonction libre) | `prevoirMembre(ctx, m, lotJson, horizon): Uint8Array` + `resumeMembre(octets): string` | id. | publique |
| `integrer_prevision(lot, horizon, &[octets])`, `prevoir(lot, horizon)`, `prevision_en_cache(lot, horizon)` | `integrerPrevision`, `prevoir`, `previsionEnCache` | id. | publique |
| `previsions_a_preparer()` | `previsionsAPreparer(): string` | id. | publique |
| `vue_joueur()` | `vueJoueur(): string` | id. | publique |
| `terminer()` (raccourci de `appliquer(Terminer)`), `revelation()`, `ecart_reel_statu_quo()` | id. en camelCase | id. | réelle, après `Terminer` |
| `acces_test_monde_cache()` | **absent** | feature `acces-test` | test |
| `banc_math()` (fonction libre) | `bancMath(): string` | id. | — |

Nouvelles variantes d'`ErreurMoteur`, en fin et dans cet ordre : `Refus` (`REFUS`), `PartieTerminee`
(`PARTIE_TERMINEE`), `PartieEnCours` (`PARTIE_EN_COURS`), `PrevisionIncoherente` (`PREVISION_INCOHERENTE`),
`CalculNumerique` (`CALCUL_NUMERIQUE`). Les formes JSON exactes (`Prix`, `Bornes`, `Immediat`, `Prevision`,
`VueJoueur`) sont fixées par `dev-moteur` dans `docs/DATA_CONTRACTS.md` (section « API du moteur ») avant que B4
ne les consomme. Le contrat de messages du groupe de Workers est laissé à `dev-interface` dans le cadre du point 9.
La règle eslint de D6 s'applique au code du groupe (`web/src/moteur/`).

#### 18. Temps de réponse du design §6.4.3 : verdict

Unité de coût : le **trimestre de membre** `T_q`, soit un appel à `trimestre` pour un membre, avec une passe de
microsimulation. Base mesurée au J0 : FIS-001 sur 5 000 foyers prend 1,86 ms en natif hors empreinte, soit environ
3,9 ms en WASM (rapport 2,1). Hypothèses : `T_q ≈ 4 ms` en WASM pour la tranche B, de 8 à 12 ms en phase C
(cotisations, CSG, TVA, comportements par membre) ; un gain d'environ 3,5 pour 4 Workers.

| Interaction (§6.4.3) | Calcul | B (`T_q` = 4 ms) | C (`T_q` = 8 à 12 ms) | Verdict |
| --- | --- | --- | --- | --- |
| Modifier un levier : 0,1 s | `immediat` + `bornes` : 1 passe sur le Worker moteur | ~5 ms | ~10 ms | **tenu** |
| Premier retour de prévision : 0,3 s | 1 membre × 12 `T_q` + message | ~0,06 s | 0,1 à 0,15 s | **tenu** |
| Prévision complète, 30 × 12 trimestres : 2 s | 360 `T_q` ; base déjà en cache, donc variante seule | 1,4 s seul ; **0,4 s** avec K = 4 | 2,9 à 4,3 s seul ; **0,8 à 1,2 s** avec K = 4 ; 1,5 à 2,2 s avec K = 2 | **tenu avec K ≥ 2 en B et K = 4 en C** ; seuil de défaut (5 s) tenu dans tous les cas |
| Version déjà prévue : 0,1 s | cache | < 10 ms | < 10 ms | **tenu** |
| Projection à 10 ans : 10 s (en arrière-plan) | 1 200 `T_q` | 4,8 s seul ; 1,4 s avec K = 4 | 10 à 14 s seul ; 3 à 4 s avec K = 4 | **tenu** ; seuil de défaut fixé à **20 s** |
| Carte de décret, prête à l'affichage | 1 prévision par option, lancée à l'avance | ~0,4 s par option | ~1 s par option | **tenu** si le joueur lit « ce qui a changé » quelques secondes |
| Avancer d'un mois : 1 s | pas réel (≤ 20 ms) + 30 `T_q` (provisoires) + 30 `T_q` en fin de trimestre si C2, en séquence | 0,15 à 0,3 s | 0,3 à 0,7 s | **tenu**, serré en C les mois de fin de trimestre ; seuil de 3 s tenu |
| Bilan, écart estimé | 240 `T_q` | 1 s seul ; 0,3 s groupé | 2 à 3 s seul ; < 1 s groupé | **tenu** |

- **Parallélisme retenu** : `K = min(4, max(2, ⌊hardwareConcurrency / 2⌋))` Workers de prévision, plus le Worker
  moteur. Sur la machine de référence (16 processeurs logiques), K = 4.
- **Budget à décomposer** (proposition au manager pour `50-moteur.md`) : « un mois simulé ≤ 20 ms » vaut pour le
  pas **sans l'ensemble** (toutes les étapes du point 8, hors projections des membres aux étapes 5 et 11) ; ajouter « pas complet, estimations provisoires comprises, ≤ 0,5 s
  au 95e centile en WASM » et « mémoire du groupe de Workers » à mesurer par `dev-perf` en B9.
- **Repli**, dans cet ordre, si B9 ou une PR de la phase C mesure `T_q > 12 ms` en WASM ou un dépassement d'un
  seuil de défaut :
  1. sans changement de résultat : mémorisation des projections dans le trimestre (point 8), cache des foyers de
     FIS-001 et empreinte incrémentale (A4b), référence par membre mise en cache ;
  2. avec changement de modèle (fiche et amendement) : réponses de comportement des membres calculées par segment
     (environ 30) et non par foyer, l'économie réelle restant au foyer ;
  3. affichage : colonne à 1 an complète d'abord (4 trimestres), puis à 3 ans ; aucune médiane avant le 30e membre
     dans chaque colonne (design §6.4.1) ;
  4. bilan : repli du design (écart annoncé pour la fin de partie).
- Jamais de repli par réduction de `M` en dessous de 30 (l'honnêteté des bandes en dépend), ni par calcul
  flottant approché.

#### 19. Tests imposés

| Test | Où, par qui | Critère |
| --- | --- | --- |
| **Aveuglement, au niveau des fonctions** | `cargo test` (api), dev-moteur | Pour des états tirés au hasard, remplacer `monde_cache` et `economie` (accès de test) laisse **identiques au bit près** les octets de `contexte_prevision`, `vue_joueur`, `prix`, `bornes`, `immediat`, `prevoir` et des provisoires de l'étape 11, à publications égales |
| **Aveuglement, de bout en bout** | `cargo test` et pytest | Deux parties de même graine, `monde_cache` remplacé : tout ce qui est public est identique jusqu'à la première publication, et hors rendu d'étude |
| **Aveuglement à la compilation** | doctest `compile_fail` (api) et `make check` | Lire `etat.monde_cache` ou `etat.economie` hors de `api::reel` ne compile pas ; `f27-conseil` ne dépend pas de `f27-api` (contrôle de `cargo metadata`) ; aucun `acces_test` sous `playtest/robots/` |
| **Parallèle = séquentiel** | `cargo test`, pytest, Playwright (Chromium, Firefox, WebKit), dev-moteur et dev-interface | `agreger` sur les membres calculés dans un ordre permuté puis remis dans l'ordre = `prevoir` séquentiel, au bit près (octets de `Prevision`) ; groupe avec K = 1, 2 et 4 et ordre d'arrivée aléatoire : même JSON ; même empreinte de prévision dans Python et dans le navigateur, ajoutée à `banc_j0.json` |
| **Même empreinte avec et sans télémétrie** | Playwright (B8), qa | Partie scriptée de 13 mois, télémétrie activée puis désactivée : listes d'empreintes, journal et octets de sauvegarde identiques |
| **Coût affiché = coût payé** | `cargo test` et Playwright, qa | Pour chaque sorte d'action (texte budgétaire, ordinaire, rectificatif, retrait, étude, puis décret, nœud, 49.3, session et ralliement en phase D), à la hausse et à la baisse : le `prix` affiché (cache rempli par le groupe) = le `prix` séquentiel (cache vide) = la variation des ressources après le pas, en entiers égaux |
| **Refus structurés dans les deux sens** | `cargo test` et vitest, dev-moteur et dev-interface | Pour chaque paramètre exposé : `min` et `max` de `bornes` acceptés, `min − quantum` et `max + quantum` refusés avec `HORS_BORNE` (ou `INCOHERENCE`) qui cite la même borne ; même forme de refus à la hausse et à la baisse ; commande refusée absente du journal et état inchangé ; l'interface refuse localement exactement ce que le moteur refuse |
| **Tirages indexés** | `cargo test` | Même signal d'étude lancée à un autre mois ou après une autre étude ; même bruit provisoire pour une mesure, la mesure opposée et rien ; ajouter une clé ne change aucun autre tirage ; `Cle` en postcard figée par des vecteurs de test |
| **Banc mathématique** | six hôtes (A3-2), qa | Même empreinte de `banc_math` partout ; `phi_inv(phi(x))` contre une référence en haute précision sur une grille |
| **Versions** | `cargo test` | La référence de la version courante se charge ; les plus anciennes sont refusées par `VersionIncompatible` ; sha256 figés |
| **Clôture** | `cargo test` et pytest | `revelation` refusée avant `Terminer` ; après `Terminer`, `avancer_mois` et `appliquer` refusés ; la clôture survit à `charger` et à `rejouer` |

Les propriétés statistiques de JEU-001 (couverture, symétrie, resserrement, ordre, C1 et C2, canal jeu) restent
des tests de la fiche ; elles s'appuient sur une économie de banc `#[cfg(test)]` (un modèle linéaire jouet), et
non sur un mécanisme de jeu sans fiche.

#### 20. Renvoyé à A4b (avant la phase C, non écrit ici)

- Contrats macro : `EtatMacro`, sa partie **observable** (état publié de départ des membres), signature complète de
  `trimestre`, branches, blocs étrangers, territoires, liste des variables publiées et format de
  `historique_initial` (4e fichier du paquet, D11 et D15), loi et types des chocs.
- Corrélations par école : matrice `C`, convention de la loi normale tronquée, préréglages de `params/ecoles/`.
- Cache des foyers de FIS-001 et empreinte incrémentale (mesures de `dev-perf`).
- Format de la liste des questions d'étude dans `reglages` ; bornes légales de `rules/` lues par `bornes`.
- Avec `eco-macro` : `V_C2` et listes de localisation `L_v` (question 2 de JEU-001).

#### 21. Correspondance avec le « Contrat pour A4a » de JEU-001

| Point | Traité |
| --- | --- |
| 1. Champs d'`Etat` v2, séparation monde caché et réglages | Point 3 |
| 2. Quatre flux et tirage indexé | Point 5 (pas de flux `etudes`) |
| 3. Visibilité, accès de test, vues joueur et test en Python | Point 4 |
| 4. Ordre de `pas_mensuel` | Point 8 (entrée exacte de C2 précisée) |
| 5. `LancerEtude` et refus | Points 10 et 11 |
| 6. Stockage de `Σ` | Point 6 : dense jusqu'à `P = 150` |
| 7. Fonctions de `f27_core::math` | Point 7 ; loi normale tronquée renvoyée à A4b (convention d'écart-type) |
| 8. Pureté par membre | Point 9 |
| 9. Unités de jeu | Point 14 |
| 10. Publications initiales | Point 12 ; données renvoyées à A4b |

**Conséquences.**

- **dev-moteur (B3)** : crate `f27-conseil` ; `Etat` v2 selon le point 3 ; modules `calendrier`, `lois`,
  `algebre`, `stats` et ajouts à `math` et `alea` ; commandes, `CommandeValidee`, `Prix`, `Refus`, `bornes`,
  `immediat` ; ordre du pas du point 8 (étapes économiques vides ou de banc en B) ; prévision du point 9 ; porte de
  clôture ; v2 avec `partie_j0_v2.sav` et `SHA256SUMS` ; formes JSON dans `docs/DATA_CONTRACTS.md` ; tests du
  point 19 qui le concernent.
- **dev-interface (B4)** : Worker moteur et groupe de Workers du point 9 ; annulation ; cache ; bandeau qui lit
  `prix` et `prix_immediat` ; refus local par `bornes` ; télémétrie du point 16.
- **qa (B8)** : banc de déterminisme étendu (`banc_math`, empreinte de prévision, études, publications), tests
  « télémétrie » et « coût affiché = coût payé » de bout en bout.
- **dev-perf (B9)** : mesure de `T_q`, du pas complet, d'une prévision avec K = 2 et K = 4, de la mémoire du groupe
  de Workers ; application du repli du point 18 si un seuil est dépassé.
- **econometre** : dans JEU-001, retirer `jeu.publication.mois_resultats`, passer `delai_trimestres` à 1 fixe,
  `revisions_actives` en `booleen`, le profil `κ` en scalaires indexés, et unités `entier` pour les comptes.
- **game-designer-systemes (B2)** : `jeu.calendrier.depart_annee` et `depart_mois`, ressources dans les unités du
  point 14 (valeurs entières).
- **data-engineer et devops** : vocabulaire d'unités du schéma (point 14) ; contrôle `cargo metadata` et contrôle
  textuel `acces_test` dans `make check` ; feature `acces-test` dans la configuration maturin seulement.
- **manager** : budgets de `50-moteur.md` (point 18) ; prévenir les agents listés en tête de cet amendement.

### A4b (2026-12-14) — Revue de B3a et contrats du cœur macro minimal de la démo, J1-C1 (amende A4a, points 3, 4, 5, 9, 10, 13, 17, 18 et 20 ; complète D11 et D15)

**Contexte.** Il y a deux sources :
- la revue technique du socle B3a (commit 1704e00, rapport de `dev-moteur`) ;
- la réorientation produit de l'ADR 0006 : la démo s'arrête au mois 12, l'exposition des leviers est commandée par
  la validation (point 6), et le levier carbone/énergie est en effet mécanique (point 7).

J1-C1 est sur le chemin critique de la démo. Il est restreint au cœur minimal décrit par la consultation
d'`econometre` : `FIN-`, `MAC-` stock-flux à 4 secteurs, `TRA-` calé sur le CICE.

Lecteurs : `dev-moteur`, `eco-macro`, `eco-fiscalite`, `eco-travail`, `econometre`, `data-engineer`,
`politologue`, `dev-interface`, `devops`, `qa`, `dev-perf`, `neutralite`. Les noms de types et de fonctions sont
des contrats, sauf mention « indicatif ». Une variable économique citée ici l'est à titre de structure : sa
définition, son équation et sa valeur relèvent de la fiche.

#### Partie 1 — Revue technique de B3a : décisions

**1. `uniforme_ouverte` : écart accepté (amende A4a, point 5).**
- Nouvelle forme : `uniforme_ouverte(x) = ((x >> 12) + 0,5) × 2⁻⁵²`, à valeurs dans [2⁻⁵³, 1 − 2⁻⁵³].
- La forme d'A4a était fausse. Pour `x >> 11 = 2⁵³ − 1`, `2⁵³ − 0,5` n'est pas représentable sur 53 bits : il
  s'arrondit au pair, à 2⁵³, et le tirage vaut 1,0. `phi_inv` échoue alors.
- La nouvelle forme est exacte : 52 bits plus une demie tiennent dans la mantisse.
- La queue de la normale est bornée à environ ±8,2 σ, sans conséquence.
- Les vecteurs de test de `alea` figent la forme.

**2. Types de données déplacés dans `f27-econ` : accepté (amende A4a, points 3 et 4).**
- `TableParametres`, `Population`, `Sorties`, `Territoire` et le branchement de FIS-001 vivent dans `f27-econ` ;
  `f27-api` les réexporte. La colonne « crate » du tableau du point 3 se lit ainsi.
- La règle devient générale : **les types et les fonctions pures de l'économie vivent dans `f27-econ`**, dont
  `EtatMacro` et `trimestre` (point 11). `f27-api` ne garde que les enveloppes à champs privés (`MondeCache`,
  `EconomieReelle`), qui contiennent des valeurs de ces types.
- `f27-econ` dépend de `f27-core` et `f27-macros` seulement : jamais de `f27-conseil`, ni de `f27-api`, ni d'une
  future `f27-polit`. Le contrôle `cargo metadata` de `make check` est étendu à cette règle (`devops`).

**3. `contexte_prevision(&Etat, &Donnees)` : accepté (amende A4a, point 4).**
- Le paquet est public. La fonction n'y lit que des données publiques :
  - les lois marginales de `P` et les territoires ;
  - depuis A4b, dans `macro.json` (point 15) : le scénario exogène, les branches et la table des segments.
- Elle ne lit dans le paquet aucune valeur tirée.
- La liste des sections copiées change, voir le point 8 et le point 14.

**4. Prix nuls, `LancerEtude` toujours refusé, `Deposer` sans adoption : écarts provisoires acceptés pour B3a.**
Chacun a un responsable et une échéance :

| Écart | Fermé par | Échéance |
| --- | --- | --- |
| Prix nuls | `dev-moteur` (B3b) : parts `base`, `capacite` et `places` lues dans `params/jeu/ressources.yaml` (B2). `rejet_prevu` vaut 0 pour tout lot, dans les deux sens, tant que POL-001 n'est pas `validee` (valeur de α, réserve P1). `DATA_CONTRACTS.md` le dit. | B3b ; POL-001 pour `rejet_prevu` |
| `LancerEtude` refusé | Format des questions (point 23) ; la première question existe dès qu'un paramètre de `P` lu par un mécanisme implémenté porte `question_etude` | J1-C1 |
| `Deposer` sans adoption | Procédure minimale de B3b (`dev-moteur`, avec `institutions-fr`) : dépôt, vote à la date du calendrier de `params/jeu/calendrier.yaml`, adoption ou rejet, date d'effet, inscription dans `historique` | B3b, **avant la PR de J1-C1** : le texte budgétaire de la démo en dépend |

**5. `INDICE_BILAN` et `INDICE_FIN` : à sortir de `f27-core` vers `params/jeu/` (B3b).**
- Ce sont des valeurs de conception du jeu : le mandat de 5 ans du J2 porte la fin à 60.
- Deux paramètres, comme la date de départ (A4a, point 1) : `jeu.calendrier.indice_bilan` (12) et
  `jeu.calendrier.indice_fin` (36). Unité `entier`, statut `hypothese_de_jeu`, inscrits par
  `game-designer-systemes`.
- Ils sont exigés à la création, sinon `DonneesInvalides`, avec le contrôle `0 < indice_bilan ≤ indice_fin`.
- L'écart est toléré jusqu'à B3b, car il ne bloque pas J1-C1.

**6. Bandes dégénérées en B : accepté (ADR 0004, B3), avec une condition de sortie.**
- Une série de `Prevision` qui ne dépend d'aucun paramètre de `P` garde `nature: "mecanique_avant_comportements"`
  et des bandes égales.
- Dès J1-C1, les séries macro portent `nature: "prevision_ensemble"`.
- Un test échoue si toutes les séries `prevision_ensemble` d'une prévision `Ans3` de la base ont `bas = haut`
  à tous les points (ensemble inerte par erreur).

**7. `bornes` par dichotomie : accepté sous contrat.**
- La dichotomie sur la grille du pas est exacte si l'ensemble admissible d'un paramètre, les autres étant fixés,
  est un **intervalle**.
- Le contrat devient donc une règle des fiches : toute contrainte de cohérence est **convexe par coordonnée**.
  Cela couvre :
  - les bornes de domaine et les bornes légales ;
  - l'ordre entre paramètres ;
  - les inégalités linéaires entre paramètres.
- La fiche le déclare dans sa section « Contraintes de cohérence ». Une contrainte d'une autre forme exige un
  amendement avant d'être codée : les unions d'intervalles ne sont pas au contrat.
- Une contrainte s'évalue sans microsimulation ni `trimestre` : la dichotomie fait au plus 64 évaluations, dans
  le budget de 0,1 s.
- Si le brouillon est lui-même refusé, `bornes` rend ce refus, sans intervalle.
- Test de propriété (`dev-moteur`) :
  - sur des plages réduites, toute la grille de `[min − 10 q, max + 10 q]` contre `evaluer_lot` ;
  - ailleurs, des points tirés au hasard.

**8. Aveuglement résiduel : oui, une clé dérivée est nécessaire (amende A4a, points 4, 5 et 9).**

*Le défaut.* `ContextePrevision` porte la graine, et `f27-conseil` appelle `tirage_indexe(graine, …)`. Un code
des conseillers peut donc recalculer :
- `z*`, avec `Epsilon{id}` sur le flux `monde` ;
- les **chocs réels futurs**, avec `Choc{t, type}` sur le flux `chocs`.

La frontière de crate n'empêche ni l'un ni l'autre.

*La décision.*
- **`CleConseillers([u8; 32])`** (`f27-core`) vaut BLAKE3 en dérivation de clé, avec le contexte
  `"france2027 2026-12 cle conseillers"`, sur `graine.to_le_bytes()`. On ne peut pas en retrouver la graine.
- **`tirage_conseillers(cle: &CleConseillers, nom_flux, &Cle) -> Xoshiro256pp`** : même construction que
  `tirage_indexe` (A4a, point 5), avec le contexte `"france2027 2026-12 tirage indexe conseillers"` et
  `cle.0` à la place de la graine.
- Elle ne sert qu'à trois variantes :
  - `Membres` et `ChocMembre`, sur le flux `ensemble` ;
  - `Provisoire`, sur le flux `estimation`.
- `tirage_indexe(graine, …)` reste réservé au côté réel (`api::reel`, création de l'état) : `Epsilon` (`monde`),
  `Choc` (`chocs`), `Revision` et `Etude` (`estimation`).
- `ContextePrevision.graine` est remplacé par `cle_conseillers`.
- `f27-api` dérive la clé et la passe aux fonctions de `f27-conseil` (création des conseillers, retirage de
  l'étape 10, estimations de l'étape 11).
- `f27-conseil` ne nomme plus ni `Graine`, ni `tirage_indexe`. Un contrôle textuel de `make check` (`devops`)
  refuse ces deux noms sous `engine/crates/conseil/`. Cargo unifie les fonctionnalités dans un même build : le
  compilateur ne peut donc pas l'imposer seul.
- Robots : `make check` refuse aussi, sous `playtest/robots/`, toute création de `Partie` et tout import du
  module du moteur. Le robot reçoit le JSON de `vue_joueur` et rend des commandes ; c'est le harnais qui tient
  la `Partie` (A4a, point 4).
- La graine affichée dans `vue_joueur` (code de partie) reste une limite acceptée d'un jeu sans serveur (ADR 0004,
  partie 3, point 2).
- **Conséquence** : les tirages de l'ensemble et les estimations provisoires changent, donc les empreintes aussi.
  La disposition de `Cle` ne change pas ; la version reste « `main` + 1 » sur la branche.
- **À faire avant que `qa` fige les références de la tâche J1-Q2**, sinon elles seraient à refaire.

**9. Clôture avec des commandes en attente : non voulu (amende A4a, point 13).**

*Le défaut.* Après `Terminer` à l'indice 12, les commandes rangées au même indice restent au journal sans jamais
être appliquées ni payées. Cela contredit « coût affiché = coût payé » et rend le journal trompeur.

*Les règles.*
- **`Terminer` est refusé si la file d'attente n'est pas vide.** Le motif est nouveau, en fin de liste :
  `COMMANDES_EN_ATTENTE`, avec la contrainte `calendrier.terminer`. Invariant : toute commande du journal autre
  que `Terminer` est appliquée et son prix est débité.
- **À `indice_fin`**, seul `Terminer` est accepté. Toute autre commande est refusée par `HORS_CALENDRIER`
  (contrainte `calendrier.fin`). `avancer_mois` rend `ErreurMoteur::Refus` avec le même motif : le mois
  `indice_fin + 1` n'est jamais simulé.
- **À `indice_bilan`**, le bilan s'ouvre dès l'arrivée, avant toute décision du mois suivant. Le joueur choisit
  `Terminer` (file vide) ou « Continuer ». S'il continue, il ne termine plus à cet indice, et aucune commande
  d'annulation n'est nécessaire.

*La démo*, qui s'arrête au mois 12 :
- c'est le même moteur et le même paquet ;
- le build de démo de l'hôte ouvre le bilan à l'indice 12 et n'offre que `Terminer`, puis l'écran qui renvoie
  vers Steam ;
- c'est une restriction de produit, côté hôte : elle est la même pour toutes les familles, ne change ni l'état ni
  aucun résultat, et le bilan, la révélation et l'écart au statu quo sont calculés à l'indice 12 comme dans le jeu
  complet ;
- les robots de 36 mois tournent sur le même moteur ;
- `dev-interface` porte le drapeau de build, et un test Playwright vérifie qu'aucune commande n'est émise à
  l'indice 12 en démo.

#### Partie 2 — Contrats du cœur macro de J1-C1

**10. Périmètre et fiches.**

| Fiche | Rédacteur, relecteurs | Contenu minimal |
| --- | --- | --- |
| `MAC-001` cœur stock-flux | `eco-macro` ; `econometre`, `eco-fiscalite`, `neutralite`, architecte | 4 secteurs (ménages, entreprises, administrations, reste du monde) ; consommation par segment ; dépense publique typée (types de `20-modele-economique.md`) ; emploi par la productivité ; prix simples avec répercussion de la TVA, des accises et des cotisations ; fuite par les importations ; chocs ; variables publiées |
| `FIN-001` finances publiques | `eco-fiscalite` ; `econometre`, `eco-macro`, `neutralite`, architecte | Comptes de l'État et des administrations de sécurité sociale (APUL en bloc exogène pour retrouver le solde et la dette au sens de Maastricht) ; recettes par impôt (base × taux, IR par FIS-001, point 18) ; dépenses par type ; solde ; dette ; taux apparent ; prime de risque (point 21) ; base de référence indexée (point 22) ; levier carbone (point 20) |
| `TRA-001` allègements et emploi | `eco-macro` ; `eco-travail`, `econometre`, `neutralite`, architecte | Allègements par tranche de salaire, puis coût du travail, puis emploi salarié marchand ; calage sur l'épisode CICE |

Hors J1-C1 :
- **10 branches** : en données seulement (point 15). Elles ne servent qu'à la ventilation affichée (carte « ce qui
  a bougé »), étiquetée `simplification_de_jeu`. Aucune variable publiée ni aucune sortie validée n'en dépend, et
  aucun tableau entrées-sorties n'est propagé.
- Blocs étrangers : un seul reste du monde, exogène, plus des chocs.
- Logement, retraites, mobilité : J1-C4 et J1b.
- Leviers CSG, IS, minima et indexation : J1-C2.

**11. Module et signature de `trimestre` (complète A4a, points 2 et 20).**

```rust
// f27_econ::coeur — signatures de contrat (MAC-001, FIN-001, TRA-001)
pub struct ParametresCoeur { /* typé, résolu une fois par identifiant depuis θ (P) et reglages */ }
pub struct EtatMacro { /* stocks et retards, tous observables (point 12) */ }
pub struct ExogenesTrimestre { /* scénario du paquet : demande mondiale, prix importés et de l'énergie, taux allemand */ }
pub struct ChocsTrimestre { /* un réel par type de choc (point 16), déjà multiplié par son écart-type */ }
pub struct EntreesTrimestre<'a> {
    pub t: TrimestreCivil,
    pub legislations: [&'a TableParametres; 3],   // mois 1, 2, 3 de t ; poids 1/3 chacun (A4a, point 2)
    pub instabilite: [Ratio; 3],                   // POL-, valeur au début de chaque mois (point 21)
    pub exogenes: &'a ExogenesTrimestre,
}
pub struct ComptesTrimestre { /* flux par (émetteur, récepteur, opération), recettes par impôt (base, taux,
    montant, montant mécanique), variables publiées (point 13), agrégats par segment pour POL- */ }
pub fn trimestre(p: &ParametresCoeur, etat: &EtatMacro, e: &EntreesTrimestre, chocs: &ChocsTrimestre,
                 population: &Population, segments: &TableSegments)
    -> Result<(EtatMacro, ComptesTrimestre), ErreurMoteur>;
```

- **Une seule fonction pour le réel et pour chaque membre** (A4a, point 2) :
  - `api::reel` l'appelle avec `θ*` et `Choc{t, type}` ;
  - `prevoir_membre` l'appelle avec `θ_m` et `ChocMembre{m, t, type}`.
- `ParametresCoeur::depuis(lois, theta, reglages)` résout chaque identifiant **à la construction**. Un identifiant
  manquant donne `DonneesInvalides` au chargement, jamais dans la boucle. Aucune recherche par chaîne dans
  `trimestre`.
- **Législation du trimestre** :
  - un effet linéaire dans un paramètre (base × taux, montant de dépense) se calcule sur la moyenne des trois
    valeurs mensuelles ;
  - un effet non linéaire (FIS-001, allègements par tranche) est la moyenne des trois évaluations ;
  - une législation identique sur plusieurs mois n'est évaluée qu'une fois.
- **Flux** : montants **trimestriels** en euros courants (`Euros`). Les volumes sont en euros de l'année de base du
  paquet, avec le type nouveau `EurosVolume`. Les prix sont des indices, de type `IndicePrix`, qui valent 1 au
  trimestre de base. Ces types s'ajoutent en fin de `f27_core::unites`, sans opération croisée avec `Euros`
  (A4a, point 14).
- **Simultanéité** : la résolution dans le trimestre est **explicite**, en forme fermée ou par récurrence avec les
  retards d'un trimestre.
  - Un point fixe n'est permis que si la fiche le justifie : Gauss-Seidel dans l'ordre des variables, arrêt à
    l'écart relatif 1e-12, plafond de 50 itérations, puis `CalculNumerique` (jamais de résultat silencieux).
  - Ce sont des constantes numériques, pas économiques.
- **Décomposition par canal au J1** : deux couches seulement.
  - La couche « mécanique » est formée des recettes et dépenses aux bases du trimestre précédent, avec la
    législation nouvelle.
  - La couche « total » est le résultat bouclé.
  - Les canaux de `20-modele-economique.md` viennent plus tard.

**12. `EtatMacro` observable, publication et recalage (amende A4a, points 4, 8 et 12).**
- Chaque champ d'`EtatMacro` est une grandeur que la comptabilité nationale publie, ou qui se déduit de grandeurs
  publiées. Liste indicative, que la fiche fixe :
  - dette par sous-secteur des administrations ;
  - patrimoine financier net des ménages, des entreprises et du reste du monde ;
  - taux apparent de la dette ;
  - indices des prix ;
  - salaire moyen par tête ;
  - emplois (salarié marchand, public, non salarié) et population active ;
  - productivité tendancielle ;
  - PIB et ses composantes en volume ;
  - les quatre derniers trimestres du solde public, du PIB en valeur et des prix, pour les taux annuels.
- **Aucune variable latente** n'entre dans `EtatMacro` : ni état d'un processus de choc, ni anticipation non
  publiée. C'est la condition d'A4a, point 4.
- Publication, à l'étape 6 du pas :
  - `publications` reçoit les variables publiées `y⁽¹⁾` (point 13) ;
  - `publications.etat_publie_depart` reçoit l'`EtatMacro` réel de `t`, avec son trimestre.
- Le recalage (étape 7) fait partir les membres de cet état.
- *Simplification* : les conseillers disposent des comptes détaillés de `t` dès la publication. Si
  `jeu.publication.revisions_actives` vaut 1, le bruit de révision ne touche que les variables affichées. Le
  joueur ne voit pas `etat_publie_depart`, et un écart de révision se lirait au mieux un trimestre avant `y⁽²⁾`.
  Le gain serait nul pour un humain et faible pour un robot. C'est noté dans JEU-001.
- À l'indice 0 : `economie.etat` = `publications.etat_publie_depart` = `macro.json.etat_depart` (point 15).

**13. Variables publiées au J1.** Ce sont les identifiants stables du tableau de bord (JEU-001, section 3) :

| Identifiant | Unité | Grandeur (définition exacte dans la fiche) |
| --- | --- | --- |
| `pib.croissance_trimestrielle` | `part` | Volume, `t` sur `t − 1` |
| `chomage.taux` | `part` | Au sens du BIT, moyenne du trimestre |
| `prix.inflation` | `part` | Glissement annuel de l'indice des prix à la consommation |
| `apu.solde_part_pib` | `part` | Au sens de Maastricht, cumul de 4 trimestres sur le PIB de 4 trimestres |
| `apu.dette_part_pib` | `part` | Au sens de Maastricht, fin de trimestre, sur le PIB de 4 trimestres |
| `taux.prime_de_risque` | `part` | Écart entre l'OAT et le Bund à 10 ans, moyenne du trimestre |

- Une variable n'est publiée qu'une fois sa fiche implémentée : la liste peut grandir, en fin seulement.
- `VariablesPubliees` est un vecteur dans l'ordre de ce tableau. Le même type sert aux `y*` réels, aux `y⁽¹⁾`, aux
  `ê` et aux projections des membres.

**14. Sections d'`Etat` touchées (A4a, point 3) : aucune section nouvelle, champs ajoutés en fin.**

| Section | Ajout |
| --- | --- |
| 4 `legislation` | Paramètres légaux de C1 : taux de TVA, cotisations et allègements, accise carbone, dépenses par type, emploi public. Inscrits par `eco-fiscalite`, avec millésime |
| 5 `reglages` | Paramètres `monde` fixes de C1 : écarts-types des chocs, parts de comptes, maturité moyenne… |
| 7 `monde_cache` | Plus d'identifiants dans `P` ; disposition inchangée |
| 10 `economie` (privée) | `etat: EtatMacro` du dernier trimestre réel ; `trimestres: Vec<(TrimestreCivil, VariablesPubliees)>` réels, qui servent à `y⁽²⁾`, à la révélation et à l'écart au statu quo |
| 11 `publications` | `etat_publie_depart: (TrimestreCivil, EtatMacro)` ; `y⁽¹⁾`, `y⁽²⁾` et `ê` des variables du point 13 |
| 12 `conseillers` | Projections par membre du trimestre en cours (`VariablesPubliees`), pour C2 (A4a, point 8, étape 5) |
| 17 `opinion` | `instabilite: Ratio` (point 21), propriétaire `POL-` |

- `contexte_prevision` copie en plus :
  - la partie publique de la section 17 (`instabilite`) ;
  - les données publiques de `macro.json` (point 3).
- Elle ne copie plus la section 2 (graine), mais `cle_conseillers` (point 8). Le point 4 d'A4a se lit ainsi.

**15. Paquet : 4e fichier `macro.json` (complète D11 et D15 ; A4a, point 20).**
- Le format est `france2027.macro`, `version_format` 1. Il est construit par `data-engineer` (pipeline) et lu par
  le moteur en octets, comme les trois autres.
- L'empreinte du paquet l'inclut. Le contrat détaillé est dans `docs/DATA_CONTRACTS.md` (section « API du
  moteur », entrées du cœur macro). Il contient :
  - `millesime` et `trimestre_depart`, qui est le trimestre qui précède celui du départ ;
  - `etat_depart`, les champs nommés d'`EtatMacro` ;
  - `historique_initial` : au moins 8 trimestres jusqu'à `trimestre_depart`, chacun marqué `observe` ou
    `scenario` (ADR 0004, partie 3, point 3) ;
  - `scenario_exogene` : un `ExogenesTrimestre` par trimestre, de `trimestre_depart + 1` jusqu'à 52 trimestres
    au moins (partie de 36 mois plus horizon de 10 ans) ;
  - `branches` : 10 branches, avec valeur ajoutée, emploi et rémunérations ; part de chaque territoire dans
    l'emploi de la branche ;
  - `segments` : une ligne par segment de `menages.json`, dans le même ordre, avec les parts de consommation
    utiles aux fiches, dont l'énergie fossile (point 20).
- Le moteur refuse un paquet sans `macro.json`, ou dont le millésime diffère de celui de `menages.json` (D8).
  Le refus est `DonneesInvalides`.
- Les valeurs de comptabilité nationale sont des **données sourcées** du pipeline, avec la colonne `source`.
  Les coefficients de comportement sont des **paramètres** de `params/`.
- **Paquet de validation 2012** pour le CICE (ADR 0005 : `validation/paquets/2012/`). Il contient :
  - `macro.json` de 2012, avec un départ en janvier 2013 : 12 trimestres couvrent 2013 à 2015 ;
  - les paramètres légaux de C1 pour 2012 ;
  - pour FIS-001, la population et la législation de l'IR du paquet 2020, ramenées aux revenus de 2012 par
    l'indice de revenu nominal (point 18).

  Ce dernier choix est un biais déclaré de l'épisode : la structure des revenus est celle de 2020.
  (Amendé par l'ADR 0005-A1 : législation de l'IR de 2012, population de 2020 ramenée aux revenus de 2012 et
  marquée 2012.)
  `econometre` fixe, **avant tout calcul**, l'écart de verdict qui exigerait une population de 2012
  (`data-scientist`, procédure d'ADR 0005).

**16. Chocs (A4a, points 5 et 20).**
- Les chocs sont i.i.d. par trimestre et par type : aucun état de processus, donc rien de latent dans l'état. La
  persistance vient des retards du modèle.
- Les types de J1-C1 ont des identifiants stables : `macro.demande`, `macro.productivite`,
  `macro.prix_importes`. La valeur d'un choc est `σ_type × N(Choc{t, type})` pour le réel, et
  `σ_type × N(ChocMembre{m, t, type})` pour un membre : c'est la même loi.
- Les `σ_type` sont des paramètres `monde` à distribution `fixe` (`reglages`), avec leur source (`eco-macro`).
- Ajouter un type de choc ne change aucun autre tirage.
- Les chocs d'énergie de K2 sont hors de la démo.

**17. Invariants comptables vérifiés à chaque pas.**
- Ils sont vérifiés dans `trimestre`, donc pour le réel **et** pour chaque membre.
- Une violation est un bogue de modèle, sans repli. Elle donne la nouvelle variante
  `ErreurMoteur::InvariantComptable { invariant, trimestre, ecart }`, de code `INVARIANT_COMPTABLE`, ajoutée en
  fin après `CalculNumerique`.
- La tolérance est relative : `|écart| ≤ 1e-9 ×` PIB nominal du trimestre (constante numérique de `f27-core`).

| Id | Invariant |
| --- | --- |
| `I1` | Matrice des flux : chaque flux est un `Flux { de: Secteur, vers: Secteur, operation, montant }` ; aucun autre chemin n'écrit un flux (structurel, vérifié par le type) |
| `I2` | La somme des capacités et besoins de financement des 4 secteurs est nulle |
| `I3` | Pour chaque secteur, la variation du patrimoine financier net est égale à sa capacité de financement (aucune réévaluation au J1) |
| `I4` | PIB en valeur = C + G + I + X − M |
| `I5` | Recettes des administrations = somme des recettes par impôt (base × taux, chacune calculée une fois) = somme par sous-secteur |
| `I6` | Dette (Maastricht) : `t` = `t − 1` moins la capacité de financement des administrations (aucun ajustement stock-flux au J1) |
| `I7` | Emploi total = salarié marchand + public + non salarié ; chômeurs = population active − emploi, et ce nombre est positif ou nul |

- `qa` et `econometre` ajoutent un épisode « invariants » à `make valider` : 36 mois sur 20 graines, avec et
  sans une mesure dans chaque sens, sur tous les membres.

**18. FIS-001 dans le trimestre, budget de temps et replis (amende A4a, point 18).**

*FIS-001 dans le trimestre.*
- FIS-001 est évalué sur la population du paquet. Les colonnes de revenu sont multipliées par l'**indice de revenu
  nominal** du membre (ou du réel) depuis le départ, un indice par source de revenu si la fiche en distingue, et
  arrondies à l'euro (A1). La législation du mois s'applique ensuite.
- C'est exact, sans paramètre nouveau. Le glissement des tranches quand le barème n'est pas indexé apparaît de
  lui-même, à la hausse comme à la baisse.
- La simplification est que la distribution ne se déforme pas. FIN-001 la déclare.
- Les agrégats par segment (revenu disponible, impôt) sont sommés dans l'ordre des foyers (D7).

*Coût.*
- Une passe de FIS-001 par législation distincte, par trimestre et par membre. La partie macro est négligeable,
  quelques milliers d'opérations.
- `T_q` reste donc celui d'A4a : environ 4 ms en WASM.
- Les verdicts du point 18 d'A4a tiennent :
  - prévision `Ans3` : 1,4 s sur un Worker, 0,4 s avec K = 4 ;
  - `Ans10` : 1,4 s avec K = 4 ;
  - pas complet : 0,15 à 0,3 s.

*Budget de J1-C1*, mesuré par `dev-perf` dans la PR de C1 :
- `T_q` ≤ 6 ms en WASM ;
- pas complet ≤ 0,5 s au 95e centile ;
- prévision `Ans3` ≤ 2 s avec K = 2 ;
- épisode CICE ≤ 60 s en natif.

*Replis, dans l'ordre*, si un budget est dépassé de plus de 20 % (`50-moteur.md`) :
1. Mémoïsation de FIS-001 hors état, par `(empreinte de la sous-table FIS-001, indices de revenu)`. Elle ne
   change aucun résultat.
2. Changement de modèle, avec fiche et amendement : l'IR d'un membre est l'IR réel du trimestre multiplié par le
   rapport des indices du membre et du réel à une élasticité sourcée. On n'a plus qu'une passe de FIS-001 par
   trimestre et par législation.
3. Replis 3 et 4 d'A4a, point 18.

Jamais de réduction de `M`.

**19. Leviers exposés (ADR 0006, point 6).**

*Donnée.* `params/jeu/leviers.yaml` (schéma `schemas/leviers.schema.json`, `data-engineer`). Le constructeur
`params` le recopie dans `params.json`, sous la clé racine `leviers`. Chaque entrée contient :
- `id` ;
- `parametres`, les identifiants légaux que le levier déplace ;
- `fiche` ;
- `episode`, l'identifiant d'épisode ou `null` ;
- `biais`, une clé de texte du biais affiché, ou `null` ;
- `etiquette`, parmi `valide`, `calibre_non_valide`, `effet_mecanique`, `simplification_de_jeu` ;
- `expose` (booléen).

Un paramètre légal ne figure que dans un levier au plus.

*Moteur.*
- Un `Lot` porté par une commande du joueur (`Deposer`, et plus tard les décrets) qui touche un paramètre hors
  d'un levier `expose: true` est refusé :
  - motif `PARAMETRE_NON_MODIFIABLE`, contrainte `levier.ferme` ;
  - même `detail` à la hausse et à la baisse.
- `bornes` rend ce même refus.
- `vue_joueur` porte `leviers`, la liste des seuls leviers exposés, avec leurs paramètres et leur étiquette. Un
  levier fermé en est **absent**.
- La valeur en vigueur des paramètres reste dans `legislation`, car le droit en vigueur est public.
- `FixerParametreLegal` (banc et validation) n'est pas soumis aux leviers, et l'interface ne l'émet jamais. Le
  contrôle eslint ou textuel est fait par `devops` sur `web/src/` hors des tests. Une partie dont le journal en
  contient porte `"banc": true` dans `vue_joueur`, et l'écran de partage l'affiche.

*Contrôle en CI* (`tools/leviers.py`, `devops`) :
- `make check` contrôle le schéma, l'existence des paramètres et des fiches, et l'unicité.
- Après `make valider`, dans le job de validation, sur le rapport du commit courant
  (`validation/rapports/<commit>.json`), pour chaque levier `expose: true` :
  - (a) la fiche a le statut `validee`, `implementee` ou `validee-donnees` ;
  - (b) l'épisode est vert, ou `biais` n'est pas `null` et son texte existe dans `content/` ;
  - (c) les deux sens sont réglables : `bornes(id, base)` donne `min < valeur_courante < max` pour chaque
    paramètre (liaison Python).
- Un levier exposé qui échoue fait échouer la CI. On ne le ferme pas en silence : c'est le manager qui change
  `expose`, par commit.

**20. Levier carbone/énergie en effet mécanique (ADR 0006, point 7) : il vit dans `FIN-001`.**
- C'est un impôt de la table des recettes : base × taux. Le taux est `fiscal.energie.carbone.taux`, dans l'unité
  nouvelle `euros_par_tonne_co2`. La base est formée des émissions taxables des ménages et des entreprises
  (`tonnes_co2`), lues dans `macro.json`.
- La base est **constante en volume**, sans réponse de comportement des émissions : c'est l'« effet mécanique ».
- L'incidence sur les prix passe par le même bloc de répercussion que la TVA (`MAC-001`), comme un impôt sur les
  produits.
- La charge par segment se calcule avec la part de l'énergie fossile dans la consommation du segment
  (`macro.json.segments`).
- Mêmes équations à la hausse et à la baisse.
- L'unité `tonnes_co2` s'ajoute aussi, en fin. Le produit `tonnes_co2 × euros_par_tonne_co2` donne des `Euros`.
  Ce sont les seules opérations croisées permises. (Précisé par A6, point 3.)
- Exposition : le levier n'a pas d'épisode dans la démo, car CARBONE-2018 est au J2. Il n'est donc exposable
  qu'avec un `biais` affiché (« les émissions ne réagissent pas au prix »). **Décision du manager, avec la
  neutralité.**

**21. Indice d'instabilité : calculé par `POL-`, converti par `FIN-001`.**
- **Calcul** (fiche `POL-`, `politologue`) :
  - indice mensuel dans [0, 1], fonction des seuls événements politiques publics (censures, recours au 49.3,
    gouvernements renversés, loi spéciale…) ;
  - mêmes équations pour la montée et la décrue ;
  - rangé en fin de la section 17 (`opinion.instabilite`), calculé à l'étape 12 du pas.
- **Conversion** (`FIN-001`, dans `trimestre`) : la prime de risque est une fonction de la dette, du solde, de
  l'instabilité et de paramètres de `P`, qui peuvent faire l'objet d'études.
  - `trimestre` reçoit la valeur au **début** de chacun des trois mois : celle de l'état avant l'étape 12. L'ordre
    du pas d'A4a ne change donc pas.
- L'indice est public et déterministe, et les membres reçoivent les mêmes valeurs : aucun enjeu d'aveuglement.
- Dans une prévision, les mois futurs gardent la dernière valeur connue. Les conseillers ne prévoient pas les
  événements politiques.
- Tant que la fiche `POL-` n'est pas implémentée, l'entrée vaut 0 pour tous les mois, et `DATA_CONTRACTS.md` le
  dit.

**22. Base de référence indexée (ADR 0004, partie 3, point 15).**
- Les paramètres légaux portent un champ facultatif `indexation`, parmi `prix`, `smic` et `aucune` (défaut).
  `eco-fiscalite` le renseigne. Le schéma est tenu par `data-engineer`.
- `Partie::base_de_reference() -> Lot` (publique) est une fonction pure de l'état et de la prévision de base `Ans3`
  (en cache, ou calculée). Chaque paramètre indexé « prix » est multiplié par `1 + π̂`, puis ramené à son pas (A1).
  - `π̂` est la médiane, sur les membres, de l'inflation annuelle de l'année civile du texte budgétaire, dans la
    **référence** de la prévision de base, à législation constante. Il n'y a donc pas de circularité.
  - L'indexation « smic » suit la règle de la fiche du SMIC (D1, J1-C3). En attendant, elle est refusée au
    chargement.
- Ne rien déposer et déposer `base_de_reference()` donnent la même législation et le même rejet prévu. Le robot
  statu quo dépose ce lot.

**23. Points renvoyés par A4a, point 20.**
- **Corrélations `C`.**
  - Elles sont tenues dans `params/ecoles/correlations.yaml` : paires `{a, b, rho, statut, sources}`, avec
    `a < b` par identifiant, `hypothese_de_jeu` documentée.
  - `params.json` les recopie sous `correlations`. `C` = I, plus ces entrées.
  - La factorisation de Cholesky est faite au chargement. Un échec donne `DonneesInvalides`, et non
    `CalculNumerique`, car c'est une donnée.
  - Le fichier est vide (C = I) tant qu'`econometre` et `eco-macro` n'ont rien proposé. Ce n'est pas bloquant
    pour la démo.
- **Loi normale tronquée** : toujours refusée au J1. Les fiches de C1 emploient la loi triangulaire ou la loi
  uniforme.
- **Questions d'étude.**
  - Un paramètre de `P` porte un champ facultatif `question_etude: "<id>"` dans le registre. Une question est
    l'ensemble des paramètres qui portent le même identifiant ; la liste des questions est triée.
  - Le moteur lit ce champ dans `params.json`.
  - Un contrôle de `make check` vérifie que chaque paramètre de `P` lu par un mécanisme implémenté a une
    `question_etude`, ou figure dans les exclusions de JEU-001 (règle d'inscription, symétrique pour toutes les
    voies).
- **`V_C2` et `L_v`** : champ facultatif `localisation_c2: [identifiants du point 13]` sur un paramètre de `P`.
  `L_v` est l'ensemble des paramètres qui citent `v`, et `V_C2` l'ensemble des `v` cités. Les valeurs sont dans
  `MAC-001` et `FIN-001`.
- **Bornes légales** (`rules/bornes.yaml`, par exemple les taux minimaux de la directive TVA) :
  - entrées `{parametre, min, max, id_contrainte, source}`, recopiées dans `params.json` sous `bornes_legales` ;
  - lues par `evaluer_lot` et `bornes`, avec un refus `HORS_BORNE` qui cite `id_contrainte` ;
  - ce sont des intervalles, donc le point 7 tient ;
  - les valeurs viennent de J1-C2, avec `eco-europe` et `institutions-ue`.
- **Cache des foyers et empreinte incrémentale** : non requis au J1-C1 (point 18) ; on mesure d'abord.
- (Précisé par A6, points 1 et 2 : contraintes de tirage, forme des champs d'étude et contrôle.)

**24. `Prevision` en niveaux et chemin de la validation (amende A4a, point 9).**
- Chaque point de `Prevision` porte en plus `reference: {mediane, bas, haut}`, qui sont les **niveaux** de la
  référence par membre. Ils sont nécessaires :
  - à la base de référence (point 22) ;
  - aux trajectoires du tableau de bord ;
  - à la validation.
- Les champs d'effet ne changent pas.
- **Validation** : `f27_api::validation::contexte_programme(donnees, graine, programme: Vec<ApplicationConnue>)`.
  - Cette fonction existe seulement avec la fonctionnalité `acces-test`, donc en Python.
  - Elle construit l'état de création et range le programme daté, par exemple les étapes du CICE et de son
    financement, dans `base_connue`.
  - L'évaluateur appelle `prevoir_membre(·, m, Lot::base(), Ans3)` pour m = 1…M, sur le contexte avec programme
    et sur le contexte sans programme. L'écart par membre se calcule en niveaux, avec les mêmes `ChocMembre` : ce
    sont des nombres aléatoires communs.
- Il n'y a ni chemin de calcul propre à la validation, ni commande nouvelle.

**25. Tests imposés (en plus d'A4a, point 19).**

| Test | Qui | Critère |
| --- | --- | --- |
| Clé des conseillers | `dev-moteur`, `devops` | Aucun `Graine` ni `tirage_indexe` sous `crates/conseil/` ; dérivation de `cle_conseillers` figée par des vecteurs de test ; remplacer `monde_cache` et les chocs réels (accès de test) laisse `contexte_prevision` identique au bit près |
| Clôture | `dev-moteur` | `Terminer` avec une file non vide est refusé par `COMMANDES_EN_ATTENTE` ; à `indice_fin`, toute commande autre que `Terminer` et `avancer_mois` sont refusés par `HORS_CALENDRIER` ; chaque commande du journal, sauf `Terminer`, est payée |
| Invariants | `dev-moteur`, `qa`, `econometre` | `I1` à `I7` sur le réel et les 30 membres, 36 mois, 20 graines, mesure à la hausse et à la baisse |
| Symétrie | `dev-moteur`, `neutralite` | Pour chaque paramètre légal de C1, les mesures `+δ` et `−δ` passent par le même code ; un test vérifie que la réponse de premier ordre est opposée à la tolérance près, sauf non-linéarité déclarée par la fiche |
| Leviers | `devops`, `dev-moteur` | Un paramètre fermé est refusé par `levier.ferme`, avec le même texte dans les deux sens ; il est absent de `vue_joueur.leviers` ; `tools/leviers.py` échoue sur un levier exposé sans fiche validée, sans épisode vert ou sans biais, ou sans ses deux sens |
| Aveuglement de C1 | `dev-moteur` | Les tests d'A4a, point 19, sont étendus à `trimestre` : `EtatMacro` publié identique entre deux mondes cachés jusqu'à la première publication |
| Parallèle = séquentiel | `dev-moteur`, `qa` | Inchangé, avec les séries macro ; empreinte de prévision ajoutée au banc des six hôtes |

#### Partie 3 — Découpage de J1-C1 (ordre d'exécution)

| # | Tâche | Agent | Dépend de | Critère d'acceptation |
| --- | --- | --- | --- | --- |
| C1-0 | Corrections de B3a : clé des conseillers (point 8) et clôture (point 9) | `dev-moteur` | — | Tests « clé des conseillers » et « clôture » verts ; **fusionnée avant le gel des références de `qa` (J1-Q2)** |
| C1-1 | Fiches `MAC-001` et `TRA-001` | `eco-macro` (TRA-001 relu par `eco-travail`) | — | Statut `revue`, puis `validee` après les relectures (`econometre`, `eco-fiscalite`, `neutralite`, architecte) ; chaque équation trouve sa place dans la signature du point 11 ; `EtatMacro` sans variable latente ; au plus 25 paramètres nouveaux dans `P` (`P` ≤ 150, A4a, point 6) ; chaque valeur inscrite au registre avec une source ou `hypothese_de_jeu` ; chocs (point 16), variables publiées (point 13), `localisation_c2` et `question_etude` renseignés ; résolution explicite ou point fixe justifié ; mêmes équations à la hausse et à la baisse (asymétrie éventuelle de la répercussion de la TVA : sourcée, déclarée, relue par `neutralite`) |
| C1-2 | Fiche `FIN-001` et paramètres légaux de C1 | `eco-fiscalite` (avec `politologue` pour l'entrée d'instabilité) | C1-1 en `revue` | Statut `validee` ; table des impôts base × taux ; IR par l'indice de revenu (point 18) ; APUL exogène ; prime de risque (point 21) ; carbone (point 20) ; champ `indexation` des paramètres légaux ; `params/jeu/leviers.yaml` initial, **tous `expose: false`** ; recettes de l'année de départ rapportées par grand impôt contre les comptes publiés (TVA, cotisations, IR), écart attendu dans ± 3 % ou expliqué |
| C1-3 | `macro.json` du jeu (départ en 2027, trimestres antérieurs marqués `scenario`) et du paquet de validation 2012 | `data-engineer` (hors des quatre agents nommés, **nécessaire**) | C1-1 et C1-2 en `revue` | Contrat de `DATA_CONTRACTS.md` tenu ; `make data-check` vert ; sources au registre, vérifiées par `verificateur-sources` ; comptes de départ qui satisfont `I2` à `I7` |
| C1-4 | Implémentation : `f27_econ::coeur`, sections 10, 11, 12 et 17, publication et recalage, invariants, `Prevision` en niveaux, `base_de_reference`, leviers dans le moteur, questions, `contexte_programme`, indices de calendrier en paramètres (point 5) | `dev-moteur` (`dev-perf` pour la mesure) | C1-0 ; C1-1 et C1-2 `validee` ; C1-3 | `make test`, `make lint` et `make valider` verts ; tests du point 25 ; budget du point 18 mesuré et consigné ; annotations `#[mecanisme("MAC-001")]`… ; formes JSON à jour dans `DATA_CONTRACTS.md` ; `version_format` « `main` + 1 » |
| C1-5 | Épisode CICE et épisode « invariants » ; questions d'étude de JEU-001 ; proposition de `C` (facultative) | `econometre` | C1-4 | CICE évalué selon la règle de `60-validation.md` sur le paquet 2012, avec le chemin du point 24 : vert, ou rouge écrit sans retouche de la cible ; seuil de sensibilité à la population de 2012 fixé avant le calcul (point 15) ; invariants verts ; la liste des leviers exposables est proposée au manager, qui seul change `expose` |

**Points pour le manager.**
1. C1-0 passe avant le gel des références de J1-Q2.
2. C1-3 demande `data-engineer`.
3. L'exposition du levier carbone sans épisode (point 20) relève du manager, avec la neutralité.
4. L'entrée d'instabilité demande un complément de fiche `POL-` (`politologue`).
5. Le drapeau de build de la démo revient à `dev-interface` (point 9).
6. La valeur de `jeu.publication.revisions_actives` pour la démo est à fixer par `econometre`, avec le directeur de
   jeu (point 12).

**Conséquences.**
- Pour `dev-moteur`, `eco-macro`, `eco-fiscalite`, `data-engineer` et `econometre` : les tâches C1-0 à C1-5 ci-dessus.
- Pour `devops` :
  - les contrôles textuels du point 8 (sous `crates/conseil/` et `playtest/robots/`) ;
  - la règle de dépendance de `f27-econ` (point 2) ;
  - `tools/leviers.py` (point 19) ;
  - le contrôle de `FixerParametreLegal` sous `web/src/`.
- Pour `game-designer-systemes` : `jeu.calendrier.indice_bilan` et `indice_fin` (point 5).
- Pour `politologue` : l'indice d'instabilité dans une fiche `POL-` (point 21).
- Pour `dev-interface` :
  - le drapeau de build de la démo (point 9) ;
  - `vue_joueur.leviers` et `banc` (point 19) ;
  - les niveaux de `Prevision` (point 24).
- Pour `qa` : les références J1-Q2 sont régénérées après C1-0.

### A5 (2026-12-14) — Socle des événements à choix et des cartes de décret, J1-EV-A (amende A4a, points 3, 5, 8, 9, 10, 13, 15, 17 et 19 ; A4b, points 9 et 25 ; complète D11 et D15 ; amende l'ADR 0008, points 3.2 et 3.3)

**Contexte.** `designer-evenements` a spécifié le socle (tâche J1-EV1, commit d989436) :
`docs/evenements/systeme.md` (besoins B1 à B12, §13 ; découpage, §15 ; questions, §16), `docs/evenements/demo.md`,
`docs/evenements/evenement.schema.json`, `content/evenements/demo/` et `docs/mecanismes/JEU-002.md`. Le chemin
critique est EV-A → EV-D → EV-M1 → EV-M3 → EV-I ; le coupe-circuit tombe le **18 janvier 2027**
(`content/evenements/demo/regles.yaml`).

**Décision du manager, inscrite ici** : un événement en attente de choix **bloque l'avance du mois**, par un refus
structuré `EVENEMENT_EN_ATTENTE`, sur le modèle de `COMMANDES_EN_ATTENTE` (A4b, point 9). Les robots choisissent
par leur politique. Aucun choix par défaut n'est jamais appliqué automatiquement, ni par le moteur, ni par l'hôte,
ni par le harnais des robots.

Lecteurs : `dev-moteur`, `data-engineer`, `dev-interface`, `devops`, `qa`, `designer-evenements`,
`game-designer-systemes`, `narrative-designer`, `ux-designer`, `neutralite`, `testeur-de-jeu`, `dev-perf`. Les noms
de types et de fonctions sont des contrats, sauf mention « indicatif ». Les formes JSON sont dans
`docs/DATA_CONTRACTS.md`, section « Socle des cartes (ADR 0003-A5) ».

#### 1. Décrets et événements : une seule machine (question 3)

| Critère | (a) Deux machines : événements en section 22, décrets en section 19 | (b) **Une machine de cartes**, section 19 |
| --- | --- | --- |
| Simplicité | Deux états, deux commandes, deux prix, deux cartes à l'écran, deux jeux de tests | Un état, une commande, un prix, une carte à l'écran |
| Réversibilité | Fusionner plus tard coûterait un changement de disposition et de commande | Séparer plus tard reste possible : la catégorie est déjà une donnée |
| Déterminisme | Deux ordres de résolution dans le même mois, à accorder entre eux | Un seul ordre (point 5) |
| Performance | Identique | Identique |
| Coût | Machine des décrets en phase D : 4 à 5 jours-agent (`dev-moteur` 3, `dev-interface` 2) | Socle, plus 1 à 1,5 jour pour ce qui est propre aux décrets |

**Retenu : (b).** Les décrets de la démo (D1, D2, D3, D8) ont la forme d'un événement : déclencheur au calendrier
(`calendrier.avant_decret`, mois de `reglages`) ou hors bande (D3, D8, comme E7), 2 à 4 options, prix par
`Partie::prix`, choix au journal. Ce qui leur est propre tient dans le format :
- `categorie: decret` (les événements portent `categorie: evenement`). Une carte de catégorie `decret` est hors du
  plafond mensuel (`regles.hors_plafond`) et passe avant les événements dans l'ordre du mois (point 5) ;
- un effet `commande.decret` : il porte un `Lot` de nature `Decret`, dont les valeurs sont des identifiants de
  `params/` (aucun nombre dans la carte). Il ajoute le vocabulaire du §7.4 de `systeme.md`. Sa forme exacte est
  fixée par `game-designer-systemes` avec les fiches des décrets ; elle ne demande pas d'amendement ;
- le coût de rupture d'un engagement (E9), dans le prix de chaque option de la carte (point 4).

Les crises gardent leur section 20 (comptes à rebours, issues, défaite). Un choix ouvert par une crise pourra être
une carte de catégorie `crise`, ajoutée en fin de la liste des catégories, sans amendement.

**Coût.** +1 jour pour `dev-moteur` dans EV-M7 (effet `commande.decret`, catégorie, ordre) et +0,5 jour pour
`dev-interface` (mention « décret » sur la même carte). Le code des décrets prévu en phase D disparaît. **Caduque
si** un décret exige un état que n'a pas un événement (par exemple une négociation en plusieurs tours) : il prendrait
alors des champs ajoutés en fin de la section, sans seconde machine.

#### 2. Place dans l'état : la section 19 devient `cartes` (question 1)

- La section 19 `decrets: Decrets`, vide en v2, est renommée **`cartes: Cartes`**. Elle porte les événements et
  les décrets. **Pas de section 22** : `Etat` garde ses 21 sections. Renommer un champ ne change pas le postcard ;
  la disposition change parce que la section se remplit (point 3).
- Contenu (noms indicatifs pour les champs internes ; vecteurs triés, ni `HashMap` ni `HashSet`, aucun `f64` nu,
  D3) :

| Champ | Contenu | Ordre |
| --- | --- | --- |
| `prochaine_occurrence: u32` | Numéro de la prochaine carte affichée, à partir de 1, toutes catégories confondues | — |
| `affichees: Vec<Instance>` | Cartes affichées à l'indice courant, toutes en attente de choix | par `occurrence` |
| `reportees: Vec<Reportee>` | `{id, objet?, mois_vise_initial}` : candidates non affichées, au tirage déjà réussi (règle `report`) | rang de priorité, `id`, `objet` |
| `suites: Vec<Suite>` | `{carte, origine: (id, occurrence), echeance: Mois}` ou `{carte, origine, fenetre: (debut, fin), cle}` | échéance ou début, puis `carte`, puis `origine` |
| `marqueurs: Vec<Marqueur>` | `{id, origine, debut, fin, objet?, a_echeance?: CapitalPolitique}` (§9 de `systeme.md`) | `fin`, `id`, `origine` |
| `engagements: Vec<Engagement>` | `{decret, option_engagee, echeance, origine}` (§9.2) | `echeance`, `decret` |
| `historique: Vec<Choix>` | `{id, categorie, occurrence, mois, objet?, issue?, option, contexte_immediat}` | par `occurrence` |

- `Instance` : `{id, categorie, occurrence, mois, objet?, issue?, origine?, contexte: Vec<(nom, ValeurContexte)>,
  options: Vec<id>, repli?: id}`. `options` est la liste des options **disponibles**, dans l'ordre d'affichage
  (`ordre_options` appliqué), calculée une fois à l'affichage ; une option absente ne revient pas dans le mois.
  `ValeurContexte` reprend les types d'ADR 0008, point 3.3, plus `variable` (chaîne d'une énumération fermée), avec
  les types de `f27_core::unites`.
- **Contexte immédiat et contexte différé.** Une source de contexte est **immédiate** si elle se lit dans l'état
  (publications rangées, parlement, R gardé avec la mesure, ministre, tirages) : sa valeur est copiée dans
  l'instance. Elle est **différée** si elle demande une prévision d'ensemble : `prevision.solde_public.mediane`,
  `prevision.solde_public.bande`, `ecart.trajectoire_solde`, `prevision.k1_conseillers`, et toute source
  `prevision.*` future. Une valeur différée n'est pas rangée : elle se calcule à la lecture
  (`Partie::contexte_carte`, point 8) sur la prévision de base `Ans3` de l'indice, par le cache ou en séquence. Elle
  reste figée par construction : la carte ne vit qu'à l'indice de son affichage, et l'état ne change pas avant le
  choix. Une condition (déclencheur, `disponible_si`, `si_issue`) ne lit **jamais** une source différée ; le
  chargeur le refuse (`DonneesInvalides`).
- **Ministre et hypothèse de croissance** (règle du design §17.6, besoin B8) : leurs champs s'ajoutent **en fin de
  la section 15 `parlement`** (gouvernement en place ; hypothèse rattachée au texte budgétaire), par la tâche §17.6,
  sans nouvel amendement. Le socle les lit par `vue_evenements`.
- **Pourquoi** : une machine (point 1) appelle une section, et la section 19, réservée aux cartes de décret, est la
  place naturelle ; elle évite une section morte. **Caduque si** la section dépasse 50 Ko dans une partie de 60
  mois : on élaguerait l'historique des contextes, par amendement.

#### 3. Sauvegarde, empreinte et rejeu (question 1, suite)

- **Format : la version reste 2 sur la branche du J1.** A4a, point 15 : `version_format` augmente à chaque fusion
  sur `main` qui change la disposition ; sur une branche, il reste « `main` + 1 ». `main` est en v1 ; la v2 sera
  celle de la PR du J1. Le changement de disposition (section 19 remplie, `Commande::ChoisirOption`, champs ajoutés
  à `Prix`, donc à `CommandeValidee`) reste donc dans la v2. La v3 sera le premier changement de disposition après la
  fusion du J1.
- **Sauvegarde de référence** : `engine/tests/sauvegardes/partie_j0_v2.sav` n'est pas encore fusionnée sur `main`.
  EV-M1 la régénère, avec une partie qui affiche et choisit au moins une carte, et met à jour `SHA256SUMS` dans le
  même commit. Elle est figée à la fusion du J1.
- **Builds internes** : une sauvegarde v2 d'un build interne antérieur peut ne plus se décoder. Le refus doit être
  propre (`PaquetDifferent`, puisque l'empreinte du paquet change aussi, point 9 ; sinon `DonneesInvalides`), jamais
  une panique. Le test de chargement des anciennes sauvegardes d'A4a, point 15, le couvre.
- **Empreinte d'état** : elle couvre la section 19. Elle change dès l'indice 0, car les vecteurs vides de `Cartes`
  prennent un octet chacun en postcard. Les références de déterminisme de J1-Q2 (`qa`) sont donc régénérées **une
  fois**, après l'intégration commune d'EV-D et d'EV-M1 (point 9).
- **Rejeu** : l'affichage est une fonction pure de l'état (étape 12 bis) ; le choix est une commande du journal.
  `rejouer(journal)` reproduit la partie au bit près, prix compris (A4a, point 15). Une sauvegarde faite pendant
  qu'une carte attend se recharge sur la même carte, avec le même contexte immédiat, la même issue et, par
  construction, le même contexte différé.
- **Un choix est définitif** dès qu'`appliquer` l'accepte : comme toute commande, il n'a pas d'annulation.
  L'interface demande une confirmation.

#### 4. `Commande::ChoisirOption`, refus et prix (question 2)

- **Commande** ajoutée en fin d'énumération (A4a, point 10) : `ChoisirOption { carte: String, occurrence: u32,
  option: String }`. JSON : `{"type": "ChoisirOption", "carte": "e2", "occurrence": 4, "option": "soutenir"}`.
  Le champ s'appelle `carte` (et non `evenement`) parce qu'il sert aussi aux décrets ; `systeme.md` se lit ainsi.
  `occurrence` est le numéro d'affichage de la carte dans la partie (`prochaine_occurrence` au moment de
  l'affichage).
- **Validation par `appliquer`**, dans cet ordre ; le premier refus l'emporte :
  1. `PARTIE_TERMINEE` ;
  2. `EVENEMENT_INCONNU` : aucune instance de `cartes.affichees` n'a cet `id` et cette `occurrence` ;
  3. `CHOIX_DEJA_FAIT` : un `ChoisirOption` de la même carte et de la même occurrence attend déjà dans la file ;
  4. `OPTION_INDISPONIBLE` : l'option n'est pas dans `options` de l'instance (absente, exclue par `si_issue` ou par
     `disponible_si`) ;
  5. refus propres à la commande que l'option porte (`commande.deposer_retrait`, `commande.decret`, ralliement…) :
     ceux de cette commande, avec sa contrainte (`HORS_CALENDRIER`, place manquante…) ;
  6. `RESSOURCE_INSUFFISANTE` contre les ressources **projetées** (A4a, point 10), avec `date_possible: null` (une
     carte n'attend pas). Ce refus ne vise jamais l'option de repli quand elle est servie au coût ramené (point
     suivant).
- **Motifs de refus** ajoutés en fin, dans cet ordre, après `COMMANDES_EN_ATTENTE` : `EVENEMENT_INCONNU`,
  `OPTION_INDISPONIBLE`, `CHOIX_DEJA_FAIT`, `EVENEMENT_EN_ATTENTE`. `Refus` gagne deux clés, en fin et toujours
  présentes : `cartes` (liste de `{id, occurrence}`, `[]` si sans objet) et `option` (`null` si sans objet). Un
  `Refus` n'est ni rangé ni haché : la sauvegarde n'est pas touchée.
- **`EVENEMENT_EN_ATTENTE`** (contrainte `cartes.en_attente`, `cartes` = toutes les instances affichées sans
  `ChoisirOption` dans la file) est rendu par :
  - `avancer_mois`, après `PartieTerminee` et après `HORS_CALENDRIER` d'`indice_fin` (A4b, point 9) ;
  - `Terminer`, après `COMMANDES_EN_ATTENTE`. Ce cas ne se produit pas en jeu, puisqu'aucune carte ne s'affiche aux
    indices où `Terminer` est permis (point 5). C'est une garde ;
  - `pas_mensuel` lui-même, si les commandes reçues ne contiennent pas exactement un `ChoisirOption` par instance
    affichée. Cette garde rend le pas pur, sans compter sur la `Partie` : `rejouer` et les tests appellent le pas
    directement.
- **Commandes ordinaires pendant l'attente** : permises. La carte ne bloque que l'avance et la clôture.
- **Prix**. `Partie::prix(&ChoisirOption)` reste la seule fonction de coût. `Prix.capital_politique` gagne deux
  champs, en fin : `option` (coût propre de l'option : un paramètre, ou `conversion_rejet_prevu_mesure`, soit
  `entier_le_plus_proche(plafond × min(1, R / R_sat))` sur le R gardé avec la mesure, B4 ; ou le coût ramené du
  repli) et `engagement` (coût de rupture d'un engagement, carte de catégorie `decret` seulement). On a donc
  `total = base + rejet_prevu + ralliement + option + engagement`. Le prix ordinaire de la commande que l'option
  porte (`cout.ordinaire`) remplit `base`, `rejet_prevu`, `ralliement`, `capacite`, `places` et `depense_euros`,
  comme pour la commande seule. `Prix` gagne aussi `repli: bool`, en fin : `true` quand le coût de l'option de repli
  a été ramené au capital projeté (débit jusqu'au plancher, §7.3 de `systeme.md`). `prix_immediat` rend
  `rejet_prevu: null` et `complet: false` si l'option porte un lot. Une option sans coût rend un `Prix` à zéro.
- **Préparé pendant l'avance** (amende A4a, point 9) : `previsions_a_preparer` liste la base `Ans3`, puis le lot de
  chaque option de chaque carte affichée qui en porte un (ordre des occurrences, puis ordre d'affichage des options),
  puis les demandes de groupe, puis la base `Ans10`.
- **Application au pas** (étape 2, ordre du journal) : débit exact du `Prix` rangé ; effets de l'option dans l'ordre
  déclaré ; suites programmées ; marqueurs et engagements ouverts ; instance déplacée dans `historique`. Un lot porté
  par une option (retrait, décret) est dérivé de l'**état d'entrée du pas** (l'état de l'indice du choix), jamais de
  l'état en cours de pas : `appliquer`, `prix` et le pas voient donc le même lot. Les effets `interface.*` ne changent
  pas l'état ; l'hôte les rend dès que le choix est accepté.
- **Pourquoi** : la carte suit exactement le chemin de toute commande (validation, prix, journal, débit). « Coût
  affiché = coût payé » s'obtient donc sans code propre. **Caduque si** une option devait coûter au moment d'une
  adoption ultérieure : ce serait un marqueur à échéance (§9), pas un prix différé.

#### 5. Étape 12 bis du pas et `vue_evenements`

Nouvelle étape de `pas_mensuel` (amende A4a, point 8), entre l'étape 12 (opinion, ressources) et l'étape 13
(`mois ← k+1`). Elle prépare les cartes de l'indice k+1 :

1. **Aucune carte** si k+1 vaut `jeu.calendrier.indice_bilan` ou `jeu.calendrier.indice_fin` (A4b, point 5), ou si
   une défaite est déclarée au pas (section 20). Les candidates à `report: si_condition_tient` passent dans
   `reportees`, les autres tombent. Le bilan s'ouvre donc toujours sans carte en attente, et `Terminer` n'est jamais
   bloqué en jeu. `etat_initial` ne joue pas cette étape : il n'y a aucune carte à l'indice 0 (écran de lancement).
   La règle `fin: aucun_evenement_a_l_indice_de_fin` de `regles.yaml` se lit ainsi.
2. Fermeture des marqueurs et des engagements dont la fin vaut k+1, et application de leur effet à échéance (débit
   dans la limite du plancher). Un marqueur est actif aux indices `debut ≤ i < fin` ; une fenêtre de suite suit la
   même convention. La fermeture précède donc l'évaluation des conditions de l'indice k+1.
3. `vue ← vue_evenements(&Etat, &Donnees)`, dans `api::vue`, à côté de `contexte_prevision`. C'est la **seule**
   fonction qui construit la vue des déclencheurs. Elle ne lit jamais les sections 7 (`monde_cache`) ni 10
   (`economie`) ; elle lit les publications rangées (observations) et les sections publiques. Point de revue
   unique, comme A4a, point 4.
4. Candidates, dans l'ordre de constitution de `systeme.md`, §6.1, point 3 (reportées dont la condition tient,
   sans nouveau tirage ; suites échues ; déclenchements), pour chaque carte présente dans la partie (point 9,
   capacités).
5. **Ordre du mois** : d'abord les cartes de catégorie `decret`, par `id` ; puis les événements : reportés d'abord,
   puis rang dans `priorites`, puis `id` ASCII, puis identifiant d'objet ASCII. Les décrets sont tous affichés ;
   les `max_par_mois` premiers événements aussi ; les autres sont reportés ou tombent (§6.1, point 6).
6. Pour chaque carte affichée, dans l'ordre : `occurrence ← prochaine_occurrence++`, issue tirée, contexte immédiat
   copié, options disponibles calculées et ordonnées.

- **Budget de l'étape** : aucune prévision d'ensemble, aucune passe de microsimulation, aucun appel à `trimestre`.
  Elle ne lit que l'état et le paquet. Cible : moins de 1 ms en natif pour l'ensemble de la démo, mesurée par
  `dev-perf` avec le pas. C'est la raison du contexte différé (point 2).
- **Aveuglement** : le code du socle vit dans le module `api::cartes`. `vue_evenements` y entre seule, et les
  fonctions de faits ne prennent que `&VueEvenements`. Un contrôle textuel de `make check` (`devops`) refuse sous
  `engine/crates/api/src/cartes/` les noms `monde_cache`, `economie`, `reel::` et `tirage_indexe` (les tirages
  passent par `tirage_carte`, point 6). Une crate séparée, comme `f27-conseil`, donnerait la garantie au
  compilateur, mais elle obligerait à déplacer les types du parlement et des publications : ce coût n'est pas pris
  avant le 18 janvier. **Caduque si** le contrôle textuel laisse passer une lecture réelle en revue : on passe alors
  à la crate.
- **Ordre d'affichage des options** (`parite_graine`) : parité de `graine.valeur()`, clés ASCII comparées en octets,
  sans collation (ADR 0008, point 5.2).

#### 6. Tirages (question 4)

- **La clé ne change pas.** `Cle::Evenement { id: String, mois: u32 }` existe déjà (A4a, point 5) ; sa disposition
  postcard est inchangée, donc ni `version_format` ni aucun tirage existant ne bouge. Seul son commentaire change :
  « cartes (événements et décrets) », au lieu de « réservé à la phase D ».
- **Flux séparé.** Tous les tirages du socle passent par `tirage_carte(graine, id, mois)`, qui appelle
  `tirage_indexe(graine, "evenements", &Cle::Evenement { id, mois })`. Ils sont indépendants :
  - du monde caché et des chocs réels, qui ont d'autres noms de flux (`monde`, `chocs`) et d'autres variantes
    (`Epsilon`, `Choc`) ;
  - des conseillers, qui tirent avec la clé dérivée `CleConseillers` sous un autre contexte BLAKE3 (A4b, point 8).
  Une collision demanderait la même entrée BLAKE3, donc le même nom de flux et la même variante.
- `mois` est l'indice d'affichage visé (k+1). Les usages et l'ordre de consommation sont ceux du §10.1 de
  `systeme.md`. Pour un déclenchement par objet, le moteur forme `id = "<cle_tirage>/<objet>"`. L'identifiant
  d'objet est stable : `t<numero>` pour un texte et la mesure qu'il porte (`numero` de la section 15, jamais
  réutilisé), `<decret>/<mois>` pour un décret.
- **Une clé appartient à une seule carte.** Le chargeur refuse qu'une même chaîne `cle_tirage` soit déclarée par
  deux cartes (`DonneesInvalides`). Un nœud de chaîne qui doit reprendre une valeur de son origine la copie par la
  source de contexte nouvelle **`origine.<nom>`** (contexte de l'instance d'origine), et non par un second tirage.
  Correction demandée : `e2b` et `e2c` déclarent aujourd'hui `cle_tirage: e2/sujet`. Tirée à un autre mois, cette
  clé donnerait un **autre** sujet que celui d'`e2`, contrairement à ce que dit leur note.
- Tests : vecteurs figés de `Cle::Evenement` en postcard et de `tirage_carte` ; ajouter une carte ne change aucun
  tirage existant ; même suite de tirages pour les sept familles (§12 de `systeme.md`).

#### 7. Politique « statu quo » des cartes

- Le moteur simule lui-même le robot « statu quo » (`ecart_reel_statu_quo`, A4a, point 13), et les tests avancent
  souvent sans commandes. Avec des cartes bloquantes, ils ont besoin d'une politique explicite. Ce n'est **pas** un
  choix par défaut du joueur.
- Chaque carte déclare **`statu_quo`** : l'id d'une option, ou une table issue → option pour une carte à issues.
  Le chargeur vérifie que l'option existe et qu'elle est disponible pour chaque issue (une option `disponible_si` ne
  peut pas être l'option de statu quo). `neutralite` relit ce champ avec la carte : il doit désigner l'option qui
  laisse les choses en l'état, sans dépendre de la famille ni du sens d'une mesure.
- `f27_api::cartes::choix_statu_quo(&Instance, &Donnees) -> ChoisirOption`. Elle est utilisée par
  `ecart_reel_statu_quo`, par les tests Rust et par la liaison Python (`choix_statu_quo`, pour les robots qui la
  veulent comme politique). Elle n'est **pas** exposée en WASM. Un contrôle textuel de `make check` refuse
  `choixStatuQuo` et `statu_quo` sous `web/src/` hors des tests.
- Robots : le robot reçoit `vue_joueur` et rend un `ChoisirOption` par carte en attente, selon sa politique. Si
  l'avance est refusée par `EVENEMENT_EN_ATTENTE`, le harnais lève une erreur de robot, sans choisir à sa place.

#### 8. Ce que voit l'hôte : `vue_joueur`, contexte des cartes et faits publics datés

- `VueJoueur` gagne `cartes` : `en_attente` (instances affichées, avec leur contexte immédiat, les entrées
  différées marquées `differe: true` et `valeur: null`, les options disponibles dans l'ordre d'affichage avec
  `recit`, `repli` et leurs effets `interface.*`, et `choix`, l'option déjà choisie dans la file ou `null`),
  `marqueurs`, `engagements` et `historique`. Lecture **publique**. Les lectures séparées proposées en B11
  (`evenementsAffiches`, `marqueurs`, `historiqueEvenements`) ne sont **pas** créées : `vue_joueur` les contient, et
  c'est la seule entrée des robots.
- **`Partie::contexte_carte(id, occurrence) -> Vec<(nom, ValeurContexte)>`** (publique) : contexte complet,
  différé compris (prévision de base par le cache, sinon en séquence). WASM `contexteCarte`, Python `contexte_carte`.
- **Occasions de texte** (amende l'ADR 0008, point 3.2) : `occasions_texte` produit, pour chaque carte en attente,
  l'occasion `evenement.<id>.corps` avec **tout** le contexte de l'instance, différé compris. Elle reste une lecture
  publique, fonction de l'état : le contexte différé ne lit que la prévision de base, qui ne lit pas le monde caché.
  Le fichier de carte ne porte donc aucun champ de texte (point 9).
- **Faits publics datés** (demande d'`ux-designer`, pour la carte de fin). `VueJoueur.faits` est une liste de
  `{mois, type, objet, valeurs}`, où `valeurs` suit les types de contexte, triée par `mois`, puis rang du `type`,
  puis `objet`. Elle est calculée à la lecture par `faits_publics`, dans `api::vue`, depuis les sections publiques
  seulement ; elle n'est **pas** rangée dans l'état. Il n'y a donc qu'une vérité par fait, et rien de plus à hacher.
  Liste fermée des types (ajouts en fin, chacun relu par `neutralite`) :

| # | `type` | Valeurs | Source | Livré par |
| --- | --- | --- | --- | --- |
| 1 | `carte.choix` | `categorie`, `carte`, `option` (`objet` = `<id>#<occurrence>`) | section 19, `historique` | EV-M1 |
| 2 | `texte.issue` | `nature` (`TexteBudgetaire` pour le sort du budget), `issue` (`adopte`, `rejete`, `adopte_sans_vote` pour le 49.3, `loi_speciale`), `ecart_voix` (entier, ou `null` sans vote) | section 15 | EV-M1 pour ce que la procédure de B3b date déjà ; le reste avec la procédure |
| 3 | `texte.non_depose` | `nature` (daté du dernier mois de dépôt du calendrier) | section 15 et calendrier | idem |
| 4 | `texte.decision_cc` | `censure` (`aucune`, `partielle`, `totale`), `articles` (entier) | section 15 | tâche du Conseil constitutionnel (`institutions-fr`) |
| 5 | `censure.vote` | `issue` (`adoptee`, `rejetee`), `ecart_voix` | section 15 | tâche de la censure (`institutions-fr`, `POL-`) |
| 6 | `ministre.depart` | `personnage`, `cause` (`affaire`, `hypothese`, `remaniement`) | section 15, fin (point 2) | tâche §17.6 |
| 7 | `ministre.nomination` | `personnage` | idem | tâche §17.6 |
| 8 | `mobilisation` | `forme`, `base` (entité, ou `null` dans la forme scénarisée), `mesure`, `duree` | section 19 (e4, e4_k3) ou section 20 (appel K3 rangé) | EV-M4 ; phase D pour K3 |
| 9 | `crise.ouverture`, `crise.issue` | `crise`, `issue` (`close`, `defaite`), `duree` | section 20 | phase D |

Ces types couvrent les faits du §5.1 de `docs/ux/j1-carte-de-fin.md`, sauf `variation_extreme`, qui se lit dans les
publications. Les noms d'affichage (`budget_49_3`, `mise_en_cause`…) et leurs formes restent du contenu de la carte
de fin, relu par `neutralite` (revue J1-N8, EV9).

- **Règle de rétention** : le propriétaire d'une section source garde chaque fait daté pendant toute la partie
  (texte clos, motion, ministre parti). Un type dont la source n'existe pas encore est simplement absent de la
  liste : son ajout ne change pas le contrat.
- La carte de fin (ADR 0010, point 2.2) lit `VueJoueur` : `faits` y entre sans amender l'ADR 0010. Le choix des 2
  ou 3 faits marquants reste la règle déterministe écrite en données par le directeur de jeu. Un fait ne porte
  aucune famille, voie ni jugement sur le sens d'une mesure.

#### 9. Paquet : `evenements.json` dans `Donnees` (question 6)

- **Cinquième fichier du paquet** (après `menages.json`, `params.json`, `territoires.json` et `macro.json`, A4b,
  point 15) : `data/jeu/evenements.json`, format `france2027.evenements`, `version_format` 1. Il est construit par
  `pipeline/build/evenements.py` (`data-engineer`, EV-D) depuis `content/evenements/<ensemble>/` et
  `content/decrets/`, et lu par le moteur en octets. Le contrat détaillé est dans `docs/DATA_CONTRACTS.md`.
- **Forme compilée** : seulement ce qui change le jeu (catégorie, entrée, déclencheur, issues, contexte, options,
  ordre, `statu_quo`, règles de l'ensemble). Aucun champ de texte ni de documentation (`textes`, `intention`,
  `symetrie`, `emprunt_au_genre`, `lecture_publique`, `limites`, `questions`, `note`, `etiquette`, `statut`) : les
  clés de texte suivent la convention `evenements.<id>.…` d'ADR 0008, contrôlée par `make check`. Corriger un texte
  n'invalide donc aucune sauvegarde (ADR 0008, point 3.2). Les nombres restent des identifiants de `params/`.
- **Un ensemble par paquet** au J1 (`demo`). Un paquet sans carte est valide (ensemble vide) : c'est celui des
  fixtures de test, ce qui garde les tests existants sans carte bloquante.
- **Capacités** (`entree`, §4.3 de `systeme.md`) : la liste des capacités de la partie est une **donnée**, le champ
  `capacites` de `regles.yaml`, recopié dans `evenements.json`. Le moteur tient la liste de celles qu'il sait servir
  (`CAPACITES_SERVIES`). Il refuse au chargement (`DonneesInvalides`) une capacité déclarée qu'il ne sert pas, et
  la présence simultanée de `crise.k3` et `crise.k3_absente`. Une carte dont une exigence n'est pas déclarée
  n'existe pas dans la partie. Ainsi le comportement ne dépend que du paquet et du code, jamais d'une détection
  implicite.
- **Contrôles du chargeur** (`DonneesInvalides`, au chargement et jamais dans le pas) : chaque identifiant de
  `params/` cité existe, avec la nature `jeu` et l'unité attendue par son usage (probabilité en `part` dans [0, 1] ;
  délai, fenêtre et durée en `mois` entiers ≥ 0 ; indices en `entier` ; coûts et plafonds en `capital_politique` ;
  seuil en `sans_dimension` ; `max_par_mois` entier ≥ 1). Les paramètres sont résolus **une fois**, sans recherche
  par chaîne dans le pas. Le chargeur contrôle aussi : suites sans cycle, clés de tirage uniques (point 6), aucune
  source différée dans une condition (point 2), `statu_quo` valide (point 7), et chaque carte présente dans
  `priorites` (catégorie `evenement`).
- **Signature** : `Donnees::depuis_paquet(&OctetsPaquet)`, avec `OctetsPaquet<'a> { menages, params, territoires,
  macro_, evenements: &'a [u8] }` (champs nommés). Elle remplace `depuis_octets` à trois arguments. La première des
  tâches EV-M1 et J1-C1 (C1-4) qui la touche l'introduit, et l'autre y ajoute son champ. Les hôtes reçoivent les
  fichiers dans **cet ordre fixé dès maintenant** : WASM `new Partie(menages, params, territoires, macro,
  evenements, graine)`, de même pour `charger` et `rejouer` ; Python, des arguments nommés. Tant que C1-4 n'a pas
  livré la lecture de `macro.json`, l'argument `macro` est accepté vide (zéro octet). L'ordre ne dépend donc pas de
  l'ordre des fusions.
- **Empreinte des données** : la forme canonique d'`evenements.json` s'ajoute **en fin** de la forme hachée
  (`Contenu`, D11). L'empreinte de tout paquet change, même vide. Une sauvegarde faite avec d'autres cartes est
  refusée par `PaquetDifferent`. Deux builds de défi ne sont compatibles que si leurs `empreinte_donnees` sont
  égales (ADR 0010, point 3.3) : les cartes en font partie, ce qui est voulu, puisqu'elles changent le jeu.
- **Paramètres** : les 23 paramètres de `params/jeu/propositions/evenements.yaml` passent **tels quels** dans
  `params/jeu/evenements.yaml` (`git mv`, statut `hypothese_de_jeu`), par EV-D. `game-designer-equilibrage` les
  ajuste ensuite par commit, comme tout paramètre de jeu. Attendre sa décision bloquerait le chemin critique.
  `jeu.capital_politique.rejet_prevu_saturation` (R_sat, POL-001) doit exister avant que le moteur serve e4
  (EV-M4) : le chargeur refuse sinon la fonction `conversion_rejet_prevu_mesure`.
- **Une seule invalidation** : le passage des paramètres change `params.json`, donc l'empreinte du paquet et celle
  de l'état (section 5). EV-D est développée en décembre, mais **intégrée dans `j1-budget-2028` avec EV-M1** : le
  paquet, l'état et les références de `qa` ne changent qu'une fois.

#### 10. Fiche de traçabilité (`systeme.md`, §16, question 2)

Le socle est une machinerie de commandes, comme la file parlementaire ou les études : son contrat est cet
amendement, **sans fiche `JEU-`**, et son code ne porte pas d'annotation `#[mecanisme]`. Ce qu'un événement fait au
jeu au-delà du socle reste sous fiche : la règle de JEU-002 (seuil et coût de « tenir »), POL-004 (forme K3), la
règle du §17.6 et les fiches des décrets. Le code de ces règles porte leur annotation.

#### 11. Tests imposés (en plus de `systeme.md`, §12)

| Test | Qui | Critère |
| --- | --- | --- |
| Blocage | `dev-moteur` | Avec une carte en attente : `avancer_mois` est refusé par `EVENEMENT_EN_ATTENTE`, `cartes` liste l'instance, l'état est inchangé ; `pas_mensuel` sans le choix est refusé de même ; après `ChoisirOption`, l'avance passe ; aucune carte n'est affichée à `indice_bilan`, à `indice_fin` ni à l'indice 0 |
| Refus de `ChoisirOption` | `dev-moteur` | Chacun des six refus du point 4, dans l'ordre ; commande refusée absente du journal ; deux choix de la même carte : le second est refusé par `CHOIX_DEJA_FAIT` |
| Statu quo | `dev-moteur`, `qa` | `ecart_reel_statu_quo` termine sur 20 graines avec l'ensemble de la démo ; `choix_statu_quo` absent du module WASM ; contrôle textuel sous `web/src/` |
| Contexte différé | `dev-moteur` | Le contexte complet est identique avec un cache vide et avec un cache plein, et après `charger` ; aucune condition ne lit une source différée (chargeur) |
| Faits | `dev-moteur` | `faits` est identique quand le monde caché est remplacé, à publications égales ; tri stable ; un fait par choix de carte |
| Paquet | `dev-moteur`, `data-engineer` | Capacité non servie, paramètre absent ou d'une mauvaise unité, clé de tirage en double, cycle de suites : `DonneesInvalides` ; le paquet vide est valide ; l'empreinte change d'un octet changé dans `evenements.json` et pas d'un texte changé |
| Budget de l'étape 12 bis | `dev-perf` | Mesurée avec le pas ; aucun appel à `trimestre` ni à FIS-001 dans l'étape (compteur de test) |

#### 12. Découpage, critères d'acceptation et calendrier (question 7)

Estimations en jours-agent. « Avant janvier » signifie : peut commencer, et finir, en décembre.

| # | Tâche | Agent | Contenu | Dépend de | Taille | Avant janvier ? | Critère d'acceptation |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EV-C | Ajustements du contenu | `designer-evenements` | `statu_quo` sur chaque carte ; `origine.sujet` dans e2b et e2c ; `capacites` et `fin` dans `regles.yaml` ; `cle_tirage: e6` (le moteur ajoute `/<objet>`) | EV-A | 0,5 | oui | Schéma et vérificateur d'EV-S verts sur les 14 fichiers ; aucune clé de tirage partagée ; relecture `neutralite` du champ `statu_quo` demandée |
| EV-S | Schéma et contrôle | `devops` | Schéma dans `schemas/`, avec les ajouts d'A5 (`categorie`, `statu_quo`, `origine.<nom>`, `capacites`, `commande.decret`) ; `tools/check_evenements.py` (§14 de `systeme.md`, plus clés uniques et sources différées hors conditions) ; contrôles textuels des points 5 et 7 | EV-A | 1 | oui | `make check` vert ; un test par contrôle dans `tests/tools`, avec un cas qui échoue ; les contrôles textuels échouent sur un fichier piégé |
| EV-D | Paquet | `data-engineer` | `pipeline/build/evenements.py` (forme compilée, contrôles, `check()`) ; `data/jeu/evenements.json` ; `git mv` des 23 paramètres ; `params.json` reconstruit ; tableau « Fichiers du jeu » | EV-S, EV-C | 1,5 | oui ; **intégration avec EV-M1** | `make data-check` vert ; deux constructions donnent les mêmes octets ; contrat de `DATA_CONTRACTS.md` tenu ; un nombre ou un champ de texte dans la forme compilée fait échouer ; taille ≤ 0,3 Mo |
| EV-M1 | Socle du moteur | `dev-moteur` | `OctetsPaquet` et lecture d'`evenements.json` (point 9) ; section 19 `cartes` ; `ChoisirOption` et ses refus (prix : coût propre en paramètre seulement) ; étape 12 bis (calendrier, historique, marqueurs, plafond, priorités, report) ; `vue_evenements`, `tirage_carte` ; `vue_joueur.cartes` et `faits` (types 1 et 2) ; `contexte_carte` ; `choix_statu_quo` et statu quo du bilan ; WASM et Python ; `partie_j0_v2.sav` régénérée ; formes JSON | EV-D (fixture d'ensemble vide et ensemble de test possibles avant) | 4 | préparation possible (`OctetsPaquet`, section 19, commande et refus sur un ensemble de test) ; **cœur du 4 au 8 janvier** | Tests du point 11 (sauf budget) et du §12 de `systeme.md` (rythme, rejeu, aveuglement, tirages) ; `make test`, `make lint` verts ; `qa` régénère J1-Q2 juste après |
| EV-M2 | Suites et marqueurs | `dev-moteur` | Suites, fenêtres, issues, énumérations, `origine.<nom>`, marqueurs à échéance, engagements, repli | EV-M1 | 1,5 | non | Tests « tirages » et « option toujours possible » de `systeme.md`, §12 |
| EV-M3 | Prix | `dev-moteur` | `Partie::prix` complet de `ChoisirOption` (`option`, `engagement`, `repli`, `cout.ordinaire`), `prix_immediat`, `previsions_a_preparer` | EV-M1 | 1,5 | non | « Coût affiché = coût payé » pour chaque option de chaque carte de la démo servie, cache plein et cache vide, à la hausse et à la baisse ; refus `RESSOURCE_INSUFFISANTE` avec `date_possible: null` |
| EV-I | Carte à l'écran | `dev-interface` | Carte unique (événement et décret) : titre, corps, options sans présélection, bandeaux par `prix`, mention de récit ; avance désactivée tant qu'une carte attend, refus `EVENEMENT_EN_ATTENTE` traité ; « jusqu'au prochain événement » arrêté ; panneau des marqueurs ; constructeur à cinq fichiers | Contrat d'A5 (types et maquette dès décembre) ; EV-M1 et EV-M3 pour l'intégration | 3 | types, maquette et composant sur une `VueJoueur` simulée : oui | Playwright (Chromium, Firefox, WebKit) : une carte s'affiche, aucune option n'est présélectionnée, l'avance est impossible avant le choix, le débit égale le bandeau ; test vitest des refus |

- **Chemin et marge.** EV-C, EV-S et EV-D en décembre. EV-M1 du 4 au 8 janvier, EV-M3 du 11 au 12 janvier, EV-I
  intégrée du 12 au 14 janvier, à partir d'un composant écrit sur la `VueJoueur` simulée. Il reste 2 jours ouvrés
  avant le 18 janvier. EV-M2, puis EV-M4 à EV-M7 (`systeme.md`, §15.1, avec +1 jour dans EV-M7 pour les décrets,
  point 1) ne sont pas sur le chemin critique du coupe-circuit.
- **Critère du coupe-circuit** (18 janvier) : EV-M1, EV-M3 et EV-I sont fusionnées dans `j1-budget-2028`. Une carte
  de l'ensemble de test, puis e1 dès que ses sources de contexte existent (J1-C1), s'affiche, bloque l'avance, se
  choisit, se paie au prix affiché, et se rejoue au bit près.
- **Total** : 13 jours-agent sur les tâches ci-dessus, dont 7 pour `dev-moteur`.

**Conséquences.**
- `designer-evenements` : EV-C ; `systeme.md` se lit avec ce point (champ `carte` de la commande, section 19,
  étape 12 bis, contexte différé, statu quo).
- `devops` : EV-S et les contrôles textuels des points 5 et 7.
- `data-engineer` : EV-D, et le tableau « Fichiers du jeu » de `DATA_CONTRACTS.md`.
- `dev-moteur` : EV-M1, EV-M2, EV-M3, puis EV-M4 à EV-M7 ; renommage de `Decrets` en `Cartes`.
- `dev-interface` : EV-I ; nouvel ordre des fichiers du constructeur.
- `qa` : une seule régénération des références J1-Q2, après l'intégration d'EV-D et d'EV-M1 ; banc « statu quo »
  sur 20 graines.
- `game-designer-systemes` : décrets au format des cartes (`categorie: decret`, `commande.decret`) dans
  `content/decrets/`.
- `neutralite` : relecture du champ `statu_quo` et de la liste des types de faits.
- `ux-designer` : `faits` pour la carte de fin ; maquette de la carte unique et du blocage de l'avance.
- `narrative-designer` : le corps des cartes reçoit tout le contexte (point 8).
- Tâche §17.6 : état de la ministre et de l'hypothèse en fin de section 15 (point 2) ; types de faits 4 et 5.
- `manager` : intégration commune d'EV-D et d'EV-M1 ; mise à jour de `systeme.md`, §15 et §16, par son auteur.

### A6 (2026-12-15) — Décisions avant C1-4 : contraintes entre paramètres tirés, champs d'étude, unités du CO2, sortie du multiplicateur de `P` (amende A4a, points 5, 6 et 14 ; A4b, points 20 et 23 ; complète D15)

**Contexte.** La revue économétrique J1-C1-R1 (`validation/diagnostics/C1-revue-econometre-2026-12-15.md`,
`validation/preenregistrement/C1-recalage-et-tirages.md`) demande quatre décisions avant le codage du cœur macro
(C1-4). La cinquième, la législation du paquet 2012 et le nombre de tranches du barème, est tranchée par
l'ADR 0005-A1, qui amende A4b, point 15. Auteur : architecte (tâche J1-C1-A1), consulté : manager.

#### 1. Contraintes entre paramètres tirés : champ générique (amende A4a, point 6 ; complète A4b, points 7 et 23)

*Le besoin.* TRA-001 (R1) impose `ε_bas ≥ ε_haut` (`travail.cout.elasticite_emploi_bas_salaires` et
`…_hauts_salaires`), par tirage conditionné avec rejet ; 1,7 % des paires sont rejetées sous les lois du registre.

*Décision : un champ générique, pas de code propre à la paire.*
- **Données.** `params/ecoles/contraintes.yaml` (schéma `schemas/contraintes.schema.json`), à côté de
  `correlations.yaml`, car les deux décrivent la loi jointe de `P`. Une entrée :
  `{id, a, relation, b, fiche, statut, sources, note}`, avec `relation: superieur_ou_egal` (`θ_a ≥ θ_b`), seule
  relation au J1. C'est un ordre entre paramètres, donc une contrainte convexe par coordonnée (A4b, point 7).
  Une autre relation demande un amendement. La note cite l'effet mesuré de la condition sur la moyenne des deux
  lois (comme le § 3 du protocole), pour la relecture de `neutralite`.
- **Contrôles de `make check`** (`devops`) : `id` uniques ; `a ≠ b` ; `a` et `b` dans `P` (nature `monde`,
  distribution non `fixe`) et de même unité ; les **centrales** respectent la contrainte (le repli ci-dessous en
  dépend) ; la probabilité d'acceptation de **toutes** les contraintes, sous les lois marginales du registre et
  `C = I`, est d'au moins 0,5, calculée par quadrature déterministe dans `tools/` ; la fiche existe et liste les
  deux paramètres.
- **Paquet** (`data-engineer`) : le constructeur `params` recopie le fichier dans `params.json`, sous la clé racine
  `contraintes_tirage`, liste de `{id, a, relation, b}` triée par `id`. `DATA_CONTRACTS.md` le décrit avec
  `correlations`.
- **Moteur** (`dev-moteur`, C1-4) : `Donnees` lit `contraintes_tirage` et refuse (`DonneesInvalides`, fichier
  `params.json`) une relation inconnue, un identifiant hors de `P` ou des centrales qui violent une contrainte. Les
  contraintes entrent dans la forme canonique hachée. `contexte_prevision` les copie : ce sont des données
  publiques du paquet, comme les lois marginales (A4b, point 3).

*Tirage.* Une seule fonction pure dans `f27-econ`, appelée par `api::reel` pour `θ*` et par `f27-conseil` pour les
membres ; elle reçoit le tirage de l'essai `k` en argument, pour que chaque côté garde sa clé.
- `respecte(θ, contraintes) -> bool` : toutes les contraintes tiennent.
- **Monde caché.** Essai 0 : le tirage actuel, `ε_j = N(Epsilon{id_j})`. S'il viole une contrainte, essais
  `k = 1 … 63` : `ε_j = N(EpsilonEssai{essai: k, parametre: id_j})` pour **tous** les `j` de `P`, puis
  `z* = L ε` et `θ*_j = F_j⁻¹(Φ(z*_j))`. Le premier essai qui respecte les contraintes est retenu. Flux `monde`,
  `tirage_indexe(graine, …)`.
- **Membres** (révision `r`, membre `m`). Essai 0 : le tirage actuel de l'hypercube latin (`Membres{r, id_j}`). S'il
  viole une contrainte, essais `k = 1 … 63` : `n_{m,j} = N(MembreEssai{revision: r, m, essai: k, parametre: id_j})`
  pour tous les `j`, puis `z_m = μ + L_Σ n_m`. Flux `ensemble`, `tirage_conseillers(cle, …)` (A4b, point 8). Un
  membre retiré n'est plus stratifié ; c'est sans effet notable (1,7 % des membres sous la loi a priori).
- **Clés nouvelles**, en fin de `Cle`, après `Evenement`, dans cet ordre : `EpsilonEssai { essai: u8, parametre:
  String }` (côté réel) ; `MembreEssai { revision: u32, m: u16, essai: u8, parametre: String }` (conseillers :
  `est_des_conseillers` vrai, flux `ensemble`). La disposition postcard des variantes existantes ne change pas.
- **Plafond et repli.** `ESSAIS_MAX_CONTRAINTES = 64` (essais 0 à 63), constante numérique de `f27-core`. Après
  64 échecs, le vecteur prend les **centrales** de tous les paramètres de `P` (le `z` correspondant vaut
  `Φ⁻¹(F_j(centrale_j))` si l'état range `z`). C'est valide, puisque `make check` impose des centrales qui
  respectent les contraintes. Probabilité : au plus `0,5⁶⁴ ≈ 5·10⁻²⁰` à la création et à la révision 0 (contrôle
  d'acceptation ≥ 0,5), et `0,017⁶⁴ < 10⁻¹¹⁰` pour TRA-001. Rien n'est consigné dans l'état : un champ pour un
  événement de cette probabilité ne se justifie pas. Le repli est couvert par un test.
- **Déterminisme.** Il n'y a pas de flux séquentiel à « consommer » : chaque essai a ses propres clés indexées. Le
  résultat ne dépend donc ni de l'hôte, ni de l'ordre des calculs, ni des membres voisins. Le nombre de rejets
  d'une graine ne décale aucune autre clé (chocs, autres membres, études). Pour une graine dont l'essai 0 passe
  (≈ 98,3 % avec TRA-001), `θ*` est identique au bit près au tirage sans contrainte.
- **Pourquoi le vecteur entier, et non la paire seule** (écart au texte du § 3 du protocole, « sous-flux propre à
  la paire ») :
  - le conditionnement est exact pour toute matrice `C` et pour une loi `Σ` dense. Après une étude ou
    l'apprentissage C2, `Σ` corrèle les deux élasticités aux paramètres qui partagent `chomage.taux`. Avec `L`
    triangulaire inférieure, retirer les deux seules composantes de la paire déplacerait de toute façon les
    identifiants suivants, et sans le bon poids (le rejet doit pondérer tout le vecteur) ;
  - avec `C = I`, la loi des autres paramètres est inchangée : la mesure d'`econometre` (1,7 % de rejets,
    moyennes 0,665 et 0,325) vaut telle quelle ;
  - l'intention du protocole (un rejet ne décale aucun autre tirage, et tout se reproduit) est tenue par les clés
    indexées. `econometre` inscrit dans `validation/decisions.yaml` que la règle de ce point remplace la phrase
    du § 3 sur le sous-flux, sans effet sur la loi.
- **Approximation déclarée** (à écrire dans JEU-001, « Domaine de validité », par son auteur) : la mise à jour
  gaussienne des conseillers, dans l'espace latent, ignore les contraintes ; seuls les tirages, du réel comme des
  membres, sont tronqués, par la même règle.

*Alternatives écartées.*
- **Code propre à la paire dans le moteur** : des identifiants de fiche dans le code ; aucun contrôle des centrales
  ni de l'acceptation ; aucune trace dans `params/` pour `neutralite` ; refonte dès la deuxième contrainte. Le gain
  serait d'environ une demi-journée.
- **Inversion conditionnelle** (tirer `ε_haut`, puis `ε_bas` tronquée au-dessus) : une seule uniforme par
  paramètre et pas de boucle, mais une autre loi jointe que celle du rejet (la loi d'`ε_haut` n'est pas
  repondérée), contraire au protocole gelé.

#### 2. Champs d'étude : forme confirmée (précise A4b, point 23)

| Champ | Forme | Où | Lu par le moteur |
| --- | --- | --- | --- |
| `question_etude` | Chaîne, motif `^[a-z][a-z0-9_]{2,63}$`. Une question est l'ensemble des paramètres qui portent le même identifiant, même s'ils viennent de plusieurs fiches ; la liste des questions est triée (ordre des octets) | Paramètres de `P` seulement | Oui (C1-4), forme canonique hachée |
| `exclusion_etude` (**nouveau**) | Chaîne d'au moins 20 caractères : la raison de l'exclusion, reprise dans le tableau de JEU-001. Exclut `question_etude` | Paramètres de `P` seulement | Non : sans question, un paramètre n'est pas étudiable |
| `localisation_c2` | Liste non vide, sans doublon, d'identifiants parmi les **six** variables d'A4b, point 13 : `pib.croissance_trimestrielle`, `chomage.taux`, `prix.inflation`, `apu.solde_part_pib`, `apu.dette_part_pib`, `taux.prime_de_risque`. L'ordre est libre : le moteur trie | Paramètres de `P` seulement | Oui (C1-4), forme canonique hachée |
| `indexation` (point 22, inchangé) | `prix`, `smic` ou `aucune` | Paramètres légaux seulement | Oui (C1-4) |

- `exclusion_etude` est la forme lisible par l'outil des « exclusions de JEU-001 » : sans elle, le contrôle devrait
  lire un tableau Markdown.
- `pib.croissance_annuelle` (ADR 0010-A1, point 4) est publiée mais **exclue** de `localisation_c2`. C'est une
  dérivée de la série trimestrielle : la citer avec elle compterait deux fois la même information dans la mise à
  jour C2. L'énumération du schéma ne s'étend que par amendement, dans le commit qui ajoute une variable à
  `VariablesPubliees`.
- Le schéma (`data-engineer`, J1-C1-3b) refuse les trois champs d'étude sur un paramètre `legal`, `jeu` ou de
  distribution `fixe`, et `indexation` hors des paramètres légaux (`if`/`then` de JSON Schema, ou contrôle de
  `tools/registres.py` avec un message clair).

*Contrôle d'A4b, point 23, et filtre du constructeur* (`data-engineer`). Un paramètre est « lu par un mécanisme
implémenté » s'il figure dans `parametres:` d'une fiche au statut `implementee` ou `validee-donnees`.
1. `make check` : tout paramètre de `P` lu par un mécanisme implémenté porte **exactement un** champ parmi
   `question_etude` et `exclusion_etude`. Les autres paramètres de `P` peuvent les porter à l'avance.
2. Le constructeur `params` ne recopie `question_etude` et `localisation_c2` dans `params.json` que pour les
   paramètres lus par un mécanisme implémenté. Il ne recopie jamais `exclusion_etude`. Une question sur un paramètre
   qu'aucun mécanisme implémenté ne lit serait une étude payée pour rien : le filtre l'empêche, même si le registre
   est rempli d'avance. `make data-check` vérifie ce filtre.

*Pour que C1-4 ne casse pas* : `econometre` inscrit les champs des 18 paramètres (tableaux de MAC-001, TRA-001 et
FIN-001) dès que le schéma les accepte, **avant** le passage des fiches à `implementee`. Tant qu'aucune n'est
implémentée, `params.json` ne change pas.

#### 3. Unités du CO2 (précise A4b, point 20 ; complète le tableau d'A4a, point 14)

| Unité du registre | Type (`f27_core::unites`) | Dimension | Pas légal (A1) | Opérations permises |
| --- | --- | --- | --- | --- |
| `tonnes_co2` | `TonnesCo2` (`f64` fini) | Masse de dioxyde de carbone (pas d'équivalent CO2) émise par la combustion d'énergies fossiles. C'est un flux, sur la période du champ qui la porte : le trimestre dans `trimestre` et dans `macro.json` | Aucun (pas de valeur légale) | `±` entre eux ; `× Ratio → TonnesCo2` ; `× EurosParTonneCo2 → Euros` |
| `euros_par_tonne_co2` | `EurosParTonneCo2` (`f64` fini) | Euros courants par tonne de CO2 | 0,01 €/t (`quantum` 100) ; valeur légale ≥ 0, même contrôle à la hausse et à la baisse | `±` entre eux ; `× Ratio → EurosParTonneCo2` (moyenne des trois mois, indexation) ; comparaison |

- Une seule opération croisée : `impl Mul<EurosParTonneCo2> for TonnesCo2 { type Output = Euros; }`. Ni l'ordre
  inverse, ni aucune division.
- Ordre d'ajout, en fin, dans l'énumération du schéma, dans `Unite` et dans `Valeur` : `tonnes_co2`, puis
  `euros_par_tonne_co2`. Les indices postcard des variantes existantes de `Valeur`, rangées dans `legislation`, ne
  changent pas.
- `fiscal.energie.carbone.taux` : unité `euros_par_tonne_co2`, `nature: legal`, `indexation: aucune`
  (`eco-fiscalite`). Les émissions de `macro.json` sont en `tonnes_co2` par trimestre, déclarées dans `unites`
  (`data-engineer`).
- **Calendrier.** L'énumération du schéma peut arriver avant C1-4, sans effet. En revanche, le paramètre décommenté,
  les variantes de `Unite` et `Valeur`, et la reconstruction de `params.json` arrivent **ensemble dans la PR de
  C1-4**. Le moteur actuel refuse une unité inconnue au chargement : le décommenter plus tôt ferait échouer
  `make test`. Et un paramètre légal de plus change `legislation`, donc les références.

#### 4. `macro.multiplicateur.depense.an1` sort de `P` à la PR de C1-4 (amende A4a, point 6)

Avis favorable à la proposition d'`econometre`.
- Le multiplicateur est une **sortie** du cœur stock-flux, pas une entrée : aucune équation ne le lira jamais. La
  règle d'A4a, point 6 (« même ceux qu'aucun mécanisme n'utilise encore ») vise les entrées des fiches futures
  (logement, mobilité, opinion…), qui restent dans `P`. Garder une sortie dans `P` offrirait une étude et un
  apprentissage C2 sans effet, et laisserait croire à une double définition.
- Les tirages sont indexés par identifiant (A4a, point 5) : retirer le paramètre ne décale aucun autre tirage. Il
  change en revanche la dimension de `P`, donc `Σ`, les membres rangés dans l'état et les empreintes. D'où le
  retrait dans la PR de C1-4, qui régénère déjà les références.
- Exécution : `econometre` retire l'entrée du registre ; `make i18n` régénère le catalogue `fr` et
  `web/src/i18n/cles.gen.ts` ; la clé `en` est retirée dans le même commit. La fourchette et sa source restent dans
  le témoin `multiplicateur_depense_an1` de MULT-VARIANTES. `P` passe de 37 à 36 paramètres.

#### 5. Références de déterminisme

| Changement | Quand | Effet |
| --- | --- | --- |
| Schémas (champs d'étude, `serie` de l'ADR 0005-A1, unités, `contraintes.schema.json`), `contraintes.yaml` et sa copie dans `params.json`, champs d'étude au registre | Avant C1-4 | **Aucun.** `params.json` ne change pas (filtre du point 2), ou ne gagne qu'une clé racine que le moteur actuel ignore et ne hache pas. `empreinte_donnees`, `partie_j0.json`, `banc_j0.json` et les sauvegardes de référence passent sans régénération ; sinon, c'est un défaut (A3-2) |
| Lecture de `contraintes_tirage`, de `question_etude`, de `localisation_c2` et d'`indexation` ; multiplicateur retiré ; carbone décommenté ; nouvelles variantes de `Unite`, `Valeur` et `Cle` | PR de C1-4 | Comprises dans **l'unique** régénération déjà prévue par C1-4 (`version_format` « `main` + 1 ») |
| Vecteurs de test d'`alea` | PR de C1-4 | Ceux des variantes existantes sont inchangés. On ajoute ceux d'`EpsilonEssai` et de `MembreEssai` |
| `θ*` d'une graine | PR de C1-4 | Inchangé si l'essai 0 passe (≈ 98,3 %) ; changé sinon |

Coordination (manager) : `qa` régénère J1-Q2 une fois, après EV-D et EV-M1 (A5, point 12). Si C1-4 fusionne après,
il faut une seconde régénération. Mieux vaut une seule régénération, après la dernière des deux fusions.

#### 6. Tests imposés (C1-4, `dev-moteur`, sauf mention)

| Test | Critère |
| --- | --- |
| Vecteurs des clés | Postcard et premiers tirages figés pour `EpsilonEssai` et `MembreEssai` ; vecteurs existants inchangés |
| Contraintes tenues | Sur 1 000 graines, 30 membres et 3 révisions : aucun `θ*` ni aucun membre ne viole une contrainte |
| Essai 0 neutre | Pour une graine dont l'essai 0 passe, `θ*` est identique au bit près à celui d'un paquet sans contraintes (accès de test) |
| Taux de rejet | Sur la fonction pure, 100 000 tirages du monde caché avec TRA-001 : rejets dans [1,5 % ; 1,9 %] |
| Repli | Fonction interne paramétrée par le plafond (sous `cfg(test)`) : plafond 1 et contrainte violée à l'essai 0 donnent les centrales |
| Chargement | Relation inconnue, identifiant hors de `P`, centrales qui violent : `DONNEES_INVALIDES` sur `params.json` |
| Aveuglement | Tests d'A4b, point 25, inchangés : les membres ne dépendent ni de `θ*` ni du nombre de rejets du réel |
| Unités | `TonnesCo2 × EurosParTonneCo2 → Euros` ; `EurosParTonneCo2 × TonnesCo2`, `Euros + TonnesCo2`, `TonnesCo2 / …` ne compilent pas (test `compile_fail`) ; pas de 0,01 €/t ; valeur négative refusée dans les deux sens |
| Champs d'étude (`data-engineer`) | Schéma : champs refusés hors de `P` ; contrôle 1 du point 2 sur fixtures ; filtre du constructeur (un paramètre non lu par un mécanisme implémenté n'a pas de `question_etude` dans `params.json`) |
| Contraintes (`devops`) | Fixtures : centrales qui violent, acceptation < 0,5, paramètre hors de `P`, unités différentes : refusés |

#### 7. Conséquences

- `devops` : `schemas/contraintes.schema.json` et contrôles du point 1 ; unités du point 3 dans
  `parametre.schema.json`. Pour éviter un conflit sur ce fichier avec J1-C1-3b, le manager peut confier ces deux
  lignes à `data-engineer` dans la même tâche.
- `data-engineer` (J1-C1-3b) : champs du point 2 au schéma (`question_etude`, `exclusion_etude`,
  `localisation_c2`, `indexation`), contrôle 1 et filtre 2 du point 2 ; copie de `contraintes_tirage` dans
  `params.json` ; `DATA_CONTRACTS.md` (`contraintes_tirage`, champs d'étude, unités et émissions de `macro.json`).
- `econometre` : l'entrée de TRA-001 dans `params/ecoles/contraintes.yaml` (R1) ; la ligne de
  `validation/decisions.yaml` (point 1) ; les champs d'étude des 18 paramètres (point 2) ; le retrait du
  multiplicateur dans la PR de C1-4 (point 4).
- `eco-fiscalite` : `fiscal.energie.carbone.taux` prêt à décommenter (unité, `indexation`), décommenté dans la PR
  de C1-4.
- `dev-moteur` (C1-4) : points 1, 2 et 3 dans le moteur, tests du point 6.
- Auteur de JEU-001 : l'approximation du point 1 dans « Domaine de validité », et la colonne « Exclusion
  éventuelle » alignée sur `exclusion_etude`.
- `neutralite` : relit chaque entrée de `contraintes.yaml`, comme les corrélations.

### A7 (2026-12-15) — Données publiées pour la clarté de l'objectif, les retours par décision et la révélation ; prévisions préparées pendant le lancement (amende A4a, points 4, 9, 10 et 13 ; amende l'ADR 0010-A1, point 5)

**Contexte.** `game-designer-experience` (J1-GX1, `docs/experience/clarte-objectif.md` §4,
`retours-par-decision.md` §3, `cinq-premieres-minutes.md`, `frictions.md` n° 7, commits 4bc3852 à 710c2ff) demande
des données que l'interface ne doit pas calculer. Règle de D6 et de la règle G1 de J1-GX1 : **l'interface ne
calcule rien**. Elle ne fait ni soustraction, ni écart, ni rang, ni date. Elle choisit seulement quoi afficher parmi
ce que le moteur rend. Auteur : architecte (tâche J1-C1-A1, point relayé par le manager).

Les six besoins entrent tous au J1 : chacun sert un retour classé P1 par J1-GX1. Aucun ne lit le monde caché avant
`Terminer`. Le point 2 est le seul qui ajoute des champs à l'état.

#### 1. Variation « depuis le lancement » : une seule définition, dans les publications

- `VueJoueur.publications` reçoit en fin `"depuis_lancement"` : un élément par variable publiée (tableau d'A4b,
  point 13, plus `pib.croissance_annuelle`), dans l'ordre de `VariablesPubliees` :
  `{"id", "unite", "reference": {"valeur", "trimestre"}, "derniere": {"valeur", "trimestre", "mois_publication"} | null, "variation": … | null}`.
- `reference` : la dernière valeur publiée à l'indice 0, prise dans `historique_initial`, qui n'est jamais révisée.
  C'est la définition de l'annexe des ressources, §5.2, et celle d'ADR 0010-A1, point 4 (`trimestre_depart`).
- `derniere` : la dernière valeur publiée, dans sa version en vigueur (`y⁽²⁾` si elle existe, sinon `y⁽¹⁾`), qui est
  la règle d'ADR 0010-A1, point 4. `null` tant qu'aucun trimestre n'a été publié après le départ.
- `variation` = `derniere.valeur − reference.valeur`, dans l'unité de la variable (une `part` donne une différence
  de parts ; l'écran l'affiche en points). Ce sont les mêmes équations à la hausse et à la baisse.
- La bande « 4 chiffres » du tableau de bord **et** la carte de fin du joueur lisent les éléments de `BILAN_V1` dans
  ce bloc. L'hôte choisit les identifiants ; il ne recalcule rien. Le format du bilan annoncé (ADR 0010-A1,
  `<bilan>`) ne change pas : il porte des valeurs, pas de variations. Un bilan reçu par lien s'affiche sans
  variation.
- Tâche : **C1-4** (`dev-moteur`), avec `VariablesPubliees` et `pib.croissance_annuelle`.

#### 2. Bande prévue de chaque publication et position du publié (amende A4a, point 3 : champ en fin de la section 11)

- À la publication d'une variable pour le trimestre `t` (étape 6 du pas), le moteur range, en fin de la section 11,
  la bande que les conseillers prévoyaient pour `t`. Elle est calculée sur les projections par membre de la section
  12, qui servent déjà à C2 (A4b, point 14), avec les quantiles `q_b` et `q_h` de JEU-001 :
  `ecarts: Vec<(IdVariable, TrimestreCivil, BandePrevue { mediane, bas, haut })>`. Un trimestre révisé garde la
  bande de sa première publication.
- `VueJoueur.publications.publiees` : chaque élément reçoit en fin `"prevu": {"mediane", "bas", "haut"} | null`
  (`null` pour un trimestre sans projection, par exemple au départ) et `"position"`, qui vaut `"dans"`,
  `"au_dessus"` ou `"au_dessous"` (bornes incluses dans `"dans"`). C'est ce que lit le retour A6 de J1-GX1
  (« dans la bande prévue », « hors de la bande prévue, au-dessus »).
- Lecture publique : projections des conseillers et valeurs publiées. Le test d'aveuglement d'A4a la couvre.
- C'est un changement de disposition de la section 11 : il entre dans la version « `main` + 1 » de la branche
  (point 15 d'A4a). Tâche : **C1-4** (`dev-moteur`).

#### 3. Objectifs : seuil, référence, dernière valeur, variation, état « repassé », projection (amende ADR 0010-A1, point 5)

- Chaque objectif se définit en données (tâche de la section 21) par `indicateur` (un identifiant de
  `VariablesPubliees`), `sens` (`hausse` ou `baisse`), `mesure` (`difference` ou `pourcentage`, ce dernier pour le
  revenu médian réel) et `seuil` (`jeu.objectifs.<id>.seuil`). Le moteur refuse au chargement
  (`DonneesInvalides`) un objectif dont l'indicateur n'est pas publié. Un objectif sur un indicateur que le moteur
  ne publie pas encore (pauvreté, inégalités…) n'existe donc pas dans la démo tant que l'indicateur n'est pas
  ajouté à `VariablesPubliees`, par amendement.
- `VueJoueur.objectifs` : chaque élément garde `id`, `atteint` et `mois_atteint`, et reçoit **en fin** :
  `"indicateur"`, `"sens"`, `"seuil"`, `"reference"` et `"derniere"` (repris du bloc du point 1 de l'indicateur),
  `"variation"` (selon `mesure` : la différence du point 1, ou `derniere / reference − 1` en volume ; `null` sans
  publication), `"atteint_a_ce_jour"` (booléen : la variation franchit le seuil dans le sens de l'objectif, bornes
  incluses) et `"mois_repasse"` (le mois de la dernière publication où l'objectif, déjà atteint, a cessé de
  l'être ; `null` sinon). L'annexe des ressources, §5.4, demande l'état « atteint en ⟨mois⟩, repassé sous le seuil
  en ⟨mois⟩ ». Ces champs se calculent sur les publications : **aucun champ d'état nouveau**, la section 21 est
  inchangée.
- **Projection au mois de mesure** (indice `indice_fin`) : elle vit dans la prévision, pas dans `VueJoueur`, qui
  reste une fonction de l'état seul. `Prevision` reçoit en fin `"objectifs": [{"id", "indice": 36,
  "variation": {"mediane", "bas", "haut"}}] | null`. C'est la variation de l'objectif calculée **membre par membre**
  sur les niveaux de la référence (A4b, point 24), puis ses quantiles. Elle n'est remplie que pour un lot de nature
  `Base`, sinon `null` : le jeu ne montre jamais l'effet d'un brouillon sur le cap (règle de J1-GX1 : aucun levier
  désigné). L'écran lit `previsionEnCache(base, Ans3).objectifs`.
- Tâche : la **tâche de la section 21** (`dev-moteur`, phase D, nommée par le manager), après C1-4.

#### 4. Mouvement des ressources du mois, par poste (amende A4a, point 3 : champ en fin de la section 14)

- Le pas range, en fin de la section 14, le mouvement du dernier mois simulé : `mouvements: Vec<Mouvement>` avec
  `Mouvement { ressource, poste, montant: i64, reference: Option<u32> }`. Il est remplacé à chaque pas.
- `poste` est une liste fermée, ajouts en fin : `gain_mensuel`, `objectif_atteint`, `commande` (`reference` = rang
  de la commande au journal), `carte` (`reference` = rang au journal), `ralliement`, `occupation_capacite`,
  `liberation_capacite`, `places`, `ajustement_plafond`.
- Ordre fixe : ressources dans l'ordre de `VueJoueur.ressources`, puis postes dans l'ordre de la liste, puis
  `reference` croissante.
- **Invariant**, vérifié à chaque pas : pour chaque ressource, la somme des montants égale `ressources(k) −
  ressources(k−1)`. Une violation donne `InvariantComptable`, comme pour I1 à I7.
- `VueJoueur.mouvements` : `{"mois": k, "postes": [{"ressource", "poste", "montant", "reference"}]}`. La ligne de
  fin de mois et l'étiquette « −⟨prix⟩ » d'A4 se lisent ici, ou dans le `Prix` rendu par `appliquer`.
- Tâche : `dev-moteur`, avec la tâche de la section 21 (qui verse le gain d'objectif). Si les prix des cartes
  (EV-M3) arrivent avant, le poste `carte` est rempli par EV-M3.

#### 5. Date à laquelle une ressource manquante redevient suffisante (amende A4a, point 10)

- `Prix` reçoit en fin `"insuffisance": null | {"ressource", "requis", "disponible", "date_possible"}`, avec la
  forme et la règle des champs du `Refus` `RESSOURCE_INSUFFISANTE`. Le bandeau « il manque ⟨n⟩ ; possible à partir
  de ⟨mois⟩ » se lit sans commande refusée.
- `date_possible` : le premier indice de mois où la ressource atteindrait `requis` si le joueur ne fait plus rien,
  en ne comptant que les **entrées certaines**, c'est-à-dire déjà fixées par l'état et les paramètres : gain
  mensuel de base, libérations de capacité datées, places des sessions du calendrier. Les entrées qui dépendent du
  futur (popularité, objectifs) ne sont pas comptées. `null` si cette date dépasse `indice_fin`. Pure fonction de
  l'état public, même règle dans tous les sens. Les options de carte gardent `date_possible: null` (A5, point 4).
- Tâche : `dev-moteur`, tâche des prix (EV-M3, ou la suivante si EV-M3 est livrée).

#### 6. Révélation : prévision la plus éloignée et paramètre qui a le plus pesé (amende A4a, point 13)

- `revelation.erreurs_de_prevision` (vide en B3a) : tous les enregistrements `ecarts` du point 2 de la partie,
  avec `{"variable", "trimestre", "publie", "mediane", "bas", "haut", "ecart_normalise"}`, où
  `ecart_normalise = (publie − mediane) / (haut − bas)`. Ils sont triés par `|ecart_normalise|` décroissant ; en cas
  d'égalité, dans l'ordre de `VariablesPubliees`, puis par trimestre. Le premier est « la prévision la plus
  éloignée ». `"canal"` vaut `null` au J1 : la décomposition n'a que deux couches (A4b, point 11).
- `revelation.parametres_determinants` (nouveau, en fin) : les trois premiers paramètres pour l'écart le plus
  éloigné, `[{"id", "score", "theta", "mediane_conseillers", "quart"}]`.
  - Candidats : les paramètres de `P` lus par un mécanisme implémenté (même ensemble qu'en A6, point 2).
  - Pour chaque candidat `j`, le moteur **rejoue l'économie réelle seule** (`trimestre`, de `etat_depart` au
    trimestre de l'écart). Il garde la législation de `historique`, les chocs réels et les entrées d'instabilité
    réellement reçues, et remplace `θ*_j` par la médiane des conseillers `F_j⁻¹(Φ(μ_j))`. Pour cela,
    `economie.trimestres` range en fin les trois valeurs d'instabilité reçues par trimestre (section 10, privée).
  - `score_j = |y*(θ*) − y*(θ* avec j remplacé)| / (haut − bas)`, sur la variable et le trimestre de l'écart.
  - Tri par score décroissant, puis par identifiant. `quart` vaut `"bas"`, `"milieu_bas"`, `"milieu_haut"` ou
    `"haut"`, d'après `quantile_dans_loi_des_conseillers`. C'est le « quart haut de la fourchette » et le crochet
    de rejeu ; la valeur de `quart` est la même pour les deux sens.
  - Coût : 18 candidats × au plus 4 trimestres réels, soit moins de 0,5 s en WASM, une seule fois après `Terminer`.
- Lecture réservée, après `Terminer` seulement (`PARTIE_EN_COURS` sinon), servie par `api::reel` : la porte d'A4a,
  point 13, est inchangée. Le choix ne dépend d'aucun sens : valeurs absolues, ex aequo départagés par identifiant.
  `neutralite` relit le fragment du crochet.
- Tâche : `dev-moteur`, après C1-4 (lot de la révélation, phase D).

#### 7. Prévisions préparées pendant le lancement et paire de juillet (amende A4a, point 9 ; avis demandé avec `dev-perf`)

*Clé du cache.* La clé devient `(empreinte_contexte, empreinte_lot, horizon)` au lieu de
`(empreinte d'état, …)`. Les résultats par membre portent déjà `empreinte_contexte`, et une commande qui ne
touche aucune section copiée dans le contexte ne doit pas périmer les prévisions. C'est le cas des choix du
lancement : la section 21 n'est pas copiée (A4a, point 4). L'empreinte du contexte est calculée une fois par état
et gardée avec le cache. Le cache reste vidé à chaque `avancer_mois` et à chaque `charger`. Test : la commande de
lancement laisse `empreinte_contexte` inchangée, et une prévision faite avant elle reste servie après.

*Les quatre lots.* L'interface ne construit pas de lot. Le contenu de `content/textes_prepares/juillet_2027.yaml`
entre dans le paquet sous la clé racine `textes_prepares` de `params.json` (constructeur : `data-engineer` ;
schéma : à écrire quand l'enveloppe `E` et les paramètres sont fixés par TRA-001 et MAC-001). Chaque texte porte
son `parametre` et un écart `delta` dans l'unité du paramètre, sourcé pour que l'effet mécanique au départ égale
`E`. Le moteur forme les lots `en vigueur ± delta`, ramenés au pas (A1), et les expose dans
`VueJoueur.textes_prepares` dans l'ordre d'affichage (règle de parité). `previsions_a_preparer` les liste aux
indices 0 et 1, juste après la base `Ans3` et avant la base `Ans10`.

*Avis sur le budget de temps* (estimation de l'architecte, à mesurer par `dev-perf` dans J1-DIF-PERF) :
- coût : base `Ans3` (30 simulations de membre) plus quatre variantes (30 chacune, la référence étant reprise),
  soit 150 simulations d'environ 47 ms (1,4 s pour 30, A4b, point 18), donc environ 7 s sur un Worker ;
- avec `K = 2`, environ 4 s ; sur le téléphone bas de gamme simulé, compté trois à quatre fois plus lent, 12 à
  16 s ; plus 1 à 2 s pour démarrer les Workers et diffuser le contexte ;
- c'est **tenable** dans les quelque 90 s des écrans de lancement, avec une marge de plus de 4 fois. La base
  `Ans10` (environ 3,3 fois le coût d'`Ans3`) vient après, sans bloquer.

Conditions :
1. la `Partie` est créée dès le premier écran de lancement (la graine est connue), et l'hôte lance aussitôt
   `previsions_a_preparer` ;
2. la clé de cache ci-dessus ;
3. au passage en juillet, le contexte change, donc les cinq prévisions sont refaites pendant l'avance et la pause
   « Session extraordinaire ». C'est le même coût, déjà prévu par le design (la prévision de juin reste visible en
   gris) ;
4. `dev-perf` mesure sur la machine et les téléphones de référence le temps jusqu'à la cinquième prévision. Si le
   95e centile du bas de gamme dépasse 60 s, on prépare seulement la base et les deux sens du texte affiché en
   premier, puis les deux autres. Jamais de réduction de `M`.

#### 8. Récapitulatif

| Besoin | Forme | Tâche | Champ d'état |
| --- | --- | --- | --- |
| Variation des chiffres de `BILAN_V1` | `publications.depuis_lancement` (point 1) | C1-4 | Non |
| Bande prévue et position du publié | `publications.publiees[].prevu`, `position` ; section 11 `ecarts` (point 2) | C1-4 | Oui, section 11 |
| Objectifs enrichis | `VueJoueur.objectifs` (point 3) | Section 21 | Non |
| Projection des objectifs à l'indice 36 | `Prevision.objectifs`, lot `Base` (point 3) | Section 21 | Non |
| Mouvement des ressources | `VueJoueur.mouvements` ; section 14 `mouvements` (point 4) | Section 21 (ou EV-M3) | Oui, section 14 |
| Date de ressource suffisante | `Prix.insuffisance` (point 5) | Tâche des prix | Non |
| Révélation | `erreurs_de_prevision`, `parametres_determinants` ; section 10, instabilité reçue (point 6) | Révélation (phase D) | Oui, section 10 |
| Lots de juillet préparés | clé de cache, `textes_prepares`, `previsions_a_preparer` (point 7) | C1-4 (cache, lots) ; `data-engineer` (paquet) | Non |

*Références de déterminisme* : les champs des sections 10, 11 et 14 entrent dans la version « `main` + 1 » et dans
l'unique régénération de C1-4 (A6, point 5) s'ils sont livrés avec C1-4. Livrés plus tard (section 21,
révélation), ils exigent une régénération de plus, groupée par le manager avec celle de J1-Q2 si possible. Les
autres champs sont des sorties : ils ne sont pas hachés et ne touchent aucune référence.

*Conséquences.*
- `dev-moteur` : les points 1, 2 et 7 dans C1-4 ; les points 3 et 4 dans la tâche de la section 21 ; le point 5
  dans la tâche des prix ; le point 6 dans le lot de la révélation. Il met à jour les formes de
  `DATA_CONTRACTS.md` à chaque livraison.
- `data-engineer` : `textes_prepares` dans `params.json` ; schéma avec `game-designer-systemes` dès que `delta`
  et les paramètres sont fixés.
- `dev-interface` et `dev-ux` : lisent ces champs, n'en recalculent aucun ; ils lancent `previsions_a_preparer` dès
  le premier écran de lancement.
- `dev-perf` : la mesure du point 7 dans J1-DIF-PERF.
- `game-designer-systemes` avec `eco-macro` et `eco-travail` : `delta` de chaque texte de la paire, sourcé.
- `narrative-designer` : les libellés de `position`, de `quart` et de `mois_repasse`, sans adjectif de jugement.
- `neutralite` : relit les points 3, 5 et 6 (même règle dans tous les sens, aucun levier désigné).

### A8 (2026-12-15) — Revue technique de MAC-001 et de TRA-001 : contrats de codage de C1-4 ; fait public daté n° 10 (amende A4b, points 11, 12, 15 et 25 ; A5, point 8 ; complète A6)

**Contexte.** Revue de l'architecte exigée par le circuit de `docs/equipe.md` et par le critère de C1-1 (A4b, partie 3)
avant le passage de `MAC-001` et de `TRA-001` en `validee` (tâche J1-C1-A2, fiches au commit 075462d ; revue
d'`econometre`, `validation/diagnostics/C1-revue-econometre-2026-12-15.md`, § 11). Chaque équation a été confrontée à
la signature de `trimestre` (A4b, point 11), aux champs de `data/jeu/macro.json` et au moteur actuel, qui n'a pas
encore de module `f27_econ::coeur`. Les équations de comportement des deux fiches tiennent : forme fermée ou
récurrence, aucun point fixe, aucune branche selon le signe d'une mesure, fonctions de `f27_core::math` seulement.
Ce qui manque relève du contrat : où vivent les grandeurs, quels retards l'état garde, comment le départ boucle,
quelles unités se croisent. Cet amendement le fixe ; **il prime sur le texte des fiches en cas d'écart**, et
`eco-macro` aligne les fiches (point 13). Auteur : architecte ; consulté : manager. Le point 12 répond aussi au
besoin B18 de `designer-evenements` (`docs/evenements/systeme.md`, § 13).

#### 1. La productivité tendancielle sort d'`EtatMacro` (amende A4b, point 12)

*Constat.* `A_t` (MAC-001, section 0) porte la tendance `g_A` du monde, tiré dans `P`, et le cumul des chocs
`ε^prod`. Ni l'Insee ni aucun autre organisme ne la publie. Elle ne se déduit pas non plus du PIB et de l'emploi
publiés sans connaître `λ_N`, `a_N`, `g_A` et `c^TRA`, donc `θ`. La liste indicative d'A4b, point 12, qui la
classait parmi les grandeurs observables, est corrigée. Recalée sur la valeur réelle, elle donnerait aux
conseillers la tendance et les chocs réels de productivité. Ce serait une fuite du monde caché que la condition
d'A4a, point 4, interdit.

*Décision.*
- `EtatMacro` ne contient pas `A`. Le niveau `ln A_t` est une **trajectoire propre à chaque monde**, fonction pure
  de `θ`, des clés de chocs et de `t` :
  `ln A_t = ln A_{t0} + Σ_{s = t0+1 … t} (g_A / 4 + σ_prod · N(clé_s))`, avec `ln A_{t0} = 0` (normalisation,
  `etat_depart.productivite_tendancielle` = 1, contrôlé au chargement).
  - Réel : `clé_s = Choc{s, "macro.productivite"}`. La valeur courante est rangée dans la section 10 `economie`,
    privée, jamais copiée dans `contexte_prevision`.
  - Membre `m` : `clé_s = ChocMembre{m, s, "macro.productivite"}`. `prevoir_membre` reconstruit `ln A` de `t0` au
    trimestre de recalage, puis le prolonge. Le coût est d'au plus 52 tirages par membre, négligeable.
- Le recalage (étape 7) remplace l'`EtatMacro` du membre par l'état réel publié ; il ne touche pas à sa trajectoire
  de productivité. L'écart de production d'un membre se calcule donc avec la production publiée et sa propre
  productivité, ce que fait un prévisionniste qui ne connaît pas la tendance.
- Une grandeur qui dépend de `θ` ou d'un choc non publié n'entre jamais dans `EtatMacro`. C'est le cas de `A`, `e_t`,
  `N*`, `W*`, `c^TRA`, et de `C*` s'il dépendait un jour d'un paramètre tiré. Chaque monde la recalcule depuis
  `EtatMacro` et son propre `θ`.
- Test (aveuglement, A4b, point 25) : remplacer `θ*` et les chocs réels laisse `contexte_prevision` identique au bit
  près, y compris après une publication. La trajectoire du membre ne dépend que de `(cle_conseillers, m)` et de
  `θ_m`.

#### 2. Retards gardés dans `EtatMacro` et liste figée d'`etat_depart` (complète A4b, points 12 et 15)

*Règle.* Pour toute variable que les équations lisent avec un retard `k`, `EtatMacro` garde les valeurs `t−1` à
`t−k`. Chacune est une grandeur publiée ou se déduit de grandeurs publiées, de la législation publique et de
paramètres `fixe`. Relevé sur les fiches actuelles, à compléter par `dev-moteur` en codant :

| Champ ajouté ou allongé | Retards | Lu par |
| --- | --- | --- |
| `salaire_moyen` | `t−1`, `t−2` | `W*_{t−1}` (MAC-001, 2) ; `z_{k,t−1}` de `N*_{t−1}` (TRA-001, 3) |
| `chomage_taux` | `t−1`, `t−2` | `W*_{t−1}` lit `U_{t−2}` |
| `emploi_public` | `t−1`, `t−2` | `Y^m_{t−2}`, pour `e_{t−2}` et `Δ ln Y^m_{t−1}` |
| `population_active` | `t−1`, `t−2` | `Y^{m*}_{t−2}` |
| `achats_publics_volume`, `investissement_public_volume` | `t−1` | `D^M_{t−1}` (MAC-001, 6) |
| `revenu_disponible_pondere` (`Σ_s θ_s YD_{s,t−1}`, en `Euros`) | `t−1` | `C*_{t−1}` (MAC-001, 4) ; `θ_s` ne dépend que de paramètres `fixe` et de données |
| `log_taux_employeur_tranches` (`ℓ_{k,t−1}`, `K` valeurs) | `t−1` | `c^TRA_{t−1}` ; fonction de la législation publique seule |
| `excedent_brut_exploitation` | `t−1` | `AUT_t` (point 4) |

- `pib_volume`, `pib_valeur`, `prix_hors_taxes` et `prix_consommation` (`t−1` à `t−4`) suffisent déjà.
- **Liste figée.** Le moteur refuse un champ inconnu de `macro.json` (`DATA_CONTRACTS.md`, `etat_depart`). La liste des
  champs d'`etat_depart` est donc figée **dans la PR de C1-4**, par `dev-moteur` avec `data-engineer`, sur ce tableau.
  `productivite_tendancielle` reste dans `etat_depart` comme normalisation (valeur 1), sans entrer dans `EtatMacro`.
- Les valeurs de `t0 − 1` sont fournies par `data-engineer` quand elles sont publiées (chômage, emploi, salaire par
  tête, population active : comptes trimestriels et enquête Emploi). Sinon, elles suivent la règle du point 3.
- **Périodes.** `etat_depart.depenses` et `recettes_observees` sont **annuels** (« le moteur divise par 4 »,
  `macro.json.finances_publiques.unite`), alors que les autres flux sont trimestriels. Chaque champ de flux de
  `macro.json` déclare sa période dans `unites`. Le moteur convertit **une fois, au chargement** (`Donnees`), jamais
  dans `trimestre` : il n'y a pas d'autre facteur 4 dans le pas.

#### 3. Constantes de départ, termes indicés 0 et retards initiaux

*Constat.* Les fiches écrivent des termes de référence (`CSU_0`, `[ln W_0 − ln P^ht_0 − ln A_0]`, `U_0`, `ℓ_{k,0}`,
`P^c_0/P^ht_0`) et des constantes `κ_·` « calculées pour que le trimestre de base soit reproduit ». Lus littéralement,
avec les retards des équations (par exemple `W_{t−1}` contre `A_t`), ils laissent un écart constant sur le sentier.
Par exemple, `z_{k,t}` de TRA-001 vaut `−g_A/4` à législation constante, et « `Δ^ref_t` nul par construction » est
faux. Les propriétés « sentier exact » et « `c^TRA = 0` sans réforme » échoueraient alors à 1e-9.

*Décision : une seule règle, pour toutes les fiches du cœur.*
1. **Terme indicé 0.** C'est la **même expression**, avec les mêmes retards, évaluée au trimestre `t0`. Par exemple :
   `ln CSU_0 = ln W_{t0−1} + ln(1 + τ^emp_{t0}) − ln A_{t0}` ; le crochet de référence de `z` vaut
   `ln W_{t0−1} − ln P^ht_{t0−1} − ln A_{t0}` ; `U_0 = U_{t0−1}` dans `W*`. Avec cette règle, `Δ^ref_t ≡ 0` :
   le terme disparaît de TRA-001.
2. **Constantes `κ_·`.** Elles sont fixées par la **condition de niveau** au départ : la cible égale la valeur
   observée, `ln X_{t0} = ln X*_{t0}`, pour `C`, `N`, `W`, `I^f`, `X` et `M`. Avec des indices de prix égaux à 1 en
   `t0` et la règle 1, aucune `κ` ne dépend de `θ`. Elles se calculent donc une fois, dans `Donnees`, et sont les
   mêmes pour le réel et pour tous les membres. Test : deux mondes cachés différents donnent des `κ` identiques au
   bit près.
3. **Retards initiaux non publiés.** `X_{t0−k} = X_{t0} · exp(−k · g_X)`, où `g_X` est la croissance de `X` sur le
   sentier de référence **aux valeurs centrales** (`π^e`, `g_A` centrale, `g_PA` observé). Ce sont des données
   identiques pour tous les mondes et toutes les voies. `e_{t0−1} = e_{t0} = 0` prolonge l'hypothèse d'écart nul de
   MAC-001 (section 0). Statut `hypothese_de_jeu`, à déclarer par `eco-macro` dans « Limites ».
4. **Tests correspondants** (remplacent « Départ reproduit » de MAC-001, que les données ne permettent pas : il
   n'existe pas d'`EtatMacro` complet en `t0 − 1`) :
   - *Calage du départ* : en `t0`, chaque cible égale la valeur observée à 1e-12 près, et `I2` à `I7` tiennent sur
     `etat_depart`.
   - *Sentier exact* : sur un **paquet de fixture** dont tous les retards sont sur le sentier du monde central,
     60 trimestres sans choc ni réforme reproduisent `Y_t = Y_{t0}(1 + g*)^{t−t0}` et `c^TRA_t = 0` à 1e-9 près.
     Sur `etat_depart` réel, dont les retards publiés ne sont pas sur le sentier, la propriété testée est la
     **stabilité** de MAC-001, pas l'exactitude.

#### 4. Ordre de calcul et simultanéités (précise A4b, point 11)

- L'ordre est celui des **dépendances**, pas celui de la numérotation des sections :
  1. législation du trimestre, puis `τ_{k,m}`, `ℓ_{k,t}`, `τ^emp_t` et `τ^cot_t` (point 8) ;
  2. `ln A_t`, `P^w_t`, `e_{t−1}` et `e_{t−2}` ;
  3. prix (1), salaire (2), emploi et chômage (3) ;
  4. revenus et consommation, puis `I^h` (4) ; investissement (5) ;
  5. **demande publique (7) avant le commerce extérieur (6)** : `D^M_t` lit `G^ach_t` et `G^inv_t` ;
  6. PIB et ventilation (8) ;
  7. flux, EBE, impôts de FIN-001 (dont l'IS), capacités, patrimoines, invariants (9) ;
  8. grandeurs rangées pour `t+1` (`N*_t` se recalcule à `t+1`, point 2).
- **`AUT` est retardé.** `AUT_t = α_AUT · EBE_{t−1}`. Avec `EBE_t`, la consommation dépendrait de la production du
  même trimestre, et la résolution explicite d'A4b, point 11, ne tiendrait plus. Le retard est le même dans les deux
  sens ; `eco-macro` l'écrit dans la section 9.
- Aucune autre simultanéité : `WB^net_t` (2, 3), `PEN_t` et `TR_t` (législation), `T^dir_{s,t}` (FIS-001 sur l'indice
  de revenu du trimestre, A4b point 18) sont calculés avant `C_t`. L'IS se calcule sur `EBE_t` après la section 8 :
  rien en amont ne le lit (règle « `AUT` avant IS »).

#### 5. Exogènes : des données identiques pour tous les mondes (précise A4b, point 11)

- `ExogenesTrimestre` est une **donnée du paquet**, résolue une fois dans `Donnees`, en champs typés (aucune
  recherche par chaîne dans le pas) : `demande_mondiale` (indice de volume, `Ratio`, 1 en `t0`), `prix_etrangers`
  (`IndicePrix`), `population_active` (`Personnes`), `taux_allemand_10_ans` (`Taux`), et les entrées de FIN-001
  (`retraites_effectifs.indice`, APUL). `EntreesTrimestre.exogenes` reste une référence partagée.
- **`population_active` y vit** (question 4 de MAC-001) : c'est une projection publique, pas un choc ni une grandeur
  du monde caché.
- **Valeurs `sentier_reference`** (`null` dans `macro.json`) : elles sont calculées au chargement aux **valeurs
  centrales** (`g*` avec la centrale de `g_A`, `π^e`), et non avec le `θ` de chaque monde. Un exogène ne dépend
  jamais de `θ`. Dans les équations, `g*_t` reste celui du monde.
  - Conséquence, à déclarer par `eco-macro` : dans un monde où `g_A` s'écarte de sa centrale, le rapport des
    exportations au PIB dérive lentement (de l'ordre de 4 % en 13 ans pour 0,3 point de `g_A`).
  - La propriété « sentier exact », définie au monde central, n'est pas touchée.
  - Alternative écartée : le `g*` de chaque monde. L'exogène deviendrait une fonction de `θ`, calculée par monde,
    hors de la donnée partagée que fixe la signature d'A4b.

#### 6. Bouclage du départ : écarts de calage constants (complète A4b, point 15)

*Constat* (calcul sur `data/jeu/macro.json`, trimestre de départ) :
- `N^pub · w^pub_0` (salaire brut public par tête) vaut 63,3 Md€ par trimestre ; les rémunérations publiques (D1)
  de FIN-001 valent 95,8 Md€, soit le quart du montant annuel ;
- `Y^nm_0 + G^ach_0` = 63,3 + 91,6 Md€, contre une consommation finale des APU de 186,0 Md€ : l'écart est de
  31,2 Md€, 4 % du PIB ;
- l'investissement public typé (35,7 Md€) diffère de la FBCF des APU (33,9 Md€).

Lue telle quelle, la table de la section 7 de MAC-001 ne vérifie pas `I4` au départ.

*Décision (forme ; le contenu économique revient à `eco-macro`, avec `eco-fiscalite`).*
- `eco-macro` choisit `w^pub_0` en cohérence avec le montant « rémunérations » de FIN-001 : rémunération par tête
  (D1 / `N^pub`) ou salaire brut. Ce choix fixe l'ampleur de l'effet comptable d'un emploi public, d'environ
  50 %.
- Les composantes de la demande publique au départ sont celles des **comptes** (`consommation_apu`,
  `investissement_apu`). Les montants typés de FIN-001 entrent **en variation** depuis leur valeur de départ.
  L'écart entre les deux est un **écart de calage constant** par composante, en euros de l'année de base. C'est une
  donnée de `macro.json`, calculée par le pipeline, identique pour tous les mondes et pour les deux sens d'une
  mesure. Le même principe vaut pour le taux employeur (point 8, `δ`).
- `make data-check` et le chargeur (`DonneesInvalides`) vérifient `I4` en `t0` à 1e-9 près du PIB, avec ces écarts.

#### 7. Unités : opérations croisées permises (amende A4b, point 11, « sans opération croisée avec `Euros` »)

La valeur d'un volume est le produit d'un volume par un prix ; la masse salariale est le produit d'un salaire
par tête par un effectif. Interdire ces produits pousserait le code vers des `f64` nus. Quatre opérations sont
ajoutées, et aucune autre :

| Opération | Résultat | Usage |
| --- | --- | --- |
| `EurosVolume × IndicePrix` | `Euros` | composantes du PIB en valeur, invariant `I4` |
| `Euros / IndicePrix` | `EurosVolume` | `G^ach`, `G^inv` (montant déflaté) |
| `EurosParTete × Personnes` | `Euros` | `W N^m`, `W^pub N^pub`, coût par tranche |
| `Euros / Personnes` | `EurosParTete` | salaire public par tête à partir du montant de FIN-001 |

- `EurosParTete` (nouveau, en fin de `f27_core::unites`) : euros courants par personne **et par trimestre**.
  `salaire_moyen` et `salaire_moyen_public` en sont (`DATA_CONTRACTS.md` : salaire brut trimestriel par salarié).
- Les indices sans dimension (productivité, demande mondiale) sont des `Ratio`, et non des `IndicePrix`. La table
  `EtatMacro` de MAC-001 donnait `IndicePrix` à la productivité : c'est corrigé.
- Taux de chômage : `Taux`. Le passage en points pour `χ_W` et `χ_C` (unité `par_point`) passe par une conversion
  unique, `Taux → Points` (× 100), de `f27_core::unites`. C'est une conversion d'unité, pas une constante économique.
- **Logarithmes** : à l'intérieur de `trimestre`, les écarts en logarithme sont des `f64` locaux calculés par
  `f27_core::math` (`ln`, `exp`). Tout ce qui sort d'une fonction ou entre dans l'état est typé : `EtatMacro`,
  `ComptesTrimestre`, `Flux`.
- Les quatre opérations s'ajoutent à la liste des tests `compile_fail` d'A6, point 6 : `IndicePrix × EurosVolume`
  (ordre inverse), `Personnes × EurosParTete` et `Euros + EurosVolume` ne compilent pas.

#### 8. Interface TRA-001, FIS-006 et FIN-001 (complète A4b, point 11)

- **Deux taux**, comme le propose FIS-006 (« Interfaces et absence de double compte ») :
  - `τ^emp_t` (allègements **et** crédit déduits) entre dans le coût salarial unitaire (MAC-001, 1) et dans `z` ;
  - `τ^cot_t` (crédit **non** déduit) est le seul que FIN-001 lit pour les cotisations.

  La section 4 de TRA-001 (« FIN-001 lit `τ^emp_t` × masse salariale… et le coût du crédit ») compterait le CICE
  deux fois : elle est remplacée par cette règle. `variables_sortie` de TRA-001 gagne `taux_cotisations_hors_credit`.
- **Écart de calage du taux employeur `δ`** : une donnée de `macro.json`, calculée par le pipeline, qui est le taux
  apparent publié moins le taux du barème au départ, le même pour toutes les tranches et tous les mondes. Il
  s'ajoute à `τ_{k,m}`. La propriété de TRA-001 « `τ^emp` du départ égal au taux publié à 1e-6 » tient alors par
  construction. Le contrôle qui a du sens est le contrôle de masse de FIS-006, avec la tolérance d'`econometre`.
  `data-engineer` ajoute à `macro.json` le taux apparent publié des cotisations employeurs des branches
  marchandes, avec sa source.
- **Évaluation par tranche** :
  - `a(r)` et `c(r)` sont évalués en `r_k` = `salaire_moyen_smic` de la tranche (« au milieu » dans TRA-001 se lit
    ainsi) ;
  - les indicatrices des marches (bandeaux, CICE) sont moyennées sur la tranche, comme le recommande FIS-006 :
    `clamp((σ − r_bas,k) / (r_haut,k − r_bas,k), 0, 1)` ;
  - pour la tranche ouverte (`borne_haute_smic` nulle), l'indicatrice est évaluée en `r_k`.

  Ce sont les mêmes formules à la hausse et à la baisse.
- `K` se lit dans les données (18 tranches dans le paquet actuel), jamais dans le code ; il n'y a aucun nombre de
  tranches écrit dans le moteur.
- **Dépendance** : le code de `a(r)`, `c(r)` et `τ^brut(r)` porte `#[mecanisme("FIS-006")]`. Il ne peut fusionner que
  si FIS-006 est `validee` (contrôle de traçabilité). Sans FIS-006 validée, C1-4 livre MAC-001 avec `c^TRA ≡ 0` et
  `τ^emp` constant au taux de départ, comme le prévoit MAC-001 (« 0 en permanence si TRA-001 n'est pas branché »).
  Dans ce cas, l'épisode CICE n'est pas évaluable.

#### 9. Seuils de TRA-001 : 0,9 et 1,8 SMIC dans la PR de C1-4 (confirme le § 11.3 de la revue d'`econometre`)

Plan confirmé, avec quatre précisions.
1. **Pourquoi pas plus tôt.** `travail.cout.seuil_bas_salaires` et `…_hauts_salaires` sont des paramètres `monde`
   `fixe` : ils figurent dans `params.json` (section 5, `reglages`) et dans `empreinte_donnees`. Changer leur valeur
   maintenant régénérerait les références du J0 sans aucun lecteur dans le moteur. La PR de C1-4 régénère déjà les
   références une fois (A6, point 5) ; les seuils y entrent.
2. **Ordre dans la PR.** Le commit `fix(params)` d'`econometre` (centrales 0,9 et 1,8, `basse = haute = centrale`,
   statut `hypothese_de_jeu`) précède la régénération. La note et la source citent le § 11.3. La source du plafond du
   CICE (`tepp-2020-cice-rapport-vi`, p. 4) ne justifie plus 1,8 : elle passe en note de l'historique. Le calcul du
   CICE et le recalage de `λ_P` (C1-5) viennent après, donc sur les nouveaux seuils.
3. **Tests.** Aucun test ne code 1,6, 2,5, 0,9 ni 1,8 : ils lisent les seuils dans les paramètres. La propriété de
   TRA-001 « au-delà de 2,5 SMIC » se lit « au-delà de `ρ_haut` ».
4. **À lire par `eco-travail` et `econometre`** (pas un réglage) :
   - avec `ρ_bas = 0,9`, aucune tranche du paquet (`r_0 = 0,969`) ne reçoit `ε_bas` en entier : `ε_bas` devient
     l'ancre de l'interpolation, sous la tranche la plus basse ;
   - la sensibilité `ρ_bas ∈ {1,4 ; 1,6 ; 1,8}` du calage CICE est à recentrer sur 0,9 par `econometre` ;
   - le contrôle R2 est fait sur la table de 2023 ; les seuils s'appliquent tels quels au paquet 2012, ce sont des
     paramètres du monde.

#### 10. Tests des fiches : précisions pour `dev-moteur`

| Propriété de la fiche | Ce qui est testé |
| --- | --- |
| Départ reproduit (MAC-001) | Remplacé par le calage du départ et le sentier exact sur fixture (point 3) |
| Homogénéité nominale à 1e-9 (MAC-001) | Impossible avec l'arrondi légal à l'euro de FIS-001 (A1). Elle est testée avec un **barème de l'IR linéaire de fixture** (une tranche, sans décote ni plafonnement), à 1e-9 ; sur le paquet réel, à 1e-6 près en relatif |
| Effet comptable de l'emploi public (MAC-001) | Dans le trimestre, `Y^nm` varie de `±1 000 × w^pub_0` exactement. `Y` varie de ce montant divisé par `(1 − ρ^cal)`, plus l'effet de la même période sur `C` (chômage, revenu) : la propriété porte sur `Y^nm` et sur le signe de `ΔY`, pas sur `Y` à 1e-9 |
| Stabilité sur 1 000 mondes (MAC-001) | Dans `make valider`, pas dans `cargo test` : 60 000 trimestres, chacun avec une passe de FIS-001. `cargo test` garde 20 mondes |
| `c^TRA = 0` sans réforme (TRA-001) | Sur la fixture du point 3, à 1e-12 près |
| Moyenne des trois mois (TRA-001) | Égalité exacte des deux tiers sur `ℓ_k` quand le barème est le même. Dès qu'une marche est franchie, la propriété devient « même formule, sans branche » |
| Symétrie (les deux) | Inchangée (A4b, point 25), sur `±δ` |

#### 11. « Hors du domaine des données » : renvoyé, hors de C1-4

Les deux fiches prévoient qu'au-delà de leur domaine, « la fourchette est doublée et l'interface affiche “hors du
domaine des données” ». Aucun contrat ne le décrit (qui mesure la distance au domaine, avec quelle règle
symétrique, où l'élargissement s'applique dans `Prevision`). L'interface ne calcule rien (A7). C1-4 ne l'implémente
donc pas, et les fiches le portent dans « Ce qui attend ». Le manager inscrit une tâche à la ROADMAP. Son contrat
(amendement) passe avant toute exposition d'un levier dont le domaine peut être franchi dans la démo. Dans cette
tâche, `neutralite` vérifie que la mention tombe des deux côtés (revue J1-N9, R-P1).

#### 12. Fait public daté n° 10 : `mesure.entree_en_vigueur` (amende A5, point 8 ; besoin B18)

Ajouté **en fin** de la liste fermée des types de `VueJoueur.faits` :

| # | `type` | Valeurs | Source | Livré par |
| --- | --- | --- | --- | --- |
| 10 | `mesure.entree_en_vigueur` | `nature` (`texte_budgetaire`, `texte_ordinaire`, `texte_rectificatif`, `retrait`, `decret`), `leviers` (`entites`, genre `levier`, dans l'ordre de `vue_joueur.leviers`) ; `objet` = identifiant stable de la mesure (B4) | section 16 `historique` (premier mois d'application), sections 15 (textes adoptés, retraits) et 19 (décrets signés) | tâche de B4 et B18 (`dev-moteur`), après les identifiants stables des mesures |

- C'est un fait par mesure, au mois où sa législation **s'applique** pour la première fois. Une mesure adoptée en
  décembre et applicable en janvier est datée de janvier.
- Il ne porte ni le rejet prévu, ni un sens, ni un montant, ni la famille ou la voie du joueur. Le sens d'une
  mesure ne se lit pas dans `faits`.
- Il est calculé à la lecture et n'est pas rangé dans l'état (règle d'A5, point 8). Il n'y a donc rien de plus à
  hacher.
- **Distinct du déclencheur** de même nom (`systeme.md`, § 4.2), qui prend l'argument `rejet_prevu_min` et lit R dans
  `vue_evenements`. Les deux reposent sur **une seule fonction** du moteur, celle qui liste les mesures entrées en
  vigueur dans le mois. Le déclencheur y ajoute le filtre sur R, et le fait public ne lit jamais R.
- `neutralite` relit l'ajout dans sa revue par lot, comme pour chaque type de la liste.

#### 13. Prérequis de C1-4 et conséquences

*Prérequis* : à fusionner avant C1-4, ou dans sa PR avant le commit du moteur.

| # | Qui | Quoi |
| --- | --- | --- |
| P1 | `eco-macro` | Fiches alignées sur les points 1 à 9 : `EtatMacro` sans `A` et avec les retards du point 2 ; règle du point 3 (`Δ^ref` retiré, `U_0` = `U_{t0−1}`), et retards initiaux en `hypothese_de_jeu` ; `AUT` sur `EBE_{t−1}` ; dérive déclarée du point 5 ; choix de `w^pub_0` et écarts de calage (point 6) ; deux taux, `δ` et l'évaluation par tranche (point 8) ; « hors du domaine » renvoyé (point 11) ; tests reformulés (point 10). Ce sont des corrections de forme et de contrat : aucune équation de comportement ne change |
| P2 | `eco-fiscalite`, puis les relecteurs | FIS-006 `validee`, pour la partie TRA-001 de C1-4 (point 8) |
| P3 | `data-engineer` | Champs du point 2 (valeurs de `t0 − 1`) ; période de chaque flux déclarée dans `unites` ; écarts de calage de la demande publique et `δ`, avec le taux apparent publié des cotisations employeurs (points 6 et 8). `devops` (EV-S) exclut `content/evenements/voix/` du constructeur d'`evenements.json` (ADR 0008-A2) |
| P4 | `data-engineer` | **Fait** par J1-C1-3c (intégrée en 1e5167b) : motif de `question_etude`, champ `exclusion_etude`, contrôle 1 et filtre 2 d'A6, point 2 (`params.json` ne porte plus de champ d'étude tant qu'aucune fiche n'est `implementee`) ; `params/ecoles/contraintes.yaml` (entrée R1), son schéma, ses contrôles et `contraintes_tirage` dans `params.json` ; unités du CO2 au schéma ; paquet 2020 de `macro.json`. Reste : les dossiers de millésime incomplets, réglés par l'ADR 0005-A2 (`params/millesimes/2012` complet avant C1-5) |
| P5 | `econometre` | Seuils du point 9 et retrait du multiplicateur (A6, point 4), dans la PR de C1-4, avant la régénération |

*Conséquences.*
- `dev-moteur` (C1-4) : points 1 à 8 et 10 ; `EurosParTete` et les quatre opérations du point 7 ; une seule
  régénération des références (A6, point 5) ; `version_format` « `main` + 1 ». Le point 12 relève de la tâche B4 et
  B18.
- `qa` : le test d'aveuglement du point 1 entre dans la suite de non-régression.
- `econometre` : point 9 ; tolérance du contrôle de masse de FIS-006.
- `neutralite` : relit les points 3 (retraits initiaux, mêmes pour toutes les voies), 6 (écarts constants, mêmes dans
  les deux sens) et 12.
- `designer-evenements` : le besoin B18 est servi par le point 12 ; le texte du § 4.2 de `systeme.md` gagne le renvoi
  à ce point.

*Réversibilité.* Les points 1 à 8 se règlent avant le premier code du cœur : rien n'est encore rangé. Remettre `A`
dans l'état plus tard changerait la disposition de la section 10 et les références. Le point 12 est un ajout en fin,
retirable tant qu'aucun écran ne le lit.
