"""Configuration commune de pytest : outils importables et aucun accès réseau dans les tests.

Toute tentative de connexion (socket.connect, connect_ex, create_connection, getaddrinfo) lève `ReseauInterdit`,
pour tous les tests de `tests/` : un test qui téléchargerait échoue au lieu de passer en silence.
"""

import socket
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))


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
