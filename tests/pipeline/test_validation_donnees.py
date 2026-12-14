"""Source dgfip_ir_stats et constructeur validation (validation/donnees/), sans réseau."""

from __future__ import annotations

import json
import shutil

import pytest

from pipeline.build import validation as val
from pipeline.core import nomenclatures, paths
from pipeline.sources import dgfip_ir_stats as st

ENTETE_PAR003 = [
    None,
    "Borne inférieure du dixième de RFR",
    "Borne supérieure du dixième de RFR",
    "Nombre de parts moyen ",
    "RFR moyen par part",
    "Impôt au barème  moyen par part ",
    "Impôt forfaitaire et impositions additionnelles moyens par part ",
    "CEHR moyenne par part ",
    "RICI (hors PFU) moyen par part ",
    "IR net moyen par part ",
    "Taux d'imposition moyen ",
    None,
]


def feuille_regionale(titre="RÉGION ILE-DE-FRANCE", unites="(nombres en milliers - montants en milliers d'euros)"):
    lignes = [
        ["IMPÔT SUR LE REVENU (REVENUS DE L'ANNÉE 2024*) "],
        ["MONTANT MOYEN DE L'IMPÔT** PAR DIXIEMES"],
        [titre],
        [None, None, None, None, None, unites],
        ENTETE_PAR003,
        [None] * 10 + ["Avant RICI ", "Après RICI"],
    ]
    bornes = [None, "1.04", "7.0369999999999999", "11.5", "15.3", "19.0", "22.8", "27.5", "33.9", "45.8", None]
    for k in range(10):
        lignes.append(
            [str(k + 1), bornes[k], bornes[k + 1], "1.5", "10", "0.5", "0", "0", "0.01", "0.4", "n.s***", "0.1"]
        )
    lignes.append(["Moyenne pour l'ensemble", ".", ".", "1.646339260604341", "25.6", "2.6505671840536014"] + ["0"] * 6)
    lignes.append(["Nombre de redevables", "7534.7210000000005", "."])
    lignes.append(["Source : DGFiP"])
    return lignes


def test_par003_regional_pleine_precision():
    idf = st.REGIONAUX[0]
    lignes, eff = st.lire_par003(feuille_regionale(), idf)
    assert [r["dixieme"] for r in lignes[:10]] == list(range(1, 11))
    ens = lignes[-1]
    assert ens["ligne"] == "ensemble" and ens["borne_inferieure_keuros"] is None  # « . » → null, pas zéro
    assert ens["parts_moyen"] == 1.646339260604341
    assert ens["impot_bareme_moyen_par_part_keuros"] == 2.6505671840536014
    assert eff == {
        "zone": "FR1",
        "registre": "dgfip-ir-deciles-rfr-part-ile-de-france",
        "onglet": "2024",
        "libelle": "Nombre de redevables",
        "valeur": 7534.7210000000005,
        "unite": "milliers",
    }
    assert lignes[0]["borne_inferieure_keuros"] is None and lignes[1]["borne_inferieure_keuros"] == 1.04


def test_par003_refuse_unite_ou_titre_inattendus():
    idf = st.REGIONAUX[0]
    with pytest.raises(ValueError, match="milliers d'euros"):
        st.lire_par003(feuille_regionale(unites="(nombres en milliers - montants en euros)"), idf)
    with pytest.raises(ValueError, match="titre"):
        st.lire_par003(feuille_regionale(titre="RÉGION BRETAGNE"), idf)


def test_registre_des_classeurs():
    import yaml

    registre = {e["id"] for e in yaml.safe_load(paths.REGISTRE_SOURCES.read_text(encoding="utf-8"))}
    assert {c.registre for c in st.CLASSEURS} <= registre
    assert [c.zone for c in st.REGIONAUX] == [t["id"] for t in nomenclatures.territoires()["territoires"]]


def test_taux_marginal():
    lignes = [
        [None],
        [None, None, None, None, None, "(nombres en milliers - montants en millions d'euros)"],
        [
            "Quotient familial (2)",
            "Taux marginal",
            "Nombre de foyers",
            "Répartition",
            "Montant total de l'impôt net (3)",
        ],
        ["Inférieur ou égal à  11 497 €", "0", "10", "0.1", "-5"],
        ["Supérieur à 11 497 €", "0.11", "20", "0.2", "5"],
        ["Supérieur à 29 315 €", "0.30000000000000004", "30", "0.3", "6"],
        ["Supérieur à 83 823 €", "0.41", "4", "0.3", "7"],
        ["Supérieur à 180 294 €", "0.45", "1", "0.1", "8"],
        ["TOTAL", None, "65", "1", "21"],
        ["Source : DGFiP"],
    ]
    out = st.lire_taux_marginal(lignes, st.TAUX_MARGINAL)
    assert [r["tranche_marginale"] for r in out] == [1, 2, 3, 4, 5, None]
    assert out[0]["quotient_libelle"] == "Inférieur ou égal à 11 497 €"
    assert out[-1]["niveau"] == "total" and out[-1]["taux_marginal"] is None
    st.controles(
        [], [{"zone": z, "valeur": 1.0} for z in ["FR"] + [c.zone for c in st.REGIONAUX]], out
    )  # somme des tranches = total
    lignes[4][1] = "0.12"
    with pytest.raises(ValueError, match="taux marginaux"):
        st.lire_taux_marginal(lignes, st.TAUX_MARGINAL)


# --- constructeur -----------------------------------------------------------------------------------------


def _tables():
    ircom_tranche = {
        "borne_basse_euros": 0,
        "borne_basse_incluse": True,
        "borne_haute_euros": 10,
        "nb_foyers": 1,
        "rfr_euros": 5,
        "impot_net_euros": 7,
        "nb_foyers_imposes": 1,
        "rfr_foyers_imposes_euros": 5,
        "nb_foyers_salaires": 1,
        "salaires_euros": 2,
        "nb_foyers_pensions": 0,
        "pensions_euros": 0,
        "cellules_secretes": 0,
    }
    regions = []
    for z in ("11", "ET"):
        for rang, niveau in ((0, "tranche"), (1, "sous_total"), (2, "total")):
            regions.append(
                {
                    "zone_ircom": z,
                    "libelle_zone": z,
                    "cog_region": z if z != "ET" else None,
                    "territoire": "FR1" if z == "11" else None,
                    "rang": rang,
                    "tranche_libelle": niveau,
                    "niveau": niveau,
                    **ircom_tranche,
                }
            )
    national = [{"rang": k, "tranche_libelle": str(k), "niveau": "tranche", **ircom_tranche} for k in range(30)]
    par003, eff = [], []
    for c in [st.NATIONAL, *st.REGIONAUX]:
        for k in range(1, 11):
            par003.append(
                {
                    "zone": c.zone,
                    "ligne": str(k),
                    "dixieme": k,
                    "borne_inferieure_keuros": None if k == 1 else float(k),
                    "borne_superieure_keuros": None if k == 10 else float(k + 1),
                    "parts_moyen": 1.5,
                    "impot_bareme_moyen_par_part_keuros": 0.1 * k,
                    "ir_net_moyen_par_part_keuros": 9.0,
                }
            )
        par003.append(
            {
                "zone": c.zone,
                "ligne": "ensemble",
                "dixieme": None,
                "parts_moyen": 1.6,
                "impot_bareme_moyen_par_part_keuros": 1.2,
            }
        )
        eff.append({"zone": c.zone, "valeur": 100.0, "unite": "millions" if c.zone == "FR" else "milliers"})
    taux = [
        {
            "rang": k,
            "tranche_marginale": k + 1,
            "quotient_libelle": "x",
            "niveau": "tranche",
            "taux_marginal": 0.1,
            "nb_foyers_milliers": 1.0,
            "impot_net_millions_euros": 3.0,
        }
        for k in range(5)
    ] + [{"niveau": "total"}]
    tables = {
        "dgfip_ircom/regions": regions,
        "dgfip_ircom/national": national,
        "dgfip_ir_stats/par003": par003,
        "dgfip_ir_stats/par003_effectifs": eff,
        "dgfip_ir_stats/taux_marginal": taux,
    }
    man = {"url": "https://exemple.invalid/f", "sha256": "0" * 64, "bytes": 1}
    manifests = {
        "dgfip_ircom": {"ircom-2025-revenus-2024.zip": man},
        "dgfip_ir_stats": {c.fichier: man for c in st.CLASSEURS},
    }
    metas = {"dgfip_ircom": {"membres_archive_lus": ["x/regional/a.xls", "x/national/national.xls"]}}
    return tables, manifests, metas


def test_construire_filtre_lignes_et_colonnes():
    d = val.construire(*_tables())
    assert list(d) == list(val.FICHIERS)
    reg = d["ircom_regions.json"]
    assert {r["niveau"] for r in reg["lignes"]} == {"tranche", "total"}  # sous-totaux retirés
    assert {r["zone_ircom"] for r in reg["lignes"]} == {"11", "ET"}  # non-résidents gardés
    assert all("impot_net_euros" not in r and "nb_foyers_imposes" not in r for r in reg["lignes"])
    assert reg["provenance"][0]["membres"] == ["regional/a.xls"]
    assert [r["rang"] for r in d["ircom_national.json"]["lignes"]] == list(range(7, 28))
    assert list(d["ircom_national.json"]["lignes"][0]) == list(val.FICHIERS["ircom_national.json"][2])
    cible = d["ir_rec_cible.json"]
    assert [r["territoire"] for r in cible["lignes"]] == [c.zone for c in st.REGIONAUX]
    assert len(cible["provenance"]) == 14 and all(p["onglet"] == "2024" for p in cible["provenance"])
    parts, impot = d["par003_parts_dixiemes.json"], d["par003_impot_dixiemes.json"]
    assert "impot_bareme_moyen_par_part_keuros" not in parts["lignes"][0]  # l'impôt ne va pas avec la marge
    assert "parts_moyen" not in impot["lignes"][0]
    assert [r["dixieme"] for r in parts["lignes"]] == list(range(1, 11))
    assert len(d["taux_marginal_2024.json"]["lignes"]) == 5
    for nom, obj in d.items():
        texte = val.dumps(obj)
        assert json.loads(texte) == obj, nom
        assert val._controle_structure(nom, obj, {}) != []  # registre vide : entrées absentes signalées


def test_construire_refuse_un_fichier_hors_manifeste():
    tables, manifests, metas = _tables()
    manifests["dgfip_ir_stats"].pop(st.NATIONAL.fichier)
    with pytest.raises(ValueError, match="manifeste"):
        val.construire(tables, manifests, metas)


# --- check() sur les fichiers versionnés, sans cache ---------------------------------------------------------


@pytest.fixture
def donnees(tmp_path, monkeypatch, dossiers):
    """Copie de validation/donnees/ dans tmp_path ; cache et intermédiaires vides (comme en CI)."""
    cible = tmp_path / "donnees"
    shutil.copytree(paths.ROOT / "validation" / "donnees", cible)
    monkeypatch.setattr(paths, "VALIDATION_DONNEES", cible)
    return cible


def niveaux(res):
    return [n for n, _ in res]


def test_check_fichiers_versionnes_sans_cache(donnees, dossiers):
    res = val.check(dossiers["jeu"])
    assert "ECHEC" not in niveaux(res), [m for n, m in res if n == "ECHEC"]
    assert any(n == "NOTE" and "fraîcheur" in m for n, m in res)
    assert any(n == "OK" and "97916768935" in m for n, m in res)


def test_fichiers_versionnes_stables():
    """Relire puis réécrire chaque fichier redonne les mêmes octets (sérialisation déterministe)."""
    for nom in val.FICHIERS:
        texte = (paths.ROOT / "validation" / "donnees" / nom).read_text(encoding="utf-8")
        assert val.dumps(json.loads(texte)) == texte, nom


def _modifier(dossier, nom, f):
    p = dossier / nom
    d = json.loads(p.read_text(encoding="utf-8"))
    f(d)
    p.write_text(val.dumps(d), encoding="utf-8")


def test_check_detecte_valeur_cible_alteree(donnees, dossiers):
    _modifier(donnees, "ir_rec_cible.json", lambda d: d["lignes"][0].update(parts_moyen=1.7))
    assert any(n == "ECHEC" and "registre" in m for n, m in val.check(dossiers["jeu"]))


def test_check_detecte_tranche_alteree(donnees, dossiers):
    _modifier(donnees, "ircom_regions.json", lambda d: d["lignes"][0].update(nb_foyers=d["lignes"][0]["nb_foyers"] + 1))
    assert any(n == "ECHEC" and "somme des tranches" in m for n, m in val.check(dossiers["jeu"]))


def test_check_null_n_est_pas_zero(donnees, dossiers):
    _modifier(donnees, "taux_marginal_2024.json", lambda d: d["lignes"][2].update(nb_foyers_milliers=None))
    assert any(n == "ECHEC" and "valeurs absentes" in m for n, m in val.check(dossiers["jeu"]))


def test_check_provenance_incomplete(donnees, dossiers):
    _modifier(donnees, "par003_parts_dixiemes.json", lambda d: d["provenance"][0].pop("sha256"))
    assert any(n == "ECHEC" and "provenance sans sha256" in m for n, m in val.check(dossiers["jeu"]))


def test_check_fichier_absent(donnees, dossiers):
    (donnees / "ircom_national.json").unlink()
    assert any(n == "ECHEC" and "absent" in m for n, m in val.check(dossiers["jeu"]))
