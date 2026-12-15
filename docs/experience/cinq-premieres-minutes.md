# Les cinq premières minutes (démo « Budget 2028 »)

- Auteur : `game-designer-experience` (version du prompt 1), tâche J1-GX1, 2026-12-15. Statut : proposition, à
  valider par `directeur-jeu` ; maquettes par `ux-designer`, réalisation par `dev-interface` et `dev-ux`.
- Base : ROADMAP (J1, « Première décision avec son coût en moins de 5 min »), `design.md` §6.4, §11 et §17.5,
  annexe des ressources §3.4 et §4, `j1-perimetre-demo.md` §6.3 et §11, `docs/ux/j1-parcours.md`, `j1-tutoriel.md`,
  `j1-mobile.md`. Aucune règle de jeu ni aucune valeur ne change : tout ce qui suit réordonne l'existant.

**Jalons visés** : premier choix avant 60 s · objectif clair avant 2 min · première conséquence calculée par le
moteur avant 3 min · première décision payée avant 5 min · premier vote vers 5 min 30.
**Idée centrale** : le texte de juillet se **prépare en juin**, comme brouillon. L'atelier est gratuit tous les mois
(design §17.5), donc aucune règle n'est ajoutée ; le dépôt reste en juillet, en session extraordinaire.

## 1. Sur ordinateur

| Temps | Ce que le joueur voit | Ce qu'il fait | Ce qu'il ressent |
| --- | --- | --- | --- |
| 0:00–0:05 | Écran titre : nom, promesse en une phrase, carte hexagonale en teintes neutres. « Nouvelle partie », et « Reprendre » s'il existe une sauvegarde. Le moteur se charge derrière | Clique « Nouvelle partie » | Curiosité : un jeu, pas un tableur |
| 0:05–0:40 | « Votre famille » : hémicycle gris en haut, 7 cartes courtes dans l'ordre alphabétique (famille, parti fictif, sièges, écart de coût de ralliement sur une ligne). Au survol ou au focus, les sièges du groupe s'allument | Compare deux ou trois familles | « Je me situe » |
| **≤ 0:50** | **Choix 1.** Les sièges du groupe passent en couleur d'accent (400 ms). Une ligne du moteur s'affiche : « ⟨n⟩ sièges · il manque ⟨m⟩ voix · au moins ⟨k⟩ groupes à rallier » (POL-003) | Choisit sa famille | « Voilà ma situation » |
| 0:50–1:30 | « Votre cap » : objectifs dans l'ordre alphabétique, un par ligne (indicateur, sens, seuil, échéance mai 2030, « sans rien changer : environ 1 monde sur 5 »), règle du gain en une ligne, et la phrase « La démo s'arrête en mai 2028 : vous y verrez où vos conseillers placent votre cap ». La graine et le guide sont repliés sous « Options » | **Choix 2** : un ou deux objectifs. « Commencer en juin 2027 » | « Je sais ce que je cherche » |
| **≤ 1:40** | La barre apparaît avec la pastille **Cap** et « Juin 2027 · mois 1 sur 12 · prochain : session de juillet » (`clarte-objectif.md`) | — | **Objectif clair** |
| 1:40–1:50 | **La carte s'allume** (2 s, interruptible) : popularité par région à l'indice 0, puis la légende | Regarde | « Le pays existe » |
| 1:50–2:05 | La ministre des Comptes publics (portrait, trait tiré par le moteur) : deux lignes au plus, « votre premier dossier : la session de juillet ; deux textes sont prêts » | « Voir les deux textes » | Un visage, un ton |
| 2:05–2:35 | Atelier réduit à l'étape « Composer » sur la paire de juillet : deux cartes à deux sens, dans l'ordre de parité, sans présélection ; « Ne rien préparer » au même rang | **Choix 3** : un levier et un sens | Hésitation utile |
| 2:35–2:50 | Tout de suite (≤ 0,1 s) : effet mécanique étiqueté, ligne de solde (« hausse » ou « baisse du déficit de ⟨E⟩ »), bandeau partiel. Puis 30 points tombent sur l'axe du solde ; au 30e, médiane, bande, coût en capital et décompte prévu sur l'hémicycle. La ministre réagit en une ligne | Attend 2 s | **Première conséquence calculée** : « je vois le prix » |
| 2:50–3:05 | « Préparer pour juillet » range le brouillon. L'agenda épingle « Juillet : déposer ⟨texte⟩ ». Le bouton « Mois suivant » est la seule action mise en avant | Clique « Mois suivant » | Élan |
| 3:05–3:15 | La page du calendrier tourne pendant le calcul (≤ 1 s). « Ce qui a changé » : popularité du mois, capital gagné, trois titres. La publication du 2e trimestre passe sans pause | Lit | « Le temps passe pour de vrai » |
| 3:15–4:20 | Juillet : pause « Session extraordinaire ouverte », avec le brouillon en tête et son bandeau recalculé pendant l'avance (la prévision de juin est périmée et reste visible en gris) | **Dépose** | « J'ai payé, et je savais combien » |
| ≈ 4:00 | Le terme « capital politique » du bandeau rejoint la jauge, qui baisse du montant exact ; la place à l'ordre du jour se remplit ; l'hémicycle montre le décompte prévu et sa bande, avec « rallier » et « 49.3 » si le décompte est sous la majorité | Rallie ou non | Suspense |
| 4:20–5:00 | E1, le rapport de la Cour des comptes (certain au mois 2), arrive **après** le dépôt : trois options gratuites | Choisit, puis « Mois suivant » | Le monde répond |
| ≈ 5:30 | Août : le résultat du vote ouvre le mois (hémicycle, 3 s). Un texte adopté par un vote rapporte 2 | Regarde | **Premier moment spectaculaire** |

**Le guide** (ROADMAP : « déclenché à la première rencontre de chaque écran ») remplace les cinq questions de juin
par des bulles ancrées à l'élément, une seule fois chacune : T1.3 (capital) au premier bandeau, T1.2 (états d'un
chiffre) à la première publication, T1.1 au premier « Ce qui a changé », T1.4 (carte) au calque d'août, T1.5 à
l'épinglage de l'agenda. Le guide se coupe dans « Options » et dans le menu ; le carnet reste consultable.

## 2. Sur téléphone

**M0, accueil mobile** (toujours construit ; seul niveau sur une plateforme au repli) :

| Temps | Voit | Fait | Ressent |
| --- | --- | --- | --- |
| 0:00–0:03 | Promesse en une phrase, deux vraies cartes de fin de sens opposés, étiquetées comme exemples | Fait défiler | « C'est ça que j'obtiens à la fin » |
| 0:03–0:20 | Un toucher agrandit une carte (250 ms) | Compare les deux | Envie de faire la sienne |
| **≤ 0:30** | **Choix** : « M'envoyer le lien pour jouer sur ordinateur » (feuille de partage), ou « Jouer sur ce téléphone » si la plateforme tient (sinon « Essayer quand même », discret) | Choisit | Rien n'est bloqué |
| 0:30–0:40 | Retour : « Lien prêt à envoyer », puis la ligne « Environ 2 heures pour l'année, sauvegarde automatique » | Envoie | **Objectif clair** : une année, un monde caché, une carte à partager |

Arrivée par un lien de défi : « Un ami vous propose ce monde » en tête, et le même choix avant 30 s.
**M1** (J1b, plateformes qui tiennent) : mêmes jalons en une colonne. Famille en liste (≤ 60 s), cap (≤ 2 min),
« Texte de juillet » dans l'onglet « À décider » (la paire n'a besoin d'aucun préréglage, ≤ 3 min, prévision ≤ 5 s
avec les points des tirages), dépôt avant 5 min, vote en barre de sièges.

## 3. Écarts avec `docs/ux/j1-parcours.md`

| # | Parcours actuel | Proposition | Porteur |
| --- | --- | --- | --- |
| 1 | Lancement en un écran (famille, objectifs, graine, tutoriel), 3 à 5 min | Deux écrans courts (famille, cap) ; graine et guide repliés ; environ 1 min 40 | `ux-designer` |
| 2 | Juin : cinq questions de lecture, 6 à 8 min, aucune décision | Juin en 1 min 30 environ : ministre, brouillon du texte de juillet ; questions T1.x en bulles de première rencontre | `ux-designer` |
| 3 | Choix du texte en juillet (maquette 21) | Préparé en juin comme brouillon gratuit, déposé en juillet ; aucune règle nouvelle | `ux-designer`, `dev-interface` |
| 4 | Juillet : sept questions, 12 à 15 min | Dépôt puis E1, environ 2 min. T2.2 à T2.5 passent en octobre (variante V1 déjà écrite) | `ux-designer` |
| 5 | Carnet en panneau à droite, mois 1 à 7 | Bulles ancrées à l'élément ; le carnet devient une liste consultable | `ux-designer`, `dev-ux` |
| 6 | Première décision payée vers 15 à 20 min, premier vote vers 25 min | Vers 4 min et vers 5 min 30 | — |

**Risque à suivre** : la compression retire 8 à 10 minutes au tutoriel. La borne basse de P7c (55 min) peut tomber
(voir `frictions.md`, « Hors classement »).
**Besoin technique** : prévoir les quatre lots de la paire de juillet pendant les écrans de lancement, qui laissent
environ 90 s (`architecte`, `dev-perf`).
**Vérification** : télémétrie existante, sans seuil nouveau. Temps de `session_debut` au premier `bandeau_affiche`
(≤ 3 min) et à la première `action_validee` (≤ 5 min), en médiane, sur les pilotes et sur chaque démo interne lue
par `panel-joueurs`.
