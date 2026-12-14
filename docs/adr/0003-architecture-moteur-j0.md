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
