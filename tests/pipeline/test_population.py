"""Population synthétique (J0-T9) : FIS-001 (revenu, RFR, parts), calage, construction, contrôles. Sans réseau.

Les fixtures sont de petits tableaux synthétiques, plus les fichiers versionnés que lit la construction
(validation/donnees/, data/jeu/params.json, data/jeu/territoires.json) : aucun cache ni intermédiaire.
"""

from __future__ import annotations

import copy
import hashlib
import importlib
import json
import os
from pathlib import Path

import numpy as np
import pytest

from pipeline import population
from pipeline.population import calage, construction
from pipeline.population.fiscal import (
    CELIBATAIRE,
    DIVORCE,
    MARIE,
    VEUF,
    Legislation,
    _arr,
    parts_en_quarts,
    revenus,
)
from pipeline.population.marges import Cellule, Marges

RACINE = Path(__file__).resolve().parents[2]
LEG = Legislation.depuis_fichier(RACINE / "data/jeu/params.json")

# ------------------------------------------------------------------------------------- FIS-001, cas types

# (cas, situation, enfants, T, L, nb65, s1, s2, p1, p2, R attendu, parts attendues) — docs/mecanismes/FIS-001.md
CAS = [
    ("C1", CELIBATAIRE, 0, 0, 0, 0, 30000, 0, 0, 0, 27000, 1.0),
    ("C2", MARIE, 0, 0, 0, 0, 35000, 25000, 0, 0, 54000, 2.0),
    ("C3", MARIE, 2, 0, 0, 0, 40000, 30000, 0, 0, 63000, 3.0),
    ("C4", CELIBATAIRE, 1, 1, 0, 0, 50000, 0, 0, 0, 45000, 2.0),
    ("C5", MARIE, 3, 0, 0, 0, 200000, 49362, 0, 0, 230000, 4.0),
    ("C6", CELIBATAIRE, 0, 0, 0, 0, 22222, 0, 0, 0, 20000, 1.0),
    ("C7", CELIBATAIRE, 0, 0, 0, 1, 0, 0, 25000, 0, 21102, 1.0),
    ("C8", VEUF, 1, 0, 0, 0, 66667, 0, 0, 0, 60000, 2.5),
    ("C9", DIVORCE, 0, 0, 1, 0, 36667, 0, 0, 0, 33000, 1.5),
    ("C10", CELIBATAIRE, 0, 0, 0, 0, 50000, 0, 0, 0, 45000, 1.0),
    ("C11", CELIBATAIRE, 0, 0, 0, 0, 500000, 0, 0, 0, 485574, 1.0),
    ("C12", MARIE, 0, 0, 0, 2, 0, 0, 40000, 30000, 65601, 2.0),
    ("C13", DIVORCE, 1, 1, 0, 0, 100000, 0, 0, 0, 90000, 2.0),
    ("C14", MARIE, 1, 0, 0, 0, 30000, 20000, 0, 0, 45000, 2.5),
]


def _colonnes(cas):
    return [np.array(v) for v in zip(*[c[1:] for c in cas], strict=True)]


def test_revenu_imposable_et_rfr_des_cas_types():
    sit, e, t, l_, a, s1, s2, p1, p2, r_attendu, _ = _colonnes(CAS)
    z = np.zeros(len(CAS), dtype=np.int64)
    r, rfr = revenus(s1, s2, p1, p2, z, z, a, z, LEG)
    assert r.tolist() == r_attendu.tolist()
    assert rfr.tolist() == r_attendu.tolist()  # aucun complément de RFR dans les cas types
    _, rfr2 = revenus(s1, s2, p1, p2, z + 100, z, a, z + 7, LEG)
    assert (rfr2 - rfr).tolist() == [107] * len(CAS)  # autres revenus et complément s'ajoutent


def test_parts_des_cas_types_c1_a_c16():
    sit, e, t, l_, *_, parts = _colonnes(CAS)
    assert (parts_en_quarts(sit, e, t, l_, LEG) / 4).tolist() == parts.tolist()
    # C15 : couple marié, un enfant (2,5 parts) ; C16 : célibataire (1 part).
    assert parts_en_quarts(np.array([MARIE, CELIBATAIRE]), np.array([1, 0]), [0, 0], [0, 0], LEG).tolist() == [10, 4]
    # Troisième enfant : une part entière ; veuf sans enfant : une part.
    assert parts_en_quarts(np.array([MARIE, VEUF]), np.array([3, 0]), [0, 0], [0, 0], LEG).tolist() == [16, 4]


def test_arrondi_legal_demi_vers_le_haut():
    assert _arr(np.array([5, 14, 15, 25, -5]), 10).tolist() == [1, 1, 2, 3, 0]


def test_abattement_age_seuils():
    # RNG ≤ 17 510 : 2 796 € par déclarant ; ≤ 28 170 : 1 398 € ; au-delà : rien.
    z = np.zeros(3, dtype=np.int64)
    x = np.array([17510, 17511, 28171])
    r, _ = revenus(z, z, z, z, x, z, np.ones(3, dtype=np.int64), z, LEG)
    assert r.tolist() == [17510 - 2796, 17511 - 1398, 28171]


# ---------------------------------------------------------------------------------------------- calage


def test_calage_raking_retrouve_les_marges_et_respecte_les_bornes():
    rng = np.random.Generator(np.random.PCG64(7))
    n = 400
    a = rng.integers(0, 3, n)
    b = rng.integers(0, 2, n)
    y = rng.random(n) * 100
    x = np.stack([a == 0, a == 1, a == 2, b == 0, (b == 1) * y], axis=1).astype(float)
    d = np.full(n, 10.0)
    cibles = np.array([1500.0, 1300.0, 1200.0, 2100.0, 0.6 * (x[:, 4] @ d)])
    for bornes in ((0.2, 5.0), None):
        res = calage.caler(d, x, cibles, bornes=bornes)
        assert res.converge
        assert np.allclose(x.T @ res.poids, cibles, rtol=1e-10)
        if bornes:
            g = res.poids / d
            assert g.min() >= 0.2 - 1e-12 and g.max() <= 5.0 + 1e-12


def test_calage_admet_les_contraintes_redondantes_et_de_rapport():
    rng = np.random.Generator(np.random.PCG64(3))
    n = 300
    a = rng.integers(0, 2, n)
    parts = rng.choice([1.0, 1.5, 2.0, 3.0], n)
    total = np.ones(n)
    # Deux cellules, leur total (redondant) et un rapport parts / foyers fixé à 1,8 dans la cellule 0.
    x = np.stack([a == 0, a == 1, total, (a == 0) * (parts - 1.8)], axis=1).astype(float)
    res = calage.caler(np.full(n, 5.0), x, np.array([600.0, 900.0, 1500.0, 0.0]), bornes=(0.1, 10.0))
    assert res.converge
    w = res.poids
    assert np.isclose(w[a == 0] @ parts[a == 0] / w[a == 0].sum(), 1.8)


# ----------------------------------------------------------------------------------- fusion des cellules


def _marges_jouet() -> Marges:
    bornes = [
        (0, 10000),
        (10001, 12000),
        (12001, 15000),
        (15001, 20000),
        (20001, 30000),
        (30001, 50000),
        (50001, 100000),
        (100001, None),
    ]
    cells = [Cellule(lo, hi, 100.0, 100.0 * (lo + (hi or 2 * lo)) / 2) for lo, hi in bornes]
    tot = Cellule(0, None, 800.0, 1e6, 10.0, 1e5, 10.0, 1e5)
    return Marges(["T1"], [False], [cells], [], [tot], [1970, 7640], {2: 1.5}, {k: 0.01 for k in range(1, 7)}, [])


def _tirage_jouet(rfr):
    n = len(rfr)
    z = np.zeros(n, dtype=np.int64)
    t = construction.Tirage(
        territoire=z,
        strate_tranche=z,
        d=np.ones(n),
        sit=z,
        enfants=z,
        t=z.astype(bool),
        l=z.astype(bool),
        nb65=z,
        s1=z,
        s2=z,
        p1=z,
        p2=z,
        x=np.array(rfr),
        c=z,
        complement=z,
        zone=z,
        rfr_cible=np.array(rfr),
    )
    t.rfr = np.array(rfr, dtype=np.int64)
    t.quarts = np.full(n, 4)
    return t


def test_fusion_des_cellules_de_moins_de_10_foyers_synthetiques():
    # 12 foyers par tranche, sauf la tranche 3 (5 foyers) : fusionnée avec la tranche 2 ; la tranche 1 en a 12.
    centres = [5000, 11000, 13000, 17000, 25000, 40000, 70000, 150000]
    rfr = [c for k, c in enumerate(centres) for _ in range(5 if k == 2 else 12)]
    contr, fusions = construction.contraintes(_marges_jouet(), _tirage_jouet(rfr), {k: 0.01 for k in range(1, 7)}, 10)
    assert [(f.territoire, f.tranches, f.effectif) for f in fusions] == [("T1", [2, 3], 17)]
    m1 = [c for c in contr if c.marge == 1]
    assert len(m1) == 7 and m1[1].cible == 200.0 and m1[1].colonne.sum() == 17


def test_fusion_de_la_premiere_tranche_vers_le_haut():
    centres = [5000, 11000, 13000, 17000, 25000, 40000, 70000, 150000]
    rfr = [c for k, c in enumerate(centres) for _ in range(3 if k == 0 else 12)]
    _, fusions = construction.contraintes(_marges_jouet(), _tirage_jouet(rfr), {k: 0.01 for k in range(1, 7)}, 10)
    assert [f.tranches for f in fusions] == [[1, 2]]


# ------------------------------------------------------------------------------------ population réelle


@pytest.fixture(scope="module")
def entrees():
    return population.Entrees.charger()


@pytest.fixture(scope="module")
def pop1(entrees):
    return population.construire(1, entrees)


def test_population_conforme_et_calee(pop1, entrees):
    doc = pop1.document
    assert population.verifier_document(doc, entrees.territoires) == []
    assert len(doc["foyers"]["id"]) == entrees.structure["plan"]["foyers"] == 5000
    assert doc["graine_population"] == 1 and doc["millesime"] == 2024
    tol = entrees.marges.tolerances
    assert tol == {1: 0.01, 2: 0.01, 3: 0.05, 4: 0.02, 5: 0.02, 6: 0.02}
    for k, m in pop1.rapport["par_marge"].items():
        assert abs(m["max"]) <= tol[k], (k, m)
    # Recalcul depuis le fichier (RFR et parts par fiscal.py) : mêmes conclusions.
    ec = population.ecarts_document(doc, entrees)
    assert set(ec) == {1, 2, 3, 4, 5, 6} and all(ec[k] <= tol[k] for k in ec)
    assert len(pop1.octets()) <= population.TAILLE_MAX
    # Hauts revenus sur-représentés : poids moyen au-delà de 100 000 € bien plus faible.
    assert pop1.rapport["hauts_revenus"] >= 400


def test_meme_graine_memes_octets_autre_graine_autres_octets(pop1, entrees):
    assert population.construire(1, entrees).octets() == pop1.octets()
    assert population.construire(2, entrees).octets() != pop1.octets()


def test_fichier_versionne_reproduit(pop1):
    versionne = (RACINE / "data/jeu/menages.json").read_bytes()
    assert hashlib.sha256(versionne).hexdigest() == hashlib.sha256(pop1.octets()).hexdigest(), (
        "data/jeu/menages.json n'est pas reproduit par la graine 1 : relancer `uv run python -m pipeline population`"
        " (ou, si les entrées n'ont pas changé, signaler une différence de calcul entre machines)"
    )


def test_verifier_document_refuse_les_incoherences(pop1, entrees):
    doc = copy.deepcopy(pop1.document)
    f = doc["foyers"]
    i = f["situation_familiale"].index("marie_pacse")
    f["parent_isole"][i] = True
    f["salaires_declarant2_euros"][f["situation_familiale"].index("celibataire")] = 10
    j = doc["menages"]["territoire"].index("FRY")
    f["zone_outre_mer"][j] = "metropole"
    err = " ; ".join(population.verifier_document(doc, entrees.territoires))
    assert "parent_isole incompatible" in err
    assert "revenus du déclarant 2 hors couple" in err
    assert "zone_outre_mer incohérente" in err
    doc2 = copy.deepcopy(pop1.document)
    doc2["foyers"]["nb_enfants_charge"][0] = None
    assert population.verifier_document(doc2, entrees.territoires)


def test_check_du_fichier_versionne():
    resultats = population.check(RACINE / "data/jeu")
    assert [m for n, m in resultats if n == "ECHEC"] == []
    assert sum(1 for n, m in resultats if n == "OK" and m.startswith("marge ")) == 6


def test_moteur_charge_la_population(pop1):
    try:
        moteur = importlib.import_module("france2027_moteur")
    except ImportError:
        if os.environ.get("F2027_EXIGER_MOTEUR") == "1":
            raise
        pytest.skip("module france2027_moteur non construit (make py)")
    jeu = RACINE / "data/jeu"
    params, territoires = (jeu / "params.json").read_bytes(), (jeu / "territoires.json").read_bytes()
    partie = moteur.Partie(pop1.octets(), params, territoires, 1)
    assert partie.mois() == 0

    # Agrégats présents et non nuls pour les 14 territoires, dans l'ordre de territoires.json.
    ordre = [t["id"] for t in json.loads(territoires)["territoires"]]
    agr = json.loads(partie.agregats_territoires())
    assert [a["id"] for a in agr] == ordre and len(ordre) == 14
    champs = (
        "foyers_synthetiques",
        "foyers_representes",
        "revenu_apres_ir_median_euros",
        "ir_droits_simples_total_euros",
    )
    for a in agr:
        for champ in champs:
            assert a[champ] is not None and a[champ] > 0, (a["id"], champ, a[champ])
    assert sum(a["foyers_synthetiques"] for a in agr) == 5000

    # Total national = somme des territoires, dans l'ordre de territoires.json, au bit près (ADR 0003-D7).
    nat = json.loads(partie.agregat_national())
    for champ in ("foyers_synthetiques", "foyers_representes", "ir_droits_simples_total_euros"):
        total = 0.0 if champ != "foyers_synthetiques" else 0
        for a in agr:
            total += a[champ]
        assert nat[champ] == total, champ
    assert nat["revenu_apres_ir_median_euros"] is not None and nat["revenu_apres_ir_median_euros"] > 0

    # Empreinte des données stable d'un chargement à l'autre, et égale pour le fichier versionné (mêmes octets).
    empreinte = partie.empreinte_donnees()
    assert moteur.Partie(pop1.octets(), params, territoires, 1).empreinte_donnees() == empreinte
    assert moteur.Partie(pop1.octets(), params, territoires, 2).empreinte_donnees() == empreinte
    versionne = (jeu / "menages.json").read_bytes()
    assert moteur.Partie(versionne, params, territoires, 1).empreinte_donnees() == empreinte
