## Politique, opinion, institutions et événements

L'opinion de chaque segment vient de ce que l'économie lui fait (portefeuille, patrimoine, risque d'emploi) et de ce qu'il pense de l'économie du pays, filtré par ses attaches partisanes et ses valeurs. Le vote en découle par un modèle de choix calibré sur les résultats par commune. Les institutions sont des règles, pas des probabilités : la Constitution s'applique telle qu'elle est.

### Segments de population

- **Population synthétique** : 30 000 ménages pondérés, chacun avec décile de niveau de vie, âge, statut (salarié du privé, fonctionnaire, indépendant, retraité, chômeur, étudiant ou inactif), statut d'occupation (propriétaire, accédant, locataire du privé, locataire HLM), diplôme, territoire et type de commune (centre, banlieue, périurbain, rural).
- **Segments affichés** : une trentaine de regroupements lisibles (« retraités propriétaires », « jeunes actifs locataires des grandes villes », « indépendants ruraux »…), et tout croisement à la demande.

### Opinion

- **Évaluation personnelle** : variation du revenu disponible, du patrimoine perçu et du risque de chômage, avec aversion aux pertes (une perte pèse plus qu'un gain égal ; le coefficient est un paramètre sourcé).
- **Évaluation du pays** : chômage, inflation, croissance, dette, telles que perçues (avec retard et biais médiatique).
- **Valeurs et sujets non économiques** : chaque segment a des positions sur trois axes (économique, culturel et identitaire, européen) et une saillance des sujets ; ces sujets ne sont pas des leviers au J1 mais pèsent dans le vote.
- **Rejet** : une mesure perçue comme une perte injuste crée un rejet du gouvernement qui décroît lentement ; le jeu affiche combien de personnes rejettent le gouvernement et quelles mesures l'expliquent, par segment et territoire.
- **Calibrage** : popularité de l'exécutif et épisodes de référence (taxe carbone 2018 et gilets jaunes, retraites 2023), à valider en ordre de grandeur et en dynamique, pas au point près.

### Vote et partis

- **Modèle** : logit multinomial par segment, avec la distance aux positions des partis, l'évaluation du gouvernement, l'attache partisane (inertie) et la notoriété des chefs.
- **Calibrage** : résultats 2022 et 2024 par commune croisés avec Filosofi et le recensement (inférence écologique, avec ses biais connus), ajustés aux tris par groupe publiés par les instituts.
- **Sondages du jeu** : tirés du modèle avec erreur d'échantillonnage et effets d'institut fictifs, étiquetés « projection du modèle ».
- **Partis** : position, adhérents (modélisés), trésorerie (calibrée sur les comptes CNCCFP), chefs avec popularité et traits, stratégie de coalition simple.
- **Groupes d'intérêt** : syndicats de salariés, organisations patronales, agriculteurs, retraités, élus locaux, fonction publique ; chacun a une base, des revendications et une capacité de mobilisation.
- **Grèves et manifestations** : déclenchées quand le rejet d'une base dépasse un seuil et qu'un groupe appelle à mobiliser ; coût en production et en opinion ; **hypothèse de jeu** calibrée qualitativement sur 1995, 2010, 2019-2020, 2023.

### Institutions

| Règle | Contenu modélisé | Jalon |
| --- | --- | --- |
| Initiative | Projet de loi (avis du Conseil d'État, délai) ou proposition de loi | J1 simplifié, J3 complet |
| Irrecevabilité financière (article 40) | Un amendement parlementaire ne peut créer ou aggraver une charge publique | J3 |
| Commission puis séance | Amendements négociés avec les groupes ; vote article par article agrégé | J1 : vote unique sur le texte |
| Navette et commission mixte paritaire | Deux lectures (une en procédure accélérée), puis CMP, puis lecture définitive à l'Assemblée | J3 |
| Lois de finances et de financement de la Sécurité sociale | Dépôt à l'automne, délais de 70 et 50 jours, ordonnances si dépassement | J1 calendrier, J3 complet |
| 49.3 | Sur les textes financiers et un autre texte par session ; ouvre une motion de censure | J1 |
| Motion de censure | Adoptée à la majorité absolue des membres (289 députés) ; le gouvernement tombe | J1 |
| Dissolution | Pas dans l'année qui suit une précédente dissolution ; législatives anticipées | J3 |
| Conseil constitutionnel | Saisi par 60 députés ou sénateurs ; règles codées : égalité devant les charges publiques, caractère confiscatoire, cavaliers législatifs, sincérité budgétaire. Exemple de test : la censure de la première taxe à 75 % (décision 2012-662 DC) | J1 deux règles, J3 complet |
| Sénat | Bloc au J1 ; élections indirectes et renouvellement par moitié tous les 3 ans au J3 | J1, J3 |
| Élections | Présidentielle à deux tours, législatives par circonscription, européennes et municipales comme baromètres | J1 législatives agrégées, J3 complet |

Les règles sont écrites dans `rules/institutions/*.yaml` avec l'article de la Constitution ou du règlement qui les fonde. L'agent institutions les relit contre le texte en vigueur.

### Événements

- **Exogènes** : prix de l'énergie, récession chez un voisin, décision de la BCE, crise sanitaire ou climatique, choc financier.
- **Endogènes** : dégradation de note, tension sur la dette, grève générale, départ annoncé d'un siège social, crise de coalition.
- **Calendrier** : budget d'automne, négociations salariales, revalorisations au 1er janvier, élections.
- **Format** : `events/*.yaml` avec conditions de déclenchement, probabilité, effets chiffrés passant par les leviers du moteur, choix proposés au joueur et textes. Aucun événement ne met en cause une personne réelle.

## Partis réels, fictifs ou mélange

C'est ta décision. Par défaut, et parce que c'est réversible, le J0 et le J1 utilisent des partis fictifs calqués sur des familles politiques ; le moteur ne connaît que des identifiants, et les noms affichés vivent dans un fichier `content/partis.yaml`. Passer aux noms réels revient à changer ce fichier.

| Option | Ce qu'on montre | Risques juridiques | Risques de neutralité et d'image | Charge de maintenance |
| --- | --- | --- | --- | --- |
| A. Partis et responsables réels | Vrais noms de partis et de dirigeants, positions réelles | Élevés : droit à l'image et au nom des personnes, diffamation si un événement ou un texte généré leur prête un acte ou un propos ; une plainte pour atteinte à l'honneur a déjà visé un jeu en France ([Europe 1](https://www.europe1.fr/node/323524)) ; logos protégés par le droit des marques et d'auteur | Maximaux : chaque résultat sera lu comme un jugement sur un camp ; tout écart de calibrage sera attaqué | Élevée : les groupes changent en cours de législature, les dirigeants aussi |
| B. Partis fictifs calqués sur des familles | Partis inventés (gauche radicale, sociale-démocrate, écologiste, centre libéral, droite, droite nationale, souverainistes), calibrés sur les résultats réels des familles correspondantes | Faibles, à condition que les noms, couleurs et chefs ne soient pas des décalques reconnaissables | Plus faibles : on discute du modèle, pas des personnes. Risque résiduel : contestation du classement d'un parti réel dans une famille | Faible |
| C. Mélange : partis réels nommés, aucune personne réelle | Noms des partis réels (sans logo), dirigeants fictifs | Moyens : un parti peut contester la position ou les événements qu'on lui attribue ; pas de droit à l'image en jeu | Élevés : mêmes attaques qu'en A sur le modèle | Moyenne |

### Points qui pèsent sur ta décision

- **Ta situation d'agent public** : l'option A, publiée sous ton nom, est la plus exposée au regard du devoir de réserve. B est la plus prudente.
- **Sondages** : la loi de 1977 encadre la publication de sondages. Une projection du modèle n'est pas un sondage, mais en option A ou C, des « intentions de vote » pour de vrais partis pendant une campagne pourraient prêter à confusion. On les étiquette toujours « projection du modèle » ; l'agent conformité vérifie ce point avant toute diffusion.
- **Textes** : en A ou C, chaque fragment écrit à l'avance qui nomme un parti réel est relu par la conformité et la neutralité avant d'entrer dans le jeu.
- **Calibrage** : quelle que soit l'option, le pipeline calibre sur les vrais résultats via une table de correspondance parti réel → famille. Cette table est publique et sourcée.

Ma recommandation : B pour toute version publique tant que tu es en poste, avec une table de correspondance transparente. C ou A ne valent d'être envisagées qu'avec un avis juridique.
