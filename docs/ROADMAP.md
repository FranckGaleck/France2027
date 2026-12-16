# Roadmap

Tenue par le manager. Version du 2026-12-14 : **réorientation produit décidée par l'humain** (un produit qui se vend), validée par lui
le même jour avec les décisions de la section 7 (ADR 0006). Elle prime sur l'ordre initial des jalons ;
`docs/spec/80-jalons.md` est aligné.
Une fonctionnalité hors du jalon en cours s'inscrit ici, pas dans le code.

## 1. Vision

« Democracy 4 enrichi » : on gouverne la France réelle, avec ses vrais impôts, son vrai budget et ses vraies
institutions (49.3, censure, Conseil constitutionnel, UE), dans un monde caché que personne ne connaît, avec
des chiffres sourcés et une carte. La profondeur « Paradox » (personnages, marchés, IA, monde) arrive par couches.

Le modèle de distribution :
- une démo web gratuite ;
- une page Steam ;
- un accès anticipé payant (version de bureau, même code) ;
- des mises à jour et des extensions par domaine.

## 2. Règles de construction (valables pour toutes les phases)

1. **Chaque jalon laisse un jeu jouable et montrable.** Une version de démonstration est déployable chaque semaine
   dès la fin de la phase B du J1.
2. **Critère prioritaire** : un testeur extérieur finit sa partie et veut rejouer (P0a et P0b de
   `playtest/criteres.yaml`, bloquants). La précision ne passe pas devant ce critère.
3. **Exposition commandée par la validation** : ce qui est montré au public est validé.
   - Un levier est exposé si et seulement si trois conditions sont réunies : sa fiche est `validee`, son épisode est vert (ou son biais est affiché), et ses deux sens sont réglables.
   - **On préfère ouvrir que fermer** (décision de l'humain du 2026-12-15) : un levier sans épisode vert peut s'ouvrir avec une valeur `hypothese_de_jeu` et sa fourchette, expliquées dans « Pourquoi ce chiffre ? ». Il n'est fermé que si son chiffre serait faux d'un facteur important (cas du sommet de l'IR) ou contredirait en public un chiffrage officiel.
   - La liste des leviers exposés est une donnée (`params/jeu/`), contrôlée en CI contre le dernier rapport de validation.
   - Un levier fermé l'est pour tous, avec le même texte dans les deux sens.
   - On vérifie ensuite, voie par voie, que chaque voie garde ses instruments. Un écart est affiché, jamais compensé.
4. **Hors compromis** (ADR 0004, point 11) : neutralité sur ses cinq points non négociables (mêmes équations dans les
   deux sens, aucune voie gagnante par construction, aucun effet hors moteur, aucune personne réelle, aucun
   « programme de tel parti »), « aucun chiffre sans source », déterminisme, validation historique. Ton, humour,
   parodie, palette et formulations sont des avis de `neutralite`, arbitrés par `directeur-jeu` ; les personnages
   peuvent être partisans, avec un équilibre global entre camps. Cibles gelées : en cas de retard, on décale un épisode par décision écrite, on ne touche jamais
   une fourchette.
5. **Commerce et neutralité** :
   - aucune voie, famille ni doctrine payante : une extension ajoute un domaine pour toutes les voies ;
   - aucun financement par un parti, un syndicat, une organisation patronale ou un lobby ;
   - captures et bande-annonce : de vraies parties, avec les deux sens d'un levier montrés.
6. **Télémétrie** :
   - facultative et désactivée par défaut, hors moteur ;
   - elle ne sert qu'à l'ergonomie (durées, abandons, écrans) ;
   - **jamais** de réglage par camp ni de test A/B sur les règles ;
   - la famille jouée n'est pas collectée (recommandation, décision de l'humain).

## 3. Phases

### J0 — Fondations : **clos** (2026-12-14, tag `j0`)
IR-REC est rouge, par décision écrite de l'humain. Le bilan est en annexe A.

### J1 — Démo web « Budget 2028 » : **en cours** (branche `j1-budget-2028`)

**Objectif.** Un joueur venu du web finit le tutoriel et la première année complète (environ 2 h ; environ 60 min
sans le tutoriel). Il voit la révélation (« votre monde n'était pas la médiane de vos conseillers ») et veut rejouer.

**Calendrier** (estimation de l'architecte : 9 à 11 semaines de travail) :

| Date | Étape |
| --- | --- |
| fin décembre 2026 | Fin de la phase B : démo interne jouable (année 1, leviers en effet mécanique étiqueté) |
| 15 février 2027 | **Gel du périmètre**, puis seulement des corrections |
| début mars 2027 | 2 testeurs pilotes, puis 5 testeurs extérieurs (P0a, P0b) |
| **avant fin janvier 2027** | **Compte Steamworks ouvert par l'humain** (vérification d'identité, banque et impôts : 15 à 30 jours ; 100 USD de frais Steam Direct ; 21 jours d'attente après paiement) |
| février-mars 2027 | Étude Tauri avancée : la démo du Next Fest est la version de bureau, une application « Demo » distincte (pas un prologue) |
| **mars 2027** | **Page Steam « à venir » publiée** (revue de Valve : au moins 7 jours ouvrés avant) |
| mi-mars 2027 | Démo prête (web et bureau), sans publication |
| **25 avril 2027, 23 h 59 PDT** | **Inscription au Steam Next Fest de juin**, pages marketing à jour (Valve choisit les démos de sa bande-annonce, sélection le 3 mai) |
| vers le 26 avril, **10 mai au plus tard** | Page et build de démo soumises à la revue (le 10 mai est la date à tenir pour que la démo soit en ligne au Press Preview du 3 juin) |
| **début mai 2027, après le second tour** | **Démo web publique** (décision de l'humain) |
| **24 mai 2027** | Date limite ferme de tous les éléments du Next Fest, build de démo comprise |
| 3 juin / 14-21 juin 2027 | Press Preview, puis Steam Next Fest (14 juin 10 h PDT – 21 juin 10 h PDT), démo en ligne au moins 30 min avant. Une seule participation par jeu ; le jeu ne sort pas avant le 21 juin. L'édition de février 2027 est annulée : relire la page Steamworks avant chaque jalon |

**Contenu, classé par valeur pour le joueur :**

| Élément | Valeur | Coût | Note |
| --- | --- | --- | --- |
| Boucle mensuelle, atelier par étapes, bandeau de coût, « Pourquoi ce chiffre ? », pauses | haute | en cours | phase B |
| Première décision avec son coût en moins de 5 min ; tutoriel désactivable, déclenché à la première rencontre de chaque écran | haute | S | parade contre l'abandon |
| Révélation au mois 12, « rejouer ce monde », « autre monde », code de partie copiable (scénario + graine) ; écran de fin qui invite à suivre le jeu sur Steam | haute | S | la démo s'arrête au mois 12 |
| Sauvegarde automatique (IndexedDB), reprise, export d'un `.sav` | haute | S | |
| Leviers sûrs, en effet mécanique étiqueté : CSG, TVA, IS, allègements de cotisations, emploi public, investissement public, minima sociaux, indexation | haute | M | CICE et invariants verts requis |
| Barème de l'IR | haute | M | **fermé par défaut ; son ouverture est l'objectif prioritaire avant le gel** : contrôle du sommet (B10 et correction), puis contrôle de rendement d'un point (econometre : tranches hautes aujourd'hui fausses d'un facteur 2 à 3) |
| Levier carbone/énergie en « effet mécanique » ; famille écologiste parmi les familles de départ, avec les mêmes règles que les autres | haute | M | décision de l'humain |
| Paire « retraites et patrimoine » (âge et indexation ; ISF/IFI en un levier) | haute | L | indivisible : les deux si leurs épisodes sont verts au gel, sinon aucun |
| 4 à 5 décrets (SMIC, point d'indice, crédits, aide exceptionnelle) ; crises K1 et K3 simplifiée | moyenne / haute | S-M | K3 seulement si ses 7 assiettes sont prêtes (POL-004), sinon absente |
| **Drame** (avancé du J2, ADR 0006 point 20) : une dizaine d'événements à choix, une « mobilisation contre la mesure », une ministre mise en cause ou démissionnaire | haute | M | périmètre J1-DJ3 ; socle des cartes (ADR 0003-A5) **fusionné avant le 18 janvier** ; structure par `designer-evenements`, textes par `narrative-designer` ; la mobilisation n'existe que si K3 est prête ou si la réserve P1-d est levée (JEU-002) |
| Étiquettes de prudence : une mention discrète par écran, détail dans « Pourquoi ce chiffre ? » | haute | S | ADR 0006 point 22 |
| **Diffusion 1 : carte de fin partageable** (image au mois 12, carré et vertical, phrase d'accroche tirée des fragments, code de partie, rien n'est envoyé) | très haute | M | ADR 0006 point 28 ; lancé en premier ; génération par `dev-ux` |
| **Diffusion 2 : lien de défi (même monde)** (code de partie et bilan annoncé dans le fragment de l'URL, comparaison côte à côte sans verdict, colonne « Écart ») | très haute | S | ADR 0010-A1 ; attend `pib.croissance_annuelle` (J1-C1-4) |
| **Diffusion 3 : mobile jouable**, au moins en lecture et en décisions simples, sinon un écran d'accueil mobile soigné | très haute | M-L | **bloquant pour la sortie publique** ; amende l'ADR 0007 ; lancé en premier |
| Diffusion 4 : moments spectaculaires (hémicycle animé, carte qui s'allume, « une » de journal) | haute | M | 3 s de vidéo chacun ; `dev-ux` |
| **Les 5 premières minutes, rythme de l'année, retours à chaque décision (juice), clarté de l'objectif** | très haute | M | `game-designer-experience` spécifie, `dev-ux` réalise ; vérifié par `panel-joueurs` chaque semaine |
| Diffusion 5 à 8 : défis (3 et un hebdomadaire, classement local), succès symétriques, mode présentation, appel à l'action Steam | moyenne à haute | S-M | ce qui ne tient pas avant le gel passe au J1b ou au J2, dans cet ordre |
| Arbre commun + 3 nœuds jouables par voie partielle (SD1-3, L1-3 : L5 n'est jamais prêt avant le mois 12 ; réserves de démo pour SD3 et L3, voir `j1-perimetre-demo.md`), les autres visibles et fermés | haute | S | symétrie |
| Ministre des Comptes publics comme voix du budget ; choix de l'hypothèse de croissance (basse, centrale, haute), jugé en avril | haute | M | règle après J1-C1, coupe-circuit si C1 n'est pas fusionné 4 semaines avant le gel |
| Carte « ce qui a bougé », flux de mobilité s'ils tiennent | haute | M | |
| Environ 200 fragments des mois 1 à 12, priorité aux variantes | haute | M | |
| Clés de traduction (français, anglais prévu), télémétrie facultative, hébergement statique versionné (`/v/N/`) | basse / haute pour nous | S-M | ADR « hôte web et bureau » et « i18n » |
| Page Méthode publique et mentions (« jeu de simulation, partis et entreprises fictifs, ni chiffrage de programme ni sondage ») | haute (confiance) | S | neutralité |

**Avant toute exposition publique** (réserve bloquante de la neutralité, sur ses cinq points ; les autres points ci-dessous sont des avis depuis le 2026-12-15) :
- R1 : barème, PFU, L3 et gagnants et perdants par décile ou par région restent fermés sans B10 testé dans les deux sens ;
- **valeur de α (POL-001, P1)** : il faut une fourchette sourcée, faute de quoi le rejet prévu ne peut pas être montré. C'est le nouveau point critique ;
- POL-003 : codes ParlGov (le MoDem est classé Conservative), règle appliquée sans exception ;
- noms des partis fictifs ;
- palette (P1 de la phase A) ;
- MV2 si le récit est livré.

**Sort du chemin critique de la démo :**
- le contenu des années 2 et 3 (J1-C5) : le moteur de 36 mois reste en place pour les robots ;
- travail détaillé, logement et mobilité détaillés (J1-C4) ;
- TAUX-2022 ;
- 200 parties de robots, ramenées à un robot statu quo et un robot par voie en fumée ;
- K2 ;
- D4, D5, D7, D9, D10 ;
- PFU, successions, taxe immobilière séparée.

Le reste devient la **clôture du J1**, ci-dessous.

**Critères de passage :**
- P0a 5 testeurs sur 5, P0b au moins 4 sur 5 ;
- CICE et IR-2020 verts, invariants verts ;
- rendement d'un point de chaque levier exposé, dans la fourchette des chiffrages publiés ;
- réserves bloquantes levées (neutralité et expérience) ;
- budget de performance tenu (au plus 3 Mo compressés) ;
- aucun appel réseau dans les tests.

**Agents principaux :**
- expérience (au moins la moitié des tâches restantes, décision de l'humain du 2026-12-15) : game-designer-experience,
  ux-designer, dev-ux, dev-interface, narrative-designer, designer-evenements, panel-joueurs (chaque semaine),
  testeur-de-jeu ;
- moteur et leviers de la démo : dev-moteur, econometre, eco-macro, eco-fiscalite, eco-travail, politologue ;
- neutralite (revue par lot hebdomadaire), conformite.
- En pause pendant le J1 : eco-logement, eco-europe, eco-ia, eco-comparee.

### J1b — Clôture du J1 et page Steam (avril à mai 2027)

**Contenu :**
- années 2 et 3 jouables ;
- épisodes ISF-IFI-2018, RETR-2010 et TAUX-2022 jugés. Ils glissent ici par décision écrite de l'humain ; leurs cibles ne bougent pas ;
- 200 parties de robots ;
- version de bureau : enveloppe retenue le 1er mars 2027 (ADR 0007 ; étude Tauri et Electron en février), démo de bureau du Next Fest ;
- page Steam : publiée en mars (J1), avec 5 captures et un teaser de 45 à 60 s tirés de vraies parties ; enrichie au J1b. L'écran de fin renvoie vers la liste de souhaits.

**Steam Next Fest de juin 2027** : décidé. Page publique et inscription avant la date limite, démo de bureau remise à temps (dates lues sur Steamworks le 2026-12-14 par veille, voir le calendrier du J1). L'étude Tauri passe dans le J1 (février-mars).

**Diffusion après la démo** (ADR 0006 point 29) :
- statistiques agrégées des parties : en ligne, avec consentement, jamais présentées comme un sondage, pas avant la fin
  de la période électorale ;
- scénarios d'actualité ;
- kits presse et enseignant ;
- vote du chat Twitch (version de bureau).

### J2 — L'arc du mandat (environ 8 semaines)

Ce qui rend le jeu vendable et la bande-annonce possible : on comble l'écart avec Democracy 4 et on garde nos atouts.

| Fonctionnalité | Valeur | Coût |
| --- | --- | --- |
| Mandat de 5 ans, présidentielle comme fin de partie, élections par circonscription sur la carte (point fort de la bande-annonce) | haute | L |
| Partis fictifs, groupes d'intérêt, grèves (K3 complète) | haute | L |
| Ministres (§17.1 : traits par paires, loyauté, démission, remaniement, scandales sur la conduite) | haute | M |
| Événements à choix (80 à 120) | haute | L |
| Dissolution, référendum ; cascade institutionnelle de la voie autoritaire | haute | M |
| Scénarios « Tension sur les taux » et « Récession » (pendant sourcé) | haute | S-M |
| Revenu disponible réel agrégé publié par le moteur (candidat pour la carte de fin, J1-DJ4) | moyenne | S |

**Critères de passage :** CARBONE-2018 et RETR-2023 verts ; résultats de 2024 reproduits par département à moins de 5 points.

**Agents :** politologue, institutions-fr, game-designer-systemes, narrative-designer, dev-carte, data-scientist.

### J3 — Largeur fiscale et sociale (environ 8 semaines)

| Fonctionnalité | Valeur | Coût |
| --- | --- | --- |
| 40 à 60 leviers (impôts principaux, dépense par grande fonction) ; contours et calendrier de la loi | haute | L |
| Arbres complets des 4 voies + arbre commun | haute | L |
| Retraites agrégées (âge, durée, indexation) ; assurance chômage simplifiée | haute / moyenne | M-L |
| Départements, 30 000 ménages, oracle OpenFisca à 1 € près | moyenne | L |
| Prime de risque, notation, K1 complet | haute | M |
| Bras de fer avec l'UE simplifié, capital diplomatique minimal | haute | M |

**Critères de passage :**
- recettes à ± 3 % par grand impôt ;
- TAXE-75, TVA-RESTO, IR-REC verts, ou biais affiché en permanence ;
- un nouvel épisode de validation des multiplicateurs (Mésange, OFCE).

### J4 — Accès anticipé payant (environ 8 semaines)

**Contenu :**
- version de bureau (Tauri ou Electron selon l'étude), anglais (noms des familles relus par la neutralité) ;
- succès et sauvegardes dans le nuage Steam ;
- direction artistique finale, environ 1 500 fragments ;
- équilibrage, 20 testeurs ;
- revue de neutralité complète ;
- page publique de validation (épisodes verts et rouges).

**Critères de passage :** aucun bug bloquant ; P0 tenus sur 20 testeurs ; budget de performance tenu ; tous les épisodes glissés verts ; règles d'accès anticipé de Steam respectées.

### Après le lancement : mises à jour et extensions (par domaine, pour toutes les voies)

| Contenu | Ancien jalon | Valeur | Coût |
| --- | --- | --- | --- |
| IA par métier, scénario « Choc de l'IA » (première grande mise à jour) | J5 | haute | L |
| Conseil de l'UE complet, OCDE et G20, retrait de l'UE (article 50), quand la sortie de l'euro est calculée | J4 | moyenne / haute | L |
| Marchés financiers, sièges sociaux, axes d'investissement, voisins réactifs, entreprises archétypes avec effet de marché | J5 | moyenne | L / M |
| Retraites par génération (cible du COR), prestations détaillées | J6 | moyenne / basse | L / M |
| Procédure parlementaire complète, Sénat, CMP, ordonnances, révision constitutionnelle | J3 | basse à moyenne | M |
| Modding documenté, atelier Steam (mods signalés « non officiels ») | J7 | moyenne | M |
| Objectif climatique et voie écologique ouverte à toutes les familles (comme les autres voies), avec le levier carbone complet et son épisode CARBONE-2018 | J3 | haute | M |

## 4. Risques

| Risque | Signal d'alerte | Parade |
| --- | --- | --- |
| Cœur macro (J1-C1) sur le chemin critique, **priorité absolue avec le barème** (ADR 0006 point 21) | C1 non fusionné au 15 janvier | Repli prévu : démo en « tranche B élargie », leviers en effet mécanique étiqueté ; coupe-circuit de la règle de récit |
| Chiffres publics contredits en pleine campagne (sommet de l'IR, emploi seulement calibré) | Un rendement d'un point hors des chiffrages publiés | Exposition commandée par la validation et contrôlée en CI ; étiquettes « effet mécanique », « calibré, non validé », « simplification de jeu » |
| Jeu lu comme un chiffrage de programmes ou un sondage pendant la campagne | Captures qui circulent hors contexte | Mentions, page Méthode, aucun préréglage « programme de… », aucune intention de vote par famille, aucune communication pendant la campagne officielle ; date de sortie (section 7) |
| Coupes asymétriques sous la pression de la date | Une voie perd ses instruments | Règle de périmètre fixée avant de choisir les contenus, vérifiée voie par voie |
| Rejet prévu non montrable au public (réserve P1-d de la neutralité, revue J1-N4) : α est fixée (triangulaire [0 ; 1], plafond théorique), mais l'exposition exige J1-C3 (ΔS fourni par FIN-) et une campagne appariée de 200 parties | J1-C3 non fusionné au 15 janvier, ou un verdict par voie qui change avec la variante haute | Repli « à recettes constantes » : rejet affiché seulement pour un brouillon sans variation mécanique de recettes, « non estimé » sinon, même texte dans les deux sens ; si le critère échoue, décision de l'humain |
| La récompense arrive trop tard pour un public venu du web | Moins de 35 % des parties ayant passé le dépôt du budget atteignent le bilan (télémétrie) | Première décision en moins de 5 min, retours mensuels, enjeu d'avril, tutoriel désactivable |
| Tauri : overlay Steam, webviews | Banc de déterminisme rouge sur une plateforme | Étude dès la fin mars ; Electron en repli |
| Devoir de réserve de l'humain | — | Avis du référent déontologue avant toute publication (section 7) |
| Démo sans mobilisation (E4 absente : ni K3 ni levée de P1-d au gel) | POL-004 non prête et J1-C3 non fusionné au 15 janvier | Le drame repose sur la chaîne de la ministre et les événements E1, E5 à E10 ; le directeur de jeu arbitre avant le gel |
| Budget de tokens et périmètre | Un jalon qui dépasse le double de son estimation | Revue de périmètre par le manager et l'architecte |

## 5. Prochaines étapes (les 3 prochains jalons)

1. **J1, démo « Budget 2028 »** :
   - terminer la phase B (socle moteur B3a, B4 à B10) ;
   - lancer J1-C1 au plus tôt ;
   - sourcer α ;
   - B10 ;
   - i18n et hôte web ;
   - gel le 15 février.
2. **J1b, clôture et page Steam** :
   - épisodes glissés ;
   - années 2 et 3 ;
   - étude Tauri ;
   - page « à venir ».
3. **J2, l'arc du mandat** : élection, partis, ministres, événements.

## 6. Décisions de l'humain déjà prises (rappel)

- Anonymat : le jeu est publié sous un nom de studio ; aucun lien avec les comptes X et TikTok de l'humain sans son accord explicite (ADR 0006, point 31).

- design.md §15 : 1 oui ; 2 option légère ; 3 oui ; 4 lecture (a) (ADR 0004, partie 1).
- IR-REC traité en premier au J1 : fait. Il reste rouge et sert d'épisode de calibrage ; la validation passe par IR-2020 ; R1 tient (ADR 0004, partie 3, points 6 et 9).
- Le plaisir prime sur le réalisme ; « Paradox moderne » ; critère P0 (points 11 et 13).

## 7. Décisions de l'humain du 2026-12-14 (validation de la roadmap)

1. Démo web publique début mai 2027, après le second tour. Page Steam publique et inscription au Next Fest de juin avant
   la date limite (25 avril 2027, lue sur Steamworks le 2026-12-14). La démo du Next Fest est la version de bureau.
2. Avis du déontologue ou des RH : relève de l'humain, sujet clos.
3. ISF-IFI-2018, RETR-2010 et TAUX-2022 reportés à la clôture du J1 (J1b). Leurs leviers restent fermés au public d'ici là.
4. Barème de l'IR fermé par défaut ; son ouverture est l'objectif prioritaire avant le gel du 15 février.
5. Démo arrêtée au mois 12 ; l'écran de fin invite à suivre le jeu sur Steam.
6. Levier carbone/énergie en « effet mécanique » et famille écologiste ajoutés à la démo, avec les mêmes règles que les autres.
7. narrative-designer propose 3 jeux de noms de partis fictifs, l'humain choisit. L'humain est responsable de traitement de
   la télémétrie ; la famille politique jouée n'est pas collectée. Nom du jeu et modèle de vente : plus tard ;
   **le nom du jeu doit être fixé avant la page Steam de mars 2027**.

**Méthode** :
- chaque tâche tourne dans son propre worktree ;
- le manager ne commite que les fichiers listés dans le rapport de l'agent ;
- le journal porte la date système ;
- on commite et on pousse souvent, avec une PR brouillon du jalon ouverte pour la CI.

## 8. Décisions de l'humain du 2026-12-15 (expérience de jeu)

1. **Rééquilibrage de l'équipe vers l'expérience.** Deux nouveaux agents : `dev-ux` (animations, mobile et
   responsive, accessibilité, carte de fin, moments spectaculaires ; `dev-interface` garde écrans, état et pont avec
   le moteur) et `game-designer-experience` (5 premières minutes, tutoriel, rythme, retours à chaque décision,
   clarté de l'objectif, avec `ux-designer` et `panel-joueurs`).
2. **Réserve bloquante expérience** du directeur de jeu, au même rang que celle de la neutralité, contre toute
   livraison qui dégrade P0 (finir et vouloir rejouer).
3. **Équilibre du J1** : au moins la moitié des tâches restantes portent sur l'expérience ; `panel-joueurs` passe sur
   chaque démo interne, au moins une fois par semaine. eco-logement, eco-europe, eco-ia et eco-comparee en pause
   pendant le J1, sauf demande précise ; les autres économistes ne servent qu'aux leviers de la démo.
4. **Neutralité allégée** : réserve bloquante sur cinq points (mêmes équations, aucune voie gagnante par
   construction, aucun effet hors moteur, aucune personne réelle, aucun « programme de parti ») ; ton, humour,
   parodie, palette, formulations, événements et succès deviennent des avis arbitrés par le directeur de jeu ;
   personnages partisans permis avec équilibre global ; leviers ouverts de préférence avec une `hypothese_de_jeu`
   expliquée ; revue par lot chaque semaine et avant chaque démo.

## Annexe A — Bilan du J0

| Critère de fin | État |
| --- | --- |
| `make test` et `make lint` verts | tenu |
| Épisode IR-REC dans ± 3 % | **non tenu** : −3,9 % ; clos par décision écrite de l'humain |
| Même empreinte après rejeu (Chromium, Firefox, WebKit, Python) | tenu |
| Fiche FIS-001 validée | tenu |
| Sources vérifiées | partiel (Légifrance inaccessible aux agents) |
| Budget de performance mesuré | tenu sous WSL2 ; images par seconde à mesurer à la main |
| Décision Rust ou TypeScript | tenu : ADR 0001, Rust |

## Annexe B — Points techniques et de contenu reportés (inchangés, à reclasser au fil des jalons)

Ils sont repris de la roadmap précédente :
- oracle Fraction ;
- seconde implémentation Python de FIS-001 à supprimer ;
- contrôle de la situation familiale ;
- `REJEU_DIVERGENT` ;
- page de banc hors du build ;
- durée active par tâche au journal ;
- crédit d'impôt par enfant et imposition individuelle (J3) ;
- zones franches (après le lancement) ;
- indice d'instabilité (`FIN-`, avec eco-macro, avant J1-C1) ;
- faille « à relever » de `tools/registres.py` (devops).
