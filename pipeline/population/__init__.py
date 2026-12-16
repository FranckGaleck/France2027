"""Population synthétique du jeu : data/jeu/menages.json (ADR 0003-D15, colonnes de foyers de FIS-001).

  uv run python -m pipeline population      construit la population versionnée (graine 1) et son rapport
  construire(graine)                        population pour une graine (ensemble de validation d'IR-REC)

Méthode : pipeline/population/README.md ; rapport de calage : pipeline/population/rapport_calage.md.
Entrées : copies hors ligne validation/donnees/ (ircom_regions, ircom_national, par003_parts_dixiemes),
validation/episodes/IR-REC.yaml (tolérances), data/jeu/params.json, data/jeu/territoires.json,
structure_a_priori.yaml : tout est versionné, la construction tourne sans cache ni réseau.
Sortie : un ménage = un foyer (ADR 0002-D5).
"""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import yaml

from . import calage, construction, controles, marges, segments
from .fiscal import SITUATIONS, ZONES, Legislation, erreurs_coherence, parts_en_quarts, revenus

ICI = Path(__file__).resolve().parent
STRUCTURE = ICI / "structure_a_priori.yaml"
RAPPORT = ICI / "rapport_calage.md"
RAPPORT_SEGMENTS = ICI / "rapport_segments.md"
FORMAT = "france2027.menages"
GRAINE_JEU = 1
TAILLE_MAX = 1_500_000
ITERATIONS_PARTAGE_MAX = 20  # calages successifs au plus (marges 7 et 8) ; 2 à 4 en pratique
METHODE = (
    "Population synthétique calée : pipeline/population/README.md (méthode), "
    "pipeline/population/rapport_calage.md (écarts aux marges d'IR-REC), docs/DATA_CONTRACTS.md (contrat)."
)

# Colonnes de foyers de FIS-001 (variables_entree), dans l'ordre de la fiche.
COLONNES_FIS001 = [
    {"nom": "situation_familiale", "type": "code", "valeurs": list(SITUATIONS)},
    {"nom": "nb_enfants_charge", "type": "entier"},
    {"nom": "parent_isole", "type": "booleen"},
    {"nom": "ancien_parent_isole", "type": "booleen"},
    {"nom": "nb_declarants_65_ans_ou_plus", "type": "entier"},
    {"nom": "salaires_declarant1_euros", "type": "euros_entiers"},
    {"nom": "salaires_declarant2_euros", "type": "euros_entiers"},
    {"nom": "pensions_declarant1_euros", "type": "euros_entiers"},
    {"nom": "pensions_declarant2_euros", "type": "euros_entiers"},
    {"nom": "autres_revenus_nets_euros", "type": "euros_entiers"},
    {"nom": "charges_deductibles_euros", "type": "euros_entiers"},
    {"nom": "complement_rfr_euros", "type": "euros_entiers"},
    {"nom": "zone_outre_mer", "type": "code", "valeurs": list(ZONES)},
]
# Colonne `segment` (J1-B0) : dérivée des colonnes ci-dessus par segments.yaml, sans tirage ni repondération ;
# elle n'est pas une entrée de FIS-001. Valeurs du code dans l'ordre de segments.yaml.
SEGMENTS = segments.charger()
COLONNE_SEGMENT = {"nom": "segment", "type": "code", "valeurs": SEGMENTS.ids}
COLONNES = COLONNES_FIS001 + [COLONNE_SEGMENT]


def _chemins_defaut():
    from ..core import paths

    return (
        paths.ROOT / "validation" / "donnees",
        paths.ROOT / "validation" / "episodes" / "IR-REC.yaml",
        paths.JEU / "params.json",
        paths.JEU / "territoires.json",
    )


@dataclass
class Entrees:
    marges: marges.Marges
    structure: dict
    legislation: Legislation
    territoires: list[dict]
    postes: list[controles.Poste]
    publies: dict[str, controles.Dixieme]
    salaires_imposables_national: float  # cases de salaires imposables de la déclaration n° 2042 (informatif)

    @classmethod
    def charger(cls, donnees=None, episode=None, params_json=None, territoires_json=None, structure=None) -> Entrees:
        dd, ep, pj, tj = _chemins_defaut()
        territoires = json.loads(Path(territoires_json or tj).read_text(encoding="utf-8"))["territoires"]
        struct = structure or yaml.safe_load(STRUCTURE.read_text(encoding="utf-8"))
        m = marges.charger(Path(donnees or dd), Path(episode or ep), territoires, struct)
        leg = Legislation.depuis_fichier(Path(params_json or pj))
        if m.tranches_quotient is not None and list(leg.seuils[1:]) != m.tranches_quotient.seuils:
            raise ValueError(
                f"seuils du barème de params.json {leg.seuils[1:]} différents de ceux de "
                f"{m.tranches_quotient.source} {m.tranches_quotient.seuils} : marges 7 et 8 (C-B10-b) inapplicables"
            )
        return cls(
            marges=m,
            structure=struct,
            legislation=leg,
            territoires=territoires,
            postes=controles.postes_complement(Path(donnees or dd), struct, m),
            publies=controles.dixiemes_publies(Path(donnees or dd)),
            salaires_imposables_national=controles.montant_groupe(Path(donnees or dd), "salaires_imposables"),
        )


@dataclass
class Resultat:
    document: dict
    rapport: dict
    duree_s: float
    # Salaires exonérés déclarés (S1, S2, S4, S5) par foyer, dans l'ordre du fichier : hors des colonnes de
    # FIS-001, nécessaires pour recalculer la marge 4 (salaires d'IRCOM) depuis le fichier.
    salaires_exoneres: list[int] | None = None
    # Montants (euros) de chaque poste du complément de RFR par foyer, dans l'ordre du fichier, postes dans
    # l'ordre de structure_a_priori.yaml (complement_rfr.postes) ; leur somme égale complement_rfr_euros.
    # Hors des colonnes de FIS-001, pour la validation (contrôle du sommet, IR-REC-sommet.md, § 5 et § 10).
    postes_complement: dict[str, list[int]] | None = None

    def octets(self) -> bytes:
        return octets(self.document)


def octets(document: dict) -> bytes:
    """Sérialisation stable : clés dans l'ordre de construction, une ligne par colonne."""
    lignes = ["{"]
    entete = {k: v for k, v in document.items() if k not in ("menages", "colonnes_foyers", "foyers")}
    for k, v in entete.items():
        lignes.append(f" {json.dumps(k)}:{json.dumps(v, ensure_ascii=False)},")
    for table in ("menages", "foyers"):
        if table == "foyers":
            cols = ",\n  ".join(
                json.dumps(c, ensure_ascii=False, separators=(",", ":")) for c in document["colonnes_foyers"]
            )
            lignes.append(f' "colonnes_foyers":[\n  {cols}\n ],')
        champs = ",\n".join(
            f"  {json.dumps(k)}:{json.dumps(v, ensure_ascii=False, separators=(',', ':'))}"
            for k, v in document[table].items()
        )
        lignes.append(f" {json.dumps(table)}:{{\n{champs}\n }}" + ("," if table == "menages" else ""))
    lignes.append("}")
    return ("\n".join(lignes) + "\n").encode("utf-8")


def construire(graine: int, entrees: Entrees | None = None) -> Resultat:
    """Tire et cale une population pour `graine` (entier ≥ 0). Déterministe."""
    debut = time.perf_counter()
    e = entrees or Entrees.charger()
    plan = e.structure["plan"]
    gen = np.random.Generator(np.random.PCG64(int(graine)))
    strates = construction.plan_de_sondage(e.marges, plan)
    tir = construction.tirer(gen, e.marges, strates, e.structure, e.legislation, e.postes)
    # Complément réparti avec les poids de sondage, calage, puis taux des postes résolus avec les poids calés.
    # Le partage du complément ne change aucune colonne des marges 1 à 6 (salaires d'IRCOM, pensions, parts, RFR
    # égal à sa cible) : sans les marges 7 et 8, un seul calage.
    construction.repartir(tir, tir.d, e.postes, e.structure, e.legislation)
    contr, fusions = construction.contraintes(e.marges, tir, e.marges.tolerances, int(plan["seuil_fusion"]))
    tq = e.marges.tranches_quotient
    k_cale = None if tq is None else construction.tranches_quotient(tir.r_imposable, tir.quarts, tq.seuils)
    essais: list[dict] = []
    res = _caler(tir.d, contr, plan, graine, essais)
    w = np.maximum(np.round(res.poids, 2), 0.01)
    taux = construction.repartir(tir, w, e.postes, e.structure, e.legislation)
    # Marges 7 et 8 (C-B10-b) : la tranche de quotient dépend de R = RFR − complément, donc du partage du
    # complément, résolu avec les poids calés. Si ce partage fait changer un foyer de tranche, on recale (toujours
    # depuis les poids de sondage) sur les tranches recalculées, jusqu'à ce que le partage ne déplace plus aucun
    # foyer (point fixe : toutes les marges tenues exactement) ou qu'il redonne un classement déjà vu (cycle, en
    # pratique un foyer au bord d'un seuil : les marges 7 et 8 sont alors tenues à son poids près). Sans aléa. Les
    # écarts sont ensuite recalculés sur le classement final et doivent tenir les tolérances du pré-enregistrement.
    # Sans les marges 7 et 8, une seule itération (aucune colonne de calage ne dépend du partage).
    if tq is not None:
        vus = [k_cale]
        for _ in range(ITERATIONS_PARTAGE_MAX):
            k = construction.tranches_quotient(tir.r_imposable, tir.quarts, tq.seuils)
            essais[-1]["foyers_changes_de_tranche"] = int(np.count_nonzero(k != k_cale))
            if np.array_equal(k, k_cale):
                break
            if any(np.array_equal(k, v) for v in vus):
                essais[-1]["cycle"] = True
                break
            vus.append(k)
            contr, fusions = construction.contraintes(e.marges, tir, e.marges.tolerances, int(plan["seuil_fusion"]))
            k_cale = k
            res = _caler(tir.d, contr, plan, graine, essais)
            w = np.maximum(np.round(res.poids, 2), 0.01)
            taux = construction.repartir(tir, w, e.postes, e.structure, e.legislation)
        else:
            raise RuntimeError(f"graine {graine} : partage du complément et marges 7 et 8 sans point fixe : {essais}")
        contr, fusions = construction.contraintes(e.marges, tir, e.marges.tolerances, int(plan["seuil_fusion"]))
        hors = [(c.libelle, r_) for c, _v, r_ in construction.ecarts(contr, w) if abs(r_) > c.tolerance]
        if hors:
            raise RuntimeError(f"graine {graine} : marges hors tolérance après le partage du complément : {hors}")
    if not np.array_equal(tir.rfr, tir.rfr_cible):
        raise RuntimeError(f"graine {graine} : RFR recalculé différent de sa cible après le partage du complément")
    for k, v in taux.items():
        tir.resolus["niveau_capitaux" if k == "capitaux_et_plus_values" else f"taux_{k}"] = v

    # Ordre de sortie : territoire, puis RFR, puis rang de tirage.
    n = len(w)
    ordre = np.lexsort((np.arange(n), tir.rfr, tir.territoire))
    ids = [int(i) for i in range(1, n + 1)]
    terr_ids = [e.marges.territoires[int(t)] for t in tir.territoire[ordre]]

    def col(v):
        return [int(a) for a in np.asarray(v)[ordre]]

    document = {
        "format": FORMAT,
        "version_format": 1,
        "millesime": int(e.structure["millesime"]),
        "graine_population": int(graine),
        "methode": METHODE,
        "menages": {"id": ids, "territoire": terr_ids, "poids": [float(a) for a in w[ordre]]},
        "colonnes_foyers": COLONNES,
        "foyers": {
            "id": ids,
            "menage": list(range(n)),
            "situation_familiale": [SITUATIONS[int(a)] for a in tir.sit[ordre]],
            "nb_enfants_charge": col(tir.enfants),
            "parent_isole": [bool(a) for a in tir.t[ordre]],
            "ancien_parent_isole": [bool(a) for a in tir.l[ordre]],
            "nb_declarants_65_ans_ou_plus": col(tir.nb65),
            "salaires_declarant1_euros": col(tir.s1),
            "salaires_declarant2_euros": col(tir.s2),
            "pensions_declarant1_euros": col(tir.p1),
            "pensions_declarant2_euros": col(tir.p2),
            "autres_revenus_nets_euros": col(tir.x),
            "charges_deductibles_euros": col(tir.c),
            "complement_rfr_euros": col(tir.complement),
            "zone_outre_mer": [ZONES[int(a)] for a in tir.zone[ordre]],
        },
    }
    # Segment (J1-B0) : calculé depuis les colonnes du document, comme le ferait un lecteur du fichier ; ne
    # touche ni aux poids ni aux autres colonnes.
    seg, dix = segments.depuis_document(document, e.territoires, e.legislation, e.marges.bornes_parts, SEGMENTS)
    document["foyers"]["segment"] = seg
    rapport = _rapport(e, tir, contr, fusions, res, w, essais, strates)
    rapport["segments"] = segments.mesurer(SEGMENTS, seg, dix, document["menages"]["poids"])
    postes = {p.nom: col(tir.postes[p.nom]) for p in e.postes}
    # Contrôle du sommet (validation/preenregistrement/IR-REC-sommet.md, § 5) : mesuré, jamais réglé.
    rapport["sommet"] = controles.part_sommet(
        w[ordre],
        tir.rfr[ordre],
        tir.quarts[ordre],
        np.array(ids),
        {k: np.array(v, dtype=np.int64) for k, v in postes.items()},
        {p.nom: p.alpha for p in e.postes},
    )
    return Resultat(document, rapport, time.perf_counter() - debut, col(tir.salaires_exoneres), postes)


# ------------------------------------------------------------------------- ensemble de graines


GRAINES_ENSEMBLE = range(1, 31)  # ensemble de validation d'IR-REC (IR-REC-sommet.md, § 5, point 1)


def _sommet_preenregistre() -> dict:
    """Bloc `preenregistrement` de validation/donnees/ir_rec_sommet.json (fourchette de S, borne basse)."""
    from ..core import paths

    doc = json.loads((paths.ROOT / "validation" / "donnees" / "ir_rec_sommet.json").read_text(encoding="utf-8"))
    return doc["preenregistrement"]


def ensemble(graines=GRAINES_ENSEMBLE, entrees: Entrees | None = None) -> dict:
    """Contrôles hors impôt, marges et contrôle du sommet sur un ensemble de graines, avec le verdict de
    validation/verdict.py (médiane dans la fourchette, intervalle [q10 ; q90] qui la recoupe, bornes incluses).

    Aucune grandeur d'impôt n'est lue ni calculée. La fourchette de S est celle du pré-enregistrement ; sa
    borne basse vaut facteur × min(1, ᾱ / alpha_reference), ᾱ étant la médiane des ᾱ des graines (§ 4).
    """
    from validation.verdict import juger

    e = entrees or Entrees.charger()
    ctl: dict[tuple[str, str], list] = {}
    marges_max: dict[int, list[float]] = {}
    s, ab, g1 = [], [], []
    segs: dict[str, list[segments.Mesure]] = {i: [] for i in SEGMENTS.ids}
    for g in graines:
        r = construire(int(g), e)
        for k, m_ in r.rapport["segments"].items():
            segs[k].append(m_)
        for c in r.rapport["controles"]:
            ctl.setdefault((c.code, c.libelle), []).append(c)
        for k, m in r.rapport["par_marge"].items():
            marges_max.setdefault(k, []).append(abs(m["max"]))
        som = r.rapport["sommet"]
        s.append(som.s)
        ab.append(som.alpha_moyen)
        g1.append(som.foyers)
    lignes = []
    for (code, libelle), cs in ctl.items():
        v = [c.modele for c in cs]
        lignes.append(
            {
                "code": code,
                "libelle": libelle,
                "releve": cs[0].releve,
                "unite": cs[0].unite,
                "tolerance": cs[0].tolerance,
                "graines_dans_tolerance": sum(c.dans_tolerance for c in cs),
                "resume": juger(v, cs[0].basse, cs[0].haute),
            }
        )
    tol = e.marges.tolerances
    marges_res = {k: juger(v, 0.0, tol[k]) for k, v in sorted(marges_max.items())}
    pre = _sommet_preenregistre()
    bb = pre["borne_basse_mesure"]
    alpha_med = float(np.median(ab))
    basse = float(bb["facteur"]) * min(1.0, alpha_med / float(bb["alpha_reference"]))
    haute = float(pre["fourchette_s"]["haute"])
    return {
        "graines": [int(g) for g in graines],
        "controles": lignes,
        "marges": marges_res,
        "segments": segs,
        "sommet": {
            "valeurs": s,
            "alpha": ab,
            "alpha_median": alpha_med,
            "foyers_g1": g1,
            "basse": basse,
            "basse_arrondie": float(bb["structure_actuelle"]["borne_basse"]),
            "haute": haute,
            "resume": juger(s, basse, haute),
            "resume_sans_mesure": juger(s, float(pre["fourchette_s"]["basse"]), haute),
        },
    }


def _caler(d, contr, plan, graine, essais):
    x = np.stack([c.colonne for c in contr], axis=1)
    cibles = np.array([c.cible for c in contr])
    res = None
    for lo, hi in plan["bornes_calage"]:
        res = calage.caler(d, x, cibles, bornes=(float(lo), float(hi)), iterations_max=40)
        essais.append({"bornes": [lo, hi], "converge": res.converge, "iterations": res.iterations})
        if res.converge:
            return res
    res = calage.caler(d, x, cibles, bornes=None)
    essais.append({"bornes": None, "converge": res.converge, "iterations": res.iterations})
    if not res.converge:
        raise RuntimeError(f"calage non convergent pour la graine {graine} : {essais}")
    return res


def _rapport(e, tir, contr, fusions, res, w, essais, strates) -> dict:
    ec = construction.ecarts(contr, w)
    par_marge = {}
    for c, _v, r in ec:
        m = par_marge.setdefault(c.marge, {"max": 0.0, "pire": None, "tolerance": c.tolerance, "n": 0})
        m["n"] += 1
        if abs(r) >= abs(m["max"]):
            m["max"], m["pire"] = r, c.libelle
    g = w / tir.d
    sw = float(w.sum())
    rel = e.structure["releves"]
    n_decl = float(sum(rel["situation"].values()))
    sit = tir.sit
    structure_obtenue = {
        "couples": (float(w[sit == 1].sum()) / sw, (rel["situation"]["marie"] + rel["situation"]["pacse"]) / n_decl),
        "veufs": (float(w[sit == 3].sum()) / sw, rel["situation"]["veuf"] / n_decl),
        "divorcés": (float(w[sit == 2].sum()) / sw, rel["situation"]["divorce"] / n_decl),
        "case T": (float(w[tir.t].sum()) / sw, rel["parent_isole_case_t"] / n_decl),
        "case L": (float(w[tir.l].sum()) / sw, rel["ancien_parent_isole_case_l"] / n_decl),
        "enfants à charge par foyer": (
            float(w @ tir.enfants) / sw,
            (rel["enfants_mineurs_case_f"]["personnes"] + rel["enfants_majeurs_rattaches_case_j"]["personnes"])
            / n_decl,
        ),
        "parts moyennes (tous foyers)": (float(w @ tir.quarts) / 4.0 / sw, 1.63),
        "déclarant 2 salarié": (float(w[tir.s2 > 0].sum()) / sw, rel["salaires_declarant2_case_1bj"] / n_decl),
        "déclarant 2 pensionné": (float(w[tir.p2 > 0].sum()) / sw, rel["pensions_declarant2_case_1bs"] / n_decl),
    }
    ctl = controles.mesurer(
        w, tir.rfr, tir.quarts, tir.complement, tir.salaires_ircom, tir.territoire, e.marges, e.postes, e.publies
    )
    postes = [(p.nom, "+".join(p.groupes), p.rfr_residents / 1e9, float(w @ tir.postes[p.nom]) / 1e9) for p in e.postes]
    return {
        "ecarts": ec,
        "par_marge": par_marge,
        "fusions": fusions,
        "essais": essais,
        "poids": {
            "min": float(w.min()),
            "max": float(w.max()),
            "moyenne": float(w.mean()),
            "cv": float(w.std() / w.mean()),
            "n_effectif": float(sw**2 / float(w @ w)),
            "g_min": float(g.min()),
            "g_max": float(g.max()),
            "total": sw,
        },
        "strates": len(strates),
        "foyers": len(w),
        "hauts_revenus": int(np.count_nonzero(tir.rfr > 100_000)),
        "resolus": tir.resolus,
        "structure": structure_obtenue,
        "ecart_rfr_cible_max": int(np.max(np.abs(tir.rfr - tir.rfr_cible))),
        "marches": tir.ajustements_marches,
        "controles": ctl,
        "informations": controles.informations(w, tir.rfr, tir.quarts, tir.complement, e.publies),
        "postes": postes,
        "salaires": {
            "imposables": float(w @ (tir.s1 + tir.s2)) / 1e9,
            "imposables_releve": e.salaires_imposables_national * (1 - e.marges.part_non_residents("salaires")) / 1e9,
            "exoneres": float(w @ tir.salaires_exoneres) / 1e9,
            "exoneres_releve": sum(p.declare_residents for p in e.postes if p.dans_salaires_ircom) / 1e9,
            "ircom": sum(t.salaires for t in e.marges.totaux) / 1e9,
        },
        "part_non_residents": {k: e.marges.part_non_residents(k) for k in ("nb_foyers", "rfr", "salaires", "pensions")},
    }


# ------------------------------------------------------------------------------------- rapport écrit


NOMS_MARGES = {
    1: "foyers_territoire_tranche_rfr",
    2: "rfr_territoire_tranche_rfr",
    3: "hauts_revenus_national",
    4: "salaires_territoire",
    5: "pensions_territoire",
    6: "parts_par_dixieme_rfr_par_part",
    7: "foyers_tranche_quotient (C-B10-b, tranches 0, 11 et 30 %)",
    8: "foyers_tranche_quotient (C-B10-b, tranches 41 et 45 %)",
}


def _nb(x: float, ch: int = 0) -> str:
    """Nombre à la française : espace fine insécable des milliers, virgule décimale."""
    return f"{x:,.{ch}f}".replace(",", "\u202f").replace(".", ",")


def _pct(x: float, ch: int = 4) -> str:
    return f"{_nb(100 * x, ch)} %"


def rapport_markdown(r: Resultat, sha256: str, ens: dict | None = None) -> str:
    rp = r.rapport
    p = rp["poids"]
    l_ = [
        "# Rapport de calage de la population synthétique (graine "
        f"{r.document['graine_population']}, millésime {r.document['millesime']})",
        "",
        "Produit par `uv run python -m pipeline population` (data-scientist, J0-T9, corrections C2 à C4, passe",
        "J1-T0.3 de la reprise d'IR-REC) ; ne pas éditer à la main.",
        f"Fichier : `data/jeu/menages.json`, sha256 `{sha256}`.",
        "Méthode : `pipeline/population/README.md`. Marges : `validation/episodes/IR-REC.yaml` (gelé), appliquées",
        "telles quelles ; l'impôt n'entre dans aucune marge (ADR 0002-D3). Les témoins par taux marginal ne",
        "peuvent être comparés qu'avec FIS-001 (T12) : aucun ajustement n'en est tiré.",
        "",
        "## Écarts par marge",
        "",
        "Écart relatif maximal des poids calés (arrondis au centième) aux cibles ; marge 6 : écart relatif des parts",
        "moyennes du dixième à la valeur publiée.",
        "",
        "| Marge | Contraintes | Écart maximal | Tolérance | Contrainte la plus éloignée |",
        "| --- | --- | --- | --- | --- |",
    ]
    for k in sorted(rp["par_marge"]):
        m = rp["par_marge"][k]
        l_.append(
            f"| {k}. `{NOMS_MARGES[k]}` | {m['n']} | {_pct(m['max'], 6)} | {_pct(m['tolerance'], 0)} | {m['pire']} |"
        )
    if ens is not None:
        l_ += _ensemble_markdown(ens, rp)
    l_ += _controles_markdown(rp)
    l_ += ["", "## Fusions de cellules (règle gelée : moins de 10 foyers synthétiques)", ""]
    if rp["fusions"]:
        for f in rp["fusions"]:
            tranches = ", ".join(map(str, f.tranches))
            l_.append(f"- {f.territoire} : tranches {tranches} fusionnées ({f.effectif} foyers synthétiques).")
    else:
        l_.append("Aucune : chaque cellule territoire × tranche compte au moins 10 foyers synthétiques.")
    l_ += [
        "",
        "## Poids",
        "",
        "| Indicateur | Valeur |",
        "| --- | --- |",
        f"| Foyers synthétiques (un par ménage) | {rp['foyers']} "
        f"(dont {rp['hauts_revenus']} au-delà de 100 000 € de RFR) |",
        f"| Foyers représentés (somme des poids) | {_nb(p['total'])} |",
        f"| Poids minimal | {_nb(p['min'], 2)} |",
        f"| Poids maximal | {_nb(p['max'], 2)} |",
        f"| Poids moyen | {_nb(p['moyenne'], 1)} |",
        f"| Coefficient de variation des poids | {_nb(p['cv'], 3)} |",
        f"| Effectif équivalent de Kish (Σw)² / Σw² | {_nb(p['n_effectif'])} |",
        f"| Rapport poids calé / poids de sondage : min, max | {_nb(p['g_min'], 3)} ; {_nb(p['g_max'], 3)} |",
        f"| Strates du plan de sondage | {rp['strates']} |",
        f"| Écart maximal du RFR recalculé à sa cible de tirage | {_nb(rp['ecart_rfr_cible_max'])} € |",
        "| Foyers dont le poste des capitaux absorbe une marche de l'abattement d'âge (retrait ; ajout) | "
        f"{rp['marches'][0]} ; {rp['marches'][1]} |",
        "",
        "Calage logit borné, essais successifs : "
        + " ; ".join(
            f"bornes {e['bornes']} : {'convergé' if e['converge'] else 'non convergé'} en {e['iterations']} itérations"
            for e in rp["essais"]
        )
        + ".",
        "",
        "## Structure a priori après calage (informatif, hors marges)",
        "",
        "Parts pondérées de la population calée, comparées aux relevés de la déclaration n° 2042 (revenus 2024,",
        "champ national, non-résidents compris) qui ont servi de structure a priori. Aucun calage sur ces grandeurs.",
        "",
        "| Grandeur | Population calée | Relevé 2042 |",
        "| --- | --- | --- |",
    ]
    for nom, (obtenu, releve) in rp["structure"].items():
        if "Md€" in nom or "par foyer" in nom or "parts" in nom:
            l_.append(f"| {nom} | {_nb(obtenu, 3)} | {_nb(releve, 3)} |")
        else:
            l_.append(f"| {nom} | {_pct(obtenu, 1)} | {_pct(releve, 1)} |")
    l_ += [
        "",
        "La ligne « parts moyennes » compare à la moyenne nationale publiée (1,63, tableau PAR_003, onglet a2024,",
        "non-résidents compris), qui n'est pas une marge.",
        "",
        "## Détail des marges 3 à 6",
        "",
        "| Marge | Contrainte | Cible | Obtenu | Écart |",
        "| --- | --- | --- | --- | --- |",
    ]
    for c, v, r_ in rp["ecarts"]:
        if c.marge >= 3:
            cible = c.reference if c.marge == 6 else c.cible
            l_.append(f"| {c.marge} | {c.libelle} | {_nb(cible, 2)} | {_nb(v, 2)} | {_pct(r_, 6)} |")
    l_ += [
        "",
        "Niveaux résolus de la structure a priori (voir structure_a_priori.yaml) : "
        + " ; ".join(f"{k} = {_nb(v, 4)}" for k, v in rp["resolus"].items() if v is not None)
        + ".",
        "",
    ]
    return "\n".join(l_)


def _intervalle(res, ch: int, k: float = 1.0) -> str:
    return f"{_nb(k * res.q10, ch)} ; {_nb(k * res.q90, ch)}"


def _ensemble_markdown(ens: dict, rp: dict) -> list[str]:
    g = ens["graines"]
    n = len(g)
    so = ens["sommet"]
    rs = so["resume"]
    s1 = rp["sommet"]
    l_ = [
        "",
        f"## Ensemble des graines {g[0]} à {g[-1]} : contrôle du sommet, contrôles hors impôt et marges",
        "",
        f"Chaque grandeur est mesurée sur les {n} populations des graines {g[0]} à {g[-1]} (même plan de sondage,",
        "même construction). Verdict : règle de `docs/spec/60-validation.md` appliquée par `validation/verdict.py`",
        "(médiane dans la fourchette et intervalle à 80 %, [q10 ; q90], qui la recoupe ; bornes incluses).",
        "**Aucune grandeur d'impôt, aucun témoin et aucune sortie d'impôt de FIS-001 n'est lu ni calculé** : RFR",
        "et parts sont ceux de la construction (`fiscal.py`, équations 1 à 7 de FIS-001, sans liquidation).",
        "",
        "### Contrôle du sommet pré-enregistré (S)",
        "",
        "S = part des cases 2DC, 2TR, 3VG et 3UA dans le RFR du groupe G1 (0,1 % des parts classées par RFR par",
        "part), mesurée selon le § 5 de `validation/preenregistrement/IR-REC-sommet.md` : numérateur",
        "Σ f w Σ_p α_p m_p, montants par poste du complément (`Resultat.postes_complement`), α_p calculé depuis",
        "`decl2042_cases.json`. Fourchette du § 4 (bloc `preenregistrement` de",
        "`validation/donnees/ir_rec_sommet.json`) : borne basse 0,55 × min(1, ᾱ / 0,96), borne haute 0,73. La mesure",
        "officielle est celle d'econometre (T0.4, `validation/ir_rec.py`) ; celle-ci sert au rapport de la passe.",
        "**S n'a servi à régler aucun paramètre de la population** (§ 11.1 : le sommet tient avec la structure du",
        "J0, il n'a pas été modifié).",
        "",
        "| Grandeur | Graine 1 | Médiane | Intervalle à 80 % | Minimum ; maximum | Fourchette | Verdict |",
        "| --- | --- | --- | --- | --- | --- | --- |",
        f"| S (%) | {_nb(100 * s1.s, 2)} | {_nb(100 * rs.mediane, 2)} | {_intervalle(rs, 2, 100)} | "
        f"{_nb(100 * rs.minimum, 2)} ; {_nb(100 * rs.maximum, 2)} | "
        f"{_nb(100 * rs.basse, 2)} à {_nb(100 * rs.haute, 0)} | "
        f"**{'tenu' if rs.verdict == 'réussi' else 'non tenu'}** |",
        f"| S, fourchette sans facteur de mesure (%) | {_nb(100 * s1.s, 2)} | {_nb(100 * rs.mediane, 2)} | "
        f"{_intervalle(rs, 2, 100)} | {_nb(100 * rs.minimum, 2)} ; {_nb(100 * rs.maximum, 2)} | "
        f"{_nb(100 * so['resume_sans_mesure'].basse, 0)} à {_nb(100 * rs.haute, 0)} | "
        f"{'tenu' if so['resume_sans_mesure'].verdict == 'réussi' else 'non tenu'} (informatif) |",
        f"| ᾱ | {_nb(s1.alpha_moyen, 6)} | {_nb(so['alpha_median'], 6)} | — | — | — | — |",
        f"| Foyers synthétiques dans G1 | {s1.foyers} | {_nb(float(np.median(so['foyers_g1'])), 1)} | — | "
        f"{min(so['foyers_g1'])} ; {max(so['foyers_g1'])} | — | — |",
        "",
        f"Borne basse : 0,55 × {_nb(so['alpha_median'], 6)} / 0,96 = {_nb(100 * so['basse'], 2)} %, arrondie à "
        f"{_nb(100 * so['basse_arrondie'], 0)} % dans le pré-enregistrement ; le verdict est le même avec l'une ou",
        "l'autre. Le poste `capitaux_et_plus_values` porte les quatre cases et d'autres éléments (α < 1) : la mesure",
        "lui attribue la proportion nationale α, ce qui sous-estime S d'un facteur compris entre 0,91 et 1 (§ 4).",
        "",
        "### Contrôles hors impôt (C2 à C4)",
        "",
        "| Code | Contrôle | Relevé | Tolérance | Médiane | Intervalle à 80 % | Graines dans la tolérance | Verdict |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for c in ens["controles"]:
        ch = 3 if c["unite"] in ("Md€", "k€") else 4 if c["libelle"].startswith("salaires imposables") else 2
        res = c["resume"]
        rel = "0 (écart)" if c["libelle"].startswith("salaires imposables") else f"{_nb(c['releve'], ch)} {c['unite']}"
        l_.append(
            f"| {c['code']} | {c['libelle']} | {rel} | {c['tolerance']} | {_nb(res.mediane, ch)} {c['unite']} | "
            f"{_intervalle(res, ch)} | {c['graines_dans_tolerance']}/{n} | "
            f"{'réussi' if res.verdict == 'réussi' else '**échec**'} |"
        )
    l_ += [
        "",
        "### Marges de calage (IR-REC.yaml, gelé)",
        "",
        "Écart relatif maximal de chaque marge, en valeur absolue, graine par graine.",
        "",
        "| Marge | Médiane | Intervalle à 80 % | Maximum | Tolérance | Verdict |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for k, res in ens["marges"].items():
        l_.append(
            f"| {k}. `{NOMS_MARGES[k]}` | {_pct(res.mediane, 4)} | {_pct(res.q10, 4)} ; {_pct(res.q90, 4)} | "
            f"{_pct(res.maximum, 4)} | {_pct(res.haute, 0)} | {'réussi' if res.verdict == 'réussi' else '**échec**'} |"
        )
    return l_


def _controles_markdown(rp: dict) -> list[str]:
    nr = rp["part_non_residents"]
    sal = rp["salaires"]
    l_ = [
        "",
        "## Contrôles hors impôt de la graine 1 (corrections C2 à C4 du diagnostic d'IR-REC)",
        "",
        "Structure a priori contrôlée, **pas des marges de calage** (ADR 0002, décisions 13 et 14). Relevés :",
        "`validation/donnees/decl2042_cases.json` (complément de RFR, coefficients de l'annexe",
        "`docs/mecanismes/annexes/FIS-001-rfr.md`) et `validation/donnees/par003_rfr_dixiemes.json` (PAR_003",
        "national, non-résidents compris). RFR moyen par part : Σ poids × RFR / Σ poids × parts, sur les dixièmes",
        "du modèle à effectif pondéré égal ; effectifs et parts du sommet : bornes publiées. Ni l'impôt ni les",
        "témoins n'ont été calculés pour construire ou régler la population.",
        "",
        "| Code | Contrôle | Relevé | Modèle | Tolérance | Dans la tolérance |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for c in rp["controles"]:
        ch = 3 if c.unite in ("Md€", "k€") else 2
        rel = "0 (écart)" if c.libelle.startswith("salaires imposables") else f"{_nb(c.releve, ch)} {c.unite}"
        l_.append(
            f"| {c.code} | {c.libelle} | {rel} | {_nb(c.modele, ch)} {c.unite} | {c.tolerance} | "
            f"{'oui' if c.dans_tolerance else '**non**'} |"
        )
    l_ += [
        "",
        f"Part des non-résidents retirée des relevés nationaux (zone ET d'IRCOM) : {_pct(nr['salaires'], 2)} pour",
        f"les postes de salaires, {_pct(nr['pensions'], 2)} pour les pensions, {_pct(nr['rfr'], 2)} (part du RFR)",
        f"pour les autres postes ; {_pct(nr['nb_foyers'], 2)} pour les nombres de déclarations.",
        "",
        "### Complément de RFR par poste (résidents, Md€)",
        "",
        "| Poste | Groupes de l'annexe | Relevé | Population calée |",
        "| --- | --- | --- | --- |",
    ]
    for nom, groupes, releve, modele in rp["postes"]:
        l_.append(f"| {nom} | {groupes} | {_nb(releve, 3)} | {_nb(modele, 3)} |")
    l_ += [
        "",
        "Salaires (Md€, résidents) : imposables passés à FIS-001 "
        f"{_nb(sal['imposables'], 3)} (cases de salaires imposables de la déclaration n° 2042 : "
        f"{_nb(sal['imposables_releve'], 3)}, informatif) ; S1, S2, S4, S5 déclarés {_nb(sal['exoneres'], 3)} "
        f"(relevé {_nb(sal['exoneres_releve'], 3)}) ; somme calée sur IRCOM (marge 4) {_nb(sal['ircom'], 3)}.",
        "",
        "### Grandeurs hors impôt sans tolérance (informatif)",
        "",
    ]
    for k, v in rp["informations"].items():
        l_.append(f"- {k} : {_nb(v, 2)}")
    return l_


# ----------------------------------------------------------------------------------- build et check


def build() -> Resultat:
    """Population du jeu (graine 1), seule versionnée (ADR 0002-D9), et son rapport de calage."""
    from ..core import paths
    from ..core.store import atomic_write_bytes, atomic_write_text

    e = Entrees.charger()
    r = construire(GRAINE_JEU, e)
    donnees = r.octets()
    ens = ensemble(GRAINES_ENSEMBLE, e)
    atomic_write_bytes(paths.JEU / "menages.json", donnees)
    atomic_write_text(RAPPORT, rapport_markdown(r, hashlib.sha256(donnees).hexdigest(), ens))
    atomic_write_text(
        RAPPORT_SEGMENTS,
        segments.rapport_markdown(
            SEGMENTS, r.rapport["segments"], ens["segments"], hashlib.sha256(donnees).hexdigest()
        ),
    )
    print(f"    menages.json : {len(donnees)} octets, sha256 {hashlib.sha256(donnees).hexdigest()}")
    for k in sorted(r.rapport["par_marge"]):
        m = r.rapport["par_marge"][k]
        print(f"    marge {k} : écart max {100 * m['max']:+.6f} % (tolérance {100 * m['tolerance']:.0f} %)")
    so = ens["sommet"]["resume"]
    print(
        f"    sommet S ({len(ens['graines'])} graines) : médiane {100 * so.mediane:.2f} %, "
        f"[{100 * so.q10:.2f} ; {100 * so.q90:.2f}], "
        f"fourchette [{100 * so.basse:.2f} ; {100 * so.haute:.0f}] : {so.verdict}"
    )
    return r


def _colonnes_numpy(doc: dict) -> dict:
    f = doc["foyers"]
    sit = np.array([SITUATIONS.index(s) for s in f["situation_familiale"]])
    zone = np.array([ZONES.index(z) for z in f["zone_outre_mer"]])
    c = {
        k: np.array(f[k], dtype=np.int64)
        for k in f
        if k.endswith("_euros") or k in ("nb_enfants_charge", "nb_declarants_65_ans_ou_plus")
    }
    c.update(sit=sit, zone=zone, t=np.array(f["parent_isole"], bool), l=np.array(f["ancien_parent_isole"], bool))
    return c


def verifier_document(doc: dict, territoires: list[dict], leg: Legislation | None = None) -> list[str]:
    """Contrat D15 et cohérence de FIS-001 ; liste d'erreurs (vide si conforme)."""
    err = []
    if doc.get("format") != FORMAT or doc.get("version_format") != 1:
        err.append("en-tête format / version_format")
    men, foy = doc["menages"], doc["foyers"]
    n = len(men["id"])
    if any(len(men[k]) != n for k in ("territoire", "poids")) or len(foy["id"]) != len(foy["menage"]):
        err.append("tables de longueurs différentes")
    if men["id"] != sorted(set(men["id"])) or foy["id"] != sorted(set(foy["id"])):
        err.append("identifiants non strictement croissants")
    if foy["menage"] != sorted(foy["menage"]) or set(foy["menage"]) != set(range(n)) or len(foy["menage"]) != n:
        err.append("foyers.menage : un foyer par ménage, non décroissant")
    if any(not (isinstance(p, float) and p > 0) for p in men["poids"]):
        err.append("poids non strictement positifs")
    ids_t = {t["id"]: t["outre_mer"] for t in territoires}
    if any(t not in ids_t for t in men["territoire"]):
        err.append("territoire inconnu")
    noms = [c["nom"] for c in doc["colonnes_foyers"]]
    if noms != [c["nom"] for c in COLONNES] or doc["colonnes_foyers"] != COLONNES:
        err.append("colonnes_foyers différentes du contrat (colonnes de FIS-001 puis segment)")
    for c in COLONNES:
        v = foy.get(c["nom"])
        if v is None or len(v) != len(foy["id"]) or any(a is None for a in v):
            err.append(f"colonne {c['nom']} absente, de mauvaise longueur ou avec null")
            continue
        typ = c["type"]
        if typ in ("entier", "euros_entiers") and any(type(a) is not int for a in v):
            err.append(f"{c['nom']} : entiers attendus")
        if typ == "booleen" and any(type(a) is not bool for a in v):
            err.append(f"{c['nom']} : booléens attendus")
        if typ == "code" and any(a not in c["valeurs"] for a in v):
            err.append(f"{c['nom']} : code hors liste")
    if err:
        return err
    c = _colonnes_numpy(doc)
    outre_mer = np.array([ids_t[men["territoire"][m]] for m in foy["menage"]])
    err += erreurs_coherence(
        c["sit"],
        c["nb_enfants_charge"],
        c["t"],
        c["l"],
        c["nb_declarants_65_ans_ou_plus"],
        c["salaires_declarant2_euros"],
        c["pensions_declarant2_euros"],
        {k: c[k] for k in COLONNES_POSITIVES},
        c["zone"],
        outre_mer,
    )
    return err


COLONNES_POSITIVES = [
    "salaires_declarant1_euros",
    "salaires_declarant2_euros",
    "pensions_declarant1_euros",
    "pensions_declarant2_euros",
    "charges_deductibles_euros",
    "complement_rfr_euros",
]


def ecarts_document(doc: dict, e: Entrees, salaires_exoneres: list[int] | None = None) -> dict[int, float]:
    """Écart relatif maximal par marge, recalculé depuis le fichier (RFR et parts par fiscal.py).

    La marge 4 compare les salaires d'IRCOM aux salaires imposables du fichier plus les salaires exonérés
    S1, S2, S4, S5 (`salaires_exoneres`, dans l'ordre du fichier : `Resultat.salaires_exoneres`), qui ne sont
    pas une colonne de FIS-001 ; sans eux, la marge 4 n'est pas recalculée.
    """
    c = _colonnes_numpy(doc)
    leg = e.legislation
    r_imp, rfr = revenus(
        c["salaires_declarant1_euros"],
        c["salaires_declarant2_euros"],
        c["pensions_declarant1_euros"],
        c["pensions_declarant2_euros"],
        c["autres_revenus_nets_euros"],
        c["charges_deductibles_euros"],
        c["nb_declarants_65_ans_ou_plus"],
        c["complement_rfr_euros"],
        leg,
    )
    idx = {t: i for i, t in enumerate(e.marges.territoires)}
    terr = np.array([idx[doc["menages"]["territoire"][m]] for m in doc["foyers"]["menage"]])
    w = np.array([doc["menages"]["poids"][m] for m in doc["foyers"]["menage"]])
    tir = construction.Tirage(
        territoire=terr,
        strate_tranche=terr * 0,
        d=w,
        sit=c["sit"],
        enfants=c["nb_enfants_charge"],
        t=c["t"],
        l=c["l"],
        nb65=c["nb_declarants_65_ans_ou_plus"],
        s1=c["salaires_declarant1_euros"],
        s2=c["salaires_declarant2_euros"],
        p1=c["pensions_declarant1_euros"],
        p2=c["pensions_declarant2_euros"],
        x=c["autres_revenus_nets_euros"],
        c=c["charges_deductibles_euros"],
        complement=c["complement_rfr_euros"],
        zone=c["zone"],
        rfr_cible=rfr,
    )
    tir.rfr = rfr
    tir.r_imposable = r_imp
    tir.quarts = parts_en_quarts(c["sit"], c["nb_enfants_charge"], c["t"], c["l"], leg)
    if salaires_exoneres is not None:
        tir.salaires_ircom = (
            c["salaires_declarant1_euros"]
            + c["salaires_declarant2_euros"]
            + np.array(salaires_exoneres, dtype=np.int64)
        )
    contr, _ = construction.contraintes(e.marges, tir, e.marges.tolerances, int(e.structure["plan"]["seuil_fusion"]))
    res: dict[int, float] = {}
    for ct, _v, r in construction.ecarts(contr, w):
        if ct.marge == 4 and salaires_exoneres is None:
            continue
        res[ct.marge] = max(res.get(ct.marge, 0.0), abs(r))
    return res


def check(jeu_dir: Path) -> list[tuple[str, str]]:
    p = Path(jeu_dir) / "menages.json"
    if not p.exists():
        return [("ECHEC", "menages.json absent : lancer `uv run python -m pipeline population`")]
    sortie = []
    donnees = p.read_bytes()
    taille = len(donnees)
    sortie.append(("OK" if taille <= TAILLE_MAX else "ECHEC", f"menages.json : {taille} octets (plafond {TAILLE_MAX})"))
    doc = json.loads(donnees)
    territoires = json.loads((Path(jeu_dir) / "territoires.json").read_text(encoding="utf-8"))["territoires"]
    err = verifier_document(doc, territoires)
    sortie.append(
        ("ECHEC", "; ".join(err))
        if err
        else ("OK", f"{len(doc['foyers']['id'])} foyers conformes à D15, FIS-001 et segments.yaml")
    )
    if doc.get("graine_population") != GRAINE_JEU:
        sortie.append(("ECHEC", f"graine_population {doc.get('graine_population')} ≠ {GRAINE_JEU}"))
    # Marges recalculées depuis le fichier (RFR et parts par fiscal.py), tolérances gelées d'IR-REC.
    if not err:
        e = Entrees.charger(
            params_json=Path(jeu_dir) / "params.json", territoires_json=Path(jeu_dir) / "territoires.json"
        )
        # Marge 4 : les salaires exonérés (S1, S2, S4, S5) ne sont pas une colonne du fichier ; on les reprend
        # de la reconstruction de la graine 1, après avoir vérifié qu'elle redonne les mêmes octets.
        r1 = construire(GRAINE_JEU, e)
        exo = None
        if r1.octets() == donnees:
            exo = r1.salaires_exoneres
            sortie.append(("OK", "menages.json identique à la reconstruction de la graine 1"))
        else:
            sortie.append(("ECHEC", "menages.json diffère de la reconstruction de la graine 1 : marge 4 non vérifiée"))
        ec = ecarts_document(doc, e, exo)
        for k in sorted(ec):
            tol = e.marges.tolerances[k]
            niveau = "OK" if ec[k] <= tol else "ECHEC"
            sortie.append(
                (niveau, f"marge {k} ({NOMS_MARGES[k]}) : écart {100 * ec[k]:.4f} % (tolérance {100 * tol:.0f} %)")
            )
        sortie += _controler_segments(doc, e)
    # Chargement par le moteur.
    try:
        import france2027_moteur as moteur
    except ImportError:
        sortie.append(("NOTE", "module france2027_moteur absent (make py) : chargement par le moteur non vérifié"))
    else:
        try:
            partie = moteur.Partie(
                donnees,
                (Path(jeu_dir) / "params.json").read_bytes(),
                (Path(jeu_dir) / "territoires.json").read_bytes(),
                1,
            )
            sortie.append(("OK", "menages.json chargé par le moteur (Partie)"))
        except Exception as exc:  # noqa: BLE001
            sortie.append(("ECHEC", f"le moteur refuse menages.json : {exc}"))
        else:
            if not err:
                sortie.append(_recouper_moteur(partie, doc, e.legislation))
    return sortie


def _controler_segments(doc: dict, e: Entrees) -> list[tuple[str, str]]:
    """Colonne `segment` : partition, recalcul depuis le fichier, lisibilité et couverture par R1 (graine 1)."""
    sortie = []
    trous = segments.verifier_partition(SEGMENTS)
    sortie.append(
        ("ECHEC", f"segments.yaml n'est pas une partition : {trous[:3]}")
        if trous
        else ("OK", f"segments.yaml : {len(SEGMENTS.segments)} segments, partition du domaine vérifiée")
    )
    seg, dix = segments.depuis_document(doc, e.territoires, e.legislation, e.marges.bornes_parts, SEGMENTS)
    diff = sum(a != b for a, b in zip(seg, doc["foyers"]["segment"], strict=True))
    sortie.append(
        ("ECHEC", f"colonne segment différente de la règle pour {diff} foyers")
        if diff
        else ("OK", "colonne segment identique à la règle de segments.yaml recalculée depuis le fichier")
    )
    mes = segments.mesurer(SEGMENTS, seg, dix, doc["menages"]["poids"])
    illisibles = [s.id for s in SEGMENTS.segments if not segments.lisible(SEGMENTS, mes[s.id])]
    sortie.append(
        ("ECHEC", f"segments sous le seuil de lisibilité : {illisibles}")
        if illisibles
        else ("OK", "segments : tous au-dessus du seuil de lisibilité (graine 1)")
    )
    r1 = [
        s.id
        for s in SEGMENTS.segments
        if segments.couvert_r1_calcule(s, mes[s.id].part_dernier_dixieme, SEGMENTS.seuil_r1) != s.couvert_r1
    ]
    sortie.append(
        ("ECHEC", f"couvert_r1 différent de la règle D2 : {r1}")
        if r1
        else ("OK", "segments : couvert_r1 conforme à la règle D2 de la neutralité (graine 1)")
    )
    return sortie


def _recouper_moteur(partie, doc: dict, leg: Legislation) -> tuple[str, str]:
    """Le calage classe les foyers par le RFR et les parts de fiscal.py : ils doivent égaler ceux du moteur."""
    try:
        s = json.loads(partie.sorties_foyers())
        cles = ("revenu_imposable_euros", "revenu_fiscal_reference_euros", "parts_fiscales")
        if not isinstance(s, dict) or any(k not in s for k in cles):
            raise KeyError
    except (AttributeError, KeyError, ValueError):
        return ("NOTE", "le moteur ne publie pas encore les sorties de FIS-001 : RFR et parts non recoupés")
    c = _colonnes_numpy(doc)
    r, rfr = revenus(
        c["salaires_declarant1_euros"],
        c["salaires_declarant2_euros"],
        c["pensions_declarant1_euros"],
        c["pensions_declarant2_euros"],
        c["autres_revenus_nets_euros"],
        c["charges_deductibles_euros"],
        c["nb_declarants_65_ans_ou_plus"],
        c["complement_rfr_euros"],
        leg,
    )
    quarts = parts_en_quarts(c["sit"], c["nb_enfants_charge"], c["t"], c["l"], leg)
    ecarts = {
        "revenu_imposable_euros": int(np.count_nonzero(np.array(s["revenu_imposable_euros"]) != r)),
        "revenu_fiscal_reference_euros": int(np.count_nonzero(np.array(s["revenu_fiscal_reference_euros"]) != rfr)),
        "parts_fiscales": int(np.count_nonzero(np.array(s["parts_fiscales"]) * 4 != quarts)),
    }
    if any(ecarts.values()):
        return ("ECHEC", f"fiscal.py et le moteur divergent (foyers différents par sortie) : {ecarts}")
    return ("OK", "revenu imposable, RFR et parts de fiscal.py identiques aux sorties de FIS-001 du moteur")
