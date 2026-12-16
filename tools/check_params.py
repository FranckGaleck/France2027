"""Contrôle le registre des paramètres, les dossiers de millésime et les épisodes de validation."""

from __future__ import annotations

import sys

from registres import controler_contraintes, controler_episodes, controler_parametres


def main() -> int:
    parametres = controler_parametres()
    erreurs = parametres.erreurs + controler_contraintes().erreurs + controler_episodes().erreurs
    for a in parametres.avertissements:
        print(f"AVERTISSEMENT {a}")
    for e in erreurs:
        print(f"ERREUR {e}")
    print(f"check_params : {len(erreurs)} erreur(s), {len(parametres.avertissements)} avertissement(s)")
    return 1 if erreurs else 0


if __name__ == "__main__":
    sys.exit(main())
