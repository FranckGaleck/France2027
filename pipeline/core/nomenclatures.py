"""Nomenclatures versionnées du pipeline (pipeline/nomenclatures/*.yaml)."""

from __future__ import annotations

from functools import cache

import yaml

from . import paths


@cache
def territoires() -> dict:
    """Contenu de pipeline/nomenclatures/territoires.yaml (territoires du jeu, COG → NUTS 2024)."""
    return yaml.safe_load((paths.NOMENCLATURES / "territoires.yaml").read_text(encoding="utf-8"))


def territoire_de_region(cog_region: str | None) -> str | None:
    """Identifiant de territoire (NUTS 2024) d'une région COG, ou None."""
    if cog_region is None:
        return None
    for t in territoires()["territoires"]:
        if cog_region in t["cog_regions"]:
            return t["id"]
    return None
