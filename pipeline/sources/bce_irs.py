"""Banque centrale européenne : taux d'intérêt à long terme harmonisés (critère de convergence, 10 ans), France et
Allemagne, moyennes mensuelles (jeu IRS du portail de données de la BCE).

Deux fichiers CSV figés (`IRS.M.FR.L.L40.CI.0000.EUR.N.Z` et `IRS.M.DE…`, depuis janvier 2009). Sert au taux
allemand à 10 ans du scénario exogène et à l'écart OAT-Bund (`taux.prime_de_risque`) de l'historique initial.
Réutilisation sous les conditions de la BCE (citer la source, reproduire fidèlement, signaler toute
transformation : ici moyenne trimestrielle des moyennes mensuelles et conversion de pour cent en part).
"""

from __future__ import annotations

import csv
import io

from ..core.source import Resultat, Source, SourceInfo
from ..core.store import Colonne

BASE = (
    "https://data-api.ecb.europa.eu/service/data/IRS/M.{pays}.L.L40.CI.0000.EUR.N.Z?startPeriod=2009-01&format=csvdata"
)
PAYS = ("FR", "DE")
FICHIERS = {f"irs_{p}.csv": p for p in PAYS}
CLE = "IRS.M.{pays}.L.L40.CI.0000.EUR.N.Z"


def lire_irs(texte: str, pays: str) -> list[dict]:
    sortie = []
    for r in csv.DictReader(io.StringIO(texte)):
        if r["KEY"] != CLE.format(pays=pays):
            raise ValueError(f"IRS : clé inattendue {r['KEY']!r}")
        if r["UNIT"] != "PC":
            raise ValueError(f"IRS : unité {r['UNIT']!r} (PC attendu)")
        v = r["OBS_VALUE"].strip()
        sortie.append({"pays": pays, "mois": r["TIME_PERIOD"], "taux": None if v == "" else round(float(v) / 100, 8)})
    if not sortie:
        raise ValueError(f"IRS {pays} : aucune observation")
    return sortie


class BceIrs(Source):
    info = SourceInfo(
        id="bce_irs",
        titre="Taux d'intérêt à long terme harmonisés (10 ans), France et Allemagne, moyennes mensuelles (BCE, IRS)",
        editeur="Banque centrale européenne",
        page="https://data.ecb.europa.eu/data/datasets/IRS",
        licence="Réutilisation libre sous les conditions de la BCE (citer la source, reproduire fidèlement, "
        "signaler les transformations) : https://www.ecb.europa.eu/services/disclaimer/html/index.en.html",
        mention="Source : Banque centrale européenne, taux d'intérêt à long terme (IRS) ; moyennes trimestrielles "
        "calculées par France2027",
        registre="bce-irs-taux-longs-fr-de-2009",
        description="Rendement des emprunts d'État à 10 ans, France et Allemagne, moyenne mensuelle, en pour cent.",
        utilise_pour=["Taux allemand à 10 ans et écart OAT-Bund de départ (macro.json)"],
    )
    colonnes = {
        "taux_longs": [
            Colonne("pays", "texte", "", "REF_AREA", "FR ou DE."),
            Colonne("mois", "texte", "", "TIME_PERIOD", "Mois (AAAA-MM)."),
            Colonne("taux", "reel", "part", "OBS_VALUE", "Taux publié en %, divisé par 100 ; null si absent."),
        ]
    }

    def fetch(self, force: bool = False) -> None:
        for fichier, pays in FICHIERS.items():
            self.download(BASE.format(pays=pays), fichier, force=force)

    def process(self) -> Resultat:
        lignes = []
        for fichier, pays in FICHIERS.items():
            lignes += lire_irs((self.cache_dir / fichier).read_text(encoding="utf-8"), pays)
        return Resultat(
            tables={"taux_longs": lignes},
            millesime=f"IRS de la BCE, {min(r['mois'] for r in lignes)} à {max(r['mois'] for r in lignes)}",
            fichiers=list(FICHIERS),
        )
