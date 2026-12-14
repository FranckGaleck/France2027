"""sources.json : l'Almanach, chaque fichier source avec son URL, sa date, son empreinte et sa licence.

Construit à partir des manifestes du cache (data/cache/<source>/manifest.json) et des métadonnées des
intermédiaires (fichiers réellement utilisés, millésime). Seuls les fichiers utilisés sont cités.
Construit en dernier (RUN_LAST).
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

from ..core import fetch, paths
from ..core.store import interim_exists, load_meta, write_jeu

REQUIRES = ["ign_admin_express", "natural_earth", "insee_filosofi", "dgfip_ircom", "dgfip_ir_stats", "dgfip_ir_2042"]
PRODUCES = ["sources.json"]
RUN_LAST = True
FORMAT = "france2027.sources"
TAILLE_MAX = 100_000


def construire(sources: list, manifests: dict[str, dict], metas: dict[str, dict]) -> dict:
    out = []
    for s in sources:
        info = s.info
        meta = metas[info.id]
        man = manifests[info.id]
        fichiers = []
        for f in meta["fichiers"]:
            e = man.get(f)
            if e is None:
                raise ValueError(f"{info.id} : {f} absent du manifeste")
            fichiers.append(
                {
                    "chemin": f,
                    "url": e["url"],
                    "sha256": e["sha256"],
                    "octets": e["bytes"],
                    "recupere_le": e["retrieved"],
                    **({"empreinte_contenu": e["empreinte_contenu"]} if "empreinte_contenu" in e else {}),
                    # Entrée du registre propre au fichier, quand une source réunit plusieurs classeurs.
                    **({"registre": e["registre"]} if "registre" in e else {}),
                }
            )
        out.append(
            {
                "id": info.id,
                "titre": info.titre,
                "editeur": info.editeur,
                "page": info.page,
                "licence": info.licence,
                "mention": info.mention,
                "registre": info.registre,
                "millesime": meta.get("millesime"),
                "description": info.description,
                "utilise_pour": info.utilise_pour,
                "fichiers": fichiers,
            }
        )
    return {"format": FORMAT, "version_format": 1, "sources": out}


def build() -> None:
    from ..sources import SOURCES

    write_jeu(
        "sources.json",
        construire(
            SOURCES, {s.id: fetch.read_manifest(s.id) for s in SOURCES}, {s.id: load_meta(s.id) for s in SOURCES}
        ),
    )


def check(jeu_dir: Path) -> list[tuple[str, str]]:
    from ..sources import SOURCES

    p = jeu_dir / "sources.json"
    if not p.exists():
        return [("ECHEC", "sources.json absent")]
    taille = p.stat().st_size
    d = json.loads(p.read_text(encoding="utf-8"))
    if d.get("format") != FORMAT or d.get("version_format") != 1:
        return [("ECHEC", f"sources.json : format {d.get('format')!r} inattendu")]
    out = []
    registre = {e["id"]: e for e in yaml.safe_load(paths.REGISTRE_SOURCES.read_text(encoding="utf-8")) or []}
    ids = [s["id"] for s in d["sources"]]
    if sorted(ids) != sorted(s.id for s in SOURCES):
        out.append(("ECHEC", f"sources.json : sources {ids} ≠ sources du pipeline {[s.id for s in SOURCES]}"))
    for s in d["sources"]:
        for cle in ("licence", "mention", "millesime", "registre", "page"):
            if not s.get(cle):
                out.append(("ECHEC", f"sources.json : {s['id']} sans {cle}"))
        if s.get("registre") not in registre:
            out.append(
                ("ECHEC", f"sources.json : {s['id']} : entrée {s.get('registre')!r} absente de sources/registre.yaml")
            )
        elif registre[s["registre"]].get("statut") != "verifiee":
            out.append(
                (
                    "NOTE",
                    f"sources.json : {s['id']} : source du registre au statut "
                    f"{registre[s['registre']].get('statut')} (vérification par verificateur-sources)",
                )
            )
        if not s.get("fichiers"):
            out.append(("ECHEC", f"sources.json : {s['id']} sans fichier"))
        man = fetch.read_manifest(s["id"])
        for f in s.get("fichiers", []):
            if "registre" in f and f["registre"] not in registre:
                out.append(
                    ("ECHEC", f"sources.json : {s['id']}/{f['chemin']} : entrée {f['registre']!r} absente du registre")
                )
            if not re.fullmatch(r"[0-9a-f]{64}", f.get("sha256", "")) or not isinstance(f.get("octets"), int):
                out.append(("ECHEC", f"sources.json : {s['id']}/{f.get('chemin')} : empreinte ou taille invalide"))
            if man and man.get(f["chemin"], {}).get("sha256") not in (None, f["sha256"]):
                out.append(
                    (
                        "ECHEC",
                        f"sources.json : {s['id']}/{f['chemin']} : sha256 ≠ manifeste du cache "
                        "(relancer `python -m pipeline build almanach`)",
                    )
                )
        if interim_exists(s["id"]):
            used = load_meta(s["id"]).get("fichiers", [])
            if sorted(used) != sorted(f["chemin"] for f in s.get("fichiers", [])):
                out.append(("ECHEC", f"sources.json : {s['id']} : fichiers ≠ fichiers utilisés par l'intermédiaire"))
    if not any(fetch.read_manifest(s.id) for s in SOURCES):
        out.append(("NOTE", "sources.json : cache absent, empreintes non recontrôlées contre les manifestes"))
    if taille > TAILLE_MAX:
        out.append(("ECHEC", f"sources.json : {taille} octets > budget de {TAILLE_MAX}"))
    if not any(n == "ECHEC" for n, _ in out):
        nf = sum(len(s["fichiers"]) for s in d["sources"])
        out.append(("OK", f"sources.json : {len(d['sources'])} sources, {nf} fichiers, {taille / 1e3:.1f} ko"))
    return out
