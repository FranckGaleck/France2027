"""Règle de verdict de `docs/spec/60-validation.md`, appliquée telle quelle.

« Un test passe si la médiane de l'ensemble est dans la fourchette cible et si l'intervalle à 80 % la
recoupe. » L'ensemble est la liste des valeurs de la grandeur obtenues sur les populations à graines fixes ;
chaque tirage compte pour un. Quantiles empiriques par interpolation linéaire entre statistiques d'ordre
(méthode « linear » de numpy, type 7 de Hyndman et Fan) : intervalle à 80 % = [quantile 10 %, quantile 90 %].
Les bornes de la fourchette sont incluses.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np

REUSSI = "réussi"
ECHEC = "échec"


@dataclass(frozen=True)
class Resume:
    """Résumé d'un ensemble de tirages comparé à une fourchette."""

    n: int
    mediane: float
    q10: float
    q90: float
    minimum: float
    maximum: float
    basse: float
    haute: float
    mediane_dans_fourchette: bool
    intervalle_recoupe: bool
    verdict: str

    def vers_dict(self) -> dict:
        return asdict(self)


def quantiles(valeurs: list[float] | np.ndarray) -> tuple[float, float, float]:
    """Médiane et bornes de l'intervalle à 80 % (quantiles 10 % et 90 %)."""
    v = np.asarray(valeurs, dtype=float)
    if v.size == 0:
        raise ValueError("ensemble vide")
    if not np.all(np.isfinite(v)):
        raise ValueError("valeur non finie dans l'ensemble")
    q10, med, q90 = np.quantile(v, [0.1, 0.5, 0.9], method="linear")
    return float(med), float(q10), float(q90)


def juger(valeurs: list[float] | np.ndarray, basse: float, haute: float) -> Resume:
    """Applique la règle de la spec : médiane dans [basse, haute] et [q10, q90] ∩ [basse, haute] non vide."""
    if not basse <= haute:
        raise ValueError(f"fourchette invalide : basse {basse} > haute {haute}")
    v = np.asarray(valeurs, dtype=float)
    med, q10, q90 = quantiles(v)
    dans = basse <= med <= haute
    recoupe = q10 <= haute and q90 >= basse
    return Resume(
        n=int(v.size),
        mediane=med,
        q10=q10,
        q90=q90,
        minimum=float(v.min()),
        maximum=float(v.max()),
        basse=float(basse),
        haute=float(haute),
        mediane_dans_fourchette=bool(dans),
        intervalle_recoupe=bool(recoupe),
        verdict=REUSSI if dans and recoupe else ECHEC,
    )
