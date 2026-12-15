"""Données de MAC-001, FIN-001 et TRA-001 dans macro.json (J1-C1-3b) : lecteurs des sources eurostat, cor et dgfip_is,
calculs de `macro_donnees` et contrôles du constructeur `macro`.

Aucun téléchargement : lecteurs et calculs testés sur de petits extraits écrits ici, contrôles sur le fichier versionné.
"""

from __future__ import annotations

import copy
import json

import pytest

from pipeline.build import macro
from pipeline.build import macro_donnees as md
from pipeline.core import paths
from pipeline.sources import cor, dgfip_is, eurostat


def _jsonstat(dims: dict[str, list[str]], valeurs: dict[str, float]) -> dict:
    return {
        "class": "dataset",
        "id": list(dims),
        "size": [len(v) for v in dims.values()],
        "dimension": {d: {"category": {"index": {c: i for i, c in enumerate(v)}}} for d, v in dims.items()},
        "value": valeurs,
    }


def test_jsonstat_decode_et_filtre():
    dims = {
        "unit": ["MIO_EUR"],
        "sector": ["S13"],
        "sector2": ["S1_S2", "S2"],
        "na_item": ["GD"],
        "maturity": ["TOTAL"],
        "geo": ["FR"],
        "time": ["2024", "2025"],
    }
    doc = _jsonstat(dims, {"0": 100.0, "1": 110.0, "3": 60.0})  # S2 2024 absent : omis, jamais zéro
    lignes = eurostat.lire_dette(doc)
    assert lignes == [
        {"annee": 2024, "detenteur": "S1_S2", "valeur": 100.0},
        {"annee": 2025, "detenteur": "S1_S2", "valeur": 110.0},
        {"annee": 2025, "detenteur": "S2", "valeur": 60.0},
    ]
    with pytest.raises(ValueError):
        eurostat.cellules({"class": "collection"})


def test_tes_lu_et_filtre():
    dims = {
        "unit": ["MIO_EUR"],
        "stk_flow": ["DOM", "IMP"],
        "prd_use": ["P6"],
        "prd_ava": ["CPA_A01"],
        "geo": ["FR"],
        "time": ["2022"],
    }
    lignes = eurostat.lire_tes(_jsonstat(dims, {"0": 5.0, "1": 2.0}), 2022)
    assert [(x["flux"], x["valeur"]) for x in lignes] == [("DOM", 5.0), ("IMP", 2.0)]
    with pytest.raises(ValueError):
        eurostat.lire_tes(_jsonstat(dims, {"0": 5.0}), 2012)


def test_cor_tab_2_1():
    lignes = [
        ["Tableau 2.1 – Taux de croissance annuel moyen des dépenses, des effectifs de retraités et de la pension"],
        [None, None, "2002-2025", "2025-2030", "2030-2045"],
        [None, "Dépenses de retraite", "0,02", "0,01", "0,01"],
        [None, "Nombre de retraités", "0,015", "0,005", "0,008"],
    ]
    assert cor.lire_tab_2_1(lignes) == [
        {"debut": 2002, "fin": 2025, "croissance_annuelle": 0.015},
        {"debut": 2025, "fin": 2030, "croissance_annuelle": 0.005},
        {"debut": 2030, "fin": 2045, "croissance_annuelle": 0.008},
    ]
    with pytest.raises(ValueError):
        cor.lire_tab_2_1([["Autre tableau"]])


def test_dgfip_is_graphique_2():
    lignes = [
        [None, "Décomposition du bénéfice imposable par taux d'imposition"],
        [None, None, "2022", "2023", "2024"],
        [None, "B.I. à 15%", "28", "29", "30,1"],
        [None, "B.I. à 25%", "240", "250", None],
        [None, "B.I. à 33%1/3", "1", "0", "0"],
        [None, "Déficit", "-90", "-100", "-112"],
    ]
    r = {(x["annee"], x["taux"]): x["milliards"] for x in dgfip_is.lire_graphique_2(lignes)}
    assert r[(2024, "15")] == 30.1 and r[(2024, "25")] is None and r[(2023, "33,33")] == 0.0
    assert r[(2024, "deficit")] == -112.0


def test_contenu_importations_un_produit():
    # x = 100 ; DOM intermédiaire 20, IMP intermédiaire 10 ; exportations : 50 intérieures, 5 importées, 60 au total.
    # y = 50 / (1 − 0,2) = 62,5 ; importations indirectes 0,1 × 62,5 = 6,25 ; μ = (5 + 6,25) / 60.
    c = {
        ("TOTAL", "P1", "CPA_X"): 100.0,
        ("TOTAL", "P1", "TOTAL"): 100.0,
        ("DOM", "CPA_X", "CPA_X"): 20.0,
        ("IMP", "CPA_X", "CPA_X"): 10.0,
        ("DOM", "CPA_X", "P6"): 50.0,
        ("IMP", "CPA_X", "P6"): 5.0,
        ("TOTAL", "P2_ADJ", "P6"): 60.0,
        ("IMP", "CPA_X", "TU"): 15.0,
    }
    tes = [{"annee": 2022, "flux": f, "ligne": li, "colonne": co, "valeur": v} for (f, li, co), v in c.items()]
    r = md.contenus_importations(
        tes, 2022, produits=["CPA_X"], emplois_finals=["P6"], mu={"mu_X": (["P6"], None, "derive", "test")}
    )
    assert r["contenus"]["mu_X"]["valeur"] == pytest.approx((5 + 6.25) / 60, abs=1e-6)
    assert r["controle"]["importations_euros"] == 15 * 10**6


def test_resolution_gauss_pivot():
    x = md._resoudre([[0.0, 2.0], [1.0, 1.0]], [4.0, 3.0])
    assert x == pytest.approx([1.0, 2.0])
    with pytest.raises(ValueError):
        md._resoudre([[1.0, 1.0], [1.0, 1.0]], [1.0, 2.0])


def test_detention_dette_parts_et_non_publie():
    lignes = [
        {"annee": 2025, "detenteur": d, "valeur": v}
        for d, v in {
            "S1_S2": 100.0,
            "S2": 50.0,
            "S121": 20.0,
            "S122_S123": 15.0,
            "S124-S129": 10.0,
            "S11_S14_S15": 5.0,
        }.items()
    ]
    r = md.detention_dette(lignes, 2026)
    assert r["parts"] == {"menages": 0.05, "entreprises": 0.45, "reste_du_monde": 0.5}
    vide = md.detention_dette(lignes, 2012)
    assert vide["nature"] == "non_publie" and set(vide["parts"].values()) == {None}


def test_indice_retraites():
    cor_ = [
        {"debut": 2002, "fin": 2025, "croissance_annuelle": 0.02},
        {"debut": 2025, "fin": 2030, "croissance_annuelle": 0.01},
    ]
    r = md.indice_retraites(cor_, 2026, range(2024, 2029))
    assert r[2026] == (1.0, "projection")
    assert r[2027][0] == pytest.approx(1.01) and r[2024][0] == pytest.approx(1 / 1.01 / 1.02)
    assert r[2024][1] == "estime"


def test_tranches_salaires_bouclent():
    smic = [{"annee": 2023, "indicateur": "SMICNA", "euros": 1000.0}]
    centiles = [{"annee": 2024, "centile": u, "euros_mensuels": (1000 + 20 * u) / 12} for u in range(5, 100)]
    cent = {u: 1000 + 20 * u for u in range(5, 100)}
    q = {k: cent[u] for k, u in md.ANCRES.items()}
    q["MOYENNE"] = 2100.0
    quantiles = [{"annee": 2023, "indicateur": k, "euros": v} for k, v in q.items()]
    t = md.tranches_salaires(centiles, quantiles, smic, 2023)
    tr = t["tranches"]
    assert sum(x["part_emploi"] for x in tr) == pytest.approx(1, abs=1e-5)
    assert sum(x["part_masse_salariale"] for x in tr) == pytest.approx(1, abs=1e-5)
    moy = sum(x["part_emploi"] * x["salaire_moyen_smic"] for x in tr if x["salaire_moyen_smic"] is not None)
    assert moy == pytest.approx(2.1, rel=1e-5)
    assert all(b in [x["borne_basse_smic"] for x in tr] for b in macro.BORNES_TRA_REQUISES)
    assert all(x["part_non_qualifies"] is None for x in tr)


def _contexte(nom="macro.json"):
    import yaml

    menages = json.loads((paths.JEU / "menages.json").read_text(encoding="utf-8"))
    ordre = next(c["valeurs"] for c in menages["colonnes_foyers"] if c["nom"] == "segment")
    nb_t = len(json.loads((paths.JEU / "territoires.json").read_text(encoding="utf-8"))["territoires"])
    registre = {e["id"] for e in yaml.safe_load(paths.REGISTRE_SOURCES.read_text(encoding="utf-8"))}
    a, m = macro.calendrier()
    doc = json.loads((paths.JEU / "macro.json").read_text(encoding="utf-8"))
    return doc, (menages["millesime"], macro.trimestre_depart(a, m), ordre, nb_t, registre, nom)


def _echecs(doc, args):
    return [m for n, m in macro.controler(doc, *args) if n == "ECHEC"]


def test_fichier_versionne_complet():
    doc, args = _contexte()
    assert _echecs(doc, args) == []
    for bloc in ("coefficients", "tranches_salaires", "tableau_entrees_sorties", "finances_publiques"):
        assert bloc in doc
    for champ in ("recettes_observees", "assiettes_legales", "depenses", "depense_chomage", "transferts_internes"):
        assert champ in doc["etat_depart"]
    assert [v["id"] for v in doc["scenario_exogene"][0]["valeurs"]] == macro.EXOGENES


@pytest.mark.parametrize(
    "chemin, valeur, motif",
    [
        (("etat_depart", "recettes_observees", "tva", "valeur"), 1, "4 × total des recettes"),
        (("etat_depart", "recettes_observees", "composante_carbone", "nature"), "derive", "null sans nature"),
        (("etat_depart", "depenses", "pensions", "asso"), 1, "4 × total des dépenses"),
        (("etat_depart", "assiettes_legales", "tva", "taux_normal", "valeur"), 0, "assiette tva"),
        (("coefficients", "parts_detention_dette", "parts", "menages"), 0.5, "détention"),
        (("coefficients", "rho_cal", "valeur"), 0.5, "rho_cal"),
        (("coefficients", "contenus_importations", "mu_C", "valeur"), 1.2, "mu_C"),
        (("tableau_entrees_sorties", "controle", "importations_euros"), 10**11, "importations induites"),
        (("tranches_salaires", "salaire_moyen_smic"), 9.0, "salaire moyen"),
        (("etat_depart", "transferts_internes", "apul", "recus"), 0, "transferts internes"),
    ],
)
def test_controles_c13b_detectent(chemin, valeur, motif):
    doc, args = _contexte()
    d = copy.deepcopy(doc)
    cible = d
    for k in chemin[:-1]:
        cible = cible[k]
    cible[chemin[-1]] = valeur if not isinstance(valeur, int) or valeur == 0 else cible[chemin[-1]] + valeur
    assert any(motif in m for m in _echecs(d, args)), _echecs(d, args)


def test_tranche_requise_absente_detectee():
    doc, args = _contexte()
    d = copy.deepcopy(doc)
    tr = d["tranches_salaires"]["tranches"]
    i = next(k for k, x in enumerate(tr) if x["borne_basse_smic"] == 1.3)
    tr[i - 1]["borne_haute_smic"] = tr[i]["borne_haute_smic"]
    for champ in ("part_emploi", "part_masse_salariale"):
        tr[i - 1][champ] += tr[i][champ]
    del tr[i]
    assert any("bornes" in m for m in _echecs(d, args))


def test_segment_taux_normal_null_motive():
    doc, args = _contexte()
    d = copy.deepcopy(doc)
    del d["segments"][0]["part_consommation_taux_normal_statut"]
    assert any("taux_normal" in m for m in _echecs(d, args))
