"""Revenu imposable, revenu fiscal de référence et parts de FIS-001 (équations 1 à 7), en entiers exacts.

# mecanisme: FIS-001

Sous-ensemble de la fiche docs/mecanismes/FIS-001.md nécessaire au calage de la population : les
marges d'IR-REC classent les foyers par `revenu_fiscal_reference_euros` et par
`revenu_fiscal_reference_euros / parts_fiscales`, deux sorties de FIS-001. Tant que le moteur ne calcule pas
FIS-001 (T12), ces sorties sont recalculées ici ; **l'impôt n'est jamais calculé** (il n'entre pas dans le
calage, ADR 0002-D3). Arithmétique entière (ADR 0003-A1) : montants en euros entiers, taux en
dix-millièmes, parts en quarts ; l'arrondi légal (`arr`, la fraction 0,50 comptant pour 1) s'applique à la
valeur rationnelle exacte. Les paramètres sont lus dans data/jeu/params.json, jamais écrits ici.

Fonctions vectorisées (tableaux numpy int64) : une population de 5 000 foyers se traite d'un bloc.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

SITUATIONS = ("celibataire", "marie_pacse", "divorce_separe", "veuf")
CELIBATAIRE, MARIE, DIVORCE, VEUF = range(4)
ZONES = ("metropole", "guadeloupe_martinique_reunion", "guyane_mayotte")

_IDS = {
    "taux_sal": "fiscal.ir.abattement_salaires.taux",
    "min_sal": "fiscal.ir.abattement_salaires.minimum",
    "plaf_sal": "fiscal.ir.abattement_salaires.plafond",
    "taux_pen": "fiscal.ir.abattement_pensions.taux",
    "min_pen": "fiscal.ir.abattement_pensions.minimum",
    "plaf_pen": "fiscal.ir.abattement_pensions.plafond",
    "g1": "fiscal.ir.abattement_age.seuil_1",
    "m1": "fiscal.ir.abattement_age.montant_1",
    "g2": "fiscal.ir.abattement_age.seuil_2",
    "m2": "fiscal.ir.abattement_age.montant_2",
    "n_s": "fiscal.ir.qf.parts_base_personne_seule",
    "n_c": "fiscal.ir.qf.parts_base_couple",
    "m12": "fiscal.ir.qf.majoration_enfant_rang_1_2",
    "m3": "fiscal.ir.qf.majoration_enfant_rang_3_plus",
    "m_t": "fiscal.ir.qf.majoration_parent_isole",
    "m_l": "fiscal.ir.qf.majoration_ancien_parent_isole",
}


def _quantifier(x: float, q: int, nom: str) -> int:
    k = round(x * q)
    if abs(x * q - k) > 1e-9:
        raise ValueError(f"{nom} = {x} n'est pas un multiple de 1/{q} (ADR 0003-A1)")
    return int(k)


@dataclass(frozen=True)
class Legislation:
    """Paramètres de FIS-001 utiles au revenu et aux parts, quantifiés (ADR 0003-A1)."""

    taux_sal: int  # dix-millièmes
    min_sal: int
    plaf_sal: int
    taux_pen: int
    min_pen: int
    plaf_pen: int
    g1: int
    m1: int
    g2: int
    m2: int
    n_s: int  # quarts de part
    n_c: int
    m12: int
    m3: int
    m_t: int
    m_l: int
    # Seuils du barème (euros entiers, tranche 1 à K), pour `tranche_marginale` (marges C-B10-b).
    seuils: tuple[int, ...] = ()

    @classmethod
    def depuis_params(cls, parametres: list[dict]) -> Legislation:
        par_id = {p["id"]: p for p in parametres}
        valeurs = {}
        for cle, pid in _IDS.items():
            p = par_id.get(pid)
            if p is None:
                raise KeyError(f"paramètre {pid} absent de params.json")
            q = {"euros": 1, "part": 10_000, "parts_fiscales": 4}[p["unite"]]
            valeurs[cle] = _quantifier(float(p["centrale"]), q, pid)
        seuils = []
        while (p := par_id.get(f"fiscal.ir.bareme.tranche_{len(seuils) + 1}.seuil")) is not None:
            if p["unite"] != "euros":
                raise ValueError(f"{p['id']} : unité {p['unite']}, euros attendus")
            seuils.append(_quantifier(float(p["centrale"]), 1, p["id"]))
        return cls(**valeurs, seuils=tuple(seuils))

    @classmethod
    def depuis_fichier(cls, chemin: Path) -> Legislation:
        return cls.depuis_params(json.loads(Path(chemin).read_text(encoding="utf-8"))["parametres"])


def _arr(num: np.ndarray, den: int) -> np.ndarray:
    """Arrondi légal de num/den (den > 0) à l'entier le plus proche, 0,50 comptant pour 1 : ⌊(2n + d) / 2d⌋."""
    return np.floor_divide(2 * num + den, 2 * den)


def abattement_salaires(s: np.ndarray, leg: Legislation) -> np.ndarray:
    """Équation 1 : AS = 0 si s = 0, sinon min(s, min(Smax, max(Smin, arr(τs·s))))."""
    a = np.minimum(leg.plaf_sal, np.maximum(leg.min_sal, _arr(leg.taux_sal * s, 10_000)))
    return np.where(s > 0, np.minimum(s, a), 0)


def _terme_pension(p: np.ndarray, leg: Legislation) -> np.ndarray:
    return np.where(p > 0, np.minimum(p, np.maximum(leg.min_pen, _arr(leg.taux_pen * p, 10_000))), 0)


def revenus(
    s1: np.ndarray,
    s2: np.ndarray,
    p1: np.ndarray,
    p2: np.ndarray,
    x: np.ndarray,
    c: np.ndarray,
    nb65: np.ndarray,
    complement: np.ndarray,
    leg: Legislation,
) -> tuple[np.ndarray, np.ndarray]:
    """Équations 1 à 6 et RFR : (revenu_imposable_euros R, revenu_fiscal_reference_euros)."""
    s1, s2, p1, p2, x, c, nb65, complement = (
        np.asarray(v, dtype=np.int64) for v in (s1, s2, p1, p2, x, c, nb65, complement)
    )
    ap = np.minimum(leg.plaf_pen, _terme_pension(p1, leg) + _terme_pension(p2, leg))
    rbg = (s1 + s2 - abattement_salaires(s1, leg) - abattement_salaires(s2, leg)) + (p1 + p2 - ap) + x
    rng = rbg - c
    aa = nb65 * np.where(rng <= leg.g1, leg.m1, np.where(rng <= leg.g2, leg.m2, 0))
    r = np.maximum(0, rng - aa)
    return r, r + complement


def tranche_marginale(r: np.ndarray, quarts: np.ndarray, seuils: tuple[int, ...]) -> np.ndarray:
    """Sortie `tranche_marginale` de FIS-001 : max {k : k = 1 ou R > N σ_k}, indice 1 à K (1 = première tranche).

    Même règle entière que le moteur (`engine/crates/econ/src/fis001.rs`, `tranche_marginale`) : 4 R > quarts × σ_k.
    Ce n'est pas un impôt : seulement la position du quotient R / N dans les seuils du barème.
    """
    if not seuils:
        raise ValueError("seuils du barème absents de la législation (params.json)")
    r4 = 4 * np.asarray(r, dtype=np.int64)
    q = np.asarray(quarts, dtype=np.int64)
    k = np.ones(len(r4), dtype=np.int64)
    for i, s in enumerate(seuils[1:], start=2):
        k = np.where(r4 > q * int(s), i, k)
    return k


def parts_en_quarts(
    sit: np.ndarray, enfants: np.ndarray, t: np.ndarray, l_: np.ndarray, leg: Legislation
) -> np.ndarray:
    """Équation 7 : N = b + m12·min(e, 2) + m3·max(e − 2, 0) + mT·[T] + mL·[L], en quarts de part.

    b = n_c si marié ou pacsé, ou veuf avec au moins un enfant à charge ; n_s sinon.
    """
    sit = np.asarray(sit)
    e = np.asarray(enfants, dtype=np.int64)
    b = np.where((sit == MARIE) | ((sit == VEUF) & (e >= 1)), leg.n_c, leg.n_s)
    return (
        b
        + leg.m12 * np.minimum(e, 2)
        + leg.m3 * np.maximum(e - 2, 0)
        + leg.m_t * np.asarray(t, dtype=np.int64)
        + leg.m_l * np.asarray(l_, dtype=np.int64)
    )


def erreurs_coherence(
    sit: np.ndarray,
    enfants: np.ndarray,
    t: np.ndarray,
    l_: np.ndarray,
    nb65: np.ndarray,
    s2: np.ndarray,
    p2: np.ndarray,
    montants_positifs: dict[str, np.ndarray],
    zone: np.ndarray,
    outre_mer: np.ndarray,
) -> list[str]:
    """Contraintes de la fiche FIS-001 (section « Entrées ») qui font refuser le fichier au chargement."""
    err = []
    sit, e, t, l_ = np.asarray(sit), np.asarray(enfants), np.asarray(t, bool), np.asarray(l_, bool)
    marie = sit == MARIE

    def compte(masque, message):
        n = int(np.count_nonzero(masque))
        if n:
            err.append(f"{message} : {n} foyer(s)")

    compte((sit < 0) | (sit > 3), "situation_familiale hors liste")
    compte((e < 0) | (e > 12), "nb_enfants_charge hors de 0 à 12")
    compte(t & l_, "parent_isole et ancien_parent_isole vrais ensemble")
    compte(t & ~(((sit == CELIBATAIRE) | (sit == DIVORCE)) & (e >= 1)), "parent_isole incompatible")
    compte(l_ & ~(~marie & (e == 0)), "ancien_parent_isole incompatible")
    compte((nb65 < 0) | (nb65 > np.where(marie, 2, 1)), "nb_declarants_65_ans_ou_plus hors bornes")
    compte(~marie & ((np.asarray(s2) != 0) | (np.asarray(p2) != 0)), "revenus du déclarant 2 hors couple")
    for nom, v in montants_positifs.items():
        compte(np.asarray(v) < 0, f"{nom} négatif")
    compte((np.asarray(zone) != 0) != np.asarray(outre_mer, bool), "zone_outre_mer incohérente avec le territoire")
    return err
