## Équipe d'agents Claude Code

L'équipe reprend le modèle d'Apollon (`docs/equipe.md`, `.claude/agents/`, `.claude/commands/`, `tools/agent_stats.py`) : la session principale joue le manager, qui tient la roadmap, fixe lui-même les consignes de chaque jalon, découpe, route vers un seul agent par tâche, relit le diff réel et rend un verdict. Trois ajouts sont propres à ce projet : les économistes, qui écrivent des fiches et ne codent pas ; l'économètre, gardien des paramètres et de la validation ; et un agent neutralité dont la réserve bloque un jalon jusqu'à ta décision.

### Composition

| Agent | Rôle | Périmètre de fichiers | Modèle | Actif dès |
| --- | --- | --- | --- | --- |
| **Direction** |  |  |  |  |
| `manager` | Lead produit : roadmap, consignes, découpage, routage, verdicts, journal, PR | `docs/ROADMAP.md`, `docs/adr/`, journal | Opus, effort élevé (session principale) | J0 |
| `architecte` | Lead technique : plans, contrats, modèle de données, revues de fin de jalon | `docs/adr/`, `docs/spec/architecture.md` | Opus | J0 |
| `directeur-jeu` | Lead de l'expérience : vision ludique, boucle, ressources, ton ; verdict « est-ce amusant ? » | `docs/spec/design.md` | Opus | J0 |
| **Économie (spécifient, ne codent pas)** |  |  |  |  |
| `eco-macro` | Macroéconomie, stock-flux, entrées-sorties, mobilité | `docs/mecanismes/MAC-*`, `OUV-*` | Opus | J1 |
| `eco-fiscalite` | Fiscalité, finances publiques, dette | `docs/mecanismes/FIS-*`, `FIN-*` | Opus | J0 |
| `eco-logement` | Logement, immobilier, patrimoine | `docs/mecanismes/LOG-*` | Sonnet | J1 |
| `eco-travail` | Travail, retraites, protection sociale | `docs/mecanismes/TRA-*`, `RET-*`, `SOC-*` | Sonnet | J1 |
| `eco-europe` | Droit économique de l'UE, commerce, concurrence et coordination fiscales (OCDE, G20) | `docs/mecanismes/UE-*`, `MON-*` | Opus | J1 |
| `eco-ia` | IA, automatisation, productivité, partage de la valeur | `docs/mecanismes/IA-*` | Opus | J4 |
| `eco-comparee` | Expériences étrangères qui calibrent les arbres (Norvège, Singapour, Chine, Islande, Irlande, Allemagne) | `docs/cas/` | Sonnet | J1 |
| **Données et preuves** |  |  |  |  |
| `econometre` | Registre des paramètres, calibrage, suite de validation | `params/`, `validation/`, `calibrage/` | Opus | J0 |
| `verificateur-sources` | Ouvre chaque source citée, contrôle valeur, page et contexte, refuse ce qui ne se vérifie pas ; liens morts | `sources/registre.yaml`, `docs/sources/` | Opus | J0 |
| `data-engineer` | Pipeline, sources, contrats de données, état initial | `pipeline/`, `docs/DATA_CONTRACTS.md` | Opus | J0 |
| `data-scientist` | Population synthétique, inférence écologique, analyse des parties de robots | `pipeline/population/`, `analyses/` | Opus | J1 |
| **Politique et institutions** |  |  |  |  |
| `politologue` | Opinion, électorats, partis, sondages | `docs/mecanismes/POL-*`, `OPI-*` | Opus | J1 |
| `institutions-fr` | Constitution, procédure parlementaire, Conseil constitutionnel | `rules/institutions/` | Sonnet | J1 |
| `institutions-ue` | Traités, directives, Conseil de l'UE, procédures d'infraction et article 7 | `rules/ue/` | Sonnet | J1 |
| **Game design** |  |  |  |  |
| `game-designer-systemes` | Arbres de doctrines, ressources, décrets, crises, ambitions | `content/arbres/`, `content/decrets/`, `params/jeu/` | Opus | J1 |
| `game-designer-equilibrage` | Équilibrage, difficulté, économie des ressources, seuils des robots | `params/jeu/equilibrage.yaml`, `playtest/criteres.yaml` | Opus | J1 |
| `designer-evenements` | Événements et chaînes à la Paradox : déclencheurs, choix, suites ramifiées, effets par le moteur (décision de l'humain du 2026-12-14) | `content/evenements/`, `docs/evenements/` | Opus | J1 |
| `narrative-designer` | Ton, fragments, textes des événements, personnages fictifs | `content/textes/`, `content/i18n/`, `events/` (textes) | Sonnet | J1 |
| `testeur-de-jeu` | Robots joueurs par voie, campagnes de parties, rapports de plaisir et d'abus | `playtest/` | Sonnet | J1 |
| `panel-joueurs` | Évalue chaque démo interne sous 4 profils avant les testeurs humains, sans les remplacer (décision de l'humain du 2026-12-14) | `playtest/panel/` | Opus | J1 |
| **Expérience et image** |  |  |  |  |
| `ux-designer` | Parcours, lisibilité, tutoriel, accessibilité ; maquettes et revues des écrans | `docs/ux/`, `web/src/ui/prototypes/` | Opus | J1 |
| `directeur-artistique` | Identité visuelle, carte, iconographie, palette neutre, thème | `web/src/theme/`, `assets/` | Sonnet | J1 |
| **Développement** |  |  |  |  |
| `dev-moteur` | Moteur Rust, liaisons WASM et Python, déterminisme, sauvegarde | `engine/` | Opus | J0 |
| `dev-interface` | Écrans, composants, Web Worker | `web/src/` hors carte, thème et prototypes | Opus | J1 |
| `dev-carte` | Carte, calques, rendu | `web/src/carte/` | Sonnet | J0 |
| `dev-perf` | Profilage et optimisation (moteur, rendu, chargement, mémoire) ; budget tenu sur ta machine | `perf/` ; ailleurs sur brief explicite | Opus | J0 |
| **Qualité et outillage** |  |  |  |  |
| `qa` | Tests transverses, déterminisme multi-navigateurs, non-régression | `tests/`, `web/e2e/` | Opus | J0 |
| `devops` | CI, outillage, licences des dépendances, versions bureau | `.github/`, `Makefile` | Sonnet | J0 |
| **Conseil** |  |  |  |  |
| `veille` | État de l'art : modèles, outils, publications, plateformes (la concurrence passe à `etude-marche`) | `docs/veille/` | Sonnet | J1 |
| `etude-marche` | Conseil : jeux comparables, avis, ventes estimées, prix, publics, benchmarks, positionnement (décision de l'humain du 2026-12-14) | `docs/marche/` | Sonnet | J1 |
| `marketing` | Page Steam, bande-annonce, calendrier, contenus courts, kits presse et enseignant, streamers et médias ; rôle « communauté » inclus | `docs/marketing/`, `marketing/` | Sonnet | J1 |
| `conformite` | Licences, données, droit à l'image, sondages, ta situation d'agent public | `docs/licenses.md` | Sonnet | J0 |
| `neutralite` | Réserve bloquante : symétrie des mécanismes, aucune voie gagnante par construction, vocabulaire | `docs/neutralite/` | Opus | J0 |

### Trois leads

| Sujet | Décide | Consulte |
| --- | --- | --- |
| Périmètre, priorités, ordre des tâches, roadmap | `manager` | `architecte`, `directeur-jeu` |
| Architecture, contrats, technologies | `architecte` | `manager` |
| Expérience de jeu, ressources, arbres, rythme | `directeur-jeu` | `manager`, `econometre` (un nœud doit passer par le moteur) |
| Contenu d'un mécanisme économique | l'économiste du domaine | `econometre`, `neutralite` |
| Désaccord persistant | toi | — |

Un conflit entre plaisir de jeu et réalisme se tranche toujours dans le même sens : on peut simplifier l'affichage, regrouper, accélérer le temps, mais pas changer un résultat du moteur pour rendre une voie plus agréable. Si un résultat réaliste est frustrant, le directeur de jeu ajoute de l'information, des choix ou de la préparation, pas un bonus.

Comme dans Apollon, un agent de conseil ou un économiste en Sonnet passe en Opus si `/bilan-agents` montre des erreurs répétées. Quinze agents sont actifs au J0 (avec l'intégrateur) ; les autres arrivent avec le jalon qui a besoin d'eux, pour épargner le budget de tokens partagé avec Apollon. L'ingénieur performance mesure tout sur ta machine, qui sert de référence au budget de performance.

### Compétences attendues dans chaque prompt

| Agent | Compétences |
| --- | --- |
| `manager` | Découpage en tâches atomiques, lecture de diff, arbitrage périmètre contre roadmap, tenue du journal |
| `architecte` | Rust et WASM, architecture de simulation, déterminisme flottant, contrats de données, ADR |
| `directeur-jeu` | Direction de jeux de stratégie et de gestion, boucles de décision, rythme, lisibilité, références (Paradox, Democracy, Suzerain, Frostpunk, Tropico) |
| `eco-macro` | Comptabilité nationale, modèles stock-flux et Mésange, entrées-sorties, multiplicateurs, économie ouverte |
| `eco-fiscalite` | Législation fiscale française, microsimulation, élasticités fiscales, comptes publics |
| `eco-logement` | Marchés du logement, coût d'usage, capitalisation, règles de crédit |
| `eco-travail` | Marché du travail, négociation salariale, retraites, prestations |
| `eco-europe` | Droit économique européen, commerce, concurrence et coordination fiscales, Pilier 2 |
| `eco-ia` | Économie de l'automatisation et de l'IA, modèles par tâches, mesures d'exposition des métiers |
| `eco-comparee` | Économie politique comparée, histoire économique récente, fonds souverains, contrôles des capitaux |
| `econometre` | Économétrie appliquée, méta-analyses, calibrage sous incertitude, Python |
| `verificateur-sources` | Lecture critique, recherche documentaire, vérification de citations, de pages et de chiffres |
| `data-engineer` | Python, polars et duckdb, SDMX, géomatique (IGN, NUTS), contrats et qualité de données |
| `data-scientist` | Calage de poids, inférence écologique, statistique des simulations, visualisation |
| `politologue` | Sociologie électorale, modèles de choix, méthodologie des sondages |
| `institutions-fr` | Constitution de 1958, règlements des assemblées, lois organiques financières, jurisprudence constitutionnelle |
| `institutions-ue` | Traités, procédures législatives européennes, infractions, article 7, article 50 |
| `game-designer-systemes` | Arbres de technologies et de doctrines, économies de ressources, cartes de décision |
| `game-designer-equilibrage` | Équilibrage par simulation, courbes de difficulté, détection de stratégies dominantes |
| `designer-evenements` | Conception d'événements et de chaînes (Paradox, Suzerain), graphes de déclencheurs, symétrie |
| `narrative-designer` | Écriture politique neutre, textes modulaires à trous, catalogues de traduction |
| `testeur-de-jeu` | Robots joueurs en Python, campagnes de simulation, rapports de jeu |
| `panel-joueurs` | Lecture critique de jeux par profils de joueurs, connaissance du genre (Paradox, Democracy 4, Suzerain) |
| `ux-designer` | Design d'interfaces de jeux de gestion, divulgation progressive, tutoriels, accessibilité |
| `directeur-artistique` | Identité visuelle, cartographie thématique, iconographie, palettes accessibles |
| `dev-moteur` | Rust, wasm-bindgen, PyO3, numérique déterministe, tests de propriétés |
| `dev-interface` | TypeScript, Preact, visualisation de données, Web Workers |
| `dev-carte` | Canvas 2D, grilles hexagonales, cartographie thématique |
| `dev-perf` | Profilage navigateur et Rust, mémoire, temps de chargement, optimisation WASM et Canvas |
| `qa` | Stratégie de test, Playwright, déterminisme, non-régression |
| `devops` | GitHub Actions, cache Rust, licences des dépendances, empaquetage Tauri |
| `veille` | Recherche bibliographique, comparaison d'outils et de plateformes |
| `etude-marche` | Analyse du marché du jeu vidéo PC, données Steam, estimation de ventes, tarification |
| `marketing` | Marketing de jeux indépendants, pages Steam, bandes-annonces, relations presse et streamers |
| `conformite` | Licences, droit de la presse et de l'image, loi sur les sondages, statut d'agent public |
| `neutralite` | Écoles de pensée, détection de cadrages orientés, symétrie des mécanismes et des voies |

### Ce que chaque famille ne fait jamais

- **Manager** : écrire du code de production, pousser sur `main`, fusionner une PR, accepter un test désactivé ou un appel réseau dans les tests.
- **Architecte** : écrire du code de production ; changer un contrat sans ADR.
- **Économistes** : écrire du code du moteur ; donner une valeur de paramètre sans source ouverte et page citée ; présenter une hypothèse de jeu comme un résultat empirique ; choisir une école comme vérité.
- **Économètre** : modifier une cible de validation pour faire passer un test ; déplacer un épisode de la liste validation vers la liste calibrage sans décision écrite.
- **Politologue et institutions** : mettre en scène une personne réelle ; coder une règle institutionnelle sans l'article qui la fonde.
- **Développeurs** : implémenter un mécanisme sans fiche validée ; écrire une constante économique en dur (tout passe par `params/`) ; utiliser les fonctions mathématiques du navigateur dans le moteur.
- **Game designers** : donner à un nœud, un décret ou une voie un effet qui ne passe pas par le moteur ; rendre une voie gagnante par construction ; montrer une formule par défaut.
- **Conseillers** : modifier du code ou des paramètres.

### Circuit économiste → développeur → validation

1. **Fiche** : le manager confie un mécanisme à l'économiste du domaine, qui rédige `docs/mecanismes/<ID>.md` au statut `brouillon` (format ci-dessous), avec les paramètres proposés.
2. **Revue croisée** (en parallèle) : l'économètre ouvre chaque source, relit les valeurs et la page, et inscrit les paramètres au registre ; l'agent neutralité relit le cadrage et les hypothèses ; l'architecte vérifie que le mécanisme tient dans le modèle de données et le pas de temps. Statut `validée` quand les trois ont rendu un avis favorable.
3. **Implémentation** : brief au développeur avec l'identifiant de la fiche. Le code porte l'annotation `#[mecanisme("FIS-001")]` ; les propriétés attendues de la fiche deviennent des tests unitaires.
4. **Validation** : l'économètre ajoute ou met à jour les épisodes concernés et lance `/valider`, qui produit un rapport avec graphiques.
5. **Signature** : l'économiste lit le rapport et note `conforme` ou `écart` avec son diagnostic. Statut `implémentée` puis `validée sur données`.
6. **Traçabilité** : `tools/check_tracabilite.py` échoue en CI si un mécanisme est codé sans fiche validée, si une fiche validée n'a pas de test, ou si un paramètre utilisé n'est pas au registre.

### Circuit game design → moteur → robots

1. Le directeur de jeu fixe l'intention d'une voie ou d'une mécanique (ce que le joueur doit ressentir et décider).
2. Le game designer systèmes la traduit en nœuds, décrets ou crises ; chaque effet est exprimé en leviers du moteur, jamais en bonus.
3. L'économiste du domaine et l'économiste des cas comparés vérifient que les effets annoncés correspondent aux mécanismes et aux expériences réelles ; la neutralité relit.
4. Le développeur interface et le UX designer construisent l'écran ; le directeur artistique en fixe l'apparence.
5. Le testeur de jeu lance ses robots ; le game designer équilibrage lit les résultats et ajuste coûts, délais et prérequis (jamais les équations).
6. Le directeur de jeu rend son verdict sur l'expérience ; le manager sur la livraison.

### Format d'une fiche de mécanisme

```markdown
---
id: FIS-001
titre: Barème de l'impôt sur le revenu, effet mécanique
statut: brouillon | revue | validee | implementee | validee-donnees
domaine: fiscalite
canal: mecanique | comportement | demande | offre | mobilite | opinion
variables_entree: [revenu_imposable, parts_fiscales]
variables_sortie: [ir_net, revenu_disponible]
parametres: [ir.bareme.taux, ir.bareme.seuils, ir.decote]
sources: [lfi-2026-art2, dgfip-ircom-2024]
episodes: [IR-REC]
hypothese_de_jeu: non
auteur: eco-fiscalite
revues: {econometre: ok, neutralite: ok, architecte: ok}
---
## Résumé
## Équations
## Domaine de validité
## Propriétés attendues (deviennent des tests)
## Lecture selon les écoles
## Limites et hypothèses de jeu
## Historique
```

### Format d'un paramètre

```yaml
id: comportement.eri.top1
libelle: Élasticité du revenu imposable au taux de rétention, 1 % le plus aisé
unite: sans_dimension
centrale: 0.25
basse: 0.1
haute: 0.5
distribution: triangulaire
domaine_validite: "variations de taux marginal ≤ 5 points"
statut: source | hypothese_de_jeu
sources: [{id: cabannes-houdre-landais-2014, page: "tableau 4"}]
ecoles: {offre: haute, keynesienne: basse}
verifie_par: econometre
verifie_le: 2027-01-15
```

### Communication entre agents

- **Le manager est le point de passage**, comme dans Apollon : section « Besoins envers d'autres agents » des rapports, consultations demandées par le manager, contrats écrits.
- **Contrats écrits** : fiches de mécanisme, schémas des fichiers `params/`, `rules/` et `events/`, API publique du moteur (`engine/crates/api`), `docs/DATA_CONTRACTS.md`. Un agent qui modifie un contrat le signale ; le manager prévient ceux qui en dépendent.
- **Lecture ciblée** : la spec est découpée en `docs/spec/*.md` ; chaque agent ne lit que les fichiers listés dans son prompt, plus le brief.

### Formats de rapport

Tous reprennent le format commun d'Apollon (résumé, fichiers modifiés, tests, vérifications, contrats modifiés, besoins envers d'autres agents, écarts au brief, questions), avec ces ajouts :

| Famille | Ajout au rapport |
| --- | --- |
| Économistes | Fiches créées ou modifiées ; paramètres proposés avec source et page ; incertitudes principales ; lecture selon les écoles |
| Économètre et vérificateur de sources | Paramètres et sources vérifiés (valeur, page, statut) ; sources refusées et pourquoi ; résultats de `/valider` |
| Neutralité | Par fiche, nœud ou écran : `OK`, `RÉSERVE` ou `RÉSERVE BLOQUANTE`, avec le passage en cause et une correction |
| Game design et testeur de jeu | Intention visée ; résultats des robots par voie (taux de réussite des ambitions, stratégies dominantes, abus trouvés) ; ajustements faits |
| UX et direction artistique | Parcours testés, frictions relevées, captures avant et après |
| Développeurs et performance | Fiches implémentées ; empreintes de déterminisme ; mesures du budget de performance sur ta machine |

### Commandes

- `/roadmap` : crée ou met à jour `docs/ROADMAP.md`, reprise d'Apollon (phases : v0 = jalons J0 à J7, puis contenu, multijoueur asynchrone, version bureau, mods).
- `/jalon <n> [auto]` : reprise d'Apollon. Le manager fixe les consignes à partir de la spec et de l'état du dépôt, consulte l'architecte (obligatoire), la neutralité (obligatoire si un mécanisme ou un texte est touché), l'économètre (si un paramètre change), puis boucle tâche par tâche jusqu'à la PR ; `make valider` s'ajoute à `make test` en fin de jalon.
- `/bilan-agents` : reprise d'Apollon, avec `tools/agent_stats.py` copié tel quel ; une seule modification de prompt par version, comparaison après 5 tâches.
- `/mecanisme <ID>` (nouveau) : déroule le circuit fiche → revues → implémentation → validation pour un mécanisme.
- `/valider [épisode]` (nouveau) : lance la suite de validation et publie le rapport dans `validation/rapports/`.
- `/equilibrer [voie]` (nouveau) : lance une campagne de robots joueurs, puis le game designer équilibrage propose ses ajustements de coûts, de délais et de prérequis, validés par le directeur de jeu.

### Journal de performance

Même fichier `.claude/metrics/journal.jsonl` et mêmes lignes `tache` et `defaut` qu'Apollon, avec deux champs en plus : `domaine` et, pour les économistes, `revue_econometre` (ok ou corrigé). Un défaut découvert par `/valider` sur une fiche déjà validée compte comme défaut de l'économiste auteur, avec `origine: validation`.

### Exigences transverses (tous les agents)

- Déterminisme : aucune source d'aléa hors des flux du moteur, aucune dépendance à l'heure.
- Traçabilité : aucun chiffre sans source ou sans étiquette d'hypothèse de jeu.
- Unités typées dans le moteur.
- Neutralité : mêmes équations pour une hausse et une baisse ; vocabulaire descriptif.
- Budgets de performance tenus.
- Aucun appel réseau dans les tests ; adaptateurs factices pour tout LLM.

### Ajout du 13 décembre 2026 : l'intégrateur

Un 33ᵉ agent, `integrateur` (Opus, actif dès le J0), relit chaque PR comme un reviewer indépendant et orchestre git : branches, worktrees des tâches parallèles, conflits, PR, suivi de la CI, fusion, tags. C'est le seul agent qui ouvre et fusionne des PR. Détail : `.claude/agents/integrateur.md` et `docs/equipe.md`.
