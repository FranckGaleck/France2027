"""Tests du contrôle des critères publiés et des paramètres d'équilibrage (tools/check_criteres.py)."""

import shutil
from pathlib import Path

import pytest
import yaml
from check_criteres import (
    CHEMIN_CRITERES,
    CHEMIN_EQUILIBRAGE,
    controler_criteres,
    controler_equilibrage,
    empreinte,
)
from registres import RACINE


@pytest.fixture
def depot(tmp_path: Path) -> Path:
    shutil.copytree(RACINE / "schemas", tmp_path / "schemas")
    for chemin in (CHEMIN_CRITERES, CHEMIN_EQUILIBRAGE):
        (tmp_path / chemin).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(RACINE / chemin, tmp_path / chemin)
    return tmp_path


def lire(racine: Path) -> dict:
    return yaml.safe_load((racine / CHEMIN_CRITERES).read_text(encoding="utf-8"))


def ecrire(racine: Path, donnees: dict, resceller: bool = True) -> None:
    if resceller:
        donnees["historique"][-1]["empreinte"] = empreinte(donnees)
    (racine / CHEMIN_CRITERES).write_text(yaml.safe_dump(donnees, allow_unicode=True), encoding="utf-8")


def test_depot_reel_sans_erreur():
    assert controler_criteres().erreurs == []
    assert controler_equilibrage().erreurs == []


def test_tous_les_criteres_du_design_sont_publies():
    donnees = lire(RACINE)
    ids = {c["id"] for c in donnees["criteres"]}
    assert ids >= {f"P{i}" for i in range(1, 13)} | {f"R{i}" for i in range(1, 8)}
    assert {a["id"] for a in donnees["abus"]} >= {f"A{i}" for i in range(1, 7)}


def test_modification_sans_nouvelle_version_refusee(depot):
    donnees = lire(depot)
    donnees["criteres"][0]["seuils"][0]["valeur"] = 6
    ecrire(depot, donnees, resceller=False)
    assert any("sans nouvelle version" in e for e in controler_criteres(depot).erreurs)


def test_modification_avec_nouvelle_version_acceptee(depot):
    donnees = lire(depot)
    donnees["criteres"][0]["seuils"][0]["valeur"] = 6
    suivante = donnees["version"] + 1
    donnees["criteres"][0]["version"] = suivante
    donnees["version"] = suivante
    donnees["historique"].append(
        {
            "version": suivante,
            "date": donnees["publie_le"],
            "auteur": "test",
            "raison": "raison écrite du changement",
            "empreinte": "",
        }
    )
    ecrire(depot, donnees)
    assert controler_criteres(depot).erreurs == []


def test_nouvelle_version_sans_raison_refusee(depot):
    donnees = lire(depot)
    suivante = donnees["version"] + 1
    donnees["version"] = suivante
    donnees["historique"].append(
        {"version": suivante, "date": donnees["publie_le"], "auteur": "test", "raison": "", "empreinte": ""}
    )
    ecrire(depot, donnees)
    assert not controler_criteres(depot).ok


def test_validation_du_directeur_de_jeu_sans_nouvelle_version(depot):
    donnees = lire(depot)
    donnees["validation"] = {"directeur_jeu": "valide", "date": "2026-12-15"}
    ecrire(depot, donnees, resceller=False)
    assert controler_criteres(depot).erreurs == []


def test_critere_manquant_refuse(depot):
    donnees = lire(depot)
    donnees["criteres"] = [c for c in donnees["criteres"] if c["id"] != "P8"]
    ecrire(depot, donnees)
    assert any("P8" in e and "absent" in e for e in controler_criteres(depot).erreurs)


def test_seuil_non_automatique_hors_questions_refuse(depot):
    donnees = lire(depot)
    r1 = next(c for c in donnees["criteres"] if c["id"] == "R1")
    r1["seuils"][0]["automatique"] = False
    ecrire(depot, donnees)
    assert any("non automatique" in e for e in controler_criteres(depot).erreurs)


def test_evenement_inconnu_refuse(depot):
    donnees = lire(depot)
    p8 = next(c for c in donnees["criteres"] if c["id"] == "P8")
    p8["seuils"][0]["evenements"].append("evenement_inexistant")
    ecrire(depot, donnees)
    assert any("evenement_inexistant" in e for e in controler_criteres(depot).erreurs)


def test_parametre_equilibrage_hors_nature_jeu_refuse(depot):
    chemin = depot / CHEMIN_EQUILIBRAGE
    params = yaml.safe_load(chemin.read_text(encoding="utf-8"))
    params[0]["nature"] = "monde"
    chemin.write_text(yaml.safe_dump(params, allow_unicode=True), encoding="utf-8")
    assert any("nature jeu" in e for e in controler_equilibrage(depot).erreurs)


def test_delais_des_etudes_communs_et_ordonnes():
    params = {p["id"]: p for p in yaml.safe_load((RACINE / CHEMIN_EQUILIBRAGE).read_text(encoding="utf-8"))}
    base = params["jeu.etudes.delai_base_mois"]
    c1 = params["jeu.etudes.delai_c1_mois"]
    for p in (base, c1):
        assert p["distribution"] == "fixe" and p["basse"] == p["centrale"] == p["haute"]
        assert p["statut"] == "hypothese_de_jeu" and p["centrale"] % 3 == 0
    assert c1["centrale"] < base["centrale"]
    # Une étude lancée pendant le tutoriel (mois 1 à 6) rend avant le bilan d'étape (fin du mois 12).
    assert 6 + base["centrale"] <= 12


def test_criteres_prioritaires_en_tete_et_bloquants():
    donnees = lire(RACINE)
    tete = donnees["criteres"][:3]
    assert [c["id"] for c in tete] == ["P0a", "P0b", "P0c"]
    assert all(c.get("prioritaire") for c in tete)
    assert [c["consequence_echec"] for c in tete] == ["bloquant_fin_j1", "bloquant_fin_j1", "correction"]


def test_critere_prioritaire_manquant_refuse(depot):
    donnees = lire(depot)
    donnees["criteres"] = [c for c in donnees["criteres"] if c["id"] != "P0b"]
    ecrire(depot, donnees)
    assert any("P0b" in e and "absent" in e for e in controler_criteres(depot).erreurs)


def test_critere_prioritaire_hors_tete_refuse(depot):
    donnees = lire(depot)
    p0a = donnees["criteres"].pop(0)
    donnees["criteres"].append(p0a)
    ecrire(depot, donnees)
    assert any("ouvrir la liste" in e for e in controler_criteres(depot).erreurs)


def test_critere_prioritaire_rendu_non_bloquant_refuse(depot):
    donnees = lire(depot)
    donnees["criteres"][0]["consequence_echec"] = "correction"
    ecrire(depot, donnees)
    assert any("P0a" in e and "bloquant" in e for e in controler_criteres(depot).erreurs)


def test_autre_critere_marque_prioritaire_refuse(depot):
    donnees = lire(depot)
    next(c for c in donnees["criteres"] if c["id"] == "R1")["prioritaire"] = True
    ecrire(depot, donnees)
    assert any("prioritaires marqués" in e for e in controler_criteres(depot).erreurs)


def test_q_commun_publie_et_borne(depot):
    donnees = lire(RACINE)
    assert 0 < donnees["definitions"]["regle_seuils_objectifs"]["q"] < 1
    donnees = lire(depot)
    donnees["definitions"]["regle_seuils_objectifs"]["q"] = 1.2
    ecrire(depot, donnees)
    assert not controler_criteres(depot).ok


def test_q_propre_a_un_objectif_refuse(depot):
    donnees = lire(depot)
    donnees["definitions"]["objectifs_communs"]["dette"]["q"] = 0.3
    ecrire(depot, donnees)
    assert not controler_criteres(depot).ok


def test_robot_statu_quo_defini(depot):
    donnees = lire(depot)
    del donnees["definitions"]["robot_statu_quo"]["d2"]
    ecrire(depot, donnees)
    assert not controler_criteres(depot).ok
