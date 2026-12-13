"""territoires.json : les 14 territoires du jeu (13 régions métropolitaines et l'outre-mer agrégé).

Contrat : ADR 0003 D15 et docs/DATA_CONTRACTS.md. Identifiants seulement (code NUTS 2024, codes COG
des régions), sans contours (ADR 0003 D11) : les contours vivent dans carte.json. Construit depuis
pipeline/nomenclatures/territoires.yaml, contrôlé contre la couche régions d'IGN (codes et noms).
"""

from __future__ import annotations

import json
from pathlib import Path

from ..core import nomenclatures
from ..core.store import dumps_jeu, interim_exists, load_table, write_jeu

REQUIRES = ["ign_admin_express"]
PRODUCES = ["territoires.json"]
FORMAT = "france2027.territoires"


def construire(nomenclature: dict, regions_ign: list[dict] | None) -> dict:
    terr = [
        {
            "id": t["id"],
            "nom": t["nom"],
            "nuts": t["id"],
            "cog_regions": list(t["cog_regions"]),
            "outre_mer": bool(t["outre_mer"]),
        }
        for t in nomenclature["territoires"]
    ]
    erreurs = verifier(terr, regions_ign)
    if erreurs:
        raise ValueError("; ".join(erreurs))
    return {
        "format": FORMAT,
        "version_format": 1,
        "niveau": "region",
        "millesime_cog": nomenclature["millesime_cog"],
        "nomenclature_nuts": nomenclature["nomenclature_nuts"],
        "territoires": terr,
    }


def verifier(terr: list[dict], regions_ign: list[dict] | None) -> list[str]:
    """Règles de D15 ; si la couche IGN est fournie, codes COG et noms des régions seules."""
    err = []
    ids = [t["id"] for t in terr]
    if len(terr) != 14 or len(set(ids)) != 14:
        err.append(f"14 territoires distincts attendus, {len(set(ids))} trouvés")
    metro = [t for t in terr if not t["outre_mer"]]
    cles_metro = [min(t["cog_regions"]) for t in metro]
    if terr[: len(metro)] != metro or cles_metro != sorted(cles_metro):
        err.append("ordre : régions métropolitaines par code COG croissant, puis l'outre-mer")
    cogs = [c for t in terr for c in t["cog_regions"]]
    if len(set(cogs)) != len(cogs):
        err.append("une région COG appartient à plusieurs territoires")
    if any(t["nuts"] != t["id"] for t in terr):
        err.append("l'identifiant de jeu doit être le code NUTS")
    if regions_ign is not None:
        ign = {r["code_insee"]: r["nom"] for r in regions_ign}
        if set(cogs) != set(ign):
            err.append(
                f"codes COG ≠ couche IGN : en trop {sorted(set(cogs) - set(ign))}, "
                f"manquants {sorted(set(ign) - set(cogs))}"
            )
        for t in terr:
            if len(t["cog_regions"]) == 1 and ign.get(t["cog_regions"][0]) not in (None, t["nom"]):
                err.append(f"{t['id']} : nom {t['nom']!r} ≠ nom officiel IGN {ign[t['cog_regions'][0]]!r}")
    return err


def build() -> None:
    write_jeu("territoires.json", construire(nomenclatures.territoires(), load_table("ign_admin_express", "regions")))


def check(jeu_dir: Path) -> list[tuple[str, str]]:
    p = jeu_dir / "territoires.json"
    if not p.exists():
        return [("ECHEC", "territoires.json absent")]
    d = json.loads(p.read_text(encoding="utf-8"))
    if d.get("format") != FORMAT or d.get("version_format") != 1:
        return [("ECHEC", f"territoires.json : format {d.get('format')!r} inattendu")]
    out = []
    for cle in ("niveau", "millesime_cog", "nomenclature_nuts", "territoires"):
        if d.get(cle) is None:
            out.append(("ECHEC", f"territoires.json : clé {cle} manquante"))
    for t in d.get("territoires", []):
        if set(t) != {"id", "nom", "nuts", "cog_regions", "outre_mer"}:
            out.append(("ECHEC", f"territoires.json : {t.get('id')} : champs {sorted(t)}"))
    ign = load_table("ign_admin_express", "regions") if interim_exists("ign_admin_express") else None
    out += [("ECHEC", f"territoires.json : {e}") for e in verifier(d.get("territoires", []), ign)]
    if ign is None:
        out.append(("NOTE", "territoires.json : couche IGN absente du cache, noms et codes COG non recontrôlés"))
    try:
        attendu = dumps_jeu(construire(nomenclatures.territoires(), None))
        if p.read_text(encoding="utf-8") != attendu:
            out.append(("ECHEC", "territoires.json n'est pas à jour avec pipeline/nomenclatures/territoires.yaml"))
    except ValueError as exc:
        out.append(("ECHEC", f"nomenclature : {exc}"))
    if not any(n == "ECHEC" for n, _ in out):
        out.append(
            (
                "OK",
                f"territoires.json : {len(d['territoires'])} territoires, COG {d['millesime_cog']}, "
                f"{d['nomenclature_nuts']}",
            )
        )
    return out
