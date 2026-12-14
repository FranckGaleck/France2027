"""data/jeu/params.json versionné doit refléter params/ (sinon `make test` resterait vert à tort)."""

from pipeline.build import params
from pipeline.core import paths


def test_params_json_versionne_a_jour():
    echecs = [m for n, m in params.check(paths.JEU) if n == "ECHEC"]
    assert not echecs, echecs
