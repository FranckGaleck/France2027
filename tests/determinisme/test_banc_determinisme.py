"""Banc de déterminisme multi-hôtes (qa, T16), hôte Python : même résultat que le fichier de référence.

Le fichier `tests/determinisme/banc_j0.json` est rejoué à l'identique par Rust natif, WASM sous Node, Chromium,
Firefox et WebKit ; ce module vérifie en plus la cohérence interne de la section `attendu` avec le protocole (ce
qui, puisque chaque hôte doit retrouver `attendu` au bit près, vaut pour tous les hôtes).
"""

from __future__ import annotations

import importlib
import json
import os

import pytest
from banc_determinisme import RACINE, historique_altere, jouer_banc, lire_banc, lire_donnees


def _charger_module():
    try:
        return importlib.import_module("france2027_moteur")
    except ImportError:
        if os.environ.get("F2027_EXIGER_MOTEUR") == "1":
            raise
        pytest.skip("module france2027_moteur non construit", allow_module_level=True)


moteur = _charger_module()
BANC = lire_banc()
ATTENDU = BANC["attendu"]
REGENERER = "uv run --no-sync python tests/determinisme/banc_determinisme.py --ecrire"


@pytest.fixture(scope="module")
def joue() -> tuple[dict, dict]:
    return jouer_banc(moteur, BANC)


def test_paquet_de_jeu_reel():
    """Le banc porte sur le paquet de jeu complet (5 000 foyers), pas sur les fixtures."""
    assert BANC["donnees"]["menages"] == "data/jeu/menages.json"
    assert ATTENDU["agregat_national_final"]["foyers_synthetiques"] == 5000
    assert len(ATTENDU["agregats_territoires_final"]) == 14


def test_resultat_identique_a_la_reference(joue):
    resultat, _ = joue
    for cle in ATTENDU:
        assert resultat[cle] == ATTENDU[cle], (
            f"{cle} différent de banc_j0.json ; si le changement est voulu : {REGENERER}"
        )
    assert set(resultat) == set(ATTENDU)


def test_reprises_identiques_a_la_partie_jouee(joue):
    """Sauver → charger ou rejouer, à la fin (commande en attente) ou au mois intermédiaire, puis poursuivre."""
    _, reprises = joue
    attendues = ATTENDU["empreintes"] + [ATTENDU["empreinte_suite"]]
    assert set(reprises) == {"charger_fin", "rejouer_fin", "charger_intermediaire", "rejouer_intermediaire"}
    for cas, liste in reprises.items():
        assert liste == attendues, cas


def test_issues_conformes_au_protocole():
    """Chaque action a l'issue écrite dans le protocole ; le journal contient exactement les actions acceptées."""
    actions = BANC["actions"]
    assert ATTENDU["issues"] == [a.get("refus", "OK") for a in actions]
    acceptees = [{"mois": a["mois"], "commande": a["commande"]} for a in actions if "refus" not in a]
    # Journal v2 (ADR 0003-A4a, point 15) : chaque ligne porte en plus le prix payé, comparé entre hôtes avec `attendu`.
    assert [{"mois": ligne["mois"], "commande": ligne["commande"]} for ligne in ATTENDU["journal"]] == acceptees
    assert all(set(ligne) == {"mois", "commande", "prix"} for ligne in ATTENDU["journal"])
    assert ATTENDU["refus_sauvegarde"] == BANC["refus_sauvegarde"]


def test_protocole_exigeant():
    """Le journal mêle hausses et baisses, valeurs canoniques et hors pas, refus et commande en attente finale."""
    actions = BANC["actions"]
    mois_final = BANC["mois_final"]
    assert mois_final == 24
    acceptees = [a for a in actions if "refus" not in a]
    assert all(a["commande"]["id"].startswith("fiscal.ir.") for a in acceptees)
    assert len({a["commande"]["id"] for a in acceptees}) >= 10
    assert any(a["mois"] == mois_final for a in acceptees), "une commande reste en attente à la fin"
    assert any(a["mois"] == BANC["mois_sauvegarde_intermediaire"] for a in acceptees)
    codes = {a["refus"] for a in actions if "refus" in a}
    assert codes == {"VALEUR_HORS_DOMAINE", "PARAMETRE_NON_LEGAL", "PARAMETRE_INCONNU", "COMMANDE_INVALIDE"}
    hors_pas = [a for a in acceptees if isinstance(a["commande"]["valeur"], float) and not _au_pas(a["commande"])]
    assert len(hors_pas) >= 2, "valeurs hors pas dans la tolérance (ramenées à la forme canonique)"


def _au_pas(commande: dict) -> bool:
    valeur = commande["valeur"]
    quantum = 10_000 if commande["id"].endswith("taux") else 4 if ".qf.majoration" in commande["id"] else 1
    return round(valeur * quantum) / quantum == valeur


def test_empreintes_distinctes_et_graine_autre_differente():
    empreintes = ATTENDU["empreintes"]
    autre = ATTENDU["empreintes_graine_autre"]
    assert len(empreintes) == len(autre) == BANC["mois_final"] + 1
    assert len(set(empreintes)) == len(empreintes), "deux mois de même empreinte"
    assert not set(empreintes) & set(autre), "une autre graine doit donner d'autres empreintes à chaque mois"
    assert ATTENDU["graine"] == BANC["graine"] != BANC["graine_autre"]
    assert ATTENDU["empreinte_suite"] not in empreintes


def test_valeur_canonique_meme_empreinte():
    """Une valeur hors pas dans la tolérance donne la même empreinte que sa forme canonique (ADR 0003-A1)."""
    donnees = lire_donnees(BANC["donnees"])
    variantes = {0.43000000000000005: 0.43, 4000.0000000001: 4000.0}
    partie = moteur.Partie(*donnees, BANC["graine"])
    for k in range(BANC["mois_final"]):
        for a in BANC["actions"]:
            if a["mois"] == k and "refus" not in a:
                commande = dict(a["commande"])
                commande["valeur"] = variantes.get(commande["valeur"], commande["valeur"])
                partie.appliquer(json.dumps(commande))
        partie.avancer_mois()
    assert json.loads(partie.empreintes()) == ATTENDU["empreintes"]
    journal = json.loads(partie.journal())
    assert journal != ATTENDU["journal"], "le journal garde la valeur envoyée, seule l'empreinte est canonique"


def test_rejeu_divergent_au_mois_altere():
    donnees = lire_donnees(BANC["donnees"])
    partie = moteur.Partie(*donnees, BANC["graine"])
    for _ in range(BANC["mois_final"]):
        partie.avancer_mois()
    mois = BANC["mois_sauvegarde_intermediaire"]
    alteree = historique_altere(partie.sauver(), mois, BANC["mois_final"])
    with pytest.raises(moteur.ErreurMoteur) as e:
        moteur.Partie.rejouer(alteree, *donnees)
    assert e.value.code == "REJEU_DIVERGENT"
    assert f"au mois {mois} " in str(e.value)


def test_refus_sans_effet_sur_la_partie():
    """Les actions refusées ne changent rien : sans elles, mêmes empreintes et même journal à chaque mois."""
    donnees = lire_donnees(BANC["donnees"])
    partie = moteur.Partie(*donnees, BANC["graine"])
    for k in range(BANC["mois_final"] + 1):
        for a in BANC["actions"]:
            if a["mois"] == k and "refus" not in a:
                partie.appliquer(json.dumps(a["commande"]))
        if k < BANC["mois_final"]:
            partie.avancer_mois()
    assert json.loads(partie.empreintes()) == ATTENDU["empreintes"]
    assert json.loads(partie.journal()) == ATTENDU["journal"]


def test_fichiers_du_protocole_presents():
    for chemins in (BANC["donnees"], BANC["donnees_autre_paquet"]):
        for chemin in chemins.values():
            assert (RACINE / chemin).is_file(), chemin
