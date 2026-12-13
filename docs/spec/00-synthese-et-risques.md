## Synthèse

Je recommande un jeu web dont le moteur est écrit en Rust et compilé en WebAssembly. Le modèle économique est « keynésien à court terme, déterminé par l'offre à long terme », comme le modèle Mésange de l'Insee et de la DG Trésor. Il est couplé à une microsimulation fiscale sur une population synthétique. Les paramètres incertains ne sont pas fixés : au lancement, le jeu tire un « monde caché » dans les fourchettes de la littérature, et les conseillers du joueur ne le connaissent pas.

Le premier jalon jouable (J1) couvre la France en 13 régions plus l'outre-mer agrégé, 5 blocs de pays voisins, 12 leviers, le logement, une trentaine de segments de population et un Parlement simplifié. Il n'a pas de LLM. Avant lui, le jalon 0 livre les fondations et un seul mécanisme de bout en bout, validé sur les recettes réelles de l'impôt sur le revenu.

### Choix faits par défaut (tous réversibles)

| Sujet | Choix par défaut | Raison | Coût pour revenir en arrière |
| --- | --- | --- | --- |
| Partis | Partis fictifs calqués sur des familles politiques ; les noms sont dans un fichier de données | Moins de risque juridique et de neutralité, et compatible avec ton devoir de réserve | Faible : changer un fichier |
| Date de départ | Juin 2027, juste après une présidentielle fictive gagnée par le joueur ; économie calibrée sur 2025-2026 | Évite de mettre en scène la vraie présidentielle d'avril 2027 | Faible |
| Rôle du joueur | L'exécutif (Président et gouvernement). Une défaite à la présidentielle met fin à la partie | Le plus simple ; la cohabitation viendra plus tard | Moyen |
| Pas de temps | Le mois pour la politique et l'opinion, le trimestre pour l'économie | Les comptes nationaux et Mésange sont trimestriels | Moyen |
| Territoires | Régions au J1, départements à partir du J2, circonscriptions pour les sièges | Le département est le niveau NUTS 3 déjà présent dans le dépôt | Faible |
| Incertitude | Monde caché tiré au lancement, prévisions des conseillers par ensemble de simulations | Seule manière honnête de « ne pas présupposer » qui a raison | Faible (un mode « valeurs centrales » existe) |
| Plaisir de jeu | Voies politiques jouables avec leurs arbres de doctrines, des décrets à effet visible, des crises ; les formules restent cachées sauf demande | Le jeu doit se jouer sans lire d'équation | Faible |
| Europe et monde | L'Union européenne contraint certains leviers et se négocie ; une diplomatie à l'OCDE et au G20 permet des accords internationaux | Une grande partie de la politique fiscale se décide déjà à plusieurs | Moyen |
| IA | Scénario de diffusion de l'IA tiré avec le monde caché, qui touche emploi, salaires et productivité par métier | Enjeu central de la décennie, très incertain | Faible |
| Stack | Moteur Rust → WASM et module Python ; interface TypeScript et Preact ; carte Canvas 2D reprise du dépôt ; pipeline et calibrage en Python | Déterminisme bit à bit, un seul moteur pour le jeu, les tests et le calibrage | Élevé : décision réexaminée à la fin du J0 |
| LLM | Aucun dans le jeu : textes écrits à l'avance et assemblés par règles | Coût nul, jeu hors ligne, aucun texte incontrôlé | Faible : une interface reste prévue |
| OpenFisca | Oracle de test hors du jeu, jamais embarqué | Licence AGPL | Faible |
| Équipe | 33 agents définis, 15 actifs au J0, dont des game designers seniors, un vérificateur de sources et un ingénieur performance | Un jeu, pas seulement un modèle | Faible |

### Ce qu'il te reste à trancher

Rien ne bloque le J0. Trois décisions te reviennent avant une diffusion publique : partis réels ou fictifs (section dédiée), vente ou gratuité du jeu (licences et déclaration de cumul d'activités), et le nom du jeu.

Sources : liens donnés dans chaque section.

## Risques, contre-arguments et erreurs de raisonnement

Le plus grand risque n'est pas technique : c'est un modèle qui paraît précis alors qu'il extrapole loin de ses données, porté par un projet trop gros pour des soirées. Les points ci-dessous sont classés par gravité.

### Erreurs de raisonnement dans le cahier des charges

1. **« Le plus complet » et « le plus empirique » tirent en sens inverse.** Chaque mécanisme ajouté apporte des paramètres moins bien établis que les précédents. Le modèle le plus empirique est un petit modèle. Règle proposée : de la profondeur là où les preuves existent, ailleurs des hypothèses de jeu étiquetées et désactivables.
2. **« Sans présupposer lequel l'emporte » est impossible avec des paramètres fixes.** Le bilan offre contre demande est entièrement déterminé par les élasticités et les multiplicateurs choisis. La seule réponse honnête est de tirer ces paramètres dans leurs fourchettes et de montrer la dispersion. D'où le « monde caché ».
3. **Neutralité ne veut pas dire symétrie.** Les preuves ne sont pas réparties également entre les écoles. Exemple : en France, l'élasticité du revenu imposable au taux marginal est très faible sur l'ensemble des ménages, de l'ordre de 0,02 selon une étude Insee ([Économie et Statistique n° 467](https://www.insee.fr/fr/statistiques/fichier/2122577/ES467F.pdf)) ; elle est plus forte en haut de la distribution. Le jeu montrera donc des effets d'offre de travail modestes pour une baisse générale d'impôt. Certains joueurs y verront un biais : la défense est la traçabilité, pas un rééquilibrage artificiel.
4. **Supprimer des fonctionnaires fait baisser le PIB par simple convention comptable.** La production non marchande est mesurée par ses coûts : moins de rémunérations publiques, c'est moins de PIB, avant tout effet keynésien. Le jeu doit séparer trois effets : comptable, demande (multiplicateur, épargne de précaution) et qualité des services publics (hypothèse de jeu, faute de mesure robuste).
5. **Une taxe sur la détention immobilière ne rend pas le logement moins cher pour l'acheteur, en coût total.** Elle se capitalise dans le prix : le propriétaire actuel subit une perte une fois pour toutes ; l'acheteur suivant paie moins cher mais acquitte la taxe chaque année. L'accès s'améliore surtout pour les ménages contraints par l'apport et les règles de crédit (endettement maximal de 35 %, 25 ans). Le moteur doit modéliser cette contrainte d'apport, sinon l'effet « accès » attendu n'apparaîtra pas.
6. **L'élasticité de mobilité de 1,5 à 2 ne s'applique pas aux Français aisés.** Elle a été estimée sur des étrangers éligibles au régime fiscal préférentiel danois ([Kleven, Landais, Saez, Schultz, QJE 2014](https://www.nber.org/papers/w18885)). Pour les résidents nationaux, la mobilité est bien plus faible. L'appliquer à tous les hauts revenus français surestimerait massivement l'exil fiscal.
7. **La France n'a pas de levier de taux d'intérêt.** La BCE fixe son taux pour la zone euro. Le joueur n'agit que sur la prime de risque de la dette (déficit, dette, stabilité politique, notation).
8. **Rendre une doctrine « viable » par construction serait le vrai biais idéologique.** Le jeu doit rendre chaque voie (sociale, socialiste, libérale, souverainiste) jouable, riche et amusante, avec des outils tirés d'expériences réelles. Qu'elle réussisse dépend du monde caché et de l'habileté du joueur, jamais d'un bonus codé pour elle. C'est aussi ta meilleure défense quand on t'accusera d'idéologie : la même règle s'applique à toutes les voies.
9. **La DGSE n'est pas le bon outil, et le droit européen ferme la porte au contrôle des capitaux.** La DGSE est un service de renseignement extérieur ; les fortunes relèvent de la DGFiP, de Tracfin et du parquet national financier. Le modèle chinois repose sur un contrôle des capitaux et une justice subordonnée au pouvoir ; dans l'Union, la libre circulation des capitaux (article 63 du traité sur le fonctionnement de l'UE) n'admet que des exceptions étroites. Le jeu peut ouvrir cette voie, mais avec la cascade de coûts réels : Conseil constitutionnel, Cour européenne des droits de l'homme, procédure de l'article 7 contre la France, fuite des capitaux avant la fermeture, prime de risque.
10. **L'effet de l'IA sur l'économie est inconnu à un facteur dix près.** Acemoglu estime le gain de productivité globale à 0,66 % au plus sur 10 ans ; Goldman Sachs annonçait +7 % de PIB mondial. Les premières données ne montrent pas de destruction d'emplois généralisée, mais un recul marqué de l'emploi des jeunes dans les métiers exposés. Le choc de l'IA doit donc être un scénario incertain, tiré avec le monde caché, pas une catastrophe scriptée.
11. **« Montrer que l'économie à la française ne marche pas » ne peut pas être un objectif codé.** Ce serait le même biais que « rendre le socialisme viable », dans l'autre sens. Il n'y a d'ailleurs pas besoin de le coder : la partie part des vrais chiffres, qui parlent d'eux-mêmes. Les pensions représentent 14,6 % du PIB en France contre 12,3 % dans l'Union ; l'OAT à 10 ans tourne autour de 4,6 à 4,8 % fin 2026. Si les mécanismes calibrés sont justes, le statu quo paraîtra mauvais tout seul, et c'est beaucoup plus convaincant qu'un résultat écrit d'avance.

### Risques sur la validité du modèle

1. **Extrapolation.** Les élasticités sont estimées sur des réformes de quelques points. Le joueur fera des réformes de dizaines de points. Chaque paramètre déclare son domaine de validité ; au-delà, la fourchette s'élargit et l'interface affiche « hors du domaine des données ».
2. **Critique de Lucas.** Une élasticité de forme réduite change quand le régime de politique change. Les réformes extrêmes rendent les prévisions plus fragiles : c'est une raison de plus pour élargir les bandes.
3. **Validation circulaire.** Calibrer et valider sur les mêmes épisodes ne prouve rien. Les épisodes sont séparés en deux listes : calibrage et validation.
4. **Évaluations publiées contestées.** Pour le CICE, les estimations vont d'environ 100 000 emplois (micro-économétrie, [France Stratégie 2020](https://www.vie-publique.fr/en-bref/276413-credit-dimpot-le-cice-t-il-atteint-ses-objectifs)) à 160 000 (macro), et la Banque de France attribue 240 000 emplois au CICE et au pacte de responsabilité réunis ([Bulletin 231/6](https://www.banque-france.fr/system/files/2023-01/bdf231-6_politiques-economiques.pdf)). Les tests utilisent donc des fourchettes, pas des valeurs.
5. **Comparer ce qui est comparable.** Une évaluation micro-économétrique mesure un écart entre entreprises plus ou moins exposées ; le moteur produit des agrégats. Chaque test précise la grandeur estimée et la reproduit dans le moteur.
6. **Le vote économique est faible.** La partisanerie pèse plus que le portefeuille. Surpondérer le revenu rendrait le jeu faux ; le sous-pondérer le rendrait plat. Le calibrage doit s'appuyer sur des épisodes d'opinion (taxe carbone 2018, retraites 2023).

### Risques de projet

1. **Taille.** Le périmètre complet équivaut au travail d'un institut (Mésange, Ines, Destinie et un modèle électoral) mené le soir, en parallèle d'Apollon et d'un nouveau poste. Sans jalons petits et terminés, le projet n'aboutira pas. Signal d'alerte : un jalon qui dépasse le double de son estimation.
2. **Sources inventées par les agents.** Un LLM économiste peut citer un article qui n'existe pas ou une valeur fausse. Règle : aucun paramètre n'est « sourcé » sans lien ouvert, page ou tableau cité, et relecture par l'économètre. Une vérification nocturne des liens tourne en CI.
3. **Budget de tokens.** Trente-deux agents, dont plus de la moitié en Opus, qui lisent chacun une spec de 80 pages épuiseront Claude Max, partagé avec Apollon. La spec est découpée en fichiers par domaine et chaque agent ne lit que les siens. Les agents sont activés jalon par jalon.
4. **Devoir de réserve et cumul d'activités.** Tu es agent public contractuel au ministère des Armées. Un jeu politique publié sous ton nom avec de vrais partis expose davantage qu'un compte anonyme. S'il est vendu, c'est une activité accessoire à déclarer à l'employeur. Je ne suis pas en mesure d'en juger la portée exacte : à vérifier auprès de ton service RH avant toute publication.
5. **Données personnelles et microdonnées.** Les fichiers fins (ERFS, Patrimoine, EU-SILC) ne sont pas redistribuables. La population du jeu est synthétique, construite sur des agrégats publiés.
6. **Lisibilité.** Victoria 3 est réputé écrasant pour les nouveaux joueurs ; Democracy 4 se voit reprocher des politiques qui ne font qu'ajouter ou retirer un nombre fixe. Le jeu doit offrir de la profondeur par l'explication (« pourquoi ce chiffre ? ») plutôt que par la micro-gestion.
