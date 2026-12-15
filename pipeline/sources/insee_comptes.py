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

Ajouts de J1-C1-3b (FIN-001 et TRA-001) :

* tableaux 3.201, 3.202, 3.205 et 3.212 des comptes nationaux annuels : dépenses et recettes des APU, de l'APUC
  (État et ODAC), des APUL et des ASSO, en milliards d'euros, par opération (table `apu_comptes`) ;
* tableau 3.217 « Principaux impôts par catégorie » (table `impots`) ;
* tableaux 3.301, 3.302, 3.305 et 3.306 : dépenses par fonction et par opération (table `apu_fonctions`) ;
* séries longues sur les salaires du secteur privé (base Tous salariés) : `EQTP08.csv` (moyenne et quantiles du
  salaire net annuel en équivalent temps plein, jusqu'à 2023) et `SMIC35.csv` (Smic brut et net, horaire, mensuel,
  annuel) ;
* `ip2079.xlsx` (Insee Première n° 2079, salaires du privé en 2024), onglet « Tableau complémentaire 3 » :
  centiles 5 à 99 du salaire mensuel net en EQTP (table `salaires_centiles`).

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

PAGE_APU = "https://www.insee.fr/fr/statistiques/8988845"
URL_APU = "https://www.insee.fr/fr/statistiques/fichier/8988845/"
PAGE_FONCTIONS = "https://www.insee.fr/fr/statistiques/8988847"
URL_FONCTIONS = "https://www.insee.fr/fr/statistiques/fichier/8988847/"
URL_SALAIRES_SL = "https://www.insee.fr/fr/statistiques/fichier/8660332/"  # édition jusqu'à 2023
URL_IP2079 = "https://www.insee.fr/fr/statistiques/fichier/8657156/ip2079.xlsx"
# tableau des comptes des APU → secteur
TABLEAUX_APU = {"t_3201": "S13", "t_3202": "S1311", "t_3205": "S1313", "t_3212": "S1314"}
TABLEAUX_FONCTIONS = {"T_3301": "S13", "T_3302": "S1311", "T_3305": "S1313", "T_3306": "S1314"}
ANNEE_MIN_APU = 2010  # années conservées des tableaux annuels (paquet 2012 et jeu)

# fichier du cache → (url, entrée du registre)
FICHIERS: dict[str, tuple[str, str]] = {
    "T_8200_2025_fr.xlsx": (URL_PATRIMOINE + "T_8200_2025_fr.xlsx", "insee-cna-2020-patrimoine-t8200"),
    "T_8200_1959_2019_fr.zip": (URL_PATRIMOINE + "T_8200_1959_2019_fr.zip", "insee-cna-2020-patrimoine-t8200"),
    "ECRT2022_EC1.xlsx": (URL_ACTIFS, "insee-projection-population-active-2022"),
    "TF206.csv": (URL_BDF, "insee-budget-famille-2017-tf206"),
    **{f"{t}_fr.xlsx": (URL_APU + f"{t}_fr.xlsx", "insee-comptes-apu-2025") for t in TABLEAUX_APU},
    "t_3217_fr.xlsx": (URL_APU + "t_3217_fr.xlsx", "insee-impots-categorie-2025"),
    **{f"{t}_fr.xlsx": (URL_FONCTIONS + f"{t}_fr.xlsx", "insee-depenses-fonction-2025") for t in TABLEAUX_FONCTIONS},
    "SL2023_EQTP08.csv": (URL_SALAIRES_SL + "EQTP08.csv", "insee-salaires-prive-series-longues-2023"),
    "SL2023_SMIC35.csv": (URL_SALAIRES_SL + "SMIC35.csv", "insee-salaires-prive-series-longues-2023"),
    "ip2079.xlsx": (URL_IP2079, "insee-ip2079-salaires-prive-2024"),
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


def _annees(entete: list) -> dict[int, int]:
    """Colonnes des années d'une ligne d'en-tête : {colonne: année}."""
    return {j: int(str(c).strip()) for j, c in enumerate(entete) if c and re.fullmatch(r"\d{4}", str(c).strip())}


def _code_operation(libelle: str) -> str:
    """Code SEC entre parenthèses à la fin du libellé (« (D1) », « (D7 hors D73) »), sinon chaîne vide."""
    m = re.search(r"\(([A-Z][^()]*)\)\s*$", libelle.strip())
    return m.group(1).strip() if m else ""


def lire_apu(lignes: list[list], tableau: str, secteur: str) -> list[dict]:
    """Tableaux 3.201 à 3.214 : une ligne par (côté, libellé, année), en milliards d'euros."""
    titre = str(lignes[0][0] or "")
    if not titre.startswith(tableau.replace("t_", "").replace("3", "3.", 1)) or f"({secteur})" not in titre:
        raise ValueError(f"{tableau} : titre inattendu {titre!r}")
    k = next(i for i, r in enumerate(lignes) if len(_annees(r)) > 10)
    cols = {j: a for j, a in _annees(lignes[k]).items() if a >= ANNEE_MIN_APU}
    cote, sortie, rang = None, [], 0
    for r in lignes[k + 1 :]:
        r = list(r) + [None] * (max(cols) + 2)
        lib = str(r[1] or "").strip()
        if lib in ("DEPENSES", "RECETTES", "SOLDES"):
            cote = lib.lower()
            continue
        if not lib or cote is None or all(r[j] in (None, "") for j in cols):
            continue
        if lib.startswith("Milliards") or lib.startswith("Source"):
            break
        rang += 1
        for j, a in cols.items():
            sortie.append(
                {
                    "tableau": tableau,
                    "secteur": secteur,
                    "cote": cote,
                    "rang": rang,
                    "libelle": lib,
                    "code": _code_operation(lib),
                    "annee": a,
                    "valeur_milliards": _nombre(r[j]),
                }
            )
    for attendu in ("Total des dépenses", "Total des recettes", "Capacité (+) ou besoin (-) de financement (B9NF)"):
        if not any(x["libelle"] == attendu for x in sortie):
            raise ValueError(f"{tableau} : ligne {attendu!r} absente")
    return sortie


def lire_impots(lignes: list[list]) -> list[dict]:
    """Tableau 3.217 : une ligne par (rang, libellé, année), en milliards d'euros."""
    if not str(lignes[0][0] or "").startswith("3.217 Principaux impôts par catégorie"):
        raise ValueError(f"t_3217 : titre inattendu {lignes[0][0]!r}")
    k = next(i for i, r in enumerate(lignes) if len(_annees(r)) > 10)
    cols = {j: a for j, a in _annees(lignes[k]).items() if a >= ANNEE_MIN_APU}
    sortie, rang = [], 0
    for r in lignes[k + 1 :]:
        r = list(r) + [None] * (max(cols) + 2)
        lib = str(r[1] or "").rstrip()
        if lib.startswith("Milliards"):
            break
        if not lib.strip() or all(r[j] in (None, "") for j in cols):
            continue
        rang += 1
        for j, a in cols.items():
            v = r[j]
            sortie.append(
                {
                    "rang": rang,
                    "libelle": lib.strip(),
                    "niveau": len(lib) - len(lib.lstrip()),
                    "annee": a,
                    "valeur_milliards": None if str(v).strip() in ("N.D.", "nd") else _nombre(v),
                }
            )
    return sortie


def lire_fonctions(lignes: list[list], tableau: str, secteur: str) -> list[dict]:
    """Tableaux 3.301 à 3.306 : opération (STO) × fonction (COFOG) × année, en milliards d'euros."""
    if not str(lignes[0][0] or "").startswith(tableau.replace("T_", "").replace("3", "3.", 1)) or (
        f"({secteur})" not in str(lignes[0][0])
    ):
        raise ValueError(f"{tableau} : titre inattendu {lignes[0][0]!r}")
    k = next(i for i, r in enumerate(lignes) if len(_annees(r)) > 10)
    cols = {j: a for j, a in _annees(lignes[k]).items() if a >= ANNEE_MIN_APU}
    if [str(c) for c in lignes[k + 1][:3]] != ["STO", "Opération comptable", "EXPENDITURE"]:
        raise ValueError(f"{tableau} : en-tête des colonnes inattendu")
    sortie = []
    for r in lignes[k + 2 :]:
        r = list(r) + [None] * (max(cols) + 2)
        if not r[2] or not re.fullmatch(r"[A-Z0-9_]+", str(r[0] or "")):
            continue
        for j, a in cols.items():
            sortie.append(
                {
                    "tableau": tableau,
                    "secteur": secteur,
                    "operation": str(r[0]),
                    "fonction": str(r[2]),
                    "annee": a,
                    "valeur_milliards": _nombre(r[j]),
                }
            )
    return sortie


def _csv_insee(brut: bytes) -> list[dict]:
    try:
        texte = brut.decode("utf-8-sig")
    except UnicodeDecodeError:
        texte = brut.decode("latin-1")
    return list(csv.DictReader(io.StringIO(texte), delimiter=";"))


def lire_quantiles_salaires(brut: bytes) -> list[dict]:
    """EQTP08.csv : salaire net annuel en EQTP, ensemble des salariés (SEXE = E), moyenne et quantiles."""
    lignes = _csv_insee(brut)
    attendu = ["ANNEE1", "SEXE", "MOYENNE", "D1", "Q1", "D5", "Q3", "D9", "C95", "C99"]
    if not lignes or list(lignes[0])[: len(attendu)] != attendu:
        raise ValueError(f"EQTP08 : colonnes inattendues {list(lignes[0]) if lignes else None}")
    sortie = []
    for r in lignes:
        if r["SEXE"] != "E":
            continue
        for q in attendu[2:]:
            sortie.append({"annee": int(r["ANNEE1"]), "indicateur": q, "euros": _nombre(r[q])})
    return sortie


def lire_smic(brut: bytes) -> list[dict]:
    """SMIC35.csv : Smic (base 35 heures) par année : horaire, mensuel et annuel, brut et net."""
    lignes = _csv_insee(brut)
    attendu = ["ANNEE12", "DUREE", "SMICBH", "SMICBM", "SMICBA", "SMICNH", "SMICNM", "SMICNA"]
    if not lignes or list(lignes[0])[: len(attendu)] != attendu:
        raise ValueError(f"SMIC35 : colonnes inattendues {list(lignes[0]) if lignes else None}")
    return [{"annee": int(r["ANNEE12"]), "indicateur": k, "euros": _nombre(r[k])} for r in lignes for k in attendu[2:]]


def lire_centiles(lignes: list[list]) -> list[dict]:
    """ip2079, Tableau complémentaire 3 : centiles du salaire mensuel net en EQTP en 2024 (c5 à c99)."""
    titre = str(lignes[0][0] or "")
    m = re.search(r"en (\d{4}), par centile", titre)
    if not m or "salaires mensuels nets" not in titre:
        raise ValueError(f"ip2079 : titre inattendu {titre!r}")
    annee = int(m.group(1))
    sortie = []
    for r in lignes:
        if r and re.fullmatch(r"c\d{1,2}", str(r[0] or "").strip()):
            sortie.append({"annee": annee, "centile": int(str(r[0]).strip()[1:]), "euros_mensuels": _nombre(r[1])})
    if [x["centile"] for x in sortie] != list(range(5, 100)):
        raise ValueError("ip2079 : centiles 5 à 99 attendus")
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
            "Recettes observées, dépense typée par sous-secteur et dépense de chômage (macro.json, FIN-001)",
            "Tranches de salaire en multiples du Smic (macro.json, TRA-001)",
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
        "apu_comptes": [
            Colonne("tableau", "texte", "", "(fichier)", "t_3201 (APU), t_3202 (APUC), t_3205 (APUL), t_3212 (ASSO)."),
            Colonne("secteur", "texte", "", "(titre)", "S13, S1311, S1313 ou S1314."),
            Colonne("cote", "texte", "", "(section)", "depenses, recettes ou soldes."),
            Colonne("rang", "entier", "", "", "Rang de la ligne dans le tableau (lignes non vides)."),
            Colonne("libelle", "texte", "", "(colonne B)", "Libellé Insee de la ligne."),
            Colonne("code", "texte", "", "(libellé)", "Code SEC entre parenthèses en fin de libellé, sinon vide."),
            Colonne("annee", "entier", "année", "(en-tête)", "Année (2010 et après)."),
            Colonne("valeur_milliards", "reel", "milliards d'euros", "(cellule)", "Montant ; null si vide."),
        ],
        "impots": [
            Colonne("rang", "entier", "", "", "Rang de la ligne dans le tableau 3.217 (lignes non vides)."),
            Colonne("libelle", "texte", "", "(colonne B)", "Libellé Insee de la ligne."),
            Colonne("niveau", "entier", "", "(indentation)", "Nombre d'espaces en tête du libellé (0 : catégorie)."),
            Colonne("annee", "entier", "année", "(en-tête)", "Année (2010 et après)."),
            Colonne("valeur_milliards", "reel", "milliards d'euros", "(cellule)", "Montant ; null si vide ou N.D."),
        ],
        "apu_fonctions": [
            Colonne("tableau", "texte", "", "(fichier)", "T_3301 (APU), T_3302 (APUC), T_3305 (APUL), T_3306 (ASSO)."),
            Colonne("secteur", "texte", "", "(titre)", "S13, S1311, S1313 ou S1314."),
            Colonne("operation", "texte", "", "STO", "Opération (OTE, D1, P2, D62…)."),
            Colonne("fonction", "texte", "", "EXPENDITURE", "Fonction COFOG (GF01… ; _Z : total)."),
            Colonne("annee", "entier", "année", "(en-tête)", "Année (2010 et après)."),
            Colonne("valeur_milliards", "reel", "milliards d'euros", "(cellule)", "Montant ; null si vide."),
        ],
        "salaires_quantiles": [
            Colonne("annee", "entier", "année", "ANNEE1", "Année."),
            Colonne("indicateur", "texte", "", "(colonne)", "MOYENNE, D1, Q1, D5, Q3, D9, C95, C99."),
            Colonne("euros", "reel", "euros", "(cellule)", "Salaire net annuel en EQTP, secteur privé, ensemble."),
        ],
        "smic": [
            Colonne("annee", "entier", "année", "ANNEE12", "Année."),
            Colonne("indicateur", "texte", "", "(colonne)", "SMICBH, SMICBM, SMICBA, SMICNH, SMICNM, SMICNA."),
            Colonne("euros", "reel", "euros", "(cellule)", "Smic (35 heures), moyenne annuelle publiée."),
        ],
        "salaires_centiles": [
            Colonne("annee", "entier", "année", "(titre)", "Année (2024)."),
            Colonne("centile", "entier", "", "Centile", "Centile 5 à 99."),
            Colonne("euros_mensuels", "reel", "euros", "Salaire net", "Salaire mensuel net en EQTP au centile."),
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

        def feuille(fichier, nom=None):
            brut = (self.cache_dir / fichier).read_bytes()
            nom = nom or xlsx.sheet_names(io.BytesIO(brut))[-1]
            return list(xlsx.read_rows(io.BytesIO(brut), nom))

        apu = [x for t, sec in TABLEAUX_APU.items() for x in lire_apu(feuille(f"{t}_fr.xlsx"), t, sec)]
        impots = lire_impots(feuille("t_3217_fr.xlsx"))
        fonctions = [
            x for t, sec in TABLEAUX_FONCTIONS.items() for x in lire_fonctions(feuille(f"{t}_fr.xlsx", t), t, sec)
        ]
        quantiles = lire_quantiles_salaires((self.cache_dir / "SL2023_EQTP08.csv").read_bytes())
        smic = lire_smic((self.cache_dir / "SL2023_SMIC35.csv").read_bytes())
        centiles = lire_centiles(feuille("ip2079.xlsx", "Tableau complémentaire 3"))
        print(
            f"    patrimoine {len(patrimoine)} cellules, actifs {len(actifs)} années, budget {len(budget)} lignes, "
            f"APU {len(apu)}, impôts {len(impots)}, fonctions {len(fonctions)}, salaires {len(quantiles)} + "
            f"{len(centiles)} centiles"
        )
        return Resultat(
            tables={
                "patrimoine": patrimoine,
                "population_active": actifs,
                "budget_famille": budget,
                "apu_comptes": apu,
                "impots": impots,
                "apu_fonctions": fonctions,
                "salaires_quantiles": quantiles,
                "smic": smic,
                "salaires_centiles": centiles,
            },
            millesime="Comptes de patrimoine 2025 et comptes des APU 2025 (base 2020) ; projection de population "
            "active 2022 ; Budget de famille 2017 ; salaires du privé 2024 (base Tous salariés)",
            fichiers=list(FICHIERS),
            notes=[
                "Patrimoine de 2012 lu dans le membre T_8200_2012.xlsx de l'archive 1959-2019 "
                "(rétropolation base 2020).",
                "Projection de population active antérieure à la réforme des retraites de 2023.",
            ],
        )
