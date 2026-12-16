"""Sources du cœur macro (insee_bdm, insee_comptes, bce_irs) et constructeur `macro` (ADR 0003, A4b, point 15).

Aucun téléchargement : les lecteurs sont testés sur de petits extraits écrits ici, le check sur les fichiers
versionnés, sans intermédiaires.
"""

from __future__ import annotations

import copy
import json

import pytest

from pipeline.build import macro
from pipeline.core import paths
from pipeline.sources import bce_irs, insee_bdm, insee_comptes

SDMX = """<?xml version="1.0" encoding="UTF-8"?>
<message:StructureSpecificData xmlns:message="http://www.sdmx.org/resources/sdmxml/schemas/v2_1/message"
  xmlns:ns1="urn:sdmx:org.sdmx.infomodel.datastructure.Dataflow=FR1:CNT-2020-CSI(1.0):ObsLevelDim:TIME_PERIOD">
<message:Header><message:ID>X</message:ID><message:Prepared>{prepared}</message:Prepared></message:Header>
<message:DataSet>
<Series IDBANK="011794759" FREQ="T" OPERATION="B9NF" SECT-INST="S13" COMPTE="SO" UNIT_MEASURE="EUROS"
  UNIT_MULT="6" NATURE="VALEUR_ABSOLUE" CORRECTION="CVS-CJO" SERIE_ARRETEE="FALSE" TITLE_FR="Capacité APU">
<Obs TIME_PERIOD="2026-Q2" OBS_VALUE="-40463"/><Obs TIME_PERIOD="2026-Q3" OBS_VALUE="NaN"/>
</Series>
</message:DataSet></message:StructureSpecificData>"""

ERREUR = """<?xml version="1.0" encoding="UTF-8"?>
<mes:Error xmlns:mes="http://www.sdmx.org/resources/sdmxml/schemas/v2_1/message"
  xmlns:com="http://www.sdmx.org/resources/sdmxml/schemas/v2_1/common">
<mes:ErrorMessage code="510"><com:Text>Response too large</com:Text></mes:ErrorMessage></mes:Error>"""


def test_sdmx_lu_avec_null_pour_nan():
    series, obs = insee_bdm.tables_depuis("cnt_secteurs.xml", SDMX.format(prepared="2026-12-14T10:00:00").encode())
    assert len(series) == 1
    s = series[0]
    assert (s["secteur"], s["operation"], s["compte"], s["puissance"], s["arretee"]) == (
        "S13",
        "B9NF",
        "SO",
        "6",
        False,
    )
    assert s["flux"] == "CNT-2020-CSI"
    assert {o["periode"]: o["valeur"] for o in obs} == {"2026-Q2": -40463.0, "2026-Q3": None}


def test_emploi_regional_sans_series_arretees():
    """Les séries départementales « arrêtées » de l'emploi salarié sont écartées dès l'intermédiaire (J1-C1-3c)."""
    serie = SDMX.split("<message:DataSet>")[1].split("</message:DataSet>")[0]
    arretee = serie.replace('IDBANK="011794759"', 'IDBANK="001111111" REF_AREA="D23"')
    arretee = arretee.replace('SERIE_ARRETEE="FALSE"', 'SERIE_ARRETEE="TRUE"')
    contenu = SDMX.replace(serie, serie + arretee).format(prepared="t").encode()
    series, obs = insee_bdm.tables_depuis("emploi_regional.xml", contenu)
    assert [s["idbank"] for s in series] == ["011794759"]
    assert {o["idbank"] for o in obs} == {"011794759"}
    # Ailleurs, une série arrêtée reste dans l'intermédiaire (le constructeur la filtre).
    series, _ = insee_bdm.tables_depuis("cnt_secteurs.xml", contenu)
    assert sorted(s["idbank"] for s in series) == ["001111111", "011794759"]


def test_sdmx_empreinte_independante_de_l_en_tete():
    a = insee_bdm.empreinte_contenu(SDMX.format(prepared="2026-12-14T10:00:00").encode())
    b = insee_bdm.empreinte_contenu(SDMX.format(prepared="2026-12-15T11:00:00").encode())
    c = insee_bdm.empreinte_contenu(SDMX.format(prepared="x").replace("-40463", "-40464").encode())
    assert a == b != c


def test_sdmx_erreur_refusee():
    with pytest.raises(ValueError, match="Response too large"):
        insee_bdm.lire_sdmx(ERREUR.encode())


def test_irs_lu_en_part():
    texte = (
        "KEY,FREQ,REF_AREA,TIME_PERIOD,OBS_VALUE,UNIT\n"
        "IRS.M.FR.L.L40.CI.0000.EUR.N.Z,M,FR,2026-10,4.75,PC\n"
        "IRS.M.FR.L.L40.CI.0000.EUR.N.Z,M,FR,2026-11,,PC\n"
    )
    assert bce_irs.lire_irs(texte, "FR") == [
        {"pays": "FR", "mois": "2026-10", "taux": 0.0475},
        {"pays": "FR", "mois": "2026-11", "taux": None},
    ]
    with pytest.raises(ValueError, match="clé inattendue"):
        bce_irs.lire_irs(texte, "DE")


def test_budget_famille_en_part():
    texte = "NOMENCLATURE2;DECUC;COEFF_BUDG\n045;1;6.0\n045;TOT;\n"
    assert insee_comptes.lire_budget_famille(texte) == [
        {"poste": "045", "decile": "1", "coefficient": 0.06},
        {"poste": "045", "decile": "TOT", "coefficient": None},
    ]
    with pytest.raises(ValueError, match="colonnes"):
        insee_comptes.lire_budget_famille("A;B;C\n")


def test_patrimoine_lignes_f_et_b90():
    secteurs = list(insee_comptes.SECTEURS_PATRIMOINE)
    lignes = [
        ["Tableau 8.200 Année 2025 Milliard d'euros"],
        [],
        ["INSTR_ASSET", "REF_SECTOR", *secteurs],
        ["F", "Actifs financiers", *[str(10 + i) for i in range(len(secteurs))]],
        ["AF2", "Numéraire", *["1"] * len(secteurs)],
        ["F", "Passifs financiers", *[str(5 + i) for i in range(len(secteurs))]],
        ["B90", "Valeur nette", *[""] * len(secteurs)],
    ]
    out = insee_comptes.lire_patrimoine(lignes, 2025)
    s13 = {r["cote"]: r["valeur_milliards"] for r in out if r["secteur"] == "S13"}
    assert s13 == {"actif": 13.0, "passif": 8.0, "solde": None}
    with pytest.raises(ValueError, match="en-tête"):
        insee_comptes.lire_patrimoine(lignes, 2012)


def test_trimestres_et_interpolation():
    assert macro.trimestre_depart(2027, 6) == macro.q_de("2027-Q1")
    assert macro.trimestre_depart(2013, 1) == macro.q_de("2012-Q4")
    assert macro.periode(macro.q_de("2026-Q3")) == "2026-Q3"
    assert macro.trim(macro.q_de("2026-Q3")) == {"annee": 2026, "trimestre": 3}
    annuel = {2025: 90.0, 2026: 100.0, 2027: 110.0}
    # Les moyennes annuelles sont placées au milieu de l'année : le 2e trimestre est entre 2025 et 2026, le 3e
    # entre 2026 et 2027, et l'écart au milieu de l'année est le même (un huitième d'année).
    q2 = macro.interpoler_annuel(annuel, macro.q_de("2026-Q2"))
    q3 = macro.interpoler_annuel(annuel, macro.q_de("2026-Q3"))
    assert 90.0 < q2 < 100.0 < q3 < 110.0
    assert q2 == pytest.approx(90.0**0.125 * 100.0**0.875)
    serie = {n: 1.01**n for n in range(100, 109)}
    prolongee = macro.prolonger(serie, 108, 110)
    assert prolongee[110] == pytest.approx(1.01**110)


# ------------------------------------------------------------------------------- check sur les fichiers versionnés


@pytest.fixture
def sans_intermediaires(tmp_path, monkeypatch):
    monkeypatch.setattr(paths, "INTERIM", tmp_path / "interim")
    monkeypatch.setattr(paths, "CACHE", tmp_path / "cache")


def test_check_versionne_sans_cache(sans_intermediaires):
    res = macro.check(paths.JEU)
    assert not [m for n, m in res if n in ("ECHEC", "ALERTE")], res
    assert any(n == "OK" for n, _ in res)


def _contexte():
    menages = json.loads((paths.JEU / "menages.json").read_text(encoding="utf-8"))
    ordre = next(c["valeurs"] for c in menages["colonnes_foyers"] if c["nom"] == "segment")
    nb_t = len(json.loads((paths.JEU / "territoires.json").read_text(encoding="utf-8"))["territoires"])
    import yaml

    registre = {e["id"] for e in yaml.safe_load(paths.REGISTRE_SOURCES.read_text(encoding="utf-8"))}
    a, m = macro.calendrier()
    doc = json.loads((paths.JEU / "macro.json").read_text(encoding="utf-8"))
    return doc, (menages["millesime"], macro.trimestre_depart(a, m), ordre, nb_t, registre, "macro.json")


def _echecs(doc, args):
    return [m for n, m in macro.controler(doc, *args) if n == "ECHEC"]


def test_controle_detecte_i2():
    doc, args = _contexte()
    assert _echecs(doc, args) == []
    d = copy.deepcopy(doc)
    d["comptes_depart"]["capacites_financement"]["menages"] += 10**9
    assert any("I2" in m for m in _echecs(d, args))


def test_controle_detecte_i4_i5_i6_i7():
    doc, args = _contexte()
    d = copy.deepcopy(doc)
    d["comptes_depart"]["demande"]["exportations"] += 10**9
    assert any("I4" in m for m in _echecs(d, args))
    d = copy.deepcopy(doc)
    d["comptes_depart"]["administrations"]["recettes"]["tva"] += 1
    assert any("I5" in m for m in _echecs(d, args))
    d = copy.deepcopy(doc)
    d["etat_depart"]["dette_apu"] += 1
    assert any("I6" in m for m in _echecs(d, args))
    d = copy.deepcopy(doc)
    d["etat_depart"]["population_active"] -= 10**7
    assert any("I7" in m for m in _echecs(d, args))


def test_controle_detecte_millesime_depart_et_suites():
    doc, args = _contexte()
    millesime, t0, *reste = args
    assert any("millésime" in m for m in _echecs(doc, (millesime + 1, t0, *reste)))
    assert any("trimestre_depart" in m for m in _echecs(doc, (millesime, t0 + 1, *reste)))
    d = copy.deepcopy(doc)
    d["scenario_exogene"] = d["scenario_exogene"][:51]
    assert any("52 trimestres" in m for m in _echecs(d, args))
    d = copy.deepcopy(doc)
    d["historique_initial"][0]["valeurs"][0]["nature"] = "scenario"
    assert any("trimestre observe" in m for m in _echecs(d, args))
    d = copy.deepcopy(doc)
    d["segments"] = d["segments"][::-1]
    assert any("segments" in m for m in _echecs(d, args))
    d = copy.deepcopy(doc)
    d["sources"][0]["id"] = "inconnue"
    assert any("registre" in m for m in _echecs(d, args))


def test_null_reserve_au_sentier_de_reference():
    doc, args = _contexte()
    d = copy.deepcopy(doc)
    d["scenario_exogene"][0]["valeurs"][2]["valeur"] = None
    assert any("incohérentes" in m for m in _echecs(d, args))


def test_check_fichier_absent(tmp_path):
    res = macro.check(tmp_path)
    assert ("ECHEC", "macro.json absent (lancer `python -m pipeline macro`)") in res
