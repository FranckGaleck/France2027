"""Tests du pipeline. L'interdiction du réseau vaut pour tous les tests (fixture autouse `sans_reseau` de
`tests/conftest.py`). Les dossiers du pipeline (cache, intermédiaires, data/jeu) peuvent être redirigés vers
tmp_path par la fixture `dossiers`.
"""

from __future__ import annotations

from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def dossiers(tmp_path, monkeypatch):
    """Redirige data/cache, data/interim et data/jeu vers tmp_path."""
    from pipeline.core import paths

    d = {"cache": tmp_path / "cache", "interim": tmp_path / "interim", "jeu": tmp_path / "jeu"}
    for p in d.values():
        p.mkdir()
    monkeypatch.setattr(paths, "CACHE", d["cache"])
    monkeypatch.setattr(paths, "INTERIM", d["interim"])
    monkeypatch.setattr(paths, "JEU", d["jeu"])
    return d
