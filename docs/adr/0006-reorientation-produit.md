# ADR 0006 — Réorientation produit : démo web, Steam, accès anticipé

- Statut : accepté (décisions de l'humain, 2026-12-14)
- Date : 2026-12-14
- Auteur : manager
- Références : `docs/ROADMAP.md` (version du 2026-12-14), `docs/spec/80-jalons.md`, ADR 0004 (partie 3, points 11
  à 15), consultations de l'architecte, du directeur de jeu, d'econometre, de la neutralité et de la veille
  (2026-12-14).

## Contexte

L'humain veut un produit qui se vend : « Democracy 4 enrichi ». La France réelle (vrais impôts, vrai budget, chiffres
sourcés), les vraies institutions, le monde caché et la carte forment la base. La profondeur « Paradox » arrive par
couches. Cette orientation prime sur l'ordre des jalons fixé en tête de projet. Avant de valider la roadmap, l'humain
a demandé à la voir.

## Décisions

### Calendrier et distribution

1. **J1 = démo « Budget 2028 »**, publique et gratuite, mise en ligne **début mai 2027, après le second tour** de la
   présidentielle.
   - Elle couvre le tutoriel et la première année, et s'arrête au mois 12.
   - L'écran de fin invite à suivre le jeu sur Steam.
   - Gel du périmètre le 15 février 2027, démo prête mi-mars, testeurs extérieurs en mars.
2. **Steam** : page publique et inscription au **Steam Next Fest de juin 2027** avant la date limite. Elle est citée
   au 25 avril ; veille la vérifie sur Steamworks.
   - La démo du Next Fest est la **version de bureau**.
   - L'étude Tauri (overlay Steam, Workers WASM, signature, avec Electron en repli) passe donc dans le J1, en février
     et mars.
3. **Jalons suivants** :
   - J1b : clôture du J1 et page Steam ;
   - J2 : arc du mandat ;
   - J3 : largeur fiscale et sociale ;
   - J4 : accès anticipé payant ;
   - puis mises à jour et extensions par domaine.

   Le reclassement des anciens J4 à J7 est dans `docs/ROADMAP.md` ; `80-jalons.md` est aligné.

### Validation et exposition

4. **ISF-IFI-2018, RETR-2010 et TAUX-2022** (et leurs témoins) sont reportés à la clôture du J1 (J1b).
   - Leurs cibles, marges, témoins et usages ne changent pas.
   - Leurs leviers restent fermés au public jusqu'à ce qu'ils soient verts.
   - Les épisodes de la démo sont **CICE** et **IR-2020**, plus les invariants.
   - Le champ `bloquant_des` des épisodes reportés passera à une référence J1b, au prochain passage d'econometre.
5. **Barème de l'IR** : fermé par défaut. Son ouverture est **l'objectif prioritaire avant le gel**, en deux temps :
   d'abord le contrôle du sommet (B10, puis correction si possible), ensuite le contrôle de rendement d'un point
   contre les chiffrages publiés.
6. **Exposition commandée par la validation** : un levier est exposé au public si et seulement si :
   - sa fiche est `validee` ;
   - son épisode est vert, ou son biais affiché ;
   - ses deux sens sont réglables.

   La liste des leviers exposés est une donnée contrôlée en CI. Un levier fermé l'est pour tous, avec le même texte
   dans les deux sens.

### Contenu ajouté à la démo

7. **Levier carbone/énergie**, en « effet mécanique ».
8. **Famille écologiste** au choix de départ, avec les mêmes règles que les autres.
9. **Ministre-personnage** et **choix de récit** : selon l'ADR 0004, point 14, avec le coupe-circuit du directeur de
   jeu. Si J1-C1 n'est pas fusionné 4 semaines avant le gel, la règle sort et la ministre reste une voix.
10. **Clés de traduction** pour toutes les chaînes (français d'abord, anglais prévu).
11. **Télémétrie** facultative, hors moteur.
    - L'humain est responsable de traitement.
    - La famille politique jouée n'est pas collectée.
    - Aucun réglage par camp, aucun test A/B sur les règles (neutralité).
12. **Noms des partis fictifs** : narrative-designer en propose 3 jeux, l'humain choisit.

### Méthode

13. Méthode de travail :
    - chaque tâche d'agent tourne dans son propre worktree ;
    - le manager ne commite que les fichiers listés dans le rapport de l'agent, après contrôle de l'index (défaut
      13970e8) ;
    - le journal porte la date système ;
    - commits et push fréquents, avec une PR brouillon du jalon ouverte pour que la CI tourne à chaque push.
14. Le nom du jeu et le modèle de vente seront décidés plus tard. L'avis du déontologue relève de l'humain, sujet clos.

## Décisions complémentaires de l'humain (2026-12-14, après les revues J1-CF3 et J1-N3)

15. **Noms de partis parodiques et identifiables.** Ils remplacent les jeux A, B et C de
    `docs/narration/j1-noms-de-partis.md`.
    - Ils évoquent les partis réels sans les copier (ton : « La France Indignée », « Renouveau Perpétuel »).
    - **Le degré d'humour est exactement le même pour chaque camp**, et la neutralité vérifie cette symétrie.
    - narrative-designer propose 2 jeux, l'humain choisit.
16. **Aucun jeu de mots sur une personne réelle** dans le jeu de base : les dirigeants sont des personnages fictifs.
17. **Modding.** Les noms de partis et de personnages restent dans des fichiers remplaçables, documentés pour le modding,
    afin que les joueurs puissent faire leurs propres versions.
18. **Ministre des Comptes publics** : Aurélie Vantrenne.
19. **Crédits** : ils portent la mention « personnages et partis fictifs ; toute ressemblance est fortuite ».

## Ajustements de la démo et de l'équipe (décisions de l'humain, 2026-12-14)

20. **Drame dans la démo.** Plusieurs éléments du J2 sont avancés dans la démo :
    - une dizaine d'événements à choix (fragments, effets calculés par le moteur) ;
    - une grève : K3 simplifiée si ses assiettes sont prêtes, sinon une grève scénarisée dont l'effet passe par
      le moteur ;
    - un scandale ou une démission possible pour la ministre.

    Le périmètre est proposé par le directeur de jeu (J1-DJ3), sans repousser le gel du 15 février.
21. **Priorité absolue** : J1-C1 (cœur macro) et l'ouverture du barème de l'IR. Le repli « effet mécanique » reste un
    repli, pas le plan.
22. **Étiquettes de prudence** : une seule mention discrète par écran. Le détail (« calibré, non validé », « effet
    mécanique », « simplification de jeu ») vit dans « Pourquoi ce chiffre ? ». La neutralité valide la forme, sans
    retirer l'information.
23. **Nouvel agent `designer-evenements`** : il conçoit les événements et leurs chaînes à la Paradox (déclencheurs,
    choix, suites ramifiées). Leurs effets passent uniquement par le moteur, et la neutralité vérifie leur symétrie.
    `narrative-designer` garde le ton, les fragments et l'écriture des textes.
24. **Nouvel agent `panel-joueurs`** : il évalue chaque démo interne sous 4 profils (fan de Paradox, joueur de
    Democracy 4, joueur occasionnel venu de TikTok, passionné de politique et d'économie), avant les testeurs
    humains, qu'il ne remplace pas : P0 reste mesuré sur de vrais testeurs.
25. **Pas d'agent « stratégie »** : les prompts de `directeur-jeu`, `game-designer-systemes` et
    `game-designer-equilibrage` reçoivent les références du genre (Paradox, Democracy 4, Suzerain) et passent en
    version 2, pour que `/bilan-agents` en mesure l'effet.
26. **Identité git** : tous les commits sont à l'identité git locale de l'humain, sans mention de Claude
    (`.claude/settings.json`, règle dans `AGENTS.md`). L'historique de la branche du J1 est réécrit par
    `integrateur` avant la PR ; `main` n'est pas touché.

## Leviers de diffusion et équipe commerciale (décisions de l'humain, 2026-12-14)

27. **Objectif** : que chaque partie produise de la diffusion. Le directeur de jeu et l'ux-designer fixent le périmètre
    de la démo sans repousser le gel du 15 février. Ce qui ne tient pas passe au J1b ou au J2, dans l'ordre de priorité
    suivant.
28. **Dans la démo, par priorité** :
    1. **Carte de fin partageable**, générée au mois 12. Contenu :
       - le bilan chiffré ;
       - 2 ou 3 événements marquants ;
       - une phrase d'accroche tirée des fragments ;
       - le code de partie.

       Elle se télécharge et se copie en un clic, en formats carré et vertical. Elle ne contient aucune donnée
       personnelle et rien n'est envoyé.
    2. **Lien « fais mieux que moi »** : une URL qui contient le scénario et la graine. L'ami rejoue le même monde, et la
       carte de fin compare les deux bilans.
    3. **Mobile**, **bloquant pour la sortie publique** : la démo est jouable sur téléphone, au moins en lecture et
       en décisions simples. À défaut, un écran d'accueil mobile soigné propose « envoie-toi le lien pour jouer sur
       ordinateur », sans collecter d'adresse. Ce point amende l'ADR 0007 (navigateurs de bureau seulement).
    4. **Moments spectaculaires** de 3 secondes au plus : l'hémicycle animé pendant le vote et la censure, la carte qui
       s'allume, une « une » de journal fictif en plein écran.
    5. **Défis** : 3 défis prédéfinis et un défi hebdomadaire sur une graine commune. Le classement est local d'abord.
    6. **Succès drôles et symétriques** : aucun ne récompense un camp ; la neutralité vérifie la liste.
    7. **Mode présentation** pour les streamers et les enseignants : rythme lent, gros caractères, pause à chaque
       décision. Le vote se fait à l'extérieur du jeu.
    8. **Appel à l'action** en fin de démo : suivre le jeu et l'ajouter à sa liste de souhaits Steam.
29. **Après la démo** :
    - **statistiques agrégées des joueurs** : en ligne, avec consentement, sous la mention « statistiques de
      parties » et jamais comme un sondage, pas avant la fin de la période électorale ;
    - **scénarios d'actualité**, sans personne réelle, chacun avec son épisode ou la mention « hypothèse de jeu » ;
    - **kits presse et enseignant** ;
    - **vote du chat Twitch** (version de bureau).
30. **Nouveaux agents** :
    - `etude-marche` (conseil) : il reprend la partie « concurrence » de `veille` ;
    - `marketing` : il reprend le rôle « communauté » prévu. Il ne communique pas pendant la campagne officielle,
      montre toujours les deux sens d'un levier, ne cite aucune personne réelle et emploie un vocabulaire validé par
      la neutralité.
31. **Anonymat** :
    - le jeu est publié sous un nom de studio, jamais sous le nom de l'humain ;
    - aucun contenu marketing ne relie le jeu aux comptes X et TikTok existants de l'humain, ni ces comptes à son
      identité, sans son accord explicite.

## Décisions de l'humain du 2026-12-14 (suite)

32. **Barème de l'IR, correction C-B10-b acceptée** : la population est calée sur les nombres de foyers par tranche
    du tableau DGFiP du taux marginal. IR-REC est rouvert pour cette reconstruction unique, faite en phase C. La
    validation passe par IR-2020 et par RDT-IR-T5 (`validation/decisions.yaml`).
33. **Noms de partis : jeu 1 corrigé** (« le mot voisin »), avec les corrections N16 à N19 de la neutralité :
    « Les Écologiques » et « Les Constitutionnels ».
34. **Crédits** : la mention « personnages et partis fictifs ; toute ressemblance est fortuite » est gardée.
35. **Téléphones de référence** : un Android haut de gamme (Chrome) fourni par l'humain, et un iPhone sous Safari
    trouvé d'ici la mi-janvier 2027. Le bas de gamme Android est simulé dans Chrome (processeur et réseau ralentis)
    et vérifié par la CI avec un profil d'émulation.
36. **Pas de CI macOS en continu.** WebKit reste testé sous Linux par Playwright. Un build macOS de la version de
    bureau est fait à la demande (déclenchement manuel) avant chaque version Steam. Cela remplace la tâche arm64
    nocturne proposée par l'ADR 0010.
37. **Push forcé** permis sur la seule branche `j1-budget-2028`, avec `--force-with-lease`, après la réécriture des
    auteurs. Jamais sur `main`.
38. **Repli mobile par plateforme** : une plateforme qui ne tient pas les seuils au 1er février 2027
    (ADR 0010, point 1.8) sort en mai avec le seul accueil mobile M0.
39. **Expérience de jeu** (décision de l'humain du 2026-12-15) : agents `dev-ux` et `game-designer-experience` ;
    `RÉSERVE BLOQUANTE EXPÉRIENCE` du directeur de jeu (critère P0), au même rang que celle de la neutralité ; au J1,
    au moins la moitié des tâches restantes sur l'expérience, `panel-joueurs` chaque semaine ; eco-logement,
    eco-europe, eco-ia et eco-comparee en pause.
40. **Neutralité allégée** (décision de l'humain du 2026-12-15) : réserve bloquante limitée à cinq points (mêmes
    équations dans les deux sens, aucune voie gagnante par construction, aucun effet hors moteur, aucune personne
    réelle, aucun « programme de tel parti ») ; le reste est un avis arbitré par le directeur de jeu ; personnages
    partisans avec équilibre global ; leviers ouverts de préférence avec une `hypothese_de_jeu` expliquée, fermés
    seulement si faux d'un facteur important ou contraires à un chiffrage officiel ; revue par lot hebdomadaire et
    avant chaque démo. Remplace, pour la suite, la règle « exposition si et seulement si épisode vert ou biais
    affiché » par la préférence d'ouverture ci-dessus.

## Correction de dates

Des documents écrits le 2026-12-14 portent la date supposée du « 15 décembre » ou du « 2026-12-15 ». La date
système était le 2026-12-14 :
- le journal, `validation/decisions.yaml` et l'ADR 0004 sont corrigés ;
- les autres documents (fiches POL, revues, annexes, `IR-2020.yaml` gelé, `criteres.yaml` à empreinte) gardent leur
  date et se lisent « 2026-12-14 ».

## Conséquences

- Le chemin critique de la démo passe par :
  - J1-C1 (cœur macro) ;
  - la valeur de α (POL-001, réserve P1, sans laquelle le rejet prévu n'est pas montré au public) ;
  - B10 et le rendement d'un point (barème) ;
  - l'étude Tauri.
- Sortent du chemin critique :
  - les années 2 et 3 (J1-C5) ;
  - J1-C4 ;
  - TAUX-2022 ;
  - K2 ;
  - D4, D5, D7, D9 et D10 ;
  - le PFU, les successions et la taxe immobilière séparée ;
  - les 200 parties de robots, qui passent en J1b.
- Les critères de fin du J1 de `80-jalons.md` sont remplacés par ceux de la démo (`docs/ROADMAP.md`, J1).
