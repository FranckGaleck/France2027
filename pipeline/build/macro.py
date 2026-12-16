"""macro.json : entrées du cœur macro (ADR 0003, amendement A4b, point 15 ; docs/DATA_CONTRACTS.md, section « Entrées
du cœur macro »), pour le jeu et pour les paquets de validation de 2012 (épisode CICE) et de 2020 (IR-2020).

Quatre fichiers écrits :

* `data/jeu/macro.json` : départ du jeu (trimestre qui précède le mois de départ de `params/jeu/calendrier.yaml`) ;
* `validation/paquets/2012/macro.json` : départ en janvier 2013, `trimestre_depart` = 2012T4 ;
* `validation/paquets/2020/macro.json` : départ en janvier 2021, `trimestre_depart` = 2020T4, comptes de 2020
  (ADR 0005-A1, point 5) ;
* `validation/paquets/2012/population_ir.json` : indices de revenu nominal de 2020 à 2012, pour ramener la
  population de l'IR du paquet 2020 aux revenus de 2012, sous la législation de l'IR de 2012 (ADR 0005-A1,
  points 1 et 4 ; biais déclaré).

Le calendrier d'un paquet de validation (`jeu.calendrier.depart_annee` et `depart_mois` de son `params.json`) est
dérivé de `trimestre_depart` par le constructeur `params_millesimes`.

Règles de construction (le détail est dans le contrat) :

* **Comptes de départ** : si le trimestre de départ est publié, ses comptes ; sinon la **moyenne des quatre
  derniers trimestres publiés**, ramenée au PIB en valeur du trimestre de départ (même facteur pour tous les flux :
  les identités comptables publiées sont conservées). Montants trimestriels en euros courants entiers.
* **Trimestres de scénario** entre le dernier trimestre publié et le départ : PIB en volume et chaque déflateur au
  rythme moyen de leurs huit derniers trimestres publiés ; emploi et chômage maintenus ; dette et patrimoines
  financiers nets prolongés par les capacités de financement (invariants I3 et I6, sans ajustement).
* **Volumes** en euros du trimestre de départ (indices de prix égaux à 1 au départ).
* **Scénario exogène** : valeur observée quand elle existe ; sinon projection publiée (population active) ou
  valeur `null` de nature `sentier_reference`, qui renvoie au sentier de référence de MAC-001.

Aucune constante économique : toutes les valeurs viennent des intermédiaires `insee_bdm`, `insee_comptes` et
`bce_irs`, de `data/jeu/menages.json` et de `params/jeu/calendrier.yaml`. Le check() ne lit que les fichiers
versionnés (et les intermédiaires s'ils existent) : il passe en CI sans cache.
"""

from __future__ import annotations

import json
import math
from collections import defaultdict
from pathlib import Path

import yaml

from ..core import paths
from ..core.store import atomic_write_text, dumps_jeu, interim_exists, load_table
from . import macro_donnees as md

REQUIRES = ["insee_bdm", "insee_comptes", "bce_irs", "eurostat", "cor", "dgfip_is"]
PRODUCES = [
    "macro.json",
    "validation/paquets/2012/macro.json",
    "validation/paquets/2020/macro.json",
    "validation/paquets/2012/population_ir.json",
]
FORMAT = "france2027.macro"
FORMAT_POPULATION_IR = "france2027.population_ir"
TAILLE_MAX = 200_000  # 0,2 Mo, budget de l'état initial (53-pipeline.md)
NB_HISTORIQUE = 8
NB_SCENARIO = 52
FENETRE = 4  # trimestres publiés moyennés pour les comptes d'un départ non publié
RYTHME = 8  # trimestres publiés pour le rythme des trimestres de scénario
TOLERANCE = 1e-9  # invariants : |écart| ≤ 1e-9 × PIB nominal du trimestre (A4b, point 17)
# Paquets de validation : millésime → mois de départ (janvier 2013 : A4b, point 15 ; janvier 2021 : ADR 0005-A1,
# point 5). Le trimestre de départ est celui qui précède ce mois.
DEPARTS_VALIDATION = {2012: (2013, 1), 2020: (2021, 1)}
MILLESIME_2012 = 2012
ANNEE_POPULATION_IR = 2020

SECTEURS = {  # secteur du cœur macro → secteurs institutionnels des comptes trimestriels
    "menages": ("S14", "S15"),
    "entreprises": ("S11", "S12"),
    "administrations": ("S13",),
    "reste_du_monde": ("S2",),
}
# Branches : nomenclature agrégée A10 de la NAF rév. 2, construite sur les A17 des comptes trimestriels.
BRANCHES = [
    ("AZ", "Agriculture, sylviculture et pêche", ("A17-AZ",)),
    (
        "BE",
        "Industrie manufacturière, industries extractives et autres",
        ("A17-C1", "A17-C2", "A17-C3", "A17-C4", "A17-C5", "A17-DE"),
    ),
    ("FZ", "Construction", ("A17-FZ",)),
    ("GI", "Commerce, transports, hébergement et restauration", ("A17-GZ", "A17-HZ", "A17-IZ")),
    ("JZ", "Information et communication", ("A17-JZ",)),
    ("KZ", "Activités financières et d'assurance", ("A17-KZ",)),
    ("LZ", "Activités immobilières", ("A17-LZ",)),
    ("MN", "Activités spécialisées, scientifiques et techniques, services administratifs et de soutien", ("A17-MN",)),
    ("OQ", "Administration publique, enseignement, santé humaine et action sociale", ("A17-OQ",)),
    ("RU", "Autres activités de services", ("A17-RU",)),
]
# L'emploi salarié régional réunit C2 et DE (A17-C2DE).
BRANCHES_REGIONALES = {b: tuple("A17-C2DE" if c in ("A17-C2", "A17-DE") else c for c in a17) for b, _, a17 in BRANCHES}
DOM = {"D971": "01", "D972": "02", "D973": "03", "D974": "04"}  # Mayotte absente de l'emploi salarié régional
COMPOSANTES = [  # composante de la demande : (champ, secteurs de la FBCF ou de la consommation dans cnt_pib)
    ("consommation_menages", [("P3", "S14"), ("P3", "S15")]),
    ("consommation_apu", [("P3", "SO")]),
    ("investissement_menages", [("P51M", "S14")]),
    ("investissement_entreprises", [("P51S", "S11"), ("P51B", "S12"), ("P51P", "S15")]),
    ("investissement_apu", [("P51G", "S13")]),
    ("exportations", [("P6", "SO")]),
    ("importations", [("P7", "SO")]),
]
RECETTES = [  # ligne → (opération, compte) des recettes des APU ; « autres_recettes » = TOTR − somme
    ("tva", [("D211", "R")]),
    ("autres_impots_sur_les_produits", [("D212", "R"), ("D214", "R")]),
    ("impots_sur_la_production", [("D29", "R")]),
    ("impots_courants_sur_le_revenu", [("D51", "R")]),
    ("autres_impots_courants", [("D59", "R")]),
    ("impots_en_capital", [("D91", "R")]),
    ("cotisations_sociales", [("D61", "R")]),
]
DEPENSES = [
    ("remunerations", [("D1", "E")]),
    ("consommations_intermediaires", [("P2", "E")]),
    ("prestations_sociales_en_especes", [("D62", "E")]),
    ("transferts_sociaux_en_nature_marchands", [("D632Z", "E")]),
    ("interets", [("D41", "E")]),
    ("subventions", [("D3", "E")]),
    ("investissement", [("P51G", "E")]),
]
VARIABLES_PUBLIEES = [
    "pib.croissance_trimestrielle",
    "chomage.taux",
    "prix.inflation",
    "apu.solde_part_pib",
    "apu.dette_part_pib",
    "taux.prime_de_risque",
]
EXOGENES = [
    "demande_mondiale.croissance",
    "prix_etrangers.croissance",
    "population_active",
    "taux_allemand_10_ans",
    # FIN-001 (J1-C1-3b), ajoutés en fin
    "retraites_effectifs.indice",
    "apul.depenses",
    "apul.recettes",
]
NATURES_SCENARIO = ("observe", "scenario", "projection", "estime", "sentier_reference")
NATURES_VIDES = ("sentier_reference", "a_relever", "non_publie", "non_isole")
BORNES_TRA_REQUISES = (1.0, 1.3, 1.6, 2.0, 2.5, 3.5)  # TRA-001, relais du manager (J1-C1-3b)
IDBANK_CHOMAGE = "001688527"  # taux de chômage BIT, France hors Mayotte, CVS
IDBANK_IPC = "011814630"  # IPC base 2025, ensemble des ménages, France
SOUS_SECTEURS_DETTE = {"apuc": ("S13111", "S13112"), "asso": ("S1314",), "apul": ("S1313",)}  # FIN-001
POSTES_ENERGIE = {"part_energie_logement": "045", "part_utilisation_vehicules": "072"}
REGISTRE = {
    "cnt": "insee-bdm-cnt-2020",
    "dette": "insee-bdm-dette-trim-apu-2020",
    "emploi": "insee-bdm-emploi-chomage-ipc",
    "patrimoine": "insee-cna-2020-patrimoine-t8200",
    "actifs": "insee-projection-population-active-2022",
    "budget": "insee-bdf-2017-depenses",  # tableau TF206 (fusion J1-C1-3c)
    "bce": "bce-irs-taux-longs-fr-de-2009",
    "tes": "eurostat-naio-10-cp1700-fr",
    "detenteurs": "eurostat-gov-10dd-ggd-fr",
    "apu": "insee-comptes-apu-2025",
    "impots": "insee-comptes-apu-2025",  # tableau 3.217 (fusion J1-C1-3c)
    "fonctions": "insee-depenses-fonction-2025",
    "is": "dgfip-statistiques-39-is-2024",
    "cor": "cor-ra-2026-donnees-p2",
    "salaires_sl": "insee-salaires-prive-series-longues-2023",
    "salaires_centiles": "insee-ip2079-salaires-prive-2024",
}


# ----------------------------------------------------------------------------------------------- trimestres


def q_de(periode: str) -> int:
    """« 2026-Q3 » → indice 2026 × 4 + 2."""
    a, q = periode.split("-Q")
    return int(a) * 4 + int(q) - 1


def periode(n: int) -> str:
    return f"{n // 4}-Q{n % 4 + 1}"


def trim(n: int) -> dict:
    return {"annee": n // 4, "trimestre": n % 4 + 1}


def n_de(t: dict) -> int:
    return t["annee"] * 4 + t["trimestre"] - 1


def trimestre_depart(annee: int, mois: int) -> int:
    """Trimestre qui précède celui du mois de départ (A4a, point 12)."""
    return annee * 4 + (mois - 1) // 3 - 1


def calendrier() -> tuple[int, int]:
    d = {e["id"]: e for e in yaml.safe_load((paths.PARAMS / "jeu" / "calendrier.yaml").read_text(encoding="utf-8"))}
    return int(d["jeu.calendrier.depart_annee"]["centrale"]), int(d["jeu.calendrier.depart_mois"]["centrale"])


# -------------------------------------------------------------------------------------------- données BDM


class Bdm:
    def __init__(self, series: list[dict], observations: list[dict]):
        self.series = series
        self.obs: dict[str, dict[str, float | None]] = defaultdict(dict)
        for o in observations:
            self.obs[o["idbank"]][o["periode"]] = o["valeur"]
        self.par_id = {s["idbank"]: s for s in series}

    @classmethod
    def charger(cls) -> Bdm:
        return cls(load_table("insee_bdm", "series"), load_table("insee_bdm", "observations"))

    def une(self, fichier: str, **attrs) -> str:
        trouvees = [
            s["idbank"]
            for s in self.series
            if s["fichier"] == fichier and not s["arretee"] and all(s.get(k) == v for k, v in attrs.items())
        ]
        if len(trouvees) != 1:
            raise ValueError(f"{fichier} {attrs} : {len(trouvees)} séries ({trouvees[:4]}) au lieu d'une")
        return trouvees[0]

    def val(self, idbank: str, p: str) -> float | None:
        return self.obs[idbank].get(p)

    def euros(self, idbank: str, p: str) -> float | None:
        v = self.val(idbank, p)
        if v is None:
            return None
        return v * 10 ** int(self.par_id[idbank]["puissance"])

    def dernier(self, idbank: str) -> int:
        return max(q_de(p) for p, v in self.obs[idbank].items() if v is not None and "-Q" in p)


def cnt(b: Bdm, op: str, secteur: str, valo: str, correction: str = "CVS-CJO") -> str:
    return b.une(
        "cnt_pib.xml",
        frequence="T",
        nature="VALEUR_ABSOLUE",
        operation=op,
        secteur=secteur,
        valorisation=valo,
        correction=correction,
    )


# ------------------------------------------------------------------------------------------------ calculs


def rythme(serie: dict[int, float], fin: int, n: int = RYTHME) -> float:
    """Croissance trimestrielle moyenne (géométrique) des n trimestres qui finissent à `fin`."""
    return (serie[fin] / serie[fin - n]) ** (1 / n) - 1


def prolonger(serie: dict[int, float], fin: int, jusqua: int) -> dict[int, float]:
    """Prolonge `serie` de fin + 1 à `jusqua` au rythme moyen de ses RYTHME derniers trimestres."""
    g = rythme(serie, fin)
    out = dict(serie)
    for n in range(fin + 1, jusqua + 1):
        out[n] = out[n - 1] * (1 + g)
    return out


def interpoler_annuel(annuel: dict[int, float], n: int) -> float:
    """Valeur trimestrielle d'une moyenne annuelle : interpolation log-linéaire entre les milieux d'années."""
    x = n / 4 + 0.125 - 0.5  # milieu du trimestre, en années, décalé du milieu d'année
    a = math.floor(x)
    f = x - a
    return math.exp((1 - f) * math.log(annuel[a]) + f * math.log(annuel[a + 1]))


class Comptes:
    """Séries nationales trimestrielles utiles, indexées par trimestre, et règles de départ."""

    def __init__(self, b: Bdm, t0: int):
        self.b = b
        self.t0 = t0
        self.id_pib_v = cnt(b, "PIB", "SO", "V")
        self.id_pib_l = cnt(b, "PIB", "SO", "L")
        self.dernier = b.dernier(self.id_pib_v)
        self.observe = t0 <= self.dernier
        self.fenetre = [t0] if self.observe else list(range(self.dernier - FENETRE + 1, self.dernier + 1))
        pib_v = self.serie(self.id_pib_v)
        self.pib_v_moyen = sum(pib_v[n] for n in self.fenetre) / len(self.fenetre)
        self.pib_l = prolonger(self.serie(self.id_pib_l), self.dernier, t0 + 1)
        self.deflateur_pib = self.deflateur(self.id_pib_v, self.id_pib_l)
        self.pib_v = {n: self.deflateur_pib[n] * self.pib_l[n] for n in self.pib_l}
        self.facteur = self.pib_v[t0] / self.pib_v_moyen

    def serie(self, idbank: str, euros: bool = True) -> dict[int, float]:
        f = self.b.euros if euros else self.b.val
        out = {}
        for p in self.b.obs[idbank]:
            if "-Q" in p:
                v = f(idbank, p)
                if v is not None:
                    out[q_de(p)] = v
        return out

    def deflateur(self, id_v: str, id_l: str) -> dict[int, float]:
        """Déflateur V / L, prolongé au rythme de ses huit derniers trimestres jusqu'à t0 + 1."""
        v, ll = self.serie(id_v), self.serie(id_l)
        brut = {n: v[n] / ll[n] for n in v if n in ll and ll[n]}
        return prolonger(brut, max(brut), self.t0 + 1)

    def flux(self, idbank: str) -> float:
        """Flux trimestriel au départ : observé, ou moyenne de la fenêtre × facteur de PIB."""
        s = self.serie(idbank)
        manquants = [n for n in self.fenetre if n not in s]
        if manquants:
            raise ValueError(f"série {idbank} sans valeur pour {[periode(n) for n in manquants]}")
        return sum(s[n] for n in self.fenetre) / len(self.fenetre) * self.facteur

    def flux_trimestre(self, idbank: str, n: int) -> float:
        """Flux d'un trimestre : publié, ou (scénario) moyenne de la fenêtre ramenée au PIB du trimestre."""
        s = self.serie(idbank)
        if n in s:
            return s[n]
        if n <= self.dernier:
            raise ValueError(f"série {idbank} sans valeur publiée pour {periode(n)}")
        return sum(s[k] for k in self.fenetre) / len(self.fenetre) * self.pib_v[n] / self.pib_v_moyen

    def nature(self, n: int) -> str:
        return "observe" if n <= self.dernier else "scenario"


def entier(x: float) -> int:
    return int(round(x))


# ------------------------------------------------------------------------------------------ construction


def construire(
    t0: int,
    millesime: int,
    b: Bdm,
    comptes_annuels: dict,
    taux: list[dict],
    menages: dict,
    territoires: list[dict],
    budget: list[dict],
    actifs: list[dict],
    ext: dict | None = None,
) -> tuple[dict, dict]:
    """`ext` : intermédiaires de J1-C1-3b (tes, detenteurs, apu, impots, fonctions, is, cor, salaires) ; sans lui,
    le document est celui de J1-C1-3 (tests sur extraits)."""
    c = Comptes(b, t0)
    sources: list[dict] = []
    nat_depart = "observe" if c.observe else "scenario"
    methode_depart = (
        "trimestre publié"
        if c.observe
        else f"moyenne de {periode(c.fenetre[0])} à {periode(c.fenetre[-1])} ramenée au PIB en valeur de "
        f"{periode(t0)}, lui-même prolongé de {periode(c.dernier)} au rythme moyen de huit trimestres "
        "(volume et déflateur)"
    )

    def source(champ, registre, tableau, nature=nat_depart, methode=methode_depart):
        sources.append(
            {"champ": champ, "id": REGISTRE[registre], "tableau": tableau, "nature": nature, "methode": methode}
        )

    # ---- composantes de la demande (valeurs au départ = volumes en euros du départ)
    ids_comp = {}
    for champ, couples in COMPOSANTES:
        ids_comp[champ] = [cnt(b, op, s, "V") for op, s in couples]
    id_stocks = [cnt(b, "P52", "SO", "V"), cnt(b, "P53", "SO", "V")]
    demande = {champ: entier(sum(c.flux(i) for i in ids)) for champ, ids in ids_comp.items()}
    demande["variation_stocks"] = entier(sum(c.flux(i) for i in id_stocks))
    pib_depart = entier(c.pib_v[t0])
    # Écarts de publication (séries arrondies au million) : l'écart de l'identité du PIB va à la variation de stocks,
    # celui de la somme des capacités de financement au reste du monde ; les montants sont inscrits dans le fichier.
    ecarts = {"variation_stocks": pib_depart - (sum(demande.values()) - 2 * demande["importations"])}
    demande["variation_stocks"] += ecarts["variation_stocks"]
    source(
        "etat_depart.demande",
        "cnt",
        "cnt_pib.xml : P3 S14+S15, P3 APU, P51M, P51S+P51B+P51P, P51G, P6, P7, "
        "P52+P53, valeur CVS-CJO (" + ", ".join(i for ids in ids_comp.values() for i in ids) + ")",
    )

    # ---- PIB, prix (4 trimestres, du plus ancien au plus récent)
    hist4 = list(range(t0 - 3, t0 + 1))
    defl = {
        "prix_consommation": c.deflateur(cnt(b, "P3", "S14", "V"), cnt(b, "P3", "S14", "L")),
        "prix_hors_taxes": c.deflateur(
            b.une("cnt_branches.xml", operation="B1", produit="SMNA-CNT", valorisation="V", correction="CVS-CJO"),
            b.une("cnt_branches.xml", operation="B1", produit="SMNA-CNT", valorisation="L", correction="CVS-CJO"),
        ),
        "prix_etrangers": c.deflateur(cnt(b, "P7", "SO", "V"), cnt(b, "P7", "SO", "L")),
    }
    vol = {n: c.pib_v[t0] * c.pib_l[n] / c.pib_l[t0] for n in hist4}
    source(
        "etat_depart.pib", "cnt", f"cnt_pib.xml : PIB valeur ({c.id_pib_v}) et volume chaîné ({c.id_pib_l}), CVS-CJO"
    )
    source(
        "etat_depart.prix",
        "cnt",
        "cnt_pib.xml : déflateurs de P3 S14 et P7 ; cnt_branches.xml : déflateur de la "
        "valeur ajoutée marchande non agricole (SMNA-CNT) ; indices égaux à 1 au départ",
    )

    # ---- emploi, chômage, salaires
    def emploi(secteur, op):
        return b.une("cnt_secteurs.xml", operation=op, secteur=secteur, unite="INDIVIDUS")

    id_emps, id_empns, id_emps_apu = emploi("S1", "EMPS"), emploi("S1", "EMPNS"), emploi("S13", "EMPS")
    n_emp = min(t0, b.dernier(id_emps))
    nat_emp = "observe" if n_emp == t0 else "scenario"
    met_emp = "trimestre publié" if n_emp == t0 else f"dernier trimestre publié ({periode(n_emp)}) maintenu"
    milliers = lambda i, n: b.val(i, periode(n)) * 1000  # noqa: E731
    e_pub = entier(milliers(id_emps_apu, n_emp))
    e_marchand = entier(milliers(id_emps, n_emp)) - e_pub
    e_ns = entier(milliers(id_empns, n_emp))
    n_u = min(t0, b.dernier(IDBANK_CHOMAGE))
    u = b.val(IDBANK_CHOMAGE, periode(n_u)) / 100
    e_tot = e_marchand + e_pub + e_ns
    pop_active = entier(e_tot / (1 - u))
    source(
        "etat_depart.emploi",
        "cnt",
        f"cnt_secteurs.xml : emploi salarié (S1 {id_emps}, APU {id_emps_apu}) et non "
        f"salarié ({id_empns}), personnes physiques, CVS",
        nat_emp,
        met_emp,
    )
    source(
        "etat_depart.chomage_taux",
        "emploi",
        f"chomage_ipc.xml : {IDBANK_CHOMAGE} (BIT, France hors Mayotte, CVS)",
        "observe" if n_u == t0 else "scenario",
        "trimestre publié" if n_u == t0 else f"{periode(n_u)} maintenu",
    )
    source(
        "etat_depart.population_active",
        "cnt",
        "emploi total / (1 − taux de chômage) : déduite, pour que "
        "chômeurs = population active − emploi (I7) avec le taux publié",
        "derive",
        "déduite",
    )
    id_d11 = cnt(b, "D11", "SO", "SO", "CVS")
    id_d11_apu = b.une("cnt_secteurs.xml", operation="D11", secteur="S13", compte="E")
    d11_pub = c.flux(id_d11_apu)
    d11_marchand = c.flux(id_d11) - d11_pub
    source(
        "etat_depart.salaires",
        "cnt",
        f"salaires bruts D11 (total {id_d11}, APU {id_d11_apu}) par salarié, trimestriels",
    )

    # ---- comptes des secteurs
    secteurs_out = {}
    for nom, membres in SECTEURS.items():
        ops: dict[str, float] = defaultdict(float)
        cles = defaultdict(list)
        for s in b.series:
            if (
                s["fichier"] == "cnt_secteurs.xml"
                and s["secteur"] in membres
                and s["unite"] == "EUROS"
                and s["nature"] == "VALEUR_ABSOLUE"
                and not s["arretee"]
            ):
                cle = f"{s['operation']}_{s['compte']}"
                if s["secteur"] in cles[cle]:
                    raise ValueError(f"{nom} : deux séries pour {cle} dans {s['secteur']}")
                cles[cle].append(s["secteur"])
                ops[cle] += c.flux(s["idbank"])
        secteurs_out[nom] = {"secteurs_sec2010": list(membres), "operations": {k: entier(ops[k]) for k in sorted(ops)}}
    ecarts["capacite_financement_reste_du_monde"] = -sum(o["operations"]["B9NF_SO"] for o in secteurs_out.values())
    secteurs_out["reste_du_monde"]["operations"]["B9NF_SO"] += ecarts["capacite_financement_reste_du_monde"]
    cf = {nom: secteurs_out[nom]["operations"]["B9NF_SO"] for nom in SECTEURS}
    source(
        "comptes_depart.secteurs",
        "cnt",
        "cnt_secteurs.xml : toutes les opérations en euros des secteurs S11, S12, "
        "S13, S14, S15, S2 (clé opération_compte : R reçu, E versé, SO solde), sommées par secteur du cœur",
    )

    # ---- recettes et dépenses des APU
    def apu(op, compte):
        return b.une("cnt_secteurs.xml", operation=op, secteur="S13", compte=compte)

    def lignes(table, total_op, total_compte, reste):
        out = {k: entier(sum(c.flux(apu(op, cp)) for op, cp in couples)) for k, couples in table}
        total = entier(c.flux(apu(total_op, total_compte)))
        out[reste] = total - sum(out.values())
        return out, total

    recettes, total_recettes = lignes(RECETTES, "TOTR", "R", "autres_recettes")
    depenses, total_depenses = lignes(DEPENSES, "OTE", "E", "autres_depenses")
    # Solde des APU = recettes − dépenses exactement : l'écart d'arrondi de la publication va aux autres dépenses.
    ecarts["autres_depenses_apu"] = total_recettes - cf["administrations"] - total_depenses
    depenses["autres_depenses"] += ecarts["autres_depenses_apu"]
    total_depenses += ecarts["autres_depenses_apu"]
    impots_publies = entier(c.flux(apu("IMPOT", "R")))
    source(
        "comptes_depart.administrations",
        "cnt",
        "cnt_secteurs.xml, S13 : TOTR, OTE, IMPOT, D211, D212, D214, D29, "
        "D51, D59, D91, D61 (recettes) ; D1, P2, D62, D632Z, D41, D3, P51G (dépenses)",
    )

    # ---- dette (Maastricht) et patrimoines
    def dette_id(sous):
        return b.une(
            "dette_apu.xml", indicateur="DETTE_MAASTRICHT", secteur=sous, instrument="F", nature="VALEUR_ABSOLUE"
        )

    id_dette = dette_id("S13")
    n_d = min(t0, b.dernier(id_dette))
    b9_apu = b.une("cnt_secteurs.xml", operation="B9NF", secteur="S13", compte="SO")
    raccord_b9 = [
        {"trimestre": trim(n), "nature": c.nature(n), "montant": entier(c.flux_trimestre(b9_apu, n))}
        for n in range(n_d + 1, t0 + 1)
    ]
    dette_obs = entier(b.euros(id_dette, periode(n_d)))
    id_ratio = b.une("dette_apu.xml", indicateur="DETTE_MAASTRICHT", secteur="S13", instrument="F", nature="PROPORTION")
    ratio_publie = b.val(id_ratio, periode(n_d)) / 100
    dette_depart = dette_obs - sum(r["montant"] for r in raccord_b9)
    # Sous-secteurs de FIN-001 : apuc (État et ODAC), asso, apul ; publiés au dernier trimestre de la dette. La somme
    # non consolidée diffère du total consolidé : l'écart (et la variation depuis la publication) va à
    # ecart_consolidation, sans répartition inventée.
    sous = {k: sum(entier(b.euros(dette_id(s), periode(n_d))) for s in ss) for k, ss in SOUS_SECTEURS_DETTE.items()}
    sous["ecart_consolidation"] = dette_depart - sum(sous.values())

    def dette_fin(n: int) -> float:
        serie = c.serie(id_dette)
        if n in serie:
            return serie[n]
        return dette_obs - sum(c.flux_trimestre(b9_apu, k) for k in range(n_d + 1, n + 1))

    source(
        "etat_depart.dette_apu",
        "dette",
        f"dette_apu.xml : {id_dette} et sous-secteurs, fin de {periode(n_d)}",
        "observe" if n_d == t0 else "scenario",
        "publiée"
        if n_d == t0
        else "dette publiée moins les capacités de financement des APU des trimestres "
        "suivants (I6, sans ajustement stock-flux) ; sous-secteurs publiés, écart dans ecart_consolidation",
    )

    annee_pat = max(a for a in comptes_annuels if (a + 1) * 4 - 1 <= t0)
    pat = comptes_annuels[annee_pat]
    b9_ids = {
        nom: [b.une("cnt_secteurs.xml", operation="B9NF", secteur=s, compte="SO") for s in membres]
        for nom, membres in SECTEURS.items()
    }
    raccord_pat = []
    for n in range((annee_pat + 1) * 4, t0 + 1):
        if n == t0:
            cap = dict(cf)
        else:
            cap = {nom: entier(sum(c.flux_trimestre(i, n) for i in ids)) for nom, ids in b9_ids.items()}
            cap["reste_du_monde"] -= sum(cap.values())  # écart de publication, comme au départ
        raccord_pat.append({"trimestre": trim(n), "nature": c.nature(n), "capacites": cap})
    pfn = {}
    for nom, membres in SECTEURS.items():
        base = sum((pat[(s, "actif")] - pat[(s, "passif")]) * 1e9 for s in membres)
        pfn[nom] = entier(base) + sum(r["capacites"][nom] for r in raccord_pat)
    source(
        "etat_depart.patrimoine_financier_net",
        "patrimoine",
        f"tableau 8.200, fin {annee_pat} : actifs financiers (F) moins passifs financiers (F)",
        "observe" if not raccord_pat else "scenario",
        "publié"
        if not raccord_pat
        else "encours de fin d'année plus les capacités de financement des trimestres suivants (I3, sans réévaluation)",
    )

    # ---- taux apparent, solde, prime
    id_interets = apu("D41", "E")
    interets4 = sum(c.flux_trimestre(id_interets, n) for n in hist4)
    dette_moyenne = sum(dette_fin(n) for n in hist4) / len(hist4)
    solde4 = [entier(c.flux_trimestre(b9_apu, n)) for n in hist4]
    pib_val4 = [entier(c.pib_v[n]) for n in hist4]
    mois = {(r["pays"], r["mois"]): r["taux"] for r in taux if r["taux"] is not None}

    def taux_trim(pays, n):
        ms = [f"{n // 4}-{3 * (n % 4) + k:02d}" for k in (1, 2, 3)]
        vals = [mois.get((pays, m)) for m in ms]
        return None if None in vals else sum(vals) / 3

    def dernier_taux(pays, n):
        k = n
        while taux_trim(pays, k) is None:
            k -= 1
        return k, taux_trim(pays, k)

    n_tx, bund = dernier_taux("DE", t0)
    _, oat = dernier_taux("FR", t0)
    nat_tx = "observe" if n_tx == t0 else "scenario"
    source(
        "etat_depart.taux",
        "bce",
        "irs_FR.csv, irs_DE.csv : moyenne trimestrielle des moyennes mensuelles",
        nat_tx,
        "trimestre publié" if n_tx == t0 else f"dernier trimestre complet ({periode(n_tx)}) maintenu",
    )

    salaire_moyen = d11_marchand / e_marchand
    salaire_public = d11_pub / e_pub
    etat = {
        "pib_volume": [entier(vol[n]) for n in hist4],
        "pib_valeur": pib_val4,
        "consommation": demande["consommation_menages"],
        "consommation_apu": demande["consommation_apu"],
        "investissement_menages": demande["investissement_menages"],
        "investissement_entreprises": demande["investissement_entreprises"],
        "investissement_apu": demande["investissement_apu"],
        "variation_stocks": demande["variation_stocks"],
        "exportations": demande["exportations"],
        "importations": demande["importations"],
        "prix_hors_taxes": [round(defl["prix_hors_taxes"][n] / defl["prix_hors_taxes"][t0], 9) for n in hist4],
        "prix_consommation": [round(defl["prix_consommation"][n] / defl["prix_consommation"][t0], 9) for n in hist4],
        "prix_etrangers": 1.0,
        "salaire_moyen": round(salaire_moyen, 2),
        "salaire_moyen_public": round(salaire_public, 2),
        "emploi_salarie_marchand": e_marchand,
        "emploi_public": e_pub,
        "emploi_non_salarie": e_ns,
        "population_active": pop_active,
        "chomage_taux": round(u, 6),
        "productivite_tendancielle": 1.0,
        "patrimoine_financier_net": pfn,
        "dette_apu": dette_depart,
        "dette": sous,
        "taux_apparent": round(interets4 / dette_moyenne, 8),
        "solde_4_trimestres": solde4,
        "taux_allemand_10_ans": round(bund, 8),
        "prime_de_risque": round(oat - bund, 8),
    }

    # ---- historique initial
    ipc = {}
    for p, v in b.obs[IDBANK_IPC].items():
        if v is not None:
            a, m = p.split("-")
            ipc.setdefault(int(a) * 4 + (int(m) - 1) // 3, []).append(v)
    ipc_t = {n: sum(v) / 3 for n, v in ipc.items() if len(v) == 3}
    n_ipc = max(ipc_t)
    ipc_t = prolonger(ipc_t, n_ipc, t0)
    u_serie = {q_de(p): v / 100 for p, v in b.obs[IDBANK_CHOMAGE].items() if v is not None}
    b9_serie = c.serie(b9_apu)
    dette_serie = c.serie(id_dette)

    def v(id_, valeur, nature):
        return {"id": id_, "valeur": None if valeur is None else round(valeur, 8), "nature": nature}

    def somme4(serie_fn, n):
        return sum(serie_fn(k) for k in range(n - 3, n + 1))

    historique = []
    for n in range(t0 - NB_HISTORIQUE + 1, t0 + 1):
        nat = c.nature(n)
        pib4 = sum(c.pib_v[k] for k in range(n - 3, n + 1))
        solde = somme4(lambda k: b9_serie[k] if k in b9_serie else c.flux_trimestre(b9_apu, k), n)
        if n in dette_serie:
            dette_n, nat_d = dette_serie[n], "observe"
        else:
            dette_n = dette_obs - sum(c.flux_trimestre(b9_apu, k) for k in range(n_d + 1, n + 1))
            nat_d = "scenario"
        tde, tfr = taux_trim("DE", n), taux_trim("FR", n)
        if tde is None:
            _, tde = dernier_taux("DE", n)
            _, tfr = dernier_taux("FR", n)
            nat_p = "scenario"
        else:
            nat_p = "observe"
        valeurs = [
            v("pib.croissance_trimestrielle", c.pib_l[n] / c.pib_l[n - 1] - 1, nat),
            v("chomage.taux", u_serie.get(n, u_serie[max(u_serie)]), "observe" if n in u_serie else "scenario"),
            v("prix.inflation", ipc_t[n] / ipc_t[n - 4] - 1, "observe" if n <= n_ipc else "scenario"),
            v("apu.solde_part_pib", solde / pib4, nat),
            v("apu.dette_part_pib", dette_n / pib4, nat_d if nat == "observe" else "scenario"),
            v("taux.prime_de_risque", tfr - tde, nat_p),
        ]
        historique.append(
            {
                "trimestre": trim(n),
                "nature": "observe" if all(x["nature"] == "observe" for x in valeurs) else "scenario",
                "valeurs": valeurs,
            }
        )
    source(
        "historique_initial",
        "cnt",
        "PIB en volume (CNT), chômage BIT et IPC (chomage_ipc.xml : "
        f"{IDBANK_CHOMAGE}, {IDBANK_IPC}, moyenne trimestrielle, glissement annuel), solde et dette des APU sur le "
        "PIB des quatre derniers trimestres, écart OAT-Bund (BCE)",
        "observe",
        "nature de chaque valeur dans le fichier ; scénario : rythme moyen de huit trimestres ou dernier publié",
    )

    # ---- scénario exogène
    pa_serie = {}
    s_emps, s_empns = c.serie(id_emps, euros=False), c.serie(id_empns, euros=False)
    for n in u_serie:
        if n in s_emps and n in s_empns:
            pa_serie[n] = (s_emps[n] + s_empns[n]) * 1000 / (1 - u_serie[n])
    proj = {r["annee"]: r["projetee_milliers"] for r in actifs if r["projetee_milliers"] is not None}
    defl_m_brut = {
        n: x
        for n, x in c.deflateur(cnt(b, "P7", "SO", "V"), cnt(b, "P7", "SO", "L")).items()
        if n <= b.dernier(cnt(b, "P7", "SO", "V"))
    }
    scenario = []
    for n in range(t0 + 1, t0 + 1 + NB_SCENARIO):
        if n in pa_serie and n - 1 in pa_serie and t0 in pa_serie:
            pa = v("population_active", pop_active * pa_serie[n] / pa_serie[t0], "observe")
        else:
            pa = v(
                "population_active", pop_active * interpoler_annuel(proj, n) / interpoler_annuel(proj, t0), "projection"
            )
            pa["valeur"] = entier(pa["valeur"])
        if isinstance(pa["valeur"], float):
            pa["valeur"] = entier(pa["valeur"])
        pe = (
            v("prix_etrangers.croissance", defl_m_brut[n] / defl_m_brut[n - 1] - 1, "observe")
            if n in defl_m_brut
            else v("prix_etrangers.croissance", None, "sentier_reference")
        )
        tde = taux_trim("DE", n)
        bund_n = (
            v("taux_allemand_10_ans", tde, "observe")
            if tde is not None
            else v("taux_allemand_10_ans", bund, "scenario")
        )
        scenario.append(
            {
                "trimestre": trim(n),
                "valeurs": [v("demande_mondiale.croissance", None, "sentier_reference"), pe, pa, bund_n],
            }
        )
    if ext is not None:
        ajouter_scenario_fin001(scenario, t0, ext, source)
    source(
        "scenario_exogene",
        "actifs",
        "population active : observée (emploi / (1 − chômage)) puis projection Insee "
        "2022-2070 (scénario central), interpolée entre milieux d'années et raccordée au départ ; prix étrangers : "
        "déflateur des importations (CNT) quand il est publié ; taux allemand : BCE, sinon dernier trimestre "
        "complet maintenu ; demande mondiale : aucune donnée, sentier de référence de MAC-001",
        "scenario",
        "nature de chaque valeur dans le fichier",
    )

    # ---- branches
    def cb(op, prod, **kw):
        return b.une("cnt_branches.xml", operation=op, produit=prod, **kw)

    reg = defaultdict(float)
    cog_terr = {r: t["id"] for t in territoires for r in t["cog_regions"]}
    n_reg = None
    for s in b.series:
        if s["fichier"] == "emploi_regional.xml" and not s["arretee"] and s["naf"] and s["naf"].startswith("A17-"):
            z = s["zone"]
            cog = z[1:] if z.startswith("R") else DOM.get(z)
            if cog is None or cog not in cog_terr:
                continue
            n_s = min(t0, b.dernier(s["idbank"]))
            n_reg = n_s if n_reg is None else min(n_reg, n_s)
            reg[(s["naf"], cog_terr[cog])] += b.val(s["idbank"], periode(n_s)) or 0.0
    ordre_terr = [t["id"] for t in territoires]
    branches = []
    for code, libelle, a17 in BRANCHES:
        va = sum(c.flux(cb("B1", p, valorisation="V", correction="CVS-CJO")) for p in a17)
        rem = sum(c.flux(cb("D1", p)) for p in a17)
        emp = sum(b.val(cb("EMP", p, unite="INDIVIDUS"), periode(n_emp)) * 1000 for p in a17)
        par_t = [sum(reg[(naf, t)] for naf in BRANCHES_REGIONALES[code]) for t in ordre_terr]
        tot = sum(par_t)
        branches.append(
            {
                "id": code,
                "libelle": libelle,
                "branches_a17": [p.removeprefix("A17-") for p in a17],
                "valeur_ajoutee_euros": entier(va),
                "emploi": entier(emp),
                "remunerations_euros": entier(rem),
                "part_emploi_territoire": [round(x / tot, 8) for x in par_t],
            }
        )
    source(
        "branches",
        "cnt",
        "cnt_branches.xml : B1 (valeur CVS-CJO), D1 et EMP (personnes physiques) des A17 "
        "regroupées en A10 ; part de chaque territoire dans l'emploi salarié régional de fin de trimestre "
        f"(emploi_regional.xml, {periode(n_reg)}, A17, Mayotte absente) : simplification_de_jeu, affichage seul",
    )

    # ---- segments
    seg_out = segments_macro(menages, budget)
    source(
        "segments",
        "budget",
        "TF206 (Budget de famille 2017) : postes 045 (électricité, gaz et autres "
        "combustibles) et 072 (dépenses d'utilisation des véhicules) par décile de niveau de vie, pondérés par la "
        "répartition des foyers du segment entre dixièmes de RFR par part (menages.json)",
        "estime",
        "dixièmes de RFR par part assimilés aux déciles de niveau de vie ; part_energie_fossile = 045 + 072, "
        "majorant (électricité et entretien des véhicules compris), en attente de FIN-001",
    )

    calage = {}
    if ext is not None:
        calage = blocs_c13b(
            c, b, t0, millesime, demande, pib_depart, secteurs_out, total_recettes, total_depenses, ext, source
        )
        etat.update(calage.pop("etat_depart"))
        for ligne in seg_out:
            ligne["part_consommation_taux_normal"] = None
            ligne["part_consommation_taux_normal_statut"] = "a_relever"

    doc = {
        "format": FORMAT,
        "version_format": 1,
        "millesime": millesime,
        "trimestre_depart": trim(t0),
        "dernier_trimestre_publie": trim(c.dernier),
        "unites": {
            "flux": "euros courants du trimestre (entiers)",
            "volumes": f"euros du trimestre de départ ({periode(t0)})",
            "prix": f"indices égaux à 1 en {periode(t0)}",
            "emplois": "personnes",
            "taux": "part (fraction), annuelle pour les taux d'intérêt",
            "listes_de_4": "trimestres t0 − 3 à t0, du plus ancien au plus récent",
        },
        "etat_depart": etat,
        "comptes_depart": {
            "pib_valeur": pib_depart,
            "demande": demande,
            "capacites_financement": cf,
            "ecarts_publication": ecarts,
            "administrations": {
                "recettes": recettes,
                "total_recettes": total_recettes,
                "impots_publies": impots_publies,
                "depenses": depenses,
                "total_depenses": total_depenses,
            },
            "taux_epargne_menages": round(
                secteurs_out["menages"]["operations"]["B8G_SO"]
                / (
                    secteurs_out["menages"]["operations"]["B6_SO"]
                    + secteurs_out["menages"]["operations"].get("D8_R", 0)
                ),
                8,
            ),
            "secteurs": secteurs_out,
        },
        "raccords": {
            "dette": {
                "trimestre_publie": trim(n_d),
                "montant_publie": dette_obs,
                "part_pib_publiee": ratio_publie,
                "capacites_apu": raccord_b9,
            },
            "patrimoine": {
                "fin_annee_publiee": annee_pat,
                "montants_publies": {
                    nom: entier(sum((pat[(s, "actif")] - pat[(s, "passif")]) * 1e9 for s in m))
                    for nom, m in SECTEURS.items()
                },
                "capacites": raccord_pat,
            },
        },
        "historique_initial": historique,
        "scenario_exogene": scenario,
        "branches": branches,
        "segments": seg_out,
        **calage,
        "sources": sources,
    }
    return doc, c.__dict__


def ajouter_scenario_fin001(scenario: list[dict], t0: int, ext: dict, source) -> None:
    """Scénario de FIN-001 : indice des effectifs de retraités (COR) et APUL (publiés pour un paquet passé)."""
    ns = [n_de(x["trimestre"]) for x in scenario]
    a0, a1 = t0 // 4, ns[-1] // 4
    indice = md.indice_retraites(ext["cor"], a0, range(a0 - 1, a1 + 2))
    niveaux = {a: x for a, (x, _) in indice.items()}
    base = interpoler_annuel(niveaux, t0)
    apu = ext["apu"]
    for x, n in zip(scenario, ns, strict=True):
        a = n // 4
        x["valeurs"].append(
            {
                "id": "retraites_effectifs.indice",
                "valeur": round(interpoler_annuel(niveaux, n) / base, 8),
                "nature": indice[a][1],  # nature du taux qui mène de l'année a à a + 1
            }
        )
        ap = md.apul_scenario(apu, a)
        for cle in ("depenses", "recettes"):
            val = ap[cle]
            x["valeurs"].append(
                {
                    "id": f"apul.{cle}",
                    "valeur": None if val is None else entier(val * 1e9 / 4),
                    "nature": "sentier_reference" if val is None else "estime",
                }
            )
    source(
        "scenario_exogene.retraites_effectifs",
        "cor",
        "Données_RA2026_P2.xlsx, Tab 2.1 : croissance annuelle moyenne du nombre de retraités par sous-période "
        "(2002-2025 observé, 2025-2030 et 2030-2045 projetés, scénario de référence)",
        "estime",
        "indice égal à 1 au départ ; chaque année croît au taux de sa sous-période, interpolation log-linéaire entre "
        "milieux d'années ; nature projection dans la projection du COR, estime sur la moyenne observée 2002-2025",
    )
    source(
        "scenario_exogene.apul",
        "apu",
        "t_3205 : total des dépenses et des recettes des APUL (S1313), annuels",
        "estime",
        "montant annuel publié / 4 pour chaque trimestre de l'année ; années non publiées : null (sentier_reference, "
        "FIN-001 : APUL exogènes)",
    )


def blocs_c13b(c, b, t0, millesime, demande, pib_depart, secteurs_out, total_recettes, total_depenses, ext, source):
    """Données de MAC-001, FIN-001 et TRA-001 ajoutées par J1-C1-3b."""
    annee_tes = max(a for a in {r["annee"] for r in ext["tes"]} if a <= millesime)
    tes = md.contenus_importations(ext["tes"], annee_tes)
    source(
        "coefficients.contenus_importations",
        "tes",
        f"naio_10_cp1700, France, {annee_tes} : tableau symétrique produit × produit (65 produits), emplois "
        "intérieurs (DOM) et importés (IMP), emplois finals P3_S14, P3_S15, P3_S13, P51G, P5M, P6",
        "estime",
        "inverse de Leontief des coefficients intérieurs ; nature de chaque contenu dans le fichier",
    )
    # Revenus distribués (AUT) : flux des entreprises vers les ménages hors salaires, en part de l'EBE.
    men = secteurs_out["menages"]["operations"]
    ent = secteurs_out["entreprises"]["operations"]
    b2_ei = entier(c.flux(b.une("cnt_secteurs.xml", operation="B2", secteur="S14A", unite="EUROS")))
    proprietes = sum(men.get(k, 0) for k in ("D41_R", "D42_R", "D44_R", "D45_R"))
    ebe = ent["B2_SO"] + b2_ei
    aut = {
        "valeur": round((proprietes + b2_ei) / ebe, 8),
        "nature": "derive",
        "revenus_proprietes_recus_menages": proprietes,
        "ebe_revenu_mixte_entrepreneurs_individuels": b2_ei,
        "ebe_entreprises": ent["B2_SO"],
        "methode": "(D41 + D42 + D44 + D45 reçus par les ménages + B2 des entrepreneurs individuels S14A) / (B2 des "
        "sociétés S11 + S12 + B2 de S14A), au trimestre de départ ; les intérêts reçus comprennent ceux de la dette "
        "publique détenue par les ménages (part petite, à séparer par eco-macro si besoin)",
    }
    source(
        "coefficients.part_revenus_distribues",
        "cnt",
        "cnt_secteurs.xml : D41, D42, D44, D45 reçus par S14 + S15 ; B2 de S11 + S12 et de S14A",
        "derive",
        aut["methode"],
    )
    detention = md.detention_dette(ext["detenteurs"], t0 // 4)
    source(
        "coefficients.parts_detention_dette",
        "detenteurs",
        f"gov_10dd_ggd, France, GD par secteur détenteur, fin {detention['annee']}"
        if detention["annee"]
        else "gov_10dd_ggd : France publiée à partir de 2020 seulement",
        "estime",
        detention["methode"],
    )
    rho = {
        "valeur": round(demande["variation_stocks"] / pib_depart, 8),
        "nature": "derive",
        "methode": "comptes_depart.demande.variation_stocks / comptes_depart.pib_valeur (MAC-001, section 8)",
    }
    source(
        "coefficients.rho_cal", "cnt", "comptes_depart (variation de stocks et PIB de départ)", "derive", rho["methode"]
    )

    # FIN-001
    apu = ext["apu"]
    annee_fin = max(a for a in apu.annees if (a + 1) * 4 - 1 <= t0)
    f = md.fin001(apu, ext["is"], annee_fin, total_recettes, total_depenses)
    meth_fin = (
        f"structure annuelle de {annee_fin} × 4 × total trimestriel de départ / total annuel de {annee_fin} "
        f"(facteur des recettes {f['facteur_recettes']:.6f}, des dépenses {f['facteur_depenses']:.6f}) : Σ / 4 égale "
        "les totaux de comptes_depart.administrations"
    )
    source(
        "etat_depart.recettes_observees",
        "impots",
        f"t_3217 ({annee_fin}) : TVA (D211), CSG, IRPP et IS avant crédits, TICPE + TICGN + autres taxes sur "
        "l'énergie, cotisations sociales effectives ; reste = total des recettes de t_3201",
        "derive",
        meth_fin,
    )
    source(
        "etat_depart.assiettes_legales",
        "is",
        "DGFiP n° 39, graphique 2 : bénéfice imposable à 25 % et à 15 % ; CSG, TVA et carbone : à relever",
        "derive",
        "nature de chaque assiette dans le fichier ; IS projeté par le facteur des recettes",
    )
    source(
        "etat_depart.depenses",
        "apu",
        f"t_3201, t_3202, t_3205, t_3212 ({annee_fin}) : D1 ; P2 + D632 ; acquisitions nettes d'actifs non "
        "financiers ; D62 ; D3 + D7 hors D73 + D9 + D29 + D4 hors D41 + D5 ; D41 ; T_3301 à T_3306 : D62 des "
        "fonctions 10.2 et 10.3 (pensions)",
        "derive",
        meth_fin + " ; ecart_consolidation = APU consolidées − somme des sous-secteurs",
    )
    source(
        "etat_depart.depense_chomage",
        "fonctions",
        f"T_3301 ({annee_fin}) : D62, fonction 10.5 (chômage)",
        "derive",
        meth_fin,
    )
    # TRA-001
    sal_annees = sorted({r["annee"] for r in ext["salaires_quantiles"]})
    annee_tra = max(a for a in sal_annees if a <= millesime)
    tra = md.tranches_salaires(ext["salaires_centiles"], ext["salaires_quantiles"], ext["salaires_smic"], annee_tra)
    source(
        "tranches_salaires",
        "salaires_sl",
        f"EQTP08 et SMIC35 ({annee_tra}) des séries longues ; forme : centiles 5 à 99 de 2024 (Insee Première "
        "n° 2079, tableau complémentaire 3, insee-ip2079-salaires-prive-2024)",
        "estime",
        tra["methode"],
    )
    return {
        "etat_depart": {
            "recettes_observees": f["recettes_observees"],
            "assiettes_legales": f["assiettes_legales"],
            "depenses": f["depenses"],
            "depense_chomage": f["depense_chomage"],
            "transferts_internes": f["transferts_internes"],
        },
        "coefficients": {
            "contenus_importations": tes["contenus"],
            "part_revenus_distribues": aut,
            "parts_detention_dette": detention,
            "rho_cal": rho,
        },
        "tableau_entrees_sorties": {k: v for k, v in tes.items() if k != "contenus"},
        "finances_publiques": {
            "annee_structure": f["annee_structure"],
            "facteur_recettes": f["facteur_recettes"],
            "facteur_depenses": f["facteur_depenses"],
            "unite": "euros par an au niveau du départ (le moteur divise par 4)",
            "apul": f["apul"],
        },
        "tranches_salaires": tra,
    }


def segments_macro(menages: dict, budget: list[dict]) -> list[dict]:
    """Une ligne par segment de menages.json : parts des dixièmes et des cinquièmes, parts d'énergie (TF206)."""
    from .. import population
    from ..population import segments as seg_mod

    e = population.Entrees.charger()
    seg, dix = seg_mod.depuis_document(menages, e.territoires, e.legislation, e.marges.bornes_parts)
    poids = menages["menages"]["poids"]
    ordre = next(c["valeurs"] for c in menages["colonnes_foyers"] if c["nom"] == "segment")
    coef = {(r["poste"], r["decile"]): r["coefficient"] for r in budget}
    w = defaultdict(lambda: [0.0] * 10)
    for s, d, p in zip(seg, dix, poids, strict=True):
        w[s][int(d) - 1] += p
    out = []
    for s in ordre:
        tot = sum(w[s])
        parts = [x / tot for x in w[s]]
        ligne = {
            "segment": s,
            "parts_dixiemes": [round(x, 8) for x in parts],
            "parts_cinquiemes": [round(parts[2 * k] + parts[2 * k + 1], 8) for k in range(5)],
        }
        for champ, poste in POSTES_ENERGIE.items():
            ligne[champ] = round(sum(parts[d] * coef[(poste, str(d + 1))] for d in range(10)), 8)
        ligne["part_energie_fossile"] = round(ligne["part_energie_logement"] + ligne["part_utilisation_vehicules"], 8)
        ligne["part_energie_fossile_statut"] = "estime"
        out.append(ligne)
    return out


def population_ir(b: Bdm) -> dict:
    """Indices de revenu nominal de 2020 à 2012 (sommes des quatre trimestres, comptes des ménages S14)."""

    def annuel(idbank, annee):
        vals = [b.euros(idbank, f"{annee}-Q{q}") for q in range(1, 5)]
        if None in vals:
            raise ValueError(f"{idbank} incomplet en {annee}")
        return sum(vals)

    def s14(op, compte):
        return b.une("cnt_secteurs.xml", operation=op, secteur="S14", compte=compte)

    def s14a(op):
        return b.une("cnt_secteurs.xml", operation=op, secteur="S14A", unite="EUROS")

    groupes = {
        "salaires": [s14("D11", "R")],
        "pensions": [s14("D621", "R"), s14("D622Z", "R")],
        "autres": [s14a("B2"), s14("D41", "R"), s14("D42", "R"), s14("D44", "R"), s14("D45", "R")],
    }
    a, z = MILLESIME_2012, ANNEE_POPULATION_IR
    indices = {}
    for k, ids in groupes.items():
        va, vz = sum(annuel(i, a) for i in ids), sum(annuel(i, z) for i in ids)
        indices[k] = {
            "indice": round(va / vz, 8),
            "montant_2012_euros": entier(va),
            "montant_2020_euros": entier(vz),
            "series": ids,
        }
    emps = b.une("cnt_secteurs.xml", operation="EMPS", secteur="S1", unite="INDIVIDUS")
    sal_moy = lambda an: sum(b.val(emps, f"{an}-Q{q}") for q in range(1, 5)) / 4 * 1000  # noqa: E731
    indices["salaires"]["indice_par_salarie"] = round(indices["salaires"]["indice"] * sal_moy(z) / sal_moy(a), 8)
    return {
        "format": FORMAT_POPULATION_IR,
        "version_format": 1,
        "millesime": MILLESIME_2012,
        "population": {
            "millesime": ANNEE_POPULATION_IR,
            "donnees": "validation/donnees/2020",
            "parametres": "validation/paquets/2020/params.json",
            "construction": "constructeur population, procédure d'ADR 0005 (une population par graine)",
        },
        "regle": (
            "Population de l'IR du paquet 2020, ramenée aux revenus de 2012 : chaque colonne de revenu de FIS-001 est "
            "multipliée par l'indice de sa source (salaires, pensions, autres revenus) et arrondie à l'euro ; "
            "législation de l'IR de 2012 (params/millesimes/2012/) ; millésime du paquet 2012 (ADR 0005-A1, points 1 "
            "et 4 ; A4b, points 15 et 18)."
        ),
        "biais": (
            "La structure des revenus est celle de 2020 (année de crise sanitaire), non celle de 2012 ; le nombre "
            "de foyers est celui de 2020. L'indice agrégé ramène la masse de chaque revenu à 2012 ; l'indice par "
            "salarié ramène le salaire moyen. Le choix, et l'écart de verdict qui exigerait une population de 2012, "
            "reviennent à econometre avant tout calcul (A4b, point 15)."
        ),
        "definitions": {
            "salaires": "D11 reçus par les ménages (S14)",
            "pensions": (
                "D621 + D622 reçues par les ménages (prestations d'assurance sociale en espèces : retraites, mais "
                "aussi chômage et indemnités journalières)"
            ),
            "autres": (
                "excédent brut d'exploitation et revenu mixte des entrepreneurs individuels (B2 S14A) et revenus de "
                "la propriété reçus (D41, D42, D44, D45) par les ménages"
            ),
        },
        "indices": indices,
        "sources": [
            {"id": REGISTRE["cnt"], "tableau": "cnt_secteurs.xml, sommes des quatre trimestres CVS de 2012 et de 2020"}
        ],
    }


# --------------------------------------------------------------------------------------------- écriture


def _dossier(millesime: int) -> Path:
    return paths.PAQUETS / str(millesime)


def documents() -> dict[Path, dict]:
    b = Bdm.charger()
    pat_rows = load_table("insee_comptes", "patrimoine")
    comptes_annuels: dict[int, dict] = defaultdict(dict)
    for r in pat_rows:
        if r["code"] == "F":
            comptes_annuels[r["annee"]][(r["secteur"], r["cote"])] = r["valeur_milliards"]
    taux = load_table("bce_irs", "taux_longs")
    budget = load_table("insee_comptes", "budget_famille")
    actifs = load_table("insee_comptes", "population_active")
    menages = json.loads((paths.JEU / "menages.json").read_text(encoding="utf-8"))
    territoires = json.loads((paths.JEU / "territoires.json").read_text(encoding="utf-8"))["territoires"]
    ext = {
        "tes": load_table("eurostat", "tes"),
        "detenteurs": load_table("eurostat", "dette_detenteurs"),
        "apu": md.Apu(
            load_table("insee_comptes", "apu_comptes"),
            load_table("insee_comptes", "impots"),
            load_table("insee_comptes", "apu_fonctions"),
        ),
        "is": load_table("dgfip_is", "benefice_imposable"),
        "cor": load_table("cor", "retraites"),
        "salaires_quantiles": load_table("insee_comptes", "salaires_quantiles"),
        "salaires_smic": load_table("insee_comptes", "smic"),
        "salaires_centiles": load_table("insee_comptes", "salaires_centiles"),
    }
    a, m = calendrier()
    jeu, _ = construire(
        trimestre_depart(a, m),
        menages["millesime"],
        b,
        comptes_annuels,
        taux,
        menages,
        territoires,
        budget,
        actifs,
        ext,
    )
    paquets = {
        a: construire(
            trimestre_depart(*depart),
            a,
            b,
            comptes_annuels,
            taux,
            menages,
            territoires,
            budget,
            actifs,
            ext,
        )[0]
        for a, depart in DEPARTS_VALIDATION.items()
    }
    return {
        paths.JEU / "macro.json": jeu,
        **{_dossier(a) / "macro.json": doc for a, doc in paquets.items()},
        _dossier(MILLESIME_2012) / "population_ir.json": population_ir(b),
    }


def build() -> None:
    for chemin, doc in documents().items():
        texte = dumps_jeu(doc)
        atomic_write_text(chemin, texte)
        print(f"    → {chemin.relative_to(paths.ROOT)} ({len(texte.encode('utf-8')) / 1e3:.0f} ko)")


# ------------------------------------------------------------------------------------------------- check


def _ecart_ok(ecart: float, pib: float) -> bool:
    return abs(ecart) <= TOLERANCE * abs(pib)


def controler(
    doc: dict, millesime: int, t0: int, ordre_segments: list[str], nb_territoires: int, registre: set[str], nom: str
) -> list[tuple[str, str]]:
    """Contrôles d'un macro.json (contrat, invariants I2 à I7 sur les comptes de départ)."""
    out: list[tuple[str, str]] = []

    def echec(m):
        out.append(("ECHEC", f"{nom} : {m}"))

    if doc.get("format") != FORMAT or doc.get("version_format") != 1:
        echec(f"format {doc.get('format')!r} / {doc.get('version_format')!r}")
        return out
    if doc.get("millesime") != millesime:
        echec(f"millésime {doc.get('millesime')} ≠ {millesime} (menages.json, D8)")
    if n_de(doc["trimestre_depart"]) != t0:
        echec(f"trimestre_depart {doc['trimestre_depart']} ≠ {trim(t0)} (calendrier)")
    e = doc["etat_depart"]
    cd = doc["comptes_depart"]
    pib = cd["pib_valeur"]
    if e["pib_valeur"][-1] != pib or e["pib_volume"][-1] != pib:
        echec("PIB de départ : valeur, volume et comptes_depart diffèrent (volume en euros du départ)")
    for champ in ("prix_hors_taxes", "prix_consommation"):
        if e[champ][-1] != 1.0:
            echec(f"{champ} ≠ 1 au départ")
    # I2 : somme des capacités de financement nulle.
    i2 = sum(cd["capacites_financement"].values())
    if not _ecart_ok(i2, pib):
        echec(f"I2 : somme des capacités de financement = {i2} €")
    for s, v in cd["capacites_financement"].items():
        if cd["secteurs"][s]["operations"]["B9NF_SO"] != v:
            echec(f"capacité de financement de {s} ≠ B9NF de ses comptes")
    # I4 : PIB = C + G + I + X − M.
    d = cd["demande"]
    i4 = pib - (sum(v for k, v in d.items() if k != "importations") - d["importations"])
    if not _ecart_ok(i4, pib):
        echec(f"I4 : PIB − (C + G + I + X − M) = {i4} €")
    for k, x in cd["ecarts_publication"].items():
        if abs(x) > 1e-4 * pib:
            echec(f"écart de publication {k} = {x} € (> 1e-4 du PIB) : ce n'est plus un arrondi")
    for k in (
        "consommation_apu",
        "investissement_menages",
        "investissement_entreprises",
        "investissement_apu",
        "variation_stocks",
        "exportations",
        "importations",
    ):
        if e[k] != d[k]:
            echec(f"etat_depart.{k} ≠ comptes_depart.demande.{k}")
    if e["consommation"] != d["consommation_menages"]:
        echec("etat_depart.consommation ≠ comptes_depart.demande.consommation_menages")
    # I5 : recettes = somme des recettes par ligne ; solde = recettes − dépenses = B9 des APU.
    adm = cd["administrations"]
    if sum(adm["recettes"].values()) != adm["total_recettes"]:
        echec("I5 : somme des recettes ≠ total")
    if sum(adm["depenses"].values()) != adm["total_depenses"]:
        echec("somme des dépenses ≠ total")
    solde = adm["total_recettes"] - adm["total_depenses"]
    if not _ecart_ok(solde - cd["capacites_financement"]["administrations"], pib):
        echec(
            f"recettes − dépenses ({solde}) ≠ capacité de financement des APU "
            f"({cd['capacites_financement']['administrations']})"
        )
    impots = sum(adm["recettes"][k] for k, _ in RECETTES if k != "cotisations_sociales")
    if abs(impots - adm["impots_publies"]) > 0.005 * adm["impots_publies"]:
        out.append(("ALERTE", f"{nom} : somme des impôts {impots} ≠ total publié {adm['impots_publies']} (> 0,5 %)"))
    if adm["recettes"]["autres_recettes"] < 0 or adm["depenses"]["autres_depenses"] < 0:
        echec("ligne « autres » négative")
    # I6 : dette au départ = dette publiée − capacités de financement des APU depuis.
    r = doc["raccords"]["dette"]
    h_d = next((x for x in doc["historique_initial"] if x["trimestre"] == r["trimestre_publie"]), None)
    if h_d is not None:
        calc = next(v["valeur"] for v in h_d["valeurs"] if v["id"] == "apu.dette_part_pib")
        if abs(calc - r["part_pib_publiee"]) > 0.0015:  # ratio publié à 0,1 point
            echec(f"dette sur PIB recalculée {calc:.4f} ≠ ratio publié par l'Insee {r['part_pib_publiee']:.4f}")
    if r["montant_publie"] - sum(x["montant"] for x in r["capacites_apu"]) != e["dette_apu"]:
        echec("I6 : dette de départ ≠ dette publiée − capacités de financement des APU")
    if sum(e["dette"].values()) != e["dette_apu"]:
        echec("dette par sous-secteur : somme ≠ dette")
    if r["capacites_apu"] and r["capacites_apu"][-1]["montant"] != cd["capacites_financement"]["administrations"]:
        echec("dernier raccord de dette ≠ capacité de financement des APU au départ")
    # I3 : patrimoines = publiés + capacités ; somme nulle à la précision de publication.
    rp = doc["raccords"]["patrimoine"]
    for s in SECTEURS:
        attendu = rp["montants_publies"][s] + sum(x["capacites"][s] for x in rp["capacites"])
        if attendu != e["patrimoine_financier_net"][s]:
            echec(f"I3 : patrimoine financier net de {s} ≠ publié + capacités de financement")
    for x in rp["capacites"]:
        if not _ecart_ok(sum(x["capacites"].values()), pib):
            echec(f"I2 au trimestre {x['trimestre']} : somme des capacités ≠ 0")
    spfn = sum(e["patrimoine_financier_net"].values())
    if abs(spfn) > 5e6 * len(SECTEURS):  # milliards publiés à 3 décimales
        echec(f"somme des patrimoines financiers nets = {spfn} € (> arrondi de publication)")
    # I7 : emploi, chômeurs.
    emploi = e["emploi_salarie_marchand"] + e["emploi_public"] + e["emploi_non_salarie"]
    chomeurs = e["population_active"] - emploi
    if chomeurs < 0:
        echec("I7 : chômeurs négatifs")
    elif abs(chomeurs / e["population_active"] - e["chomage_taux"]) > 1e-5:
        echec(f"I7 : 1 − emploi / population active ({chomeurs / e['population_active']:.6f}) ≠ taux de chômage")
    # Historique et scénario.
    h = doc["historique_initial"]
    ns = [n_de(x["trimestre"]) for x in h]
    if len(h) < NB_HISTORIQUE or ns != list(range(ns[0], ns[0] + len(ns))) or ns[-1] != t0:
        echec("historique_initial : au moins 8 trimestres consécutifs finissant au départ")
    for x in h:
        if [v["id"] for v in x["valeurs"]] != VARIABLES_PUBLIEES:
            echec(f"historique {x['trimestre']} : variables ≠ variables publiées")
            break
        if x["nature"] not in ("observe", "scenario") or any(
            v["nature"] not in ("observe", "scenario") or v["valeur"] is None for v in x["valeurs"]
        ):
            echec(f"historique {x['trimestre']} : nature ou valeur invalide")
            break
        if x["nature"] == "observe" and any(v["nature"] != "observe" for v in x["valeurs"]):
            echec(f"historique {x['trimestre']} : trimestre observe avec une valeur de scénario")
    sc = doc["scenario_exogene"]
    ns = [n_de(x["trimestre"]) for x in sc]
    if len(sc) < NB_SCENARIO or ns != list(range(t0 + 1, t0 + 1 + len(sc))):
        echec("scenario_exogene : au moins 52 trimestres consécutifs à partir de trimestre_depart + 1")
    for x in sc:
        if [v["id"] for v in x["valeurs"]] != EXOGENES:
            echec(f"scenario {x['trimestre']} : identifiants ≠ {EXOGENES}")
            break
        for v in x["valeurs"]:
            if (v["valeur"] is None) != (v["nature"] == "sentier_reference") or v["nature"] not in NATURES_SCENARIO:
                echec(f"scenario {x['trimestre']} : {v['id']} valeur/nature incohérentes")
    # Branches.
    br = doc["branches"]
    if [x["id"] for x in br] != [c for c, _, _ in BRANCHES]:
        echec("branches : 10 branches A10 dans l'ordre")
    for x in br:
        p = x["part_emploi_territoire"]
        if len(p) != nb_territoires or abs(sum(p) - 1) > 1e-6 or min(p) < 0:
            echec(f"branche {x['id']} : parts par territoire invalides")
    # Segments.
    sg = doc["segments"]
    if [x["segment"] for x in sg] != ordre_segments:
        echec("segments : ordre ≠ colonne segment de menages.json")
    for x in sg:
        for champ in ("parts_dixiemes", "parts_cinquiemes"):
            if abs(sum(x[champ]) - 1) > 1e-6:
                echec(f"segment {x['segment']} : {champ} ne somme pas à 1")
        if not 0 < x["part_energie_fossile"] < 1:
            echec(f"segment {x['segment']} : part_energie_fossile hors de ]0, 1[")
    if "coefficients" in doc:
        out += controler_c13b(doc, nom)
    # Sources.
    for s in doc["sources"]:
        if s["id"] not in registre:
            echec(f"source {s['id']} absente du registre")
        if s["nature"] not in ("observe", "scenario", "derive", "estime"):
            echec(f"source {s['champ']} : nature {s['nature']!r}")
    texte = json.dumps(doc, allow_nan=False)
    if "NaN" in texte:
        echec("NaN")
    return out


def _vide_ok(x: dict) -> bool:
    """`null` si et seulement si la nature dit pourquoi (jamais un zéro déguisé)."""
    return (x["valeur"] is None) == (x["nature"] in NATURES_VIDES)


def controler_c13b(doc: dict, nom: str) -> list[tuple[str, str]]:
    """Contrôles des données de MAC-001, FIN-001 et TRA-001 (J1-C1-3b)."""
    out: list[tuple[str, str]] = []

    def echec(m):
        out.append(("ECHEC", f"{nom} : {m}"))

    cd, e, co = doc["comptes_depart"], doc["etat_depart"], doc["coefficients"]
    adm = cd["administrations"]
    # MAC-001 : contenus en importations, bouclage des importations induites.
    for k, x in co["contenus_importations"].items():
        if not 0 < x["valeur"] < 1 or x["nature"] not in ("derive", "estime"):
            echec(f"contenu en importations {k} = {x['valeur']} ({x['nature']})")
    ctl = doc["tableau_entrees_sorties"]["controle"]
    if abs(ctl["importations_induites_euros"] - ctl["importations_euros"]) > 1e-4 * ctl["importations_euros"]:
        echec("TES : importations induites par les emplois finals ≠ importations totales (> 1e-4)")
    det = co["parts_detention_dette"]
    parts = list(det["parts"].values())
    if det["nature"] == "non_publie":
        if any(v is not None for v in parts):
            echec("parts de détention de la dette : non_publie avec des valeurs")
    elif None in parts or abs(sum(parts) - 1) > 1e-5 or min(parts) < 0:
        echec("parts de détention de la dette : somme ≠ 1 ou part négative")
    if not 0 < co["part_revenus_distribues"]["valeur"] < 1:
        echec("part des revenus distribués hors de ]0, 1[")
    if abs(co["rho_cal"]["valeur"] - cd["demande"]["variation_stocks"] / cd["pib_valeur"]) > 1e-8:
        echec("rho_cal ≠ variation de stocks / PIB de départ")
    # FIN-001 : bouclage sur les totaux de départ, null motivés.
    rec = e["recettes_observees"]
    if not all(_vide_ok(x) for x in rec.values()):
        echec("recettes_observees : valeur null sans nature qui le motive, ou l'inverse")
    elif sum(x["valeur"] for x in rec.values() if x["valeur"] is not None) != 4 * adm["total_recettes"]:
        echec("recettes_observees : Σ ≠ 4 × total des recettes de départ")
    elif rec["autres_prelevements"]["valeur"] < 0:
        echec("recettes_observees : autres_prelevements négatif")
    for impot, assiettes in e["assiettes_legales"].items():
        for k, x in assiettes.items():
            if not _vide_ok(x) or (x["valeur"] is not None and x["valeur"] <= 0):
                echec(f"assiette {impot}.{k} : valeur {x['valeur']} / nature {x['nature']}")
    dep = e["depenses"]
    if list(dep) != md.THETA or any(list(v) != [*md.SOUS_SECTEURS, "ecart_consolidation"] for v in dep.values()):
        echec("depenses : types θ ou sous-secteurs ≠ FIN-001")
    elif sum(sum(v.values()) for v in dep.values()) != 4 * adm["total_depenses"]:
        echec("depenses : Σ ≠ 4 × total des dépenses de départ")
    ecart = sum(abs(v["ecart_consolidation"]) for v in dep.values())
    if ecart > 0.03 * 4 * adm["total_depenses"]:
        out.append(("ALERTE", f"{nom} : écart de consolidation des dépenses > 3 % du total"))
    ti = e["transferts_internes"]
    verses, recus = sum(x["verses"] for x in ti.values()), sum(x["recus"] for x in ti.values())
    if abs(verses - recus) > 0.005 * verses:
        echec(f"transferts internes : versés {verses} ≠ reçus {recus} (> 0,5 %)")
    actifs = sum(dep["transferts_actifs"].values())
    if not 0 < e["depense_chomage"] < actifs + 4 * adm["total_depenses"] * 0.05:
        echec("depense_chomage hors de ]0, transferts aux actifs]")
    # TRA-001 : tranches en multiples du Smic.
    tra = doc["tranches_salaires"]
    tr = tra["tranches"]
    bornes = [x["borne_basse_smic"] for x in tr]
    if any(b not in bornes for b in BORNES_TRA_REQUISES) or bornes != sorted(bornes):
        echec(f"tranches de salaire : bornes {BORNES_TRA_REQUISES} requises, croissantes")
    if any(tr[k]["borne_haute_smic"] != tr[k + 1]["borne_basse_smic"] for k in range(len(tr) - 1)):
        echec("tranches de salaire : tranches non contiguës")
    for champ in ("part_emploi", "part_masse_salariale"):
        if abs(sum(x[champ] for x in tr) - 1) > 1e-5:
            echec(f"tranches de salaire : Σ {champ} ≠ 1")
    moy = sum(x["part_emploi"] * x["salaire_moyen_smic"] for x in tr if x["salaire_moyen_smic"] is not None)
    if abs(moy - tra["salaire_moyen_smic"]) > 1e-4 * tra["salaire_moyen_smic"]:
        echec("tranches de salaire : Σ part × salaire moyen ≠ salaire moyen publié")
    for x in tr:
        sm = x["salaire_moyen_smic"]
        if sm is not None and not (x["borne_basse_smic"] <= sm <= (x["borne_haute_smic"] or math.inf)):
            echec(f"tranche {x['borne_basse_smic']} : salaire moyen {sm} hors de la tranche")
    if any(x["part_non_qualifies"] is not None for x in tr) and tra["part_non_qualifies"]["nature"] == "non_publie":
        echec("tranches de salaire : part_non_qualifies renseignée mais déclarée non publiée")
    for x in doc["segments"]:
        if (x["part_consommation_taux_normal"] is None) != (
            x.get("part_consommation_taux_normal_statut") in NATURES_VIDES
        ):
            echec(f"segment {x['segment']} : part_consommation_taux_normal null sans statut")
    return out


def check(jeu_dir: Path) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    p_jeu = jeu_dir / "macro.json"
    p_pir = _dossier(MILLESIME_2012) / "population_ir.json"
    chemins = {
        p_jeu: "macro.json",
        **{_dossier(a) / "macro.json": f"paquets/{a}/macro.json" for a in DEPARTS_VALIDATION},
        p_pir: f"paquets/{MILLESIME_2012}/population_ir.json",
    }
    for p, nom in chemins.items():
        if not p.exists():
            out.append(("ECHEC", f"{nom} absent (lancer `python -m pipeline macro`)"))
    if any(n == "ECHEC" for n, _ in out):
        return out
    registre = {e["id"] for e in yaml.safe_load(paths.REGISTRE_SOURCES.read_text(encoding="utf-8")) or []}
    menages = json.loads((jeu_dir / "menages.json").read_text(encoding="utf-8"))
    ordre = next(c["valeurs"] for c in menages["colonnes_foyers"] if c["nom"] == "segment")
    nb_t = len(json.loads((jeu_dir / "territoires.json").read_text(encoding="utf-8"))["territoires"])
    a, m = calendrier()
    docs = {p: json.loads(p.read_text(encoding="utf-8")) for p in chemins}
    out += controler(docs[p_jeu], menages["millesime"], trimestre_depart(a, m), ordre, nb_t, registre, "macro.json")
    for millesime, depart in DEPARTS_VALIDATION.items():
        p = _dossier(millesime) / "macro.json"
        out += controler(docs[p], millesime, trimestre_depart(*depart), ordre, nb_t, registre, chemins[p])
    pir = docs[p_pir]
    if pir.get("format") != FORMAT_POPULATION_IR or set(pir.get("indices", {})) != {"salaires", "pensions", "autres"}:
        out.append(("ECHEC", "population_ir.json : format ou indices"))
    elif not all(0.3 < x["indice"] < 1.5 for x in pir["indices"].values()):
        out.append(("ECHEC", "population_ir.json : indice hors de ]0,3 ; 1,5["))
    for p, nom in chemins.items():
        taille = p.stat().st_size
        if taille > TAILLE_MAX:
            out.append(("ECHEC", f"{nom} : {taille} octets > budget de {TAILLE_MAX}"))
    for s in REQUIRES:
        if not interim_exists(s):
            out.append(("NOTE", f"intermédiaire {s} absent : reconstruction non comparée (CI sans cache)"))
            break
    else:
        try:
            attendus = documents()
        except Exception as exc:  # intermédiaires présents mais incomplets
            out.append(("ECHEC", f"reconstruction impossible : {exc!r}"))
            attendus = {}
        for p, doc in attendus.items():
            q = p if p.parent != paths.JEU else jeu_dir / p.name
            if q.exists() and q.read_text(encoding="utf-8") != dumps_jeu(doc):
                out.append(
                    (
                        "ECHEC",
                        f"{chemins.get(q, q.name)} n'est pas à jour avec les intermédiaires "
                        "(relancer `python -m pipeline macro`)",
                    )
                )
    if not any(n == "ECHEC" for n, _ in out):
        e = docs[p_jeu]["etat_depart"]
        h = docs[p_jeu]["historique_initial"][-1]["valeurs"]
        out.append(
            (
                "OK",
                f"macro.json : départ {docs[p_jeu]['trimestre_depart']}, PIB trimestriel "
                f"{docs[p_jeu]['comptes_depart']['pib_valeur'] / 1e9:.1f} Md€, dette "
                f"{e['dette_apu'] / 1e9:.0f} Md€ ({h[4]['valeur']:.1%} du PIB), invariants I2 à I7 vérifiés ; "
                f"paquets {', '.join(map(str, DEPARTS_VALIDATION))} et population_ir conformes ; "
                f"{sum(p.stat().st_size for p in chemins) / 1e3:.0f} ko au total",
            )
        )
    return out
