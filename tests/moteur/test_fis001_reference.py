"""FIS-001 : le moteur comparé à une référence indépendante en arithmétique rationnelle exacte.

La référence ci-dessous est écrite à partir des équations 1 à 14 de `docs/mecanismes/FIS-001.md`, en
`fractions.Fraction`, avec l'arrondi légal (euro le plus proche, la fraction 0,50 comptant pour 1) appliqué à la
fraction exacte. Elle ne reprend rien du code Rust (pas d'entiers en quarts de part ni en dix-millièmes).
Les paramètres viennent de `data/jeu/params.json` (barème 2024) ; la variante 2025 applique la colonne
« Variante 2025 » de la fiche. La grille (revenus × situations) contient des égalités à 50 centimes : le test
vérifie qu'un calcul en `float` en arrondirait une partie à tort, et que le moteur donne chaque sortie à l'euro.

`F2027_GRILLE_COMPLETE=1` étend la grille à R de 0 à 400 000 € par pas de 1 € (propriété « Exactitude de la
liquidation » de la fiche), soit plusieurs minutes.
"""

from __future__ import annotations

import importlib
import json
import math
import os
from fractions import Fraction
from pathlib import Path

import pytest
from repli_jeu import avec_parametres_jeu

RACINE = Path(__file__).resolve().parents[2]
PARAMS_JEU = RACINE / "data/jeu/params.json"
TERRITOIRES = RACINE / "engine/tests/fixtures/territoires.json"
MENAGES_JEU = RACINE / "data/jeu/menages.json"
TERRITOIRES_JEU = RACINE / "data/jeu/territoires.json"


def _charger_module():
    try:
        return importlib.import_module("france2027_moteur")
    except ImportError:
        if os.environ.get("F2027_EXIGER_MOTEUR") == "1":
            raise
        pytest.skip("module france2027_moteur non construit", allow_module_level=True)


moteur = _charger_module()

# Colonne « Variante 2025 » de la fiche FIS-001 (section « Paramètres »).
VARIANTE_2025 = {
    "fiscal.ir.bareme.tranche_2.seuil": 11_600,
    "fiscal.ir.bareme.tranche_3.seuil": 29_579,
    "fiscal.ir.bareme.tranche_4.seuil": 84_577,
    "fiscal.ir.bareme.tranche_5.seuil": 181_917,
    "fiscal.ir.qf.plafond_demi_part": 1_807,
    "fiscal.ir.qf.plafond_parent_isole": 4_262,
    "fiscal.ir.qf.plafond_ancien_parent_isole": 1_079,
    "fiscal.ir.qf.reduction_complementaire_veuf": 2_011,
    "fiscal.ir.decote.plafond_personne_seule": 897,
    "fiscal.ir.decote.plafond_couple": 1_483,
    "fiscal.ir.abattement_salaires.minimum": 509,
    "fiscal.ir.abattement_salaires.plafond": 14_555,
    "fiscal.ir.abattement_pensions.minimum": 454,
    "fiscal.ir.abattement_pensions.plafond": 4_439,
    "fiscal.ir.abattement_age.seuil_1": 17_670,
    "fiscal.ir.abattement_age.montant_1": 2_822,
    "fiscal.ir.abattement_age.seuil_2": 28_430,
    "fiscal.ir.abattement_age.montant_2": 1_411,
}

COLONNES = [
    "parts_fiscales",
    "revenu_imposable_euros",
    "ir_avant_decote_euros",
    "decote_euros",
    "ir_droits_simples_euros",
    "revenu_declare_euros",
    "revenu_apres_ir_euros",
    "revenu_fiscal_reference_euros",
    "tranche_marginale",
]


# ----------------------------------------------------------------------------------------------- référence


def arr(x: Fraction) -> int:
    """Arrondi légal à l'euro le plus proche, la fraction 0,50 comptant pour 1 (CGI art. 193)."""
    return math.floor(x + Fraction(1, 2))


class Bareme:
    """Paramètres de la fiche, en fractions exactes lues depuis leur écriture décimale."""

    def __init__(self, parametres: dict[str, float]):
        exactes = {cle: Fraction(str(valeur)) for cle, valeur in parametres.items()}

        def v(nom: str) -> Fraction:
            return exactes["fiscal.ir." + nom]

        self.seuils, self.taux = [], []
        k = 1
        while f"fiscal.ir.bareme.tranche_{k}.seuil" in parametres:
            self.seuils.append(v(f"bareme.tranche_{k}.seuil"))
            self.taux.append(v(f"bareme.tranche_{k}.taux"))
            k += 1
        self.v = v


def imp(b: Bareme, r: Fraction, n: Fraction) -> tuple[int, Fraction]:
    """Équation 8 : impôt du barème pour n parts ; renvoie aussi la valeur exacte avant arrondi."""
    total = Fraction(0)
    nb = len(b.seuils)
    for k in range(nb):
        haut = r if k + 1 == nb else min(r, n * b.seuils[k + 1])
        total += b.taux[k] * max(Fraction(0), haut - n * b.seuils[k])
    return arr(total), total


def reference(b: Bareme, f: dict) -> dict:
    v = b.v
    sit, e, t, ll, a = f["sit"], f["e"], f["t"], f["l"], f["a"]
    s = [Fraction(f["s1"]), Fraction(f["s2"])]
    p = [Fraction(f["p1"]), Fraction(f["p2"])]
    x, c = Fraction(f["x"]), Fraction(f["c"])
    # 1. Déduction de 10 % sur les salaires.
    a_s = [
        0
        if si == 0
        else min(
            si,
            min(
                v("abattement_salaires.plafond"),
                max(v("abattement_salaires.minimum"), arr(v("abattement_salaires.taux") * si)),
            ),
        )
        for si in s
    ]
    # 2. Abattement de 10 % sur les pensions.
    a_p = min(
        v("abattement_pensions.plafond"),
        sum(
            (
                min(pi, max(v("abattement_pensions.minimum"), arr(v("abattement_pensions.taux") * pi)))
                for pi in p
                if pi > 0
            ),
            Fraction(0),
        ),
    )
    # 3 à 6.
    rbg = (s[0] + s[1] - a_s[0] - a_s[1]) + (p[0] + p[1] - a_p) + x
    rng = rbg - c
    if rng <= v("abattement_age.seuil_1"):
        palier = v("abattement_age.montant_1")
    elif rng <= v("abattement_age.seuil_2"):
        palier = v("abattement_age.montant_2")
    else:
        palier = 0
    r = max(Fraction(0), rng - a * palier)
    # 7. Parts.
    ns, nc = v("qf.parts_base_personne_seule"), v("qf.parts_base_couple")
    n0 = nc if sit == "marie_pacse" else ns
    base = nc if sit == "marie_pacse" or (sit == "veuf" and e >= 1) else ns
    m12, m3 = v("qf.majoration_enfant_rang_1_2"), v("qf.majoration_enfant_rang_3_plus")
    mt, ml = v("qf.majoration_parent_isole"), v("qf.majoration_ancien_parent_isole")
    n = base + m12 * min(e, 2) + m3 * max(e - 2, 0) + (mt if t else 0) + (ml if ll else 0)
    # 8.
    i, i_exact = imp(b, r, n)
    aa, _ = imp(b, r, n0)
    # 9 à 11.
    delta = 2 * (n - n0)
    if t:
        plafond = v("qf.plafond_parent_isole") + v("qf.plafond_demi_part") * (delta - 2 * (m12 + mt))
    elif ll:
        plafond = v("qf.plafond_ancien_parent_isole")
    else:
        plafond = v("qf.plafond_demi_part") * delta
    i1 = max(i, aa - plafond)
    h = min(v("qf.reduction_complementaire_veuf"), max(0, aa - i - plafond)) if sit == "veuf" and e >= 1 else 0
    i2 = i1 - h
    # 12. Réfaction outre-mer.
    z = f["zone"]
    if z == "metropole":
        rd = 0
    else:
        cle = "gmr" if z == "guadeloupe_martinique_reunion" else "guyane_mayotte"
        rd = min(v(f"outre_mer.{cle}.plafond"), arr(v(f"outre_mer.{cle}.taux") * i2))
    i3 = i2 - rd
    # 13. Décote.
    delta_dec = v("decote.plafond_couple") if sit == "marie_pacse" else v("decote.plafond_personne_seule")
    dec = min(i3, max(0, arr(delta_dec - v("decote.taux") * i3)))
    # 14.
    ds = i3 - dec
    y = s[0] + s[1] + p[0] + p[1] + x
    tranche = max(k + 1 for k in range(len(b.seuils)) if k == 0 or r > n * b.seuils[k])
    return {
        "parts_fiscales": n,
        "revenu_imposable_euros": r,
        "ir_avant_decote_euros": i3,
        "decote_euros": dec,
        "ir_droits_simples_euros": ds,
        "revenu_declare_euros": y,
        "revenu_apres_ir_euros": y - ds,
        "revenu_fiscal_reference_euros": r + f["rfr"],
        "tranche_marginale": tranche,
        "_egalite": (i_exact - math.floor(i_exact)) == Fraction(1, 2),
        "_float_faux": _bareme_float(b, float(r), float(n)) != i,
    }


def _bareme_float(b: Bareme, r: float, n: float) -> int:
    """Le même impôt du barème calculé naïvement en float : sert seulement à montrer que la grille discrimine."""
    total = 0.0
    nb = len(b.seuils)
    for k in range(nb):
        haut = r if k + 1 == nb else min(r, n * float(b.seuils[k + 1]))
        total += float(b.taux[k]) * max(0.0, haut - n * float(b.seuils[k]))
    return math.floor(total + 0.5)


# ----------------------------------------------------------------------------------------------- grille

SITUATIONS = [
    # (nom, situation, enfants, T, L, déclarants de 65 ans ou plus, zone)
    ("celibataire", "celibataire", 0, False, False, 0, "metropole"),
    ("ancien_parent_isole", "divorce_separe", 0, False, True, 0, "metropole"),
    ("couple", "marie_pacse", 0, False, False, 0, "metropole"),
    ("couple_1_enfant", "marie_pacse", 1, False, False, 0, "metropole"),
    ("couple_2_enfants", "marie_pacse", 2, False, False, 0, "metropole"),
    ("couple_3_enfants", "marie_pacse", 3, False, False, 0, "metropole"),
    ("parent_isole_1", "celibataire", 1, True, False, 0, "metropole"),
    ("parent_isole_3", "divorce_separe", 3, True, False, 0, "metropole"),
    ("veuf_1_enfant", "veuf", 1, False, False, 0, "metropole"),
    ("veuf_2_enfants", "veuf", 2, False, False, 0, "metropole"),
    ("retraite_seul", "celibataire", 0, False, False, 1, "metropole"),
    ("couple_retraite", "marie_pacse", 0, False, False, 2, "metropole"),
    ("reunion", "celibataire", 0, False, False, 0, "guadeloupe_martinique_reunion"),
    ("guyane_couple_1", "marie_pacse", 1, False, False, 0, "guyane_mayotte"),
]


def _foyer(situation: tuple, revenu: int, forme: int) -> dict:
    """Foyer de la grille ; `forme` répartit le revenu entre salaires, pensions et autres revenus."""
    _, sit, e, t, ll, a, zone = situation
    couple = sit == "marie_pacse"
    f = {"sit": sit, "e": e, "t": t, "l": ll, "a": a, "zone": zone, "s1": 0, "s2": 0, "p1": 0, "p2": 0, "x": 0}
    f["c"] = 0
    f["rfr"] = 0
    if forme == 0:
        f["x"] = revenu  # R = revenu exactement (hors âge) : égalités du barème
    elif forme == 1:
        f["s1"] = revenu - revenu // 3 if couple else revenu
        f["s2"] = revenu // 3 if couple else 0
    elif forme == 2:
        f["p1"] = revenu - revenu // 4 if couple else revenu
        f["p2"] = revenu // 4 if couple else 0
    else:
        f["s1"] = revenu // 2
        f["p1"] = revenu // 5
        f["x"] = revenu - revenu // 2 - revenu // 5 - 1_000
        f["c"] = revenu % 1_500
        f["rfr"] = revenu % 7_000
    return f


def grille(situation: tuple, complete: bool) -> list[dict]:
    """Foyers d'une situation : R exact (autres revenus) sur [0, 400 000], fenêtres denses, autres formes."""
    pas_r = 1 if complete else 101
    foyers = [_foyer(situation, revenu, 0) for revenu in range(0, 400_001, pas_r)]
    if not complete:
        # Fenêtres de R au pas de 1 € autour des seuils du barème et du cas C15.
        for centre in (11_547, 29_315, 58_630, 73_288, 182_516):
            foyers += [_foyer(situation, revenu, 0) for revenu in range(centre - 60, centre + 60)]
    for forme in (1, 2, 3):
        foyers += [_foyer(situation, r, forme) for r in range(0, 600_001, 211 if complete else 2_503)]
    return foyers


def menages_json(foyers: list[dict], territoires: dict) -> bytes:
    metro = next(t["id"] for t in territoires["territoires"] if not t["outre_mer"])
    om = next(t["id"] for t in territoires["territoires"] if t["outre_mer"])
    n = len(foyers)
    ids = list(range(1, n + 1))
    colonnes = [
        ("situation_familiale", "code", ["celibataire", "marie_pacse", "divorce_separe", "veuf"], "sit"),
        ("nb_enfants_charge", "entier", None, "e"),
        ("parent_isole", "booleen", None, "t"),
        ("ancien_parent_isole", "booleen", None, "l"),
        ("nb_declarants_65_ans_ou_plus", "entier", None, "a"),
        ("salaires_declarant1_euros", "euros_entiers", None, "s1"),
        ("salaires_declarant2_euros", "euros_entiers", None, "s2"),
        ("pensions_declarant1_euros", "euros_entiers", None, "p1"),
        ("pensions_declarant2_euros", "euros_entiers", None, "p2"),
        ("autres_revenus_nets_euros", "euros_entiers", None, "x"),
        ("charges_deductibles_euros", "euros_entiers", None, "c"),
        ("complement_rfr_euros", "euros_entiers", None, "rfr"),
        ("zone_outre_mer", "code", ["metropole", "guadeloupe_martinique_reunion", "guyane_mayotte"], "zone"),
    ]
    descr, table = [], {"id": ids, "menage": list(range(n))}
    for nom, type_, valeurs, cle in colonnes:
        d = {"nom": nom, "type": type_}
        if valeurs:
            d["valeurs"] = valeurs
        descr.append(d)
        table[nom] = [f[cle] for f in foyers]
    doc = {
        "format": "france2027.menages",
        "version_format": 1,
        "millesime": 2024,
        "graine_population": 0,
        "menages": {
            "id": ids,
            "territoire": [metro if f["zone"] == "metropole" else om for f in foyers],
            "poids": [1.0] * n,
        },
        "colonnes_foyers": descr,
        "foyers": table,
    }
    return json.dumps(doc).encode()


def params_json(variante: dict[str, int] | None) -> tuple[bytes, dict[str, float]]:
    doc = avec_parametres_jeu(json.loads(PARAMS_JEU.read_text(encoding="utf-8")))
    for p in doc["parametres"]:
        if variante and p["id"] in variante:
            p["centrale"] = p["basse"] = p["haute"] = variante[p["id"]]
    valeurs = {p["id"]: p["centrale"] for p in doc["parametres"] if p["id"].startswith("fiscal.ir.")}
    return json.dumps(doc).encode(), valeurs


@pytest.mark.parametrize("variante", [None, VARIANTE_2025], ids=["2024", "2025"])
def test_moteur_identique_a_la_reference_fraction(variante):
    complete = os.environ.get("F2027_GRILLE_COMPLETE") == "1"
    territoires = json.loads(TERRITOIRES.read_text(encoding="utf-8"))
    params, valeurs = params_json(variante)
    bareme = Bareme(valeurs)
    nombre = egalites = float_faux = 0
    for situation in SITUATIONS:
        foyers = grille(situation, complete)
        partie = moteur.Partie(menages_json(foyers, territoires), params, TERRITOIRES.read_bytes(), 0)
        sorties = json.loads(partie.sorties_foyers())
        for i, f in enumerate(foyers):
            attendu = reference(bareme, f)
            egalites += attendu["_egalite"]
            float_faux += attendu["_float_faux"]
            for col in COLONNES:
                obtenu = sorties[col][i]
                assert Fraction(obtenu) == attendu[col], (situation[0], col, f, obtenu, attendu[col])
        nombre += len(foyers)
    # La grille contient des égalités à 50 centimes, dont certaines qu'un float arrondit à tort.
    print(f"FIS-001 {'2025' if variante else '2024'} : {nombre} foyers, {egalites} égalités, {float_faux} float faux")
    assert egalites >= 100, egalites
    assert float_faux >= 1, float_faux


def test_cas_c15_c16():
    """Les deux égalités fixées par la fiche, sur la référence elle-même."""
    _, valeurs = params_json(None)
    b = Bareme(valeurs)
    assert imp(b, Fraction(182_516), Fraction(5, 2)) == (37_669, Fraction(7_533_700, 200))
    assert _bareme_float(b, 182_516.0, 2.5) == 37_668
    assert imp(b, Fraction(11_547), Fraction(1))[0] == 6
    c16 = reference(b, _foyer(SITUATIONS[0], 11_547, 0))
    assert (c16["ir_avant_decote_euros"], c16["ir_droits_simples_euros"]) == (6, 0)


def test_paquet_de_jeu_agregats_non_nuls():
    """Le paquet de jeu complet se charge et donne des agrégats de FIS-001 non nuls pour chaque territoire.

    Sans `data/jeu/menages.json`, le test est sauté, sauf si `F2027_EXIGER_MOTEUR=1` (CI, `make test`) : il
    échoue alors, comme les autres tests du moteur.
    """
    if not MENAGES_JEU.exists():
        if os.environ.get("F2027_EXIGER_MOTEUR") == "1":
            pytest.fail(f"{MENAGES_JEU.relative_to(RACINE)} absent alors que F2027_EXIGER_MOTEUR=1")
        pytest.skip("data/jeu/menages.json absent (pipeline de population non lancé)")
    params = json.dumps(avec_parametres_jeu(json.loads(PARAMS_JEU.read_text(encoding="utf-8")))).encode()
    partie = moteur.Partie(MENAGES_JEU.read_bytes(), params, TERRITOIRES_JEU.read_bytes(), 1)
    territoires = json.loads(partie.agregats_territoires())
    assert len(territoires) == 14
    for t in territoires:
        assert t["foyers_synthetiques"] > 0, t
        assert t["ir_droits_simples_total_euros"] > 0, t
        assert t["revenu_apres_ir_median_euros"] > 0, t
    national = json.loads(partie.agregat_national())
    # Somme séquentielle sans compensation (ADR 0003-D7) ; `sum()` de Python 3.12 compense, d'où la boucle.
    total = 0.0
    for t in territoires:
        total += t["ir_droits_simples_total_euros"]
    assert national["ir_droits_simples_total_euros"] == total
