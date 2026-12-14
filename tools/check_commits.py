"""Contrôle des messages de commit d'une PR : `type(portée): description`.

Les types sont ceux d'AGENTS.md ; la portée est obligatoire ; `ci` n'est pas un type (on écrit `chore(ci)`).
Seuls les commits de la PR (`base..head`) sont contrôlés, jamais l'historique de `main`. Les commits de fusion
sont ignorés. Aucun accès réseau : lecture de l'historique git local.

Usage : python tools/check_commits.py BASE [HEAD]   (HEAD vaut HEAD par défaut)
"""

from __future__ import annotations

import re
import subprocess
import sys

TYPES = ("feat", "fix", "docs", "test", "chore", "refactor", "perf")
MOTIF = re.compile(rf"^(?:{'|'.join(TYPES)})\([^()\s:][^():]*\): \S.*$")


def sujet_valide(sujet: str) -> bool:
    """Vrai si le sujet respecte `type(portée): description` (portée non vide, description non vide)."""
    return bool(MOTIF.match(sujet)) and sujet == sujet.rstrip()


def sujets_invalides(sujets: list[str]) -> list[str]:
    """Sujets à refuser ; les fusions (`Merge ...`) sont ignorées."""
    return [s for s in sujets if not s.startswith("Merge ") and not sujet_valide(s)]


def sujets_de_la_pr(base: str, head: str = "HEAD") -> list[str]:
    sortie = subprocess.run(
        ["git", "log", "--no-merges", "--format=%s", f"{base}..{head}"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return [ligne for ligne in sortie.splitlines() if ligne]


def main(argv: list[str]) -> int:
    if not 1 <= len(argv) <= 2:
        print(__doc__)
        return 2
    mauvais = sujets_invalides(sujets_de_la_pr(*argv))
    for s in mauvais:
        print(f"Message refusé : {s!r}", file=sys.stderr)
    if mauvais:
        print(
            f"{len(mauvais)} commit(s) hors convention `type(portée): description` "
            f"(types : {', '.join(TYPES)} ; `ci` s'écrit `chore(ci)`).",
            file=sys.stderr,
        )
        return 1
    print("Messages de commit conformes.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
