## Le dépôt Europe-Civilization

Ce qui vaut le plus dans le dépôt n'est pas la donnée, c'est la discipline du pipeline : chaque source est téléchargée une fois avec un manifeste (URL, sha256, date), passe par un état intermédiaire, puis par un constructeur qui écrit un fichier JSON vérifié contre un contrat écrit. On garde cette architecture, la grille hexagonale et le rendu ; on jette l'essentiel des données et tout ce qui relève de Civilization.

### Ce que j'ai mesuré (clone du 13 décembre 2026, commit 3172d78)

- **Taille** : 52 Mo, dont 40 Mo de données servies au navigateur (`web/data`). Les plus lourds : `communes.json` 9,8 Mo, calques 10 Mo, noms de lieux 6,7 Mo, `world.json` 3,2 Mo.
- **Grille** : 244 × 291 = 71 004 cases, hexagones de 10 km de rayon (environ 260 km²), projection Lambert azimutale équivalente centrée sur 52° N 10° E. **La France n'occupe que 2 178 cases** sur 19 353 cases terrestres.
- **Code** : environ 27 500 lignes de JavaScript (ES modules, Canvas 2D, sans framework ni étape de build) et 10 700 lignes de Python, bibliothèque standard uniquement, piloté par uv.
- **Contrats** : `docs/DATA_CONTRACTS.md` (829 lignes) décrit chaque fichier, ses unités et ses lecteurs. Beaucoup de clés héritées de usaciv (Karpathy) ont un sens européen : `counties` = régions NUTS 3, donc **les départements français**, `fips` = code pays, `median_income` = revenu disponible moyen par habitant en SPA.
- **Tests** : tests unitaires Python (`tests/`, 14 fichiers), page de fumée navigateur `web/dev/smoke.html`, et `pipeline check`.
- **Licence** : code MIT (moteur et graphismes © Andrej Karpathy, adaptation © Mathieu Astruc). Données sous leurs propres licences, listées dans l'Almanach.

### Garder, agréger, jeter

| Élément | Décision | Pourquoi |
| --- | --- | --- |
| Architecture du pipeline (source → intermédiaire → constructeur → fichier vérifié, manifeste de provenance, mode hors ligne) | Garder | C'est exactement la traçabilité qu'exige « chaque chiffre est sourcé » |
| `DATA_CONTRACTS.md` et les `check()` de chaque constructeur | Garder, réécrire pour nos fichiers | Contrat entre pipeline, moteur et interface |
| Grille hexagonale (`core/hexgrid.py`, `web/js/hex.js`), projection, rendu du relief, de l'eau et du littoral | Garder | Esthétique du plateau de jeu, déjà performante |
| Emprise de la carte | Recadrer sur l'Europe de l'Ouest (France, Benelux, Allemagne de l'Ouest, Suisse, Italie du Nord, Espagne du Nord, îles Britanniques en partie) | Environ 15 000 cases au lieu de 71 000 |
| Régions NUTS 3 françaises (`counties.json`) | Garder les 101 départements, remplacer les indicateurs par ceux de l'Insee | Unité de simulation des jalons 2 et suivants |
| Pays voisins | Agréger en 5 blocs avec des indicateurs nationaux | Le joueur ne gouverne pas les voisins |
| 98 000 unités administratives locales et 6,7 Mo de noms de lieux | Jeter ; garder les noms des communes de plus de 10 000 habitants (environ 1 000) | Inutile à l'échelle de jeu, coûteux en mémoire |
| `communes.json` (9,8 Mo) | Jeter côté navigateur ; les communes servent seulement dans le pipeline, pour agréger vers départements et circonscriptions | Le jeu ne simule pas 35 000 communes |
| 28 calques | Garder densité, âge médian, revenu, chômage, emploi ; jeter climat, forêt, LiDAR, vignes, oliviers, tourisme | Hors sujet pour un jeu politique et économique |
| Rendements Civilization, merveilles, ressources, quartiers, citoyens, défi quotidien et son serveur | Jeter | Mécaniques de visionneuse, pas de notre jeu |
| Séries historiques (HYDE, GHSL 1975-2020) | Jeter | Hors sujet, 3 Mo |
| Villes (`cities.json`) | Garder les aires urbaines françaises et les capitales voisines | Repères visuels et futurs marchés du logement |
| Contraintes « bibliothèque standard uniquement » | Abandonner pour notre pipeline | Il faut polars ou duckdb, pyarrow et des lecteurs SDMX pour l'Insee et Eurostat |
| Limites GISCO © EuroGeographics | Remplacer pour la France par IGN Admin Express | Licence Ouverte, usage commercial permis (voir Licences) |

Source : [dépôt lmveprog/Europe-Civilization](https://github.com/lmveprog/Europe-Civilization), README et `docs/DATA_CONTRACTS.md`.

## Jeux comparables : ce qu'on reprend

On reprend à Victoria 3 les groupes d'intérêt et la légitimité nécessaire pour changer une loi, à Democracy le réseau causal visible et modifiable en fichiers texte, à Suzerain la négociation de chaque vote, et à Crusader Kings les personnages qui donnent un visage aux blocs. Aucun de ces jeux n'a de modèle économique empirique : c'est là que le nôtre se distingue.

| Jeu | Mécanique centrale | À reprendre | À éviter |
| --- | --- | --- | --- |
| Victoria 3 (Paradox, 2022) | Populations (« pops ») qui travaillent dans des bâtiments, marchés nationaux où les prix naissent de l'offre et de la demande, groupes d'intérêt dont le poids vient des pops qui les soutiennent, lois qui exigent leur appui ([journal de développement n° 9](https://forum.paradoxplaza.com/forum/threads/victoria-3-dev-diary-9-national-markets.1484917/), [Game Developer](https://www.gamedeveloper.com/design/deep-dive-modeling-the-global-economy-in-victoria-3)) | Groupes d'intérêt comme médiateurs entre population et politique ; changement de loi en plusieurs étapes avec risque d'échec ; prix dérivés d'équilibres plutôt que fixés | Micro-gestion des bâtiments ; économie de marchandises qui n'a pas de sens pour une économie de services à 79 % |
| Democracy 4 (Positech, 2022) | Un réseau de causes et d'effets sur des milliers d'électeurs virtuels ; chaque politique modifie le bonheur de groupes d'électeurs ([Steam](https://store.steampowered.com/app/1410710/Democracy_4)). La logique du jeu est éditable dans de simples fichiers CSV ([Wikipédia](<https://en.wikipedia.org/wiki/Democracy_(video_game)>)) | Graphe causal affiché (« pourquoi ce chiffre ? »), électeurs appartenant à plusieurs groupes, paramètres moddables, conditions de victoire ouvertes | Effets linéaires sans dynamique ni bouclage comptable : une politique y ajoute ou retire un montant fixe, critique récurrente des joueurs |
| Suzerain (Torpor Games, 2020) | Récit politique où chaque réforme se négocie avec des personnages, des factions et une cour constitutionnelle | Le vote comme négociation : concessions, amendements, menaces de censure ; le contrôle de constitutionnalité comme obstacle | Narration entièrement écrite à la main, peu rejouable |
| Crusader Kings III (Paradox, 2020) | Personnages avec traits, opinions et relations | Quelques personnages (chefs de groupe, syndicats, patronat, présidents de commission) qui incarnent les blocs et rendent les événements lisibles | Simulation de personnages pour tout : coûteux et hors sujet |
| Modèles publics (Mésange, Opale, LexImpact) | Variantes chiffrées d'une mesure | La présentation « variante contre compte central », les fourchettes | Interfaces d'experts sans boucle de jeu |

### Conséquences pour notre design

- **Profondeur par l'explication.** Tout chiffre s'ouvre sur sa décomposition par canal (mécanique, comportement, demande, offre), sa source et sa fourchette.
- **Graphe causal moddable.** Comme Democracy, la logique vit dans des fichiers lisibles ; contrairement à Democracy, chaque arc a une équation datée et une source.
- **Groupes d'intérêt à la Victoria 3**, adaptés : syndicats, patronat, retraités, agriculteurs, élus locaux, fonction publique.
- **Parlement à la Suzerain** : on négocie le texte, pas seulement le vote.

## Familles de modèles économiques utilisables

Aucune famille ne suffit seule. Le jeu combine un cœur macroéconométrique à la Mésange tenu par une comptabilité stock-flux, un tableau entrées-sorties pour les secteurs, et une microsimulation statique pour les gagnants et les perdants. Les modèles à agents et l'équilibre général dynamique (DSGE) restent hors du cœur.

| Famille | Ce qu'elle apporte | Limites pour le jeu | Usage retenu |
| --- | --- | --- | --- |
| Macroéconométrique (Mésange, Insee et DG Trésor) | Dynamique keynésienne à court terme, équilibre de long terme déterminé par l'offre ; équations estimées sur données françaises ; modèle trimestriel ([DT Insee G2017/04](https://www.tresor.economie.gouv.fr/Articles/2017/05/12/le-modele-macroeconometrique-mesange-reestimation-et-nouveautes)) | Pas d'effets redistributifs : l'Insee renvoie pour cela à la microsimulation ([Insee](https://www.insee.fr/fr/information/3605738)) | **Cœur macro**, sous forme réduite et recalibrée sur ses variantes publiées |
| Stock-flux cohérent (SFC, Godley-Lavoie) | Tout flux part d'un secteur et arrive dans un autre ; les patrimoines s'accumulent ; pas de « trou noir » comptable | Comportements souvent post-keynésiens par construction | **Cadre comptable** du cœur : la somme des soldes sectoriels est nulle, c'est un invariant testé à chaque pas |
| Entrées-sorties (Leontief, TES de l'Insee) | Propagation des chocs de prix et de demande entre branches | Coefficients fixes, pas de substitution | **Bloc sectoriel** : 17 branches (A17) au départ |
| Microsimulation statique (Ines de l'Insee et de la Drees, TAXIPP de l'IPP, OpenFisca et LexImpact) | Effet mécanique d'une mesure ménage par ménage, donc par décile, âge, statut | Pas de bouclage macro ; microdonnées non redistribuables ; OpenFisca sous licence AGPL ([OpenFisca](https://interoperable-europe.ec.europa.eu/collection/justice-law-and-security/solution/openfisca)) | **Population synthétique** de 30 000 ménages pondérés, calculée par notre propre calculateur ; OpenFisca sert d'oracle de test hors jeu |
| Microsimulation dynamique (Destinie de l'Insee) | Carrières, retraites par génération | Lourde, longue à calibrer | **Modèle de cohortes simplifié** pour les retraites, à partir du J6 |
| DSGE (Egée, modèles de la Commission) | Anticipations, cohérence intertemporelle | Avec des ménages entièrement ricardiens, le multiplicateur keynésien disparaît ([Économie et Statistique 451](https://www.insee.fr/fr/statistiques/fichier/1377575/ES451F.pdf)) ; lourd à résoudre en temps réel | **Préréglage d'école** : la part de ménages ricardiens est un paramètre |
| Modèles à agents | Hétérogénéité, phénomènes émergents | Difficiles à calibrer et à valider, non déterministes sans précaution | **Hors cœur** ; possible plus tard pour les manifestations et la diffusion d'opinion |
| Modèles de vote (logit multinomial, modèles spatiaux, inférence écologique) | Vote par groupe à partir de positions, d'évaluations et d'attaches partisanes | Données individuelles rares et non redistribuables | **Bloc opinion et vote**, calibré sur résultats par commune et enquêtes publiées |

### Comment les écoles de pensée entrent dans le moteur

Une école n'est pas un autre code, c'est un autre jeu de paramètres et de fermetures dans le même moteur. Exemples : part de ménages ricardiens (0 à 0,5), flexibilité des salaires, hystérèse du chômage activée ou non, multiplicateurs dépendant de l'écart de production, élasticités d'offre en haut ou en bas de leur fourchette. Chaque préréglage est un fichier `params/ecoles/<nom>.yaml` qui ne peut déplacer un paramètre qu'à l'intérieur de sa fourchette publiée ; au-delà, il est marqué hypothèse de jeu.
