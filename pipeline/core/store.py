"""Lecture et écriture des intermédiaires (data/interim/, Parquet) et des fichiers du jeu (data/jeu/).

atomic_write_text est porté d'Europe-Civilization (pipeline/core/store.py, MIT, © Andrej Karpathy,
© Mathieu Astruc et contributeurs). Les intermédiaires sont ici des tables Parquet dont chaque
colonne est déclarée (nom, type, unité, libellé de la source, description) par la source qui les
produit : une colonne non déclarée ou manquante fait échouer l'écriture, ce qui garde
docs/DATA_CONTRACTS.md et le code alignés.

Écritures atomiques (fichier temporaire puis os.replace) : une exécution interrompue ne laisse
jamais de fichier tronqué.
"""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from . import paths

TYPES = ("texte", "entier", "euros", "reel", "booleen")


@dataclass(frozen=True)
class Colonne:
    """Une colonne d'intermédiaire. `unite` : 'foyers', 'euros', 'euros par an'… ; `libelle_source` :
    libellé exact de la colonne dans le fichier source (vide si la colonne est calculée)."""

    nom: str
    type: str
    unite: str
    libelle_source: str
    description: str

    def __post_init__(self) -> None:
        if self.type not in TYPES:
            raise ValueError(f"colonne {self.nom} : type {self.type!r} hors de {TYPES}")


def atomic_write_bytes(path: Path, data: bytes) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    try:
        tmp.write_bytes(data)
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def atomic_write_text(path: Path, text: str) -> None:
    """Écrit `text` dans `path` par un fichier temporaire voisin et os.replace."""
    atomic_write_bytes(path, text.encode("utf-8"))


def _arrow_type(t: str):
    import pyarrow as pa

    return {
        "texte": pa.string(),
        "entier": pa.int64(),
        "euros": pa.int64(),
        "reel": pa.float64(),
        "booleen": pa.bool_(),
    }[t]


def table_arrow(lignes: list[dict], colonnes: list[Colonne]):
    """Construit une table pyarrow depuis des lignes (dict) en contrôlant les colonnes déclarées."""
    import pyarrow as pa

    noms = [c.nom for c in colonnes]
    for k, ligne in enumerate(lignes):
        if list(ligne) != noms:
            manquantes = sorted(set(noms) - set(ligne))
            en_trop = sorted(set(ligne) - set(noms))
            raise ValueError(
                f"ligne {k} : colonnes {list(ligne)} ≠ déclarées (manquantes {manquantes}, en trop {en_trop})"
            )
    champs = [
        pa.field(
            c.nom,
            _arrow_type(c.type),
            nullable=True,
            metadata={"unite": c.unite, "libelle_source": c.libelle_source, "description": c.description},
        )
        for c in colonnes
    ]
    schema = pa.schema(champs)
    return pa.Table.from_pylist(lignes, schema=schema)


def interim_dir(source_id: str) -> Path:
    return paths.INTERIM / source_id


def save_interim(
    source_id: str, tables: dict[str, list[dict]], colonnes: dict[str, list[Colonne]], meta: dict[str, Any]
) -> None:
    """Écrit data/interim/<source>/<table>.parquet pour chaque table, et meta.json (millésime,
    fichiers bruts utilisés, notes, nombre de lignes, colonnes déclarées)."""
    import pyarrow.parquet as pq

    if set(tables) != set(colonnes):
        raise ValueError(f"{source_id} : tables {sorted(tables)} ≠ tables déclarées {sorted(colonnes)}")
    dossier = interim_dir(source_id)
    dossier.mkdir(parents=True, exist_ok=True)
    for nom, lignes in tables.items():
        t = table_arrow(lignes, colonnes[nom])
        tmp = dossier / f".{nom}.parquet.{os.getpid()}.tmp"
        pq.write_table(t, tmp, compression="zstd")
        os.replace(tmp, dossier / f"{nom}.parquet")
    for vieux in dossier.glob("*.parquet"):
        if vieux.stem not in tables:
            vieux.unlink()
    payload = {
        "source": source_id,
        "traite_le": datetime.now(UTC).isoformat(timespec="seconds"),
        **meta,
        "tables": {nom: len(lignes) for nom, lignes in tables.items()},
        "colonnes": {nom: [asdict(c) for c in cols] for nom, cols in colonnes.items()},
    }
    atomic_write_text(dossier / "meta.json", json.dumps(payload, indent=1, ensure_ascii=False))


def interim_exists(source_id: str) -> bool:
    return (interim_dir(source_id) / "meta.json").exists()


def load_meta(source_id: str) -> dict:
    p = interim_dir(source_id) / "meta.json"
    if not p.exists():
        raise FileNotFoundError(f"intermédiaire '{source_id}' absent : lancer `python -m pipeline {source_id}`")
    return json.loads(p.read_text(encoding="utf-8"))


def load_table(source_id: str, table: str) -> list[dict]:
    import pyarrow.parquet as pq

    p = interim_dir(source_id) / f"{table}.parquet"
    if not p.exists():
        raise FileNotFoundError(f"intermédiaire '{source_id}/{table}' absent : lancer `python -m pipeline {source_id}`")
    return pq.read_table(p).to_pylist()


def dumps_jeu(data: Any, *, compact: bool = False) -> str:
    """Sérialisation stable des fichiers du jeu : UTF-8, sans NaN, ordre des clés tel que construit."""
    if compact:
        return json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n"
    return json.dumps(data, ensure_ascii=False, allow_nan=False, indent=1) + "\n"


def write_jeu(name: str, data: Any, *, compact: bool = False, dossier: Path | None = None) -> int:
    """Écrit data/jeu/<name> et renvoie sa taille en octets."""
    texte = dumps_jeu(data, compact=compact)
    cible = (dossier or paths.JEU) / name
    atomic_write_text(cible, texte)
    taille = len(texte.encode("utf-8"))
    print(f"    → data/jeu/{name} ({taille / 1e3:.0f} ko)")
    return taille
