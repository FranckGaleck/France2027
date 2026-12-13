"""Tableau de performance des agents Claude Code de France2027 (repris d'Apollon).

Lit le journal `.claude/metrics/journal.jsonl` (une ligne JSON par événement) et affiche, par agent
et par version de prompt : nombre de tâches, taux d'approbation au premier essai, essais moyens,
escalades, défauts trouvés après approbation, et un score synthétique.

Deux types d'événements :
- `tache`  : {"type": "tache", "date", "jalon", "tache", "agent", "version", "modele", "domaine",
              "essais": int, "verdict": "approuve" | "escalade"}
- `defaut` : {"type": "defaut", "date", "tache", "agent", "version",
              "origine": "qa" | "ci" | "validation" | "robots" | "humain"}

Usage : uv run python tools/agent_stats.py [--journal CHEMIN] [--agent NOM]
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_JOURNAL = Path(__file__).resolve().parents[1] / ".claude" / "metrics" / "journal.jsonl"
MIN_TACHES_COMPARAISON = 5


@dataclass
class Stats:
    agent: str
    version: str
    taches: int = 0
    premier_essai: int = 0
    essais_total: int = 0
    escalades: int = 0
    defauts: int = 0
    modeles: set[str] = field(default_factory=set)

    @property
    def taux_premier_essai(self) -> float:
        return self.premier_essai / self.taches if self.taches else 0.0

    @property
    def essais_moyens(self) -> float:
        return self.essais_total / self.taches if self.taches else 0.0

    @property
    def defauts_par_tache(self) -> float:
        return self.defauts / self.taches if self.taches else 0.0

    @property
    def score(self) -> float:
        """Score sur 100 : premier essai valorisé, escalades et défauts pénalisés."""
        if not self.taches:
            return 0.0
        escalade = self.escalades / self.taches
        brut = 100 * self.taux_premier_essai - 30 * escalade - 40 * self.defauts_par_tache
        return max(0.0, min(100.0, brut))


def lire_journal(chemin: Path) -> list[dict]:
    if not chemin.exists():
        return []
    evenements = []
    for numero, ligne in enumerate(chemin.read_text(encoding="utf-8").splitlines(), start=1):
        ligne = ligne.strip()
        if not ligne:
            continue
        try:
            evenements.append(json.loads(ligne))
        except json.JSONDecodeError as exc:
            raise ValueError(f"{chemin}:{numero} : ligne JSON invalide ({exc})") from exc
    return evenements


def agreger(evenements: list[dict]) -> dict[tuple[str, str], Stats]:
    stats: dict[tuple[str, str], Stats] = {}

    def obtenir(agent: str, version: str) -> Stats:
        cle = (agent, version)
        if cle not in stats:
            stats[cle] = Stats(agent=agent, version=version)
        return stats[cle]

    for ev in evenements:
        agent = ev.get("agent")
        version = str(ev.get("version", "?"))
        if not agent:
            continue
        s = obtenir(agent, version)
        if ev.get("type") == "tache":
            essais = int(ev.get("essais", 1))
            s.taches += 1
            s.essais_total += essais
            if ev.get("verdict") == "approuve" and essais == 1:
                s.premier_essai += 1
            if ev.get("verdict") == "escalade":
                s.escalades += 1
            if ev.get("modele"):
                s.modeles.add(str(ev["modele"]))
        elif ev.get("type") == "defaut":
            s.defauts += 1
    return stats


def comparer_versions(stats: dict[tuple[str, str], Stats]) -> list[str]:
    """Compare la dernière version de prompt de chaque agent à la précédente, si assez de tâches."""
    par_agent: dict[str, list[Stats]] = defaultdict(list)
    for s in stats.values():
        par_agent[s.agent].append(s)
    lignes = []
    for agent, versions in sorted(par_agent.items()):
        versions.sort(key=lambda s: _cle_version(s.version))
        if len(versions) < 2:
            continue
        avant, apres = versions[-2], versions[-1]
        if min(avant.taches, apres.taches) < MIN_TACHES_COMPARAISON:
            lignes.append(
                f"{agent} : v{apres.version} vs v{avant.version} — pas encore assez de tâches "
                f"({apres.taches}/{MIN_TACHES_COMPARAISON} sur la nouvelle version)"
            )
            continue
        ecart = apres.score - avant.score
        verdict = "garder" if ecart > 0 else "revenir à la version précédente"
        lignes.append(
            f"{agent} : v{apres.version} {apres.score:.0f} vs v{avant.version} {avant.score:.0f} "
            f"({ecart:+.0f}) → {verdict}"
        )
    return lignes


def _cle_version(version: str) -> tuple[int, str]:
    try:
        return (int(version), "")
    except ValueError:
        return (10**9, version)


def tableau(stats: dict[tuple[str, str], Stats]) -> str:
    entete = (
        f"{'agent':<28}{'version':>8}{'tâches':>8}{'1er essai':>11}"
        f"{'essais moy':>12}{'escalades':>11}{'défauts':>9}{'score':>7}"
    )
    lignes = [entete, "-" * len(entete)]
    for s in sorted(stats.values(), key=lambda s: (-s.score, s.agent)):
        lignes.append(
            f"{s.agent:<28}{s.version:>8}{s.taches:>8}{s.taux_premier_essai:>10.0%} "
            f"{s.essais_moyens:>11.1f}{s.escalades:>11}{s.defauts:>9}{s.score:>7.0f}"
        )
    return "\n".join(lignes)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--journal", type=Path, default=DEFAULT_JOURNAL)
    parser.add_argument("--agent", help="Limiter le tableau à un agent")
    args = parser.parse_args(argv)

    stats = agreger(lire_journal(args.journal))
    if args.agent:
        stats = {k: v for k, v in stats.items() if v.agent == args.agent}
    if not stats:
        print("Aucune tâche enregistrée pour l'instant.")
        return 0
    print(tableau(stats))
    comparaisons = comparer_versions(stats)
    if comparaisons:
        print("\nComparaison des versions de prompt :")
        for ligne in comparaisons:
            print(f"- {ligne}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
