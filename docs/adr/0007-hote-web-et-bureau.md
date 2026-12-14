# ADR 0007 — Hôte web et bureau : interface `Hote`, sauvegardes, déploiement, robustesse, télémétrie, étude Tauri

- Statut : accepté (2026-12-14) ; amendé par l'ADR 0010 (2026-12-14 : mobile, carte de fin, défis), points 1, 1.2,
  2.1, 2.2, 2.3, 3.1, 3.3, 4.1, 4.3, 6.3 et 7.2. Le tableau du point 6 de l'ADR 0010 fait foi pour ces points.
- Auteur : architecte (tâche J1-ADR-HOTE), consulté : manager
- Lecteurs qui en dépendent : `dev-interface`, `devops`, `qa`, `dev-perf`, `conformite`, `neutralite`, `veille`,
  `dev-moteur` (point 2.6 seulement), `ux-designer`
- Références : ADR 0003 (D2, D9, D12 ; A4a-9, A4a-15, A4a-16, A4a-17), ADR 0006 (points 2, 10, 11), `docs/ROADMAP.md`
  (version du 2026-12-14, règles 2.6 et J1), `docs/spec/design.md` §13.1 et §17.3, `docs/spec/50-moteur.md`
  (budget de performance), `docs/spec/52-stack.md`, `docs/spec/70-licences.md`, `web/vite.config.ts`,
  `web/eslint.config.js`, `web/src/moteur/client.ts`, `web/src/moteur/donnees.ts`.

## Contexte

La démo « Budget 2028 » sort en deux formes :
- une version web publique, début mai 2027 ;
- une version de bureau distribuée par Steam pour le Next Fest de juin 2027 (ADR 0006, point 2).

Il s'agit du même code. Aujourd'hui, l'interface appelle directement les API du navigateur : `fetch` pour les
données, rien encore pour les sauvegardes, aucune télémétrie. La page de banc est servie dans le build public
(annexe B de la roadmap). Rien ne garantit que le jeu se lance ailleurs que sur le serveur de développement de
Vite.

Il faut donc décider, avant que l'interface de la phase B ne se fige :
- ce qui sépare le jeu de son hôte ;
- où vivent les sauvegardes ;
- comment on déploie ;
- ce que le jeu fait quand le moteur s'arrête ;
- comment une télémétrie facultative entre dans un projet dont la règle est « aucun appel réseau » ;
- comment on choisit entre Tauri et Electron à temps pour le Next Fest.

Contraintes :
- le moteur reste une fonction pure qui n'ouvre aucun fichier (D2) ;
- la télémétrie n'a aucun point d'accroche dans le moteur (A4a-16) ;
- neutralité (ADR 0006, point 11) ;
- aucun appel réseau dans les tests ;
- budget de téléchargement de 5 Mo compressés (3 Mo visés par la roadmap) ;
- l'humain est responsable de traitement de la télémétrie.

## Décision

### 1. Interface `Hote`

Tout ce qui dépend de la plateforme passe par une seule interface TypeScript, `Hote`. Elle vit dans
`web/src/hote/hote.ts`. L'implémentation web est dans `web/src/hote/web/` ; l'implémentation de bureau viendra
dans `web/src/hote/bureau/`. Le reste de l'interface ne connaît que `Hote` et l'obtient une fois, au démarrage
(`creerHote()`, choisi au build par une constante de Vite, jamais par détection à l'exécution).

```ts
// Contrat de référence ; dev-interface peut ajouter des membres, pas changer ceux-ci sans amender l'ADR.
export interface Hote {
  readonly nature: "web" | "bureau";
  readonly version: VersionJeu;                 // point 5.4
  readonly stockage: StockageSauvegardes;       // point 2
  readonly reglages: StockageReglages;          // langue, consentement à la télémétrie, accessibilité
  readonly telemetrie: Telemetrie;              // point 6 ; implémentation vide si non configurée
  readonly liens: { ouvrir(lien: LienId): void };            // liste fermée, point 1.2
  readonly pleinEcran: { disponible(): boolean; actif(): boolean; basculer(): Promise<void> };
  readonly fichiers: {
    exporter(nomPropose: string, octets: Uint8Array): Promise<void>;
    importer(): Promise<Uint8Array | null>;     // null si le joueur annule
  };
}

export interface StockageSauvegardes {
  lister(): Promise<EnteteSauvegarde[]>;        // sans les octets
  lire(id: string): Promise<Uint8Array>;
  ecrire(entete: EnteteSauvegarde, octets: Uint8Array): Promise<void>;   // atomique
  supprimer(id: string): Promise<void>;
  persister(): Promise<"accorde" | "refuse" | "indisponible">;
}
```

1.1. **Ce que `Hote` ne fait pas.**
- `Hote` ne parle jamais au moteur et ne lit aucune donnée de jeu.
- Il ne reçoit du moteur que des octets opaques (sauvegardes) et des numéros de mois.
- Le chargement du paquet de données reste dans le Worker (`web/src/moteur/donnees.ts`), par un chemin relatif.
  Ce chemin fonctionne à l'identique sous `/v/N/` et dans une webview de bureau.

1.2. **Liens.**
- `LienId` est une énumération fermée : `steam`, `methode`, `mentions`, `confidentialite`, `sources`.
- Les URL sont écrites dans `web/src/hote/liens.ts`. Aucun texte, fragment ou contenu ne fournit d'URL.
- Le web ouvre un nouvel onglet avec `noopener` ; le bureau passe par le navigateur du système, ou par l'overlay
  Steam s'il est disponible.

1.3. **Plein écran.**
- Sur le web, l'API Fullscreen est appelée seulement sur un geste du joueur.
- Sur le bureau, c'est la fenêtre native.

1.4. **Fichiers.**
- Sur le web, l'export passe par un `Blob` et un lien `download`, l'import par un `<input type="file">`.
- Sur le bureau, l'export et l'import passent par les boîtes de dialogue natives.

### 2. Sauvegardes

2.1. **Où.**
- Sur le web : IndexedDB, base `france2027`, version 1, deux magasins :
  - `sauvegardes`, de clé `id` : valeur `{entete, octets}` ;
  - `meta` : index et ordre de la rotation.
- Les `reglages` (langue, consentement, accessibilité) vont dans `localStorage`. La langue doit être connue
  avant le premier rendu. Ces réglages sont strictement nécessaires au service demandé et ne contiennent aucun
  identifiant.
- Sur le bureau : un fichier `.sav` par sauvegarde et un `index.json` dans le dossier de données de
  l'application. C'est ce qui permet le Steam Cloud par fichiers (point 8).

2.2. **Contenu.**
- Les octets sont exactement ceux de `Partie::sauver` (D9, A4a-15) : magique `F2027SAV`, version de format, corps
  compressé.
- `EnteteSauvegarde` vit **à côté**, jamais dans le fichier du moteur :
  - `id`, `nom` et `type` (`auto` ou `manuelle`) ;
  - `version_format`, `version_jeu`, `empreinte_donnees`, `graine`, `mois` ;
  - `ecrite_le`, une date réelle lue par l'hôte. Elle sert à l'affichage et n'entre jamais dans le moteur.
- La langue n'est pas dans la sauvegarde (ADR 0008).

2.3. **Sauvegarde automatique mensuelle.**
- Après chaque `avancer_mois` réussi, l'hôte appelle `sauver()` et écrit le résultat dans une **rotation de trois
  emplacements automatiques**. Une écriture interrompue ne détruit donc jamais la dernière sauvegarde lisible.
- Les commandes validées dans le mois courant sont déjà au journal (D10). Une sauvegarde de plus après chaque
  commande validée est permise si B9 mesure `sauver()` sous 50 ms ; sans cette mesure, la perte possible est
  bornée aux commandes du mois en cours.
- Les sauvegardes manuelles sont illimitées et protégées de la rotation.

2.4. **`persist()`.**
- `navigator.storage.persist()` est demandé **une fois**, après le premier mois avancé, quand le joueur s'est
  engagé. Au premier lancement, Firefox afficherait une demande à un joueur qui n'a encore rien fait.
- S'il est refusé ou indisponible, une ligne discrète du menu de sauvegarde recommande l'export.
- Sur Safari, le stockage d'un site peut être effacé après quelques jours sans visite (règle à vérifier par
  `veille` sur la version courante). Le menu de pause y propose donc l'export à chaque « Sauvegarder et quitter ».

2.5. **Export et import d'un `.sav`.**
- **Export** : les octets du moteur, sans rien d'autre, dans un fichier `france2027-<graine>-m<mois>.sav`.
- **Import** : l'hôte lit au plus 16 Mio, contrôle la magique et `version_format` **avant** tout envoi au Worker,
  puis appelle `Partie.charger`.
- Les refus suivent les codes du moteur :
  - `SAUVEGARDE_INVALIDE` ;
  - `VERSION_INCOMPATIBLE` ;
  - `PAQUET_DIFFERENT`.
- Sur `VERSION_INCOMPATIBLE` ou `PAQUET_DIFFERENT`, l'interface consulte `versions.json` (point 3.3). Elle
  propose « Ouvrir avec la version N », qui sait lire ce format et ce paquet. Avant la bêta, il n'y a aucune
  migration (A4a-15) ; c'est ce lien qui évite au joueur de perdre sa partie.

2.6. **Fichier importé = entrée non fiable (complète D9).**
- `charger` et `rejouer` bornent la décompression à **64 Mio** de corps décompressé. Au-delà, ils renvoient
  `SauvegardeInvalide`. C'est la parade contre une bombe de décompression.
- Ils ne paniquent sur aucune suite d'octets.
- `dev-moteur` ajoute un test sur des sauvegardes tronquées, des octets aléatoires et une bombe zlib. Ce point est
  le seul de cet ADR qui touche le moteur ; il ne change ni la disposition ni la version du format.

### 3. Déploiement statique versionné

3.1. **Chemins.**
- Chaque build public est déployé sous `/v/N/`, où `N` est un entier croissant, jamais réutilisé, et ne change
  plus ensuite.
- La racine `/` sert une page minuscule, non mise en cache, qui redirige vers `/v/<courante>/`. Elle sert aussi
  `/versions.json`.
- Le build utilise des chemins relatifs (`base: "./"` de Vite). Le même dossier fonctionne sous `/v/N/`, en local
  et dans une webview de bureau.

3.2. **Données hachées.**
- Les fichiers du paquet de données sont émis sous un nom qui contient le hash de leur contenu
  (`params.<hash>.json`), avec un `donnees.manifest.json` qui liste les noms et l'`empreinte_donnees` attendue.
- Le Worker lit le manifeste, charge les fichiers, puis compare `empreinteDonnees()` du moteur à celle du
  manifeste. Un écart donne l'erreur de pont `DONNEES_INCOHERENTES` : un cache intermédiaire qui mélangerait deux
  versions se détecte au lieu de produire une partie fausse.
- Le JavaScript, le CSS et le `.wasm` sont déjà hachés par Vite.

3.3. **`versions.json`**, à la racine, non mis en cache. Pour chaque `N` publié, il donne :
- `version_jeu` ;
- `version_format` des sauvegardes ;
- `empreinte_donnees` ;
- la date de publication.

Une version publiée n'est jamais retirée tant qu'elle est la plus récente à lire un couple (format, paquet)
qu'un joueur peut détenir. En pratique, on les garde toutes : ce sont quelques Mo de fichiers statiques.

3.4. **Cache.**
- `/v/N/*` : `Cache-Control: public, max-age=31536000, immutable`.
- `/`, `/index.html` et `/versions.json` : `no-cache`.

3.5. **Pas de service worker.**
- Il ajouterait une seconde source de vérité pour les fichiers, donc des erreurs de cache périmé et un cycle de
  mise à jour à tester.
- Il n'apporterait que le jeu hors ligne, que la version de bureau couvre déjà.
- Conséquence assumée : sur le web, un rechargement sans réseau échoue. Une partie déjà chargée continue, et ses
  sauvegardes sont locales.

3.6. **Build public et build de test.**
- `npm run build` produit le **build public**, sans `banc.html` ni page de test, avec seulement `index.html` et la
  fiche servie.
- `npm run build:test` ajoute `banc.html` pour Playwright et le banc de déterminisme.
- Un contrôle de la CI échoue si `banc.html`, `acces_test` ou la télémétrie de test (point 6.6) apparaissent dans
  le build public. Cela règle le point « page de banc hors du build » de l'annexe B de la roadmap.

3.7. **MIME du WebAssembly, avec repli.**
- L'hébergeur doit servir `.wasm` en `application/wasm`.
- Le chargeur généré par `wasm-bindgen` (`--target web`) se replie de lui-même sur `WebAssembly.instantiate`
  quand `instantiateStreaming` échoue pour un mauvais type MIME. On garde ce repli.
- Un test Playwright sert le `.wasm` en `application/octet-stream` et vérifie que la partie se lance avec la même
  empreinte.

3.8. **Hébergeur.**
- Le choix revient à `devops`, avec `conformite`, puis à l'humain (compte et coût).
- Critères :
  - en-têtes personnalisés (MIME, cache, CSP) ;
  - compression brotli ou gzip ;
  - journaux d'accès sans IP complète, ou désactivables ;
  - hébergement dans l'Union européenne de préférence, car ses journaux sont aussi un traitement ;
  - aucun script ni cookie injecté par l'hébergeur.
- Un hébergeur sans en-têtes personnalisés reste acceptable : la CSP passe par la balise `meta` et le MIME par le
  repli. Dans ce cas, `frame-ancestors` est perdu et le noter suffit.

### 4. Navigateurs pris en charge

4.1. **Bureau.** Pris en charge :
- les deux dernières versions majeures de Chrome et d'Edge ;
- celles de Firefox, plus l'ESR en cours ;
- Safari 17 et plus récent.

Ce sont les trois moteurs de Playwright, déjà dans le banc de déterminisme.

4.2. **Détection par fonctionnalités, au démarrage et avant tout chargement.** On vérifie :
- WebAssembly ;
- les Workers de module (`new Worker(url, {type: "module"})`) ;
- IndexedDB ;
- `BigInt`.

Si l'une manque, un écran « Navigateur non pris en charge » s'affiche, avec la liste ci-dessus. On ne lit jamais
le user agent pour refuser.

4.3. **Mobile et tablette.** *Remplacé par l'ADR 0010, point 1 (décision de l'humain du 2026-12-14, ADR 0006,
point 28.3) : profil `mobile` du même build, ou écran d'accueil mobile si la plateforme ne tient pas. Texte
d'origine conservé pour mémoire :*
- Si `matchMedia("(pointer: coarse) and (hover: none)")` est vrai, ou si la fenêtre fait moins de 1 024 px CSS de
  large, un écran plein affiche un message clair. Exemple : « France2027 se joue sur ordinateur : écran large,
  souris et clavier. »
- Il propose « Continuer quand même ». Rien n'est bloqué ; la qualité n'est simplement pas garantie.
- Le texte est une clé de traduction (ADR 0008).

### 5. Robustesse

5.1. **Plantage du Worker moteur.** Sont traités comme un arrêt du moteur :
- un événement `error` ou `messageerror` ;
- une `RuntimeError` du WebAssembly (panique, `unreachable`, mémoire) remontée par le Worker.

L'instance WASM n'est plus fiable. La suite :
1. le pont rejette toutes les promesses en attente avec l'erreur de pont `MOTEUR_ARRETE`, puis appelle
   `terminate()` ;
2. l'interface affiche : « Le moteur s'est arrêté (code, version). La partie reprend à la dernière sauvegarde
   (mois M). » ;
3. trois actions sont proposées :
   - **Reprendre** : un nouveau Worker, puis `charger` de la sauvegarde automatique la plus récente ;
   - **Exporter la sauvegarde** ;
   - **Copier le rapport**.
4. Le rapport contient la version (point 5.4), le code, la graine, le mois et l'empreinte. Rien n'est envoyé :
   le joueur choisit de le transmettre.

5.2. **Boucle de plantage.**
- Si le moteur s'arrête deux fois au même mois après reprise, la reprise automatique cesse.
- L'interface propose alors la sauvegarde automatique précédente (rotation du point 2.3) ou l'export.

5.3. **Workers de prévision** (A4a-9).
- Un Worker de prévision qui s'arrête est recréé, et ses membres non rendus sont remis en file. Le résultat est
  identique, puisque chaque membre est pur.
- Après trois arrêts dans la même session, le groupe est abandonné : la prévision passe par `prevoir` séquentiel
  dans le Worker moteur. C'est plus lent mais exact, et le seuil de défaut de 5 s s'affiche.

5.4. **Version du paquet affichée.**
- `VersionJeu = {jeu, build, moteur, empreinte_donnees, format_sauvegarde}` :
  - `jeu` : semver de `web/package.json` ;
  - `build` : `N` de `/v/N/`, plus le hash court du commit ;
  - `moteur` : `versionMoteur()`.
- Elle apparaît dans le menu de pause, au pied de l'écran titre, dans le message de plantage et dans le rapport
  copiable.

### 6. Télémétrie publique

6.1. **Statut.**
- Elle est facultative et **désactivée par défaut**. Elle ne s'active que par un choix explicite du joueur :
  - écran de premier lancement, avec deux boutons de même poids, « Activer » et « Ne pas activer » ;
  - un lien vers la liste des champs ;
  - le choix est modifiable dans les réglages.
- Retirer son consentement vide le tampon et arrête tout envoi.
- Elle vit **hors du moteur**, dans `web/src/hote/telemetrie/`. Elle n'écrit rien dans `Etat` ni dans le journal
  et n'appelle aucune fonction qui modifie la partie (A4a-16).

6.2. **Sans cookie ni identifiant persistant.**
- Un identifiant de session aléatoire de 64 bits est tiré par `crypto.getRandomValues` et gardé **en mémoire
  seulement**. Il permet de recoller les envois d'une même session et disparaît à la fermeture de la page.
- Cet aléa est hors du moteur. Il ne lui est jamais transmis et n'est pas soumis à D5. La règle d'eslint de D6
  reste limitée à `web/src/moteur/`.
- Aucune donnée n'est écrite sur l'appareil pour la télémétrie, sauf le choix de consentement dans les
  `reglages`.

6.3. **Ce qui est collecté : une liste fermée**, définie par `schemas/telemetrie.schema.json`
(`additionalProperties: false` à tous les niveaux). Le transport sérialise seulement à travers ce schéma.

| Événement | Champs |
| --- | --- |
| `session_debut`, `session_fin`, `pause_debut`, `pause_fin` | `t` |
| `ecran` | `t`, `nom` (énumération des écrans) |
| `mois_affiche` | `t`, `indice` |
| `mois_quitte` | `t`, `indice`, `mode` |
| `pause_auto` | `t`, `indice`, `motif` (énumération de design §13.1) |
| `action_validee`, `action_bloquee` | `t`, `indice`, `categorie` ∈ {`texte`, `decret`, `noeud`, `etude`, `procedure`} |
| `pourquoi_ouvert` | `t`, `ecran_origine`, `niveau`, `clics_depuis_tableau_de_bord` |
| `tutoriel_etape` | `t`, `etape` |
| `bilan_ouvert`, `revelation_ouverte` | `t` |
| `rejouer` | `t`, `choix` (`ce_monde`, `autre_monde`) |
| `lien_ouvert` | `t`, `lien` (`LienId`) |
| `plantage` | `t`, `code` (code d'erreur stable) |

Le temps `t` est compté en secondes entières depuis `session_debut`.

L'enveloppe d'un envoi contient :
- `schema` ;
- `session` ;
- `envoi`, le rang de l'envoi dans la session ;
- `version` (`build`) ;
- `langue` de l'interface ;
- `plateforme` (`web` ou `bureau`) ;
- `moteur_navigateur` (`chromium`, `gecko`, `webkit` ou `autre`) ;
- `classe_ecran` (`<1280`, `1280-1919` ou `>=1920`) ;
- `evenements`.

6.4. **Ce qui n'est jamais collecté.** Décision de l'humain pour les deux premiers points, règle de minimisation
de l'architecte pour les autres :
- **la famille politique jouée, la voie, et tout ce qui la révèle** : identifiant de nœud, d'arbre, de doctrine ou
  de scénario ;
- **les choix de leviers** : identifiant, valeur, sens, `empreinte_lot` (une empreinte de lot se retrouve par
  essais sur un petit espace de leviers), options de décret et de carte ;
- la graine, le code de partie, le journal, toute sauvegarde, toute empreinte d'état ;
- les indicateurs de la partie (`indicateur_hors_bande` en fait partie), le texte libre, les questionnaires ;
- l'adresse IP (le collecteur ne la conserve pas, point 6.5), le user agent complet, le fuseau horaire, la
  résolution exacte et la langue du système.

Un test (`tests/tools`, lancé par `make check`) refuse dans le schéma tout nom de champ qui contient `famille`,
`voie`, `parti`, `levier`, `lot`, `graine`, `noeud_id`, `doctrine`, `scenario`, `valeur`, `sens`, `texte` ou
`journal`. Toute modification du schéma passe en revue par `neutralite` et `conformite`.

6.5. **Transport et collecteur.**
- L'envoi se fait par `navigator.sendBeacon` :
  - au `pagehide` et au passage à `visibilitychange = hidden` ;
  - et plus tôt si le tampon dépasse 32 Kio, car la limite pratique est de 64 Kio.
- Le corps est une **chaîne** JSON, donc de type `text/plain;charset=UTF-8`. C'est un type « simple » qui évite
  le contrôle CORS préalable, refusé par `sendBeacon`.
- Le seul module qui envoie est `web/src/hote/web/reseau/transport-telemetrie.ts`.
- Le collecteur est hébergé dans l'Union européenne. Il :
  - accepte `POST` en `text/plain` ;
  - valide contre le même schéma et rejette tout champ inconnu ;
  - écrit sans l'adresse IP, et son proxy ne la journalise pas ou la tronque ;
  - ne renvoie rien d'utile au client.
- Durée de conservation : décision de l'humain, sur proposition de `conformite`. Recommandation de l'architecte :
  12 mois pour les événements bruts, puis des agrégats seulement.
- Le code du collecteur est hors du build du jeu (`deploy/collecteur/` ou dépôt séparé, au choix de `devops`).
- **Sans URL de collecteur configurée au build, la télémétrie n'existe pas** : l'implémentation est vide et
  l'option est absente des réglages. Le build public reste dans cet état tant que l'humain n'a pas validé les
  conditions du point 6.7.

6.6. **Deux profils, un seul module.**
- Le **profil public** est décrit aux points 6.1 à 6.5.
- Le **profil de test** est la télémétrie des sessions de testeurs (design §13.1, A4a-16).
  - Il a les événements complets de §13.1, dont `action_validee` avec `action`, `empreinte_lot`,
    `cout_affiche` et `aide_observateur`.
  - Il est écrit dans un **fichier local**, sans réseau, avec le consentement du testeur recueilli par
    l'observateur.
  - Il n'existe que dans le build de test.
- Les deux profils partagent l'horloge de session et le tampon. Seul le profil public a un transport réseau.

6.7. **Responsabilité et neutralité.**
- L'humain est responsable de traitement. Avant que le build public ne reçoive une URL de collecteur,
  `conformite` rédige :
  - la mention d'information (lien `confidentialite`) ;
  - la fiche du registre des traitements ;
  - les conditions du contrat de sous-traitance avec l'hébergeur du collecteur.

  L'humain les valide.
- La télémétrie sert **seulement à l'ergonomie** : durées, abandons, écrans, blocages.
- **Aucun réglage du jeu ne se fonde sur elle.** L'équilibrage passe par les robots, les testeurs et les échelles
  communes (design §13.3).
- **Aucun test A/B sur les règles** : chaque `/v/N/` a un seul paquet de données d'empreinte connue, le même pour
  tous les joueurs. Aucune configuration n'est lue à distance. Aucun drapeau de fonctionnalité ne dépend du
  joueur.
- Comme aucun champ n'identifie un camp, un réglage par camp est impossible par construction.

### 7. Réseau : règles et contrôles

7.1. **eslint** (`web/eslint.config.js`). Dans tout `web/src/` sauf `web/src/hote/web/reseau/**`, sont
interdits :
- `fetch` ;
- `navigator.sendBeacon` ;
- `XMLHttpRequest`, `WebSocket`, `EventSource` ;
- `importScripts`.

Le chargement des données passe par `web/src/hote/web/reseau/actifs.ts`. Ce module :
- n'accepte que des noms du manifeste ;
- refuse toute URL absolue ou d'une autre origine ;
- est appelé par le Worker.

Comme pour la règle de D6, un test vérifie que la règle attrape chaque forme (`regle-reseau.test.ts`, sur le
modèle de `regle-determinisme.test.ts`).

7.2. **CSP.**
- Elle est posée par une balise `meta` dans `index.html`, plus l'en-tête HTTP si l'hébergeur le permet :

  ```
  default-src 'none'; script-src 'self' 'wasm-unsafe-eval'; worker-src 'self'; connect-src 'self' <collecteur>;
  img-src 'self' data:; style-src 'self'; font-src 'self'; base-uri 'none'; form-action 'none'; object-src 'none'
  ```

- `<collecteur>` est absent quand la télémétrie n'est pas configurée.
- Le bureau reprend la même politique dans sa configuration.
- Un test Playwright vérifie qu'aucune violation de CSP n'est rapportée sur une partie de 13 mois.

7.3. **Tests sans réseau.**
- vitest : la mise en place globale remplace `fetch` et `navigator.sendBeacon` par des fonctions qui échouent sur
  toute URL. Les tests de télémétrie utilisent un transport en mémoire.
- Playwright : une route globale interrompt toute requête qui ne vise pas le serveur local et fait échouer le
  test.
- Le test « même empreinte avec et sans télémétrie » (A4a-19) se fait avec le transport en mémoire. Il porte
  aussi sur le profil public.

### 8. Bureau : étude Tauri, critères de décision, repli Electron

La démo du Next Fest est la version de bureau (ADR 0006, point 2). Le choix entre Tauri et Electron doit donc
être **fait et livré avant mi-mars 2027**. L'étude ne peut pas attendre le J1b.

8.1. **Ce qui ne dépend pas du choix.**
- Le même build web, chargé localement, avec `Hote` en version `bureau` :
  - stockage par fichiers ;
  - boîtes de dialogue natives ;
  - liens externes ;
  - fenêtre plein écran ;
  - même télémétrie, désactivée par défaut.
- Le **Steam Cloud par fichiers** passe par l'« Auto-Cloud » de Steamworks, configuré sur le dossier des
  sauvegardes, sans appel au SDK.
- Le SDK Steamworks ne sert que pour l'overlay et, au J4, pour les succès. Il reste isolé dans un module natif
  activé par une option de compilation `steam`, absent du build web.

8.2. **Questions de l'étude.**
1. **Workers WASM et déterminisme** sous les trois webviews de Tauri :
   - WebView2 (Windows, Chromium) ;
   - WKWebView (macOS, WebKit) ;
   - WebKitGTK (Linux et Steam Deck natif).

   À vérifier : Workers de module, `application/wasm` servi par le protocole de Tauri, `wasm-unsafe-eval` dans
   la CSP, groupe de K Workers. Le banc de déterminisme complet doit être identique à la référence : `banc_math`,
   partie de référence de 13 mois, empreinte de prévision.
2. **Overlay Steam** (Maj+Tab) :
   - dans une fenêtre Tauri sous WebView2, dont le rendu passe par DirectComposition, ce qui gêne l'injection ;
   - dans Electron, avec et sans les options de rendu connues pour le rétablir.
3. **Signature** :
   - Windows (Authenticode, et son effet sur SmartScreen pour un jeu lancé par Steam) ;
   - macOS (signature et notarisation, et ce que Steam exige) ;
   - Linux (rien, sauf l'environnement d'exécution de Steam).
4. **Steam Cloud par fichiers** : synchronisation réelle entre deux machines.
5. **Lancement par Steam** : build déposé sur une branche privée, lancé sur Windows, macOS et Linux, et sur un
   Steam Deck si l'un est disponible.
6. **Performance** : temps avant interaction, prévision complète, mémoire avec K Workers, taille du paquet.
7. **Licences** : Tauri (MIT ou Apache 2.0), Electron (MIT), `steamworks-rs` ou `steamworks.js`, SDK Steamworks
   (propriétaire, voir le point 9).

8.3. **Critères de décision.** Les mêmes mesures sont prises pour les deux enveloppes : la coquille Electron ne
coûte qu'une centaine de lignes autour du même build.

| # | Critère | Nature |
| --- | --- | --- |
| C1 | Banc de déterminisme identique à la référence sur chaque plateforme visée | bloquant |
| C2 | Workers de module et groupe de prévision opérationnels ; budgets de `50-moteur.md` tenus à 20 % près | bloquant |
| C3 | Sauvegarde, reprise après plantage, export et import, Auto-Cloud vérifié entre deux machines | bloquant |
| C4 | Lancement par Steam depuis une branche privée sur chaque plateforme visée | bloquant |
| C5 | Signature faisable dans le calendrier, au coût et sous l'identité validés par l'humain (point 10) | bloquant |
| C6 | Licences conformes à `70-licences.md` amendé (point 9) | bloquant |
| S1 | Overlay Steam visible | souhaitable (requis au J4 seulement si les succès l'exigent) |
| S2 | Taille du paquet et temps de build en CI | souhaitable |
| S3 | Steam Deck en Linux natif | souhaitable |

**Règle.**
- Tauri est retenu s'il tient C1 à C6 sur Windows, macOS et Linux.
- Sinon, Electron est retenu s'il les tient.
- Si aucun ne tient une plateforme autre que Windows, cette plateforme sort de la démo du Next Fest (la version web
  reste disponible), par décision du manager.
- Si aucun ne tient Windows, le blocage remonte à l'humain le jour même.
- On ne maintient jamais deux enveloppes de bureau.
- S1 ne départage les deux que si C1 à C6 sont à égalité.

8.4. **Calendrier.**

| Quand | Quoi | Qui |
| --- | --- | --- |
| dès que `Hote` web est fusionné (janvier 2027) | **J1-TAURI-0**, pré-étude d'une journée : coquilles Tauri et Electron minimales, CI sur `windows-latest`, `macos-latest` et `ubuntu-latest`, `banc.html` lancé dans chaque webview | `devops` |
| février 2027 | **J1-TAURI** : questions 1 à 7, critères C1 à S3, mesures de `dev-perf`, banc de `qa` | `devops` (pilote), `dev-interface` (`Hote` bureau), `qa`, `dev-perf`, `conformite`, `veille` (règles du Next Fest et de Steamworks) |
| **1er mars 2027 au plus tard** | Verdict, ADR 0009 « enveloppe de bureau » | architecte, sur le rapport de `devops` |
| mars 2027 | Empaquetage, signature, dépôts Steam, démo de bureau prête mi-mars avec la version web | `devops` |

Si le verdict n'est pas rendu le 1er mars, Electron est retenu par défaut : son déterminisme est celui de Chromium,
déjà dans le banc. On sacrifie ainsi la taille au calendrier.

### 9. Amendements à d'autres documents

Les textes ci-dessous remplacent les passages cités. Le propriétaire de chaque document les reporte : le directeur
de jeu pour design.md, le manager pour la spécification. Cet ADR fait foi en attendant.

9.1. **`docs/spec/design.md` §13.1**, puce « Télémétrie de test ». Nouveau texte :

> **Télémétrie de test** : côté hôte (Worker ou interface), désactivée par défaut, écrite dans un fichier local,
> jamais lue par le moteur, rien dans `Etat` ni dans le journal ; même empreinte d'état avec et sans télémétrie
> (B8) ; aucun appel réseau. Elle n'existe que dans le build de test. La version publique peut porter une
> **télémétrie publique** distincte, facultative, désactivée par défaut, envoyée à un collecteur dans l'Union
> européenne. Elle ne contient ni la famille politique ni les choix de leviers, et ses champs sont fixés par
> l'ADR 0007, point 6. Elle ne sert jamais à juger les critères P1 à P12.

9.2. **`docs/spec/70-licences.md`**. La ligne « Données du joueur » devient :

> | Données du joueur | Sauvegardes locales : IndexedDB sur le web ; fichiers sur le bureau, synchronisés par le Steam Cloud si le joueur l'active dans Steam. Télémétrie facultative, désactivée par défaut, sur consentement explicite, sans cookie ni identifiant persistant, avec une liste fermée de champs (`schemas/telemetrie.schema.json`). Ni famille politique ni choix de leviers. Collecteur dans l'UE, sans conservation de l'adresse IP. Responsable de traitement : l'humain ; mention d'information et registre rédigés par la conformité (ADR 0007) | DevOps, conformité, toi |

Ligne ajoutée après « Dépendances » :

> | SDK Steamworks (bureau seulement) | Licence propriétaire de Valve, admise par exception à la règle des licences permissives : les seules bibliothèques redistribuables du SDK, dans le seul build de bureau, isolées derrière l'option `steam` ; jamais dans le build web ni dans le dépôt public si le code est publié | Conformité, DevOps |

9.3. **`docs/spec/52-stack.md`**. La ligne « Bureau (plus tard) | Tauri | Même application web » devient :
« Bureau | Tauri, ou Electron en repli, selon l'étude de l'ADR 0007, point 8, tranchée par l'ADR 0009 | Même
application web derrière l'interface `Hote` ».

9.4. **`docs/ROADMAP.md`**. Dans le J1b, la puce « étude Tauri de 2 à 3 jours » contredit le calendrier du J1 et
l'ADR 0006. Le manager la retire : l'étude est dans le J1, au point 8.4.

## Alternatives écartées

- **Appeler les API du navigateur partout, sans `Hote`, et adapter au moment du bureau** : chaque appel à
  IndexedDB, Fullscreen ou `download` devrait être retrouvé et doublé en mars, sur le chemin critique du Next Fest.
  L'interface coûte une journée maintenant.
- **Service worker et jeu hors ligne sur le web** : voir le point 3.5. Le bureau couvre le hors ligne.
- **Sauvegardes dans `localStorage`** : 5 Mo de quota et des écritures synchrones qui bloquent l'interface, pour
  des sauvegardes proches de 1 Mo en rotation.
- **Métadonnées de sauvegarde dans le fichier du moteur** : une date réelle dans `CorpsSauvegarde` serait une
  donnée non déterministe dans un format haché. Un nom saisi par le joueur obligerait à changer le format à chaque
  besoin d'affichage.
- **Télémétrie par une solution d'analyse d'audience du marché** : cookies ou identifiants, scripts tiers dans la
  CSP, et champs que nous ne contrôlons pas. Un schéma fermé et un collecteur minimal sont plus simples à
  défendre.
- **`fetch` avec `keepalive` au lieu de `sendBeacon`** : même résultat pour notre usage, avec un contrôle CORS
  préalable dès qu'on veut du JSON. `sendBeacon` avec une chaîne suffit.
- **Identifiant persistant pour compter les joueurs qui reviennent** : contraire à la décision de l'humain. Le taux
  de reprise se lit sans lui, par les sessions qui commencent à un mois supérieur à 1.
- **Décider Tauri sans mesurer Electron** : si Tauri échoue en février, il ne resterait pas le temps de mesurer
  le repli.

## Conséquences et tâches

Dans l'ordre :

| Tâche | Agent | Contenu | Dépend de |
| --- | --- | --- | --- |
| J1-HOTE-1 | `dev-interface` | `web/src/hote/` : interface `Hote` et implémentation web (stockage IndexedDB avec rotation, `persist()`, export et import, liens, plein écran, réglages) ; détection des fonctionnalités et écran mobile ; reprise après plantage (points 5.1 à 5.3) ; version affichée ; migration de `donnees.ts` vers `hote/web/reseau/actifs.ts` | — |
| J1-HOTE-2 | `devops` | Build public et build de test ; `base: "./"` ; données hachées et manifeste ; `versions.json` et redirection racine ; CSP ; règle eslint du point 7.1 et son test ; garde réseau de vitest et de Playwright ; test du repli MIME ; contrôle de la CI sur le contenu du build public | J1-HOTE-1 pour `actifs.ts` |
| J1-HOTE-3 | `dev-moteur` | Point 2.6 : décompression bornée, aucune panique, tests sur des sauvegardes corrompues | — |
| J1-HOTE-4 | `dev-interface` | `web/src/hote/telemetrie/` : profils public et test, tampon, transport `sendBeacon`, écran de consentement ; `schemas/telemetrie.schema.json` et le test des noms interdits (avec `devops`) | J1-HOTE-1 ; relu par `neutralite` et `conformite` |
| J1-HOTE-5 | `conformite` | Mention d'information, fiche du registre, conditions de sous-traitance, proposition de durée de conservation ; avis sur l'hébergeur et le collecteur | J1-HOTE-4 |
| J1-HOTE-6 | `qa` | Tests de bout en bout : plantage simulé et reprise, boucle de plantage, import corrompu, `VERSION_INCOMPATIBLE` vers `versions.json`, même empreinte avec la télémétrie publique (transport en mémoire), absence de violation de CSP | J1-HOTE-1, 2 et 4 |
| J1-TAURI-0, J1-TAURI | `devops` et autres | Point 8.4 | J1-HOTE-1 |

Effets sur les autres documents : voir le point 9. ADR 0003 : le point 2.6 complète D9. Rien d'autre ne change
dans le moteur.

## Points pour l'humain

1. Validation de la mention d'information, du registre et de la durée de conservation avant toute URL de
   collecteur dans le build public (point 6.7).
2. Choix et compte de l'hébergeur du site et du collecteur (points 3.8 et 6.5).
3. Signature du bureau (point 8.2, question 3) :
   - un certificat Windows et un compte Apple Developer ont un coût ;
   - ils portent **un nom d'éditeur visible du public** (personne ou structure).

   Le nom qui apparaît relève de l'humain. Il conditionne le critère C5.
4. Compte Steamworks, application de démo et dépôts : actions de l'humain, à prévoir avant février.

## Conditions de révision

- Un hébergeur ou un webview impose un service worker ou un `SharedArrayBuffer` : nouvel amendement.
- Le profil public doit collecter un champ hors de la liste du point 6.3 : amendement de cet ADR, revue de la
  neutralité et de la conformité, puis accord de l'humain.
- ADR 0009 : il remplace le point 8 une fois le verdict rendu.
