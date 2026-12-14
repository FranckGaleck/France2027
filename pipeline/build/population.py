"""menages.json : population synthétique du jeu (graine 1), construite par pipeline/population/.

Constructeur mince : la méthode, la construction et les contrôles vivent dans `pipeline/population/`
(data-scientist, README.md) ; ce module les branche dans `make data` et `make data-check`. Placé après
`validation`, dont il lit les copies hors ligne (validation/donnees/), et après `params` et
`territoires`, dont il lit data/jeu/params.json et data/jeu/territoires.json. Il ne lit aucun
intermédiaire ni le cache : il tourne en CI sans réseau.

Contrat : docs/DATA_CONTRACTS.md, section « menages.json ».
"""

from __future__ import annotations

from pathlib import Path

from .. import population as _population

REQUIRES: list[str] = []  # aucun intermédiaire : fichiers versionnés seulement (voir LIT)
LIT = "validation/donnees/, IR-REC.yaml, params.json, territoires.json"
PRODUCES = ["menages.json"]


def build() -> None:
    _population.build()


def check(jeu_dir: Path) -> list[tuple[str, str]]:
    return _population.check(jeu_dir)
