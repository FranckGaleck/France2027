"""Un seul millésime par paquet (ADR 0003, D1 et D8 ; DATA_CONTRACTS, params.json et macro.json).

Le moteur refuse un `params.json` dont un paramètre légal porte un millésime différent de celui de `menages.json`
(`engine/crates/api/src/donnees.rs`, `lire_params`). Ce refus n'apparaît qu'une fois le module du moteur construit
et `params.json` reconstruit : ce test le montre dès `make check`, sur les registres eux-mêmes, sans le moteur.
"""

import json

from registres import RACINE, charger_parametres

PAQUET = RACINE / "data/jeu"


def _millesime(fichier: str) -> int:
    return json.loads((PAQUET / fichier).read_text(encoding="utf-8"))["millesime"]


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
