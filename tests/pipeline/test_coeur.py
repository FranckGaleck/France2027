"""Cœur du pipeline : cache et manifeste, mode hors ligne, intermédiaires Parquet, absence de réseau."""

import hashlib
import json

import pytest

from pipeline.core import fetch
from pipeline.core.store import Colonne, load_meta, load_table, save_interim


def test_aucune_connexion_possible():
    import socket
    import urllib.request

    with pytest.raises(RuntimeError, match="réseau interdit"):
        socket.create_connection(("example.org", 443))
    with pytest.raises(Exception, match="réseau interdit"):
        urllib.request.urlopen("https://example.org/", timeout=1)


def test_telechargement_hors_cache_n_ouvre_pas_le_reseau(dossiers, monkeypatch):
    # Même sans --offline, un fichier absent du cache déclenche une requête : elle doit échouer ici.
    monkeypatch.setattr(fetch, "OFFLINE", False)
    monkeypatch.setattr(fetch, "RETRIES", 1)
    with pytest.raises(Exception, match="réseau interdit"):
        fetch.download("essai", "https://example.org/a.csv", "a.csv")
    assert not (dossiers["cache"] / "essai" / "a.csv").exists()
    assert not list((dossiers["cache"]).rglob("*.part"))


def test_hors_ligne(dossiers, monkeypatch):
    monkeypatch.setattr(fetch, "OFFLINE", True)
    with pytest.raises(fetch.OfflineError):
        fetch.download("essai", "https://example.org/a.csv", "a.csv")
    # Un fichier en cache est rendu sans requête.
    chemin = dossiers["cache"] / "essai" / "b.csv"
    chemin.parent.mkdir(parents=True)
    chemin.write_text("x;y\n1;2\n", encoding="utf-8")
    assert fetch.download("essai", "https://example.org/b.csv", "b.csv") == chemin


def test_manifeste_record_et_discard(dossiers):
    chemin = dossiers["cache"] / "essai" / "construit.csv"
    chemin.parent.mkdir(parents=True)
    chemin.write_bytes(b"abc")
    fetch.record("essai", "construit.csv", "https://example.org/", note="agrégé")
    m = fetch.read_manifest("essai")["construit.csv"]
    assert m["sha256"] == hashlib.sha256(b"abc").hexdigest()
    assert m["bytes"] == 3 and m["note"] == "agrégé" and m["retrieved"]
    fetch.discard("essai", "construit.csv")
    assert not chemin.exists()
    assert "construit.csv" not in fetch.read_manifest("essai")


COLS = {
    "t": [Colonne("code", "texte", "", "Code", "Code."), Colonne("montant_euros", "euros", "euros", "Montant", "M.")]
}


def test_intermediaire_parquet_aller_retour(dossiers):
    lignes = [{"code": "11", "montant_euros": 12}, {"code": "53", "montant_euros": None}]
    save_interim("essai", {"t": lignes}, COLS, {"millesime": "2024", "fichiers": ["a.zip"]})
    assert load_table("essai", "t") == lignes  # null reste null
    meta = load_meta("essai")
    assert meta["tables"] == {"t": 2} and meta["fichiers"] == ["a.zip"]
    assert meta["colonnes"]["t"][1]["unite"] == "euros"
    import pyarrow.parquet as pq

    champ = pq.read_schema(dossiers["interim"] / "essai" / "t.parquet").field("montant_euros")
    assert champ.metadata[b"libelle_source"].decode() == "Montant"


def test_colonne_non_declaree_refusee(dossiers):
    with pytest.raises(ValueError, match="déclarées"):
        save_interim("essai", {"t": [{"code": "11", "autre": 1}]}, COLS, {})
    with pytest.raises(ValueError):
        Colonne("x", "inconnu", "", "", "")


def test_contrats_documentes():
    """Chaque colonne d'intermédiaire déclarée par une source figure dans docs/DATA_CONTRACTS.md."""
    from pipeline.core import paths
    from pipeline.sources import SOURCES

    doc = (paths.ROOT / "docs" / "DATA_CONTRACTS.md").read_text(encoding="utf-8")
    manquantes = [
        f"{s.id}/{t}.{c.nom}"
        for s in SOURCES
        for t, cols in s.colonnes.items()
        for c in cols
        if f"`{c.nom}`" not in doc
    ]
    assert not manquantes, manquantes
    for s in SOURCES:
        for t in s.colonnes:
            assert f"{s.id}/{t}" in doc, f"table {s.id}/{t} non documentée"


def test_sources_inscrites_au_registre():
    import yaml

    from pipeline.core import paths
    from pipeline.sources import SOURCES

    registre = {e["id"]: e for e in yaml.safe_load(paths.REGISTRE_SOURCES.read_text(encoding="utf-8"))}
    for s in SOURCES:
        e = registre[s.info.registre]
        assert e["licence"] and e["type"] == "donnees"
        assert json.dumps(e)  # entrée sérialisable
