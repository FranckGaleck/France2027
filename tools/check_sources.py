"""Contrôle le registre des sources. Avec --en-ligne (tâche nocturne), vérifie aussi que les liens répondent."""

from __future__ import annotations

import argparse
import sys
import urllib.request

from registres import charger_sources, controler_sources


def verifier_lien(url: str, delai: float = 20.0) -> str | None:
    requete = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "France2027-check-sources"})
    try:
        with urllib.request.urlopen(requete, timeout=delai) as reponse:
            return None if reponse.status < 400 else f"HTTP {reponse.status}"
    except Exception as exc:  # noqa: BLE001 - on rapporte toute erreur réseau
        try:
            with urllib.request.urlopen(url, timeout=delai) as reponse:
                return None if reponse.status < 400 else f"HTTP {reponse.status}"
        except Exception:  # noqa: BLE001
            return str(exc)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--en-ligne", action="store_true", help="vérifier aussi les liens (réseau)")
    args = parser.parse_args(argv)
    erreurs = list(controler_sources().erreurs)
    if args.en_ligne:
        for ident, source in sorted(charger_sources().items()):
            if source.get("statut") == "refusee":
                continue
            probleme = verifier_lien(source["url"])
            if probleme:
                erreurs.append(f"source {ident} : lien injoignable ({probleme})")
    for e in erreurs:
        print(f"ERREUR {e}")
    print(f"check_sources : {len(erreurs)} erreur(s)")
    return 1 if erreurs else 0


if __name__ == "__main__":
    sys.exit(main())
