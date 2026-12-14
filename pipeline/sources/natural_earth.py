"""Natural Earth 1:10m, pays (admin 0) : terres et frontières des pays voisins.

Porté d'Europe-Civilization (pipeline/sources/natural_earth.py, MIT, © Andrej Karpathy, © Mathieu
Astruc et contributeurs) : même dépôt et même étiquette de version, ce qui fige le contenu et le
sha256 sous la même adresse. Seule la couche de base des pays est prise (licence : domaine public ;
les couches de tiers de Natural Earth sont exclues, voir docs/licenses.md). Le trait de côte des
voisins est le bord de ces polygones : la couche de lignes de côte n'apporterait rien à une carte
à cases.

Les polygones sont découpés à la fenêtre lon/lat de la carte (core/emprise.py) et à celles des
encarts de l'outre-mer, pour garder un intermédiaire léger.
"""

from __future__ import annotations

import json

from ..core.emprise import ENCARTS, FENETRE_SOURCES_LONLAT
from ..core.geo import bbox_intersects, clip_ring_to_window, geojson_rings
from ..core.source import Resultat, Source, SourceInfo
from ..core.store import Colonne

TAG = "v5.1.2"
URL = f"https://raw.githubusercontent.com/nvkelso/natural-earth-vector/{TAG}/geojson/ne_10m_admin_0_countries.geojson"
FICHIER = f"{TAG}/ne_10m_admin_0_countries.geojson"


def code_pays(p: dict) -> str:
    """Code ISO 3166 alpha-2 ; ISO_A2_EH comble les -99 d'ISO_A2 (France, Norvège)."""
    for k in ("ISO_A2_EH", "ISO_A2"):
        v = p.get(k)
        if v and v != "-99":
            return v
    return p.get("ADM0_A3") or "??"


def decouper(features: list[dict]) -> list[dict]:
    """Une ligne par (pays, fenêtre) : anneaux découpés à la fenêtre principale ou à un encart."""
    fenetres = [("europe", FENETRE_SOURCES_LONLAT)]
    fenetres += [(e["id"], (e["lon"][0], e["lat"][0], e["lon"][1], e["lat"][1])) for e in ENCARTS]
    lignes = []
    for f in features:
        p = f["properties"]
        code = code_pays(p)
        anneaux = geojson_rings(f["geometry"])
        for nom_fenetre, box in fenetres:
            if nom_fenetre != "europe" and code == "FR":
                continue  # l'outre-mer vient d'IGN
            coupes = [
                c for c in (clip_ring_to_window(r, *box) for r in anneaux if bbox_intersects(r, box)) if len(c) >= 3
            ]
            if coupes:
                lignes.append(
                    {
                        "code": code,
                        "code_a3": p.get("ADM0_A3"),
                        "nom": p.get("NAME_FR") or p.get("ADMIN"),
                        "fenetre": nom_fenetre,
                        "anneaux_json": json.dumps(
                            [[[round(x, 5), round(y, 5)] for x, y in r] for r in coupes], separators=(",", ":")
                        ),
                    }
                )
    lignes.sort(key=lambda r: (r["fenetre"], r["code"], r["code_a3"] or ""))
    return lignes


class NaturalEarth(Source):
    info = SourceInfo(
        id="natural_earth",
        titre="Natural Earth 1:10m, Admin 0 – Countries",
        editeur="Natural Earth",
        page="https://www.naturalearthdata.com/downloads/10m-cultural-vectors/10m-admin-0-countries/",
        licence="Domaine public",
        mention="Made with Natural Earth (mention facultative)",
        registre="natural-earth-admin0-10m-v5-1-2",
        description=f"Polygones des pays à l'échelle 1:10m, fichier figé à l'étiquette {TAG} du dépôt "
        "natural-earth-vector ; seule la couche de base des pays est utilisée.",
        utilise_pour=[
            "Terre et mer hors de France sur la carte",
            "Pays de chaque case voisine",
            "Pays voisins de la Guyane dans son encart",
        ],
    )
    colonnes = {
        "pays": [
            Colonne("code", "texte", "", "ISO_A2_EH", "Code ISO 3166 alpha-2 du pays (FR, ES, DE…)."),
            Colonne("code_a3", "texte", "", "ADM0_A3", "Code à trois lettres de Natural Earth."),
            Colonne("nom", "texte", "", "NAME_FR", "Nom français du pays."),
            Colonne("fenetre", "texte", "", "", "« europe » (fenêtre principale) ou identifiant d'encart (FRY1…)."),
            Colonne(
                "anneaux_json",
                "texte",
                "degrés WGS 84",
                "(géométrie)",
                "Anneaux découpés à la fenêtre, JSON [[[lon, lat], …], …], règle pair-impair.",
            ),
        ],
    }

    def fetch(self, force: bool = False) -> None:
        self.download(URL, FICHIER, force=force)

    def process(self) -> Resultat:
        features = json.loads((self.cache_dir / FICHIER).read_text(encoding="utf-8"))["features"]
        lignes = decouper(features)
        print(f"    {len(lignes)} pays × fenêtres retenus")
        return Resultat(tables={"pays": lignes}, millesime=f"Natural Earth {TAG} (1:10m)", fichiers=[FICHIER])
