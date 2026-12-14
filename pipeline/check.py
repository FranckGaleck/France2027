"""Contrôles des fichiers de data/jeu/ : lance le check() de chaque constructeur.

Repris d'Europe-Civilization (pipeline/check.py, MIT) dans son principe : chaque constructeur porte
sa fonction check(jeu_dir) ; un check qui lève compte comme un ECHEC ; un ECHEC fait échouer la commande.
"""

from __future__ import annotations

import traceback
from pathlib import Path

from .build import BUILDERS
from .core import paths

NIVEAUX = ("OK", "NOTE", "ALERTE", "ECHEC")


def lancer(jeu_dir: Path | None = None) -> list[tuple[str, str, str]]:
    jeu_dir = jeu_dir or paths.JEU
    resultats = []
    for nom, mod in BUILDERS.items():
        try:
            for niveau, message in mod.check(jeu_dir):
                if niveau not in NIVEAUX:
                    niveau, message = "ECHEC", f"niveau inconnu {niveau!r} : {message}"
                resultats.append((nom, niveau, message))
        except Exception as exc:  # un check qui lève est un échec
            resultats.append((nom, "ECHEC", f"le contrôle a levé {exc!r}\n{traceback.format_exc()}"))
    from . import population

    try:
        for niveau, message in population.check(jeu_dir):
            resultats.append(("population", niveau, message))
    except Exception as exc:  # un check qui lève est un échec
        resultats.append(("population", "ECHEC", f"le contrôle a levé {exc!r}\n{traceback.format_exc()}"))
    return resultats


def main(jeu_dir: Path | None = None) -> int:
    resultats = lancer(jeu_dir)
    for nom, niveau, message in resultats:
        print(f"  [{niveau:6}] {nom:12} {message}")
    echecs = sum(1 for _, n, _ in resultats if n == "ECHEC")
    print(f"pipeline check : {echecs} échec(s), {sum(1 for _, n, _ in resultats if n == 'ALERTE')} alerte(s)")
    return 1 if echecs else 0
