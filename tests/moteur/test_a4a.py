"""Le socle de l'ADR 0003-A4a vu de Python : banc mathématique, prix, refus structurés, vue du joueur, prévisions
par membre (parallèle = séquentiel), accès de test au monde caché et clôture.

Le module est construit avec la fonction `acces-test` (`engine/crates/py/pyproject.toml`).
"""

from __future__ import annotations

import importlib
import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from repli_jeu import CONSEILLERS, avec_parametres_jeu

RACINE = Path(__file__).resolve().parents[2]
FIXTURES = RACINE / "engine/tests/fixtures"
BANC_MATH = json.loads((RACINE / "engine/tests/reference/banc_math.json").read_text(encoding="utf-8"))
TAUX_2 = "fiscal.ir.bareme.tranche_2.taux"


def _charger_module():
    try:
        return importlib.import_module("france2027_moteur")
    except ImportError:
        if os.environ.get("F2027_EXIGER_MOTEUR") == "1":
            raise
        pytest.skip("module france2027_moteur non construit", allow_module_level=True)


moteur = _charger_module()


def _donnees(ensemble: bool = False) -> tuple[bytes, bytes, bytes]:
    params = json.loads((FIXTURES / "params.json").read_text(encoding="utf-8"))
    if ensemble:
        params = avec_parametres_jeu(params, CONSEILLERS)
    return (
        (FIXTURES / "menages.json").read_bytes(),
        json.dumps(params).encode(),
        (FIXTURES / "territoires.json").read_bytes(),
    )


def _texte(*changements: tuple[str, float]) -> str:
    return json.dumps({"nature": "TexteOrdinaire", "changements": [{"id": i, "valeur": v} for i, v in changements]})


def _deposer(*changements: tuple[str, float]) -> str:
    return json.dumps({"type": "Deposer", "lot": json.loads(_texte(*changements))})


BASE = json.dumps({"nature": "Base", "changements": []})


def test_banc_math_identique_au_natif():
    banc = json.loads(moteur.banc_math())
    assert len(banc["sorties"]) == BANC_MATH["taille"]
    assert banc["empreinte"] == BANC_MATH["empreinte"]
    for t in BANC_MATH["temoins"]:
        assert banc["sorties"][t["indice"]] == t["valeur"], t["nature"]


def test_prix_et_refus_structures():
    partie = moteur.Partie(*_donnees(), 1)
    affiche = json.loads(partie.prix(_deposer((TAUX_2, 0.12))))
    assert affiche["complet"] is True
    assert json.loads(partie.prix_immediat(_deposer((TAUX_2, 0.12))))["capital_politique"]["rejet_prevu"] is None
    paye = json.loads(partie.appliquer(_deposer((TAUX_2, 0.12))))
    assert paye == affiche
    assert json.loads(partie.journal())[0]["prix"] == affiche

    with pytest.raises(moteur.ErreurMoteur) as e:
        partie.appliquer(_deposer((TAUX_2, 1.5)))
    assert e.value.code == "REFUS"
    assert str(e.value).startswith("REFUS: {")
    refus = e.value.refus
    assert refus["motif"] == "HORS_BORNE"
    assert refus["contrainte"] == "unite.part"
    assert refus["admissible"] == {"min": 0.0, "max": 1.0, "quantum": 0.0001}
    assert len(json.loads(partie.journal())) == 1

    bornes = json.loads(partie.bornes(TAUX_2, _texte()))
    assert (bornes["min"], bornes["max"]) == (0.0, 1.0)
    immediat = json.loads(partie.immediat(_texte((TAUX_2, 0.12))))
    assert immediat["effet_mecanique"]["variation_recettes_euros"] > 0


def test_vue_joueur_et_calendrier():
    partie = moteur.Partie(*_donnees(), 1)
    vue = json.loads(partie.vue_joueur())
    assert vue["date"] == {"annee": 2027, "mois": 6}
    assert vue["terminee"] is False
    for cle in ("legislation", "ressources", "parlement", "etudes", "publications", "conseillers", "agregat_national"):
        assert cle in vue


def test_parallele_egal_sequentiel():
    partie = moteur.Partie(*_donnees(ensemble=True), 4)
    contexte = partie.contexte_prevision()
    lot = _texte((TAUX_2, 0.13))
    for nom, texte in (("base", BASE), ("variante", lot)):
        with ThreadPoolExecutor(max_workers=4) as ex:
            membres = list(ex.map(lambda m, t=texte: moteur.prevoir_membre(contexte, m, t, "Ans3"), range(1, 31)))
        resume = json.loads(moteur.resume_membre(membres[0]))
        assert resume["m"] == 1 and resume["horizon"] == "Ans3"
        integree = partie.integrer_prevision(texte, "Ans3", membres)
        sequentielle = moteur.Partie(*_donnees(ensemble=True), 4)
        if nom == "variante":
            sequentielle.prevoir(BASE, "Ans3")
        assert integree == sequentielle.prevoir(texte, "Ans3")
        assert partie.prevision_en_cache(texte, "Ans3") == integree


def test_acces_test_et_cloture():
    partie = moteur.Partie(*_donnees(), 9)
    monde = json.loads(partie.acces_test_monde_cache())
    assert monde["ids"] == ["test.comportement.elasticite"]
    with pytest.raises(moteur.ErreurMoteur) as e:
        partie.revelation()
    assert e.value.code == "PARTIE_EN_COURS"
    with pytest.raises(moteur.ErreurMoteur) as e:
        partie.terminer()
    assert e.value.refus["motif"] == "HORS_CALENDRIER"
    for _ in range(12):
        partie.avancer_mois()
    partie.terminer()
    assert partie.est_terminee()
    revelation = json.loads(partie.revelation())
    assert revelation["parametres"][0]["z"] == monde["z"][0]
    with pytest.raises(moteur.ErreurMoteur) as e:
        partie.avancer_mois()
    assert e.value.code == "PARTIE_TERMINEE"


def test_cloture_a4b_point_9():
    """A4b, point 9 : `Terminer` exige une file vide ; à l'indice de fin, seul `Terminer` passe."""
    partie = moteur.Partie(*_donnees(), 9)
    for _ in range(12):
        partie.avancer_mois()
    partie.appliquer(_deposer((TAUX_2, 0.12)))
    with pytest.raises(moteur.ErreurMoteur) as e:
        partie.terminer()
    assert e.value.refus["motif"] == "COMMANDES_EN_ATTENTE"
    assert e.value.refus["contrainte"] == "calendrier.terminer"
    assert not partie.est_terminee()
    for _ in range(24):
        partie.avancer_mois()
    for commande in (_deposer((TAUX_2, 0.13)), _deposer((TAUX_2, 0.10))):
        with pytest.raises(moteur.ErreurMoteur) as e:
            partie.appliquer(commande)
        assert (e.value.refus["motif"], e.value.refus["contrainte"]) == ("HORS_CALENDRIER", "calendrier.fin")
    with pytest.raises(moteur.ErreurMoteur) as e:
        partie.avancer_mois()
    assert (e.value.refus["motif"], e.value.refus["contrainte"]) == ("HORS_CALENDRIER", "calendrier.fin")
    partie.terminer()
    assert partie.est_terminee()
