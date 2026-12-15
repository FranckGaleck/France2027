# La démo sur téléphone (A3) : parcours mobile minimal et repli

- Auteur : `ux-designer` (version du prompt 1), tâche J1-DIF1
- Date : 2026-12-14
- Statut : proposition. Le directeur de jeu valide le périmètre ; `dev-interface` réalise (tâche J1-DIF-1 de
  l'ADR 0010) ; `dev-perf` rend le verdict par plateforme (J1-DIF-PERF).
- Décisions de l'humain : ADR 0006, point 28.3 (**bloquant pour la sortie publique** : le trafic venu de TikTok
  arrive sur téléphone) et point 35 (téléphones de référence).
- **Cadre technique : ADR 0010, point 1** (architecte, accepté le 2026-12-14), qui remplace l'ADR 0007 §4.3. Ce
  document en reprend les conclusions ; en cas d'écart, l'ADR fait foi.
- Sources internes : `docs/ux/j1-parcours.md`, `j1-accessibilite.md`, `j1-chiffres.md`, `j1-carte-de-fin.md`.
- Maquettes : `maquettes/28-mobile-accueil.html` (repli), `29-mobile-parcours.html` (parcours jouable) ;
  capture « avant » : `maquettes/captures/avant-mobile-02-tableau-de-bord.png`.

---

## 1. Point de départ

- **Avant l'ADR 0010** (ADR 0007 §4.3) : sur un pointeur grossier sans survol, ou sous 1 024 px de large, un écran
  plein disait « France2027 se joue sur ordinateur », avec « Continuer quand même ». Derrière, l'interface était
  celle du bureau : barre de 1 280 px, atelier à curseurs, carte en canvas, carnet en colonne de droite.
- **Capture « avant »** (`captures/avant-mobile-02-tableau-de-bord.png`) : la maquette du tableau de bord ouverte
  dans une fenêtre de 390 × 844 px. On voit la date, la première ressource et la colonne de gauche des tuiles ; les
  autres ressources, « Mois suivant », la moitié des onglets, la seconde colonne de tuiles et le carnet sortent de
  l'écran, à droite (défilement horizontal). C'est ce que verrait un visiteur venu de TikTok qui choisit « Continuer
  quand même ».
- **Ce qu'on vise** : un visiteur sur téléphone comprend le jeu, peut **lire** une partie et prendre les
  **décisions simples** ; à défaut, il repart avec le lien pour jouer sur ordinateur et l'envie de le faire.

## 2. Ce que dit l'étude de l'architecte (ADR 0010, point 1)

- **Un seul build, un seul moteur.** Le téléphone charge le même `.wasm`. `Hote.profil` vaut `mobile` sur un pointeur
  grossier sans survol ou sous 1 024 px ; il règle la mise en page, le nombre de Workers de prévision (K = 2) et
  l'ordre des calculs, **jamais un résultat**. Les sauvegardes, les codes et les défis sont les mêmes partout.
- **Estimations, pas encore mesures** : l'iPhone récent tient tous les seuils ; l'Android de milieu de gamme tient
  la phase C1, et approche ou dépasse le seuil de 5 s de la prévision en phase C. L'ensemble reste de 30 membres :
  réduire `M` changerait les bandes, c'est exclu.
- **Verdict par plateforme** (iOS, Android) remis par `dev-perf` (J1-DIF-PERF) **au plus tard le 1er février 2027**,
  sur les téléphones de référence (ADR 0006, point 35), selon les critères de l'ADR 0010, point 1.8 : prévision
  `Ans3` ≤ 5 s et pas complet ≤ 3 s au 95e centile, 12 mois sans onglet tué, mémoire ≤ 300 Mo, temps avant
  interaction ≤ 5 s en 4G simulée.
- **Repli par plateforme** si un critère échoue : l'écran d'accueil mobile (ADR 0010, point 1.9), **construit en
  premier**.

D'où les deux niveaux de ce document :

| Niveau | Quand | Ce que le visiteur obtient |
| --- | --- | --- |
| **M0, accueil mobile** | Toujours construit, avant le gel ; seul niveau sur une plateforme au verdict « repli » | Présentation, « m'envoyer le lien », cartes d'exemple, accueil d'un défi reçu (§6) |
| **M1, jeu en profil mobile** | Sur une plateforme au verdict « tient » | Parcours en une colonne, lecture complète et décisions simples (§3, §4) |

## 3. Parcours mobile minimal (M1)

### 3.1 Forme générale

- **Une colonne**, portrait, de 360 à 430 px CSS. Le paysage est permis (même colonne, plus large) ; rien n'est
  bloqué par l'orientation.
- **En haut** : une barre compacte de 48 px, avec la date (« Octobre 2027 » ; le rang « 5 sur 12 » est en tête de
  l'onglet « Mois ») et les trois ressources en valeurs seules (capital politique, capacité, ordre du jour). Un
  toucher ouvre leur détail en panneau du bas.
- **Sous la barre** (révision J1-UX4, maquette 36) : une ligne de 34 px pour la pastille « Cap » (nom et état) ; un
  toucher ouvre le panneau du cap en feuille du bas. En tête de l'onglet « Mois » : rang du mois et prochain
  rendez-vous, puis « L'année en 4 chiffres » et « Ce qui est en jeu » (`j1-parcours.md` §4.15).
- **En bas, fixe** : la navigation en 4 onglets, et au-dessus le bouton « Mois suivant », pleine largeur, 48 px de
  haut. Il est désactivé, avec sa raison écrite, tant qu'une décision du mois attend (`j1-parcours.md` §3.3).
- **Détails en panneaux du bas** : « Pourquoi ce chiffre ? », fiche d'une région, détail d'une ressource, bandeau
  de coût complet. Fermeture par un bouton « Fermer » visible (pas seulement par un geste).
- **Gestes** : défilement vertical et toucher seulement. Pas de balayage horizontal pour changer d'écran (il se
  confond avec le retour du navigateur), pas d'appui long, pas de pincement nécessaire. Le zoom du navigateur reste
  permis (pas de `user-scalable=no`).
- **Zones sûres** : `env(safe-area-inset-*)` sur la barre du haut et la navigation du bas.
- **Cibles** : 44 × 44 px au moins (au-delà du minimum de 24 px de `j1-accessibilite.md` C6). Texte courant de
  16 px, chiffres des tuiles de 22 px.

### 3.2 Les quatre onglets

| Onglet | Contenu | Écrans du bureau repris |
| --- | --- | --- |
| **Mois** | Rang du mois, résumé en une ligne, pause automatique en tête, tuiles d'indicateurs en une colonne avec leur état et leur bande, agenda des 3 prochains mois | Tableau de bord, agenda |
| **À décider** | File des décisions du mois, une carte par décision, chacune avec son bandeau de coût au-dessus du bouton : carte de décret, événement à choix, demande d'un groupe, vote ou 49.3, nœud prêt à débloquer, texte de juillet, budget en préréglages (§4.2) | Décrets, événements, Parlement, arbres (liste), atelier (préréglages) |
| **Pays** | Carte **en liste** (§4.5), opinion par segment (5 plus fortes variations, puis la liste complète) | Carte, gagnants et perdants (vue courte) |
| **Journal** | Fil chronologique de l'année, publications et faits | Journal |

### 3.3 Table des écrans

| Écran du bureau | Forme sur téléphone | Simplification | Réservé à l'ordinateur |
| --- | --- | --- | --- |
| Lancement (01) | Une colonne : familles en liste (ordre de `j1-perimetre-demo.md` §6.3), objectifs en cases, tutoriel oui ou non, graine | Aucune | — |
| Tableau de bord (02, 03) | Onglet « Mois », tuiles empilées | Bande écrite sous la valeur (« bande 7,3 à 7,8 ») et petit axe de bande pleine largeur | — |
| Pourquoi ce chiffre ? (04) | Panneau du bas | Niveau 1 (ce qui se passe) et niveau 2 (cascade en barres horizontales, une ligne par canal) | Niveau 3 (fiche, paramètres, sources) : lien vers la page Méthode, dans un nouvel onglet |
| Carte (05) | Onglet « Pays », liste des régions | Liste triée, pastille de classe, valeur écrite, état (§4.5) | Carte hexagonale, flux animés, curseur temporel |
| Atelier de loi (06 à 11) | Carte « Budget 2028 » dans « À décider » | **Préréglages** (§4.2) ; prévision lancée automatiquement ; étapes « Peser » et « Déposer » dans la même carte | Composition levier par levier, curseurs, saisie libre d'une valeur, comparaison de deux versions |
| Gagnants et perdants (10) | Dans la carte du budget : les 3 segments qui gagnent le plus et les 3 qui perdent le plus, puis « tout voir » | Pas de graphique en cascade par segment | Tableau complet trié, cascade par segment |
| Parlement (12) | Carte « Vote » dans « À décider » | Hémicycle remplacé par une barre de sièges (pour, indécis, contre) et le décompte écrit ; demandes en liste | Hémicycle dessiné |
| Carte de décret (13) | Carte dans « À décider » | Aucune : 2 à 4 options, déjà adaptées. Les options sont prévues à l'affichage de la carte (ADR 0010, point 1.5) | — |
| Arbres (14) | Liste des nœuds ouverts dans la démo, groupés par arbre, avec coût et délai | Pas de graphe | Vue en arbre |
| Juillet, paire de textes (21) | Carte avec deux choix | Aucune | — |
| Études (22) | Carte « Lancer une étude » dans « À décider » | Aucune | — |
| « À vous » (16) | Écran plein, une colonne | Aucune | — |
| Bilan et révélation (17 à 20) | Écrans empilés ; l'écart à la France tendancielle en cartes par indicateur | Écart observé et projection à 3 ans **avec bande** ; projection à 10 ans **calculée à la demande** (« Calculer la projection à 10 ans »), jamais d'avance (ADR 0010, point 1.5) | — |
| Écran de fin | Une colonne ; « Partager… » (feuille du système) est l'action principale de la carte de fin | — | — |
| Exporter la sauvegarde | Dans le menu, par la feuille de partage (`.sav`) | — | — |
| Réglages, bac à sable | Réglages d'accessibilité seulement | — | Bac à sable (hors démo) |

### 3.4 Tutoriel sur téléphone

Le carnet devient une **carte repliable au-dessus du bouton « Mois suivant »** : la question en cours sur une
ligne ; un toucher l'ouvre (liste des questions, « Où regarder ? », « Passer »). Il ne couvre jamais le contenu et
ne bloque rien (`j1-parcours.md` §5). Les questions qui renvoient à un élément réservé à l'ordinateur (carte
hexagonale, composition d'un levier) ont une variante mobile, à écrire dans `j1-tutoriel.md` (avec M1).

## 4. Les simplifications, en détail

### 4.1 Règle générale

On simplifie la **saisie** et la **mise en forme**, jamais un résultat ni une incertitude. Sur téléphone :
- chaque chiffre garde son état et sa bande (`j1-chiffres.md` §1) : une bande qui ne tient pas en graphique
  s'écrit en texte ;
- chaque action qui coûte garde son bandeau complet au-dessus de son bouton (`j1-parcours.md` §6.1) ;
- le moteur accepte toujours toutes les commandes ; une partie jouée sur téléphone et la même suite de commandes
  sur ordinateur ont la même empreinte (test de J1-DIF-1).

### 4.2 Atelier en préréglages

L'ADR 0010, point 1.1, laisse l'ensemble réduit de commandes au directeur de jeu et à l'ux-designer, sous la forme
d'une **liste en données, identique pour toutes les voies, relue par `neutralite`**. Proposition :

- **Génération mécanique, sans choix éditorial.** La liste des préréglages est produite à partir des leviers
  exposés (`VueJoueur.leviers`, contrôlée en CI) : pour chaque levier ouvert, **deux** préréglages, « +pas » et
  « −pas », de même amplitude. Le pas est une valeur de jeu par levier (`params/jeu/`, `hypothese_de_jeu`,
  `game-designer-equilibrage`), le même dans les deux sens. Une paire indivisible (retraites et patrimoine) est
  proposée entière ou pas du tout, comme au bureau.
- **Libellé descriptif** : « CSG : +0,5 point » et « CSG : −0,5 point », jamais « programme de… », jamais un nom de
  voie ou de famille.
- **Ordre** : celui de la liste des leviers exposés, les deux sens côte à côte, sans mise en avant.
- **Combinaison** : le joueur coche jusqu'à ⟨k⟩ préréglages (au plus un par levier) ; `k` est une valeur de jeu
  (`params/jeu/`), la même pour tous. Le texte se dépose alors comme au bureau ; les coûts et la capacité suivent
  les règles communes.
- **Chiffres** : effet mécanique avec son étiquette sous chaque préréglage coché, puis la prévision des
  conseillers (`en_cours`, puis `prevu` avec bande) dans le bandeau.
- **Plus fin** : une ligne « Régler les leviers un à un : sur ordinateur ». La partie se poursuit sur ordinateur par
  l'export et l'import du `.sav` (ADR 0010, point 1.1 ; pas de nuage).

### 4.3 Pourquoi ce chiffre ?

Niveaux 1 et 2 sur place, niveau 3 vers la page Méthode. La cascade passe en barres horizontales, une ligne par
canal, signe écrit et hachures (`j1-accessibilite.md` K2).

### 4.4 Parlement

Barre de sièges horizontale (pour, indécis, contre), le décompte en chiffres au-dessus, et la bande du décompte
prévu écrite (« 281 voix pour, bande 268 à 294 »). Les groupes en liste, chacun avec sa demande et son coût. Le
tableau des voix s'ouvre au toucher (équivalent texte, L2).

### 4.5 Carte en liste

- Une ligne par région : nom, pastille de la classe de l'échelle (`palette.md` §2 ou §3, avec son motif quand le
  mode « Motifs » est actif, §7), **valeur écrite** et état (« sortie du modèle ») : la couleur n'est jamais seule.
- Tri par valeur (par défaut) ou par nom ; filtre « ce qui a bougé » : les 5 plus fortes variations du mois.
- Phrase de légende obligatoire : « Un écart de moins d'environ ⟨x⟩ entre deux régions n'est pas significatif »
  (`j1-chiffres.md` §4.4).
- La condition §11.4 (aucune ventilation par région des gagnants et perdants) s'applique ici comme au bureau.
- Un toucher ouvre la fiche de la région en panneau du bas.

### 4.6 Temps de réponse (seuils de l'ADR 0010, point 1.8)

| Action | Seuil | Ce que montre l'interface pendant le calcul |
| --- | --- | --- |
| Avance d'un mois (pas complet) | 3 s au 95e centile | Barre « calcul de ⟨mois⟩ en cours », contenu lisible |
| Prévision à 3 ans (30 membres, K = 2) | 5 s au 95e centile | État `en_cours` : un point par tirage ; la colonne à 1 an d'abord, puis celle à 3 ans (ADR 0010, point 1.5) ; le joueur peut fermer la carte et revenir |
| Projection à 10 ans | à la demande seulement, seuil de défaut 20 s | Bouton « Calculer », puis progression |
| Ouverture d'un panneau | 100 ms (cible d'interface) | — |

## 5. Accessibilité sur téléphone

- VoiceOver et TalkBack : mêmes repères que sur ordinateur (L1), onglets du bas en `navigation`, panneaux du bas en
  dialogues non modaux avec titre focalisé à l'ouverture.
- Zoom du navigateur jusqu'à 200 % sans perte d'information ; texte qui suit la taille de police du système.
- `prefers-reduced-motion` respecté (T1) ; aucune vibration.
- Aucune information au survol seul : tout « ? » est un bouton.
- Contrastes : jetons de `palette.md` §4, inchangés.

## 6. M0 : l'accueil mobile (maquette 28)

### 6.1 Quand il s'affiche

En profil `mobile`, au premier chargement. Sur une plateforme au verdict « tient », il propose les deux chemins
(jouer ici, ou m'envoyer le lien) ; sur une plateforme au verdict « repli », il propose le lien en premier et un
lien discret « Essayer quand même » (ADR 0010, point 1.9 : rien n'est bloqué). Il sert aussi aux navigateurs non
pris en charge (ADR 0007, point 4.2), sans le chemin « jouer ici ».

### 6.2 Contenu, dans l'ordre

0. **« Reprendre votre partie (⟨mois⟩) »**, en tête et en action principale, **si une sauvegarde existe dans ce
   navigateur** (révision J1-UX4, passage 0 du panel) ; le reste de l'accueil suit, inchangé. Le mois est lu dans
   la sauvegarde.
1. **Nom du jeu et promesse** en une phrase (`accueil_mobile.promesse`, J1-N10 : « Gouvernez la France pendant un
   an. Le monde est caché ; chaque chiffre dit d'où il vient : source publique ou hypothèse du jeu. »), puis
   **ce que vous ferez**, en trois lignes courtes et concrètes (proposition J1-UX4, fragment
   `accueil_mobile.deroule` à écrire par `narrative-designer` et `marketing`) : « Choisissez votre famille
   politique. · Déposez votre premier texte en juillet ; vos 30 conseillers prévoient, le Parlement vote. · En mai,
   découvrez ce que le monde cachait. »
2. **Aperçu de deux cartes de fin**, étiquetées « Exemples tirés de deux parties de démonstration ». Ce sont de
   **vraies** cartes, images statiques du build, produites par le module de la carte à partir de deux parties
   jouées par des robots **sur la même graine, avec des mesures de sens opposés**. Pas de valeurs inventées ;
   `neutralite` vérifie la paire. Un toucher agrandit une carte.
3. **Action principale, « M'envoyer le lien pour jouer sur ordinateur »** : `Hote.partage.partager({url})`, la
   feuille de partage du système, que le joueur adresse lui-même à sa messagerie, à ses notes ou à son courriel.
   **Le jeu ne demande et ne collecte aucune adresse.** Si le partage natif manque : « Copier le lien », avec le
   retour « Lien copié ».
4. **Sur une plateforme au verdict « tient »** : « Jouer sur ce téléphone », de même poids visuel, avec une ligne
   qui dit ce qui change (« budget en préréglages, carte en liste »). Sinon : lien discret « Essayer quand même »,
   avec la ligne « L'affichage n'est pas adapté à ce téléphone ».
5. **Ce qu'il faut pour jouer**, la sauvegarde d'abord (révision J1-UX4) : « Sauvegarde automatique : reprenez
   quand vous voulez, dans le navigateur où vous jouez. Une année de jeu en plusieurs séances, environ 2 heures en
   tout. Sur ordinateur : un navigateur récent (Chrome, Edge, Firefox, Safari). » La durée reste écrite : la
   cacher serait tromper ; elle vient après la reprise et parle de séances.
6. Lien vers la page Méthode et mentions (« jeu de simulation, partis et personnages fictifs »).
7. Bloc A8 (Steam) seulement si la page existe, en bas, discret (`j1-diffusion-perimetre.md`, A8).

### 6.2 bis Correction du passage 0 (J1-UX4)

Constat du panel (`playtest/panel/2026-12-15-passage-0.md` §4.1, friction 10) : le profil venu de TikTok décroche
vers 0:30, sur « environ 2 heures » et sur l'envoi du lien vers l'ordinateur en action principale (« deux heures,
et pas maintenant »). Corrections proposées, maquette 28 refaite :

| Friction | Correction | Qui écrit |
| --- | --- | --- |
| Promesse abstraite | Promesse de J1-N10, puis « ce que vous ferez » en trois lignes de faits du jeu | `narrative-designer`, `marketing` (`accueil_mobile.deroule`) |
| « Environ 2 heures » lu comme une séance de deux heures | Sauvegarde et reprise d'abord ; « en plusieurs séances » ; durée totale ensuite, jamais retirée | `narrative-designer` (`accueil_mobile.prerequis`) |
| Envoi vers l'ordinateur ressenti comme « pas maintenant » | Libellé tourné vers le joueur : « Garder le lien pour plus tard », aide « Ouvrez-le sur ordinateur quand vous avez un moment » ; même partage natif, aucune adresse collectée. Sur une plateforme « tient », « Jouer sur ce téléphone » garde le même poids | `narrative-designer` (`accueil_mobile.envoyer`, `.envoyer_aide`) |
| Pas de « Reprendre » | « Reprendre votre partie » en tête quand une sauvegarde existe (écran titre de la maquette 01 sur ordinateur) | `dev-interface` |
| Rien à voir avant de partir | Les deux cartes d'exemple restent, juste sous la promesse, agrandies au toucher | — |

Limite dite : la sauvegarde reste dans le navigateur où l'on joue ; le lien envoyé n'emporte pas une partie
commencée sur le téléphone. La ligne de la sauvegarde le dit (« dans le navigateur où vous jouez »).
Mesure : `lien_ouvert` (`envoyer_lien_ordinateur`, `essayer_quand_meme`) et le temps passé sur `accueil_mobile`,
à comparer au passage suivant du panel puis aux testeurs humains.

### 6.3 Arrivée par un lien de défi

Si l'adresse porte un défi (`j1-carte-de-fin.md` §10) : l'accueil dit « Un défi sur ce monde : un ami vous propose
de jouer le même monde ; à la fin, votre carte compare vos deux bilans », **sans montrer le bilan annoncé** (ADR
0010, point 3.4 : seulement à l'écran de fin). Puis « M'envoyer ce défi pour jouer sur ordinateur » : le partage
envoie **la même adresse, fragment compris**, et le défi suit le joueur jusqu'à l'ordinateur.

### 6.4 Ce que l'accueil ne fait jamais

Ni formulaire d'adresse, ni inscription à une liste, ni compteur, ni fenêtre surgissante. Aucun appel réseau
au-delà du chargement des fichiers statiques de la version. « Essayer quand même » reste discret : sur une
plateforme au verdict « repli », il ouvre le jeu en profil `mobile` sans garantie de temps de réponse.

## 7. Télémétrie (ADR 0010, point 5)

- L'enveloppe gagne `profil` (`large` ou `mobile`), proposé par l'ADR 0010 : il suffit à compter les visites sur
  téléphone, sans autre détail sur l'appareil.
- Écrans ajoutés à l'énumération `ecran.nom` : `accueil_mobile`, `defi_accueil`.
- `lien_ouvert` (`LienId`) : ajouter `envoyer_lien_ordinateur` et `essayer_quand_meme`, pour mesurer le repli.
- Le schéma passe en revue par `neutralite` et `conformite`.

## 8. Ce qui tient avant le gel du 15 février

| Élément | Coût | Avant le gel | Sinon |
| --- | --- | --- | --- |
| **M0** : accueil mobile, partage natif du lien, accueil d'un défi reçu (dans J1-DIF-1, premier de l'ordre de l'ADR 0010) | S (2 à 3 jours de `dev-interface`) | **oui** | — |
| M0 : deux cartes d'exemple générées au build à partir de parties de robots | S (1 à 2 jours, après la carte de fin) | oui, si la carte est finie fin janvier | images retirées, l'accueil reste |
| Règles de socle dès B4 : aucune information au survol seul, composants de chiffre qui passent sur une colonne, cibles de 44 px possibles | S (règles de construction, sans écran nouveau) | **oui** (ne rien fermer pour M1) | — |
| **M1** : parcours en une colonne, 4 onglets, préréglages, carte en liste, panneaux du bas | L (12 à 18 jours de `dev-interface`, 3 de `qa`) | **non** | **J1b, avant la sortie publique de mai**, sur chaque plateforme au verdict « tient » du 1er février. Ailleurs, M0 est l'état de la sortie publique, ce que l'ADR 0006, point 28.3, permet (« à défaut ») |
| Variantes mobiles des questions du tutoriel | S (`ux-designer`, 1 jour) | non | avec M1 |

M1 ne tient pas avant le gel : il demande la refonte de la mise en page de huit écrans au moment où
`dev-interface` termine la phase B et le bilan, et le verdict de plateforme n'arrive que le 1er février. Le mettre
dans le gel ferait passer la boucle de bureau, qui porte le critère P0, après le téléphone. C'est l'ordre de
l'ADR 0010 (accueil mobile, carte, lien, puis adaptation complète).

## 9. Besoins envers d'autres agents

| Agent | Besoin |
| --- | --- |
| `architecte` | Dire comment le build applique un verdict **par plateforme** (iOS « tient », Android « repli », par exemple) sans lire l'agent utilisateur : détection par fonctionnalités, réglage du build, ou verdict commun aux deux plateformes ; ajouts à `LienId` et à `ecran.nom` (§7) |
| `dev-interface` | M0 avant le gel ; règles de socle dès B4 ; M1 au J1b selon les verdicts |
| `dev-perf` | Mesurer aussi le temps de génération de la carte de fin sur les téléphones (déjà prévu par J1-DIF-PERF) |
| `game-designer-equilibrage` | Pas de préréglage par levier (même amplitude dans les deux sens) et nombre maximal `k` de préréglages par texte |
| `narrative-designer` | Promesse de l'accueil, libellés des préréglages, ligne « L'affichage n'est pas adapté à ce téléphone » |
| `neutralite` | Relire la règle de génération des préréglages (§4.2) et la paire de cartes d'exemple (§6.2) |
| `testeur-de-jeu` | Deux parties de robots de sens opposés sur une même graine, pour les cartes d'exemple |
| `directeur-jeu` | Valider le niveau visé (M0 au gel, M1 au J1b selon les verdicts) et la règle des préréglages |

## 10. Questions

1. **`directeur-jeu`** : sur téléphone, le tutoriel garde-t-il ses 7 mois guidés ? Recommandation : les mêmes
   questions, avec leurs variantes mobiles ; ne pas créer un second tutoriel.
2. **L'humain** : si une plateforme reste au repli, la sortie publique de mai se fait-elle avec M0 seul sur cette
   plateforme ? L'ADR 0006, point 28.3, le permet ; c'est la recommandation.
