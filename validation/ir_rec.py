"""Évaluateur de l'épisode IR-REC (`validation/episodes/IR-REC.yaml`, gelé le 2026-12-13).

Grandeur comparée (définition de l'épisode) : somme pondérée de la sortie `ir_droits_simples_euros` de FIS-001,
lue dans `agregat_national.ir_droits_simples_total_euros`, à l'état initial (aucune réforme, aucun mois joué).
Ensemble : une population par graine (`pipeline.population.construire`), le moteur créé avec la même graine.

Comparaisons rapportées à côté du verdict, jamais bloquantes au J0 (ADR 0002-D2) :
- témoins : foyers par tranche marginale (sortie `tranche_marginale` 1 à 5), fourchettes gelées de l'épisode ;
- répartitions informatives : impôt au barème moyen par part par dixième national de RFR par part (PAR_003
  national, onglet a2024) et impôt au barème par territoire (14 tableaux régionaux de la cible) ;
- grandeurs hors impôt de la population (RFR, revenu imposable, complément de RFR, salaires, pensions,
  effectifs par dixième), pour le diagnostic ;
- contrôles hors impôt des corrections C2 à C4 du diagnostic (`validation/diagnostics/IR-REC-2026-12-14.md`) :
  complément de RFR (annexe `docs/mecanismes/annexes/FIS-001-rfr.md`), salaires d'IRCOM, effectifs et RFR
  moyen par part des dixièmes, parts du sommet. Mesurés ici sur les sorties du moteur, indépendamment du code
  de `pipeline/population/controles.py` ; tolérances fixées par le diagnostic avant la correction ;
- contrôle du sommet pré-enregistré (`validation/preenregistrement/IR-REC-sommet.md`, § 5, et ses errata) :
  mesure de référence de S, recalculée ici depuis les sorties du moteur (poids, parts, RFR) et les montants par
  poste du complément de RFR, comparée à la mesure de la construction (`controles.part_sommet`) ; indicateurs
  des neuf fractiles de 99 à 99,9 sans verdict (§ 6). Il ne change pas le verdict de l'épisode.

Toutes les entrées sont des fichiers versionnés (`validation/donnees/`, `data/jeu/`, structure a priori de la
population) : aucun cache, aucun réseau.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import yaml

from .verdict import REUSSI, juger, quantiles

ID = "IR-REC"
GRAINE_VERSIONNEE = 1
MILLIARD = 1e9

QUALIFICATION = (
    "IR-REC est un contrôle comptable du barème et de la population, pas une validation indépendante : la "
    "population est calée sur les revenus et les parts qui déterminent l'essentiel de l'impôt au barème "
    "(ADR 0002-D3). Seul le total est bloquant ; témoins et répartitions sont informatifs au J0 (ADR 0002-D2)."
)


# --------------------------------------------------------------------------------------- références publiées


@dataclass(frozen=True)
class Dixieme:
    dixieme: int
    borne_inferieure_euros: float | None
    borne_superieure_euros: float | None
    parts_publie: float
    impot_par_part_publie_euros: float


@dataclass(frozen=True)
class References:
    """Valeurs publiées lues dans les copies hors ligne de `validation/donnees/` et la structure a priori."""

    cible_territoires: dict[str, float]  # euros, ordre de ir_rec_cible.json
    dixiemes: list[Dixieme]
    temoins_publies: dict[int, float]  # tranche_marginale -> foyers (non-résidents compris)
    taux_par_tranche: dict[int, float]  # tranche_marginale -> taux marginal
    rfr_residents: float
    salaires_residents: float
    pensions_residents: float
    foyers_residents: float
    complement_rfr_releve: float  # structure a priori : relevé 2042 × coefficients de l'annexe, non-résidents compris
    complement_rfr_national: float  # même relevé recalculé depuis decl2042_cases.json
    complement_rfr_residents: float  # part des non-résidents retirée selon la nature de chaque groupe
    parts_non_residents: dict[str, float]  # salaires, pensions, autres (zone ET d'IRCOM)
    salaires_territoires: dict[str, float]  # IRCOM, marge 4 : salaires imposables + S1, S2, S4, S5
    rfr_par_part_dixiemes: dict[int, float]  # PAR_003 national, euros de RFR par part, dixièmes 1 à 10
    sommet: dict[str, tuple[float, float]]  # dernier_centieme, dernier_millieme -> (borne inférieure €, parts)
    imposes_residents: float  # IRCOM : foyers à impôt net positif, résidents (informatif)
    # Contrôle du sommet pré-enregistré (IR-REC-sommet.md) : α_p par poste, bloc `preenregistrement` et série
    # publiée de 2020 par bande de parts (validation/donnees/ir_rec_sommet.json).
    alphas_sommet: dict[str, float]
    sommet_preenregistre: dict
    sommet_publie_2020: dict[str, float]  # groupe (« > 99,9 », « 99-99,1 »…) -> pourcent du RFR

    @classmethod
    def charger(cls, racine: Path) -> References:
        dd = racine / "validation" / "donnees"

        def lire(nom: str) -> dict:
            return json.loads((dd / nom).read_text(encoding="utf-8"))

        cible = lire("ir_rec_cible.json")
        cible_territoires = {
            ligne["territoire"]: ligne["redevables_milliers"]
            * 1e3
            * ligne["parts_moyen"]
            * ligne["impot_bareme_moyen_par_part_keuros"]
            * 1e3
            for ligne in cible["lignes"]
        }
        parts = {ligne["dixieme"]: ligne for ligne in lire("par003_parts_dixiemes.json")["lignes"]}
        impots = {ligne["dixieme"]: ligne for ligne in lire("par003_impot_dixiemes.json")["lignes"]}
        if sorted(parts) != list(range(1, 11)) or sorted(impots) != list(range(1, 11)):
            raise ValueError("PAR_003 : les dixièmes 1 à 10 sont attendus")
        dixiemes = []
        for d in range(1, 11):
            p, i = parts[d], impots[d]
            if (p["borne_inferieure_keuros"], p["borne_superieure_keuros"]) != (
                i["borne_inferieure_keuros"],
                i["borne_superieure_keuros"],
            ):
                raise ValueError(f"PAR_003 : bornes du dixième {d} différentes entre parts et impôt")
            dixiemes.append(
                Dixieme(
                    dixieme=d,
                    borne_inferieure_euros=None
                    if p["borne_inferieure_keuros"] is None
                    else p["borne_inferieure_keuros"] * 1e3,
                    borne_superieure_euros=None
                    if p["borne_superieure_keuros"] is None
                    else p["borne_superieure_keuros"] * 1e3,
                    parts_publie=p["parts_moyen"],
                    impot_par_part_publie_euros=i["impot_bareme_moyen_par_part_keuros"] * 1e3,
                )
            )
        tm = lire("taux_marginal_2024.json")["lignes"]
        temoins = {ligne["tranche_marginale"]: ligne["nb_foyers_milliers"] * 1e3 for ligne in tm}
        taux = {ligne["tranche_marginale"]: ligne["taux_marginal"] for ligne in tm}
        regions = [ligne for ligne in lire("ircom_regions.json")["lignes"] if ligne["niveau"] == "total"]
        totaux = [ligne for ligne in regions if ligne["territoire"]]
        etranger = [ligne for ligne in regions if ligne["zone_ircom"] == "ET"]
        if len(etranger) != 1:
            raise ValueError("ircom_regions.json : une ligne totale de la zone ET attendue")
        et = etranger[0]

        def part_et(cle: str) -> float:
            return et[cle] / (et[cle] + sum(ligne[cle] for ligne in totaux))

        parts_nr = {
            "salaires": part_et("salaires_euros"),
            "pensions": part_et("pensions_euros"),
            "autres": part_et("rfr_euros"),
        }
        structure = yaml.safe_load(
            (racine / "pipeline" / "population" / "structure_a_priori.yaml").read_text(encoding="utf-8")
        )
        national, residents = complement_releve(lire("decl2042_cases.json")["lignes"], structure, parts_nr)
        rfr_dix = {ligne["ligne"]: ligne for ligne in lire("par003_rfr_dixiemes.json")["lignes"]}
        for d in dixiemes:
            ligne = rfr_dix[str(d.dixieme)]
            if ligne["parts_moyen"] != d.parts_publie:
                raise ValueError(f"PAR_003 : parts du dixième {d.dixieme} différentes entre les copies hors ligne")
        sommet_doc = lire("ir_rec_sommet.json")
        if sommet_doc["preenregistrement"].get("statut") != "recopie":
            raise ValueError("ir_rec_sommet.json : bloc preenregistrement non recopié")
        imposes = [
            ligne
            for ligne in lire("ircom_imposes.json")["lignes"]
            if ligne["niveau"] == "total" and ligne["territoire"]
        ]
        return cls(
            cible_territoires=cible_territoires,
            dixiemes=dixiemes,
            temoins_publies=temoins,
            taux_par_tranche=taux,
            rfr_residents=float(sum(ligne["rfr_euros"] for ligne in totaux)),
            salaires_residents=float(sum(ligne["salaires_euros"] for ligne in totaux)),
            pensions_residents=float(sum(ligne["pensions_euros"] for ligne in totaux)),
            foyers_residents=float(sum(ligne["nb_foyers"] for ligne in totaux)),
            complement_rfr_releve=float(structure["releves"]["complement_rfr_euros"]),
            complement_rfr_national=national,
            complement_rfr_residents=residents,
            parts_non_residents=parts_nr,
            salaires_territoires={ligne["territoire"]: float(ligne["salaires_euros"]) for ligne in totaux},
            rfr_par_part_dixiemes={k: rfr_dix[str(k)]["rfr_moyen_par_part_keuros"] * 1e3 for k in range(1, 11)},
            sommet={
                cle: (rfr_dix[cle]["borne_inferieure_keuros"] * 1e3, float(rfr_dix[cle]["parts_moyen"]))
                for cle in ("dernier_centieme", "dernier_millieme")
            },
            imposes_residents=float(sum(ligne["nb_foyers_imposes"] for ligne in imposes)),
            alphas_sommet=alphas_postes(lire("decl2042_cases.json")["lignes"], structure),
            sommet_preenregistre=sommet_doc["preenregistrement"],
            sommet_publie_2020={
                ligne["groupe"]: float(ligne["valeur"])
                for ligne in sommet_doc["lignes"]
                if ligne["bloc"] == "serie_publiee" and ligne["annee"] == 2020
            },
        )

    @property
    def cible_totale(self) -> float:
        return float(sum(self.cible_territoires.values()))


def complement_releve(cases: list[dict], structure: dict, parts_nr: dict[str, float]) -> tuple[float, float]:
    """Relevé du complément de RFR (national, résidents) : groupes S1 à E1 de l'annexe × coefficients.

    Groupes et coefficients : annexe FIS-001-rfr (§ 2), recopiés dans `structure_a_priori.yaml`
    (`hypotheses.complement_rfr`) ; nature de chaque groupe (salaires, pensions, autres) lue dans les postes,
    pour retirer la part des non-résidents (la source ne la publie pas par case).
    """
    hc = structure["hypotheses"]["complement_rfr"]
    coefs = hc["coefficients"]
    nature = {g: poste["nature"] for poste in hc["postes"].values() for g in poste["groupes"]}
    national = residents = 0.0
    for x in cases:
        g = x["groupe"]
        if g not in nature:
            continue  # salaires imposables, quotient et option, exclusions : hors complément
        c = coefs.get(g, 1.0)
        c = float(c[x["case"]]) if isinstance(c, dict) else float(c)
        national += x["montant"] * c
        residents += x["montant"] * c * (1.0 - parts_nr[nature[g]])
    return national, residents


def tranche_du_temoin(temoin_id: str, refs: References) -> int:
    """`foyers_taux_marginal_<taux en %>` -> indice de `tranche_marginale` (1 = première tranche)."""
    prefixe = "foyers_taux_marginal_"
    if not temoin_id.startswith(prefixe):
        raise ValueError(f"témoin inconnu : {temoin_id}")
    pourcent = int(temoin_id[len(prefixe) :])
    trouvees = [k for k, t in refs.taux_par_tranche.items() if round(t * 100) == pourcent]
    if len(trouvees) != 1:
        raise ValueError(f"témoin {temoin_id} : aucune tranche unique au taux de {pourcent} %")
    return trouvees[0]


# ------------------------------------------------------------------------------------------ un tirage


def masque_dixieme(quotient: np.ndarray, d: Dixieme) -> np.ndarray:
    """Foyers dont le RFR par part est dans ]borne inférieure, borne supérieure] (bornes publiées)."""
    m = np.ones(quotient.shape, dtype=bool)
    if d.borne_inferieure_euros is not None:
        m &= quotient > d.borne_inferieure_euros
    if d.borne_superieure_euros is not None:
        m &= quotient <= d.borne_superieure_euros
    return m


def deciles_effectif_egal(quotient: np.ndarray, w: np.ndarray) -> np.ndarray:
    """Décile (0 à 9) à effectif pondéré égal : rang selon le RFR par part, poids cumulé au milieu du foyer."""
    ordre = np.lexsort((np.arange(len(quotient)), quotient))
    cumul = np.cumsum(w[ordre]) - 0.5 * w[ordre]
    d = np.empty(len(quotient), dtype=np.int64)
    d[ordre] = np.minimum(9, np.floor(10.0 * cumul / float(w.sum())).astype(np.int64))
    return d


def statistiques_tirage(
    sorties: dict,
    foyers: dict,
    territoires: list[dict],
    national: dict,
    refs: References,
    territoire_foyers: np.ndarray | None = None,
    salaires_exoneres: np.ndarray | None = None,
    postes_complement: dict[str, list[int]] | None = None,
) -> dict:
    """Grandeurs d'un tirage, en euros et en foyers, à partir des sorties du moteur et des colonnes du fichier.

    `salaires_exoneres` (S1, S2, S4, S5 de l'annexe, par foyer) n'est pas une colonne de FIS-001 : fourni par la
    construction, il permet de comparer les salaires aux salaires d'IRCOM (marge 4) ; sans lui, ces contrôles
    valent NaN. `postes_complement` (montants par poste du complément de RFR, par foyer) : fourni par la
    construction pour le contrôle du sommet ; sans lui, le contrôle n'est pas mesuré (None).
    """
    w = np.asarray(sorties["poids"], dtype=float)
    ds = np.asarray(sorties["ir_droits_simples_euros"], dtype=float)
    r = np.asarray(sorties["revenu_imposable_euros"], dtype=float)
    n = np.asarray(sorties["parts_fiscales"], dtype=float)
    rfr = np.asarray(sorties["revenu_fiscal_reference_euros"], dtype=float)
    tm = np.asarray(sorties["tranche_marginale"], dtype=int)
    comp = np.asarray(foyers["complement_rfr_euros"], dtype=float)
    salaires = np.asarray(foyers["salaires_declarant1_euros"], dtype=float) + np.asarray(
        foyers["salaires_declarant2_euros"], dtype=float
    )
    pensions = np.asarray(foyers["pensions_declarant1_euros"], dtype=float) + np.asarray(
        foyers["pensions_declarant2_euros"], dtype=float
    )
    autres = np.asarray(foyers["autres_revenus_nets_euros"], dtype=float)
    if not (len(w) == len(ds) == len(comp)):
        raise ValueError("sorties du moteur et colonnes du fichier de longueurs différentes")
    if np.any(n <= 0):
        raise ValueError("parts fiscales nulles ou négatives")
    total_w = float(w.sum())
    quotient = rfr / n
    if salaires_exoneres is not None and territoire_foyers is not None:
        salaires_ircom = salaires + np.asarray(salaires_exoneres, dtype=float)
        ecarts = [
            float((w * salaires_ircom)[territoire_foyers == t].sum()) / s - 1.0
            for t, s in refs.salaires_territoires.items()
        ]
        salaires_ircom_total = float((w * salaires_ircom).sum())
        ecart_salaires = max(ecarts, key=abs)
    else:
        salaires_ircom_total = ecart_salaires = float("nan")
    decile = deciles_effectif_egal(quotient, w)
    rfr_par_part_egal = []
    for k in range(10):
        parts_k = float((w * n)[decile == k].sum())
        rfr_par_part_egal.append(float((w * rfr)[decile == k].sum()) / parts_k if parts_k > 0 else float("nan"))
    sommet = {}
    for cle, (borne, _) in refs.sommet.items():
        m = quotient > borne
        sommet[cle] = float((w * n)[m].sum()) / float(w[m].sum()) if w[m].sum() > 0 else float("nan")
    dixiemes = []
    for d in refs.dixiemes:
        m = masque_dixieme(quotient, d)
        wd = float(w[m].sum())
        pd = float((w * n)[m].sum())
        dixiemes.append(
            {
                "dixieme": d.dixieme,
                "effectif_part": wd / total_w,
                "parts": pd / wd if wd > 0 else float("nan"),
                "impot_par_part_euros": float((w * ds)[m].sum()) / pd if pd > 0 else float("nan"),
                "rfr_par_part_euros": float((w * rfr)[m].sum()) / pd if pd > 0 else float("nan"),
                "complement_par_part_euros": float((w * comp)[m].sum()) / pd if pd > 0 else float("nan"),
                "impot_total_euros": float((w * ds)[m].sum()),
            }
        )
    if postes_complement is not None:
        somme_postes = sum(np.asarray(v, dtype=float) for v in postes_complement.values())
        if np.max(np.abs(somme_postes - comp)) > 0.5:
            raise ValueError("postes du complément : leur somme diffère de complement_rfr_euros")
        sommet_mesure = mesure_sommet(
            w,
            n,
            rfr,
            np.asarray(foyers["id"]),
            {k: np.asarray(v, dtype=float) for k, v in postes_complement.items()},
            refs.alphas_sommet,
        )
    else:
        sommet_mesure = None
    return {
        "sommet_preenregistre": sommet_mesure,
        "impot_total_euros": float(national["ir_droits_simples_total_euros"]),
        "impot_somme_foyers_euros": float((w * ds).sum()),
        "temoins": {int(k): float(w[tm == k].sum()) for k in sorted(refs.temoins_publies)},
        "temoins_impot_euros": {int(k): float((w * ds)[tm == k].sum()) for k in sorted(refs.temoins_publies)},
        "territoires": {t["id"]: float(t["ir_droits_simples_total_euros"]) for t in territoires},
        "dixiemes": dixiemes,
        "hors_impot": {
            "foyers": total_w,
            "rfr_euros": float((w * rfr).sum()),
            "revenu_imposable_euros": float((w * r).sum()),
            "complement_rfr_euros": float((w * comp).sum()),
            "salaires_euros": float((w * salaires).sum()),
            "salaires_ircom_euros": salaires_ircom_total,
            "pensions_euros": float((w * pensions).sum()),
            "autres_revenus_nets_euros": float((w * autres).sum()),
            "parts_moyennes": float((w * n).sum()) / total_w,
        },
        "foyers_droits_simples_positifs": float(w[ds > 0].sum()),
        "controles": {
            "ecart_salaires_ircom_max": ecart_salaires,
            "rfr_par_part_effectif_egal": rfr_par_part_egal,
            "parts_sommet": sommet,
        },
    }


# -------------------------------------------------------------- contrôle du sommet pré-enregistré (S)

CASES_SOMMET = ("2DC", "2TR", "3VG", "3UA")
SEUIL_G1 = 0.001  # G1 : dernier millième des parts classées par RFR par part (§ 1)


def _libelle_centile(x: float) -> str:
    texte = f"{x:.1f}".replace(".", ",")
    return texte[:-2] if texte.endswith(",0") else texte


# Bandes de parts du § 6, comptées depuis le haut : « 99-99,1 » va de 1 % à 0,9 % des parts les plus aisées.
FRACTILES = [
    (f"{_libelle_centile(99 + k / 10)}-{_libelle_centile(99 + (k + 1) / 10)}", 0.01 - (k + 1) * 0.001, 0.01 - k * 0.001)
    for k in range(9)
]


def _coefficient(coefs: dict, groupe: str, case: str) -> float:
    c = coefs.get(groupe, 1.0)
    return float(c[case]) if isinstance(c, dict) else float(c)


def alphas_postes(cases: list[dict], structure: dict) -> dict[str, float]:
    """α_p de chaque poste du complément (§ 5, point 6) : montant déclaré des cases 2DC, 2TR, 3VG, 3UA parmi les
    groupes du poste, rapporté au montant retenu (coefficients de l'annexe) de tous les groupes du poste."""
    hc = structure["hypotheses"]["complement_rfr"]
    coefs = hc["coefficients"]
    par_groupe: dict[str, list[dict]] = {}
    for x in cases:
        par_groupe.setdefault(x["groupe"], []).append(x)
    alphas = {}
    for nom, poste in hc["postes"].items():
        lignes = [x for g in poste["groupes"] for x in par_groupe.get(g, [])]
        retenu = sum(x["montant"] * _coefficient(coefs, x["groupe"], x["case"]) for x in lignes)
        quatre = sum(x["montant"] for x in lignes if x["case"] in CASES_SOMMET)
        alphas[nom] = float(quatre) / float(retenu) if retenu > 0 else 0.0
    return alphas


def fractions_bande(
    w: np.ndarray, n: np.ndarray, q: np.ndarray, ids: np.ndarray, haut: float, bas: float
) -> np.ndarray:
    """Fraction f_i des parts de chaque foyer comprise dans la bande [haut ; bas] de la part cumulée des parts,
    comptée depuis le haut (foyers classés par RFR par part décroissant, puis identifiant croissant) ; un foyer
    à cheval n'entre que pour la fraction de ses parts dans la bande (§ 5, points 4 et 5)."""
    ordre = np.lexsort((np.asarray(ids), -np.asarray(q, dtype=float)))
    wn = (np.asarray(w, dtype=float) * np.asarray(n, dtype=float))[ordre]
    if np.any(wn <= 0):
        raise ValueError("poids × parts nul ou négatif")
    total = float(wn.sum())
    avant = np.cumsum(wn) - wn
    f_ord = np.clip((bas * total - avant) / wn, 0.0, 1.0) - np.clip((haut * total - avant) / wn, 0.0, 1.0)
    f = np.zeros(len(wn))
    f[ordre] = f_ord
    return f


def mesure_sommet(
    w: np.ndarray,
    n: np.ndarray,
    rfr: np.ndarray,
    ids: np.ndarray,
    montants: dict[str, np.ndarray],
    alphas: dict[str, float],
    seuil: float = SEUIL_G1,
) -> dict:
    """Règle de mesure du § 5 de IR-REC-sommet.md : S sur G1, ᾱ, et la même part sur les bandes du § 6.

    Entrées : poids, parts fiscales et RFR (sorties de FIS-001), identifiants de foyer, montants par poste du
    complément de RFR (euros, par foyer), α_p par poste. Aucune grandeur d'impôt n'est lue.
    """
    w = np.asarray(w, dtype=float)
    n = np.asarray(n, dtype=float)
    rfr = np.asarray(rfr, dtype=float)
    q = rfr / n
    a = np.zeros(len(w))
    m_pos = np.zeros(len(w))
    for nom, m in montants.items():
        alpha = float(alphas.get(nom, 0.0))
        if alpha > 0:
            m = np.asarray(m, dtype=float)
            a += alpha * m
            m_pos += m

    def part(f: np.ndarray) -> tuple[float, float, float]:
        fw = f * w
        num = float(fw @ a)
        den = float(fw @ rfr)
        return num, (num / den if den > 0 else float("nan")), float(fw @ m_pos)

    f1 = fractions_bande(w, n, q, ids, 0.0, seuil)
    num, s, base = part(f1)
    return {
        "s": s,
        "alpha_moyen": num / base if base > 0 else float("nan"),
        "foyers_g1": int(np.count_nonzero(f1 > 0)),
        "foyers_representes_g1": float((f1 * w).sum()),
        "fractiles": {lib: part(fractions_bande(w, n, q, ids, haut, bas))[1] for lib, haut, bas in FRACTILES},
    }


# ------------------------------------------------------------------------------------------ l'ensemble


# Une graine -> octets de menages.json, ou (octets, salaires exonérés S1, S2, S4, S5 par foyer), ou
# (octets, salaires exonérés, extras) ; extras : {"postes": montants par poste du complément par foyer,
# "sommet_construction": S mesuré par la construction, "alphas_construction": α_p de la construction}.
Fournisseur = Callable[[int], "bytes | tuple"]


def fournisseur_pipeline() -> Fournisseur:
    """Populations de `pipeline.population.construire` (entrées versionnées chargées une fois)."""
    from pipeline import population

    entrees = population.Entrees.charger()

    def fournir(graine: int) -> tuple:
        r = population.construire(graine, entrees)
        extras = {
            "postes": r.postes_complement,
            "sommet_construction": float(r.rapport["sommet"].s),
            "alphas_construction": {p.nom: p.alpha for p in entrees.postes},
        }
        return r.octets(), r.salaires_exoneres, extras

    return fournir


def _resume(valeurs: list[float], **extra) -> dict:
    med, q10, q90 = quantiles(valeurs)
    return {"mediane": med, "q10": q10, "q90": q90, **extra}


def _resume_ou_rien(valeurs: list[float], **extra) -> dict | None:
    """Résumé, ou None si une valeur manque (NaN) dans l'ensemble."""
    return _resume(valeurs, **extra) if np.all(np.isfinite(valeurs)) else None


def _deballer(fourni) -> tuple[bytes, list[int] | None, dict]:
    if isinstance(fourni, bytes):
        return fourni, None, {}
    if len(fourni) == 2:
        return fourni[0], fourni[1], {}
    return fourni[0], fourni[1], dict(fourni[2] or {})


def _jouer(
    moteur, octets: bytes, exoneres, graine: int, params: bytes, territoires_json: bytes, refs, postes=None
) -> dict:
    doc = json.loads(octets)
    partie = moteur.Partie(octets, params, territoires_json, graine)
    territoire_foyers = np.asarray(doc["menages"]["territoire"])[np.asarray(doc["foyers"]["menage"], dtype=int)]
    return statistiques_tirage(
        json.loads(partie.sorties_foyers()),
        doc["foyers"],
        json.loads(partie.agregats_territoires()),
        json.loads(partie.agregat_national()),
        refs,
        territoire_foyers=territoire_foyers,
        salaires_exoneres=None if exoneres is None else np.asarray(exoneres, dtype=float),
        postes_complement=postes,
    )


def controles_corrections(tirages: list[dict], refs: References) -> list[dict]:
    """Contrôles hors impôt des corrections C2 à C4, fixés par le diagnostic avant la correction.

    Chaque contrôle : relevé, médiane et intervalle à 80 % sur l'ensemble, tolérance, nombre de tirages dans la
    tolérance. Ce ne sont ni des marges ni des témoins : ils ne jugent que la construction de la population.
    """
    lignes: list[dict] = []

    def ajouter(code, libelle, releve, unite, tolerance, valeurs, dans):
        res = _resume_ou_rien(valeurs)
        lignes.append(
            {
                "code": code,
                "libelle": libelle,
                "releve": releve,
                "unite": unite,
                "tolerance": tolerance,
                "resume": res,
                "tirages_dans_tolerance": None if res is None else int(sum(bool(dans(v)) for v in valeurs)),
                "n": len(valeurs),
                "mediane_dans_tolerance": None if res is None else bool(dans(res["mediane"])),
            }
        )

    rel = refs.complement_rfr_residents
    ajouter(
        "C2",
        "complément de RFR des résidents (Σ poids × complément)",
        rel / MILLIARD,
        "Md€",
        "± 2 %",
        [x["hors_impot"]["complement_rfr_euros"] / MILLIARD for x in tirages],
        lambda v: abs(v / (rel / MILLIARD) - 1) <= 0.02,
    )
    ajouter(
        "C2",
        "salaires imposables + S1, S2, S4, S5 : écart maximal à IRCOM par territoire (marge 4)",
        0.0,
        "%",
        "± 2 %",
        [100 * x["controles"]["ecart_salaires_ircom_max"] for x in tirages],
        lambda v: abs(v) <= 2.0,
    )
    for i, d in enumerate(refs.dixiemes):
        ajouter(
            "C3",
            f"effectif du dixième {d.dixieme} aux bornes publiées",
            10.0,
            "%",
            "10 % ± 1 point",
            [100 * x["dixiemes"][i]["effectif_part"] for x in tirages],
            lambda v: abs(v - 10.0) <= 1.0,
        )
    for k in range(1, 11):
        pub = refs.rfr_par_part_dixiemes[k] / 1e3
        ajouter(
            "C3",
            f"RFR moyen par part du dixième {k} (effectif égal)",
            pub,
            "k€",
            "± 3 %",
            [x["controles"]["rfr_par_part_effectif_egal"][k - 1] / 1e3 for x in tirages],
            lambda v, pub=pub: abs(v / pub - 1) <= 0.03,
        )
    for cle, nom in (("dernier_centieme", "dernier centième"), ("dernier_millieme", "dernier millième")):
        borne, parts = refs.sommet[cle]
        ajouter(
            "C4",
            f"parts moyennes du {nom} (RFR par part > {borne / 1e3:.2f} k€)".replace(".", ","),
            parts,
            "parts",
            "± 5 %",
            [x["controles"]["parts_sommet"][cle] for x in tirages],
            lambda v, parts=parts: abs(v / parts - 1) <= 0.05,
        )
    return lignes


def controle_sommet(tirages: list[dict], extras: list[dict], graines: list[int], refs: References) -> dict | None:
    """Contrôle du sommet pré-enregistré (IR-REC-sommet.md, § 4, § 5 et errata du § 12) : S par graine, verdict
    de validation/verdict.py sur la fourchette 0,55 à 0,73 dont la borne basse vaut 0,55 × min(1, ᾱ / 0,96)
    (ᾱ : médiane des graines), comparaison à la mesure de la construction, et indicateurs du § 6 sans verdict.
    None si les montants par poste du complément n'ont pas été fournis."""
    mesures = [t["sommet_preenregistre"] for t in tirages]
    if not mesures or any(m is None for m in mesures):
        return None
    pre = refs.sommet_preenregistre
    bb = pre["borne_basse_mesure"]
    haute = float(pre["fourchette_s"]["haute"])
    s = [m["s"] for m in mesures]
    ab = [m["alpha_moyen"] for m in mesures]
    alpha_med = quantiles(ab)[0]
    basse = float(bb["facteur"]) * min(1.0, alpha_med / float(bb["alpha_reference"]))
    res = juger(s, basse, haute)
    construction = [e.get("sommet_construction") for e in extras]
    ecart_construction = None
    if all(c is not None for c in construction):
        ecart_construction = max(abs(a - b) for a, b in zip(s, construction, strict=True))
    alphas_c = extras[0].get("alphas_construction") if extras else None
    ecart_alphas = (
        max(abs(refs.alphas_sommet.get(k, 0.0) - alphas_c.get(k, 0.0)) for k in set(refs.alphas_sommet) | set(alphas_c))
        if alphas_c
        else None
    )
    fractiles = []
    for lib, _, _ in FRACTILES:
        vals = [m["fractiles"][lib] for m in mesures]
        fractiles.append({"groupe": lib, "publie_2020": refs.sommet_publie_2020.get(lib), **_resume(vals)})
    return {
        "grandeur": (
            "S, part des cases 2DC, 2TR, 3VG, 3UA dans le RFR de G1 (dernier millième des parts classées par RFR "
            "par part)"
        ),
        "valeurs": s,
        "alpha": ab,
        "alpha_median": alpha_med,
        "alphas_postes": refs.alphas_sommet,
        "basse": basse,
        "basse_arrondie": float(bb["structure_actuelle"]["borne_basse"]),
        "haute": haute,
        "fourchette_part_vraie": [float(pre["fourchette_s"]["basse"]), haute],
        "enveloppe_transportee": pre.get("enveloppe_transportee"),
        "resume": res.vers_dict(),
        "verdict": "tenu" if res.verdict == REUSSI else "non tenu",
        "resume_arrondie": juger(s, float(bb["structure_actuelle"]["borne_basse"]), haute).vers_dict(),
        "resume_part_vraie": juger(s, float(pre["fourchette_s"]["basse"]), haute).vers_dict(),
        "graine_versionnee": s[graines.index(GRAINE_VERSIONNEE)] if GRAINE_VERSIONNEE in graines else None,
        "foyers_g1": _resume([float(m["foyers_g1"]) for m in mesures]),
        "construction": construction,
        "ecart_max_construction": ecart_construction,
        "ecart_max_alphas": ecart_alphas,
        "publie_2020_g1": refs.sommet_publie_2020.get("> 99,9"),
        "fractiles": fractiles,
    }


def evaluer(
    episode: dict,
    graines: list[int],
    racine: Path,
    fournisseur: Fournisseur | None = None,
    moteur=None,
) -> dict:
    """Joue le moteur sur une population par graine et compare à la cible, aux témoins et aux répartitions."""
    if episode.get("id") != ID:
        raise ValueError(f"évaluateur IR-REC appelé pour {episode.get('id')}")
    if not graines:
        raise ValueError("aucune graine")
    if moteur is None:
        import france2027_moteur as moteur
    refs = References.charger(racine)
    fournisseur = fournisseur or fournisseur_pipeline()
    params = (racine / "data" / "jeu" / "params.json").read_bytes()
    territoires_json = (racine / "data" / "jeu" / "territoires.json").read_bytes()
    menages_versionne = (racine / "data" / "jeu" / "menages.json").read_bytes()

    tirages = []
    extras_tirages = []
    reproduite = None
    for g in graines:
        octets, exoneres, extras = _deballer(fournisseur(g))
        if g == GRAINE_VERSIONNEE:
            reproduite = octets == menages_versionne
        tirages.append(_jouer(moteur, octets, exoneres, g, params, territoires_json, refs, extras.get("postes")))
        extras_tirages.append(extras)
    # Population versionnée (ADR 0002-D2) : rapportée à côté, qu'elle fasse partie de l'ensemble ou non.
    if GRAINE_VERSIONNEE in graines:
        versionnee = tirages[graines.index(GRAINE_VERSIONNEE)]
    else:
        versionnee = _jouer(moteur, menages_versionne, None, GRAINE_VERSIONNEE, params, territoires_json, refs)

    cible = episode["cible"]
    if cible.get("unite") != "Md€":
        raise ValueError(f"unité de cible inattendue : {cible.get('unite')}")
    valeurs = [t["impot_total_euros"] / MILLIARD for t in tirages]
    resume = juger(valeurs, cible["basse"], cible["haute"])
    ecart_somme = max(abs(t["impot_total_euros"] - t["impot_somme_foyers_euros"]) for t in tirages)

    temoins = []
    for t in episode.get("temoins") or []:
        k = tranche_du_temoin(t["id"], refs)
        vals = [x["temoins"][k] for x in tirages]
        res = juger(vals, t["cible"]["basse"], t["cible"]["haute"])
        temoins.append(
            {
                "id": t["id"],
                "tranche_marginale": k,
                "taux_marginal": refs.taux_par_tranche[k],
                "publie": refs.temoins_publies[k],
                "unite": t["cible"].get("unite", "foyers"),
                "resume": res.vers_dict(),
                "statut": "dans la fourchette" if res.verdict == "réussi" else "hors fourchette",
                "graine_versionnee": versionnee["temoins"][k],
                "impot_mediane_euros": quantiles([x["temoins_impot_euros"][k] for x in tirages])[0],
            }
        )

    territoires = []
    for tid, c in refs.cible_territoires.items():
        vals = [x["territoires"][tid] for x in tirages]
        res = _resume(vals, publie=c, graine_versionnee=versionnee["territoires"][tid])
        res["ecart_mediane"] = res["mediane"] / c - 1 if c else float("nan")
        territoires.append({"id": tid, **res})

    dixiemes = []
    for i, d in enumerate(refs.dixiemes):
        ligne = {
            "dixieme": d.dixieme,
            "borne_inferieure_euros": d.borne_inferieure_euros,
            "borne_superieure_euros": d.borne_superieure_euros,
            "parts_publie": d.parts_publie,
            "impot_par_part_publie_euros": d.impot_par_part_publie_euros,
        }
        for cle in (
            "effectif_part",
            "parts",
            "impot_par_part_euros",
            "rfr_par_part_euros",
            "complement_par_part_euros",
            "impot_total_euros",
        ):
            vals = [x["dixiemes"][i][cle] for x in tirages]
            ligne[cle] = _resume(vals) if np.all(np.isfinite(vals)) else None
        dixiemes.append(ligne)

    publies_hors_impot = {
        "foyers": (refs.foyers_residents, "IRCOM 2025, foyers résidents (marge 1, calée)"),
        "rfr_euros": (refs.rfr_residents, "IRCOM 2025, RFR des résidents (marge 2, calée)"),
        "salaires_ircom_euros": (
            refs.salaires_residents,
            "IRCOM 2025, salaires des résidents (marge 4, calée sur salaires imposables + S1, S2, S4, S5)",
        ),
        "salaires_euros": (None, "salaires imposables passés à FIS-001 (annexe FIS-001-rfr, § 7, règle 2)"),
        "pensions_euros": (refs.pensions_residents, "IRCOM 2025, pensions des résidents (marge 5, calée)"),
        "complement_rfr_euros": (
            refs.complement_rfr_residents,
            "déclaration n° 2042, groupes S1 à E1 de l'annexe FIS-001-rfr × coefficients, part des non-résidents "
            "retirée (structure a priori contrôlée, non calée)",
        ),
        "revenu_imposable_euros": (None, "aucun total publié dans les copies hors ligne"),
        "autres_revenus_nets_euros": (None, "résidu de construction, sans total publié"),
        "parts_moyennes": (None, "PAR_003 national : 1,63 (non-résidents compris), hors copies hors ligne"),
    }
    hors_impot = []
    for cle, (publie, source) in publies_hors_impot.items():
        vals = [x["hors_impot"][cle] for x in tirages]
        res = _resume_ou_rien(vals, graine_versionnee=versionnee["hors_impot"][cle])
        if res is None:
            continue  # grandeur indisponible (salaires exonérés non fournis par la construction)
        hors_impot.append(
            {
                "grandeur": cle,
                "publie": publie,
                "source": source,
                **res,
                "ecart_mediane": (res["mediane"] / publie - 1) if publie else None,
            }
        )

    return {
        "id": ID,
        "titre": episode.get("titre"),
        "usage": episode.get("usage"),
        "jalon": episode.get("jalon"),
        "grandeur": episode.get("grandeur"),
        "unite": cible["unite"],
        "bloquant": True,
        "qualification": QUALIFICATION,
        "cible": {"basse": cible["basse"], "haute": cible["haute"], "centrale": refs.cible_totale / MILLIARD},
        "graines": list(graines),
        "valeurs": valeurs,
        "resume": resume.vers_dict(),
        "verdict": resume.verdict,
        "graine_versionnee": {
            "graine": GRAINE_VERSIONNEE,
            "fichier": "data/jeu/menages.json",
            "reproduite_par_le_pipeline": reproduite,
            "valeur": versionnee["impot_total_euros"] / MILLIARD,
        },
        "controle_somme_foyers_euros": ecart_somme,
        "temoins": temoins,
        "territoires": territoires,
        "dixiemes": dixiemes,
        "hors_impot": hors_impot,
        "foyers_droits_simples_positifs": _resume([x["foyers_droits_simples_positifs"] for x in tirages]),
        "foyers_imposes_ircom_residents": refs.imposes_residents,
        "controles_corrections": controles_corrections(tirages, refs),
        "controle_sommet": controle_sommet(tirages, extras_tirages, graines, refs),
        # Série par tirage (diagnostic : covariation de l'impôt et des grandeurs hors impôt d'une graine à l'autre).
        "tirages": [
            {
                "graine": g,
                "impot_total_euros": x["impot_total_euros"],
                "revenu_imposable_euros": x["hors_impot"]["revenu_imposable_euros"],
                "complement_rfr_euros": x["hors_impot"]["complement_rfr_euros"],
                "parts_moyennes": x["hors_impot"]["parts_moyennes"],
                "foyers_droits_simples_positifs": x["foyers_droits_simples_positifs"],
                "temoins": {str(k): v for k, v in x["temoins"].items()},
                "effectifs_dixiemes": [d["effectif_part"] for d in x["dixiemes"]],
            }
            for g, x in zip(graines, tirages, strict=True)
        ],
    }
