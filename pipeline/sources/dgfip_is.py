"""DGFiP Statistiques n° 39, « L'impôt sur le bénéfice 2024 des entreprises » (septembre 2025) : classeur de données.

Un fichier figé : le classeur de la publication, onglet « Graphique 2 » (décomposition du bénéfice imposable par taux
d'imposition, 2018 à 2024, en milliards d'euros). Sert aux assiettes légales de l'IS de FIN-001 et FIS-004 (bénéfice
imposable au taux normal et au taux réduit). Données provisoires pour la dernière année (encadré 1 de la publication).
"""

from __future__ import annotations

import io
import re

from ..core import xlsx
from ..core.source import Resultat, Source, SourceInfo
from ..core.store import Colonne

PAGE = "https://www.impots.gouv.fr/dgfip-statistiques-limpot-sur-le-benefice-2024-des-entreprises"
URL = (
    "https://www.impots.gouv.fr/sites/default/files/media/9_statistiques/0_etudes_et_stats/0_publications/"
    "dgfip_statistiques/2025/num39_09/dgfip_stat_39_limpot-sur-le-benefice-2024-des-entreprises.xlsx"
)
FICHIER = "dgfip_stat_39_is_2024.xlsx"
ONGLET = "Graphique 2"
REGISTRE = "dgfip-statistiques-39-is-2024"


def _taux(libelle: str) -> str | None:
    """« B.I. à 33%1/3 » → « 33,33 » ; « B.I. à 25% » → « 25 » ; « Déficit » → « deficit »."""
    lib = libelle.strip()
    if lib.lower().startswith("déficit"):
        return "deficit"
    m = re.match(r"B\.I\. à ([\d,]+)\s*%\s*(1/3)?", lib)
    if not m:
        return None
    return m.group(1) + (",33" if m.group(2) else "")


def lire_graphique_2(lignes: list[list]) -> list[dict]:
    if "Décomposition du bénéfice imposable" not in str((list(lignes[0]) + [None, None])[1]):
        raise ValueError(f"DGFiP n° 39 : titre inattendu {lignes[0]!r}")
    k = next(i for i, r in enumerate(lignes) if sum(bool(re.fullmatch(r"\d{4}", str(c or ""))) for c in r) >= 3)
    annees = {j: int(c) for j, c in enumerate(lignes[k]) if re.fullmatch(r"\d{4}", str(c or ""))}
    sortie = []
    for r in lignes[k + 1 :]:
        r = list(r) + [None] * (max(annees) + 2)
        taux = _taux(str(r[1] or ""))
        if taux is None:
            continue
        for j, a in annees.items():
            v = r[j]
            sortie.append(
                {"annee": a, "taux": taux, "milliards": None if v in (None, "") else float(str(v).replace(",", "."))}
            )
    if not any(x["taux"] == "25" for x in sortie) or not any(x["taux"] == "15" for x in sortie):
        raise ValueError("DGFiP n° 39 : lignes « B.I. à 15% » et « B.I. à 25% » attendues")
    return sortie


class DgfipIs(Source):
    info = SourceInfo(
        id="dgfip_is",
        titre="DGFiP Statistiques n° 39, L'impôt sur le bénéfice 2024 des entreprises : bénéfice imposable par taux",
        editeur="Direction générale des Finances publiques",
        page=PAGE,
        licence="Licence Ouverte Etalab 2.0 (mentions légales d'impots.gouv.fr, rubrique « Droits de reproduction »)",
        mention="Source : DGFiP, DGFiP Statistiques n° 39 (septembre 2025)",
        registre=REGISTRE,
        description="Bénéfice imposable à l'IS par taux d'imposition (15 %, 25 %, taux antérieurs) et déficits, "
        "2018 à 2024, en milliards d'euros.",
        utilise_pour=["Assiettes légales de l'IS au taux normal et au taux réduit (macro.json, FIN-001, FIS-004)"],
    )
    colonnes = {
        "benefice_imposable": [
            Colonne("annee", "entier", "année", "(en-tête)", "Année d'imposition."),
            Colonne("taux", "texte", "", "(libellé)", "Taux en % (« 15 », « 25 », « 33,33 »…) ou « deficit »."),
            Colonne("milliards", "reel", "milliards d'euros", "(cellule)", "Bénéfice imposable ; null si vide."),
        ]
    }

    def fetch(self, force: bool = False) -> None:
        self.download(URL, FICHIER, force=force, expect_binary=True, extra=lambda _p: {"registre": REGISTRE})

    def process(self) -> Resultat:
        brut = (self.cache_dir / FICHIER).read_bytes()
        lignes = lire_graphique_2([list(r) for r in xlsx.read_rows(io.BytesIO(brut), ONGLET)])
        return Resultat(
            tables={"benefice_imposable": lignes},
            millesime="DGFiP Statistiques n° 39, impôt sur les bénéfices 2018 à 2024 (2024 provisoire)",
            fichiers=[FICHIER],
        )
