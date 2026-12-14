# J1-B6a : trois jeux de noms de partis fictifs

Date : 2026-12-14. Auteur : narrative-designer. Statut : **propositions**. `content/partis.yaml` n'est pas modifié ;
l'humain choisit un jeu, puis `neutralite` et `conformite` relisent (ADR 0006, point 12).

## Règles appliquées à chaque jeu

- Un nom, un sigle et une phrase de présentation par famille, plus un nom pour le bloc `divers`.
- **Même registre et même longueur d'à peu près** pour toutes les familles d'un jeu ; aucun adjectif de valeur
  (progrès, liberté, justice, avenir, renouveau, patriote, république...), aucun terme péjoratif.
- Aucun nom, sigle, couleur ou symbole d'un parti réel. **Aucune couleur n'est proposée ici** : elle relève de
  `directeur-artistique`, qui évitera les couleurs historiques de chaque famille réelle.
- Les phrases de présentation décrivent le programme par ses axes, sans verbe de valeur ni comparaison entre familles,
  et de même forme : « Défend ... ; propose ... ». Aucun chiffre.
- Le moteur ne connaît que les identifiants. L'affectation d'un nom à une famille ne dit rien d'un parti réel.

## Phrases de présentation (communes aux trois jeux)

| id | Phrase (fr) | Phrase (en) |
| --- | --- | --- |
| gauche_radicale | Place la redistribution et la propriété publique au centre ; propose de réduire les écarts de revenus et de patrimoine par l'impôt et la dépense. | Puts redistribution and public ownership first; proposes to narrow income and wealth gaps through tax and spending. |
| sociale_democratie | Place la protection sociale et la négociation avec les partenaires sociaux au centre ; propose d'ajuster l'impôt et la dépense par étapes. | Puts social protection and bargaining with unions and employers first; proposes adjusting tax and spending in stages. |
| ecologistes | Place la réduction des émissions et la préservation des milieux au centre ; propose d'orienter l'impôt et l'investissement vers la transition énergétique. | Puts emission cuts and the protection of natural habitats first; proposes steering tax and investment towards the energy transition. |
| centre_liberal | Place l'initiative privée, la concurrence et l'ouverture des marchés au centre ; propose d'alléger les prélèvements sur les entreprises et de simplifier les règles. | Puts private initiative, competition and open markets first; proposes lighter levies on firms and simpler rules. |
| droite | Place l'équilibre des comptes publics et la continuité des institutions au centre ; propose de maîtriser la dépense et d'alléger les prélèvements. | Puts balanced public accounts and institutional continuity first; proposes restraining spending and lightening levies. |
| droite_nationale | Place l'identité nationale, la maîtrise des frontières et la préférence nationale au centre ; propose de conditionner certaines prestations et de réorienter l'effort public. | Puts national identity, border control and national preference first; proposes conditioning some benefits and redirecting public effort. |
| souverainistes | Place la décision nationale sur les règles économiques et monétaires au centre ; propose de renégocier ou de quitter certains engagements européens. | Puts national decision-making over economic and monetary rules first; proposes renegotiating or leaving some European commitments. |
| divers | Regroupe les listes et candidatures sans étiquette nationale commune. | Groups lists and candidacies with no common national label. |

Remarque : la phrase de `droite_nationale` reprend les mots du programme (« préférence nationale ») sans nom de
parti ni propos prêté ; `neutralite` vérifiera que l'intensité de la formulation est la même que pour les autres
familles.

## Jeu A : noms descriptifs sobres (« Parti de + thème central »)

Principe : le nom dit le thème central de la famille, par un nom commun de politique publique, sur une forme unique.

| id | Nom | Sigle | English | Homonymie (recherche web du 2026-12-14) |
| --- | --- | --- | --- | --- |
| gauche_radicale | Parti de la Redistribution | PRED | Redistribution Party | Aucun parti trouvé. Terme courant ; un mouvement réel emploie « redistribution » dans un programme (Nouvelle Donne), sans en faire son nom. |
| sociale_democratie | Parti de la Concertation Sociale | PCSO | Social Concertation Party (ou Social Bargaining Party) | Aucun parti trouvé. |
| ecologistes | Parti de la Transition Écologique | PTEC | Ecological Transition Party | Aucun parti trouvé. Proche de l'intitulé d'un ministère et d'un « Parti de la Résilience Écologique » (association enregistrée, nom différent) : risque de ressemblance faible à moyen, à faire examiner par `conformite`. |
| centre_liberal | Parti de l'Initiative Économique | PINE | Economic Initiative Party | Aucun parti trouvé. « Initiative » est très courant dans des noms d'associations de financement ; pas de parti. |
| droite | Parti de l'Équilibre Budgétaire | PEBU | Balanced Budget Party | Aucun parti trouvé. |
| droite_nationale | Parti de la Communauté Nationale | PCNA | National Community Party | Aucun parti trouvé (le plus proche est le « Parti de l'Unité Nationale » centrafricain, nom différent). |
| souverainistes | Parti de la Souveraineté | PSOV | Sovereignty Party | Aucun parti trouvé en France. Mot courant dans des associations ; sigle distinct de PSU. |
| divers | Listes Non Affiliées | LNA | Unaffiliated Lists | Aucun parti trouvé. |

Atouts : lisible d'emblée, aucune invention de marque. Réserve : le thème choisi pour chaque famille est un choix
éditorial ; `politologue` doit confirmer que chaque thème est bien celui que la famille met elle-même en avant.
Anglais : « libéral » n'apparaît pas dans ce jeu, donc pas de risque de faux ami.

## Jeu B : noms de mouvement (« Mouvement + objet de navigation »)

Principe : des noms sans contenu programmatique, tirés d'un même champ (instruments de navigation), pour que le nom
ne dise rien du camp. **Affectation sans choix éditorial** : les noms sont attribués dans l'ordre alphabétique des
identifiants de famille. C'est la phrase de présentation qui dit le programme.

| id (ordre alphabétique) | Nom | Sigle | English | Homonymie (recherche web du 2026-12-14) |
| --- | --- | --- | --- | --- |
| centre_liberal | Mouvement Astrolabe | MAST | Astrolabe Movement | Aucun parti trouvé. |
| droite | Mouvement Balise | MBAL | Beacon Movement | Aucun parti trouvé. |
| droite_nationale | Mouvement Cadran | MCAD | Dial Movement | Aucun parti trouvé. |
| ecologistes | Mouvement Compas | MCOM | Compass Movement | Aucun parti trouvé. Sigle MCOM générique : à vérifier à l'INPI. |
| gauche_radicale | Mouvement Gouvernail | MGOU | Rudder Movement | Aucun parti ni association trouvé. |
| sociale_democratie | Mouvement Méridien | MMER | Meridian Movement | Aucun parti trouvé. |
| souverainistes | Mouvement Sextant | MSEX | Sextant Movement | Aucun parti trouvé. |
| divers | Autres Mouvements | AMV | Other Movements | Aucun parti trouvé (nom générique ; sigle à vérifier à l'INPI). « Indépendants » est écarté : des partis réels l'emploient. |

Écarté : « Boussole ». Un parti réel (Les Patriotes) en fait une image de communication, ce qui crée une ressemblance
de symbole. « Équinoxe » et « Horizon » sont aussi écartés (parti réel nommé Équinoxe ; « Horizons » est un parti
réel).
Atouts : aucune connotation de camp, noms mémorisables. Réserves : le joueur ne devine pas la famille depuis le nom
(la phrase de présentation et un libellé de famille doivent toujours l'accompagner à l'écran) ; l'ordre alphabétique
doit être publié pour montrer l'absence de choix. Les noms de navigation sont un registre « neutre », mais
`directeur-artistique` doit éviter de leur associer des icônes qui rappellent un emblème réel.

## Jeu C : noms « à l'ancienne » (« Fédération + adjectif de famille »)

Principe : la forme d'un parti du début du XXe siècle, sur un seul type (« Fédération »), avec l'adjectif qui nomme la
famille dans le vocabulaire courant de la science politique.

| id | Nom | Sigle | English | Homonymie (recherche web du 2026-12-14) |
| --- | --- | --- | --- | --- |
| gauche_radicale | Fédération Collectiviste | FCOL | Collectivist Federation | Aucun parti trouvé. |
| sociale_democratie | Fédération Sociale-Démocrate | FSDE | Social-Democratic Federation | Aucun parti trouvé en France. Une « Social Democratic Federation » britannique existait au XIXe siècle (marxiste, dissoute) : sans rapport, mais nom anglais identique, **à signaler à `conformite`**. |
| ecologistes | Fédération Écologiste | FECO | Ecologist Federation | Aucun parti trouvé. Proche de « Les Écologistes » (parti réel) : ressemblance par le mot, faible à moyenne. |
| centre_liberal | Fédération Libérale-Centriste | FLIC | Centrist Market-Liberal Federation | Aucun parti trouvé. **Sigle FLIC : argot pour policier, à changer, par exemple « FLCE ».** |
| droite | Fédération Conservatrice | FCON | Conservative Federation | Aucun parti trouvé en France. En anglais, « Conservative » renvoie à un parti réel britannique : **à éviter en version anglaise, préférer « Federation of the Right »**, ou conserver le français. |
| droite_nationale | Fédération Nationale | FNAT | National Federation | Risque de ressemblance avec des partis réels portant « National » dans leur nom : **à écarter sauf avis contraire de `conformite`**. |
| souverainistes | Fédération Souverainiste | FSOU | Sovereigntist Federation | Aucun parti trouvé. |
| divers | Fédération des Sans-Étiquette | FSE | Federation of the Unlabelled | Aucun parti trouvé. |

Atouts : sonorité « historique ». Réserves : c'est le jeu le plus exposé aux ressemblances (adjectifs identiques à
des noms de partis réels) et au registre inégal (« Nationale » nomme une idée, « Conservatrice » une disposition).
Je le range troisième.

## Traduction anglaise : points d'attention

- « libéral » : en anglais américain, « liberal » désigne la gauche modérée. Pour `centre_liberal`, écrire
  « market-liberal » ou « classical-liberal » dans toute chaîne de la famille ; le jeu A évite le problème
  (« Economic Initiative »).
- « droite », « conservateur » : éviter « Conservative » (parti réel) et « Republican » (parti réel).
- « souverainiste » : « sovereigntist » est compris ; « Sovereignty Party » est plus clair.
- « Fédération » : « Federation » ; « Mouvement » : « Movement » ; les sigles ne changent pas entre les langues.

## Recommandation

Classement de mon point de vue : **A** (lisible, sans marque inventée, sigles sans collision relevée), puis **B**
(le plus neutre par construction, au prix de la lisibilité), puis **C** (le plus exposé aux ressemblances). C'est
l'humain qui tranche.

## Limites de la vérification d'homonymie

La recherche web générale ne remplace pas le contrôle de `conformite` : aucune consultation du répertoire national
des partis du ministère de l'Intérieur, du registre INPI des marques ni du Journal officiel (associations). Les
résultats « aucun parti trouvé » signifient « rien dans les premiers résultats d'une recherche exacte ». Les noms
de partis réels cités ci-dessus ne le sont que pour exclure une ressemblance.
