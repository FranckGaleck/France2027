# Équipe d'agents France2027

France2027 est développé par une équipe d'agents Claude Code. La session principale joue le
**manager** ; les autres sont des sous-agents spécialisés qu'il lance tâche par tâche. Version
longue, avec compétences et justification de chaque rôle : `docs/spec/90-equipe.md`.

## Qui fait quoi

| Agent | Rôle | Périmètre | Modèle | Actif dès |
| --- | --- | --- | --- | --- |
| `manager` | Lead produit : roadmap, consignes, découpage, routage, verdicts, journal, PR | `docs/ROADMAP.md`, `docs/adr/`, journal | Opus, effort élevé | J0 |
| `architecte` | Lead technique : plans, contrats, modèle de données, revues | `docs/adr/` | Opus | J0 |
| `directeur-jeu` | Lead de l'expérience : boucle, ressources, ton, verdict « est-ce amusant ? » | `docs/spec/design.md` | Opus | J0 |
| `eco-macro` | Macro, stock-flux, entrées-sorties, mobilité, marchés financiers | `docs/mecanismes/MAC-*`, `OUV-*`, `FINM-*` | Opus | J1 |
| `eco-fiscalite` | Fiscalité, finances publiques, dette | `docs/mecanismes/FIS-*`, `FIN-*` | Opus | J0 |
| `eco-logement` | Logement, immobilier, patrimoine (**en pause au J1**) | `docs/mecanismes/LOG-*` | Sonnet | J1 |
| `eco-travail` | Travail, retraites, protection sociale, composition de la dépense | `docs/mecanismes/TRA-*`, `RET-*`, `SOC-*` | Sonnet | J1 |
| `eco-europe` | Droit économique de l'UE, commerce, coordination fiscale (OCDE, G20) (**en pause au J1**) | `docs/mecanismes/UE-*`, `MON-*` | Opus | J1 |
| `eco-ia` | IA, automatisation, productivité, politique industrielle (**en pause au J1**) | `docs/mecanismes/IA-*`, `IND-*` | Opus | J4 |
| `eco-comparee` | Expériences étrangères qui calibrent les arbres (**en pause au J1**) | `docs/cas/` | Sonnet | J1 |
| `econometre` | Registre des paramètres, calibrage, suite de validation | `params/`, `validation/`, `calibrage/` | Opus | J0 |
| `verificateur-sources` | Vérifie chaque source, valeur, page ; liens morts | `sources/`, `docs/sources/` | Opus | J0 |
| `data-engineer` | Pipeline, contrats de données, état initial | `pipeline/`, `docs/DATA_CONTRACTS.md` | Opus | J0 |
| `data-scientist` | Population synthétique, inférence écologique, analyse des robots | `pipeline/population/`, `analyses/` | Opus | J1 |
| `politologue` | Opinion, électorats, partis, sondages | `docs/mecanismes/POL-*`, `OPI-*` | Opus | J1 |
| `institutions-fr` | Constitution, procédure parlementaire, Conseil constitutionnel | `rules/institutions/` | Sonnet | J1 |
| `institutions-ue` | Traités, Conseil de l'UE, infractions, articles 7 et 50 | `rules/ue/` | Sonnet | J1 |
| `game-designer-systemes` | Arbres, ressources, décrets, crises, ambitions | `content/arbres/`, `content/decrets/`, `params/jeu/` | Opus | J1 |
| `game-designer-equilibrage` | Équilibrage, difficulté, seuils des robots | `params/jeu/equilibrage.yaml`, `playtest/criteres.yaml` | Opus | J1 |
| `narrative-designer` | Ton, fragments, textes des événements, personnages fictifs | `content/textes/`, `content/i18n/`, `events/` (textes) | Sonnet | J1 |
| `designer-evenements` | Événements et chaînes à la Paradox : déclencheurs, choix, suites, effets par le moteur | `content/evenements/`, `docs/evenements/` | Opus | J1 |
| `testeur-de-jeu` | Robots joueurs, campagnes, rapports de jeu | `playtest/` | Sonnet | J1 |
| `panel-joueurs` | Évalue chaque démo interne sous 4 profils (Paradox, Democracy 4, occasionnel, passionné) avant les testeurs humains, sans les remplacer ; **au moins une fois par semaine** | `playtest/panel/` | Opus | J1 |
| `game-designer-experience` | 5 premières minutes, tutoriel, rythme, retours à chaque décision (juice), clarté de l'objectif ; avec `ux-designer` et `panel-joueurs` | `docs/experience/`, `content/tutoriel/` | Opus | J1 |
| `ux-designer` | Parcours, lisibilité, tutoriel, accessibilité | `docs/ux/`, `web/src/ui/prototypes/` | Opus | J1 |
| `directeur-artistique` | Identité visuelle, carte, iconographie | `web/src/theme/`, `assets/` | Sonnet | J1 |
| `dev-moteur` | Moteur Rust, WASM, Python, déterminisme, sauvegarde | `engine/` | Opus | J0 |
| `dev-interface` | Écrans, état de l'application, pont avec le moteur (Web Worker) | `web/src/` hors carte, thème, prototypes, `ux/`, `fin/`, `spectacle/` | Opus | J1 |
| `dev-ux` | UX engineer : animations, rendu mobile et responsive, accessibilité, carte de fin, moments spectaculaires (hémicycle, carte qui s'allume, une de journal) | `web/src/ux/`, `web/src/fin/`, `web/src/spectacle/` | Opus | J1 |
| `dev-carte` | Carte, calques, rendu | `web/src/carte/` | Sonnet | J0 |
| `dev-perf` | Profilage et optimisation ; budget tenu sur la machine de référence | `perf/` ; ailleurs sur brief | Opus | J0 |
| `qa` | Tests transverses, déterminisme multi-navigateurs, non-régression | `tests/`, `web/e2e/` | Opus | J0 |
| `devops` | CI, outillage, licences des dépendances, versions bureau | `.github/`, `Makefile`, `pyproject.toml` | Sonnet | J0 |
| `integrateur` | Revue indépendante des PR ; branches, worktrees, conflits, PR, CI, fusion, tags | git et PR (contenu des fichiers : conflits seulement) | Opus | J0 |
| `veille` | Conseil : état de l'art, outils, plateformes (la concurrence passe à `etude-marche`) | `docs/veille/` | Sonnet | J1 |
| `etude-marche` | Conseil : jeux comparables, avis, ventes estimées, prix, publics, benchmarks de listes de souhaits, positionnement | `docs/marche/` | Sonnet | J1 |
| `marketing` | Page Steam, bande-annonce, calendrier, contenus courts, kits presse et enseignant, streamers et médias (rôle « communauté » inclus) ; neutralité et anonymat de l'humain | `docs/marketing/`, `marketing/` | Sonnet | J1 |
| `conformite` | Conseil : licences, données, image, sondages, statut d'agent public | `docs/licenses.md` | Sonnet | J0 |
| `neutralite` | Réserve bloquante sur cinq points (mêmes équations, aucune voie gagnante par construction, aucun effet hors moteur, aucune personne réelle, aucun « programme de parti ») ; avis sur le reste ; revue par lot, chaque semaine et avant chaque démo | `docs/neutralite/` | Opus | J0 |

Un agent en Sonnet passe en Opus si `/bilan-agents` montre des erreurs répétées (décision humaine).

## Trois leads

| Sujet | Décide | Consulte |
| --- | --- | --- |
| Périmètre, priorités, ordre des tâches, roadmap | `manager` | `architecte`, `directeur-jeu` |
| Architecture, contrats, technologies | `architecte` | `manager` |
| Expérience de jeu, ressources, arbres, rythme | `directeur-jeu` | `manager`, `econometre` |
| Ton, humour, parodie, palette, formulations, événements, succès (avis de `neutralite`) | `directeur-jeu` | `neutralite`, `narrative-designer` |
| Contenu d'un mécanisme économique | l'économiste du domaine | `econometre`, `neutralite` |
| Désaccord persistant | l'humain | — |

Réalisme contre plaisir : on peut simplifier l'affichage, regrouper, accélérer le temps, jamais
changer un résultat du moteur pour rendre une voie plus agréable. Un résultat frustrant appelle de
l'information, des choix ou de la préparation, pas un bonus.

## Réserves bloquantes et équilibre de l'équipe (décisions de l'humain du 2026-12-15)

**Deux réserves bloquantes, au même rang.** Une livraison n'est pas approuvée tant que l'une d'elles est levée.

| Réserve | Qui | Sur quoi, seulement |
| --- | --- | --- |
| `RÉSERVE BLOQUANTE` (neutralité) | `neutralite` | mêmes équations dans les deux sens ; aucune voie gagnante par construction ; aucun effet de jeu hors moteur ; aucune personne réelle ; aucun préréglage « programme de tel parti » |
| `RÉSERVE BLOQUANTE EXPÉRIENCE` | `directeur-jeu` | une livraison qui dégrade le critère P0 (finir sa partie et vouloir rejouer) |

La réserve d'expérience ne peut jamais servir à changer un résultat du moteur ni à favoriser une voie. En cas de
conflit entre les deux réserves, l'humain tranche.

**Avis non bloquants de `neutralite`**, arbitrés par `directeur-jeu` : ton, humour, parodie, palette, formulations
des textes, événements, succès.

**Personnages partisans.** Syndicats, patronat, think tanks, ministres, journaux et partis parodiques peuvent avoir
des points de vue tranchés, de la mauvaise foi et de l'humour. La règle est l'**équilibre global** (chaque camp a ses
outrances), vérifié sur l'ensemble des textes, pas texte par texte.

**Exposition des leviers.** On préfère ouvrir un levier avec une valeur `hypothese_de_jeu` et sa fourchette,
expliquées dans « Pourquoi ce chiffre ? », plutôt que le fermer. Un levier n'est fermé que si son chiffre serait faux
d'un facteur important (cas du sommet de l'IR) ou contredirait en public un chiffrage officiel.

**Rythme de la neutralité.** `neutralite` revoit par lot, une fois par semaine et avant chaque démo, pas à chaque
tâche ; le manager lui confie le lot (commits depuis la revue précédente).

**Équilibre du J1.**
- Au moins la moitié des tâches restantes du J1 portent sur l'expérience de jeu (design, interface, contenu,
  tests de joueurs) ; le manager le vérifie à chaque lancement et `directeur-jeu` signale tout écart.
- `panel-joueurs` passe sur chaque démo interne, au moins une fois par semaine.
- En pause pendant le J1, sauf demande précise d'un autre agent : `eco-logement`, `eco-europe`, `eco-ia`,
  `eco-comparee`. Les autres économistes ne sont sollicités que pour les leviers de la démo.

## Circuits

### Économiste → développeur → validation

1. **Fiche** : l'économiste du domaine rédige `docs/mecanismes/<ID>.md` (gabarit `_gabarit.md`),
   statut `brouillon`, avec les paramètres proposés.
2. **Revue croisée**, en parallèle : `verificateur-sources` ouvre chaque source ; `econometre`
   inscrit les paramètres au registre ; `neutralite` relit le cadrage ; `architecte` vérifie que
   le mécanisme tient dans le modèle de données. Statut `validee` quand les quatre sont favorables.
3. **Implémentation** : brief au développeur avec l'ID ; annotation `#[mecanisme("ID")]` ; les
   propriétés attendues de la fiche deviennent des tests.
4. **Validation** : `econometre` met à jour les épisodes et lance `/valider`.
5. **Signature** : l'économiste lit le rapport et note `conforme` ou `écart` avec son diagnostic.
6. **Traçabilité** : `tools/check_tracabilite.py` échoue en CI si un mécanisme est codé sans
   fiche validée, si une fiche validée n'a pas de test, ou si un paramètre utilisé manque au registre.

### Game design → moteur → robots

1. `directeur-jeu` fixe l'intention (ce que le joueur doit ressentir et décider).
2. `game-designer-systemes` la traduit en nœuds, décrets ou crises, exprimés en leviers du moteur.
3. `designer-evenements` écrit la structure des événements et de leurs chaînes (déclencheurs, choix, suites, effets
   par le moteur) ; `narrative-designer` en écrit les textes.
4. L'économiste du domaine vérifie les effets annoncés ; `neutralite` relit dans sa revue hebdomadaire par lot,
   en particulier la symétrie des effets des événements.
5. `game-designer-experience` fixe les 5 premières minutes, le rythme et les retours de chaque décision ;
   `ux-designer` maquette ; `dev-interface` construit l'écran et l'état ; `dev-ux` les animations, le mobile,
   l'accessibilité, la carte de fin et les moments spectaculaires ; `directeur-artistique` fixe l'apparence.
6. À chaque démo interne, `panel-joueurs` rend sa lecture par profil, avant les testeurs humains (P0 reste mesuré sur
   de vrais testeurs).
7. `testeur-de-jeu` lance les robots ; `game-designer-equilibrage` ajuste coûts, délais et
   prérequis, jamais les équations.
8. `directeur-jeu` rend son verdict sur l'expérience (avec, s'il y a lieu, une `RÉSERVE BLOQUANTE EXPÉRIENCE`) ;
   le manager sur la livraison.

### Git et PR

1. Le manager approuve chaque tâche et la commite (`type(portée): description`).
2. `integrateur` crée la branche du jalon, un worktree par tâche lancée en parallèle, rapatrie les
   tâches approuvées et règle les conflits.
3. En fin de jalon, `integrateur` ouvre la PR, la relit en entier comme un reviewer indépendant et
   conclut `PR APPROUVÉE` ou `PR À CORRIGER` ; les corrections repartent vers les agents auteurs.
4. CI verte, revue approuvée, pas de réserve bloquante ni de décision réservée à l'humain :
   `integrateur` fusionne, supprime la branche et pose le tag `j<n>`.

## Communication entre agents

Les sous-agents ne se parlent pas directement : **le manager est le point de passage**.

1. **Section « Besoins envers d'autres agents » du rapport** : le manager crée la tâche pour
   l'agent concerné, puis renvoie le résultat au demandeur.
2. **Consultation** : le manager demande à un agent de relire le travail d'un autre dans son domaine.
3. **Contrats écrits** : fiches de mécanisme, schémas de `schemas/`, API publique du moteur
   (`engine/crates/api`), `docs/DATA_CONTRACTS.md`. Un agent qui change un contrat le signale ;
   le manager prévient ceux qui en dépendent.

## Format commun du rapport

```
RAPPORT TÂCHE <n> — <agent>
Résumé : <2 lignes>
Fichiers modifiés : <liste>
Tests ajoutés ou modifiés : <liste>
Vérifications : make check <résultat> · tests ciblés ou make test (développeurs) <résultat> · make lint <résultat> · params consommés modifiés : <non / liste>
Contrats modifiés : <aucun / liste>
Besoins envers d'autres agents : <aucun / agent → besoin>
Écarts par rapport au brief : <aucun / liste justifiée>
Questions : <aucune / liste>
```

Ajouts par famille :

| Famille | Ajout |
| --- | --- |
| Économistes | Fiches ; paramètres proposés avec source et page ; incertitudes principales ; lecture selon les écoles |
| Econometre et vérificateur | Paramètres et sources vérifiés (valeur, page, statut) ; sources refusées et pourquoi ; résultats de `/valider` |
| Neutralité | Par fiche, nœud ou écran : `OK`, `RÉSERVE` ou `RÉSERVE BLOQUANTE`, passage en cause, correction |
| Game design et testeur | Intention ; résultats des robots par voie ; stratégies dominantes ; abus trouvés ; ajustements |
| UX et direction artistique | Parcours testés, frictions, captures avant et après |
| Développeurs et performance | Fiches implémentées ; empreintes de déterminisme ; mesures du budget de performance |

## Tests, worktrees et CI (décision de l'humain du 2026-12-14)

- **Agents développeurs** (`dev-*`, `data-engineer`, `data-scientist` pour le pipeline, `devops`) :
  pendant le travail, seulement les tests ciblés de ce qu'ils modifient (`cargo test -p <crate>`,
  `pytest <dossier>`, `vitest <fichier>`) ; `make test` complet une seule fois, juste avant le rapport.
  Un agent qui ne touche pas `web/` ne lance pas les tests web.
- **Agents de spécification et de conseil** (`eco-*`, `econometre`, `politologue`, `institutions-*`,
  `neutralite`, `conformite`, `veille`, `verificateur-sources`, `directeur-jeu`, `game-designer-*`,
  `narrative-designer`, `designer-evenements`, `ux-designer`, `architecte`, `etude-marche`,
  `marketing`) : `make check` seulement, jamais `make test` ni de build. S'ils modifient un fichier de
  `params/` déjà lu par le moteur ou le pipeline, ils l'écrivent dans le rapport (« params consommés
  modifiés ») et le manager lance `make test` à l'intégration.
- **Au plus 2 agents développeurs en parallèle** (ceux qui compilent ou lancent Playwright), avec
  `CARGO_BUILD_JOBS=4` ; les agents de spécification et de conseil ne comptent pas.
- **Le manager ou `qa`** lance `make test` complet sur l'arbre intégré avant chaque commit approuvé.
- **Worktrees** : `make worktree-init` (idempotent, sans réseau) relie `node_modules` (liens durs, `package-lock.json`
  identique), copie le `target/` cargo du principal sans `incremental`, réutilise WASM et module Python si le
  moteur est identique et à jour, sinon les reconstruit, et copie `data/cache` et `data/interim`. Il affiche ce
  qu'il a réutilisé. Pas de `CARGO_TARGET_DIR` partagé (verrous et conflits entre compilations simultanées).
- **Sans `web/`** : `make test-sans-web` (ou `make test SANS_WEB=1`) saute les tests web ; la CI lance tout.
- **Fraîcheur de `params.json`** : `make check` (donc `make test`) échoue si `data/jeu/params.json` est périmé
  (`tests/pipeline/test_params_a_jour.py`) ; régénérer par `python -m pipeline params`.
- **CI** : aucun `Monitor` sur une commande déjà terminée ; un agent qui attend la CI rend la main au
  lieu d'attendre.
- **Identité git** : aucun agent ne la modifie (`AGENTS.md`).

## Worktrees des agents (règles communes)

- Chaque tâche tourne dans son worktree `.claude/worktrees/agent-*`. Avant tout travail :
  `git reset --hard j1-budget-2028` (ou la branche du jalon), puis `make worktree-init`.
- La branche du J1 a été réécrite le 2026-12-14 (auteurs) : ne jamais fusionner ni rebaser sur un
  commit antérieur à `4dadb96`.
- L'agent commite dans son worktree avec `git commit` simple (identité de l'humain, sans
  `Co-Authored-By`) et ne pousse pas ; le manager intègre par cherry-pick et pousse.
- Si `git commit` échoue, laisser les changements indexés et lister les fichiers exacts.
- Le rapport donne le SHA, la liste exacte des fichiers et la ligne « params consommés modifiés ».
- Les fichiers temporaires vont dans le scratchpad de la session ; rien d'important n'y reste
  (`/tmp` est effacé au redémarrage de WSL).

## Exigences transverses (tous les agents)

- Déterminisme : aucune source d'aléa hors des flux du moteur, aucune dépendance à l'heure.
- Traçabilité : aucun chiffre sans source ou sans étiquette `hypothese_de_jeu`.
- Unités typées dans le moteur.
- Neutralité : mêmes équations pour une hausse et une baisse ; aucune voie gagnante par construction.
- Budgets de performance tenus sur la machine de référence (`perf/machine_reference.yaml`).
- Aucun appel réseau dans les tests ; aucun LLM dans le jeu.

## Performance des agents

Chaque agent a une ligne `Version du prompt : n`. Après chaque verdict final, le manager ajoute une
ligne au journal `.claude/metrics/journal.jsonl` :

```json
{"type": "tache", "date": "2027-01-10", "jalon": 0, "tache": "J0-T3", "agent": "dev-moteur", "version": "1", "modele": "opus", "domaine": "moteur", "essais": 2, "verdict": "approuve"}
```

`verdict` vaut `approuve` ou `escalade`. Un défaut trouvé plus tard sur une tâche approuvée ajoute :

```json
{"type": "defaut", "date": "2027-01-12", "tache": "J0-T3", "agent": "dev-moteur", "version": "1", "origine": "qa"}
```

`origine` vaut `qa`, `ci`, `validation`, `robots` ou `humain`. Un défaut trouvé par `/valider` sur
une fiche déjà validée est imputé à l'économiste auteur. `make agents-stats` affiche, par agent et
par version : tâches, taux d'approbation au premier essai, essais moyens, escalades, défauts et un
score sur 100. `/bilan-agents` modifie le prompt des agents qui sous-performent, une modification
par version, et compare après 5 tâches.
