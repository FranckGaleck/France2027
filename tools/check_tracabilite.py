"""Vérifie que tout mécanisme codé a une fiche validée, et que toute fiche validée est cohérente."""

from __future__ import annotations

import sys

from registres import controler_tracabilite


def main() -> int:
    erreurs = controler_tracabilite().erreurs
    for e in erreurs:
        print(f"ERREUR {e}")
    print(f"check_tracabilite : {len(erreurs)} erreur(s)")
    return 1 if erreurs else 0


if __name__ == "__main__":
    sys.exit(main())
