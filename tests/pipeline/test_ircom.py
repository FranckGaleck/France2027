"""Analyse des tableaux IRCOM sur des fixtures miniatures (lignes telles que les rend xlrd ou core.xlsx)."""

import json
from pathlib import Path

import pytest

from pipeline.sources import dgfip_ircom as ir

FIXTURES = Path(__file__).parent / "fixtures"


def charger(nom):
    return json.loads((FIXTURES / nom).read_text(encoding="utf-8"))


@pytest.mark.parametrize(
    ("libelle", "attendu"),
    [
        ("0 à 10 000", ("tranche", 0, True, 10000)),
        ("10 001 à 12 000", ("tranche", 10001, True, 12000)),
        ("1 000 001 à 2 000 000", ("tranche", 1000001, True, 2000000)),
        ("+ de 100 000", ("tranche", 100000, False, None)),
        ("Plus de 9 000 000", ("tranche", 9000000, False, None)),
        ("Plus de 100 000 dont:", ("sous_total", 100000, False, None)),
        ("Total", ("total", None, None, None)),
        ("Dont non-résidents (DINR)", ("dont_non_residents", None, None, None)),
        ("10 001 à 12\xa0000", ("tranche", 10001, True, 12000)),
    ],
)
def test_analyser_tranche(libelle, attendu):
    assert ir.analyser_tranche(libelle) == attendu


def test_libelle_inconnu_refuse():
    with pytest.raises(ValueError):
        ir.analyser_tranche("environ 10 000")


def test_bloc_national():
    lignes = ir.lire_bloc(charger("ircom_national.json"))
    assert [r["niveau"] for r in lignes] == [
        "tranche",
        "tranche",
        "sous_total",
        "tranche",
        "tranche",
        "total",
        "dont_non_residents",
    ]
    premiere = lignes[0]
    # Montants en milliers d'euros dans le fichier → euros entiers.
    assert premiere["rfr_euros"] == 500_500
    assert premiere["impot_net_euros"] == -1_250
    assert premiere["nb_foyers"] == 100
    # Secret statistique : null, jamais zéro, et compté.
    haut = lignes[4]
    assert haut["nb_foyers_imposes"] is None and haut["rfr_foyers_imposes_euros"] is None
    assert haut["cellules_secretes"] == 2
    # Les lignes « tranche » forment une partition du total.
    total = lignes[5]
    assert sum(r["nb_foyers"] for r in lignes if r["niveau"] == "tranche") == total["nb_foyers"]
    assert list(lignes[0]) == [c.nom for c in ir.COLS_TRANCHE]


def test_unite_absente_refusee():
    rows = [r for r in charger("ircom_national.json") if "milliers" not in " ".join(map(str, r))]
    with pytest.raises(ValueError, match="milliers"):
        ir.lire_bloc(rows)


def test_dep_cog():
    assert ir.dep_cog("290") == "29"
    assert ir.dep_cog("131") == "13"
    assert ir.dep_cog("2A0") == "2A"
    assert ir.dep_cog("754") == "75"
    assert ir.dep_cog("971") == "971"
    assert ir.dep_cog("B31") is None


def test_communes_et_agregation():
    communes = ir.lire_communes(iter(charger("ircom_communes.json")))
    assert len(communes) == 8
    alpha = communes[0]
    assert alpha["rfr_euros"] == 22_419_175  # 22419.174999999999 k€
    assert alpha["dep_cog"] == "01"
    dep_region = {"01": "84", "13": "93", "971": "01"}
    deps, regs = ir.agreger_communes(communes, dep_region)
    par_dep = {d["dep_cog"]: d for d in deps}
    # Communes « Total » seulement ; 131 et 132 forment le département 13 ; B31 est écarté.
    assert set(par_dep) == {"01", "13", "971"}
    assert par_dep["01"]["nb_communes"] == 2
    assert par_dep["01"]["nb_foyers"] == 480 + 1882
    assert par_dep["13"]["nb_foyers"] == 1500
    assert par_dep["13"]["nb_foyers_salaires"] == 200  # somme des cellules publiées…
    assert par_dep["13"]["nb_foyers_salaires_cellules_secretes"] == 1  # … et le secret est compté
    par_reg = {r["cog_region"]: r for r in regs}
    assert par_reg["01"]["territoire"] == "FRY"
    assert par_reg["93"]["territoire"] == "FRL"
    assert par_reg["93"]["nb_foyers_salaires_cellules_secretes"] == 1
    assert list(deps[0]) == [c.nom for c in ir.DgfipIrcom.colonnes["departements_depuis_communes"]]
    assert list(regs[0]) == [c.nom for c in ir.DgfipIrcom.colonnes["regions_depuis_communes"]]


def test_departement_inconnu_refuse():
    communes = ir.lire_communes(iter(charger("ircom_communes.json")))
    with pytest.raises(ValueError, match="absents de la table officielle"):
        ir.agreger_communes(communes, {"01": "84"})


def test_controles_coherence_detecte_un_ecart():
    national = ir.lire_bloc(charger("ircom_national.json"))
    regions = [{"zone_ircom": "84", **r} for r in national if r["niveau"] in ("tranche", "total")]
    notes = ir.controles_coherence(national, regions, [], [])
    assert any("somme des tranches = total" in n for n in notes)
    faux = [dict(r) for r in regions]
    faux[-1]["nb_foyers"] += 1
    with pytest.raises(ValueError):
        ir.controles_coherence(national, faux, [], [])
