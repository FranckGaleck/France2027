"""Banc Python du moteur : mêmes appels que perf/natif et perf/banc_wasm.mjs, via le module PyO3.

Usage : python perf/banc_python.py <dossier data/jeu> <options JSON>. Le module `france2027_moteur` est pris sur
le chemin d'import (perf/mesurer.py y place la roue construite pour la mesure). Sortie : JSON, durées en ns.
L'horloge sert au banc seulement : le moteur n'en lit aucune.
"""

import json
import sys
import time
from pathlib import Path

import france2027_moteur as moteur


def mesurer(dossier: Path, options: dict) -> dict:
    octets = [(dossier / nom).read_bytes() for nom in ("menages.json", "params.json", "territoires.json")]
    graine, mois, reps = options["graine"], options["mois"], options["repetitions"]
    commandes = options["commandes"]
    horloge = time.perf_counter_ns

    creation = []
    partie = None
    for _ in range(reps):
        t = horloge()
        partie = moteur.Partie(*octets, graine)
        creation.append(horloge() - t)

    pas = []
    empreinte = ""
    for k in range(mois):
        partie.appliquer(commandes[k % 2])
        t = horloge()
        empreinte = partie.avancer_mois()
        pas.append(horloge() - t)

    def chrono(f) -> list[int]:
        d = []
        for _ in range(reps):
            t = horloge()
            json.loads(f())
            d.append(horloge() - t)
        return d

    return {
        "creation_ns": creation,
        "pas_ns": pas,
        "agregats_territoires_ns": chrono(partie.agregats_territoires),
        "agregat_national_ns": chrono(partie.agregat_national),
        "sorties_foyers_ns": chrono(partie.sorties_foyers),
        "empreinte_finale": empreinte,
        "mois": partie.mois(),
        "module": moteur.__file__,
        "hote": f"python {sys.version.split()[0]}",
    }


if __name__ == "__main__":
    print(json.dumps(mesurer(Path(sys.argv[1]), json.loads(sys.argv[2]))))
