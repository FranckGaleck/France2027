"""Copies hors ligne d'IR-2020 (validation/donnees/2020/) et sources de validation, sans réseau ni cache."""

from __future__ import annotations

import io
import json
import shutil
import zipfile

import pytest

from pipeline.build import validation as v24
from pipeline.build import validation_2020 as v20
from pipeline.core import paths
from pipeline.sources import dgfip_dvf as dvf
from pipeline.sources import dgfip_ircom_2020 as i20
from pipeline.sources import dgfip_stat_ir as pub

DOSSIER = paths.ROOT / "validation" / "donnees" / "2020"


@pytest.fixture
def donnees(tmp_path, monkeypatch, dossiers):
    """Copie de validation/donnees/ (2024 et 2020) dans tmp_path ; cache vide, comme en CI."""
    cible = tmp_path / "donnees"
    shutil.copytree(paths.ROOT / "validation" / "donnees", cible)
    monkeypatch.setattr(paths, "VALIDATION_DONNEES", cible)
    return cible / "2020"


def lire(nom: str) -> dict:
    return json.loads((DOSSIER / nom).read_text(encoding="utf-8"))


def echecs(res) -> list[str]:
    return [m for n, m in res if n == "ECHEC"]


def modifier(dossier, nom, f):
    d = json.loads((dossier / nom).read_text(encoding="utf-8"))
    f(d)
    (dossier / nom).write_text(v24.dumps(d), encoding="utf-8")


# --- fichiers versionnés : structure et provenance communes ---------------------------------------------------


def test_check_sans_cache(donnees, dossiers):
    res = v20.check(dossiers["jeu"])
    assert not echecs(res), echecs(res)
    assert ("NOTE", "validation/donnees/2020 : cache absent, fraîcheur non recontrôlée") in res


@pytest.mark.parametrize("nom", list(v20.FICHIERS))
def test_structure_et_provenance(nom):
    d = lire(nom)
    titre, usage, colonnes, _ = v20.FICHIERS[nom]
    assert d["format"] == "france2027.validation." + nom.removesuffix(".json")
    assert (d["episode"], d["titre"], d["usage"]) == ("IR-2020", titre, usage)
    assert list(d["colonnes"]) == list(colonnes)
    assert all(list(r) == list(colonnes) for r in d["lignes"])
    for p in d["provenance"]:
        assert len(p["sha256"]) == 64 and isinstance(p["octets"], int) and p["fichier"]
        if p.get("id") != "ir_rec":
            assert p["registre"] and p["url"].startswith("https://") and p["onglet"]
    assert (DOSSIER / nom).stat().st_size <= v20.TAILLE_MAX
    assert (DOSSIER / nom).read_text(encoding="utf-8") == v24.dumps(d)  # sérialisation stable


def test_memes_noms_et_format_que_2024():
    """ADR 0005, point 3 : un tableau publié dans les deux millésimes garde le nom et les colonnes de 2024."""
    for nom in ("ircom_regions.json", "ircom_national.json", "decl2042_cases.json"):
        d24 = json.loads((paths.ROOT / "validation" / "donnees" / nom).read_text(encoding="utf-8"))
        d20 = lire(nom)
        assert (d20["format"], d20["colonnes"]) == (d24["format"], d24["colonnes"])
    tm24 = json.loads((paths.ROOT / "validation" / "donnees" / "taux_marginal_2024.json").read_text(encoding="utf-8"))
    assert lire("taux_marginal_2020.json")["colonnes"] == tm24["colonnes"]


# --- un test par fichier : contenu et sommes ------------------------------------------------------------------


def test_ircom_regions_2020():
    d = lire("ircom_regions.json")
    zones = {r["zone_ircom"] for r in d["lignes"]}
    assert len(zones) == 15 and len(d["lignes"]) == 135
    et = [r for r in d["lignes"] if r["zone_ircom"] == "ET"]
    assert all(r["territoire"] is None and r["cog_region"] is None for r in et)  # zone ET marquée
    assert {r["territoire"] for r in d["lignes"] if r["zone_ircom"] == "DM"} == {"FRY"}
    tot = [r for r in d["lignes"] if r["niveau"] == "total"]
    residents = [r for r in tot if r["zone_ircom"] != "ET"]
    # Valeurs écrites dans les marges de l'épisode IR-2020.
    assert sum(r["nb_foyers"] for r in residents) == 39_623_359
    assert sum(r["rfr_euros"] for r in residents) == 1_099_515_948_047
    assert sum(r["nb_foyers"] for r in tot) == 39_887_586
    for z in zones:
        lignes = [r for r in d["lignes"] if r["zone_ircom"] == z]
        t = next(r for r in lignes if r["niveau"] == "total")
        for m in ("nb_foyers", "rfr_euros", "salaires_euros", "pensions_euros"):
            assert sum(r[m] for r in lignes if r["niveau"] == "tranche") == t[m]


def test_ircom_national_2020():
    d = lire("ircom_national.json")
    assert [r["rang"] for r in d["lignes"]] == list(range(7, 28))
    par = {r["niveau"]: r for r in d["lignes"] if r["niveau"] != "tranche"}
    assert par["total"]["nb_foyers"] == 39_887_586
    assert (par["dont_non_residents"]["nb_foyers"], par["dont_non_residents"]["rfr_euros"]) == (264_227, 5_252_325_125)
    fines = [r for r in d["lignes"] if r["niveau"] == "tranche"]
    assert len(fines) == 18 and fines[-1]["borne_haute_euros"] is None  # « Plus de 9 000 000 » : ouverte, null
    assert sum(r["nb_foyers"] for r in fines) == par["sous_total"]["nb_foyers"]
    # Épisode : 923 564 foyers au-delà de 100 000 € après retrait des 7 283 foyers de la zone ET.
    assert par["sous_total"]["nb_foyers"] - 7_283 == 923_564


def test_taux_marginal_2020():
    d = lire("taux_marginal_2020.json")
    assert [r["nb_foyers_milliers"] for r in d["lignes"]] == [13111.0, 19753.0, 6361.0, 426.0, 63.0]
    assert [r["tranche_marginale"] for r in d["lignes"]] == [1, 2, 3, 4, 5]
    assert sum(r["nb_foyers_milliers"] for r in d["lignes"]) == 39714.0
    assert d["provenance"][0]["onglet"] == "2020"


def test_decl2042_cases_2020():
    d = lire("decl2042_cases.json")
    assert [(r["groupe"], r["case"]) for r in d["lignes"]] == [(g, c) for g, cs in v24.CASES_2042.items() for c in cs]
    absentes = [r["case"] for r in d["lignes"] if r["montant"] is None]
    assert all(r["nombre"] is None and r["libelle"] is None for r in d["lignes"] if r["case"] in absentes)
    assert set(absentes) >= {"1AD", "1PB"}  # prime de partage de la valeur et pourboires : postérieurs à 2020
    assert all(c in d["extraction"] for c in absentes)
    m = {r["case"]: r["montant"] for r in d["lignes"]}
    # Montants relevés dans la note du registre (dgfip-ir-declarations-2042-nat, export 2020).
    assert (m["2DC"], m["2TR"], m["3VG"], m["3UA"]) == (23_615_952_365, 4_165_397_514, 11_365_987_509, 3_693_487_937)
    assert d["provenance"][0]["filtre"] == "annee = 2020"


def test_deciles_2020():
    d = lire("dgfip_stat07_deciles_2020.json")
    assert [r["rfr_par_part_euros"] for r in d["lignes"]] == [
        1575.1, 6357.7, 9388.4, 11770.2, 14089.4, 16333.1, 19075.1, 22983.1, 30508.0, 16891.0,
    ]  # fmt: skip
    assert d["lignes"][-1]["ligne"] == "moyenne" and d["lignes"][-1]["decile"] is None


def test_ir_2020_cible():
    d = lire("ir_2020_cible.json")
    v = {r["id"]: r["valeur"] for r in d["lignes"]}
    assert v["n53_t2_total_bareme"] == 101_704_203_623 and v["n41_t2_total_bareme"] == 98_843_486_993
    assert v["ircom2021_dresg_impot_net"] == 664_776_466 and v["ircom2025_dinr_impot_net"] == 953_414_438
    assert v["ir_rec_cible"] == 97_916_768_935
    assert d["chainage"] == v20.bloc_chainage()
    calc = v20.recalcul(d["lignes"])
    assert round(calc["cible_md"], 3) == 81.438 and round(calc["niveau_2020_national_md"], 3) == 82.104
    assert {p["id"] for p in d["provenance"]} == {r["source"] for r in d["lignes"]}


# --- le check détecte une copie altérée -----------------------------------------------------------------------


def test_check_detecte_une_somme_fausse(donnees, dossiers):
    modifier(donnees, "ircom_regions.json", lambda d: d["lignes"][0].update(nb_foyers=d["lignes"][0]["nb_foyers"] + 1))
    assert any("somme des tranches nb_foyers" in m for m in echecs(v20.check(dossiers["jeu"])))


def test_check_detecte_une_valeur_du_chainage_modifiee(donnees, dossiers):
    def f(d):
        next(r for r in d["lignes"] if r["id"] == "n53_g1_bareme_2022")["valeur"] = 2.9

    modifier(donnees, "ir_2020_cible.json", f)
    assert any("niveau_2020_national_md" in m for m in echecs(v20.check(dossiers["jeu"])))


def test_check_detecte_un_chainage_modifie(donnees, dossiers):
    modifier(donnees, "ir_2020_cible.json", lambda d: d["chainage"]["fourchette"].update(basse=78.0))
    assert any("bloc chainage" in m for m in echecs(v20.check(dossiers["jeu"])))


def test_check_detecte_un_temoin_hors_fourchette(donnees, dossiers):
    modifier(donnees, "taux_marginal_2020.json", lambda d: d["lignes"][0].update(nb_foyers_milliers=14000.0))
    assert any("foyers_taux_marginal_0" in m for m in echecs(v20.check(dossiers["jeu"])))
    modifier(donnees, "taux_marginal_2020.json", lambda d: d["lignes"][0].update(nb_foyers_milliers=13111.0))
    modifier(donnees, "dgfip_stat07_deciles_2020.json", lambda d: d["lignes"][4].update(rfr_par_part_euros=14089.5))
    assert any("foyers_sous_decile_5" in m for m in echecs(v20.check(dossiers["jeu"])))


def test_check_detecte_une_provenance_incomplete(donnees, dossiers):
    modifier(donnees, "decl2042_cases.json", lambda d: d["provenance"][0].pop("sha256"))
    assert any("provenance sans sha256" in m for m in echecs(v20.check(dossiers["jeu"])))


def test_check_detecte_une_case_partielle(donnees, dossiers):
    modifier(donnees, "decl2042_cases.json", lambda d: d["lignes"][0].update(montant=None))
    assert any("partiellement" in m for m in echecs(v20.check(dossiers["jeu"])))


def test_check_fichier_absent(donnees, dossiers):
    (donnees / "ir_2020_cible.json").unlink()
    assert any("ir_2020_cible.json absent" in m for m in echecs(v20.check(dossiers["jeu"])))


# --- sources : lecture sur des feuilles fictives --------------------------------------------------------------


def test_publications_graphique_et_tableau():
    g1 = [
        [None, "Graphique 1"],
        [None, None, "Impôt total net", "Impôt au barème", "Impôt hors barème"],
        [None, "2024", "8.2", "6.6596197930000045", "2.6"],
        [None, "2025(**)", "0.9", "2.8273802070000045", "-1.8"],
        [None, None],
    ]
    out = pub.lire_graphique1(g1, pub.N53)
    assert [(r["ligne"], r["valeur"]) for r in out] == [("2024", 6.6596197930000045), ("2025(**)", 2.8273802070000045)]
    t2 = [
        [None, "Tableau 2"],
        [None, None, None, "RFR par part fiscale", None, None, "Impôt au barème", None],
        [None, None, None, "Montant\n(en Md€)", "Évolution\n(en %)", None, "Montant\n(en Md€)", "Évolution\n(en %)"],
        [None, "Total", None, "858512695718", "1.19", None, "101704203623", "2.8638705396177633"],
    ]
    m, e = pub.lire_total_tableau2(t2, pub.N53)
    assert (m["valeur"], m["unite"], e["valeur"]) == (101704203623.0, "euros", 2.8638705396177633)
    t2[3][6] = "101.7"  # en Md€ : refusé (l'unité réelle de la cellule est l'euro)
    with pytest.raises(ValueError, match="euros attendus"):
        pub.lire_total_tableau2(t2, pub.N53)


def test_publications_n07():
    feuilles = {
        "Graphique 1": [
            [None, "Année des revenus", "Montant d'émission \nIR (en milliards d'euros)"],
            [None, "2020", "74"],
        ],
        "Tableau 2": [[None, "Décile (*)", "Valeur du décile en 2020 (en €)"]]
        + [[None, str(k), str(1000.0 * k)] for k in range(1, 10)]
        + [[None, "RFR par part moyen", "16891"]],
        "Tableau 3": [
            [None, "Principaux", "Nombre", "Montants accordés (en Md€)"],
            [None, "Crédits et réductions d'impôt : Total (*)", "11.51", "14.55"],
        ],
    }
    out = pub.lire_n07(feuilles)
    assert out[0]["valeur"] == 74.0 and out[-1]["valeur"] == 14.55 and len(out) == 12
    feuilles["Tableau 2"][3][1] = "3 bis"
    with pytest.raises(ValueError, match="tableau 2"):
        pub.lire_n07(feuilles)


def test_publications_valeur_non_significative_reste_nulle():
    assert pub._reel("n.s. ") is None and pub._reel("") is None and pub._reel("0") == 0.0


def test_ircom_2020_controles():
    def ligne(niveau, n, rfr):
        return {"niveau": niveau, "nb_foyers": n, "rfr_euros": rfr}

    national = [
        ligne("tranche", 7, 70),
        ligne("tranche", 3, 30),
        ligne("total", 10, 100),
        ligne("dont_non_residents", 1, 5),
    ]
    regions = []
    for k in range(15):
        z = "ET" if k == 0 else ("DM" if k == 1 else str(k))
        regions.append(
            {
                "zone_ircom": z,
                **ligne("total", 1 if k == 0 else (9 if k == 2 else 0), 5 if k == 0 else (95 if k == 2 else 0)),
            }
        )
    assert i20.controles(national, regions)
    regions[2]["nb_foyers"] = 8
    with pytest.raises(ValueError, match="somme des 15 zones"):
        i20.controles(national, regions)


def test_sources_validation_hors_almanach_et_au_registre():
    import yaml

    from pipeline.sources import BY_ID, SOURCES, SOURCES_VALIDATION

    registre = {e["id"]: e for e in yaml.safe_load(paths.REGISTRE_SOURCES.read_text(encoding="utf-8"))}
    doc = (paths.ROOT / "docs" / "DATA_CONTRACTS.md").read_text(encoding="utf-8")
    assert not {s.id for s in SOURCES} & {s.id for s in SOURCES_VALIDATION}
    for s in SOURCES_VALIDATION:
        assert BY_ID[s.id] is s and s.info.registre in registre
        for t, cols in s.colonnes.items():
            assert f"{s.id}/{t}" in doc
            assert all(f"`{c.nom}`" in doc for c in cols)
    assert {c.registre for c in pub.CLASSEURS} <= set(registre)


# --- DVF : description de l'archive, sans aucune valeur par bien ------------------------------------------------


def _zip_dvf(lignes: list[str]) -> bytes:
    tampon = io.BytesIO()
    with zipfile.ZipFile(tampon, "w") as z:
        z.writestr("ValeursFoncieres-2021-S2.txt", "\n".join(lignes) + "\n")
    return tampon.getvalue()


def test_dvf_description_sans_donnees_par_bien():
    a = dvf.ARCHIVES[0]
    entete = "Identifiant de document|Date mutation|Nature mutation|Valeur fonciere"
    fictives = [entete, "|01/07/2021|Vente|1,00", "|31/12/2021|Vente|2,00", "|15/09/2021|Echange|3,00"]
    d = dvf.decrire(_zip_dvf(fictives), a)
    assert d == {
        "fichier": a.fichier,
        "membre": "ValeursFoncieres-2021-S2.txt",
        "periode": "2021-S2",
        "lignes": 3,
        "date_mutation_min": "2021-07-01",
        "date_mutation_max": "2021-12-31",
        "colonnes": entete,
    }
    assert set(d) == {c.nom for c in dvf.DgfipDvf.colonnes["archives"]}  # aucune colonne de valeur par bien
    with pytest.raises(ValueError, match="hors de la période"):
        dvf.decrire(_zip_dvf([entete, "|30/06/2021|Vente|1,00"]), a)


# --- salaires 2042 contre IRCOM : définition par millésime (note du 2026-12-15 d'IR-2020) -----------------------


def _lignes(*chemin: str) -> list[dict]:
    return json.loads(paths.ROOT.joinpath("validation", "donnees", *chemin).read_text(encoding="utf-8"))["lignes"]


@pytest.mark.parametrize("millesime", [2020, 2024])
def test_salaires_regle_du_millesime_et_pas_celle_de_l_autre(millesime):
    sous = ("2020",) if millesime == 2020 else ()
    decl, ircom = _lignes(*sous, "decl2042_cases.json"), _lignes(*sous, "ircom_regions.json")
    autre = 2024 if millesime == 2020 else 2020
    assert v20.ecart_salaires(decl, ircom, millesime)[2] <= v20.TOLERANCE_SALAIRES
    assert v20.ecart_salaires(decl, ircom, autre)[2] > v20.TOLERANCE_SALAIRES


def test_salaires_2020_sans_heures_supplementaires():
    assert v20.SALAIRES_COMPRIS_IRCOM[2020] == ("S4",)
    assert v20.SALAIRES_COMPRIS_IRCOM[2024] == v24.SALAIRES_EXONERES  # règle de 2024 inchangée


def test_routes_de_controle_tolerance_0_001(donnees, dossiers):
    res = v20.check(dossiers["jeu"])
    assert not [m for n, m in res if n == "ALERTE" and "route_controle" in m]
    assert not [m for n, m in res if n == "ALERTE" and "salaires" in m]

    def f(d):  # route n° 41 décalée de 0,002 Md€ : au-delà de la tolérance
        next(r for r in d["lignes"] if r["id"] == "n41_t2_total_bareme")["valeur"] -= 2_000_000

    modifier(donnees, "ir_2020_cible.json", f)
    assert any("route_controle_n41_md" in m for m in echecs(v20.check(dossiers["jeu"])))
