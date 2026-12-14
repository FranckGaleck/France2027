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

from . import calage, construction, marges
from .fiscal import SITUATIONS, ZONES, Legislation, erreurs_coherence, parts_en_quarts, revenus

ICI = Path(__file__).resolve().parent
STRUCTURE = ICI / "structure_a_priori.yaml"
RAPPORT = ICI / "rapport_calage.md"
FORMAT = "france2027.menages"
GRAINE_JEU = 1
TAILLE_MAX = 1_500_000
METHODE = (
    "Population synthétique calée : pipeline/population/README.md (méthode), "
    "pipeline/population/rapport_calage.md (écarts aux marges d'IR-REC), docs/DATA_CONTRACTS.md (contrat)."
)

# Colonnes de foyers de FIS-001 (variables_entree), dans l'ordre de la fiche.
COLONNES = [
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

    @classmethod
    def charger(cls, donnees=None, episode=None, params_json=None, territoires_json=None, structure=None) -> Entrees:
        dd, ep, pj, tj = _chemins_defaut()
        territoires = json.loads(Path(territoires_json or tj).read_text(encoding="utf-8"))["territoires"]
        struct = structure or yaml.safe_load(STRUCTURE.read_text(encoding="utf-8"))
        return cls(
            marges=marges.charger(Path(donnees or dd), Path(episode or ep), territoires, struct),
            structure=struct,
            legislation=Legislation.depuis_fichier(Path(params_json or pj)),
            territoires=territoires,
        )


@dataclass
class Resultat:
    document: dict
    rapport: dict
    duree_s: float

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
    tir = construction.tirer(gen, e.marges, strates, e.structure, e.legislation)

    contr, fusions = construction.contraintes(e.marges, tir, e.marges.tolerances, int(plan["seuil_fusion"]))
    x = np.stack([c.colonne for c in contr], axis=1)
    cibles = np.array([c.cible for c in contr])
    res = None
    essais = []
    for lo, hi in plan["bornes_calage"]:
        res = calage.caler(tir.d, x, cibles, bornes=(float(lo), float(hi)), iterations_max=40)
        essais.append({"bornes": [lo, hi], "converge": res.converge, "iterations": res.iterations})
        if res.converge:
            break
    if res is None or not res.converge:
        res = calage.caler(tir.d, x, cibles, bornes=None)
        essais.append({"bornes": None, "converge": res.converge, "iterations": res.iterations})
    if not res.converge:
        raise RuntimeError(f"calage non convergent pour la graine {graine} : {essais}")
    w = np.maximum(np.round(res.poids, 2), 0.01)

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
    rapport = _rapport(e, tir, contr, fusions, res, w, essais, strates)
    return Resultat(document, rapport, time.perf_counter() - debut)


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
        "complément de RFR (Md€)": (float(w @ tir.complement) / 1e9, rel["complement_rfr_euros"] / 1e9),
    }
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
    }


# ------------------------------------------------------------------------------------- rapport écrit


NOMS_MARGES = {
    1: "foyers_territoire_tranche_rfr",
    2: "rfr_territoire_tranche_rfr",
    3: "hauts_revenus_national",
    4: "salaires_territoire",
    5: "pensions_territoire",
    6: "parts_par_dixieme_rfr_par_part",
}


def _nb(x: float, ch: int = 0) -> str:
    """Nombre à la française : espace fine insécable des milliers, virgule décimale."""
    return f"{x:,.{ch}f}".replace(",", "\u202f").replace(".", ",")


def _pct(x: float, ch: int = 4) -> str:
    return f"{_nb(100 * x, ch)} %"


def rapport_markdown(r: Resultat, sha256: str) -> str:
    rp = r.rapport
    p = rp["poids"]
    l_ = [
        "# Rapport de calage de la population synthétique (graine "
        f"{r.document['graine_population']}, millésime {r.document['millesime']})",
        "",
        "Produit par `uv run python -m pipeline population` (data-scientist, J0-T9) ; ne pas éditer à la main.",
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
        "| Écart maximal du RFR recalculé à sa cible de tirage (marches de l'abattement d'âge) | "
        f"{_nb(rp['ecart_rfr_cible_max'])} € |",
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


# ----------------------------------------------------------------------------------- build et check


def build() -> Resultat:
    """Population du jeu (graine 1), seule versionnée (ADR 0002-D9), et son rapport de calage."""
    from ..core import paths
    from ..core.store import atomic_write_bytes, atomic_write_text

    r = construire(GRAINE_JEU)
    donnees = r.octets()
    atomic_write_bytes(paths.JEU / "menages.json", donnees)
    atomic_write_text(RAPPORT, rapport_markdown(r, hashlib.sha256(donnees).hexdigest()))
    print(f"    menages.json : {len(donnees)} octets, sha256 {hashlib.sha256(donnees).hexdigest()}")
    for k in sorted(r.rapport["par_marge"]):
        m = r.rapport["par_marge"][k]
        print(f"    marge {k} : écart max {100 * m['max']:+.6f} % (tolérance {100 * m['tolerance']:.0f} %)")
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
        err.append("colonnes_foyers différentes de FIS-001")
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


def ecarts_document(doc: dict, e: Entrees) -> dict[int, float]:
    """Écart relatif maximal par marge, recalculé depuis le fichier (RFR et parts par fiscal.py)."""
    c = _colonnes_numpy(doc)
    leg = e.legislation
    _, rfr = revenus(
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
    tir.quarts = parts_en_quarts(c["sit"], c["nb_enfants_charge"], c["t"], c["l"], leg)
    contr, _ = construction.contraintes(e.marges, tir, e.marges.tolerances, int(e.structure["plan"]["seuil_fusion"]))
    res: dict[int, float] = {}
    for ct, _v, r in construction.ecarts(contr, w):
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
        ("ECHEC", "; ".join(err)) if err else ("OK", f"{len(doc['foyers']['id'])} foyers conformes à D15 et FIS-001")
    )
    if doc.get("graine_population") != GRAINE_JEU:
        sortie.append(("ECHEC", f"graine_population {doc.get('graine_population')} ≠ {GRAINE_JEU}"))
    # Marges recalculées depuis le fichier (RFR et parts par fiscal.py), tolérances gelées d'IR-REC.
    if not err:
        e = Entrees.charger(
            params_json=Path(jeu_dir) / "params.json", territoires_json=Path(jeu_dir) / "territoires.json"
        )
        ec = ecarts_document(doc, e)
        for k in sorted(ec):
            tol = e.marges.tolerances[k]
            niveau = "OK" if ec[k] <= tol else "ECHEC"
            sortie.append(
                (niveau, f"marge {k} ({NOMS_MARGES[k]}) : écart {100 * ec[k]:.4f} % (tolérance {100 * tol:.0f} %)")
            )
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
