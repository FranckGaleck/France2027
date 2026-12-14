"""Sélection des épisodes, décisions écrites, rapport et code de sortie (évaluateur factice, sans moteur)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml

from validation import runner
from validation.verdict import juger

RACINE = Path(__file__).resolve().parents[2]


def _racine(
    tmp_path: Path,
    episodes: list[dict],
    jalon: int = 0,
    decisions: list[dict] | None = None,
    livraisons: list[str] | None = None,
) -> Path:
    (tmp_path / "validation" / "episodes").mkdir(parents=True)
    for ep in episodes:
        (tmp_path / "validation" / "episodes" / f"{ep['id']}.yaml").write_text(
            yaml.safe_dump(ep, allow_unicode=True), encoding="utf-8"
        )
    (tmp_path / "validation" / "jalon_courant.yaml").write_text(
        yaml.safe_dump({"jalon_courant": jalon, **({"livraisons": livraisons} if livraisons is not None else {})}),
        encoding="utf-8",
    )
    if decisions is not None:
        (tmp_path / "validation" / "decisions.yaml").write_text(
            yaml.safe_dump({"decisions": decisions}, allow_unicode=True), encoding="utf-8"
        )
    return tmp_path


EPISODES = [
    {"id": "A", "usage": "calibrage", "jalon": 0},
    {"id": "B", "usage": "validation", "jalon": 1},
    {"id": "C", "usage": "validation_qualitative", "jalon": 0},
    {"id": "D", "usage": "validation", "jalon": 0},
]


def test_selection_par_usage_et_jalon():
    assert [e["id"] for e in runner.selectionner(EPISODES, 0)] == ["A", "D"]
    assert [e["id"] for e in runner.selectionner(EPISODES, 1)] == ["A", "B", "D"]
    assert [e["id"] for e in runner.selectionner(EPISODES, 0, "B")] == ["B"]
    with pytest.raises(KeyError):
        runner.selectionner(EPISODES, 0, "Z")


def test_selection_du_depot_au_j0():
    episodes = runner.charger_episodes(RACINE)
    ids = [e["id"] for e in runner.selectionner(episodes, runner.jalon_courant(RACINE))]
    assert "IR-REC" in ids
    assert set(ids) <= set(runner.EVALUATEURS), "épisode du jalon courant sans évaluateur"


def test_decision_ecrite_exige_jalon_texte_et_reference():
    d = [
        {"episode": "A", "jalon": 1, "decision": "x", "reference": "adr"},
        {"episode": "A", "jalon": 0, "decision": "", "reference": "adr"},
    ]
    assert runner.decision_pour(d, "A", 0) is None
    d.append({"episode": "A", "jalon": 0, "decision": "échec accepté", "reference": "docs/adr/x.md"})
    assert runner.decision_pour(d, "A", 0)["reference"] == "docs/adr/x.md"


def _evaluateur(valeurs: list[float]):
    def evaluer(ep, graines, racine):
        res = juger(valeurs, 1.0, 2.0)
        return {"id": ep["id"], "usage": ep["usage"], "bloquant": True, "verdict": res.verdict, "motif": "factice"}

    return evaluer


def test_echec_sans_decision_donne_le_code_1(tmp_path):
    racine = _racine(tmp_path, [EPISODES[0]])
    rapport, code = runner.executer(
        racine, graines=[1, 2], sortie=tmp_path / "out", evaluateurs={"A": _evaluateur([5.0, 6.0])}
    )
    assert code == 1
    assert rapport["episodes"][0]["verdict"] == "échec"
    fichiers = sorted(p.suffix for p in (tmp_path / "out").iterdir())
    assert fichiers == [".json", ".md"]
    doc = json.loads(next((tmp_path / "out").glob("*.json")).read_text(encoding="utf-8"))
    assert doc["format"] == "france2027.validation.rapport" and doc["jalon_courant"] == 0


def test_echec_couvert_par_decision_donne_le_code_0(tmp_path):
    racine = _racine(
        tmp_path, [EPISODES[0]], decisions=[{"episode": "A", "jalon": 0, "decision": "ok", "reference": "adr"}]
    )
    rapport, code = runner.executer(racine, graines=[1], evaluateurs={"A": _evaluateur([5.0])})
    assert code == 0
    assert rapport["episodes"][0]["verdict"] == "échec"  # le verdict ne change pas
    assert "couvert" in rapport["conclusion"]


def test_reussite_et_episode_sans_evaluateur(tmp_path):
    racine = _racine(tmp_path, [EPISODES[0], EPISODES[3]])
    rapport, code = runner.executer(racine, graines=[1], evaluateurs={"A": _evaluateur([1.5])})
    verdicts = {r["id"]: r["verdict"] for r in rapport["episodes"]}
    assert verdicts == {"A": "réussi", "D": "non évalué"}
    assert code == 1


def test_rapport_identique_d_une_execution_a_l_autre(tmp_path):
    racine = _racine(tmp_path, [EPISODES[0]])
    ev = {"A": _evaluateur([1.2, 1.4, 1.9])}
    runner.executer(racine, graines=[1, 2, 3], sortie=tmp_path / "o1", evaluateurs=ev)
    runner.executer(racine, graines=[1, 2, 3], sortie=tmp_path / "o2", evaluateurs=ev)
    for p in (tmp_path / "o1").iterdir():
        assert p.read_bytes() == (tmp_path / "o2" / p.name).read_bytes()


def test_nombres_a_la_francaise():
    assert runner.nb(97916768935.38 / 1e9, 3) == "97,917"
    assert runner.nb(41337236) == "41 337 236"
    assert runner.pct(-0.0551) == "-5,5 %"
    assert runner.pct(0.071) == "+7,1 %"
    assert runner.nb(None) == "—"


# --------------------------------------------------- règle « un épisode est bloquant à partir de sa PR » (T0.5)

J1 = [
    {"id": "E", "usage": "validation", "jalon": 1, "bloquant_des": "J1-C5"},
    {"id": "F", "usage": "validation", "jalon": 1, "bloquant_des": "J1-C3"},
    {"id": "G", "usage": "calibrage", "jalon": 0},
]


def test_episode_non_livre_n_est_pas_bloquant(tmp_path):
    racine = _racine(tmp_path, J1, jalon=1, livraisons=["J1-0", "J1-C3"])
    rapport, code = runner.executer(racine, graines=[1], evaluateurs={"F": _evaluateur([1.5]), "G": _evaluateur([1.5])})
    r = {x["id"]: x for x in rapport["episodes"]}
    # E : pas livré, pas d'évaluateur -> rapporté, non bloquant.
    assert r["E"]["verdict"] == "non évalué" and r["E"]["bloquant"] is False
    assert "J1-C5" in r["E"]["motif"]
    # F : livré -> bloquant ; G : sans champ -> bloquant dès son jalon.
    assert r["F"]["bloquant"] is True and r["G"]["bloquant"] is True
    assert code == 0
    assert "non bloquant avant J1-C5" in runner.markdown(rapport)


def test_episode_livre_rouge_bloque(tmp_path):
    racine = _racine(tmp_path, J1[:2], jalon=1, livraisons=["J1-C5"])
    rapport, code = runner.executer(racine, graines=[1], evaluateurs={"E": _evaluateur([5.0]), "F": _evaluateur([5.0])})
    r = {x["id"]: x for x in rapport["episodes"]}
    assert r["E"]["bloquant"] is True and r["F"]["bloquant"] is False  # F évalué, rouge, mais pas encore livré
    assert code == 1 and "E sans décision" in rapport["conclusion"] and "F" not in rapport["conclusion"]


def test_cloture_rend_tout_bloquant(tmp_path):
    racine = _racine(tmp_path, J1[:1], jalon=1, livraisons=[])
    _, code = runner.executer(racine, graines=[1], evaluateurs={})
    assert code == 0
    rapport, code = runner.executer(racine, graines=[1], evaluateurs={}, cloture=True)
    assert code == 1 and rapport["episodes"][0]["bloquant"] is True


def test_episodes_du_depot_sans_champ_restent_bloquants():
    episodes = runner.charger_episodes(RACINE)
    assert all(runner.est_bloquant(e, []) for e in episodes if "bloquant_des" not in e)
