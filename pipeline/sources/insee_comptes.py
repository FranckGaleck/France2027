"""Insee, tableaux annuels pour le cœur macro : comptes de patrimoine, projection de population active, structure
de la consommation par décile de niveau de vie.

Quatre fichiers figés :

* `T_8200_2025_fr.xlsx` et `T_8200_1959_2019_fr.zip` (membre `T_8200_2012.xlsx`) : tableau 8.200 des comptes
  nationaux annuels (base 2020), « Comptes de patrimoine des secteurs institutionnels », en fin d'année, en
  milliards d'euros. Seuls les totaux des actifs et des passifs financiers (lignes `F`) et la valeur nette (`B90`)
  sont lus ; le patrimoine financier net d'un secteur est la différence des deux lignes `F` ;
* `ECRT2022_EC1.xlsx`, onglet `Figure_1` : population active observée et projetée en moyenne annuelle (exercice
  de projection 2022-2070 de l'Insee, scénario central), en milliers ;
* `TF206.csv` : enquête Budget de famille 2017, France hors Mayotte, coefficients budgétaires (en %) par poste de
  la nomenclature Coicop et par décile de niveau de vie (`DECUC`).

Tableaux publiés, aucune microdonnée.
"""

from __future__ import annotations

import csv
import io
import re
import zipfile

from ..core import xlsx
from ..core.source import Resultat, Source, SourceInfo
from ..core.store import Colonne

PAGE_PATRIMOINE = "https://www.insee.fr/fr/statistiques/8988859"
URL_PATRIMOINE = "https://www.insee.fr/fr/statistiques/fichier/8988859/"
PAGE_ACTIFS = "https://www.insee.fr/fr/statistiques/6453758"
URL_ACTIFS = "https://www.insee.fr/fr/statistiques/fichier/6453758/ECRT2022_EC1.xlsx"
PAGE_BDF = "https://www.insee.fr/fr/statistiques/4648335"
URL_BDF = "https://www.insee.fr/fr/statistiques/fichier/4648335/TF206.csv"

# fichier du cache → (url, entrée du registre)
FICHIERS: dict[str, tuple[str, str]] = {
    "T_8200_2025_fr.xlsx": (URL_PATRIMOINE + "T_8200_2025_fr.xlsx", "insee-cna-2020-patrimoine-t8200"),
    "T_8200_1959_2019_fr.zip": (URL_PATRIMOINE + "T_8200_1959_2019_fr.zip", "insee-cna-2020-patrimoine-t8200"),
    "ECRT2022_EC1.xlsx": (URL_ACTIFS, "insee-projection-population-active-2022"),
    "TF206.csv": (URL_BDF, "insee-budget-famille-2017-tf206"),
}
# (fichier, membre d'archive ou None, année)
PATRIMOINES = [("T_8200_1959_2019_fr.zip", "T_8200_2012.xlsx", 2012), ("T_8200_2025_fr.xlsx", None, 2025)]
SECTEURS_PATRIMOINE = ("S1", "S11", "S12", "S13", "S1311", "S13111", "S13112", "S1313", "S1314", "S14", "S15", "S2")


def _nombre(v) -> float | None:
    if v is None or str(v).strip() in ("", "-", "nd", "s"):
        return None
    return float(str(v).replace(",", ".").replace("\xa0", "").replace(" ", ""))


def lire_patrimoine(lignes: list[list], annee: int) -> list[dict]:
    """Lignes F (actifs, puis passifs financiers) et B90 du tableau 8.200, par secteur, en milliards d'euros."""
    titre = " ".join(str(c) for r in lignes[:4] for c in r if c)
    if f"Année {annee}" not in titre or "Milliard d'euros" not in titre:
        raise ValueError(f"tableau 8.200 : en-tête inattendu pour {annee} : {titre[:200]!r}")
    k = next(i for i, r in enumerate(lignes) if len(r) > 2 and r[1] == "REF_SECTOR")
    cols = {c: j for j, c in enumerate(lignes[k]) if c in SECTEURS_PATRIMOINE}
    if set(cols) != set(SECTEURS_PATRIMOINE):
        raise ValueError(f"tableau 8.200 {annee} : secteurs manquants {set(SECTEURS_PATRIMOINE) - set(cols)}")
    sortie, vus_f = [], 0
    for r in lignes[k + 1 :]:
        r = list(r) + [None] * 16
        code = (r[0] or "").strip() if isinstance(r[0], str) else r[0]
        if code not in ("F", "B90"):
            continue
        if code == "F":
            cote = "actif" if vus_f == 0 else "passif"
            vus_f += 1
        else:
            cote = "solde"
        for s, j in cols.items():
            sortie.append(
                {
                    "annee": annee,
                    "secteur": s,
                    "code": code,
                    "cote": cote,
                    "libelle": str(r[1]).strip(),
                    "valeur_milliards": _nombre(r[j]),
                }
            )
    if vus_f != 2 or not any(x["code"] == "B90" for x in sortie):
        raise ValueError(f"tableau 8.200 {annee} : lignes F (2) et B90 attendues")
    return sortie


def lire_population_active(lignes: list[list]) -> list[dict]:
    """Onglet Figure_1 : année, population active observée et projetée (milliers)."""
    if not lignes or "Projection de population active" not in str(lignes[0][0]):
        raise ValueError("ECRT2022_EC1 : titre de la figure 1 inattendu")
    if not any("en milliers" in str(c) for r in lignes[:3] for c in r if c):
        raise ValueError("ECRT2022_EC1 : unité « en milliers » introuvable")
    sortie = []
    for r in lignes:
        r = list(r) + [None, None, None]
        if r[0] and re.fullmatch(r"\d{4}", str(r[0]).strip()):
            sortie.append(
                {
                    "annee": int(r[0]),
                    "observee_milliers": _nombre(r[1]),
                    "projetee_milliers": _nombre(r[2]),
                }
            )
    return sortie


def lire_budget_famille(texte: str) -> list[dict]:
    """TF206.csv : poste Coicop, décile de niveau de vie, coefficient budgétaire (en part de 0 à 1)."""
    lecteur = csv.DictReader(io.StringIO(texte), delimiter=";")
    if lecteur.fieldnames != ["NOMENCLATURE2", "DECUC", "COEFF_BUDG"]:
        raise ValueError(f"TF206 : colonnes inattendues {lecteur.fieldnames}")
    sortie = []
    for r in lecteur:
        c = _nombre(r["COEFF_BUDG"])
        sortie.append(
            {
                "poste": r["NOMENCLATURE2"].strip(),
                "decile": r["DECUC"].strip(),
                "coefficient": None if c is None else round(c / 100, 6),
            }
        )
    return sortie


class InseeComptes(Source):
    info = SourceInfo(
        id="insee_comptes",
        titre="Insee : comptes de patrimoine (tableau 8.200), projection de population active 2022-2070, "
        "structure des dépenses par décile (Budget de famille 2017, TF206)",
        editeur="Insee",
        page=PAGE_PATRIMOINE,
        licence="Licence Ouverte 2.0 (conditions générales de l'Insee, https://www.insee.fr/fr/information/2008466)",
        mention="Source : Insee, comptes nationaux annuels (base 2020), projections de population active 2022-2070, "
        "enquête Budget de famille 2017",
        registre="insee-cna-2020-patrimoine-t8200",
        description="Patrimoine financier net des secteurs institutionnels en fin d'année (2012 et 2025), population "
        "active projetée en moyenne annuelle, coefficients budgétaires par décile de niveau de vie.",
        utilise_pour=[
            "Patrimoine financier net de départ des quatre secteurs (macro.json)",
            "Scénario de population active (macro.json, scenario_exogene)",
            "Parts de l'énergie dans la consommation par segment (macro.json, segments)",
        ],
    )
    colonnes = {
        "patrimoine": [
            Colonne("annee", "entier", "année", "Année", "Fin d'année du compte de patrimoine."),
            Colonne("secteur", "texte", "", "REF_SECTOR", "Secteur institutionnel (S1, S11… S2)."),
            Colonne("code", "texte", "", "INSTR_ASSET", "F (total des actifs ou des passifs financiers) ou B90."),
            Colonne("cote", "texte", "", "", "actif (1re ligne F), passif (2e ligne F) ou solde (B90)."),
            Colonne("libelle", "texte", "", "Classe d'actifs passifs", "Libellé Insee de la ligne."),
            Colonne(
                "valeur_milliards",
                "reel",
                "milliards d'euros",
                "(cellule)",
                "Encours en fin d'année ; null si la cellule est vide (jamais zéro).",
            ),
        ],
        "population_active": [
            Colonne("annee", "entier", "année", "(1re colonne)", "Année."),
            Colonne(
                "observee_milliers",
                "reel",
                "milliers",
                "Population active observée",
                "Moyenne annuelle ; null après 2021.",
            ),
            Colonne(
                "projetee_milliers",
                "reel",
                "milliers",
                "Population active simulée",
                "Projection 2022-2070, scénario central, moyenne annuelle.",
            ),
        ],
        "budget_famille": [
            Colonne(
                "poste", "texte", "", "NOMENCLATURE2", "Poste Coicop (01 à 12, sous-postes à 3 chiffres, CTOTALE)."
            ),
            Colonne("decile", "texte", "", "DECUC", "Décile de niveau de vie (1 à 10) ou ensemble."),
            Colonne("coefficient", "reel", "part", "COEFF_BUDG", "Coefficient budgétaire publié en %, divisé par 100."),
        ],
    }

    def fetch(self, force: bool = False) -> None:
        for fichier, (url, registre) in FICHIERS.items():
            self.download(url, fichier, force=force, expect_binary=True, extra=lambda _p, r=registre: {"registre": r})

    def process(self) -> Resultat:
        patrimoine = []
        for fichier, membre, annee in PATRIMOINES:
            brut = (self.cache_dir / fichier).read_bytes()
            if membre:
                with zipfile.ZipFile(io.BytesIO(brut)) as z:
                    brut = z.read(membre)
            nom = xlsx.sheet_names(io.BytesIO(brut))[0]
            patrimoine += lire_patrimoine(list(xlsx.read_rows(io.BytesIO(brut), nom)), annee)
        actifs = lire_population_active(
            list(xlsx.read_rows(io.BytesIO((self.cache_dir / "ECRT2022_EC1.xlsx").read_bytes()), "Figure_1"))
        )
        budget = lire_budget_famille((self.cache_dir / "TF206.csv").read_bytes().decode("latin-1"))
        print(f"    patrimoine {len(patrimoine)} cellules, actifs {len(actifs)} années, budget {len(budget)} lignes")
        return Resultat(
            tables={"patrimoine": patrimoine, "population_active": actifs, "budget_famille": budget},
            millesime="Comptes de patrimoine 2025 (base 2020) ; projection de population active 2022 ; "
            "Budget de famille 2017",
            fichiers=list(FICHIERS),
            notes=[
                "Patrimoine de 2012 lu dans le membre T_8200_2012.xlsx de l'archive 1959-2019 "
                "(rétropolation base 2020).",
                "Projection de population active antérieure à la réforme des retraites de 2023.",
            ],
        )
