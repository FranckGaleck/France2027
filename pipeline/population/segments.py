"""Segments de population (J1-B0) : colonne `segment` de menages.json, dérivée des colonnes existantes.

Définitions et règles d'appartenance : segments.yaml (versionné). Aucun tirage, aucun poids : le segment d'un
foyer est une fonction déterministe de ses colonnes de FIS-001, de son territoire et de son dixième de RFR par
part aux bornes publiées (celles de la marge 6). RFR et parts viennent de fiscal.py (équations 1 à 7 de
FIS-001), sans impôt. Méthode : pipeline/population/README.md, section « Segments ».
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import yaml

from .construction import dixiemes
from .fiscal import SITUATIONS, Legislation, parts_en_quarts, revenus

ICI = Path(__file__).resolve().parent
DEFINITIONS = ICI / "segments.yaml"

# Domaine fermé de chaque variable dérivée (vérification exhaustive de la partition).
DOMAINE = {
    "source_principale": ("salaires", "pensions", "autres"),
    "foyer": ("seul", "couple"),
    "enfants": tuple(range(0, 13)),
    "territoire": ("ile_de_france", "autres_regions", "outre_mer"),
    "dixieme": tuple(range(1, 11)),
}
NUMERIQUES = ("enfants", "dixieme")
DERNIER_DIXIEME = 10
MARIE_PACSE = SITUATIONS.index("marie_pacse")


@dataclass(frozen=True)
class Segment:
    id: str
    nom: str
    regle: str
    conditions: dict
    couvert_r1: bool
    motif_r1: str | None

    def contient(self, v: dict[str, np.ndarray]) -> np.ndarray:
        """Masque des foyers qui satisfont toutes les conditions (variables dérivées `v`)."""
        n = len(next(iter(v.values())))
        m = np.ones(n, dtype=bool)
        for var, cond in self.conditions.items():
            x = v[var]
            if isinstance(cond, dict):
                m &= (x >= int(cond["min"])) & (x <= int(cond["max"]))
            else:
                m &= np.isin(x, np.array(cond, dtype=x.dtype))
        return m

    def critere_dernier_dixieme(self) -> bool:
        """Vrai si la définition a un critère de dixième qui atteint le dernier dixième (règle D2, point 1)."""
        d = self.conditions.get("dixieme")
        return d is not None and int(d["max"]) >= DERNIER_DIXIEME


@dataclass(frozen=True)
class Definitions:
    segments: list[Segment]
    ile_de_france: list[str]
    lisibilite: dict
    seuil_r1: float

    @property
    def ids(self) -> list[str]:
        return [s.id for s in self.segments]


def charger(chemin: Path = DEFINITIONS) -> Definitions:
    doc = yaml.safe_load(Path(chemin).read_text(encoding="utf-8"))
    segs = []
    champs = {"id", "nom", "regle", "conditions", "couvert_r1", "motif_r1", "fusion", "note"}
    for x in doc["segments"]:
        if not set(x) <= champs or not {"id", "nom", "regle", "conditions", "couvert_r1"} <= set(x):
            raise ValueError(f"segment {x.get('id')} : champs attendus {sorted(champs)}")
        if bool(x["couvert_r1"]) != bool(x.get("motif_r1")):
            raise ValueError(f"segment {x['id']} : motif_r1 requis si et seulement si couvert_r1")
        conds = x["conditions"]
        for var, cond in conds.items():
            if var not in DOMAINE:
                raise ValueError(f"segment {x['id']} : variable inconnue {var}")
            if var in NUMERIQUES:
                if not (isinstance(cond, dict) and set(cond) == {"min", "max"} and cond["min"] <= cond["max"]):
                    raise ValueError(f"segment {x['id']} : {var} attend {{min, max}}")
            elif not (isinstance(cond, list) and cond and all(c in DOMAINE[var] for c in cond)):
                raise ValueError(f"segment {x['id']} : valeurs de {var} hors domaine")
        segs.append(
            Segment(
                id=str(x["id"]),
                nom=str(x["nom"]),
                regle=str(x["regle"]),
                conditions=conds,
                couvert_r1=bool(x["couvert_r1"]),
                motif_r1=x.get("motif_r1"),
            )
        )
    ids = [s.id for s in segs]
    if len(set(ids)) != len(ids):
        raise ValueError("identifiants de segments en double")
    return Definitions(
        segments=segs,
        ile_de_france=list(doc["variables"]["territoire"]["ile_de_france"]),
        lisibilite=doc["lisibilite"],
        seuil_r1=float(doc["r1"]["seuil_part_dernier_dixieme"]),
    )


# ----------------------------------------------------------------------------------- variables dérivées


def source_principale(salaires: np.ndarray, pensions: np.ndarray, autres: np.ndarray) -> np.ndarray:
    """salaires, pensions ou autres : le plus grand montant ; égalités dans cet ordre ; un montant nul ne
    l'emporte jamais (sans salaire ni pension : « autres »)."""
    s, p, a = (np.asarray(x, dtype=np.int64) for x in (salaires, pensions, autres))
    return np.where(
        (s > 0) & (s >= p) & (s >= a), "salaires", np.where((p > 0) & (p >= a), "pensions", "autres")
    ).astype(object)


def variables(
    foyers: dict, territoire_foyer: list[str], outre_mer: dict[str, bool], leg: Legislation, bornes: list[int], idf
) -> dict[str, np.ndarray]:
    """Variables dérivées par foyer, depuis les colonnes de `foyers` (table `foyers` de menages.json)."""

    def a(k):
        return np.asarray(foyers[k], dtype=np.int64)

    sit = np.array([SITUATIONS.index(s) for s in foyers["situation_familiale"]])
    enfants = a("nb_enfants_charge")
    t = np.asarray(foyers["parent_isole"], dtype=bool)
    l_ = np.asarray(foyers["ancien_parent_isole"], dtype=bool)
    s1, s2, p1, p2 = (
        a(k)
        for k in (
            "salaires_declarant1_euros",
            "salaires_declarant2_euros",
            "pensions_declarant1_euros",
            "pensions_declarant2_euros",
        )
    )
    x, c, comp = a("autres_revenus_nets_euros"), a("charges_deductibles_euros"), a("complement_rfr_euros")
    _, rfr = revenus(s1, s2, p1, p2, x, c, a("nb_declarants_65_ans_ou_plus"), comp, leg)
    quarts = parts_en_quarts(sit, enfants, t, l_, leg)
    terr = np.array(
        [
            "outre_mer" if outre_mer[tid] else "ile_de_france" if tid in idf else "autres_regions"
            for tid in territoire_foyer
        ],
        dtype=object,
    )
    return {
        "source_principale": source_principale(s1 + s2, p1 + p2, np.maximum(x, 0) + comp),
        "foyer": np.where(sit == MARIE_PACSE, "couple", "seul").astype(object),
        "enfants": enfants,
        "territoire": terr,
        "dixieme": dixiemes(rfr, quarts, bornes).astype(np.int64),
    }


def attribuer(defs: Definitions, v: dict[str, np.ndarray]) -> np.ndarray:
    """Indice (dans defs.segments) du segment de chaque foyer ; erreur si un foyer n'a pas exactement un segment."""
    masques = np.array([s.contient(v) for s in defs.segments])
    nb = masques.sum(axis=0)
    if np.any(nb != 1):
        i = int(np.argmax(nb != 1))
        raise ValueError(f"foyer d'indice {i} dans {int(nb[i])} segments : { ({k: x[i] for k, x in v.items()}) }")
    return np.argmax(masques, axis=0)


def verifier_partition(defs: Definitions) -> list[str]:
    """Chaque combinaison du domaine des variables dérivées tombe dans un et un seul segment."""
    noms = list(DOMAINE)
    combis = list(itertools.product(*(DOMAINE[k] for k in noms)))
    v = {}
    for j, k in enumerate(noms):
        col = [c[j] for c in combis]
        v[k] = np.array(col, dtype=np.int64) if k in NUMERIQUES else np.array(col, dtype=object)
    nb = np.array([s.contient(v) for s in defs.segments]).sum(axis=0)
    return [f"{dict(zip(noms, combis[i], strict=True))} : {int(nb[i])} segments" for i in np.flatnonzero(nb != 1)]


def depuis_document(
    doc: dict, territoires: list[dict], leg: Legislation, bornes: list[int], defs: Definitions | None = None
) -> tuple[list[str], np.ndarray]:
    """Segments (identifiants, dans l'ordre des foyers) et dixième de chaque foyer d'un document menages.json."""
    d = defs or charger()
    om = {t["id"]: bool(t["outre_mer"]) for t in territoires}
    terr = [doc["menages"]["territoire"][m] for m in doc["foyers"]["menage"]]
    v = variables(doc["foyers"], terr, om, leg, bornes, set(d.ile_de_france))
    idx = attribuer(d, v)
    return [d.segments[i].id for i in idx], v["dixieme"]


# ------------------------------------------------------------------------------------------- mesures


@dataclass
class Mesure:
    foyers: int  # foyers synthétiques (non pondéré)
    representes: float  # Σ poids
    part: float  # Σ poids / Σ poids de la population
    kish: float  # (Σw)² / Σw²
    part_dernier_dixieme: float  # part pondérée des foyers du segment au dixième 10


def mesurer(defs: Definitions, segment: list[str], dixieme: np.ndarray, poids) -> dict[str, Mesure]:
    w = np.asarray(poids, dtype=np.float64)
    seg = np.asarray(segment, dtype=object)
    sw = float(w.sum())
    out = {}
    for s in defs.segments:
        m = seg == s.id
        ww = w[m]
        tot = float(ww.sum())
        out[s.id] = Mesure(
            foyers=int(m.sum()),
            representes=tot,
            part=tot / sw,
            kish=tot**2 / float(ww @ ww) if m.any() else 0.0,
            part_dernier_dixieme=float(w[m & (dixieme == DERNIER_DIXIEME)].sum()) / tot if tot > 0 else 0.0,
        )
    return out


def couvert_r1_calcule(s: Segment, part_dernier_dixieme: float, seuil: float) -> bool:
    """Règle D2 de la revue de neutralité : critère de revenu au dernier dixième, ou plus de la moitié des
    foyers (en poids) dans ce dixième."""
    return s.critere_dernier_dixieme() or part_dernier_dixieme > seuil


def lisible(defs: Definitions, m: Mesure) -> bool:
    li = defs.lisibilite
    return m.foyers >= int(li["foyers_synthetiques_min"]) and m.kish >= float(li["kish_min"])


# ------------------------------------------------------------------------------------------- rapport


def _nb(x: float, ch: int = 0) -> str:
    return f"{x:,.{ch}f}".replace(",", " ").replace(".", ",")


def rapport_markdown(
    defs: Definitions, graine1: dict[str, Mesure], ensemble: dict[str, list[Mesure]] | None, sha256: str
) -> str:
    """Tableau des segments : règle, effectifs (graine 1 et dispersion sur l'ensemble), part du dernier dixième,
    couverture par R1 ; lisibilité et cohérence de R1 vérifiées sur chaque graine de l'ensemble."""
    ens = ensemble or {k: [v] for k, v in graine1.items()}
    n = len(next(iter(ens.values())))
    li = defs.lisibilite
    l_ = [
        "# Segments de population : effectifs et part du dernier dixième",
        "",
        "Produit par `uv run python -m pipeline population` (data-scientist, J1-B0) ; ne pas éditer à la main.",
        f"Population : `data/jeu/menages.json` (graine 1), sha256 `{sha256}`. Définitions :",
        "`pipeline/population/segments.yaml` ; méthode : `pipeline/population/README.md`, section « Segments ».",
        "",
        "Le segment est **dérivé** des colonnes existantes (source principale de revenu, composition du foyer,",
        "territoire, dixième national de RFR par part aux bornes publiées de PAR_003) : aucun tirage, aucune",
        "repondération ; poids, RFR et parts sont ceux de la population calée. Aucun impôt n'est calculé.",
        "",
        f"Dispersion : graines 1 à {n} de la population (même construction que l'ensemble d'IR-REC). « Part » :",
        "Σ poids du segment / Σ poids. « Kish min » : plus petit effectif équivalent (Σw)² / Σw² sur les graines.",
        "« Dernier dixième » : part pondérée des foyers du segment dont le RFR par part est au moins 35 880 €.",
        "",
        "| # | Segment | Règle | Foyers synthétiques, graine 1 [min ; max] | Foyers représentés, graine 1 (millions)"
        " | Part, graine 1 [q10 ; q90] | Kish min | Dernier dixième, graine 1 (médiane ; max) | R1 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    illisibles, ecarts_r1 = [], []
    for k, s in enumerate(defs.segments, 1):
        m1, ms = graine1[s.id], ens[s.id]
        nf = [m.foyers for m in ms]
        parts = np.array([m.part for m in ms])
        d10 = np.array([m.part_dernier_dixieme for m in ms])
        kmin = min(m.kish for m in ms)
        if not all(lisible(defs, m) for m in ms):
            illisibles.append(s.id)
        if any(couvert_r1_calcule(s, m.part_dernier_dixieme, defs.seuil_r1) != s.couvert_r1 for m in ms):
            ecarts_r1.append(s.id)
        r1 = f"oui ({s.motif_r1})" if s.couvert_r1 else "non"
        l_.append(
            f"| {k} | {s.nom} (`{s.id}`) | {s.regle} | {m1.foyers} [{min(nf)} ; {max(nf)}] | "
            f"{_nb(m1.representes / 1e6, 2)} | {_nb(100 * m1.part, 2)} % "
            f"[{_nb(100 * np.quantile(parts, 0.1), 2)} ; {_nb(100 * np.quantile(parts, 0.9), 2)}] | {_nb(kmin)} | "
            f"{_nb(100 * m1.part_dernier_dixieme, 1)} % ({_nb(100 * np.median(d10), 1)} ; {_nb(100 * d10.max(), 1)}) "
            f"| {r1} |"
        )
    tot1 = sum(m.foyers for m in graine1.values())
    rep1 = sum(m.representes for m in graine1.values())
    couverts = [s for s in defs.segments if s.couvert_r1]
    part_couverte = np.array([sum(ens[s.id][g].part for s in couverts) for g in range(n)])
    l_ += [
        "",
        f"Total, graine 1 : {tot1} foyers synthétiques, {_nb(rep1 / 1e6, 3)} millions de foyers représentés",
        f"(partition : chaque foyer est dans un et un seul segment). Segments couverts par R1 : {len(couverts)} sur",
        f"{len(defs.segments)}, {_nb(100 * part_couverte[0], 2)} % des foyers représentés à la graine 1 (médiane "
        f"{_nb(100 * float(np.median(part_couverte)), 2)} %).",
        "",
        f"**Lisibilité** (au moins {li['foyers_synthetiques_min']} foyers synthétiques et un effectif de Kish d'au",
        f"moins {li['kish_min']} sur chaque graine) : "
        + (
            "tous les segments, sur toutes les graines."
            if not illisibles
            else "ÉCHEC pour " + ", ".join(illisibles) + "."
        ),
        "",
        "**Couverture par R1** (revue de neutralité, D2 : critère de revenu au dernier dixième, ou plus de",
        f"{_nb(100 * defs.seuil_r1)} % des foyers en poids dans ce dixième) : "
        + (
            "le champ `couvert_r1` de segments.yaml égale la règle sur chaque graine."
            if not ecarts_r1
            else "ÉCHEC, champ `couvert_r1` différent de la règle pour " + ", ".join(ecarts_r1) + "."
        ),
        "",
    ]
    return "\n".join(l_)
