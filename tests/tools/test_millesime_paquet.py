"""Un seul millésime par paquet (ADR 0003, D1 et D8 ; ADR 0005-A1, point 6, test 11 ; DATA_CONTRACTS).

Le moteur refuse un `params.json` dont un paramètre légal porte un millésime différent de celui de `menages.json`
(`engine/crates/api/src/donnees.rs`, `lire_params`). Ce refus n'apparaît qu'une fois le module du moteur construit
et `params.json` reconstruit : ce test le montre dès `make check`, sur les registres eux-mêmes, sans le moteur.

Pour chaque paquet de validation `validation/paquets/<a>/` : `macro.json`, `population_ir.json` et chaque entrée
légale de `params.json` portent le millésime `<a>` ; le calendrier de `params.json` est dérivé de
`trimestre_depart` de `macro.json` (le mois qui suit ce trimestre) ; `usage` vaut `validation`.
"""

import json

import pytest
from registres import RACINE, charger_parametres

PAQUET = RACINE / "data/jeu"
PAQUETS_VALIDATION = sorted(d for d in (RACINE / "validation/paquets").iterdir() if d.is_dir())


def _millesime(fichier: str) -> int:
    return json.loads((PAQUET / fichier).read_text(encoding="utf-8"))["millesime"]


def _lire(chemin):
    return json.loads(chemin.read_text(encoding="utf-8"))


def depart_de(trimestre: dict) -> tuple[int, int]:
    """Mois qui suit le trimestre de départ (2012T4 → janvier 2013)."""
    n = trimestre["annee"] * 4 + trimestre["trimestre"]
    return n // 4, (n % 4) * 3 + 1


def test_macro_json_du_millesime_de_menages_json():
    assert _millesime("macro.json") == _millesime("menages.json")


def test_parametres_legaux_du_millesime_du_paquet():
    attendu = _millesime("menages.json")
    ecarts = [
        f"{chemin.relative_to(RACINE)} : {p['id']} porte le millésime {p['millesime']}"
        for chemin, p in charger_parametres()
        if p.get("nature") == "legal" and p.get("millesime") is not None and p["millesime"] != attendu
    ]
    assert not ecarts, f"millésime du paquet {attendu} ; le moteur refusera params.json :\n" + "\n".join(ecarts)


def test_depart_de():
    assert depart_de({"annee": 2012, "trimestre": 4}) == (2013, 1)
    assert depart_de({"annee": 2020, "trimestre": 4}) == (2021, 1)
    assert depart_de({"annee": 2027, "trimestre": 1}) == (2027, 4)


def test_paquets_2012_et_2020_presents():
    assert {d.name for d in PAQUETS_VALIDATION} >= {"2012", "2020"}


@pytest.mark.parametrize("dossier", PAQUETS_VALIDATION, ids=lambda d: d.name)
def test_paquet_de_validation_d_un_seul_millesime(dossier):
    a = int(dossier.name)
    macro = _lire(dossier / "macro.json")
    assert macro["millesime"] == a
    if (dossier / "population_ir.json").exists():
        assert _lire(dossier / "population_ir.json")["millesime"] == a
    if not (dossier / "params.json").exists():
        return  # dossier params/millesimes/<a> en préparation (contrôlé par tools/registres.py)
    params = _lire(dossier / "params.json")
    assert params.get("usage") == "validation"
    legaux = [e for e in params["parametres"] if e["nature"] == "legal"]
    assert legaux and all(e["millesime"] == a for e in legaux), [e["id"] for e in legaux if e["millesime"] != a]
    par_id = {e["id"]: e for e in params["parametres"]}
    annee, mois = depart_de(macro["trimestre_depart"])
    assert par_id["jeu.calendrier.depart_annee"]["centrale"] == annee
    assert par_id["jeu.calendrier.depart_mois"]["centrale"] == mois


def test_aucun_paquet_du_jeu_ne_porte_usage():
    params = _lire(PAQUET / "params.json")
    assert "usage" not in params
    assert not [e["id"] for e in params["parametres"] if e["fichier"].startswith("millesimes/")]
