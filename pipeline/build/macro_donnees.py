"""Données de calage de MAC-001, FIN-001 et TRA-001 pour `macro.json` (J1-C1-3b), appelées par `macro.construire`.

Fonctions pures sur les intermédiaires ; aucune constante économique. Chaque valeur porte sa nature :

* `observe` : valeur publiée ; `derive` : calcul comptable sur des valeurs publiées ; `estime` : calcul qui suppose
  une forme (interpolation, proxy), méthode écrite à côté ;
* `projection` : projection publiée ; `sentier_reference` : aucune donnée, le moteur prend le sentier de référence ;
* `a_relever` : la source existe mais n'est pas lisible par le pipeline (PDF, site fermé aux agents) : un humain ou
  l'économiste de la fiche relève la valeur ; `non_publie` : aucune source ouverte ; `non_isole` : la grandeur est
  comprise dans une autre ligne publiée.

`null` signifie toujours « pas de donnée », jamais zéro.
"""

from __future__ import annotations

import math
from collections import defaultdict

# ------------------------------------------------------------------------------------------------ TES (MAC-001)

# Nomenclature du tableau symétrique : 65 produits (A64 de la CPA 2.1, loyers imputés séparés).
TES_PRODUITS = [
    "CPA_A01", "CPA_A02", "CPA_A03", "CPA_B", "CPA_C10-12", "CPA_C13-15", "CPA_C16", "CPA_C17", "CPA_C18",
    "CPA_C19", "CPA_C20", "CPA_C21", "CPA_C22", "CPA_C23", "CPA_C24", "CPA_C25", "CPA_C26", "CPA_C27", "CPA_C28",
    "CPA_C29", "CPA_C30", "CPA_C31_32", "CPA_C33", "CPA_D", "CPA_E36", "CPA_E37-39", "CPA_F", "CPA_G45", "CPA_G46",
    "CPA_G47", "CPA_H49", "CPA_H50", "CPA_H51", "CPA_H52", "CPA_H53", "CPA_I", "CPA_J58", "CPA_J59_60", "CPA_J61",
    "CPA_J62_63", "CPA_K64", "CPA_K65", "CPA_K66", "CPA_L68A", "CPA_L68B", "CPA_M69_70", "CPA_M71", "CPA_M72",
    "CPA_M73", "CPA_M74_75", "CPA_N77", "CPA_N78", "CPA_N79", "CPA_N80-82", "CPA_O", "CPA_P", "CPA_Q86",
    "CPA_Q87_88", "CPA_R90-92", "CPA_R93", "CPA_S94", "CPA_S95", "CPA_S96", "CPA_T", "CPA_U",
]  # fmt: skip
# Emplois finals du tableau (colonnes), dans l'ordre ; la somme des importations induites égale les importations.
TES_EMPLOIS = ["P3_S14", "P3_S15", "P3_S13", "P51G", "P5M", "P6"]
# Contenus de MAC-001 (section 6) → (emplois du tableau, lignes retenues ou None, nature, méthode)
MU = {
    "mu_C": (["P3_S14", "P3_S15"], None, "derive", "dépense de consommation finale des ménages et des ISBLSM"),
    "mu_H": (
        ["P51G"],
        ["CPA_F"],
        "estime",
        "FBCF en produits de la construction seulement (le tableau ne ventile pas la FBCF par secteur) ; "
        "dénominateur aux prix de base",
    ),
    "mu_I": (["P51G"], None, "estime", "FBCF de tous les secteurs (le tableau ne la ventile pas par secteur)"),
    "mu_G": (
        ["P3_S13"],
        None,
        "estime",
        "dépense de consommation finale des APU, production non marchande comprise : contenu par euro de "
        "consommation publique, pas par euro d'achats (eco-macro choisit la base qui le porte)",
    ),
    "mu_GI": (["P51G"], None, "estime", "FBCF de tous les secteurs, comme mu_I"),
    "mu_X": (["P6"], None, "derive", "exportations de biens et services"),
}


def _resoudre(a: list[list[float]], b: list[float]) -> list[float]:
    """Solution de a·x = b par élimination de Gauss avec pivot partiel (ordre fixe : déterministe)."""
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for k in range(n):
        p = max(range(k, n), key=lambda i: (abs(m[i][k]), -i))
        if m[p][k] == 0.0:
            raise ValueError("TES : matrice (I − A) singulière")
        m[k], m[p] = m[p], m[k]
        for i in range(k + 1, n):
            f = m[i][k] / m[k][k]
            if f:
                for j in range(k, n + 1):
                    m[i][j] -= f * m[k][j]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (m[i][n] - sum(m[i][j] * x[j] for j in range(i + 1, n))) / m[i][i]
    return x


def contenus_importations(
    tes: list[dict], annee: int, produits: list[str] = TES_PRODUITS, emplois_finals: list[str] = TES_EMPLOIS, mu=MU
) -> dict:
    """Contenus en importations directs et indirects des emplois finals (inverse de Leontief domestique)."""
    c = {(r["flux"], r["ligne"], r["colonne"]): r["valeur"] for r in tes if r["annee"] == annee}
    if not c:
        raise ValueError(f"TES : aucune cellule pour {annee}")
    prod = produits
    x = [c[("TOTAL", "P1", j)] for j in prod]
    if abs(sum(x) - c[("TOTAL", "P1", "TOTAL")]) > 1e-6 * c[("TOTAL", "P1", "TOTAL")]:
        raise ValueError(f"TES {annee} : la production des 65 produits ne fait pas la production totale")
    inv_x = [1 / v if v else 0.0 for v in x]  # produit sans production (CPA_U) : colonne nulle
    dom = [[c.get(("DOM", i, j), 0.0) * inv_x[jj] for jj, j in enumerate(prod)] for i in prod]
    m_coef = [sum(c.get(("IMP", i, j), 0.0) for i in prod) * inv_x[jj] for jj, j in enumerate(prod)]
    i_moins_a = [[(1.0 if i == j else 0.0) - dom[i][j] for j in range(len(prod))] for i in range(len(prod))]

    def induites(colonnes, lignes=None):
        lignes = lignes or prod
        f_dom = [sum(c.get(("DOM", i, u), 0.0) for u in colonnes) if i in lignes else 0.0 for i in prod]
        directes = sum(c.get(("IMP", i, u), 0.0) for i in lignes for u in colonnes)
        y = _resoudre(i_moins_a, f_dom)
        indirectes = sum(mc * yy for mc, yy in zip(m_coef, y, strict=True))
        if lignes is prod:
            total = sum(c[("TOTAL", "P2_ADJ", u)] for u in colonnes)  # prix d'acquisition (taxes nettes comprises)
        else:
            total = sum(c.get(("TOTAL", i, u), 0.0) for i in lignes for u in colonnes)  # prix de base
        return directes, indirectes, total

    emplois = {}
    somme = 0.0
    for u in emplois_finals:
        d, ind, tot = induites([u])
        somme += d + ind
        emplois[u] = {
            "total_euros": round(tot * 1e6),
            "importations_directes_euros": round(d * 1e6),
            "importations_indirectes_euros": round(ind * 1e6),
            "contenu_importations": round((d + ind) / tot, 6),
        }
    importations = sum(c.get(("IMP", i, "TU"), 0.0) for i in prod)
    contenus = {}
    for nom, (cols, lignes, nature, methode) in mu.items():
        d, ind, tot = induites(cols, lignes)
        contenus[nom] = {
            "valeur": round((d + ind) / tot, 6),
            "nature": nature,
            "emplois_tes": cols,
            "produits": lignes or "tous",
            "methode": methode,
        }
    return {
        "annee": annee,
        "unite": "part des importations directes et indirectes dans l'emploi final (prix d'acquisition)",
        "methode": "μ_u = (M_u + m·(I − A_d)⁻¹·f_u^dom) / F_u : M_u importations directes de l'emploi u, A_d "
        "coefficients techniques intérieurs, m importations intermédiaires par unité produite, F_u emploi u total",
        "emplois": emplois,
        "controle": {
            "importations_induites_euros": round(somme * 1e6),
            "importations_euros": round(importations * 1e6),
        },
        "contenus": contenus,
    }


# ------------------------------------------------------------------------------------- dette (MAC-001)

DETENTEURS = {  # secteur du cœur → secteurs détenteurs de gov_10dd_ggd
    "menages": ("S11_S14_S15",),
    "entreprises": ("S121", "S122_S123", "S124-S129"),
    "reste_du_monde": ("S2",),
}


def detention_dette(lignes: list[dict], annee_max: int) -> dict:
    v = defaultdict(dict)
    for r in lignes:
        v[r["annee"]][r["detenteur"]] = r["valeur"]
    annees = [a for a in v if a <= annee_max and v[a].get("S1_S2") is not None]
    if not annees:
        return {
            "annee": None,
            "parts": {k: None for k in DETENTEURS},
            "nature": "non_publie",
            "methode": "Eurostat ne publie la dette de la France par détenteur qu'à partir de 2020 (gov_10dd_ggd) ; "
            "aucune autre source ouverte lisible par le pipeline",
        }
    a = max(annees)
    montants = {k: sum(v[a][s] for s in ss) for k, ss in DETENTEURS.items()}
    total = v[a]["S1_S2"]
    if abs(sum(montants.values()) - total) > 1e-3 * total:
        raise ValueError(f"dette par détenteur {a} : somme des détenteurs ≠ total")
    return {
        "annee": a,
        "parts": {k: round(x / total, 6) for k, x in montants.items()},
        "nature": "estime",
        "methode": "fin d'année ; entreprises = sociétés financières (banque centrale, banques, autres) ; ménages = "
        "sociétés non financières, ménages et ISBLSM, que la publication ne sépare pas (majorant des ménages) ; "
        "reste du monde = non-résidents",
        "montants_euros": {k: round(x * 1e6) for k, x in montants.items()},
    }


# --------------------------------------------------------------------------------------------- FIN-001

THETA = ["remunerations", "achats", "investissement", "pensions", "transferts_actifs", "autres", "interets"]
SOUS_SECTEURS = {"apuc": "S1311", "asso": "S1314", "apul": "S1313"}
L_DEP = {  # lignes des tableaux 3.201 à 3.212 (côté dépenses)
    "D1": "Rémunération des salariés (D1)",
    "P2": "Consommation intermédiaire (P2)",
    "D632": "Transferts sociaux en nature de produits marchands (D632)",
    "ANF": "Acquisitions moins cessions d'actifs non financiers",
    "D62": "Prestations sociales autres que transferts sociaux en nature (D62)",
    "D3": "Subventions (D3)",
    "D7": "Autres transferts courants (D7 hors D73)",
    "D9": "Transferts en capital à payer (D9p hors D995p)",
    "D29": "Autres impôts sur la production (D29)",
    "D4": "Revenus de la propriété autres que les intérêts (D4 hors D41)",
    "D5": "Impôts courants sur le revenu et le patrimoine (D5)",
    "D41": "Intérêts (D41)",
    "D73": "Transferts courants entre administrations publiques (D73)",
    "TOT": "Total des dépenses",
}
L_REC = {
    "D73": "Transferts courants entre administrations publiques  (D73 hors D733)",
    "D733": "Transferts de recettes fiscales  (D733)",
    "TOT": "Total des recettes",
}
B9NF = "Capacité (+) ou besoin (-) de financement (B9NF)"
FONCTIONS_PENSIONS = ("GF1002", "GF1003")  # vieillesse, survivants
FONCTION_CHOMAGE = "GF1005"
IMPOTS = {  # ligne de la table des impôts de FIN-001 → libellés du tableau 3.217
    "tva": ["Taxe sur la valeur ajoutée (TVA) (D211)"],
    "csg": ["Contribution sociale généralisée (CSG) (**)"],
    "is": ["Impôt sur les sociétés (IS), avant crédits d'impôt"],
    "ir": ["Impôt sur le revenu des personnes physiques (IRPP), avant crédits d'impôt"],
    "accises_energetiques": [
        "Accises sur les produits énergétiques (TICPE)",
        "Accises sur le gaz naturel (TICGN)",
        "Autres taxes sur l'énergie",
    ],
    "cotisations_sociales": ["Cotisations sociales effectives"],
}


class Apu:
    """Accès aux tableaux annuels des APU (intermédiaire insee_comptes)."""

    def __init__(self, comptes: list[dict], impots: list[dict], fonctions: list[dict]):
        self.c = {(r["secteur"], r["cote"], r["libelle"], r["annee"]): r["valeur_milliards"] for r in comptes}
        self.i: dict[tuple[str, int], float | None] = {}
        for r in impots:
            if r["niveau"] <= 2:  # lignes d'impôts, pas les « dont »
                self.i.setdefault((r["libelle"], r["annee"]), r["valeur_milliards"])
        self.f = {(r["secteur"], r["operation"], r["fonction"], r["annee"]): r["valeur_milliards"] for r in fonctions}
        self.annees = sorted({r["annee"] for r in comptes})

    def dep(self, secteur: str, cle: str, annee: int) -> float:
        v = self.c.get((secteur, "depenses", L_DEP[cle], annee))
        if v is None:
            raise ValueError(f"comptes des APU : {secteur} {L_DEP[cle]!r} {annee} absent")
        return v

    def rec(self, secteur: str, cle: str, annee: int) -> float:
        v = self.c.get((secteur, "recettes", L_REC[cle], annee))
        if v is None:
            raise ValueError(f"comptes des APU : {secteur} {L_REC[cle]!r} {annee} absent")
        return v

    def solde(self, secteur: str, annee: int) -> float:
        return self.c[(secteur, "soldes", B9NF, annee)]

    def fonction(self, secteur: str, op: str, fonctions: tuple[str, ...], annee: int) -> float:
        vals = [self.f.get((secteur, op, g, annee)) for g in fonctions]
        if None in vals:
            # Cellule vide : vaut zéro seulement si les fonctions publiées (niveau 1) font le total de l'opération,
            # ce qui prouve que la case vide ne cache aucun montant.
            total = self.f.get((secteur, op, "_Z", annee))
            niveau1 = [
                v for (s, o, g, a), v in self.f.items() if (s, o, a) == (secteur, op, annee) and len(g) == 4 and v
            ]
            if total is None or abs(sum(niveau1) - total) > 1e-3 * max(abs(total), 1):
                raise ValueError(f"dépenses par fonction : {secteur} {op} {fonctions} {annee} absent")
            for g, v in zip(fonctions, vals, strict=True):
                parent = self.f.get((secteur, op, g[:4], annee))
                enfants = [
                    x
                    for (s, o, gg, a), x in self.f.items()
                    if (s, o, a) == (secteur, op, annee) and len(gg) == 6 and gg[:4] == g[:4] and x
                ]
                if v is None and parent and abs(sum(enfants) - parent) > 1e-3 * abs(parent):
                    raise ValueError(f"dépenses par fonction : {secteur} {op} {g} {annee} vide, sous-fonctions ≠ total")
            vals = [v or 0.0 for v in vals]
        return sum(vals)

    def impot(self, libelle: str, annee: int) -> float:
        v = self.i.get((libelle, annee))
        if v is None:
            raise ValueError(f"tableau 3.217 : {libelle!r} {annee} absent")
        return v

    def types(self, secteur: str, annee: int) -> dict[str, float]:
        """Dépense typée de FIN-001 d'un (sous-)secteur, en milliards, et transferts internes versés."""
        d = lambda k: self.dep(secteur, k, annee)  # noqa: E731
        pensions = self.fonction(secteur, "D62", FONCTIONS_PENSIONS, annee)
        t = {
            "remunerations": d("D1"),
            "achats": d("P2") + d("D632"),
            "investissement": d("ANF"),
            "pensions": pensions,
            "transferts_actifs": d("D62") - pensions,
            "autres": d("D3") + d("D7") + d("D9") + d("D29") + d("D4") + d("D5"),
            "interets": d("D41"),
        }
        internes = d("D73")
        if abs(sum(t.values()) + internes - d("TOT")) > 1e-4 * d("TOT") + 0.002:
            raise ValueError(f"{secteur} {annee} : dépense typée + transferts internes ≠ total des dépenses")
        return t | {"_internes": internes}


def fin001(apu: Apu, is_rows: list[dict], annee: int, total_recettes_trim: int, total_depenses_trim: int) -> dict:
    """Recettes observées, assiettes légales, dépense typée par sous-secteur, transferts internes, chômage, APUL.

    Montants annuels en euros, au niveau du départ : structure de l'année `annee` (dernière année publiée au départ),
    multipliée par 4 × total trimestriel de départ (comptes_depart) / total annuel de l'année (tableau 3.201) ; un
    facteur pour les recettes, un pour les dépenses. Ainsi Σ recettes / 4 et Σ dépenses / 4 égalent exactement les
    totaux de `comptes_depart.administrations`.
    """
    f_r = 4 * total_recettes_trim / (apu.rec("S13", "TOT", annee) * 1e9)
    f_d = 4 * total_depenses_trim / (apu.dep("S13", "TOT", annee) * 1e9)
    eur_r = lambda md: round(md * 1e9 * f_r)  # noqa: E731
    eur_d = lambda md: round(md * 1e9 * f_d)  # noqa: E731

    # Recettes observées (table des impôts de FIN-001)
    rec = {}
    for ligne, libelles in IMPOTS.items():
        rec[ligne] = {"valeur": eur_r(sum(apu.impot(lib, annee) for lib in libelles)), "nature": "derive"}
    rec["composante_carbone"] = {
        "valeur": None,
        "nature": "non_isole",
        "note": "comprise dans accises_energetiques (TICPE, TICGN) ; non isolée dans les comptes publiés",
    }
    rec["autres_prelevements"] = {
        "valeur": 4 * total_recettes_trim - sum(x["valeur"] for x in rec.values() if x["valeur"] is not None),
        "nature": "derive",
        "note": "total des recettes des APU (tableau 3.201) moins les lignes ci-dessus : autres impôts, recettes "
        "non fiscales, impôts et cotisations non recouvrables",
    }

    # Assiettes légales (fiches FIS-002 à FIS-005)
    bi = defaultdict(dict)
    for r in is_rows:
        bi[r["annee"]][r["taux"]] = r["milliards"]
    annees_is = [a for a in bi if a <= annee and bi[a].get("25") is not None]
    if annees_is:
        b = max(annees_is)
        f_b = 4 * total_recettes_trim / (apu.rec("S13", "TOT", b) * 1e9)
        meth = (
            f"bénéfice imposable de {b} (DGFiP n° 39, graphique 2) × 4 × recettes trimestrielles de départ / "
            f"recettes des APU de {b}"
        )
        is_ass = {
            "taux_normal": {"valeur": round(bi[b]["25"] * 1e9 * f_b), "nature": "derive", "annee": b, "methode": meth},
            "taux_reduit": {"valeur": round(bi[b]["15"] * 1e9 * f_b), "nature": "derive", "annee": b, "methode": meth},
        }
    else:
        note = "bénéfice imposable par taux publié à partir de 2018 (DGFiP n° 39)"
        is_ass = {k: {"valeur": None, "nature": "non_publie", "note": note} for k in ("taux_normal", "taux_reduit")}
    a_relever = lambda note: {"valeur": None, "nature": "a_relever", "note": note}  # noqa: E731
    repss = "dss-repss-financement-placss-2024, p. 31 (PDF) : valeur d'un point de CSG par assiette, relevé humain"
    assiettes = {
        "csg": {"activite": a_relever(repss), "remplacement": a_relever(repss), "patrimoine": a_relever(repss)},
        "tva": {"taux_normal": a_relever("tresor-eco-371-tva-2025, inaccessible aux agents : relevé humain")},
        "is": is_ass,
        "carbone": {"emissions_tonnes_co2": a_relever("FIS-005, contrat de données : source à relever")},
    }

    # Dépense typée par sous-secteur, consolidée par l'écart
    apu_types = apu.types("S13", annee)
    depenses: dict[str, dict] = {}
    for th in THETA:
        ligne = {k: eur_d(apu.types(s, annee)[th]) for k, s in SOUS_SECTEURS.items()}
        ligne["ecart_consolidation"] = eur_d(apu_types[th]) - sum(ligne.values())
        depenses[th] = ligne
    residu = 4 * total_depenses_trim - sum(sum(v.values()) for v in depenses.values())
    depenses["autres"]["ecart_consolidation"] += residu  # arrondis : Σ = 4 × total trimestriel exactement
    internes = {}
    for k, s in SOUS_SECTEURS.items():
        internes[k] = {
            "verses": eur_d(apu.types(s, annee)["_internes"]),
            "recus": eur_d(apu.rec(s, "D73", annee) + apu.rec(s, "D733", annee)),
        }
    apul = {
        "depenses": eur_d(apu.dep("S1313", "TOT", annee)),
        "recettes": eur_r(apu.rec("S1313", "TOT", annee)),
        "capacite_financement_publiee": round(apu.solde("S1313", annee) * 1e9),
    }
    return {
        "annee_structure": annee,
        "facteur_recettes": round(f_r, 9),
        "facteur_depenses": round(f_d, 9),
        "recettes_observees": rec,
        "assiettes_legales": assiettes,
        "depenses": depenses,
        "transferts_internes": internes,
        "depense_chomage": eur_d(apu.fonction("S13", "D62", (FONCTION_CHOMAGE,), annee)),
        "apul": apul,
        "residu_arrondi_depenses": residu,
    }


def apul_scenario(apu: Apu, annee: int) -> dict[str, float | None]:
    """Dépenses et recettes annuelles publiées des APUL pour une année (milliards), ou None."""
    if annee not in apu.annees:
        return {"depenses": None, "recettes": None}
    return {"depenses": apu.dep("S1313", "TOT", annee), "recettes": apu.rec("S1313", "TOT", annee)}


def indice_retraites(cor: list[dict], annee0: int, annees: range) -> dict[int, tuple[float, str]]:
    """Indice annuel du nombre de retraités (1 en annee0) et nature de chaque année, par les taux du COR."""

    def periode(a):  # taux qui mène de a à a + 1
        p = [r for r in cor if r["debut"] <= a < r["fin"]]
        if len(p) != 1:
            raise ValueError(f"COR : aucune sous-période unique pour {a} → {a + 1}")
        return p[0]

    out = {annee0: (1.0, "projection" if periode(annee0)["debut"] >= 2025 else "estime")}
    for a in range(annee0, max(annees)):
        p = periode(a)
        nat = "projection" if p["debut"] >= 2025 else "estime"
        out[a + 1] = (out[a][0] * (1 + p["croissance_annuelle"]), nat)
    for a in range(annee0 - 1, min(annees) - 1, -1):
        p = periode(a)
        out[a] = (out[a + 1][0] / (1 + p["croissance_annuelle"]), "projection" if p["debut"] >= 2025 else "estime")
    return out


# --------------------------------------------------------------------------------------------- TRA-001

BORNES_TRANCHES = [0.0, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2.0, 2.25, 2.5, 2.75, 3.0, 3.25, 3.5]
ANCRES = {"D1": 10, "Q1": 25, "D5": 50, "Q3": 75, "D9": 90, "C95": 95, "C99": 99}


def _annuel(rows: list[dict], annee: int) -> dict[str, float]:
    return {r["indicateur"]: r["euros"] for r in rows if r["annee"] == annee}


def tranches_salaires(centiles: list[dict], quantiles: list[dict], smic: list[dict], annee: int) -> dict:
    """Table des tranches de salaire de TRA-001 en multiples du Smic, pour une année des séries longues.

    Forme de la distribution : centiles 5 à 99 de l'année des centiles publiés (2024), recalés sur les quantiles
    publiés de l'année (D1, Q1, D5, Q3, D9, C95, C99) par un rapport interpolé linéairement entre ancres ; fonction de
    répartition linéaire entre centiles ; 5 % du bas au 5e centile ; 1 % du haut à la moyenne qui ferme la moyenne
    publiée.
    """
    q = _annuel(quantiles, annee)
    s = _annuel(smic, annee)
    if not q or "SMICNA" not in s:
        raise ValueError(f"tranches de salaire : quantiles ou Smic absents pour {annee}")
    a_c = centiles[0]["annee"]
    qc = _annuel(quantiles, a_c)
    cent = {r["centile"]: r["euros_mensuels"] * 12 for r in centiles}
    smic_na = s["SMICNA"]
    # Forme : centiles de l'année a_c en multiples de leur propre ancre (quantiles publiés de a_c s'ils existent,
    # sinon les centiles eux-mêmes), recalés sur les ancres de l'année.
    ref = {u: (qc[k] if qc else cent[u]) for k, u in ANCRES.items()}
    rap = {u: q[k] / ref[u] for k, u in ANCRES.items()}
    us = sorted(rap)

    def rapport(u):
        if u <= us[0]:
            return rap[us[0]]
        for a, b in zip(us, us[1:], strict=False):
            if a <= u <= b:
                return rap[a] + (rap[b] - rap[a]) * (u - a) / (b - a)
        return rap[us[-1]]

    x = {u: cent[u] * rapport(u) / smic_na for u in range(5, 100)}
    moyenne = q["MOYENNE"] / smic_na
    segments = [(x[5], x[5], 0.05)]  # bas : 5 % au 5e centile (majorant de leur salaire)
    segments += [(x[u], x[u + 1], 0.01) for u in range(5, 99)]
    haut = (moyenne - sum(w * (a + b) / 2 for a, b, w in segments)) / 0.01
    if haut <= x[99]:
        raise ValueError(f"tranches {annee} : moyenne du centile du haut ({haut:.2f}) sous le 99e centile")
    segments.append((haut, haut, 0.01))
    bornes = BORNES_TRANCHES + [math.inf]
    n = [0.0] * (len(bornes) - 1)
    masse = [0.0] * (len(bornes) - 1)
    for a, b, w in segments:
        for k in range(len(n)):
            lo, hi = bornes[k], bornes[k + 1]
            if b == a:
                if lo <= a < hi:
                    n[k] += w
                    masse[k] += w * a
                continue
            o_lo, o_hi = max(a, lo), min(b, hi)
            if o_hi > o_lo:
                part = w * (o_hi - o_lo) / (b - a)
                n[k] += part
                masse[k] += part * (o_lo + o_hi) / 2
    tot_m = sum(masse)
    tranches = []
    for k in range(len(n)):
        tranches.append(
            {
                "borne_basse_smic": bornes[k],
                "borne_haute_smic": None if math.isinf(bornes[k + 1]) else bornes[k + 1],
                "salaire_moyen_smic": round(masse[k] / n[k], 6) if n[k] > 0 else None,
                "part_emploi": round(n[k], 6),
                "part_masse_salariale": round(masse[k] / tot_m, 6),
                "part_non_qualifies": None,
            }
        )
    return {
        "annee": annee,
        "annee_forme": a_c,
        "convention": "multiples du Smic horaire brut de l'année, rapporté au salaire horaire brut ; estimés par le "
        "rapport des salaires nets annuels en équivalent temps plein au Smic net annuel (35 heures)",
        "champ": "salariés du secteur privé, apprentis et stagiaires compris, hors agriculture et particuliers "
        "employeurs (base Tous salariés)",
        "smic_net_annuel_euros": smic_na,
        "salaire_moyen_smic": round(moyenne, 6),
        "nature": "estime",
        "methode": f"centiles 5 à 99 de {a_c} (Insee Première n° 2079) recalés sur D1, Q1, D5, Q3, D9, C95 et C99 de "
        f"{annee} (séries longues) par un rapport interpolé linéairement ; répartition linéaire entre centiles ; les 5 % "
        "du bas au 5e centile ; le 1 % du haut à la moyenne qui ferme la moyenne publiée ; rapport des salaires nets "
        "assimilé au rapport des salaires bruts",
        "part_non_qualifies": {
            "nature": "non_publie",
            "note": "aucune source ouverte ne croise tranche de salaire et qualification ; contrôle R2 de TRA-001 "
            "non calculable",
        },
        "tranches": tranches,
    }
