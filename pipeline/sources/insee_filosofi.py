"""Insee, Filosofi : niveau de vie médian et déciles par région (tableau régional publié).

Fichier « Niveau de vie en 2023 : comparaisons régionales et départementales » (TCRD_022), onglet
REG. Seul l'onglet régional est lu. Insee republie ce tableau chaque année sous la même adresse :
le millésime est lu dans le titre de l'onglet, et le sha256 du manifeste fige le fichier utilisé.

Usage au J0 : contrôle d'ordre de grandeur du calque de la carte (ADR 0002, décision 7), pas une
marge de calage. Champ du tableau : France métropolitaine et La Réunion ; l'outre-mer agrégé (FRY)
n'a donc pas de valeur (null), La Réunion seule ne le représente pas.
"""

from __future__ import annotations

import io
import re

from ..core import xlsx
from ..core.nomenclatures import territoire_de_region
from ..core.source import Resultat, Source, SourceInfo
from ..core.store import Colonne

URL = "https://www.insee.fr/fr/statistiques/fichier/2012717/TCRD_022.xlsx"
PAGE = "https://www.insee.fr/fr/statistiques/2012717"
FICHIER = "TCRD_022.xlsx"
ONGLET = "REG"

ENTETES = {
    "niveau de vie médian": "niveau_vie_median_euros",
    "1ᵉʳ décile du niveau de vie": "d1_niveau_vie_euros",
    "9ᵉ décile du niveau de vie": "d9_niveau_vie_euros",
}


def _norm(v) -> str:
    return re.sub(r"\s+", " ", str(v or "")).strip().lower()


def _euros(v) -> int | None:
    if v is None or str(v).strip() in ("", "n.d.", "nd", "s", "///"):
        return None
    return round(float(str(v).replace(" ", "").replace("\xa0", "").replace(" ", "").replace(",", ".")))


def lire_regions(lignes_brutes: list[list]) -> tuple[list[dict], dict]:
    """Analyse les lignes de l'onglet REG. Renvoie (lignes, infos) avec millésime, champ et source."""
    titre = next((str(r[0]) for r in lignes_brutes if r and r[0]), "")
    m = re.search(r"niveau de vie en (\d{4})", titre, re.I)
    if not m:
        raise ValueError(f"titre inattendu : {titre!r}")
    millesime = int(m.group(1))
    if not any("en euros" in _norm(c) for r in lignes_brutes[:4] for c in r):
        raise ValueError("unité « en euros » introuvable dans l'en-tête")
    k_entete = next(k for k, r in enumerate(lignes_brutes) if any(_norm(c) in ENTETES for c in r))
    cols = {ENTETES[_norm(c)]: j for j, c in enumerate(lignes_brutes[k_entete]) if _norm(c) in ENTETES}
    if len(cols) != len(ENTETES):
        raise ValueError(f"colonnes manquantes : {set(ENTETES.values()) - set(cols)}")
    lignes, champ, source = [], "", ""
    for r in lignes_brutes[k_entete + 1 :]:
        r = list(r) + [None] * 5
        code = (r[0] or "").strip() if isinstance(r[0], str) else r[0]
        if isinstance(code, str) and code.lower().startswith("champ"):
            champ = code
            continue
        if isinstance(code, str) and code.lower().startswith("source"):
            source = code
            continue
        if not code:
            continue
        metro = code == "M"
        ligne = {
            "zone": "france_metropolitaine" if metro else "region",
            "cog_region": None if metro else str(code),
            "territoire": None,
            "libelle": r[1],
            **{nom: _euros(r[cols[nom]]) for nom in ENTETES.values()},
            "millesime": millesime,
        }
        if not metro:
            t = territoire_de_region(str(code))
            # Un territoire du jeu n'est renseigné que si la région le représente seule (FRY agrège 5 régions).
            ligne["territoire"] = t if t and t != "FRY" else None
        lignes.append(ligne)
    return lignes, {"millesime": millesime, "champ": champ, "source": source}


class InseeFilosofi(Source):
    info = SourceInfo(
        id="insee_filosofi",
        titre="Niveau de vie : comparaisons régionales (Filosofi), tableau TCRD_022",
        editeur="Insee",
        page=PAGE,
        licence="Licence Ouverte 2.0 (conditions générales de l'Insee, sauf mention contraire)",
        mention="Source : Insee-DGFiP-Cnaf-Cnav-CCMSA, Fichier localisé social et fiscal (Filosofi)",
        registre="insee-filosofi-tcrd022-regions",
        description="Niveau de vie médian, 1er et 9e déciles par région, France métropolitaine et La Réunion, "
        "en euros par an et par unité de consommation.",
        utilise_pour=["Contrôle d'ordre de grandeur du calque de revenu (pas une marge de calage)"],
    )
    colonnes = {
        "regions": [
            Colonne("zone", "texte", "", "", "« region » ou « france_metropolitaine » (ligne M du tableau)."),
            Colonne(
                "cog_region",
                "texte",
                "",
                "(1re colonne)",
                "Code COG de la région ; null pour la France métropolitaine.",
            ),
            Colonne(
                "territoire",
                "texte",
                "",
                "",
                "Territoire du jeu (NUTS 2024) si la région le représente seule ; null pour La Réunion "
                "(FRY agrège cinq régions) et la France métropolitaine.",
            ),
            Colonne("libelle", "texte", "", "(2e colonne)", "Libellé Insee de la zone."),
            Colonne(
                "niveau_vie_median_euros",
                "euros",
                "euros par an et par unité de consommation",
                "Niveau de vie médian",
                "Médiane du niveau de vie des personnes.",
            ),
            Colonne(
                "d1_niveau_vie_euros",
                "euros",
                "euros par an et par unité de consommation",
                "1ᵉʳ décile du niveau de vie",
                "Premier décile du niveau de vie.",
            ),
            Colonne(
                "d9_niveau_vie_euros",
                "euros",
                "euros par an et par unité de consommation",
                "9ᵉ décile du niveau de vie",
                "Neuvième décile du niveau de vie.",
            ),
            Colonne("millesime", "entier", "année", "(titre de l'onglet)", "Année des revenus."),
        ],
    }

    def fetch(self, force: bool = False) -> None:
        self.download(URL, FICHIER, force=force, expect_binary=True)

    def process(self) -> Resultat:
        contenu = (self.cache_dir / FICHIER).read_bytes()
        lignes, infos = lire_regions(list(xlsx.read_rows(io.BytesIO(contenu), ONGLET)))
        print(f"    Filosofi {infos['millesime']} : {len(lignes)} lignes")
        return Resultat(
            tables={"regions": lignes},
            millesime=f"Filosofi {infos['millesime']} (tableau TCRD_022, onglet {ONGLET})",
            fichiers=[FICHIER],
            notes=[infos["champ"], infos["source"]],
            extra={"millesime_revenus": infos["millesime"]},
        )
