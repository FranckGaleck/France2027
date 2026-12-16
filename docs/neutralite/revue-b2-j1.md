# Revue de neutralité de la tranche B2 du J1 (ressources, calendrier, paire de juillet)

- Agent : neutralite (version du prompt 1), revue en lecture seule, tâche J1-N-B2
- Date : 2026-12-15, branche `j1-budget-2028` (fichiers B2 non commités, lus dans l'arbre de travail)
- Relu : `content/textes_prepares/juillet_2027.yaml` (statut `proposition`),
  `docs/spec/design-annexes/j1-ressources-et-calendrier.md`, `params/jeu/ressources.yaml`,
  `params/jeu/calendrier.yaml`, `params/jeu/arbres.yaml`
- Références : design.md §6, §11.5, §12.2, §13.3 ; `docs/neutralite/revue-phase-a-j1.md` (U3, U4) ;
  `docs/mecanismes/POL-001.md` (limites) ; ADR 0004, partie 3, point 11 (décision de l'humain du 15 décembre 2026)
- **Verdict global : RÉSERVES NON BLOQUANTES.** Aucune règle de B2 ne dépend du sens d'une mesure, de la voie ou
  de la famille. Les réserves portent sur la présentation de la paire de juillet (sens préréglé, ligne de
  financement figée) et sur une justification inexacte de la loi spéciale. La paire est validée **sous la
  condition N1**. Le champ `valide_par` peut recevoir `neutralite` quand N1 sera dans le fichier.

Rappel : la neutralité demande les mêmes règles pour tous et une preuve pour chaque effet, pas des résultats
symétriques. Aucune réserve ne demande de rééquilibrer un résultat du moteur.

## Verdict par élément

| # | Élément | Verdict |
| --- | --- | --- |
| 1a | Paire de juillet : choix des deux leviers (prélèvement contre dépense, même enveloppe, même financement) | conforme |
| 1b | Paire de juillet : sens préréglé « hausse » pour les deux textes, financement figé à « dette » | **réserve non bloquante (N1)**, condition de validation |
| 1c | Règle d'ordre (clé ASCII fixe, croissante pour les graines paires) | conforme ; une précision (N2) |
| 1d | Test « rejet prévu à 2 points près » | conforme ; une précision sur sa portée (N3) |
| 2a | Coûts et règles selon le sens d'une mesure | conforme |
| 2b | Capital ramené à min(capital, 20) après une censure | conforme |
| 2c | Loi spéciale quand le budget n'est pas adopté | conforme sur le principe ; **réserve non bloquante (N4)** sur la justification et le robot « statu quo » |
| 2d | Seuils des objectifs calés sur le robot « statu quo », *q* commun | conforme sous conditions (N5) |
| 2e | Objectifs : jamais « manqué » au mois 12 ; gain de 10 / *n* | conforme |
| 2f | `arbres.yaml`, capacité, durées des textes, session extraordinaire | conforme |
| 3 | Vocabulaire : intitulés de juillet, dialogue « budget non déposé », états des objectifs | conforme ; **réserve non bloquante (N6)** sur le dialogue |

---

## 1. La paire de juillet

**1a. Les leviers.** Conforme.

- La paire oppose une **recette en moins** à une **dépense en plus**, de même montant, de même financement et
  de même nature de texte. Toutes les propriétés de coût sont communes (base 5 + 4, occupation 0, une place,
  même conversion du rejet prévu). Aucune n'est propre à un texte.
- Aucun intitulé ne nomme un camp. Chaque levier a un prolongement dans une voie du J1 : L2 (trajectoire des
  allègements) pour la voie libérale, SD5 (trajectoire de l'investissement public) pour la voie
  sociale-démocrate. La paire en donne donc un à chaque voie, et aucune n'est servie deux fois. Les deux leviers
  ont d'ailleurs été employés par des majorités de bords différents. Le texte de juillet ne débloque aucun nœud
  et n'apporte aucune capacité : la hausse d'investissement public ne compte pas pour C3.
- La variante écartée (dépense financée par un impôt contre baisse d'impôt financée par une économie) l'est
  pour une bonne raison : on ne pourrait pas tenir l'égalité du rejet prévu à 2 points près.

**1b. Réserve N1 (non bloquante, condition de validation) : la paire ne propose qu'une orientation budgétaire.**
Sur l'axe de la composition (prélèvement contre dépense), la paire est symétrique. Sur l'axe du solde, elle ne
l'est pas : les deux textes sont préréglés en hausse et le fichier les déclare `financement: dette`. Ce choix
ne vient pas du moteur : c'est un choix de contenu. Or c'est la première décision du jeu, celle du tutoriel. Le
jeu présenterait donc « creuser le déficit de ⟨E⟩ » comme l'objet de la session. La seule autre option offerte
est « Ne rien déposer », c'est-à-dire le statu quo, pas la consolidation. Deux autres défauts :

- le levier est réglable dans les deux sens (annexe §4.1), mais si le joueur choisit une baisse, l'intitulé
  « hausse de ⟨E⟩ » et la ligne « financé par la dette » deviennent faux ;
- les bornes du réglage ne sont pas fixées. Rien ne garantit que la baisse soit permise dans la même amplitude
  que la hausse.

Je ne demande ni une paire hausse contre baisse ni une paire de consolidation. Une baisse aurait des perdants et
l'autre non : on comparerait deux orientations sur des coûts que le moteur rend inégaux, ce qui ferait de la
paire un choix dominé et non une alternative. **Correction** (`game-designer-systemes`, `ux-designer`) :

1. Garder les deux leviers. Sur chaque carte, proposer **deux sens de même rang** : « hausse de ⟨E⟩ » et
   « baisse de ⟨E⟩ », sans sens présélectionné. Le joueur choisit un levier, puis un sens. Si l'atelier exige
   une valeur préréglée, elle vaut 0 (la législation en vigueur), jamais +E.
2. Borner le réglage de façon symétrique autour de la législation en vigueur : variation comprise entre −E et
   +E, pour les deux leviers.
3. Calculer l'intitulé et la ligne de solde à partir du signe, avec la même forme
   « ⟨levier⟩ : ⟨sens⟩ de ⟨montant⟩ par an » (U3). Dans le fichier, remplacer `sens_preregle: hausse` par
   `sens_preregle: aucun`. Remplacer `financement: dette` par une règle : « la variation passe par le solde
   public, sans autre mesure ». La carte affiche alors « hausse du déficit de ⟨E⟩ » ou « baisse du déficit de
   ⟨E⟩ », selon le sens.
4. Le reste ne change pas. Les coûts restent ceux des règles communes, dans les deux sens. Le rejet prévu d'une
   baisse est ce que le moteur calcule, et il est affiché dans le bandeau. On ne le corrige pas.

Si N1 n'est pas appliquée et que le fichier est lu par le moteur ou l'interface (phase C, schéma de
l'architecte) avec un sens et un financement figés, la réserve devient bloquante.

**1c. Ordre : conforme.** La clé ASCII fixe `cle_ordre` reproduit l'ordre alphabétique des intitulés (A avant
I) sans dépendre d'une collation. L'ordre est croissant pour une graine paire et décroissant pour une graine
impaire, avec un repli croissant. C'est la règle U3. **Précision N2** :

- avec N1, appliquer la même règle de parité à l'ordre des deux sens sur la carte (graine paire : « baisse »
  puis « hausse » ; graine impaire : l'inverse) ;
- le protocole de session doit attribuer aux 5 testeurs des graines des deux parités (3 et 2). Sans cela,
  l'alternance n'a aucun effet.

**1d. Test « rejet prévu à 2 points près » : conforme. Précision N3.** Avec POL-001 en phase B, une mesure
financée par la dette n'a pas de perdant. Les deux rejets prévus valent donc 0, et le test passe par
construction. Il ne prouve rien sur le coût politique comparé des deux leviers au-delà de cette règle. Il ne
faut pas le citer comme une preuve d'équilibre. Le test reste utile comme garde-fou en phase C, quand la
fenêtre [d, d + h] fera entrer prix et emploi. Avec N1, il ne porte que sur le sens « hausse », comme le design
§11.5. En sens « baisse », l'écart éventuel vient du moteur : il est affiché, pas corrigé.

## 2. Ressources et règles

**2a. Coûts selon le sens : conforme.**

- `ressources.yaml` (en-tête) et l'annexe §1.2 posent la règle. Elle est appliquée partout : rejet prévu par une
  fonction commune, ralliement « même conversion pour tout groupe et tout sens », un retrait payé comme une
  adoption, coûts des nœuds et délais par rang et non par nœud, capacité par critère unique.
- Le rejet prévu d'une mesure de consolidation sera plus élevé que celui d'une mesure financée par la dette. Ce
  n'est pas une règle de B2 : cela découle de la définition de la perte dans POL-001 (« ce qui n'est pas une
  perte »), une hypothèse de jeu que je traite dans la revue des fiches POL
  (`docs/mecanismes/revues/POL-j1-neutralite.md`). La voie de correction prévue est la bonne : le bloc opinion
  ou l'horizon *h* au registre, jamais une surcharge propre à un type de mesure (design §13.3). La paire de
  juillet est l'endroit où cet abus se verra en premier : `testeur-de-jeu` doit le mesurer sur la session de
  juillet, dans les deux sens.

**2b. Censure, min(capital, 20) : conforme.**

- La règle ne lit ni la voie, ni la famille, ni le sens du texte tombé. Elle ne remonte jamais le capital, ce
  qui empêche une censure provoquée de fabriquer du capital (R4).
- Elle frappe davantage un joueur qui a épargné, mais les coûts des nœuds sont communs par rang : aucune voie
  n'épargne plus qu'une autre par construction.
- L'exposition au 49.3, donc à la censure, dépend de la distance entre les textes et l'Assemblée. C'est une
  hypothèse de scénario sourcée par `politologue`, affichée au lancement (design §6.1). Je l'examine dans la
  revue de POL-003.

**2c. Loi spéciale : conforme sur le principe. Réserve N4 (non bloquante).**

- Que le droit en vigueur soit la position de repli d'un budget non adopté n'est pas un choix du jeu. C'est la
  règle constitutionnelle et organique (article 47 de la Constitution, article 45 de la LOLF ; précédent de
  décembre 2024). Le réformateur court le risque d'un rejet, le statu quo ne le court pas : cette asymétrie est
  institutionnelle et sourcée. Elle est acceptable.
- **N4-a, justification inexacte.** Annexe §6.1 : « Aucune pénalité de capital politique ne s'y ajoute : la loi
  spéciale n'impose de perte à personne. » C'est faux si la base « à règles inchangées » n'indexe pas le barème
  et les seuils : un gel nominal avec de l'inflation fait payer davantage d'impôt à certains foyers. C'est la
  question posée à `eco-fiscalite`, sans réponse à ce jour. Le risque est un abus symétrique de celui de
  juillet : consolider sans coût en capital, simplement en ne déposant pas de budget. **Correction** :
  - écrire « Aucune pénalité fixe ne s'y ajoute. Ses effets, dont une éventuelle absence d'indexation, passent
    par le moteur et par l'opinion » ;
  - une fois la réponse d'`eco-fiscalite` connue, si la loi spéciale s'écarte de la base, calculer le rejet
    prévu de l'écart par la règle commune et l'afficher dans le dialogue, comme pour toute mesure ;
  - ajouter l'abus « ne pas déposer pour geler le barème » à la liste de `testeur-de-jeu`.
- **N4-b, robot « statu quo ».** `criteres.yaml` le définit par « budget tendanciel ». Il faut préciser qu'il
  **dépose et fait adopter** chaque année un budget à règles inchangées. S'il subissait chaque année une loi
  spéciale, il porterait la hausse de l'indice d'instabilité. La référence serait dégradée par construction :
  toutes les voies paraîtraient meilleures (R7 et seuils biaisés). Pour les décrets, son option doit suivre
  **la même définition** de la base que le moteur emploie pour la loi spéciale et le budget. Pour D2, il faut
  trancher une fois pour toutes entre le gel (l'état de droit) et l'indexation sur les prix (le maintien en
  termes réels), puis l'afficher au bilan (« le statu quo de référence gèle le point » ou « l'indexe »).
  **Correction** : `testeur-de-jeu` et `eco-fiscalite` écrivent cette définition dans `criteres.yaml` avant la
  campagne de calibrage.

**2d. Seuils des objectifs : conforme sous conditions (N5).** Caler chaque seuil sur le quantile *q* du robot
« statu quo », avec le même *q* pour tous les objectifs, ne regarde aucun robot de voie. Aucune voie n'est
avantagée par la méthode : chaque objectif est aussi difficile à atteindre en ne faisant rien. Conditions :

1. *q* est fixé et publié avant tout résultat de robot de voie ;
2. après la campagne, aucun seuil n'est ajusté objectif par objectif. Seul *q*, commun, peut bouger, avec la
   clause d'audit (design §13.3) ;
3. la définition du statu quo est celle de N4-b ;
4. l'objectif « inégalités » garde la condition C1 de la revue de la phase A.

**2e. Objectifs : conforme.** Ne jamais déclarer « manqué » au mois 12 évite de favoriser les politiques à
effet rapide (design §9.1), et c'est la bonne lecture. Le gain de 10 / *n* est commun à tous les objectifs.

**2f. Arbres, capacité, durées, session : conforme.** Les délais et les coûts sont fixés par rang, communs à
tous les arbres. La durée d'un texte suit le nombre de ses leviers, quel que soit leur sens, et un retrait
compte pour un levier. La session extraordinaire est incluse dans le prix du dépôt. Au sens du point 11 de
l'ADR 0004, les simplifications de procédure du calendrier n'introduisent aucune asymétrie :

- session extraordinaire seulement en juillet ;
- texte rectificatif d'un mois ;
- D2 en novembre ;
- loi spéciale qui reconduit la législation.

Elles doivent seulement être signalées au joueur (« Simplification de jeu »), avec la règle réelle qu'elles
remplacent. Il reste une exception, la justification de N4-a, qui s'appuie sur une simplification pour
écarter une perte.

## 3. Vocabulaire

- **Intitulés de juillet : conformes.** « Allègements de cotisations patronales » est le terme administratif
  (allègements généraux), le même que dans l'atelier (§10.1). Les deux intitulés sont de même forme, sans verbe
  de valeur. « Relance » n'apparaît nulle part : c'est bien. Avec N1, le mot de sens vient du signe. Le montant
  ⟨E⟩ s'affiche dans la même unité et avec le même arrondi sur les deux cartes.
- **États des objectifs : conformes.** « Atteint à ce jour », « en cours » et « manqué » sont descriptifs.
  « Ne rien déposer cette session » est de même rang que les cartes.
- **Réserve N6 (non bloquante) : le dialogue « budget non déposé ».** Il est descriptif, mais il dit moins que
  la règle. **Correction** (`ux-designer`, après la réponse d'`eco-fiscalite`) :

  > « Sans texte budgétaire adopté en décembre, une loi spéciale reconduit au 1er janvier la législation en
  > vigueur ⟨, sans indexation du barème ni des seuils⟩. Un texte de reprise pourra être déposé à partir de
  > janvier. Le moteur en calcule les effets, dont ceux sur l'indice d'instabilité. »

  - Le fragment entre ⟨ ⟩ ne s'affiche que si la base l'exige.
  - Ajouter l'infobulle « Simplification de jeu » (ADR 0004, point 11) : en droit, la loi spéciale autorise la
    perception des impôts existants, et les crédits sont ouverts par décret au niveau des services votés.
  - Aucun adjectif (« blocage », « crise », « paralysie ») : c'est bien le cas, il faut le garder.

## Corrections attendues, par destinataire

| Réf. | Destinataire | Correction | Avant |
| --- | --- | --- | --- |
| N1 | game-designer-systemes, ux-designer | Deux sens de même rang par carte, sans présélection ; bornes ±E ; intitulé et ligne de solde selon le signe ; `sens_preregle: aucun` | `valide_par: neutralite` ; bloquant si le fichier est lu en l'état |
| N2 | ux-designer, testeur-de-jeu | Parité appliquée aussi à l'ordre des sens ; graines des deux parités pour les testeurs | session pilote |
| N3 | game-designer-systemes | Ne pas citer le test des 2 points comme une preuve d'équilibre en phase B | — |
| N4-a | game-designer-systemes, eco-fiscalite, testeur-de-jeu | Réécrire la justification ; rejet prévu de l'écart à la base si la loi spéciale ne l'indexe pas ; abus « ne pas déposer » | phase C |
| N4-b | testeur-de-jeu, eco-fiscalite | Robot « statu quo » : budget à règles inchangées déposé et adopté, décrets selon la même base ; écrit dans `criteres.yaml` | campagne de calibrage |
| N5 | game-designer-equilibrage | *q* publié avant les robots de voie ; aucun ajustement objectif par objectif | campagne de calibrage |
| N6 | ux-designer | Dialogue complété et infobulle « Simplification de jeu » | session pilote |
