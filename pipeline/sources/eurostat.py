"""Eurostat : tableau entrées-sorties symétrique de la France et détenteurs de la dette publique.

Deux jeux de données de l'API de diffusion d'Eurostat (JSON-stat 2.0), filtrés sur la France et figés dans le cache :

* `naio_10_cp1700` : tableau entrées-sorties symétrique aux prix de base, produit × produit, en millions d'euros,
  avec la séparation des emplois en produits d'origine intérieure (`DOM`) et importée (`IMP`). C'est le tableau que
  l'Insee transmet à Eurostat (programme de transmission du SEC 2010) : l'Insee ne diffuse pas lui-même la version
  symétrique avec les importations séparées. Deux années : 2012 (paquet de validation) et la dernière publiée ;
* `gov_10dd_ggd` : dette brute consolidée des administrations publiques (Maastricht, `GD`), toutes maturités, par
  secteur détenteur (`sector2`), en millions d'euros. La France n'y publie la ventilation par détenteur qu'à
  partir de 2020.

Les deux servent à `macro.json` (MAC-001) : contenus en importations `μ_k` des emplois finals et parts de détention
de la dette. Tableaux publiés, aucune microdonnée.
"""

from __future__ import annotations

import json

from ..core.source import Resultat, Source, SourceInfo
from ..core.store import Colonne

API = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
ANNEES_TES = (2012, 2022)  # 2012 : paquet de validation ; 2022 : dernière année publiée pour la France (déc. 2026)
DEBUT_DETTE = 2019
FICHIERS: dict[str, str] = {
    **{
        f"naio_10_cp1700_FR_{a}.json": f"{API}naio_10_cp1700?format=JSON&geo=FR&unit=MIO_EUR&time={a}&lang=fr"
        for a in ANNEES_TES
    },
    "gov_10dd_ggd_FR.json": f"{API}gov_10dd_ggd?format=JSON&geo=FR&unit=MIO_EUR&sector=S13&na_item=GD"
    f"&maturity=TOTAL&sinceTimePeriod={DEBUT_DETTE}&lang=fr",
}
REGISTRE_TES = "eurostat-naio-10-cp1700-fr"
REGISTRE_DETTE = "eurostat-gov-10dd-ggd-fr"


def cellules(doc: dict) -> list[tuple[dict[str, str], float]]:
    """JSON-stat 2.0 → [(code de chaque dimension, valeur)], valeurs absentes omises."""
    if doc.get("class") != "dataset" or "value" not in doc:
        raise ValueError(f"JSON-stat inattendu : {str(doc)[:200]}")
    dims, tailles = doc["id"], doc["size"]
    codes = []
    for d in dims:
        index = doc["dimension"][d]["category"]["index"]
        inv = {i: c for c, i in index.items()} if isinstance(index, dict) else dict(enumerate(index))
        codes.append(inv)
    valeurs = doc["value"]
    items = valeurs.items() if isinstance(valeurs, dict) else ((str(i), v) for i, v in enumerate(valeurs))
    sortie = []
    for cle, v in items:
        if v is None:
            continue
        n, sel = int(cle), {}
        for d, t, inv in zip(reversed(dims), reversed(tailles), reversed(codes), strict=True):
            sel[d] = inv[n % t]
            n //= t
        sortie.append((sel, float(v)))
    return sortie


def lire_tes(doc: dict, annee: int) -> list[dict]:
    lignes = []
    for sel, v in cellules(doc):
        if sel["geo"] != "FR" or sel["unit"] != "MIO_EUR" or int(sel["time"]) != annee:
            raise ValueError(f"naio_10_cp1700 : cellule hors filtre {sel}")
        lignes.append(
            {"annee": annee, "flux": sel["stk_flow"], "ligne": sel["prd_ava"], "colonne": sel["prd_use"], "valeur": v}
        )
    if not lignes:
        raise ValueError(f"naio_10_cp1700 {annee} : aucune valeur")
    lignes.sort(key=lambda r: (r["flux"], r["ligne"], r["colonne"]))
    return lignes


def lire_dette(doc: dict) -> list[dict]:
    lignes = []
    for sel, v in cellules(doc):
        if sel["geo"] != "FR" or sel["na_item"] != "GD" or sel["maturity"] != "TOTAL" or sel["sector"] != "S13":
            raise ValueError(f"gov_10dd_ggd : cellule hors filtre {sel}")
        lignes.append({"annee": int(sel["time"]), "detenteur": sel["sector2"], "valeur": v})
    lignes.sort(key=lambda r: (r["annee"], r["detenteur"]))
    return lignes


class Eurostat(Source):
    info = SourceInfo(
        id="eurostat",
        titre="Eurostat : tableau entrées-sorties symétrique de la France (naio_10_cp1700) et dette publique par "
        "secteur détenteur (gov_10dd_ggd)",
        editeur="Eurostat (Commission européenne), données transmises par l'Insee",
        page="https://ec.europa.eu/eurostat/web/esa-supply-use-input-tables",
        licence="Réutilisation autorisée avec mention de la source (décision 2011/833/UE ; politique de droits "
        "d'auteur d'Eurostat, CC BY 4.0 : https://ec.europa.eu/eurostat/about-us/policies/copyright), à confirmer "
        "par conformite",
        mention="Source : Eurostat, tableaux entrées-sorties (naio_10_cp1700) et dette publique (gov_10dd_ggd) ; "
        "calculs France2027",
        registre=REGISTRE_TES,
        description="Tableau entrées-sorties produit × produit aux prix de base, emplois intérieurs et importés "
        "séparés ; dette de Maastricht par secteur détenteur.",
        utilise_pour=[
            "Contenus en importations des emplois finals (macro.json, MAC-001)",
            "Parts de détention de la dette publique (macro.json, MAC-001)",
        ],
    )
    colonnes = {
        "tes": [
            Colonne("annee", "entier", "année", "time", "Année du tableau."),
            Colonne("flux", "texte", "", "stk_flow", "TOTAL, DOM (origine intérieure) ou IMP (importée)."),
            Colonne("ligne", "texte", "", "prd_ava", "Produit CPA ou agrégat de ligne (P1, D21X31, B1G…)."),
            Colonne("colonne", "texte", "", "prd_use", "Produit CPA (emploi intermédiaire) ou emploi final (P3_S14…)."),
            Colonne("valeur", "reel", "millions d'euros", "OBS_VALUE", "Montant aux prix de base."),
        ],
        "dette_detenteurs": [
            Colonne("annee", "entier", "année", "time", "Fin d'année."),
            Colonne("detenteur", "texte", "", "sector2", "Secteur détenteur (S1_S2, S1, S121, S2…)."),
            Colonne("valeur", "reel", "millions d'euros", "OBS_VALUE", "Dette brute consolidée détenue."),
        ],
    }

    def fetch(self, force: bool = False) -> None:
        for fichier, url in FICHIERS.items():
            registre = REGISTRE_DETTE if fichier.startswith("gov") else REGISTRE_TES
            self.download(url, fichier, force=force, extra=lambda _p, r=registre: {"registre": r})

    def process(self) -> Resultat:
        tes = []
        for a in ANNEES_TES:
            doc = json.loads((self.cache_dir / f"naio_10_cp1700_FR_{a}.json").read_text(encoding="utf-8"))
            tes += lire_tes(doc, a)
        dette = lire_dette(json.loads((self.cache_dir / "gov_10dd_ggd_FR.json").read_text(encoding="utf-8")))
        print(f"    TES {len(tes)} cellules, dette par détenteur {len(dette)} cellules")
        return Resultat(
            tables={"tes": tes, "dette_detenteurs": dette},
            millesime=f"TES symétrique {', '.join(map(str, ANNEES_TES))} ; dette par détenteur "
            f"{min(r['annee'] for r in dette)} à {max(r['annee'] for r in dette)}",
            fichiers=list(FICHIERS),
            notes=[
                "Le TES symétrique de la France n'est diffusé, avec la séparation intérieur / importé, que par "
                "Eurostat (transmission de l'Insee).",
                "Ventilation de la dette par détenteur publiée pour la France à partir de 2020 seulement.",
            ],
        )
