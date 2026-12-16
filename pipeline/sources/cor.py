"""Conseil d'orientation des retraites : rythme du nombre de retraités, projection du rapport annuel de juin 2026.

Un fichier figé : `Données_RA2026_P2.xlsx` (« Fichiers sources des tableaux et figures », partie 2 du rapport annuel),
onglet `Tab 2.1` : taux de croissance annuel moyen des dépenses de retraite, du nombre de retraités, de la pension
moyenne et du PIB en volume, par sous-période (2002-2025 observé, puis 2025-2030, 2030-2045, 2045-2070 dans le
scénario de référence). Seule la ligne « Nombre de retraités » est lue (retraités ayant au moins un droit direct,
tous régimes obligatoires).

Sert au scénario `retraites_effectifs` de `macro.json` (FIN-001 : dérive des pensions `N^ret_t / N^ret_0`).
"""

from __future__ import annotations

import io
import re

from ..core import xlsx
from ..core.source import Resultat, Source, SourceInfo
from ..core.store import Colonne

PAGE = (
    "https://www.cor-retraites.fr/rapports-du-cor/rapport-annuel-cor-juin-2026-evolutions-perspectives-retraites-france"
)
URL = "https://www.cor-retraites.fr/sites/default/files/2026-06/Donn%C3%A9es_RA2026_P2.xlsx"
FICHIER = "Donnees_RA2026_P2.xlsx"
ONGLET = "Tab 2.1"
REGISTRE = "cor-ra-2026-donnees-p2"


def lire_tab_2_1(lignes: list[list]) -> list[dict]:
    titre = str(lignes[0][0] or "")
    if not titre.startswith("Tableau 2.1") or "effectifs de retraités" not in titre:
        raise ValueError(f"COR Tab 2.1 : titre inattendu {titre!r}")
    k = next(i for i, r in enumerate(lignes) if any(re.fullmatch(r"\d{4}-\d{4}", str(c or "")) for c in r))
    periodes = {j: str(c) for j, c in enumerate(lignes[k]) if re.fullmatch(r"\d{4}-\d{4}", str(c or ""))}
    ligne = next(
        (r for r in lignes[k + 1 :] if str((list(r) + [None, None])[1] or "").strip() == "Nombre de retraités"), None
    )
    if ligne is None:
        raise ValueError("COR Tab 2.1 : ligne « Nombre de retraités » absente")
    sortie = []
    for j, p in periodes.items():
        debut, fin = (int(x) for x in p.split("-"))
        sortie.append({"debut": debut, "fin": fin, "croissance_annuelle": float(str(ligne[j]).replace(",", "."))})
    if not any(x["debut"] <= 2025 < x["fin"] for x in sortie):
        raise ValueError("COR Tab 2.1 : aucune période de projection ne couvre 2025")
    return sortie


class Cor(Source):
    info = SourceInfo(
        id="cor",
        titre="Conseil d'orientation des retraites, rapport annuel de juin 2026 : données de la partie 2 "
        "(tableau 2.1, croissance du nombre de retraités)",
        editeur="Conseil d'orientation des retraites",
        page=PAGE,
        licence="Données publiques d'un organisme public ; conditions de réutilisation à confirmer par conformite "
        "(mentions légales du site non trouvées le 2026-12-15)",
        mention="Source : Conseil d'orientation des retraites, rapport annuel de juin 2026, tableau 2.1",
        registre=REGISTRE,
        description="Taux de croissance annuel moyen du nombre de retraités de droit direct par sous-période, "
        "observé (2002-2025) et projeté dans le scénario de référence.",
        utilise_pour=["Scénario des effectifs de retraités (macro.json, FIN-001, dérive des pensions)"],
    )
    colonnes = {
        "retraites": [
            Colonne("debut", "entier", "année", "(en-tête)", "Première année de la sous-période."),
            Colonne("fin", "entier", "année", "(en-tête)", "Dernière année de la sous-période."),
            Colonne(
                "croissance_annuelle",
                "reel",
                "part",
                "Nombre de retraités",
                "Taux de croissance annuel moyen du nombre de retraités sur la sous-période.",
            ),
        ]
    }

    def fetch(self, force: bool = False) -> None:
        self.download(URL, FICHIER, force=force, expect_binary=True, extra=lambda _p: {"registre": REGISTRE})

    def process(self) -> Resultat:
        brut = (self.cache_dir / FICHIER).read_bytes()
        lignes = lire_tab_2_1([list(r) for r in xlsx.read_rows(io.BytesIO(brut), ONGLET)])
        return Resultat(
            tables={"retraites": lignes},
            millesime="Rapport annuel du COR de juin 2026, scénario de référence",
            fichiers=[FICHIER],
            notes=["Taux moyens par sous-période : le pipeline les applique à chaque année de la sous-période."],
        )
