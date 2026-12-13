"""IGN, ADMIN EXPRESS COG CARTO PE (petite échelle), millésime 2025 : contours des régions.

Seule la couche des régions est téléchargée avec sa géométrie ; la couche des départements l'est
sans géométrie (codes et région de rattachement), pour la table de passage départements → régions
qu'utilise l'agrégation des communes de l'IRCOM.

Les deux couches viennent du service WFS de la Géoplateforme, sur la couche **millésimée**
`ADMINEXPRESS-COG-CARTO-PE.2025` (et non `LATEST`), en GeoJSON WGS 84 : le contenu ne change pas sous la
même adresse. La réponse porte un horodatage (`timeStamp`) qui change à chaque requête : le
manifeste garde donc, en plus du sha256 du fichier, l'empreinte du contenu utile
(`empreinte_contenu`, sha256 des entités sérialisées avec clés triées).
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from ..core.source import Resultat, Source, SourceInfo
from ..core.store import Colonne

COUCHE = "ADMINEXPRESS-COG-CARTO-PE.2025"
# Édition lue dans le GetCapabilities du service le 2026-12-13 : « ADMINEXPRESS COG CARTO PE 2025 Région ;
# Édition 2025-01-01 ».
EDITION = "2025-01-01"
WFS = "https://data.geopf.fr/wfs/ows?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature&OUTPUTFORMAT=application/json"
URL_REGIONS = f"{WFS}&TYPENAMES={COUCHE}:region&SRSNAME=EPSG:4326"
URL_DEPARTEMENTS = f"{WFS}&TYPENAMES={COUCHE}:departement&PROPERTYNAME=code_insee,nom_officiel,code_insee_de_la_region"
FICHIER_REGIONS = f"{COUCHE}/region.geojson"
FICHIER_DEPARTEMENTS = f"{COUCHE}/departement_attributs.json"


def empreinte_contenu(chemin: Path) -> dict:
    """sha256 des entités de la réponse (sans l'horodatage du service)."""
    d = json.loads(chemin.read_text(encoding="utf-8"))
    texte = json.dumps(d["features"], sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return {"empreinte_contenu": hashlib.sha256(texte.encode("utf-8")).hexdigest(), "entites": len(d["features"])}


def lire_regions(geojson: dict) -> list[dict]:
    """Une ligne par région, triée par code COG."""
    if geojson.get("numberMatched") not in (None, geojson.get("numberReturned")):
        raise ValueError("réponse WFS paginée : toutes les régions n'ont pas été renvoyées")
    lignes = []
    for f in geojson["features"]:
        p = f["properties"]
        if f.get("geometry") is None:
            raise ValueError(f"région {p.get('code_insee')} sans géométrie")
        lignes.append(
            {
                "code_insee": p["code_insee"],
                "nom": p["nom_officiel"],
                "geometrie_geojson": json.dumps(f["geometry"], separators=(",", ":")),
            }
        )
    lignes.sort(key=lambda r: r["code_insee"])
    codes = [r["code_insee"] for r in lignes]
    if len(set(codes)) != len(codes):
        raise ValueError("codes de région en double")
    return lignes


def lire_departements(geojson: dict) -> list[dict]:
    if geojson.get("numberMatched") not in (None, geojson.get("numberReturned")):
        raise ValueError("réponse WFS paginée : tous les départements n'ont pas été renvoyés")
    lignes = [
        {
            "code_insee": f["properties"]["code_insee"],
            "nom": f["properties"]["nom_officiel"],
            "code_region": f["properties"]["code_insee_de_la_region"],
        }
        for f in geojson["features"]
    ]
    lignes.sort(key=lambda r: r["code_insee"])
    return lignes


class IgnAdminExpress(Source):
    info = SourceInfo(
        id="ign_admin_express",
        titre="ADMIN EXPRESS COG CARTO PE 2025 (régions ; départements sans géométrie)",
        editeur="IGN (Institut national de l'information géographique et forestière)",
        page="https://www.data.gouv.fr/datasets/admin-express-admin-express-cog-admin-express-cog-carto-admin-express-cog-carto-pe-admin-express-cog-carto-plus-pe",
        licence="Licence Ouverte 2.0 (Etalab)",
        mention=f"Source : IGN, ADMIN EXPRESS COG CARTO PE, édition {EDITION}",
        registre="ign-admin-express-cog-carto-pe-2025",
        description="Contours généralisés des 18 régions au code officiel géographique 2025, en WGS 84, "
        f"couche millésimée {COUCHE} du service WFS de la Géoplateforme ; table des départements et de "
        "leur région.",
        utilise_pour=[
            "Contours des régions sur la carte",
            "Région propriétaire de chaque case française",
            "Codes COG de territoires.json",
            "Rattachement des départements aux régions (IRCOM)",
        ],
    )
    colonnes = {
        "regions": [
            Colonne("code_insee", "texte", "", "code_insee", "Code COG de la région (deux caractères)."),
            Colonne("nom", "texte", "", "nom_officiel", "Nom officiel de la région."),
            Colonne(
                "geometrie_geojson",
                "texte",
                "degrés WGS 84",
                "(géométrie)",
                "Géométrie GeoJSON (MultiPolygon) de la région, longitude puis latitude.",
            ),
        ],
        "departements": [
            Colonne("code_insee", "texte", "", "code_insee", "Code COG du département (2A, 2B, 971…)."),
            Colonne("nom", "texte", "", "nom_officiel", "Nom officiel du département."),
            Colonne("code_region", "texte", "", "code_insee_de_la_region", "Code COG de sa région."),
        ],
    }

    def fetch(self, force: bool = False) -> None:
        self.download(URL_REGIONS, FICHIER_REGIONS, force=force, expect_binary=True, extra=empreinte_contenu)
        self.download(URL_DEPARTEMENTS, FICHIER_DEPARTEMENTS, force=force, expect_binary=True, extra=empreinte_contenu)

    def process(self) -> Resultat:
        regions = lire_regions(json.loads((self.cache_dir / FICHIER_REGIONS).read_text(encoding="utf-8")))
        deps = lire_departements(json.loads((self.cache_dir / FICHIER_DEPARTEMENTS).read_text(encoding="utf-8")))
        codes_reg = {r["code_insee"] for r in regions}
        orphelins = sorted(d["code_insee"] for d in deps if d["code_region"] not in codes_reg)
        if orphelins:
            raise ValueError(f"départements rattachés à une région absente : {orphelins}")
        print(f"    {len(regions)} régions, {len(deps)} départements")
        return Resultat(
            tables={"regions": regions, "departements": deps},
            millesime=f"ADMIN EXPRESS COG CARTO PE, édition {EDITION} (COG 2025)",
            fichiers=[FICHIER_REGIONS, FICHIER_DEPARTEMENTS],
            notes=[
                "Couche millésimée du service WFS, et non l'archive : la couche régions seule, sans extraction "
                "d'archive 7z (format que la bibliothèque standard ne lit pas)."
            ],
        )
