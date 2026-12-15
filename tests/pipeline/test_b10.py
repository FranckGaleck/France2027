"""Constructeur `b10` : data/jeu/B10-biais-sommet-ir.json, extrait du diagnostic B10 (fichiers versionnés seulement)."""

from __future__ import annotations

import copy
import json
import shutil

import pytest

from pipeline.build import b10
from pipeline.core import paths
from pipeline.core.store import dumps_jeu


def _doc():
    return json.loads((paths.JEU / b10.NOM).read_text(encoding="utf-8"))


def _echecs(d):
    return [m for n, m in b10.controler(d, b10.NOM) if n == "ECHEC"]


def test_versionne_a_jour_et_coherent():
    res = b10.check(paths.JEU)
    assert not [m for n, m in res if n in ("ECHEC", "ALERTE")], res
    d = _doc()
    origine = json.loads((paths.ROOT / b10.ORIGINE).read_text(encoding="utf-8"))
    assert len(d["affichage"]) == len(origine["affichage"])
    assert d["seuils"] == {"negligeable": [0.95, 1.05], "affiche": [0.80, 1.25]}


@pytest.mark.parametrize(
    "r, classe",
    [
        (1.0, "negligeable"),
        (1.05, "negligeable"),
        (0.9, "affiche"),
        (1.25, "affiche"),
        (0.79, "injouable"),
        (1.3, "injouable"),
    ],
)
def test_classe_attendue(r, classe):
    assert b10.classe_attendue(r) == classe


def test_controles_detectent():
    d = _doc()
    i = next(k for k, a in enumerate(d["affichage"]) if a["classe"] == "negligeable")
    x = copy.deepcopy(d)
    x["affichage"][i]["classe"] = "affiche"
    assert any("classe" in m for m in _echecs(x))
    x = copy.deepcopy(d)
    x["affichage"][i]["rapport"] *= 1.01
    assert any("modèle / publié" in m for m in _echecs(x))
    x = copy.deepcopy(d)
    x["affichage"][i]["texte"] = " "
    assert any("texte vide" in m for m in _echecs(x))
    x = copy.deepcopy(d)
    x["affichage"].append(x["affichage"][i])
    assert any("double" in m for m in _echecs(x))


def test_injouable_par_rdt_permis_seulement_si_echec():
    d = _doc()
    i = next(k for k, a in enumerate(d["affichage"]) if a["id"] == "tranche_2.foyers")
    x = copy.deepcopy(d)
    x["affichage"][i]["classe"] = "injouable"
    assert _echecs(x) == []  # RDT-IR-T2 en échec : la tranche peut être fermée
    x["controles_rendement"]["RDT-IR-T2"]["verdict"] = "succès"
    assert any("classe" in m for m in _echecs(x))


def test_check_perime_et_absent(tmp_path):
    shutil.copy(paths.JEU / b10.NOM, tmp_path / b10.NOM)
    d = _doc()
    d["affichage"][0]["texte"] += " modifié"
    (tmp_path / b10.NOM).write_text(dumps_jeu(d), encoding="utf-8")
    assert any(n == "ECHEC" and "pas à jour" in m for n, m in b10.check(tmp_path))
    (tmp_path / b10.NOM).unlink()
    assert b10.check(tmp_path)[0][0] == "ECHEC"
