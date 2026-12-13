"""Contrôle le registre des paramètres et les épisodes de validation."""

from __future__ import annotations

import sys

from registres import controler_episodes, controler_parametres


def main() -> int:
    erreurs = controler_parametres().erreurs + controler_episodes().erreurs
    for e in erreurs:
        print(f"ERREUR {e}")
    print(f"check_params : {len(erreurs)} erreur(s)")
    return 1 if erreurs else 0


if __name__ == "__main__":
    sys.exit(main())
