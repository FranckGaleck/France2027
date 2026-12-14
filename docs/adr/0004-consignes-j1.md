# ADR 0004 — Consignes du jalon 1 « Budget 2028 » (première partie : décisions de l'humain et reprise d'IR-REC)

- Statut : partie 1 acceptée ; partie 2 (plan) validée par l'architecte et le directeur de jeu, soumise à l'accord
  de l'humain.
- Date : 2026-12-14
- Auteur : manager
- Références : `docs/spec/80-jalons.md`, `docs/spec/design.md` §15, `docs/ROADMAP.md` (prérequis du J1),
  ADR 0002 (décisions 13 à 16), `validation/diagnostics/IR-REC-2026-12-14.md`,
  `docs/neutralite/revue-fin-j0.md` (R1).

## Décisions de l'humain (14 décembre 2026, design.md §15)

1. **Rythme** : accepté. `10-vision-et-jouabilite.md` dit désormais : un mois ordinaire en 1 à 3 minutes,
   un temps fort en 5 à 20 minutes, une année en 80 à 100 minutes, un mandat en 6 à 10 heures.
2. **Finir une partie (critère du J1)** : option légère. Les 5 testeurs extérieurs finissent sans aide
   le tutoriel et la première année complète (environ 2 heures) ; `80-jalons.md` est modifié. Le rythme
   de la partie de 3 ans sera testé au J2-J3. Le critère « partie de 3 ans jouable sans erreur » reste.
3. **Famille choisie, arbres ouverts** : accepté. Le joueur choisit sa famille politique et ses
   objectifs ; tous les arbres sont ouverts ; « voie » désigne un arbre et le robot qui le joue.
4. **Études et nœud C1** : lecture (a). Les études sont ouvertes à tous dès le début ; C1 les rend plus
   rapides et permet d'en mener deux à la fois. `20-modele-economique.md` n'est pas modifié.

## Reprise d'IR-REC, première tâche du J1 (procédure fixée avant tout calcul)

1. **Contrôle du sommet pré-enregistré.** `econometre`, qui n'a pas construit la population, choisit une
   grandeur de contrôle de la part des revenus hors barème au sommet de la distribution, tirée d'une
   source publiée **hors impôt** (ni l'impôt au barème, ni le prélèvement forfaitaire, ni aucun autre
   impôt), avec sa tolérance. Il l'écrit et le manager la commite **avant** toute nouvelle construction
   de population et tout calcul d'impôt. S'il n'existe aucune source de ce type, il l'écrit et la
   procédure passe directement au point 4.
2. **Une seule passe de correction** par `data-scientist`, jugée sur ce contrôle et sur les contrôles
   existants, sans regarder l'impôt ni les témoins ; IR-REC.yaml reste gelé (cible, marges, témoins).
3. **Revalidation** par `econometre` : verdict de la règle de `60-validation.md`, sans ajustement.
4. **Si IR-REC reste rouge**, il devient explicitement un épisode de **calibrage** rouge documenté, et la
   validation de FIS-001 et de la population passe par un épisode distinct, préparé sans avoir vu son
   résultat (IR-2020 ou QF-2013, choisi par `econometre`). Aucune troisième passe sur IR-REC.
5. `validation/jalon_courant.yaml` passe à 1 seulement après le point 3 (ou 4), avec une décision écrite
   dans `validation/decisions.yaml` si un épisode bloquant reste rouge.
6. **Condition d'exposition** (neutralité R1, directeur de jeu) : le levier du barème de l'IR, le PFU,
   le régime des impatriés et les gagnants et perdants par décile ou par région ne sont montrés aux
   testeurs qu'avec IR-REC vert, ou avec le biais chiffré du sommet affiché.

## Partie 2 — Plan du J1

Validé par l'architecte et le directeur de jeu (`PLAN VALIDÉ`, 14/12/2026). Changements depuis la v1 : tous les points de l'architecte (1 à 7, contenu de A4a) et du directeur de jeu (1 à 8)
sont repris ; ils portent sur l'ordre, pas sur le périmètre.

### Critères de fin (80-jalons.md, modifiés par l'humain le 14/12)
Partie de 3 ans jouable sans erreur (robots et partie interne) ; ISF-IFI-2018, CICE, RETR-2010, TAUX-2022 verts ;
invariants comptables verts ; 200 parties de robots sans stratégie dominante ; 5 testeurs extérieurs finissent sans aide
le tutoriel et la première année (juin 2027 à mai 2028, mois 1 à 12, ~2 h) et donnent ≥ 7/10 ; budget de performance tenu.

### Règles transverses
- Épisodes et CI : `jalon_courant` passe à 1 à la fin de la phase 0, mais chaque épisode du J1 n'est bloquant qu'à
  partir de la PR qui le livre (champ par épisode, ou décision écrite dans `validation/decisions.yaml` qui expire au tag
  `j1`) ; fixé par econometre et devops avant la première PR intermédiaire.
- Population : `menages.json` verrouillé pendant la phase 0 ; ensuite une seule reconstruction groupée (pensions,
  situation familiale, contrôle d'âge ; segments si pas déjà ajoutés en B0), jugée sur des contrôles hors impôt ; IR-REC
  (ou IR-2020) relancé en non-régression, rapporté, jamais retouché ; `banc_j0.json` régénéré dans le même commit (A3).
- Contenu prioritaire : ce que jouent les testeurs (mois 1 à 12) passe avant ce qui ne sert qu'aux années 2 et 3.
- PR : une PR par phase, et une PR par bloc en phase C ; tag `j1` sur la dernière.

### Phase 0 — Reprise d'IR-REC (en cours ; ADR 0004)
- T0.1 econometre : contrôle du sommet pré-enregistré (en cours) → commit avant tout calcul.
- T0.2 data-engineer : données du contrôle dans `validation/donnees/` (si besoin).
- T0.3 data-scientist : une passe de correction de la population.
- T0.4 econometre : revalidation ; si rouge, IR-REC → calibrage, épisode distinct IR-2020 ou QF-2013.
- T0.5 manager + econometre + devops : `jalon_courant` → 1 avec la règle « épisode bloquant à sa PR » ; décision écrite
  si un épisode reste rouge.

### Calendrier
Indice 0 du moteur = création de la partie ; mois 1 = juin 2027 ; date de départ = paramètre de nature `jeu` (A4a).

### Phase A — Contrats et cadrage (en parallèle de la phase 0)
1. A6 directeur-jeu : amendement de design.md §5, §6.4 (atelier de loi par étapes) et §11 à §13 (première année = mois 1
   à 12 ; bilan d'étape au mois 12 : écart au statu quo, révélation du monde caché après le questionnaire ; P1, P2, P3,
   P7, P12 recalés).
2. A7 game-designer-equilibrage : `playtest/criteres.yaml` publié juste après A6 (avant toute partie interne).
3. A3 econometre : squelette de `JEU-001` (conseillers, estimations provisoires, études) ; puis cibles gelées des 4
   épisodes du J1 (sources, marges, témoins) avant tout calibrage.
4. A4a architecte, après A6 et le squelette de JEU-001 : amendement A4a de l'ADR 0003 (calendrier et trimestre agrégé des
   trois mois ; `Etat` v2 et flux `monde`, `chocs`, `estimation`, `ensemble` ; estimations provisoires pures sans
   lecture du monde caché ; ensemble pur par membre ; `Lot` et refus structurés, `bornes(id)` ; unités de jeu ;
   politique de versions des sauvegardes).
5. A2 devops : CI (`F2027_EXIGER_MOTEUR` sur le job web, artefact Playwright, règle des épisodes par PR, types de
   commit), prérequis hors dépôt, port et dossier de build configurables, `wasm-opt`.
6. A5 ux-designer : parcours du J1 et maquettes, dont le script du tutoriel (juin à décembre 2027), l'écran de
   lancement, le tableau de bord, l'atelier de loi avec bandeau de coût, les pauses, « Pourquoi ce chiffre ? ».
7. A8 directeur-artistique : palette neutre, échelle séquentielle à classes, échelle divergente neutre.
8. A4b architecte (avant la phase C) : contrats macro (branches, blocs, territoires), corrélations par école dans le
   monde caché, cache des foyers de FIS-001.

### Phase B — Tranche verticale : les mois du tutoriel sur un levier (barème de l'IR, test interne)
- B0 data-scientist (après la phase 0) : colonne `segment` (~30 segments) dérivée des variables existantes, sans
  repondération ni nouveau tirage (l'impôt ne bouge pas par construction ; sinon ce serait une seconde passe sur IR-REC).
- B1 politologue : fiches `POL-` (rejet prévu par segment, horizon h, aversion à la perte, popularité → capital
  politique, Assemblée de départ sourcée, seuil de mobilisation).
- B2 game-designer-systemes : ressources du J1 en `params/jeu/` ; avec neutralite, choix de la paire de textes de
  juillet.
- B3 dev-moteur : boucle mensuelle selon A4a, ressources, file parlementaire minimale, commande atomique et refus,
  tirage indépendant du monde caché, ensemble (bandes dégénérées en B : effet mécanique étiqueté) et test
  « parallèle = séquentiel ».
- B4 dev-interface : tableau de bord, atelier de loi du barème par étapes, avancer d'un mois, « Pourquoi ce chiffre ? »,
  étiquette d'effet mécanique testée hausse et baisse, télémétrie de test hors moteur (P7, P8) : côté hôte (Worker ou interface), n'écrit rien dans `Etat` ni dans le journal,
  désactivée par défaut, aucun appel réseau dans les tests ; B8 vérifie la même empreinte avec et sans télémétrie.
- B5 dev-carte : carte branchée sur la partie, domaine fixe, classes, sélecteur de calque, curseur temporel.
- B6 narrative-designer : fragments des mois de juin à décembre 2027 pour la tranche.
- B7 testeur-de-jeu : partie interne de la tranche avec les seuils publiés ; premier robot (statu quo).
- B8 qa : non-régression et déterminisme de la tranche.
- B9 dev-perf : mesure en fin de B (pas mensuel, ensemble, 200 parties de 36 mois avec prévisions aux seuls points de
  décision).
- B10 (obligatoire depuis l'issue de la phase 0 et la réserve D1 de la neutralité) : econometre chiffre le biais du sommet par tranche et par décile,
  ux-designer et dev-interface l'affichent avec « gagnants et perdants », neutralite valide.
- Humain, fin de B : recrutement de 2 testeurs pilotes (tutoriel seul, après la conception de la première année) et
  des 5 testeurs du critère (phase E).

### Phase C — Modèle économique, ordonné par apparition dans les mois 1 à 12 (une PR par bloc)
- Reconstruction groupée de la population (data-scientist) et données (data-engineer : 5 blocs voisins, macro,
  logement, emploi).
- Ordre des fiches, chacune selon le circuit fiche → revues → code → validation :
  1. paire de juillet (cœur `MAC-`, allègements `TRA-`) : fiches en tête ; son code passe dans la PR du cœur macro ou après ;
  2. cœur macro stock-flux 10 branches, `FIN-` finances publiques, règles européennes de base en bornes (eco-europe,
     institutions-ue) ;
  3. leviers du budget (CSG, TVA, IS, PFU, taxe immobilière, successions, emploi public, minima, investissement public) ;
  4. `POL-` complet et Parlement simplifié (institutions-fr), SMIC (D1) ;
  5. travail, retraites (RETR-2010), logement (TAUX-2022), mobilité 3 flux ;
  6. ce qui ne sert qu'aux années 2 et 3 (D10 courbe des taux, extensions).
- Monde caché complet (corrélations) ; invariants comptables (qa et econometre) ; validation des 4 épisodes, chacun
  bloquant à sa PR.

### Phase D — Jeu de la première année (en parallèle de C, dès la fin de B ; code seulement avec fiche validée)
- Règle de l'architecte : fiches, YAML et fragments avancent en parallèle ; le code des décrets et crises ne remplit
  que les sections d'`Etat` prévues par A4a (aucun changement de disposition sans amendement) et n'est intégré qu'après la
  fusion du bloc de C dont il lit les variables.
- game-designer-systemes : 7 nœuds communs, décrets annuels ou récurrents, crises K1 et K3 d'abord ; puis deux voies
  partielles (6 nœuds), nœuds de réserve, K2, autres décrets.
- narrative-designer : fragments des mois 1 à 12 (dont janvier à mai 2028 non guidés), puis le reste des 300.
- dev-interface : écran de lancement (famille, objectifs), arbres, décrets, crises, tutoriel complet, bilan d'étape.
- neutralite : arbres, décrets, crises, textes (tableau 9.4).
- Pilote de 2 testeurs sur le tutoriel (hors des 5).

### Phase E — Robots, équilibrage, testeurs
- testeur-de-jeu : robots v1 par voie et statu quo, 200 parties de 3 ans, partie interne complète, abus.
- game-designer-equilibrage : ajustements des échelles communes, validés par directeur-jeu.
- 5 testeurs extérieurs sur le tutoriel et la première année : protocole, télémétrie, questionnaire.

### Phase F — Clôture
qa, dev-perf, revues de fin (architecte, directeur-jeu, neutralite), ROADMAP, PR finale, tag `j1`.

### Agents activés
Colonne « Actif dès J1 » de `docs/equipe.md`, par phase ; `veille` et `eco-ia` non activés sauf besoin ponctuel ;
`conformite` pour chaque source ou dépendance nouvelle.

### Points pour l'humain
- Recrutement de 2 testeurs pilotes et de 5 testeurs extérieurs (fin de la phase B).
- Vérifications sur Légifrance (CGI art. 1417 IV, articles du barème, liens JORFTEXT des lois 2025-127 et 2026-103).
- Mesure graphique manuelle de `perf/rapport-j0.md` (facultative).
- Budget de tokens : le J1 est estimé à 7 à 9 semaines ; une phase à la fois, avec un point d'étape à chaque PR de phase.

## Partie 3 — Décisions du manager en cours de phase A (2026-12-14)

1. **Budget de performance** (`50-moteur.md`, proposition de l'architecte, A4a point 18) : 20 ms au 95e centile pour
   le pas mensuel sans l'ensemble ; 0,5 s au plus pour le pas complet avec l'ensemble ; la mémoire du groupe de Workers
   de prévision est mesurée en B9 avant d'avoir un plafond.
2. **Sauvegarder puis recharger avant `Terminer`, ou rejouer le même monde** : accepté comme limite connue d'un jeu
   solo sans serveur (A4a, question 2). Aucune mesure contre ; le bilan l'indique au joueur.
3. **Trimestres antérieurs au départ** : ce sont des scénarios (le 1er trimestre 2027 n'est pas encore publié), étiquetés
   comme tels dans les données et dans l'interface (A4b, data-engineer et eco-macro).
4. **Aide de l'observateur** : un événement `aide_observateur` (une touche dans la version de test) instrumente le relevé
   de P3.
5. **Audit de R1** : si l'audit attribue une stratégie dominante à des mécanismes sourcés, la décision revient à l'humain
   (neutralité).
6. **Issue de la phase 0 (T0.4)** : la passe de correction n'a rien changé (le contrôle du sommet tient, S = 60,9 %) ;
   IR-REC reste rouge à l'identique (94,070 Md€, −3,9 %). Point 4 appliqué : IR-REC reste un épisode de **calibrage**
   rouge documenté ; la validation de FIS-001 et de la population passe par IR-2020, rendu évaluable en parallèle de la
   phase B (ADR de chargement par millésime, paramètres de 2020, données, population de 2020, évaluateur).
7. **Blocs de la phase C et règle « bloquant à sa PR »** (champ d'épisode `bloquant_des`, liste `livraisons` de
   `validation/jalon_courant.yaml`, `--cloture` au tag) :
   - `J1-C1` cœur macro stock-flux, finances publiques, règles européennes en bornes, paire de juillet ; `J1-C2` leviers
     du budget ; `J1-C3` opinion complète, Parlement simplifié, SMIC ; `J1-C4` travail, retraites, logement, mobilité ;
     `J1-C5` années 2 et 3 ; `J1-IR2020` épisode IR-2020.
   - Épisodes : IR-2020 → `J1-IR2020` ; CICE → `J1-C1` ; ISF-IFI-2018 (et variantes) → `J1-C2` ; RETR-2010 (et
     variantes) → `J1-C4` ; TAUX-2022 → `J1-C4`. Ajouter ce champ à IR-2020.yaml, gelé, est autorisé : il ne touche ni
     la cible, ni les marges, ni les témoins.
8. **Cibles des épisodes du J1 (A3c, econometre)** :
   - **CICE** : la fourchette « 50 000 à 250 000 emplois » de `60-validation.md` n'apparaît dans aucune source ouverte ;
     la fourchette publiée de même nature la plus proche, 110 000 à 281 000 emplois (Ducoudré et Yol 2018, cités par la
     Banque de France, bulletin 231-6), est retenue et la ligne de la spécification est corrigée. Le document de travail
     de l'OFCE est ouvert et vérifié avant tout calibrage.
   - **TAUX-2022** : aucune évaluation causale publiée ; la trajectoire historique des taux est imposée en exogène, et la
     règle [0,5 v ; 1,5 v] (ou « même signe ou nulle » si |v| < 2 %) est approuvée, gelée avant toute lecture des valeurs.
   - **ISF-IFI-2018** : l'épisode est un critère de fin du J1 ; une fiche « patrimoine des ménages et impôts sur la
     fortune » (ISF et IFI comme un même mécanisme d'assiette paramétrable, qui sert aussi le levier « taxe sur la
     détention immobilière ») est ajoutée au bloc `J1-C2` (eco-fiscalite avec eco-logement).
   - **ISF-IFI-2018-DIVIDENDES** : la fourchette déduite (4,5 à 9 Md€) est gardée ; sa déduction est relue par
     verificateur-sources et neutralite avec la fiche du PFU ; repli : statut `qualitative`.
   - **Témoins qualitatifs** (investissement pour CICE et ISF) : règle de lecture « l'intervalle à 80 % de l'effet
     contient 0 » ; rapportés, jamais bloquants.
   - Les sources nouvelles des épisodes sont vérifiées par verificateur-sources avant que `jalon_courant` passe à 1.
9. **Décisions de l'humain du 14 décembre 2026** : (a) réserve bloquante D1 de la neutralité appliquée — design.md
   §11.4 ne permet plus de lever la condition R1 par IR-2020 ; seul IR-REC vert ou le biais chiffré affiché (B10, désormais
   obligatoire) l'autorisent ; (b) décision écrite couvrant IR-REC rouge au J1 (`validation/decisions.yaml`) ; (c) phase B
   et préparation d'IR-2020 lancées en parallèle.
10. **CICE, champ de la cible** : la cible est l'emploi **salarié marchand** en niveau 2015, 111 000 à 281 000 (OFCE,
   document de travail 2018-30, tableau 12, p. 26), qui est la grandeur écrite par la source d'origine ; la fourchette de
   110 000 citée par la Banque de France est un arrondi. Correction faite avant tout calibrage.
11. **Décision de l'humain du 14 décembre 2026 : le plaisir de jeu passe avant le réalisme quand ils divergent.**
   - **Compromis permis.** Une règle peut être simplifiée ou stylisée si cela rend le jeu plus lisible, plus rythmé ou plus amusant :
     - procédure parlementaire et institutions ;
     - calendrier, délais et nombre d'étapes ;
     - ressources ;
     - granularité (segments, leviers, nombre de décisions par mois).
   - **Conditions d'un compromis.** Chaque compromis :
     - est écrit dans la fiche ou l'annexe concernée, avec la règle réelle qu'il remplace ;
     - est signalé au joueur s'il touche à une institution ou à un chiffre affiché (écran Sources ou infobulle « Simplification de jeu »).
   - **Hors compromis.**
     - La neutralité : mêmes équations et mêmes coûts dans les deux sens, aucune voie gagnante par construction.
     - Les règles « aucun chiffre sans source » et « aucune constante en dur ».
     - Le déterminisme.
     - La validation des épisodes historiques. Un mécanisme économique peut être simplifié pour le jeu, mais il doit rester validé.
   - **Arbitre.** Le directeur de jeu arbitre réalisme contre plaisir, et le manager tranche en cas de désaccord avec un spécialiste.
   - **Mise en pratique.** Les revues des spécialistes (institutions-fr, économistes) distinguent « faux et trompeur » (à corriger) de « simplification acceptable » (à signaler). Seul le premier bloque.
12. **Le joueur est le Président de la République** (précision de forme, cohérente avec `10-vision-et-jouabilite.md` :
   « la défaite est commune : perdre la présidentielle »). Une censure renverse le Gouvernement, pas le joueur : le texte
   tombe, un nouveau Premier ministre est nommé (délai de formation d'un mois), la partie continue (design.md §15, J1).
   La dissolution (art. 12) n'est pas modélisée au J1 et va à la roadmap.
13. **Orientation de l'humain du 14 décembre 2026 : un « Paradox moderne », pas une simulation exacte.**
   - **Principe.** Le réalisme sert la crédibilité des conséquences ; il n'interdit pas les choix ambitieux.
   - **Critère prioritaire du J1** : un testeur extérieur finit sa partie et veut rejouer.
   - **Place de la validation.**
     - La précision de validation reste exigée pour la crédibilité des chiffres, mais ne passe pas devant ce critère.
     - En cas de conflit de calendrier ou de moyens, l'expérience de jeu de la tranche B est servie d'abord.
     - Les épisodes du J1 restent jugés, et un échec reste écrit.
   - **Tâche confiée au directeur de jeu** (J1-DJ-PDX) : une note courte dans `docs/spec/design.md`, sur les points suivants :
     - personnages ;
     - grandes options à fort enjeu ;
     - scénarios de départ ;
     - économie sur la carte ;
     - impuissance et lenteur rendues jouables.
   - **Mini-version au J1, si elle tient dans le calendrier** : un ministre-personnage, et un choix de récit sur le texte budgétaire.
   - **Règles qui restent hors compromis** (point 11) :
     - aucune personne réelle ;
     - mêmes règles pour toutes les familles ;
     - aucun effet de jeu hors du moteur.
14. **Mini-version « Paradox » du J1** (décision du manager, sur la note du directeur de jeu, design.md §17.6).
   - **Retenue en deux temps** :
     - **(a) tranche B** : la ministre des Comptes publics, personnage fictif, est la voix du budget. Cela représente une douzaine de fragments en B6, un emplacement de portrait en B4 et un nom dans le contenu. Elle n'obéit à aucune règle de jeu ;
     - **(b) phase C, après J1-C1** : le choix de l'hypothèse de croissance au dépôt (prudente, centrale ou volontariste), jugé en avril sur le trimestre publié. Une seule règle, de gain moyen nul pour un joueur sans information, nouvelle fiche JEU- courte.
   - **Compensation** :
     - D9 (réquisition) passe au J3, avec K3 ;
     - D10 (maturité des émissions) passe au J2.
   - **Critères de plaisir** : `playtest/criteres.yaml` passe en v3. Il prend comme critères prioritaires P0a (finir), P0b (vouloir rejouer) et P0c (rejouer pour de vrai), selon le §17.7 de design.md.
   - **Relectures à faire** :
     - par neutralite : la note §17 et la mini-version ;
     - par conformite : les noms des personnages (homonymes).
15. **Base de référence et statu quo** (décision du manager, sur B2 essai 2).
   - **Base de référence.** La base de référence du budget est la législation en vigueur, plus l'indexation usuelle sur la prévision d'inflation des conseillers. Ne pas déposer de budget revient à déposer un budget qui ne change aucun paramètre en vigueur. Les deux options donnent la même législation et le même rejet prévu.
   - **Robot statu quo.**
     - Chaque année, il dépose la base de référence sans modification.
     - Ses décrets suivent la même base.
     - Pour D2, il retient l'indexation sur les prix plutôt que le gel. Le gel reste noté comme variante de sensibilité.
   - **Conversion de la popularité en gain.** Les bornes retenues sont celles de `params/jeu/ressources.yaml` : 0,05 et 0,55. POL-002 s'y aligne.
