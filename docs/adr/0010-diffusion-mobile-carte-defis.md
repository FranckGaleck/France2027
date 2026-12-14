# ADR 0010 — Diffusion : mobile, carte de fin partageable, lien « fais mieux que moi », défi hebdomadaire

- Statut : accepté (2026-12-14)
- Auteur : architecte (tâche J1-DIF2), consulté : manager
- Lecteurs qui en dépendent : `dev-interface`, `devops`, `qa`, `dev-perf`, `ux-designer`, `directeur-jeu`,
  `directeur-artistique`, `neutralite`, `conformite`, `veille`, `dev-moteur` (point 1.6 seulement)
- Amende : ADR 0007, points 1, 1.2, 2.1, 2.2, 2.3, 3.1, 3.3, 4.1, 4.3, 6.3 et 7.2 (détail au point 6).
- Références : ADR 0006 (points 27 à 31, décisions de l'humain du 2026-12-14), ADR 0003 (D5, D6 ; A4a-9, A4a-18),
  ADR 0007, ADR 0008, `docs/spec/50-moteur.md` (budget de performance), `docs/spec/design-annexes/j1-perimetre-demo.md`
  §7, `perf/historique.jsonl`, `perf/machine_reference.yaml`.

## Contexte

L'humain a décidé que chaque partie doit produire de la diffusion (ADR 0006, points 27 et 28). Quatre leviers
touchent l'architecture :
- **A1**, la carte de fin partageable ;
- **A2**, le lien « fais mieux que moi » ;
- **A3**, le mobile, **bloquant pour la sortie publique**, alors que l'ADR 0007 (point 4.3) ne visait que le
  bureau ;
- **A5**, un défi hebdomadaire sur une graine commune, sans serveur.

Rien de cela ne doit toucher au moteur : il reste `état suivant = f(état, commandes, paramètres, graine)`, le même
`.wasm` partout. Les règles « aucun appel réseau dans les tests », « aucune dépendance à l'heure dans le moteur »
et la neutralité restent entières.

Aucune mesure n'existe aujourd'hui sur téléphone. La prévision d'ensemble n'a pas encore été mesurée dans le
navigateur (`perf/historique.jsonl` : « non mesurable ici »). Les chiffres du point 1.2 sont donc des
**estimations**, que la tâche J1-DIF-PERF remplace par des mesures.

## Décision

### 1. Mobile (A3)

1.1. **Un seul moteur, un seul build.**
- Le téléphone charge le même build public et le même `.wasm`, octet pour octet. Il n'existe ni build mobile ni
  règle mobile.
- `Hote` reçoit un membre `profil: "large" | "mobile"`, fixé une fois au démarrage :
  `matchMedia("(pointer: coarse) and (hover: none)")` ou une largeur de fenêtre inférieure à 1 024 px CSS. On ne lit
  jamais le user agent.
- Le profil règle trois choses : la mise en page, le nombre de Workers de prévision (point 1.4) et l'ordre des
  calculs d'arrière-plan (point 1.5). **Il ne change aucun résultat.**
- Les sauvegardes, les codes de partie et les liens de défi sont les mêmes sur les deux profils. Une partie
  commencée sur téléphone se continue sur ordinateur par l'export `.sav`.
- **Un ensemble de commandes réduit sur mobile** (« décisions simples », ADR 0006, point 28.3) est une décision
  d'interface du directeur de jeu et de l'ux-designer. Architecture : c'est une liste en données, identique pour
  toutes les voies, relue par `neutralite`. Le moteur accepte toujours toutes les commandes.

1.2. **Estimation des temps sur téléphone** (non mesurée, à remplacer par J1-DIF-PERF).

Méthode : les temps de la machine de référence (ADR 0003, A4a-18 et A4b ; `perf/historique.jsonl`) sont multipliés
par un rapport de vitesse en WebAssembly sur un seul fil :
- **iPhone récent** (A15 à A18, Safari iOS 17 ou plus récent) : 1 à 1,5 fois plus lent que le cœur performant du
  i5-13500H ;
- **Android de milieu de gamme** (grands cœurs Cortex-A78 ou A715 à environ 2,5 GHz, par exemple Exynos 1380 ou
  Snapdragon 7 Gen 1) : 2,5 à 3,5 fois plus lent sur un grand cœur, 8 à 10 fois sur un petit.

`T_q` est le trimestre de membre : 4 ms en phase B, au plus 6 ms au budget de J1-C1, 8 à 12 ms en phase C.

| Mesure | Bureau (référence) | iPhone récent | Android milieu de gamme | Seuil (design §6.4.3, `50-moteur.md`) |
| --- | --- | --- | --- | --- |
| Pas mensuel sans ensemble | 4,4 ms mesurés au J0 ; budget 20 ms | 4 à 30 ms | 11 à 70 ms | 50 ms (cible finale) |
| Pas complet, estimations provisoires comprises | 0,15 à 0,7 s | 0,15 à 1 s | 0,4 à 2,5 s | 1 s visé, 3 s de défaut |
| Prévision `Ans3` (360 `T_q`), `T_q` du budget C1, K = 1 | 2,2 s | 2,2 à 3,2 s | 5,4 à 7,6 s | 2 s visé, 5 s de défaut |
| Prévision `Ans3`, K = 2 | 1,1 s | 1,1 à 1,6 s | 2,7 à 3,8 s | id. |
| Prévision `Ans3`, phase C (`T_q` = 12 ms), K = 2 | 2,2 s | 2,2 à 3,2 s | 5,4 à 7,6 s | id. |
| Prévision `Ans3`, phase C, K = 4 (Android : 2 grands et 2 petits cœurs) | 1,1 s | sans objet | 4 à 5,6 s | id. |
| Projection `Ans10` (1 200 `T_q`), budget C1, K = 2 | 3,6 s | 3,6 à 5,4 s | 9 à 12,6 s | 20 s de défaut |
| Mémoire de la page, K = 2 | 312 Mo de navigateur mesurés au J0 sous Chromium | 125 à 300 Mo | 125 à 300 Mo | 300 Mo (J1) |

Détail de la mémoire estimée :
- Worker moteur : 20 à 40 Mo. Une instance mesurait 9,7 Mo de mémoire linéaire au J0 ; le J1 y ajoute le cœur
  macro, les conseillers et le cache de prévision.
- Chaque Worker de prévision : 15 à 35 Mo. Il tient sa copie du contexte (472 ko sérialisés, population de 5 000
  foyers comprise, désérialisée en 1 à 3 Mo) et les résultats de référence de ses membres.
- Tas JavaScript de chaque Worker : 5 à 10 Mo.
- Fil principal : 60 à 150 Mo (Preact, carte, DOM). Un canvas plein écran à une densité de 3 pixels par point
  occupe environ 12 Mo.
- La carte de fin, le temps de sa génération : 5 Mo pour le carré, 8 Mo pour le vertical.

**Lecture.**
- L'iPhone tient tous les seuils avec K = 2.
- L'Android de milieu de gamme tient la phase C1 avec K = 2. En phase C, il dépasse le seuil de 5 s de la
  prévision `Ans3` avec K = 2, et l'approche avec K = 4.
- Le pas complet d'un mois de fin de trimestre peut y atteindre 2,5 s. C'est sous le seuil de 3 s, mais au-dessus
  de la seconde visée.

1.3. **Ce qui tient sur Safari iOS** (iOS 17 et plus récent ; sur iOS, tous les navigateurs utilisent WebKit).

| Besoin | Verdict | Réserve |
| --- | --- | --- |
| WebAssembly, `instantiateStreaming`, Workers de module | **tient** (Safari 15 et plus) | — |
| Plusieurs instances WASM dans K + 1 Workers | **probable** | Toutes les instances vivent dans le même processus de contenu. Chacune réserve un grand espace virtuel. Des erreurs `RangeError: Out of memory` à la création de mémoires WASM ont été signalées sur iOS. Parade : un maximum de mémoire fixé au build (point 1.6) et un essai sur un vrai iPhone (J1-DIF-PERF). |
| Transmettre un `WebAssembly.Module` compilé aux Workers | **tient** | On compile une fois et on transmet le module, au lieu de compiler K + 1 fois. |
| CSP `'wasm-unsafe-eval'` | **tient** (Safari 16 et plus, à confirmer par `veille`) | — |
| Mémoire | **tient** si la page reste sous 300 Mo | Safari ne publie pas sa limite. Au-delà, iOS tue l'onglet, qui se recharge : la reprise passe par la sauvegarde automatique (ADR 0007, point 2.3). |
| `navigator.hardwareConcurrency` | **non fiable** | Il ne distingue pas les cœurs performants des cœurs économes. On ne l'utilise pas sur mobile (point 1.4). |
| IndexedDB | **tient** | Safari efface le stockage d'un site après 7 jours d'usage du navigateur sans visite de ce site, sauf pour une application ajoutée à l'écran d'accueil (à confirmer par `veille`). Le menu propose déjà l'export (ADR 0007, point 2.4). |
| `navigator.storage.persist()` | **incertain** (Safari 17) | Le refus est déjà traité (ADR 0007, point 2.4). |
| Onglet en arrière-plan | **suspendu** | Les Workers s'arrêtent, puis reprennent au retour. Si iOS tue l'onglet, on reprend à la dernière sauvegarde (point 1.5). |

Sur Chrome pour Android, rien ne bloque. La mémoire de l'appareil (`navigator.deviceMemory`) y est lisible, mais on
ne s'en sert pas : le profil suffit.

1.4. **Nombre de Workers de prévision.**
- K ne change aucun résultat : l'égalité « parallèle = séquentiel » est testée au bit près pour K = 1, 2 et 4
  (ADR 0003, A4a-19). C'est donc un réglage de performance, libre.
- **Profil `mobile` : K = 2, fixe.** Sur les deux plateformes, deux cœurs rapides existent toujours.
  - K = 1 est **refusé** : sur Android, il dépasse le seuil de 5 s dès la phase C1.
  - K = 3 ou 4 ne viennent que si J1-DIF-PERF mesure un gain sans dépasser la mémoire.
  - `dev-perf` peut changer la valeur de K du profil mobile sur mesures, sans amender cet ADR, puisque le résultat
    ne change pas. Il la consigne dans `perf/historique.jsonl`.
- Profil `large` : la formule de l'ADR 0003 ne change pas.

1.5. **Ordre des calculs sur mobile** (sans changement de résultat).
- La projection `Ans10` est calculée à la demande seulement, jamais d'avance.
- Les options de carte de décret sont prévues quand la carte est affichée, pas avant.
- La colonne à 1 an s'affiche d'abord, puis celle à 3 ans (repli 3 d'A4a-18, appliqué d'office).
- Au passage à `visibilitychange = hidden`, si des commandes ont été validées depuis la dernière sauvegarde
  automatique, l'hôte en demande une. C'est un meilleur effort : si iOS tue l'onglet avant la fin de l'écriture,
  la perte reste bornée aux commandes du mois en cours (ADR 0007, point 2.3).

1.6. **Ensemble réduit : refusé.**
- Réduire `M` sous 30 changerait les bandes, donc le résultat. `M` est lu dans les réglages du paquet : le
  changer changerait aussi `empreinte_donnees`, et les sauvegardes comme les défis deviendraient incompatibles
  entre téléphone et ordinateur.
- C'est déjà interdit par A4a-18 (« jamais de repli par réduction de `M` en dessous de 30 »). Cet ADR ne rouvre pas
  la question.
- **Maximum de mémoire WASM** fixé au build (256 Mio par instance, valeur que `dev-perf` ajuste) :
  - une allocation folle échoue proprement, par une `RuntimeError`, au lieu de faire tuer l'onglet ;
  - elle suit alors le chemin `MOTEUR_ARRETE` (ADR 0007, point 5.1) ;
  - ce réglage ne change ni le code exécuté ni l'empreinte.

  C'est le seul point qui touche la chaîne de build du moteur (`dev-moteur` et `devops`).

1.7. **Déterminisme sur mobile.**
- Le WebAssembly calcule en flottants IEEE sans contraction en FMA, et le moteur prend ses fonctions mathématiques
  dans `libm` (D6). Le résultat est donc le même sur ARM et sur x86. La seule différence permise par la norme porte
  sur les bits des NaN, et un NaN dans l'état est déjà une erreur (`CALCUL_NUMERIQUE`).
- Deux conditions à tenir :
  - **aucune instruction `relaxed-simd`** dans le `.wasm`, puisque ses résultats dépendent de la machine. Un
    contrôle de la CI le vérifie ;
  - aucun calcul de jeu dans le JavaScript (D6, inchangé).
- **Contrôles**, du moins coûteux au plus fidèle :
  1. **Playwright, profils `chromium-mobile` (Pixel 7) et `webkit-mobile` (iPhone 15)**, à chaque PR qui touche
     `engine/` ou `web/`. Lancés en profil `mobile` avec K = 2 : `banc_math`, partie de référence de 13 mois et
     empreinte de prévision, identiques à la référence. Ce contrôle vérifie le profil, la mise en page et les
     gestes tactiles. Il **ne vérifie pas** le code machine ARM, car l'émulation utilise le moteur de bureau.
  2. **Tâche `macos-latest` (Apple Silicon, arm64)** : le même banc sous WebKit et Chromium. C'est en CI ce qu'il y a
     de plus proche de JavaScriptCore sur iOS et de V8 sur Android ARM64. Elle tourne la nuit, et sur les PR qui
     touchent `engine/` ou `web/src/moteur/`.
  3. **Campagne sur appareils réels**, avant chaque version publique et **bloquante pour elle** :
     - le `banc.html` du build de test, servi sur le réseau local, ouvert sur les deux téléphones de référence ;
     - empreintes identiques à la référence ;
     - résultats dans `perf/historique.jsonl`.

     Ce n'est pas un test de `make test` : la règle « aucun appel réseau dans les tests » est respectée.

1.8. **Critères « la partie complète tient sur mobile »**, jugés pour chaque plateforme (iOS, Android) sur son
téléphone de référence :
- banc de déterminisme identique (point 1.7, contrôle 3) ;
- prévision `Ans3` au plus 5 s au 95e centile, avec le K retenu ;
- pas complet au plus 3 s au 95e centile ;
- partie de 12 mois sans onglet tué, et mémoire de pointe au plus 300 Mo ;
- sauvegarde automatique, reprise après un onglet tué, et export ;
- temps avant interaction au plus 5 s sur un réseau 4G simulé (3 Mo compressés).

1.9. **Repli, plateforme par plateforme, si un critère du point 1.8 échoue : l'écran d'accueil mobile.**
- **Contenu** :
  - présentation du jeu, images statiques du build ;
  - **« Envoie-toi le lien pour jouer sur ordinateur »** : `Hote.partage.partager({url})`, c'est-à-dire la feuille de
    partage du système, que le joueur adresse lui-même à son courriel ou à sa messagerie ;
  - « Copier le lien » quand le partage natif manque ;
  - un lien discret « Essayer quand même », car rien n'est bloqué (même règle que l'ADR 0007, point 4.3).
- **Aucune collecte** : ni champ d'adresse, ni envoi, ni stockage. L'URL partagée est l'adresse de la version, plus
  le fragment de défi s'il y en a un.
- **Un lien de défi ouvert sur cet écran garde son fragment.** L'ami se renvoie le même défi.
- **Cet écran se construit en premier**, avant l'adaptation du jeu complet. Il assure la sortie publique quoi que
  mesure J1-DIF-PERF. Il sert aussi aux navigateurs non pris en charge (ADR 0007, point 4.2).

### 2. Carte de fin partageable (A1)

2.1. **Deux étapes, séparées.**
- **`modeleCarte(entree) → ModeleCarte`** est une fonction pure (`web/src/partage/carte/modele.ts`). Elle rend du
  JSON : les textes déjà résolus par clés de traduction (ADR 0008), les nombres déjà mis en forme, le code de
  partie et le format. Même partie et même langue donnent le même modèle, au caractère près. C'est ce que les
  tests comparent.
- **`dessinerCarte(modele, format) → Promise<Blob>`** dessine dans un `<canvas>` du fil principal et l'encode en PNG
  par `toBlob`. On n'utilise pas `OffscreenCanvas` : sa prise en charge en 2D est récente sur Safari, et il n'est pas
  nécessaire ici.
- **Formats** : carré de 1 080 × 1 080 et vertical de 1 080 × 1 920 (9:16).

2.2. **Entrées permises, liste fermée** (type `EntreeCarte`).
- `VueJoueur` du dernier mois : publications publiées, ressources, mois, issue.
- Le journal (`journal`).
- Les fragments de texte du build.
- Le code de partie (point 3.1).
- Le bilan déclaré d'un défi (point 3.4), s'il y en a un.

**Exclus, même après la révélation** :
- `revelation` (`theta`, `z`, quantiles) ;
- `ecartReelStatuQuo` ;
- toute donnée du monde caché.

Raison technique : la carte voyage avec le lien de défi, et l'ami rejoue **le même monde**. Révéler le monde gâcherait
le défi. Un test et une règle eslint (`no-restricted-imports` sur l'accès à la révélation depuis
`web/src/partage/**`) l'imposent.

Le choix des 2 ou 3 événements marquants et de la phrase d'accroche suit une règle déterministe, écrite en données
par le directeur de jeu. Elle ne tire aucun aléa : la même partie donne la même carte. La famille politique et la
voie ne sont pas dans les entrées par défaut ; les ajouter relève du directeur de jeu, avec l'avis de `neutralite`.

2.3. **Polices embarquées.**
- Une ou deux polices sous licence libre (OFL ou équivalent, validée par `conformite`), choisies par
  `directeur-artistique`. Elles sont réduites au latin étendu, au format `woff2`, hachées par Vite, et servies par
  `font-src 'self'`.
- Budget : au plus 150 ko en tout, dans les 3 Mo.
- Avant de dessiner, `document.fonts.load()` est attendu pour chaque graisse utilisée. Si une police manque, la carte
  n'est pas générée et un message le dit. **Jamais de police du système en repli**, car la mise en page changerait.
- **Même mise en page partout, pas les mêmes pixels** : le lissage des glyphes diffère d'un système à l'autre.
  - Les boîtes de texte sont fixes.
  - La longueur maximale de chaque fragment de carte est contrôlée par le schéma du contenu, dans `make check`.
  - Une coupure par points de suspension sert de dernier recours.
- Les tests visuels comparent chaque projet Playwright à sa propre image de référence, avec une tolérance
  (point 5, `qa`).

2.4. **Génération anticipée, à cause des gestes du joueur.**
- Safari n'accepte `navigator.share` et `navigator.clipboard.write` que pendant le geste du joueur. Les PNG sont
  donc **générés dès l'ouverture de l'écran de fin** et gardés en mémoire.
- Le clic sur « Partager » appelle le partage sans attendre.
- Pour la copie, on passe un `ClipboardItem` construit dans le geste, avec la promesse du PNG (forme exigée par
  Safari).
- Après usage, chaque canvas est remis à 0 × 0, car iOS plafonne la mémoire totale des canvas.

2.5. **Trois actions, selon les capacités détectées** (`Hote.partage.capacites()`, point 4.1).

| Action | Web, ordinateur | Web, téléphone | Bureau |
| --- | --- | --- | --- |
| Télécharger | `fichiers.exporter` (`Blob` et `download`) | id. ; sur iOS, le fichier va dans Fichiers | boîte de dialogue native |
| Copier l'image | `clipboard.write` en `image/png` si disponible | id. | presse-papiers natif |
| Partager | `navigator.share({files})` si `canShare` le permet | feuille de partage du système | absent |

Un bouton dont la capacité manque n'est pas affiché.

2.6. **Aucune requête réseau.**
- Les polices sont des actifs du build, chargés au démarrage.
- La génération, la copie et le partage n'appellent pas le réseau.
- Un test Playwright vérifie qu'aucune requête ne part pendant le parcours de partage.
- Un QR code du lien est possible : une bibliothèque MIT d'environ 20 ko, calculée localement. C'est un choix du
  directeur artistique, pas une exigence.

### 3. Lien « fais mieux que moi » (A2)

3.1. **Code de partie** : `<S>-<N>-<GGGG>-<GGGG>`, par exemple `B28-7-0000-01ZB`.
- `S` : code du scénario, pris dans une liste fermée du build (`web/src/partage/scenarios.ts`). Exemple : `B28`
  pour `budget2028`.
- `N` : la version du build, celle de `/v/N/` (ADR 0007, point 3.1). Elle désigne un seul paquet de données, donc
  « la version du paquet ».
- La graine suit le texte canonique de D5.
- La saisie à la main est tolérante : casse, espaces, et la graine passe par `normaliserGraine`. L'affichage est
  toujours canonique.

3.2. **Lien** : `<site>/v/<N>/#/defi/<code>[/<bilan>]`.
- `<site>` est une constante du build, comme les autres URL de `web/src/hote/liens.ts`.
- **Tout est dans le fragment**, que le navigateur n'envoie jamais au serveur ni dans l'en-tête `Referer`. Les
  robots d'aperçu des messageries reçoivent l'URL sans fragment.
- Le lien vise directement `/v/N/`, qui est immuable. **L'ami joue donc le même jeu par construction**, quelle que
  soit la version courante.
- La page racine `/` doit garder le fragment quand elle redirige vers `/v/<courante>/`. C'est une redirection en
  JavaScript, `location.replace(cible + location.hash)`, avec un lien `<noscript>` (amende ADR 0007, point 3.1).

3.3. **Règle de compatibilité.**
- Une version `M` joue un code de version `N` si et seulement si les deux versions ont **le même `.wasm`** (champ
  `wasm` : nom haché du fichier) **et la même `empreinte_donnees`**. Même fonction pure et mêmes données donnent le
  même jeu.
- Chaque build embarque `versions-anterieures.json` : un instantané de `versions.json` pour les versions de 1 à
  lui-même, figées et donc exactes. La compatibilité se juge **sans réseau**.

| Cas | Web | Bureau |
| --- | --- | --- |
| `N = M` | on joue | on joue |
| `N < M` et compatible | on joue ici, sans message | on joue |
| `N < M` et incompatible | on propose « Ouvrir la version N » (navigation vers `/v/N/#/defi/…`) | message : « Ce défi vient de la version N : ouvrez-le sur le web », lien `defi` (point 4.1) |
| `N > M` | on navigue vers `/v/N/` (une version plus récente existe) | message : « Mettez le jeu à jour ou ouvrez le défi sur le web » |
| `N` inconnu, ou version retirée | message `demo.fin.code.autre_version`, puis on propose la version courante, **étiquetée « autre monde possible »** | id. |

- **Rétention** : aucune `/v/N/` n'est retirée (amende ADR 0007, point 3.3, où ce n'était qu'une pratique).
- Une version retirée pour une raison juridique ou de sécurité est remplacée par une page qui l'annonce. Le défi suit
  alors la dernière ligne du tableau.
- **Bureau** : chaque build de bureau est construit depuis une version web publiée, avec le même `N`. Ses liens
  pointent vers la version web.

3.4. **Bilan de l'auteur dans le lien : facultatif, déclaré, liste fermée.**
- **Contenu** :
  - l'issue (mois 12 atteint ou défaite K1) et le mois atteint ;
  - au plus 6 indicateurs publics, lus dans les **publications publiées** de `VueJoueur` au dernier mois.

  La liste des indicateurs est fixée par le directeur de jeu, dans l'ordre de `BILAN_V1`
  (`web/src/partage/bilan.ts`). Chaque identifiant vient du tableau des variables publiées de
  `DATA_CONTRACTS.md` ou des ressources de `VueJoueur`.
- **Rien d'autre** : ni nom, ni texte libre, ni famille, ni voie, ni levier, ni journal, ni donnée du monde caché.
- **Codage** : des entiers bornés, une version de schéma, un contrôle, l'alphabet de Crockford, une longueur exacte
  (format au `DATA_CONTRACTS.md`, section « Hôte »). Changer la liste crée une version `2`, et la version `1` reste
  lisible.
- **« Déclaré »** :
  - sans serveur, on ne peut pas prouver ce bilan. L'interface l'affiche comme « bilan annoncé par le lien » ;
  - elle le montre seulement à l'écran de fin de l'ami, jamais avant la partie ;
  - un bilan vérifiable par rejeu du journal de l'auteur est possible plus tard, mais le lien deviendrait long et
    porterait les choix politiques de l'auteur. C'est renvoyé à la roadmap (J2), et ce n'est pas décidé ici.

3.5. **Une URL ne transporte rien d'autre que le jeu.**
- Le fragment est lu par **une seule fonction**, `lireLienDefi(hash)`, avec une grammaire exacte (`DATA_CONTRACTS.md`)
  et une longueur bornée à 80 caractères.
- Tout écart (caractère, champ en trop, longueur, contrôle, borne d'un entier, scénario inconnu) fait rejeter le lien
  en entier. Un message fixe s'affiche, **sans jamais reprendre le contenu de l'URL**.
- Rien de l'URL n'est affiché tel quel. On affiche des nombres décodés puis remis en forme par notre code, et le code
  canonique recomposé.
- L'alphabet de Crockford, sans `U`, empêche d'écrire des mots lisibles dans le code.
- Rien de l'URL n'est passé à `liens.ouvrir`, à `innerHTML`, au moteur (sauf la graine, après `normaliserGraine`) ni
  au réseau.
- Rien n'est stocké, sauf le code canonique et le bilan décodé, dans l'en-tête de la sauvegarde et le classement
  local.
- Après lecture, `history.replaceState` remplace le fragment par sa forme canonique.

3.6. **Neutralité, à trancher par le directeur de jeu et `neutralite`.** « Mieux » suppose un ordre entre deux bilans
macroéconomiques. Or « moins de dette » ou « moins de chômage » n'est pas un mieux neutre. Recommandation de
l'architecte :
- la comparaison montre les deux bilans côte à côte, **sans verdict** ;
- ou elle juge selon les ambitions que **chaque joueur** s'est fixées.

Le même point vaut pour le classement local du défi hebdomadaire (point 4.3).

### 4. Hôte, défi hebdomadaire et défis prédéfinis (A5)

4.1. **Membres ajoutés à `Hote`** (contrat de référence ; complète l'ADR 0007, point 1).

```ts
export interface Hote {
  // … membres de l'ADR 0007 …
  readonly profil: "large" | "mobile";                       // point 1.1, fixé au démarrage
  readonly partage: Partage;                                 // point 2.5
  readonly horloge: { semaineIsoUtc(): SemaineIso };         // point 4.2 ; injectable dans les tests
}

export interface Partage {
  capacites(): { copierImage: boolean; copierTexte: boolean; partagerFichiers: boolean; partagerLien: boolean };
  copierImage(png: Promise<Blob>): Promise<"fait" | "refuse" | "indisponible">;   // appelé dans le geste
  copierTexte(texte: string): Promise<"fait" | "refuse" | "indisponible">;
  partager(contenu: { fichiers?: File[]; titre?: string; texte?: string; url?: string })
    : Promise<"fait" | "annule" | "indisponible">;                                   // appelé dans le geste
}
```

- `LienId` gagne `defi`. `liens.ouvrir("defi", code)` n'accepte qu'un `CodeDefi`, c'est-à-dire un type produit
  seulement par `lireLienDefi` ou `codeDePartie`, jamais une chaîne libre. L'URL est construite depuis la constante
  `<site>` (amende ADR 0007, point 1.2).
- `EnteteSauvegarde` gagne `defi: {code, bilan_annonce, semaine} | null`. C'est l'hôte qui le tient, hors du fichier
  du moteur (ADR 0007, point 2.2) : la comparaison survit à un rechargement.
- IndexedDB passe en version 2 et ajoute le magasin `defis` : classement local, de clé `code` (ou `code` et
  `semaine`), avec le meilleur bilan, le nombre d'essais et une date lue par l'hôte. Rien n'est envoyé.

4.2. **Graine hebdomadaire, sans serveur.**
- `semaine` est la semaine ISO 8601 de la date **UTC**, au format `AAAA-Wss` (par exemple `2027-W19`). Elle est
  calculée par un algorithme entier, sans `Intl`, et la même pour tous les joueurs à la même heure.
- `graine = 40 premiers bits, gros-boutistes, de SHA-256("france2027 defi hebdo v1\n" + scenario + "\n" + semaine)`.
  Le scénario est l'identifiant long, `budget2028`. Le calcul passe par `crypto.subtle.digest`, disponible dans un
  contexte sécurisé : HTTPS, `localhost`, protocole de Tauri, et Node 22 pour vitest.
- Vecteurs de test (calculés par `hashlib` de Python ; les tests de vitest et de `tests/tools` les reprennent) :

| Date UTC | Semaine | Graine |
| --- | --- | --- |
| 2026-12-28, 2026-12-31, 2027-01-01, 2027-01-03 | `2026-W53` | `FH4B-M7XJ` |
| 2027-01-04 | `2027-W01` | `G4EX-9X8G` |
| 2027-05-10 | `2027-W19` | `Y47R-2GES` |
| 2027-06-14 | `2027-W24` | `4K7R-Z2Q9` |

- **Cela ne viole pas la règle « aucune dépendance à l'heure dans le moteur ».**
  - La date est lue par l'hôte, par `Hote.horloge`, le seul accès à la date pour un usage de jeu.
  - L'hôte en tire une graine, qui entre dans le moteur comme n'importe quelle autre graine.
  - Le moteur reste `f(état, commandes, paramètres, graine)`. La sauvegarde ne porte que la graine, et le rejeu ne
    lit jamais la date.
  - Le module vit hors de `web/src/moteur/` (`web/src/partage/hebdo.ts`). La règle eslint de D6 y reste
    inchangée.
- Un joueur qui avance l'horloge de son appareil joue la semaine suivante en avance. C'est sans effet : le
  classement est local.
- **Aucune sélection de graine** : la graine est une fonction de la semaine, sans intervention humaine. Choisir des
  mondes serait un choix éditorial.
- Un défi hebdomadaire se joue sur la version courante. Le partager produit un lien ordinaire (point 3), qui porte
  `N`.

4.3. **Défis prédéfinis.**
- Même règle de graine, avec l'étiquette `"france2027 defi predefini v1\n" + scenario + "\n" + id_defi`. Aucune
  graine n'est choisie à la main.
- Les objectifs sont des données, relues par `neutralite`. L'hôte les évalue sur `VueJoueur` et le journal
  seulement.
- Score et classement : voir le point 3.6.

### 5. Télémétrie (amende l'ADR 0007, point 6.3, sous réserve de la revue de `neutralite` et `conformite`)

Ajouts proposés :
- l'enveloppe gagne `profil` (`large` ou `mobile`) ;
- l'événement `carte_partagee` (`t`, `format` ∈ {`carre`, `vertical`}, `moyen` ∈ {`telecharger`, `copier`,
  `partager`}) ;
- l'événement `defi_ouvert` (`t`, `compatible` booléen, `nature` ∈ {`lien`, `hebdo`, `predefini`}).

Ni le code, ni la graine, ni le bilan, ni la semaine : le test des noms interdits (`graine`, `scenario`…) reste
inchangé.

### 6. Amendements à l'ADR 0007

| Point de l'ADR 0007 | Changement |
| --- | --- |
| 1 | Membres `profil`, `partage` et `horloge` (point 4.1) |
| 1.2 | `LienId` gagne `defi`, paramétré par un `CodeDefi` |
| 2.1 | IndexedDB version 2, magasin `defis` |
| 2.2 | `EnteteSauvegarde.defi` |
| 2.3 | Sauvegarde de meilleur effort à `visibilitychange = hidden` sur mobile (point 1.5) |
| 3.1 | La redirection racine garde le fragment |
| 3.3 | `versions.json` gagne `wasm` ; aucune `/v/N/` n'est retirée ; `versions-anterieures.json` est embarqué |
| 4.1 | Pris en charge, en plus : Safari iOS et iPadOS 17 et plus récents, les deux dernières versions de Chrome pour Android |
| 4.3 | Remplacé par le point 1 de cet ADR : le message « se joue sur ordinateur » disparaît au profit du profil `mobile`, ou de l'écran d'accueil mobile (point 1.9) si la plateforme ne tient pas |
| 6.3 | Point 5 |
| 7.2 | CSP : `img-src 'self' data: blob:`, pour l'aperçu des cartes générées. Rien d'autre ne change : ni `connect-src` ni `font-src` |

### 7. Amendements à d'autres documents (le propriétaire les reporte ; cet ADR fait foi en attendant)

- **`docs/spec/50-moteur.md`** (manager), budget de performance. Ajouter une colonne « Téléphone de référence » :
  - pas mensuel au plus 50 ms ;
  - pas complet au plus 3 s au 95e centile ;
  - prévision `Ans3` au plus 5 s ;
  - mémoire au plus 300 Mo ;
  - temps avant interaction au plus 5 s en 4G simulée.
- **`perf/machine_reference.yaml`** (`dev-perf`) : décrire les deux téléphones de référence, un Android de milieu de
  gamme de 2024-2025 et un iPhone sous iOS 17 ou plus récent. Leur choix et leur achat relèvent de l'humain.
- **`docs/spec/design-annexes/j1-perimetre-demo.md` §7.3** (directeur de jeu) : la puce « Le lien ne transmet rien »
  vise le lien Steam et reste vraie. Le lien de défi est un objet distinct (point 3), qui porte la graine **dans
  le fragment**, à la demande du joueur. Préciser la puce pour éviter la contradiction apparente.

## Alternatives écartées

- **Build mobile séparé**, ou moteur allégé sur mobile : deux moteurs, deux empreintes, des défis incompatibles.
  C'est contraire à « un seul moteur ».
- **Ensemble réduit sur mobile** : point 1.6.
- **K = 1 sur mobile** : point 1.4.
- **Carte rendue par un serveur** (image Open Graph dynamique) : réseau, serveur, et données de partie envoyées.
- **SVG converti en PNG par `<img>` et `drawImage`** : les polices d'un SVG chargé comme image ne sont pas celles
  du document. Il faudrait les incorporer en base64 dans chaque SVG, et Safari garde des cas de canvas « souillé ».
  Le dessin direct dans un canvas est plus simple.
- **Texte converti en tracés** (polices analysées par une bibliothèque) : pixels presque identiques partout, mais
  une centaine de ko de bibliothèque. Le gain n'est pas visible.
- **Bilan dans la partie « requête » de l'URL** (`?b=…`) : il serait envoyé au serveur et écrit dans ses journaux.
- **Graine hebdomadaire publiée dans `versions.json`, ou lue sur un serveur** : un appel réseau, et quelqu'un qui
  choisit les mondes. La dérivation par la date suffit.
- **Graine hebdomadaire dérivée dans le moteur** (fonction BLAKE3 exposée) : elle changerait l'API du moteur pour un
  calcul que SHA-256, dans l'hôte et en Python, fait aussi bien.
- **Semaine à l'heure de Paris** : il faudrait la base des fuseaux d'`Intl`, avec un résultat qui peut varier selon
  le navigateur près des changements d'heure. L'UTC est le même pour tous.

## Conséquences et tâches

Préalables, hors du découpage demandé :
- `directeur-jeu` et `ux-designer` : périmètre des « décisions simples » sur mobile, contenu de la carte, liste
  `BILAN_V1`, règle des événements marquants, réponse au point 3.6 ;
- `directeur-artistique` : polices et gabarits des deux formats ;
- `conformite` : licence des polices ;
- `neutralite` : points 2.2, 3.6 et 4.3 ;
- `veille` : vérifier les faits marqués « à confirmer » au point 1.3, sur la version courante de Safari iOS.

| Tâche | Agent | Contenu | Critères d'acceptation | Dépend de |
| --- | --- | --- | --- | --- |
| **J1-DIF-1** | `dev-interface` | **Écran d'accueil mobile (point 1.9) en premier** ; `Hote.profil`, `Hote.partage`, `Hote.horloge` (web, et bouchons pour le bureau) ; K = 2 en profil mobile ; ordre des calculs du point 1.5 ; sauvegarde à `visibilitychange` ; `WebAssembly.Module` compilé une fois et transmis aux Workers | vitest : profil, capacités simulées, horloge injectée ; même empreinte et même `Prevision` en profil `mobile` et `large` ; aucun `Date` hors de `Hote.horloge` pour un usage de jeu ; `make test` et `make lint` verts | J1-HOTE-1 |
| **J1-DIF-2** | `dev-interface` | `web/src/partage/` : `code.ts` (code de partie, `lireLienDefi`, compatibilité avec `versions-anterieures.json`), `bilan.ts` (codage du point 3.4), `hebdo.ts` (semaine ISO et graines) ; route `#/defi/` ; `EnteteSauvegarde.defi` ; magasin `defis` | vecteurs du point 4.2 ; aller-retour code, lien et bilan ; fuzz de `lireLienDefi` (10 000 chaînes aléatoires ou mutées : aucune exception, aucun rendu du contenu, rejet de tout écart) ; tableau du point 3.3 couvert cas par cas | J1-DIF-1 ; `BILAN_V1` du directeur de jeu |
| **J1-DIF-3** | `dev-interface` | `web/src/partage/carte/` : `modeleCarte` pur, `dessinerCarte` aux deux formats, génération anticipée, trois actions, polices | `modeleCarte` : instantanés JSON ; règle eslint et test : aucun accès à la révélation depuis `partage/` ; canvas libérés ; génération du vertical en moins de 500 ms sur la machine de référence | J1-DIF-1 ; polices ; contenu de la carte |
| **J1-DIF-4** | `devops` | Projets Playwright `chromium-mobile` et `webkit-mobile` ; tâche `macos-latest` arm64 (nuit, et PR sur `engine/` ou `web/src/moteur/`) ; contrôle d'absence de `relaxed-simd` dans le `.wasm` ; maximum de mémoire WASM au build (avec `dev-moteur`) ; champ `wasm` de `versions.json` et `versions-anterieures.json` dans le build ; redirection racine qui garde le fragment ; CSP `blob:` ; polices dans le contrôle des licences ; projet Chromium avec CPU ralenti (CDP) comme signal de régression mobile | CI verte sur les nouveaux projets ; le contrôle `relaxed-simd` échoue sur un `.wasm` piégé ; la redirection racine garde `#/defi/…` (test) ; empreinte inchangée avec le maximum de mémoire | J1-HOTE-2 |
| **J1-DIF-5** | `qa` | Déterminisme en profil mobile (banc, partie de 13 mois, prévision avec K = 1 et 2) sur les projets mobiles et sur arm64 ; défi de bout en bout : deux contextes de navigateur, même code, même empreinte initiale et même empreinte après 13 mois d'un même journal ; compatibilité entre deux builds `N` et `N + 1` simulés ; aucune requête pendant le partage ; tests visuels de la carte par projet, avec tolérance ; URL piégées (HTML, très longues, champ en trop) sans effet visible | Tout identique à la référence ; aucune requête hors du serveur local ; aucun contenu d'URL à l'écran | J1-DIF-2, 3 et 4 |
| **J1-DIF-PERF** | `dev-perf` | Mesures sur les deux téléphones réels : pas, pas complet, `Ans3` avec K = 1 à 4, `Ans10`, mémoire de pointe sur 12 mois, temps avant interaction en 4G simulée, génération de la carte ; facteur de ralentissement du CPU de la CI calibré sur l'Android réel ; K du profil mobile fixé | Tableau du point 1.2 remplacé par des mesures dans `perf/historique.jsonl` ; **verdict « tient » ou « repli », par plateforme, selon les critères du point 1.8**, remis au manager au plus tard le 1er février 2027 (avant le gel du 15 février) | J1-DIF-1 ; téléphones achetés par l'humain |

Ordre de priorité, si le temps manque avant le gel :
1. J1-DIF-1, pour l'écran d'accueil mobile ;
2. J1-DIF-3 ;
3. J1-DIF-2 ;
4. l'adaptation complète du jeu au mobile.

Cet ordre suit celui de l'humain (carte, lien, mobile) tout en gardant le repli qui permet la sortie publique.

## Points pour l'humain

1. **Deux téléphones de référence** : un Android de milieu de gamme récent et un iPhone sous iOS 17 ou plus récent,
   à acheter ou prêter avant mi-janvier. Sans eux, le critère du point 1.8 ne peut pas être jugé, et le mobile reste
   au repli du point 1.9.
2. **Coût de la tâche `macos-latest`** de la CI : les minutes macOS comptent dix fois sur un dépôt privé. Elle est
   limitée à la nuit et aux PR qui touchent le moteur.

## Conditions de révision

- J1-DIF-PERF mesure qu'une plateforme ne tient pas avec K ≤ 4 : repli du point 1.9 pour cette plateforme, sans
  amendement ; un ensemble réduit reste exclu.
- Le directeur de jeu veut une donnée du monde caché sur la carte, ou un champ de plus dans le bilan du lien : il
  faut amender cet ADR, avec la revue de `neutralite`.
- Un bilan vérifiable par rejeu (point 3.4) est demandé : nouvel ADR.
