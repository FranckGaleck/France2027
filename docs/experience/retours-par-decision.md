# Retours à chaque décision : spécification pour `dev-ux`

- Auteur : `game-designer-experience` (version du prompt 1), tâche J1-GX1, 2026-12-15. Statut : proposition, à
  valider par `directeur-jeu`. Destinataires : `dev-ux` (animations, sons, spectacles), `dev-interface` (états et
  données), `narrative-designer` (répliques), `directeur-artistique` (apparence).
- Base : `design.md` §6.4 et §17.5, `docs/ux/j1-parcours.md`, `j1-chiffres.md`, `palette.md`, `DATA_CONTRACTS.md`
  (`VueJoueur`, `Prevision`, `faits`, prix des commandes). Les durées sont des valeurs d'interface proposées, à
  régler par `dev-ux` à la mesure, dans le budget de 60 images par seconde.

## 1. Règles communes

| # | Règle |
| --- | --- |
| G1 | **Seulement ce que le moteur a calculé.** Une animation passe d'une valeur du moteur à une autre valeur du moteur. Les chiffres ne défilent pas : la nouvelle valeur s'affiche d'un coup, et seuls la jauge, le contour ou la position bougent. Un écart affiché (« −14 ») est le prix ou le mouvement que le moteur a rangé, jamais une soustraction faite par l'écran |
| G2 | **Symétrie.** Même animation, même durée et même son pour une hausse et une baisse, un gain et une perte, une option et son contraire. Aucune couleur selon le sens (`palette.md`), flèches ▲ ▼ en couleur de texte |
| G3 | **L'information d'abord.** La valeur finale est dans le DOM et annoncée au lecteur d'écran à t = 0. Aucune animation ne bloque une saisie plus de 300 ms. Un spectacle dure 3 s au plus et s'interrompt au clic, au toucher ou à n'importe quelle touche |
| G4 | **`prefers-reduced-motion`** : état final immédiat, puis contour statique d'une seconde sur ce qui a changé. Aucun spectacle : l'image finale s'affiche directement |
| G5 | **Son facultatif**, coupé par défaut, réglable dans le menu : un son au plus par action, le même dans tous les sens |
| G6 | **Répliques.** Une ligne au plus par action, dans une bulle non modale près du portrait ou du nom, visible 4 s et gardée au journal. Elle est choisie par une **règle de répartie** : pour tout fait signé, chaque sens a une voix qui s'en félicite et une voix qui grince, choisies par la même règle (le groupe le plus proche et le plus éloigné de la mesure selon POL-003, l'organisation patronale et l'organisation syndicale pour un décret salarial, le trait de la ministre). L'humour et la mauvaise foi sont permis ; l'équilibre se vérifie sur l'ensemble des textes (`neutralite`). Le texte vient des fragments (`narrative-designer`) |
| G7 | **Priorités.** P1 : indispensable avant le gel (sans lui, l'action paraît sans effet). P2 : avant la sortie publique (J1b). P3 : si le temps le permet |

## 2. Les actions

### A1. Ouvrir l'atelier

- **Immédiat** : le panneau glisse depuis la droite (bas sur mobile), 250 ms. L'étape 1 (base) s'affiche
  **déjà calculée** (prévision faite pendant l'avance du mois) : ni sablier ni squelette. Un brouillon d'un mois
  passé revient avec sa prévision en gris, « prévision d'une version précédente ». P1 pour la base prête, P3 pour
  le glissement.
- **Différé** : aucun.

### A2. Régler un levier

- **Immédiat (≤ 0,1 s)** : la règle avant et après se met à jour (fondu de 150 ms) ; l'effet mécanique étiqueté
  apparaît avec un contour de 300 ms ; les barres de ménages gagnants et perdants mécaniques poussent depuis 0
  (300 ms, même forme dans les deux sens, signe écrit). Le bandeau partiel met à jour ses termes immédiats. La
  prévision en cours ou faite passe en gris (200 ms). P1.
- **Refus structuré** : le curseur revient à la borne avec une butée de 200 ms, puis le texte du refus du moteur
  (paramètre, contrainte, valeur admissible). P1.
- **Son** : un clic léger par cran. P3. **Personnage** : aucun pendant le réglage.
- **Différé** : la prévision part après une seconde sans modification (A3).

### A3. Bandeau de coût

| État | Retour | Durée | Priorité |
| --- | --- | --- | --- |
| Partiel | Termes immédiats chiffrés ; « rejet prévu : après la prévision » | — | P1 |
| En cours | Chaque tirage terminé tombe comme un point sur l'axe du solde, au rythme réel du calcul (aucune fausse progression) ; « 12 sur 30 ». Les points sont les conseillers | durée du calcul (cible 2 s) | P1 |
| Complet | Au 30e point, médiane et bande apparaissent ensemble (300 ms, depuis la médiane) ; le coût en capital s'inscrit ; le décompte prévu se place sur l'hémicycle réduit. Une réplique de la ministre (trait × sens de l'effet sur le solde, G6) | 300 ms, réplique 4 s | P1, réplique P2 |
| Seuil de mobilisation | Si le rejet prévu atteint le seuil : la ligne « au-delà de ⟨seuil⟩… » et les deux prix, sans couleur d'alerte | 200 ms | P1 |
| Périmé | Tout passe en gris, en italique ; « Déposer » se désactive avec sa raison écrite | 200 ms | P1 |
| Ressource manquante | Contour fixe sur le terme qui manque ; « il manque ⟨n⟩ ; possible à partir de ⟨mois⟩ » | — | P1 |
| Effet après la fin de la démo | Ligne `demo.noeud.effet_apres_fin`, avant le bouton | — | P1 |

Un son doux et unique à la fin de la prévision, le même pour tous les textes (P3).

### A4. Valider (déposer, signer un décret, débloquer un nœud, lancer une étude, rallier, 49.3)

- **Immédiat, « coût affiché = coût payé »** : le terme « capital politique » du bandeau rejoint la jauge de la
  barre (400 ms), qui baisse du prix rangé par le moteur ; l'étiquette « −⟨prix⟩ » reste 1,5 s. Les blocs de
  capacité se remplissent un à un (200 ms chacun), avec la mesure et la date de libération ; la place à l'ordre du
  jour se remplit. Le bouton devient l'état « Déposé en ⟨mois⟩ », sans couleur de réussite. P1.
- **Propre à chaque action** (P2) :
  - **dépôt** : le texte prend sa place dans le fil de la procédure (étape « déposé », 300 ms) ;
  - **décret** : l'option choisie reçoit un tampon « Signé en ⟨mois⟩ » (500 ms), le même pour toutes les options,
    maintien compris ;
  - **nœud** : il passe de fermé à « en préparation », avec un anneau qui se remplit au fil des mois selon les dates
    du moteur ;
  - **étude** : un repère tombe dans l'agenda au mois du résultat (400 ms) ;
  - **ralliement** : les sièges du groupe rejoignent le côté « pour » de l'hémicycle (400 ms), puis le décompte prévu
    se met à jour ;
  - **49.3** : l'hémicycle s'assombrit, « 49.3 engagé », risque de censure avec sa bande.
- **Personnage** (P2) : la ministre au dépôt du texte budgétaire (l'un de ses rendez-vous) ; le groupe rallié, avec
  sa voix partisane ; pour un décret salarial, une voix contente et une voix qui grince (G6).
- **Son** : un tampon, le même pour toutes les validations. P3.
- **Différé** (P1 pour le résumé et le suivi, P2 pour le titre) : le mois suivant, la ligne « Ce qui a changé » cite
  l'action (faits `carte.choix`, `texte.issue`) ; un titre du journal en parle ; la réforme entre dans « Ce qui est
  en jeu » avec ses étapes (préparation, vote, mise en œuvre, premiers effets publiés « au-dessus, dans ou sous la
  bande prévue », design §17.5). Chaque étape franchie fait une pause.

### A5. Choisir une option d'événement

- **Immédiat** : la carte choisie se soulève (150 ms), les autres s'estompent (200 ms) ; paiement comme en A4 si
  l'option coûte. Une option `recit` garde sa mention « choix de récit » : aucun effet simulé. Une option qui ouvre
  un outil (`effets_interface` : études, atelier) y mène directement, avec le contexte (250 ms) : l'outil est le
  retour. P1.
- **Marqueur** : il entre dans « Ce qui est en jeu » avec son échéance, et sa probabilité s'il en a une
  (« risque de suite : ⟨p⟩ par mois jusqu'en ⟨mois⟩ »), en 300 ms. P1.
- **Personnage** : les voix de l'événement répondent en une ligne. Chaîne de la ministre : soutenir donne une
  réplique de gratitude, remplacer une réplique d'adieu, l'enquête une réplique prudente. P2.
- **Différé** : les suites rappellent le choix (« soutenue en ⟨mois⟩ ») ; une une de journal accompagne
  `ministre.depart` et `mobilisation` ; l'écran 2 du bilan et les 2 ou 3 événements datés de la carte de fin
  reprennent les choix. P2.

### A6. Passer le mois

- **Immédiat** : le bouton devient « calcul de ⟨mois⟩ », la page du calendrier tourne pendant le calcul (400 ms).
  Si le calcul dépasse 1 s, la page reste tournée et un trait de progression s'affiche, sans fausse avance. Avec
  « Jusqu'au prochain événement », chaque mois sauté tourne en 150 ms. P2.
- **À l'arrivée** (P1) : « Ce qui a changé » montre trois indicateurs au plus, chacun avec sa flèche et, s'il sort
  de sa bande, le repère symétrique (contour et ◇, 300 ms). La ligne de résumé (« capital +⟨n⟩, popularité ⟨p⟩ ») est
  lue dans le mouvement de ressources rangé par le moteur. Les trois titres entrent l'un après l'autre (décalage de
  100 ms). Les régions du calque « ce qui a bougé » pulsent une fois (600 ms, choisies par la règle du design §17.4).
- **Mois de résultats** (P1) : sur chaque tuile publiée, la bande prévue reste en place et la valeur publiée tombe
  dessus (triangle, 500 ms), avec « dans la bande prévue » ou « hors de la bande prévue, au-dessus / au-dessous ».
  C'est le moment de la surprise juste. La variante spectacle « carte qui s'allume » colore les régions selon leur
  écart (3 s, P2).
- **Personnage** : la ministre commente la publication d'avril (et celle d'octobre) ; le journal parle chaque mois.
  P2. **Son** : une page qui tourne. P3.

### A7. Révélation du mois 12

Après « Terminer » et l'écart réel à la France tendancielle ; dans la version de test, Q-C vient entre la révélation
et l'écran de fin.

| Temps | Contenu (tout vient de la demande de révélation au moteur) | Durée | Priorité |
| --- | --- | --- | --- |
| 1 | « Votre monde » : sur un axe, les 30 points des conseillers pour le paramètre qui a le plus pesé, puis la vraie valeur tombe (triangle distinct), « quart haut de la fourchette ». Les deux paramètres suivants au clic, un par un | 3 s, puis au rythme du joueur | P1 |
| 2 | « Ce que vos conseillers ont manqué » : la prévision la plus éloignée du publié, sa bande, le canal qui l'explique (cascade) | lecture | P1 |
| 3 | Le pari d'avril et les études, relus avec la vraie valeur | lecture | P2 |
| 4 | Le crochet de rejeu, un fragment rempli par le moteur : « Ce monde a ⟨paramètre⟩ dans le quart ⟨haut ou bas⟩ : rejouez-le en le sachant ». Il ne suggère ni levier ni sens | 300 ms | P1 |
| 5 | Réplique de clôture de la ministre (ou de sa successeure, ou de son successeur), selon son trait, sans juger le sens des choix du joueur | 4 s | P2 |
| 6 | Écran de fin : « Rejouer ce monde » et « Autre monde » en tête, puis la carte de fin et la une de journal finale tirée des faits | — | P1 (boutons), P2 (une) |

- **Son** : un accord grave unique à la chute de la vraie valeur. P3.
- **Différé, au rejeu du même monde** : le lancement montre en vignette la carte de fin de l'essai précédent,
  rangée sur l'appareil (magasin `defis` ou sauvegarde). On rejoue contre soi-même. P2.

## 3. Ce qui reste à fournir au moteur et à l'hôte

- Le mouvement de ressources du mois, par poste, lisible dans `VueJoueur` ou dans le journal, pour A4 et A6
  (`architecte`).
- La date à laquelle une ressource manquante redeviendra suffisante (A3), calculée par le moteur (`architecte`,
  `dev-moteur`).
- La désignation par le moteur du paramètre « qui a le plus pesé » et de la prévision « la plus éloignée » (A7),
  avec la forme de la révélation fixée par A4a (`architecte`).
- La règle de répartie G6 sous forme de table de contenu, relue par `neutralite` (`narrative-designer`).
