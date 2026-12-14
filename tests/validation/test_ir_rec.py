"""Évaluateur IR-REC : références hors ligne, statistiques d'un tirage, chaîne complète sur la graine 1."""

from __future__ import annotations

import importlib
import json
import os
from pathlib import Path

import pytest
import yaml

from validation import ir_rec, runner

RACINE = Path(__file__).resolve().parents[2]
EPISODE = yaml.safe_load((RACINE / "validation/episodes/IR-REC.yaml").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def refs():
    return ir_rec.References.charger(RACINE)


def test_cible_reconstituee_depuis_les_copies_hors_ligne(refs):
    # 97 916 768 935 € (texte gelé de l'épisode) ; fourchette ± 3 % de cette valeur.
    assert refs.cible_totale == pytest.approx(97_916_768_935, abs=1)
    assert len(refs.cible_territoires) == 14
    assert EPISODE["cible"]["basse"] == pytest.approx(0.97 * refs.cible_totale / 1e9, abs=1e-3)
    assert EPISODE["cible"]["haute"] == pytest.approx(1.03 * refs.cible_totale / 1e9, abs=1e-3)


def test_temoins_associes_aux_tranches(refs):
    tranches = [ir_rec.tranche_du_temoin(t["id"], refs) for t in EPISODE["temoins"]]
    assert tranches == [1, 2, 3, 4, 5]
    with pytest.raises(ValueError):
        ir_rec.tranche_du_temoin("foyers_taux_marginal_12", refs)


def test_references_hors_impot(refs):
    assert refs.foyers_residents == 41_337_236
    assert refs.rfr_residents == 1_367_900_281_454
    # Complément de RFR de l'annexe FIS-001-rfr (groupes S1 à E1 × coefficients), national : relevé de la
    # structure a priori et recalcul indépendant depuis decl2042_cases.json.
    assert refs.complement_rfr_releve == 145_701_111_930
    assert refs.complement_rfr_national == pytest.approx(145_701_111_930, abs=1)
    # Résidents : part des non-résidents retirée par nature (rapport de calage : 144,998 Md€).
    assert refs.complement_rfr_residents / 1e9 == pytest.approx(144.998, abs=0.001)
    assert 0 < refs.parts_non_residents["salaires"] < 0.01
    assert len(refs.salaires_territoires) == 14
    assert sum(refs.salaires_territoires.values()) == refs.salaires_residents
    assert refs.rfr_par_part_dixiemes[1] == pytest.approx(310) and refs.rfr_par_part_dixiemes[10] == pytest.approx(
        67_310
    )
    assert refs.sommet["dernier_centieme"] == pytest.approx((89_680, 1.73))
    assert refs.imposes_residents == 19_555_809
    assert [d.dixieme for d in refs.dixiemes] == list(range(1, 11))
    assert refs.dixiemes[0].borne_inferieure_euros is None and refs.dixiemes[-1].borne_superieure_euros is None


def test_statistiques_d_un_tirage_minimal(refs):
    # Trois foyers : quotients 1 000, 20 000 (dixième 7) et 50 000 € (dixième 10).
    sorties = {
        "poids": [2.0, 1.0, 1.0],
        "ir_droits_simples_euros": [0.0, 800.0, 9000.0],
        "revenu_imposable_euros": [1000.0, 19000.0, 90000.0],
        "parts_fiscales": [1.0, 1.0, 2.0],
        "revenu_fiscal_reference_euros": [1000.0, 20000.0, 100000.0],
        "tranche_marginale": [1, 2, 3],
    }
    foyers = {
        "complement_rfr_euros": [0, 1000, 10000],
        "salaires_declarant1_euros": [0, 20000, 60000],
        "salaires_declarant2_euros": [0, 0, 40000],
        "pensions_declarant1_euros": [1000, 0, 0],
        "pensions_declarant2_euros": [0, 0, 0],
        "autres_revenus_nets_euros": [0, 1000, 0],
    }
    s = ir_rec.statistiques_tirage(
        sorties,
        foyers,
        [{"id": "FR1", "ir_droits_simples_total_euros": 9800.0}],
        {"ir_droits_simples_total_euros": 9800.0},
        refs,
    )
    assert s["impot_total_euros"] == s["impot_somme_foyers_euros"] == 9800.0
    assert s["temoins"] == {1: 2.0, 2: 1.0, 3: 1.0, 4: 0.0, 5: 0.0}
    d = {x["dixieme"]: x for x in s["dixiemes"]}
    assert d[1]["effectif_part"] == pytest.approx(0.5)
    assert d[7]["impot_par_part_euros"] == pytest.approx(800.0)
    assert d[10]["parts"] == pytest.approx(2.0) and d[10]["impot_par_part_euros"] == pytest.approx(4500.0)
    assert s["hors_impot"]["complement_rfr_euros"] == pytest.approx(11000.0)
    assert s["hors_impot"]["salaires_euros"] == pytest.approx(120000.0)
    assert s["foyers_droits_simples_positifs"] == pytest.approx(2.0)


def _moteur():
    try:
        return importlib.import_module("france2027_moteur")
    except ImportError:
        if os.environ.get("F2027_EXIGER_MOTEUR") == "1":
            raise
        pytest.skip("module france2027_moteur non construit")


def test_chaine_complete_sur_la_population_versionnee(tmp_path):
    """Graine 1 lue dans data/jeu (sans reconstruire) : grandeur, contrôle de somme, rapport sérialisable."""
    moteur = _moteur()
    from pipeline import population

    construite = population.construire(1, population.Entrees.charger())
    versionne = (RACINE / "data/jeu/menages.json").read_bytes()
    # Salaires exonérés S1, S2, S4, S5 : pas une colonne de FIS-001, fournis par la construction.
    exoneres = construite.salaires_exoneres
    r = ir_rec.evaluer(EPISODE, [1], RACINE, fournisseur=lambda g: (versionne, exoneres), moteur=moteur)
    assert r["graine_versionnee"]["reproduite_par_le_pipeline"] is True
    assert construite.octets() == versionne
    assert r["valeurs"][0] == r["graine_versionnee"]["valeur"]
    assert r["controle_somme_foyers_euros"] < 1.0
    assert r["resume"]["n"] == 1
    # Grandeurs calées : reproduites par la population (marges 1, 2, 4, 5).
    h = {x["grandeur"]: x for x in r["hors_impot"]}
    # La marge 4 porte sur les salaires imposables + S1, S2, S4, S5 (annexe FIS-001-rfr, § 7, règle 2).
    for cle in ("foyers", "rfr_euros", "salaires_ircom_euros", "pensions_euros"):
        assert abs(h[cle]["ecart_mediane"]) < 1e-4, cle
    assert h["salaires_euros"]["mediane"] < h["salaires_ircom_euros"]["mediane"]
    controles = {c["libelle"]: c for c in r["controles_corrections"]}
    assert len(controles) == 2 + 10 + 10 + 2
    c2 = controles["complément de RFR des résidents (Σ poids × complément)"]
    assert c2["mediane_dans_tolerance"] is True and c2["n"] == 1
    salaires = controles["salaires imposables + S1, S2, S4, S5 : écart maximal à IRCOM par territoire (marge 4)"]
    assert abs(salaires["resume"]["mediane"]) < 2.0
    rapport = {
        "nom": "essai",
        "commit": None,
        "arbre_modifie": True,
        "jalon_courant": 0,
        "version_moteur": "essai",
        "graines": [1],
        "conclusion": "essai",
        "episodes": [{**r, "decision": None}],
    }
    texte = runner.markdown(rapport)
    assert "## IR-REC" in texte and "foyers_taux_marginal_45" in texte
    json.dumps(runner._json_propre(rapport), allow_nan=False)
