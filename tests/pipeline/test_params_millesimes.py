"""Constructeur params_millesimes : paquets de validation par millésime (ADR 0005, points 3 et 6, test 7 ;
amendement A1, points 2 et 5), sur des registres miniatures, sans réseau."""

import json

import pytest
import yaml

from pipeline.build import params, params_millesimes
from pipeline.core import paths

LEGAL = {
    "libelle": "Paramètre légal d'exemple",
    "unite": "part",
    "distribution": "fixe",
    "domaine_validite": "législation du millésime",
    "statut": "a_verifier",
    "nature": "legal",
    "sources": [],
}
MONDE = {
    "id": "macro.exemple.elasticite",
    "libelle": "Élasticité d'exemple",
    "unite": "sans_dimension",
    "centrale": 0.5,
    "basse": 0.2,
    "haute": 0.8,
    "distribution": "triangulaire",
    "domaine_validite": "petites variations",
    "statut": "a_verifier",
    "sources": [],
}


def _jeu(ident: str, valeur: int) -> dict:
    return {
        **MONDE,
        "id": ident,
        "unite": "entier",
        "centrale": valeur,
        "basse": valeur,
        "haute": valeur,
        "distribution": "fixe",
        "nature": "jeu",
    }


def _legal(ident: str, valeur: float, millesime: int, serie: str | None = None) -> dict:
    e = {**LEGAL, "id": ident, "centrale": valeur, "basse": valeur, "haute": valeur, "millesime": millesime}
    if serie:
        e["serie"] = serie
    return e


def _bareme(n: int, millesime: int) -> list[dict]:
    return [
        _legal(f"fiscal.ir.bareme.tranche_{k}.{c}", 0.01 * k, millesime, f"fiscal.ir.bareme.tranche_<k>.{c}")
        for k in range(1, n + 1)
        for c in ("seuil", "taux")
    ]


def ecrire(chemin, donnees):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(yaml.safe_dump(donnees, allow_unicode=True), encoding="utf-8")


@pytest.fixture
def depot(tmp_path, monkeypatch, dossiers):
    monkeypatch.setattr(paths, "PARAMS", tmp_path / "params")
    monkeypatch.setattr(paths, "PAQUETS", tmp_path / "paquets")
    ecrire(tmp_path / "params/registre/a.yaml", [MONDE, _legal("fiscal.csg.taux", 0.092, 2024), *_bareme(5, 2024)])
    ecrire(
        tmp_path / "params/jeu/calendrier.yaml",
        [_jeu("jeu.calendrier.depart_annee", 2027), _jeu("jeu.calendrier.depart_mois", 6), _jeu("jeu.rythme", 3)],
    )
    macro = tmp_path / "paquets/2012/macro.json"
    macro.parent.mkdir(parents=True)
    macro.write_text(json.dumps({"millesime": 2012, "trimestre_depart": {"annee": 2012, "trimestre": 4}}))
    params.build()
    return tmp_path


def test_paquet_a_six_tranches_calendrier_derive(depot, dossiers):
    ecrire(depot / "params/millesimes/2012/a.yaml", [_legal("fiscal.csg.taux", 0.075, 2012), *_bareme(6, 2012)])
    params_millesimes.build()
    p = depot / "paquets/2012/params.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    assert list(d)[:3] == ["format", "version_format", "usage"] and d["usage"] == "validation"
    par_id = {e["id"]: e for e in d["parametres"]}
    assert [e["id"] for e in d["parametres"]] == sorted(par_id)
    assert "fiscal.ir.bareme.tranche_6.taux" in par_id
    assert par_id["fiscal.csg.taux"]["centrale"] == 0.075
    assert par_id["fiscal.csg.taux"]["fichier"] == "millesimes/2012/a.yaml"
    assert all(e["millesime"] == 2012 for e in d["parametres"] if e["nature"] == "legal")
    # Calendrier dérivé de 2012T4 : janvier 2013 ; les autres entrées non légales sont celles du jeu.
    assert (par_id["jeu.calendrier.depart_annee"]["centrale"], par_id["jeu.calendrier.depart_mois"]["centrale"]) == (
        2013,
        1,
    )
    jeu = {e["id"]: e for e in json.loads((dossiers["jeu"] / "params.json").read_text())["parametres"]}
    assert par_id["jeu.rythme"] == jeu["jeu.rythme"] and par_id[MONDE["id"]] == jeu[MONDE["id"]]
    assert [n for n, _ in params_millesimes.check(dossiers["jeu"])] == ["OK"]
    # Un registre modifié rend le paquet périmé ; une entrée non légale retouchée à la main est refusée.
    p.write_text(p.read_text(encoding="utf-8").replace('"centrale": 3,', '"centrale": 4,'), encoding="utf-8")
    messages = [m for n, m in params_millesimes.check(dossiers["jeu"]) if n == "ECHEC"]
    assert any("pas à jour" in m for m in messages) and any("jeu.rythme" in m for m in messages), messages


def test_dossier_incomplet_en_preparation(depot, dossiers):
    ecrire(depot / "params/millesimes/2012/a.yaml", _bareme(6, 2012))
    params_millesimes.build()
    assert not (depot / "paquets/2012/params.json").exists()
    assert [n for n, _ in params_millesimes.check(dossiers["jeu"])] == ["NOTE", "OK"]
    with pytest.raises(ValueError, match="incomplet"):
        params_millesimes.construire(depot / "params/millesimes/2012")
    (depot / "paquets/2012/params.json").write_text("{}", encoding="utf-8")
    assert any(n == "ECHEC" for n, _ in params_millesimes.check(dossiers["jeu"]))


@pytest.mark.parametrize(
    "entree, motif",
    [
        (_legal("fiscal.csg.taux", 0.075, 2020), "millesime 2012"),
        ({**MONDE, "millesime": 2012}, "nature legal"),
        (_legal("fiscal.ir.bareme.tranche_1.taux", 0.1, 2012, "fiscal.ir.bareme.palier_<k>.taux"), "modèle"),
    ],
)
def test_dossier_refuse(depot, entree, motif):
    ecrire(depot / "params/millesimes/2012/a.yaml", [entree])
    with pytest.raises(ValueError, match=motif):
        params_millesimes.construire(depot / "params/millesimes/2012")


def test_depart_de():
    assert params_millesimes.depart_de({"annee": 2012, "trimestre": 4}) == (2013, 1)
    assert params_millesimes.depart_de({"annee": 2020, "trimestre": 2}) == (2020, 7)


def test_paquet_du_jeu_sans_usage_ni_millesimes(depot, dossiers):
    p = dossiers["jeu"] / "params.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    p.write_text(json.dumps({**d, "usage": "validation"}), encoding="utf-8")
    assert any("usage" in m for n, m in params.check(dossiers["jeu"]) if n == "ECHEC")
    d["parametres"][0]["fichier"] = "millesimes/2012/a.yaml"
    p.write_text(json.dumps(d), encoding="utf-8")
    assert any("params/millesimes" in m for n, m in params.check(dossiers["jeu"]) if n == "ECHEC")
