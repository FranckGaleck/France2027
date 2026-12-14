"""Calage des poids sur marges (Deville et Särndal, 1992 ; méthode logit bornée de CALMAR).

Poids calés w_i = d_i · g(x_i · λ), où d_i est le poids de sondage et g la fonction de calage ; λ résout
Σ_i w_i x_i = T par la méthode de Newton. Avec g = exp, c'est le raking généralisé (le raking ratio sur
marges est le cas particulier où x_i est une indicatrice de cellule) ; la variante logit borne le
rapport w_i / d_i dans [L, U] et évite les poids extrêmes. Une marge de rapport (parts moyennes par
dixième) s'écrit comme une contrainte linéaire de total nul : Σ w_i 1[i ∈ D] (parts_i − p̄_D) = 0.

Les contraintes redondantes (marges emboîtées de mêmes totaux) sont admises : le pas de Newton est la
solution de norme minimale (moindres carrés). Aucun aléa ; le résultat ne dépend que des entrées.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class ResultatCalage:
    poids: np.ndarray
    converge: bool
    iterations: int
    bornes: tuple[float, float] | None
    ecart_max: float  # max |Σ w x − T| / échelle de la contrainte


def _g(u: np.ndarray, bornes: tuple[float, float] | None) -> tuple[np.ndarray, np.ndarray]:
    if bornes is None:
        e = np.exp(np.clip(u, -50.0, 50.0))
        return e, e
    lo, hi = bornes
    a = (hi - lo) / ((1.0 - lo) * (hi - 1.0))
    e = np.exp(np.clip(a * u, -50.0, 50.0))
    den = (hi - 1.0) + (1.0 - lo) * e
    g = (lo * (hi - 1.0) + hi * (1.0 - lo) * e) / den
    dg = a * e * (hi - 1.0) * (1.0 - lo) * (hi - lo) / (den * den)
    return g, dg


def caler(
    d: np.ndarray,
    x: np.ndarray,
    cibles: np.ndarray,
    bornes: tuple[float, float] | None = None,
    tolerance: float = 1e-12,
    iterations_max: int = 100,
) -> ResultatCalage:
    """Calage de `d` (n) sur les colonnes de `x` (n × m) et les totaux `cibles` (m)."""
    d = np.asarray(d, dtype=np.float64)
    x = np.asarray(x, dtype=np.float64)
    cibles = np.asarray(cibles, dtype=np.float64)
    echelle = np.abs(x).T @ d
    echelle = np.where(echelle > 0, echelle, 1.0)
    xs = x / echelle
    ts = cibles / echelle
    lam = np.zeros(x.shape[1])

    def residu(lam_):
        g_, dg_ = _g(xs @ lam_, bornes)
        return xs.T @ (d * g_) - ts, g_, dg_

    f, g, dg = residu(lam)
    norme = float(np.max(np.abs(f)))
    for it in range(1, iterations_max + 1):
        if norme < tolerance:
            return ResultatCalage(d * g, True, it - 1, bornes, norme)
        jac = xs.T @ (xs * (d * dg)[:, None])
        pas = np.linalg.lstsq(jac, -f, rcond=None)[0]
        t = 1.0
        for _ in range(30):
            f2, g2, dg2 = residu(lam + t * pas)
            n2 = float(np.max(np.abs(f2)))
            if n2 < norme or t < 1e-6:
                break
            t *= 0.5
        if n2 >= norme and t < 1e-6:
            break
        lam, f, g, dg, norme = lam + t * pas, f2, g2, dg2, n2
    return ResultatCalage(d * g, norme < tolerance, it, bornes, norme)
