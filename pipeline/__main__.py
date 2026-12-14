"""Ligne de commande :  uv run python -m pipeline <commande> [noms...]

  all                    fetch + process + build de tout, puis check (make data)
  check                  contrôle data/jeu/ (make data-check)
  fetch   [source ...]   télécharge les fichiers bruts dans data/cache/ (en cache ; --force pour retélécharger)
  process [source ...]   data/cache/<source>/ → data/interim/<source>/*.parquet
  build   [constructeur ...]  intermédiaires → data/jeu/
  list                   sources et constructeurs
  <source>               fetch + process de cette source (ex. dgfip_ircom)
  <constructeur>         build de ce constructeur (ex. params, qui ne lit que params/)
  population             population synthétique versionnée data/jeu/menages.json (graine 1) et son rapport

--offline : ne touche jamais au réseau. Un fichier absent du cache lève une erreur ; `fetch` ne fait
alors que vérifier que le cache est complet.

Porté d'Europe-Civilization (pipeline/__main__.py, MIT, © Andrej Karpathy, © Mathieu Astruc et
contributeurs), sans les commandes serve et package.
"""

from __future__ import annotations

import argparse
import sys
import time

from .build import BUILDERS
from .core import fetch
from .core.store import save_interim
from .sources import BY_ID, SOURCES


def _choisir(noms, registre, genre):
    if not noms:
        return list(registre)
    inconnus = [n for n in noms if n not in registre]
    if inconnus:
        sys.exit(f"{genre} inconnu(e)s : {', '.join(inconnus)} (voir : list)")
    return list(noms)


def cmd_fetch(noms, force=False):
    if fetch.OFFLINE and force:
        sys.exit("--force retélécharge, ce que --offline interdit")
    manquants = []
    for sid in _choisir(noms, BY_ID, "source"):
        print(f"[fetch] {sid}{' (--offline : contrôle du cache)' if fetch.OFFLINE else ''}")
        try:
            BY_ID[sid].fetch(force=force)
        except fetch.OfflineError as exc:
            print(f"    ! {exc}")
            manquants.append(sid)
    if manquants:
        sys.exit(f"--offline : fichiers bruts absents pour {', '.join(manquants)} (relancer sans --offline)")


def ordre_process(ids: list[str]) -> list[str]:
    """`ids`, chaque source après celles de son attribut `after` qui sont demandées."""
    ordre, vus = [], set()

    def visiter(sid):
        if sid in vus:
            return
        vus.add(sid)
        for dep in BY_ID[sid].after:
            if dep in ids:
                visiter(dep)
        ordre.append(sid)

    for sid in ids:
        visiter(sid)
    return ordre


def cmd_process(noms):
    for sid in ordre_process(_choisir(noms, BY_ID, "source")):
        t = time.time()
        print(f"[process] {sid}")
        src = BY_ID[sid]
        res = src.process()
        save_interim(
            sid,
            res.tables,
            src.colonnes,
            {"millesime": res.millesime, "fichiers": sorted(res.fichiers), "notes": res.notes, **res.extra},
        )
        print(f"    fait en {time.time() - t:.1f} s")


def cmd_build(noms):
    choisis = _choisir(noms, BUILDERS, "constructeur")
    ordre = [n for n in BUILDERS if n in choisis and not getattr(BUILDERS[n], "RUN_LAST", False)]
    ordre += [n for n in BUILDERS if n in choisis and getattr(BUILDERS[n], "RUN_LAST", False)]
    for nom in ordre:
        t = time.time()
        print(f"[build] {nom}")
        BUILDERS[nom].build()
        print(f"    fait en {time.time() - t:.1f} s")


def cmd_check() -> int:
    from . import check

    return check.main()


def cmd_list():
    print("sources :")
    for s in SOURCES:
        print(f"  {s.id:20} {s.info.titre}")
    print("constructeurs (dans l'ordre) :")
    for nom, mod in BUILDERS.items():
        print(f"  {nom:20} lit {', '.join(mod.REQUIRES) or 'params/'} → {', '.join(mod.PRODUCES)}")


def main(argv=None):
    p = argparse.ArgumentParser(prog="pipeline", description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("commande")
    p.add_argument("noms", nargs="*")
    p.add_argument("--force", action="store_true", help="fetch : retélécharge même si en cache")
    p.add_argument("--offline", action="store_true", help="n'utilise que le cache ; aucun accès réseau")
    a = p.parse_args(argv)
    fetch.OFFLINE = a.offline
    c = a.commande
    if c == "fetch":
        cmd_fetch(a.noms, a.force)
    elif c == "process":
        cmd_process(a.noms)
    elif c == "build":
        cmd_build(a.noms)
    elif c == "check":
        sys.exit(cmd_check())
    elif c == "all":
        cmd_fetch([], a.force)
        cmd_process([])
        cmd_build([])
        sys.exit(cmd_check())
    elif c == "list":
        cmd_list()
    elif c == "population":
        from . import population

        print("[population]")
        population.build()
    elif c in BY_ID:
        cmd_fetch([c], a.force)
        cmd_process([c])
    elif c in BUILDERS:
        cmd_build([c])
    else:
        sys.exit(f"commande inconnue : {c} (voir : list)")


if __name__ == "__main__":
    main()
