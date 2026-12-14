"""Règle de verdict de docs/spec/60-validation.md."""

from __future__ import annotations

import pytest

from validation.verdict import ECHEC, REUSSI, juger, quantiles


def test_quantiles_interpolation_lineaire():
    med, q10, q90 = quantiles(list(range(1, 31)))
    assert med == pytest.approx(15.5)
    assert q10 == pytest.approx(3.9)  # 1 + 0,1 × 29
    assert q90 == pytest.approx(27.1)


def test_mediane_dans_la_fourchette_reussit():
    r = juger([9.0, 10.0, 11.0], 9.5, 10.5)
    assert r.verdict == REUSSI and r.mediane_dans_fourchette and r.intervalle_recoupe


def test_bornes_incluses():
    assert juger([10.0, 10.0, 10.0], 10.0, 12.0).verdict == REUSSI
    assert juger([12.0, 12.0, 12.0], 10.0, 12.0).verdict == REUSSI


def test_intervalle_qui_recoupe_ne_suffit_pas():
    # Intervalle à 80 % qui recoupe la fourchette, médiane dehors : échec.
    r = juger([float(x) for x in range(1, 31)], 25.0, 40.0)
    assert r.intervalle_recoupe and not r.mediane_dans_fourchette
    assert r.verdict == ECHEC


def test_tout_hors_fourchette_echoue():
    r = juger([104.0, 105.0, 106.0], 94.979, 100.854)
    assert not r.intervalle_recoupe and r.verdict == ECHEC


def test_symetrie_au_dessus_et_au_dessous():
    haut = juger([110.0, 111.0], 90.0, 100.0)
    bas = juger([80.0, 79.0], 90.0, 100.0)
    assert haut.verdict == bas.verdict == ECHEC


@pytest.mark.parametrize("valeurs", [[], [float("nan"), 1.0]])
def test_ensemble_invalide(valeurs):
    with pytest.raises(ValueError):
        juger(valeurs, 0.0, 1.0)


def test_fourchette_invalide():
    with pytest.raises(ValueError):
        juger([1.0], 2.0, 1.0)
