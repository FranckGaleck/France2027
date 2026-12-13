"""Tests du pipeline : jamais de réseau.

Toute tentative de connexion (socket.connect, create_connection, getaddrinfo) lève ReseauInterdit :
un test qui téléchargerait échoue au lieu de passer en silence. Les dossiers du pipeline (cache,
intermédiaires, data/jeu) peuvent être redirigés vers tmp_path par la fixture `dossiers`.
"""

from __future__ import annotations

import socket
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


class ReseauInterdit(RuntimeError):
    pass


def _refus(*args, **kwargs):
    raise ReseauInterdit(f"accès réseau interdit dans les tests : {args[:2]}")


@pytest.fixture(autouse=True)
def sans_reseau(monkeypatch):
    monkeypatch.setattr(socket.socket, "connect", _refus)
    monkeypatch.setattr(socket.socket, "connect_ex", _refus)
    monkeypatch.setattr(socket, "create_connection", _refus)
    monkeypatch.setattr(socket, "getaddrinfo", _refus)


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
