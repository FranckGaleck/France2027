# Spécification de France2027 — index

La spécification est découpée par domaine. Chaque agent ne lit que les fichiers listés dans
son prompt (`.claude/agents/<agent>.md`) et ceux que cite son brief. Le manager, l'architecte et le
directeur de jeu lisent tout au début d'un jalon.

| Fichier | Contenu | Lecteurs principaux |
| --- | --- | --- |
| `00-synthese-et-risques.md` | Choix par défaut, risques, erreurs de raisonnement à éviter | Tous |
| `01-recherche-depot-jeux-modeles.md` | Analyse d'Europe-Civilization, jeux comparables, familles de modèles | architecte, data-engineer, directeur-jeu, économistes |
| `02-elasticites-et-sources.md` | Élasticités de départ, sources de données et licences | économistes, econometre, verificateur-sources, data-engineer |
| `10-vision-et-jouabilite.md` | Vision, boucle de jeu, voies, arbres, ressources, robots joueurs | directeur-jeu, game designers, ux-designer, testeur-de-jeu |
| `20-modele-economique.md` | Architecture du modèle, systèmes économiques, leviers, composition de la dépense, marchés, politique industrielle | économistes, econometre, dev-moteur |
| `30-politique-institutions-partis.md` | Opinion, vote, institutions, événements, options pour les partis | politologue, institutions-fr, narrative-designer |
| `31-europe-et-monde.md` | Règles européennes, Conseil de l'UE, OCDE et G20 | eco-europe, institutions-ue |
| `32-choc-ia.md` | Scénario IA, métiers, leviers | eco-ia, eco-travail |
| `40-textes-sans-llm.md` | Narration par fragments, sans LLM dans le jeu | narrative-designer, neutralite |
| `50-moteur.md` | Moteur, modèle de données, déterminisme, sauvegarde, budget de performance | architecte, dev-moteur, dev-perf, qa |
| `51-carte-et-interface.md` | Carte, calques, écrans, principes d'interface | dev-carte, dev-interface, ux-designer, directeur-artistique |
| `52-stack.md` | Stack et point de décision Rust / TypeScript | architecte, devops |
| `53-pipeline.md` | Pipeline de données, population synthétique, fichiers produits | data-engineer, data-scientist |
| `60-validation.md` | Suite de non-régression économique, épisodes | econometre, qa, économistes |
| `70-licences.md` | Licences et conformité | conformite, devops |
| `80-jalons.md` | Jalons et critères de fin | manager, tous |
| `90-equipe.md` | Équipe, circuits, formats (version longue de `docs/equipe.md`) | manager |
| `91-depot.md` | Organisation du dépôt et CI | devops, architecte |

Documents à créer pendant le J0 : `docs/spec/design.md` (directeur-jeu : boucle, ressources,
premier arbre) et `docs/adr/0001-moteur-rust-ou-typescript.md` (architecte, en fin de jalon).
