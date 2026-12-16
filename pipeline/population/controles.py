"""Relevés et contrôles hors impôt de la structure a priori (corrections C2 à C4 du diagnostic d'IR-REC).

Deux copies hors ligne de validation/donnees/ (docs/DATA_CONTRACTS.md, « Données de validation ») :
- decl2042_cases.json : montants et nombres de déclarations des cases de la déclaration n° 2042, rangées
  dans les groupes S1 à E1 de l'annexe docs/mecanismes/annexes/FIS-001-rfr.md (éléments du RFR hors revenu
  imposé au barème). Avec les coefficients de l'annexe (structure_a_priori.yaml, complement_rfr), ils
  donnent le complément de RFR à répartir et son relevé de contrôle ;
- par003_rfr_dixiemes.json : bornes, parts moyennes et RFR moyen par part des dixièmes nationaux de RFR
  par part, du dernier centième et du dernier millième (PAR_003).

Ces grandeurs sont de la **structure a priori contrôlée**, jamais des marges de calage (ADR 0002,
décisions 13 et 14) ; aucune grandeur d'impôt n'est lue ni calculée ici.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .marges import Marges


def _document(dossier: Path, nom: str) -> dict:
    p = Path(dossier) / f"{nom}.json"
    if not p.exists():
        raise FileNotFoundError(f"{p} absent : lancer `uv run python -m pipeline validation`")
    doc = json.loads(p.read_text(encoding="utf-8"))
    if doc.get("format") != f"france2027.validation.{nom}" or doc.get("version_format") != 1:
        raise ValueError(f"{p} : format inattendu")
    return doc


# ------------------------------------------------------------------------------- complément de RFR

# Cases des revenus du capital éligibles au PFU (contrôle du sommet pré-enregistré,
# validation/preenregistrement/IR-REC-sommet.md, § 1) : dividendes, revenus fixes, plus-values mobilières.
CASES_SOMMET = ("2DC", "2TR", "3VG", "3UA")


@dataclass
class Poste:
    """Poste du complément de RFR : un ou plusieurs groupes de l'annexe, répartis selon leur nature."""

    nom: str
    groupes: list[str]
    nature: str  # salaires, pensions ou autres (part des non-résidents retirée)
    dans_salaires_ircom: bool  # compris dans les salaires d'IRCOM (marge 4), en montant déclaré
    declare_national: float  # euros déclarés, non-résidents compris
    rfr_national: float  # euros retenus dans le RFR (coefficients de l'annexe), non-résidents compris
    foyers_national: float  # déclarations des cases de présence, non-résidents compris
    part_non_residents: float
    regle: dict  # règle de répartition (structure_a_priori.yaml)
    # Montant déclaré des cases 2DC, 2TR, 3VG et 3UA parmi les groupes du poste (national) : numérateur de
    # α_p du contrôle du sommet (validation/preenregistrement/IR-REC-sommet.md, § 5, point 6).
    quatre_cases_national: float = 0.0

    @property
    def alpha(self) -> float:
        """α_p : part des cases 2DC, 2TR, 3VG et 3UA dans le montant retenu du poste (IR-REC-sommet, § 5)."""
        return self.quatre_cases_national / self.rfr_national if self.rfr_national > 0 else 0.0

    @property
    def rfr_residents(self) -> float:
        return self.rfr_national * (1.0 - self.part_non_residents)

    @property
    def declare_residents(self) -> float:
        return self.declare_national * (1.0 - self.part_non_residents)

    @property
    def coefficient(self) -> float:
        """Montant retenu dans le RFR par euro déclaré."""
        return self.rfr_national / self.declare_national if self.declare_national > 0 else 1.0


def _coefficient(coefs: dict, groupe: str, case: str) -> float:
    c = coefs.get(groupe, 1.0)
    if isinstance(c, dict):
        if case not in c:
            raise ValueError(f"coefficient de la case {case} (groupe {groupe}) absent de complement_rfr")
        return float(c[case])
    return float(c)


def postes_complement(dossier: Path, structure: dict, m: Marges) -> list[Poste]:
    """Postes du complément de RFR, montants et nombres lus dans decl2042_cases.json."""
    lignes = _document(dossier, "decl2042_cases")["lignes"]
    hc = structure["hypotheses"]["complement_rfr"]
    coefs = hc["coefficients"]
    par_groupe: dict[str, list[dict]] = {}
    for x in lignes:
        par_groupe.setdefault(x["groupe"], []).append(x)
    annexe = {g for g in par_groupe if len(g) == 2 and g[0] in "SPKVICE" and g[1].isdigit()}
    vus: set[str] = set()
    postes = []
    nr = {
        "salaires": m.part_non_residents("salaires"),
        "pensions": m.part_non_residents("pensions"),
        "autres": m.part_non_residents("rfr"),
    }
    for nom, regle in hc["postes"].items():
        groupes = list(regle["groupes"])
        if any(g not in par_groupe for g in groupes) or vus & set(groupes):
            raise ValueError(f"poste {nom} : groupe inconnu ou déjà pris ({groupes})")
        vus |= set(groupes)
        cases = [x for g in groupes for x in par_groupe[g]]
        declare = float(sum(x["montant"] for x in cases))
        rfr = float(sum(x["montant"] * _coefficient(coefs, x["groupe"], x["case"]) for x in cases))
        quatre = float(sum(x["montant"] for x in cases if x["case"] in CASES_SOMMET))
        presence = regle.get("cases_presence")
        if presence == "groupes":
            foyers = float(sum(x["nombre"] for x in cases))
        elif presence:
            trouvees = [x for x in lignes if x["case"] in presence]
            if len(trouvees) != len(presence):
                raise ValueError(f"poste {nom} : cases de présence introuvables ({presence})")
            foyers = float(sum(x["nombre"] for x in trouvees))
        else:
            foyers = 0.0
        postes.append(
            Poste(
                nom=nom,
                groupes=groupes,
                nature=regle["nature"],
                dans_salaires_ircom=bool(regle.get("dans_salaires_ircom", False)),
                declare_national=declare,
                rfr_national=rfr,
                foyers_national=foyers,
                part_non_residents=nr[regle["nature"]],
                regle=regle,
                quatre_cases_national=quatre,
            )
        )
    if vus != annexe:
        raise ValueError(f"groupes de l'annexe sans poste : {sorted(annexe - vus)}")
    return postes


def montant_groupe(dossier: Path, groupe: str) -> float:
    """Somme des montants déclarés d'un groupe de decl2042_cases.json (national, non-résidents compris)."""
    lignes = [x for x in _document(dossier, "decl2042_cases")["lignes"] if x["groupe"] == groupe]
    if not lignes:
        raise ValueError(f"groupe {groupe} absent de decl2042_cases.json")
    return float(sum(x["montant"] for x in lignes))


# ---------------------------------------------------------------------------------- RFR par part


@dataclass
class Dixieme:
    ligne: str
    borne_inferieure: float | None  # euros de RFR par part
    borne_superieure: float | None
    parts: float
    rfr_par_part: float  # euros


def dixiemes_publies(dossier: Path) -> dict[str, Dixieme]:
    out = {}
    for x in _document(dossier, "par003_rfr_dixiemes")["lignes"]:
        bi, bs = x["borne_inferieure_keuros"], x["borne_superieure_keuros"]
        out[str(x["ligne"])] = Dixieme(
            ligne=str(x["ligne"]),
            borne_inferieure=None if bi is None else 1000.0 * bi,
            borne_superieure=None if bs is None else 1000.0 * bs,
            parts=float(x["parts_moyen"]),
            rfr_par_part=1000.0 * float(x["rfr_moyen_par_part_keuros"]),
        )
    if [str(k) for k in range(1, 11)] != [k for k in out if k.isdigit()]:
        raise ValueError("par003_rfr_dixiemes.json : dixièmes 1 à 10 attendus")
    return out


def _deciles_effectif_egal(rpp: np.ndarray, w: np.ndarray) -> np.ndarray:
    """Dixième (1 à 10) à effectif pondéré égal : rang selon le RFR par part, poids cumulé au milieu du foyer."""
    ordre = np.lexsort((np.arange(len(rpp)), rpp))
    cum = np.cumsum(w[ordre]) - 0.5 * w[ordre]
    d = np.empty(len(rpp), dtype=np.int64)
    d[ordre] = np.minimum(10, 1 + np.floor(10.0 * cum / float(w.sum())).astype(np.int64))
    return d


@dataclass
class Controle:
    code: str  # C2, C3 ou C4
    libelle: str
    releve: float
    modele: float
    tolerance: str
    dans_tolerance: bool
    unite: str  # « Md€ », « % », « k€ », « parts »
    basse: float  # fourchette de la tolérance, dans l'unité du modèle (règle de verdict sur l'ensemble)
    haute: float


def mesurer(
    w: np.ndarray,
    rfr: np.ndarray,
    quarts: np.ndarray,
    complement: np.ndarray,
    salaires_ircom: np.ndarray,
    territoire: np.ndarray,
    m: Marges,
    postes: list[Poste],
    publies: dict[str, Dixieme],
) -> list[Controle]:
    """Contrôles hors impôt des corrections C2 à C4 sur une population calée (poids w)."""
    w = np.asarray(w, dtype=np.float64)
    rfr = np.asarray(rfr, dtype=np.float64)
    parts = np.asarray(quarts, dtype=np.float64) / 4.0
    rpp = rfr / parts
    sw = float(w.sum())
    out: list[Controle] = []

    # C2 : complément de RFR (résidents) et salaires d'IRCOM par territoire (marge 4).
    releve = sum(p.rfr_residents for p in postes)
    modele = float(w @ complement)
    ec = modele / releve - 1.0
    out.append(
        Controle(
            "C2",
            "complément de RFR, résidents (Σ poids × complément)",
            releve / 1e9,
            modele / 1e9,
            "± 2 %",
            abs(ec) <= 0.02,
            "Md€",
            0.98 * releve / 1e9,
            1.02 * releve / 1e9,
        )
    )
    pire = 0.0
    for ti, tot in enumerate(m.totaux):
        v = float(w @ (salaires_ircom * (territoire == ti)))
        if abs(v / tot.salaires - 1.0) >= abs(pire):
            pire = v / tot.salaires - 1.0
    tol4 = m.tolerances[4]
    out.append(
        Controle(
            "C2",
            "salaires imposables + S1 + S2 + S4 + S5 : écart maximal à IRCOM par territoire (marge 4)",
            0.0,
            100.0 * pire,
            f"± {100 * tol4:.0f} %",
            abs(pire) <= tol4,
            "%",
            -100.0 * tol4,
            100.0 * tol4,
        )
    )

    # C3 : effectifs aux bornes publiées ; RFR moyen par part des dixièmes à effectif égal.
    for k in range(1, 11):
        d = publies[str(k)]
        dedans = np.ones(len(w), dtype=bool)
        if d.borne_inferieure is not None:
            dedans &= rpp > d.borne_inferieure
        if d.borne_superieure is not None:
            dedans &= rpp <= d.borne_superieure
        part = float(w[dedans].sum()) / sw
        out.append(
            Controle(
                "C3",
                f"effectif du dixième {k} aux bornes publiées",
                10.0,
                100.0 * part,
                "10 % ± 1 point",
                abs(part - 0.10) <= 0.01,
                "%",
                9.0,
                11.0,
            )
        )
    dec = _deciles_effectif_egal(rpp, w)
    for k in range(1, 11):
        d = publies[str(k)]
        dedans = dec == k
        v = float(w[dedans] @ rfr[dedans]) / float(w[dedans] @ parts[dedans])
        out.append(
            Controle(
                "C3",
                f"RFR moyen par part du dixième {k} (effectif égal)",
                d.rfr_par_part / 1e3,
                v / 1e3,
                "± 3 %",
                abs(v / d.rfr_par_part - 1.0) <= 0.03,
                "k€",
                0.97 * d.rfr_par_part / 1e3,
                1.03 * d.rfr_par_part / 1e3,
            )
        )

    # C4 : parts moyennes du dernier centième et du dernier millième (bornes publiées).
    for cle, nom in (("dernier_centieme", "dernier centième"), ("dernier_millieme", "dernier millième")):
        d = publies[cle]
        dedans = rpp > d.borne_inferieure
        v = float(w[dedans] @ parts[dedans]) / float(w[dedans].sum())
        out.append(
            Controle(
                "C4",
                f"parts moyennes du {nom} (RFR par part > {d.borne_inferieure / 1e3:.2f} k€)".replace(".", ","),
                d.parts,
                v,
                "± 5 %",
                abs(v / d.parts - 1.0) <= 0.05,
                "parts",
                0.95 * d.parts,
                1.05 * d.parts,
            )
        )
    return out


def informations(
    w: np.ndarray, rfr: np.ndarray, quarts: np.ndarray, complement: np.ndarray, publies: dict[str, Dixieme]
) -> dict[str, float]:
    """Grandeurs hors impôt affichées sans tolérance (effectifs et RFR par part au sommet, part du complément)."""
    w = np.asarray(w, dtype=np.float64)
    rfr = np.asarray(rfr, dtype=np.float64)
    parts = np.asarray(quarts, dtype=np.float64) / 4.0
    rpp = rfr / parts
    sw = float(w.sum())
    out = {}
    for cle, nom in (("dernier_centieme", "centième"), ("dernier_millieme", "millième")):
        d = publies[cle]
        dedans = rpp > d.borne_inferieure
        out[f"effectif du dernier {nom} aux bornes publiées (%)"] = 100.0 * float(w[dedans].sum()) / sw
        out[f"RFR moyen par part du dernier {nom} (k€ ; publié {d.rfr_par_part / 1e3:.2f})".replace(".", ",")] = (
            float(w[dedans] @ rfr[dedans]) / float(w[dedans] @ parts[dedans]) / 1e3
        )
        out[f"part du complément dans le RFR du dernier {nom} (%)"] = (
            100.0 * float(w[dedans] @ complement[dedans]) / float(w[dedans] @ rfr[dedans])
        )
    out["foyers à RFR nul (%)"] = 100.0 * float(w[rfr == 0].sum()) / sw
    out["foyers à RFR inférieur à 1 000 € (%)"] = 100.0 * float(w[rfr < 1000].sum()) / sw
    return out


# ------------------------------------------------------------------------- contrôle du sommet (S)


@dataclass
class Sommet:
    """Part S des cases 2DC, 2TR, 3VG, 3UA dans le RFR du groupe G1 (IR-REC-sommet.md, § 5)."""

    s: float  # numérateur / dénominateur
    alpha_moyen: float  # ᾱ : numérateur / Σ_G1 f w Σ_{p : α_p > 0} m_p (fixe la borne basse, § 4)
    foyers: int  # foyers synthétiques de G1 (le dernier compté même s'il n'entre que pour une fraction)
    foyers_representes: float  # Σ_G1 f w


def part_sommet(
    w: np.ndarray,
    rfr: np.ndarray,
    quarts: np.ndarray,
    ids: np.ndarray,
    montants: dict[str, np.ndarray],
    alphas: dict[str, float],
    seuil: float = 0.001,
) -> Sommet:
    """Règle de mesure du § 5 de validation/preenregistrement/IR-REC-sommet.md, points 4 à 8.

    Classement par RFR par part décroissant, puis identifiant croissant ; G1 = premiers foyers jusqu'à ce que
    Σ w N atteigne `seuil` × Σ w N, le foyer qui franchit le seuil n'entrant que pour la fraction de parts
    qui manque. Numérateur Σ f w Σ_p α_p m_p ; dénominateur Σ f w RFR. Aucune grandeur d'impôt n'est lue.
    """
    w = np.asarray(w, dtype=np.float64)
    rfr = np.asarray(rfr, dtype=np.float64)
    parts = np.asarray(quarts, dtype=np.float64) / 4.0
    q = rfr / parts
    ordre = np.lexsort((np.asarray(ids), -q))
    wn = (w * parts)[ordre]
    seuil_abs = seuil * float(wn.sum())
    avant = np.cumsum(wn) - wn
    f_ord = np.clip((seuil_abs - avant) / wn, 0.0, 1.0)
    f = np.zeros(len(w))
    f[ordre] = f_ord
    fw = f * w
    a = sum((alphas.get(k, 0.0) * np.asarray(v, dtype=np.float64) for k, v in montants.items()), np.zeros(len(w)))
    m_pos = sum(
        (np.asarray(v, dtype=np.float64) for k, v in montants.items() if alphas.get(k, 0.0) > 0), np.zeros(len(w))
    )
    num = float(fw @ a)
    return Sommet(
        s=num / float(fw @ rfr),
        alpha_moyen=num / float(fw @ m_pos) if float(fw @ m_pos) > 0 else 0.0,
        foyers=int(np.count_nonzero(f > 0)),
        foyers_representes=float(fw.sum()),
    )
