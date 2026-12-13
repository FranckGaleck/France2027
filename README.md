# France2027

Jeu de gestion politique et économique de la France contemporaine. Le joueur gouverne la France à
partir de juin 2027, dans une économie ouverte, face à des voisins qui réagissent, à l'Union
européenne, à l'IA et aux marchés. Chaque effet chiffré vient d'un moteur de simulation
déterministe, calibré sur les données publiques et testé sur des réformes passées ; ce qui n'est pas
sourcé est affiché comme hypothèse de jeu. Aucun LLM dans le jeu.

Le projet est développé par une équipe d'agents Claude Code pilotée par un manager.

- Spécification : `docs/spec/00-index.md`
- Équipe et méthode : `CLAUDE.md`, `AGENTS.md`, `docs/equipe.md`
- Roadmap : `docs/ROADMAP.md`

## Démarrer

```bash
uv sync
make check
claude            # puis /jalon 0
```

## Licences

Code sous licence MIT. Le code repris d'Europe-Civilization (`third_party/europe-civilization/`)
garde ses mentions : © Andrej Karpathy (usaciv) et © Mathieu Astruc et contributeurs. Les données
gardent leurs propres licences : `docs/licenses.md`.
