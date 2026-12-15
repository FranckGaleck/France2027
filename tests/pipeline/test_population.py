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
from pipeline.population import calage, construction, controles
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
    attendu = {1: 0.01, 2: 0.01, 3: 0.05, 4: 0.02, 5: 0.02, 6: 0.02}
    if entrees.marges.tranches_quotient is not None:  # C-B10-b activée (reconstruction groupée)
        attendu |= {7: 0.02, 8: 0.05}
    assert tol == attendu
    for k, m in pop1.rapport["par_marge"].items():
        assert abs(m["max"]) <= tol[k], (k, m)
    # Recalcul depuis le fichier (RFR et parts par fiscal.py) : mêmes conclusions. La marge 4 a besoin des
    # salaires exonérés (S1, S2, S4, S5), qui ne sont pas une colonne de FIS-001.
    ec = population.ecarts_document(doc, entrees, pop1.salaires_exoneres)
    assert set(ec) == set(attendu) and all(ec[k] <= tol[k] for k in ec)
    assert set(population.ecarts_document(doc, entrees)) == set(attendu) - {4}
    assert len(pop1.octets()) <= population.TAILLE_MAX
    # Hauts revenus sur-représentés : poids moyen au-delà de 100 000 € bien plus faible.
    assert pop1.rapport["hauts_revenus"] >= 400


def test_postes_du_complement_suivent_l_annexe(entrees):
    # Annexe de FIS-001 (§ 2 et § 7) : 145,70 Md€ retenus au national, non-résidents compris ; tous les groupes
    # S1 à E1 rangés dans un poste et un seul.
    postes = entrees.postes
    assert abs(sum(p.rfr_national for p in postes) / 1e9 - 145.701) < 0.001
    assert round(sum(p.rfr_national for p in postes)) == entrees.structure["releves"]["complement_rfr_euros"]
    groupes = [g for p in postes for g in p.groupes]
    assert len(groupes) == len(set(groupes)) == 31
    for p in postes:
        assert 0 < p.part_non_residents < 0.01 and p.rfr_residents < p.rfr_national
    # Marge 4 : salaires imposables + S1 + S2 + S4 + S5 (annexe, note a) ; S3, S6, S7 et E1 hors IRCOM.
    dans_ircom = sorted(g for p in postes if p.dans_salaires_ircom for g in p.groupes)
    assert dans_ircom == ["S1", "S2", "S4", "S5"]
    vl = next(p for p in postes if p.groupes == ["I1"])
    assert abs(vl.rfr_national / 1e9 - 6.647) < 0.001  # recettes après abattements de 71 %, 50 %, 34 %


def test_complement_et_salaires_de_la_population(pop1, entrees):
    f = pop1.document["foyers"]
    w = np.array(pop1.document["menages"]["poids"])
    comp = np.array(f["complement_rfr_euros"])
    releve = sum(p.rfr_residents for p in entrees.postes)
    assert abs(float(w @ comp) / releve - 1) <= 0.02
    # Chaque poste hors capitaux retrouve son relevé (taux résolus avec les poids calés).
    for nom, _, rel, mod in pop1.rapport["postes"]:
        if nom != "capitaux_et_plus_values":
            assert abs(mod / rel - 1) < 1e-3, nom
    # Salaires exonérés : présents seulement chez des salariés, au plus 90 % des salaires d'IRCOM du foyer.
    exo = np.array(pop1.salaires_exoneres)
    imp = np.array(f["salaires_declarant1_euros"]) + np.array(f["salaires_declarant2_euros"])
    assert np.all(exo >= 0) and np.all(exo[imp == 0] == 0) and np.all(exo <= 9 * imp + 1)
    # RFR recalculé = cible de tirage pour tous les foyers ; complément ≤ RFR.
    assert pop1.rapport["ecart_rfr_cible_max"] == 0


def test_controles_hors_impot(pop1):
    # Contrôles des corrections C2 à C4 : structure a priori, pas des marges. Non-régression large ; les
    # tolérances du brief (et leur respect, graine par graine) sont écrites dans le rapport de calage.
    c = {x.libelle: x for x in pop1.rapport["controles"]}
    assert len(c) == 24
    assert all(x.dans_tolerance for x in pop1.rapport["controles"] if x.code in ("C2", "C4"))
    for x in pop1.rapport["controles"]:
        if x.unite == "%" and "dixième" in x.libelle:
            assert abs(x.modele - 10) <= 2.5, x.libelle
        elif x.unite == "k€":
            assert abs(x.modele / x.releve - 1) <= 0.10, x.libelle


# ------------------------------------------- contrôle du sommet (validation/preenregistrement/IR-REC-sommet.md)


def test_alpha_des_postes_du_complement(entrees):
    # § 5, point 6 : α = (2DC + 2TR + 3VG + 3UA) / montant retenu du poste des capitaux ; 0 ailleurs.
    alphas = {p.nom: p.alpha for p in entrees.postes}
    assert alphas["capitaux_et_plus_values"] == pytest.approx(84_075_172_235 / 96_407_317_400, rel=1e-12)
    assert round(alphas["capitaux_et_plus_values"], 6) == 0.872083
    assert all(v == 0.0 for k, v in alphas.items() if k != "capitaux_et_plus_values")


def test_postes_du_complement_accessibles_dans_l_ordre_du_fichier(pop1, entrees):
    # § 10 : montants par poste et par foyer, dans l'ordre de menages.json ; leur somme est complement_rfr_euros.
    postes = pop1.postes_complement
    assert list(postes) == [p.nom for p in entrees.postes]
    comp = np.array(pop1.document["foyers"]["complement_rfr_euros"])
    m = np.array([postes[k] for k in postes], dtype=np.int64)
    assert m.shape == (len(postes), 5000) and np.all(m >= 0)
    assert np.array_equal(m.sum(axis=0), comp)
    w = np.array(pop1.document["menages"]["poids"])
    for nom, _, _, modele in pop1.rapport["postes"]:
        assert float(w @ np.array(postes[nom])) / 1e9 == pytest.approx(modele, rel=1e-12)


def test_part_sommet_population_jouet():
    # Calcul à la main. Parts en quarts [4, 8, 4, 4] ; Σ w N = 1 + 2 + 2 + 4 = 9 ; seuil 4/9 → 4 parts pondérées.
    # Ordre : foyer 2 (150 000 € par part), puis 1 et 3 à égalité (100 000 €), départagés par l'identifiant :
    # 1 entre entier (cumul 3), 3 pour la moitié (f = (4 − 3) / 2), 4 n'entre pas.
    ids = np.array([3, 1, 2, 4])  # ordre quelconque : le classement ne dépend que de q puis de l'identifiant
    rfr = np.array([100_000, 100_000, 300_000, 20_000])
    quarts = np.array([4, 4, 8, 4])
    w = np.array([2.0, 1.0, 1.0, 4.0])
    montants = {"cap": np.array([10_000, 50_000, 200_000, 1_000]), "autre": np.array([20_000, 10_000, 0, 0])}
    s = controles.part_sommet(w, rfr, quarts, ids, montants, {"cap": 0.8, "autre": 0.0}, seuil=4 / 9)
    # Numérateur 0,8 × (200 000 + 50 000 + 0,5 × 2 × 10 000) = 208 000 ; dénominateur 300 000 + 100 000 + 100 000.
    assert s.s == pytest.approx(208_000 / 500_000, rel=1e-12)
    assert s.alpha_moyen == pytest.approx(0.8, rel=1e-12)
    assert s.foyers == 3 and s.foyers_representes == pytest.approx(3.0)
    # Égalité départagée dans l'autre sens (identifiants échangés) : 3 entre entier, 1 n'entre pas.
    s2 = controles.part_sommet(w, rfr, quarts, np.array([1, 3, 2, 4]), montants, {"cap": 0.8}, seuil=4 / 9)
    assert s2.s == pytest.approx(0.8 * (200_000 + 2 * 10_000) / 500_000, rel=1e-12)


def test_sommet_mesure_sur_la_graine_1(pop1, entrees):
    # Mesure seulement (aucun réglage n'en dépend) : un seul poste à α > 0, donc ᾱ = α ; G1 ≈ 230 à 260 foyers.
    s = pop1.rapport["sommet"]
    alpha = next(p.alpha for p in entrees.postes if p.nom == "capitaux_et_plus_values")
    assert s.alpha_moyen == pytest.approx(alpha, rel=1e-9)
    assert 0.0 < s.s < 1.0 and 150 <= s.foyers <= 400


def test_ensemble_applique_la_regle_de_verdict(entrees):
    ens = population.ensemble((1, 2), entrees)
    assert ens["graines"] == [1, 2] and len(ens["controles"]) == 24 and set(ens["marges"]) == {1, 2, 3, 4, 5, 6}
    so = ens["sommet"]
    assert len(so["valeurs"]) == 2 and so["haute"] == 0.73
    assert so["basse"] == pytest.approx(0.55 * so["alpha_median"] / 0.96, rel=1e-12)
    assert so["resume"].n == 2 and so["resume"].verdict in ("réussi", "échec")
    for c in ens["controles"]:
        assert c["resume"].basse <= c["resume"].haute


def test_rfr_premiere_tranche_melange_conserve_la_moyenne():
    gen = np.random.Generator(np.random.PCG64(7))
    y = construction._tirer_rfr(gen, 20000, 0, 10000, 3500.0, 0.5, 400.0)
    assert y.min() >= 0 and y.max() <= 10000
    assert abs(y.mean() / 3500.0 - 1) < 0.01
    assert 0.40 < np.mean(y < 1000) < 0.55  # masse de RFR nul ou faible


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
    nb_marges = 8 if population.Entrees.charger().marges.tranches_quotient is not None else 6
    assert sum(1 for n, m in resultats if n == "OK" and m.startswith("marge ")) == nb_marges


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


# ------------------------------------------------------------------- correction C-B10-b (marges 7 et 8)


def test_tranche_marginale_suit_la_regle_entiere_du_moteur():
    from pipeline.population.fiscal import tranche_marginale

    # Barème jouet du test `bareme` de fis001.rs : seuils 0, 100, 200.
    seuils = (0, 100, 200)
    r = np.array([10, 100, 101, 201, 300, 300])
    quarts = np.array([0, 4, 4, 4, 8, 6])
    assert tranche_marginale(r, quarts, seuils).tolist() == [3, 1, 2, 3, 2, 2]  # 4 × 300 = 6 × 200 : pas au-delà
    assert LEG.seuils == (0, 11497, 29315, 83823, 180294)


def test_marges_tranches_quotient_ramenees_aux_residents(entrees):
    from pipeline.population import marges

    tq = marges.charger_tranches_quotient(RACINE / "validation/donnees", 2024, 41_337_236)
    assert tq.publies == [13_132_148.0, 20_930_797.0, 6_868_031.0, 434_112.0, 61_476.0]
    assert tq.seuils == list(LEG.seuils[1:])
    assert sum(tq.cibles) == pytest.approx(41_337_236, rel=1e-12)
    assert all(c / p == pytest.approx(41_337_236 / 41_426_564) for c, p in zip(tq.cibles, tq.publies, strict=True))
    # Désactivée dans la structure versionnée tant que la reconstruction groupée n'a pas eu lieu ; activée,
    # elle donne les mêmes cibles.
    if entrees.marges.tranches_quotient is not None:
        assert entrees.marges.tranches_quotient.cibles == tq.cibles


@pytest.fixture(scope="module")
def entrees_c_b10_b():
    struct = copy.deepcopy(population.Entrees.charger().structure)
    struct["plan"]["marges_tranches_quotient"] = True
    return population.Entrees.charger(structure=struct)


def test_c_b10_b_tient_toutes_les_marges_et_le_moteur_le_confirme(entrees_c_b10_b):
    e = entrees_c_b10_b
    assert e.marges.tolerances[7] == 0.02 and e.marges.tolerances[8] == 0.05
    r = population.construire(1, e)
    for k, m in r.rapport["par_marge"].items():
        assert abs(m["max"]) <= e.marges.tolerances[k], (k, m)
    assert set(r.rapport["par_marge"]) == {1, 2, 3, 4, 5, 6, 7, 8}
    ec = population.ecarts_document(r.document, e, r.salaires_exoneres)
    assert set(ec) == set(range(1, 9)) and all(ec[k] <= e.marges.tolerances[k] for k in ec)
    assert "foyers_changes_de_tranche" in r.rapport["essais"][-1]
    assert r.rapport["essais"][-1]["foyers_changes_de_tranche"] == 0
    try:
        moteur = importlib.import_module("france2027_moteur")
    except ImportError:
        if os.environ.get("F2027_EXIGER_MOTEUR") == "1":
            raise
        pytest.skip("module france2027_moteur non construit (make py)")
    jeu = RACINE / "data/jeu"
    partie = moteur.Partie(r.octets(), (jeu / "params.json").read_bytes(), (jeu / "territoires.json").read_bytes(), 1)
    s = json.loads(partie.sorties_foyers())
    w = np.array(s["poids"])
    tm = np.array(s["tranche_marginale"])
    tq = e.marges.tranches_quotient
    for k in range(1, 6):
        assert float(w[tm == k].sum()) == pytest.approx(tq.cibles[k - 1], rel=1e-4), k
