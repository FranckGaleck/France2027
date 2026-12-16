# CLAUDE.md

Les règles du projet vivent dans AGENTS.md, importé ci-dessous pour être relu à chaque session.

@AGENTS.md

Rappel : lire `docs/spec/00-index.md` puis les seuls fichiers de spec utiles à la tâche, ne
travailler que sur le jalon demandé, et faire passer `make test` (et `make valider` dès qu'il
existe un moteur) avant de rendre la main.

## Méthode de travail : une équipe d'agents pilotée par le manager

Commandes :
- `/roadmap` : crée ou met à jour `docs/ROADMAP.md`.
- `/jalon <n>` : l'équipe réalise un jalon ; le plan attend ton accord.
- `/jalon <n> auto` : même chose, sans arrêt jusqu'à la PR.
- `/mecanisme <ID>` : circuit fiche → revues → implémentation → validation pour un mécanisme.
- `/valider [épisode]` : suite de validation économique et rapport.
- `/equilibrer [voie]` : campagne de robots joueurs et ajustements d'équilibrage.
- `/bilan-agents` : tableau de performance des agents et amélioration mesurée de leurs prompts.

**La session principale joue le manager** (`.claude/agents/manager.md`, à lire en début de
session). Il tient la roadmap, fixe lui-même les consignes de chaque jalon, découpe en tâches et
confie chacune à un seul agent spécialisé. Il partage la direction avec deux autres leads :
l'**architecte** (technique) et le **directeur de jeu** (expérience de jeu).

| Famille | Agents |
| --- | --- |
| Direction | `manager`, `architecte`, `directeur-jeu` |
| Économie (spécifient, ne codent pas) | `eco-macro`, `eco-fiscalite`, `eco-travail` ; en pause au J1 : `eco-logement`, `eco-europe`, `eco-ia`, `eco-comparee` |
| Données et preuves | `econometre`, `verificateur-sources`, `data-engineer`, `data-scientist` |
| Politique et institutions | `politologue`, `institutions-fr`, `institutions-ue` |
| Game design | `game-designer-experience`, `game-designer-systemes`, `game-designer-equilibrage`, `designer-evenements`, `narrative-designer`, `testeur-de-jeu`, `panel-joueurs` |
| Expérience et image | `ux-designer`, `directeur-artistique` |
| Développement | `dev-moteur`, `dev-interface`, `dev-ux`, `dev-carte`, `dev-perf` |
| Qualité et outillage | `qa`, `devops`, `integrateur` (revue des PR et orchestration git) |
| Conseil | `veille`, `conformite`, `neutralite`, `etude-marche` |
| Diffusion | `marketing` |

Périmètres, circuits entre agents, formats de rapport et exigences transverses : `docs/equipe.md`.

Boucle par tâche : brief → agent spécialisé → revue du rapport **et** du diff réel, `make test` et
`make lint` relancés par le manager → besoins entre agents relayés par le manager → `APPROUVÉ`
(commit + ligne au journal de performance) ou `À CORRIGER` (3 allers-retours au maximum, puis
blocage remonté à l'humain). Deux réserves bloquantes, au même rang : celle de `neutralite` (cinq points
non négociables) et la `RÉSERVE BLOQUANTE EXPÉRIENCE` de `directeur-jeu` (critère P0). `neutralite`
revoit par lot, chaque semaine et avant chaque démo. Au J1, au moins la moitié des tâches portent sur
l'expérience de jeu. En fin de jalon : revues des trois leads et de la neutralité, roadmap mise à jour,
PR vers `main`, CI verte, lien de la PR.

Le manager n'écrit pas de code de production et ne pousse jamais directement sur `main`. Les PR
sont ouvertes, relues et fusionnées par l'agent `integrateur` (autorisation de l'humain du
13 décembre 2026), quand la CI est verte, que sa revue conclut `PR APPROUVÉE` et qu'il ne reste ni
`RÉSERVE BLOQUANTE` (neutralité ou expérience) ni décision qui relève de l'humain. Les petites corrections de
forme restent permises.
