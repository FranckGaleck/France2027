"""Sources Filosofi, IGN et Natural Earth, lecteur xlsx et géométrie, sur des données miniatures."""

import io
import json
import random
import zipfile
from pathlib import Path

import pytest

from pipeline.core import geo, xlsx
from pipeline.core.hexgrid import HexGrid
from pipeline.sources import ign_admin_express as ign
from pipeline.sources import insee_filosofi as fi
from pipeline.sources import natural_earth as ne

FIXTURES = Path(__file__).parent / "fixtures"


def test_filosofi_regions():
    rows = json.loads((FIXTURES / "filosofi_reg.json").read_text(encoding="utf-8"))
    lignes, infos = fi.lire_regions(rows)
    assert infos["millesime"] == 2023
    assert infos["champ"].startswith("Champ")
    par_code = {r["cog_region"]: r for r in lignes}
    assert par_code["84"]["territoire"] == "FRK"
    assert par_code["84"]["niveau_vie_median_euros"] == 26920
    # La Réunion ne représente pas seule l'outre-mer agrégé : pas de territoire.
    assert par_code["04"]["territoire"] is None
    metro = par_code[None]
    assert metro["zone"] == "france_metropolitaine" and metro["territoire"] is None
    assert list(lignes[0]) == [c.nom for c in fi.InseeFilosofi.colonnes["regions"]]


def test_filosofi_titre_inattendu():
    rows = json.loads((FIXTURES / "filosofi_reg.json").read_text(encoding="utf-8"))
    rows[0] = ["Autre tableau"]
    with pytest.raises(ValueError):
        fi.lire_regions(rows)


def _xlsx_minimal() -> bytes:
    ns = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    rel = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr(
            "xl/workbook.xml",
            f'<workbook xmlns="{ns}" xmlns:r="{rel}"><sheets>'
            '<sheet name="REG" sheetId="1" r:id="rId1"/></sheets></workbook>',
        )
        z.writestr(
            "xl/_rels/workbook.xml.rels",
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Target="worksheets/sheet1.xml" Type="x"/></Relationships>',
        )
        z.writestr("xl/sharedStrings.xml", f'<sst xmlns="{ns}"><si><t>Bretagne</t></si></sst>')
        z.writestr(
            "xl/worksheets/sheet1.xml",
            f'<worksheet xmlns="{ns}"><sheetData>'
            '<row r="1"><c r="A1" t="inlineStr"><is><t>53</t></is></c><c r="B1" t="s"><v>0</v></c>'
            '<c r="D1"><v>26240</v></c></row></sheetData></worksheet>',
        )
    return buf.getvalue()


def test_lecteur_xlsx():
    rows = list(xlsx.read_rows(io.BytesIO(_xlsx_minimal()), "REG"))
    assert rows == [["53", "Bretagne", None, "26240"]]


def carre(x0, y0, d=1.0):
    return [[x0, y0], [x0 + d, y0], [x0 + d, y0 + d], [x0, y0 + d], [x0, y0]]


def test_ign_regions_et_pagination():
    geojson = {
        "type": "FeatureCollection",
        "numberMatched": 2,
        "numberReturned": 2,
        "features": [
            {
                "type": "Feature",
                "properties": {"code_insee": "53", "nom_officiel": "Bretagne"},
                "geometry": {"type": "MultiPolygon", "coordinates": [[carre(-4, 48)]]},
            },
            {
                "type": "Feature",
                "properties": {"code_insee": "11", "nom_officiel": "Île-de-France"},
                "geometry": {"type": "MultiPolygon", "coordinates": [[carre(2, 48.5)]]},
            },
        ],
    }
    lignes = ign.lire_regions(geojson)
    assert [r["code_insee"] for r in lignes] == ["11", "53"]
    assert json.loads(lignes[1]["geometrie_geojson"])["type"] == "MultiPolygon"
    geojson["numberMatched"] = 3
    with pytest.raises(ValueError, match="paginée"):
        ign.lire_regions(geojson)


def test_natural_earth_code_et_decoupe():
    features = [
        {
            "properties": {"ISO_A2": "-99", "ISO_A2_EH": "FR", "ADM0_A3": "FRA", "NAME_FR": "France"},
            "geometry": {"type": "Polygon", "coordinates": [carre(0, 45, 3)]},
        },
        {
            "properties": {"ISO_A2": "ES", "ISO_A2_EH": "ES", "ADM0_A3": "ESP", "NAME_FR": "Espagne"},
            "geometry": {"type": "Polygon", "coordinates": [carre(-5, 40, 3)]},
        },
        {
            "properties": {"ISO_A2": "AU", "ISO_A2_EH": "AU", "ADM0_A3": "AUS", "NAME_FR": "Australie"},
            "geometry": {"type": "Polygon", "coordinates": [carre(130, -30, 3)]},
        },
        {
            "properties": {"ISO_A2": "SR", "ISO_A2_EH": "SR", "ADM0_A3": "SUR", "NAME_FR": "Suriname"},
            "geometry": {"type": "Polygon", "coordinates": [carre(-56.5, 3, 2)]},
        },
    ]
    lignes = ne.decouper(features)
    cles = {(r["code"], r["fenetre"]) for r in lignes}
    assert ("FR", "europe") in cles and ("ES", "europe") in cles
    assert not any(c == "AU" for c, _ in cles)
    # Le Suriname est découpé à la fenêtre de l'encart de la Guyane.
    (sur,) = [r for r in lignes if r["code"] == "SR"]
    assert sur["fenetre"] == "FRY3"
    assert min(x for ring in json.loads(sur["anneaux_json"]) for x, _ in ring) >= -54.7


def test_bandes_equivalentes_au_lancer_de_rayon():
    rnd = random.Random(7)
    ring = [
        (50 + 40 * (1 + 0.4 * rnd.random()) * c, 50 + 40 * (1 + 0.4 * rnd.random()) * s)
        for c, s in [(geo.math.cos(t / 20 * 6.283), geo.math.sin(t / 20 * 6.283)) for t in range(20)]
    ]
    trou = [(45, 45), (55, 45), (55, 55), (45, 55)]
    forme = geo.Shape([ring, trou], band=7.0)
    for _ in range(2000):
        x, y = rnd.uniform(0, 110), rnd.uniform(0, 110)
        attendu = geo.ring_contains(ring, x, y) != geo.ring_contains(trou, x, y)
        assert forme.contains(x, y) == attendu


def test_simplification_garde_la_forme():
    ring = [(geo.math.cos(t / 400 * 6.283) * 100, geo.math.sin(t / 400 * 6.283) * 100) for t in range(400)]
    s = geo.simplify_ring(ring, 1.0)
    assert 10 < len(s) < 100
    assert abs(geo.ring_area(s) - geo.ring_area(ring)) / geo.ring_area(ring) < 0.02


def test_grille_centre_et_case():
    g = HexGrid(25.0, 40, 30)
    for i in (0, 41, 777, g.size - 1):
        assert g.cell_at(*g.center(*g.col_row(i))) == i
    assert g.cell_at(-100, -100) == -1


def test_projection_et_encart():
    from pipeline.build.carte import projection

    proj = projection()
    x, y = proj(2.5, 46.5)
    lon, lat = proj.inverse(x, y)
    assert abs(lon - 2.5) < 1e-9 and abs(lat - 46.5) < 1e-9
    # Un point de la Réunion va dans son encart.
    x, y = proj(55.5, -21.1)
    ins = proj.frame_of(x, y)
    assert ins is not None and ins.d["cog_region"] == "04"
