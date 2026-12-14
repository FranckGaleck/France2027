"""L'interdiction du réseau de `tests/conftest.py` vaut hors de `tests/pipeline` : toute connexion échoue."""

import socket
import urllib.request

import pytest


@pytest.mark.parametrize(
    "appel",
    [
        lambda: socket.create_connection(("example.org", 443), timeout=1),
        lambda: socket.getaddrinfo("example.org", 443),
        lambda: socket.socket().connect(("192.0.2.1", 80)),
        lambda: socket.socket().connect_ex(("192.0.2.1", 80)),
        lambda: urllib.request.urlopen("https://example.org/", timeout=1),
    ],
    ids=["create_connection", "getaddrinfo", "connect", "connect_ex", "urlopen"],
)
def test_aucune_connexion_hors_pipeline(appel):
    with pytest.raises(Exception, match="accès réseau interdit dans les tests"):
        appel()
