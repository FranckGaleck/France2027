"""Diagnostic B10 : biais du sommet de la population sur l'IR, par tranche, par dixième et par territoire.

Règles fixées avant le calcul : `validation/preenregistrement/B10-sommet-ir.md` (§ 1 à 3) et, pour le rendement d'un
point de la tranche à 45 %, `validation/specifications/rendement-d-un-point.yaml` (RDT-IR-T5, RDT-IR-T2).

Ensemble : graines 1 à 30 de `pipeline.population.construire`, moteur à l'état initial, paramètres du registre
(`pipeline.build.params.construire`, sans passer par `data/jeu/params.json`). Rendement d'un point de la tranche k :
différence des droits simples entre le moteur où seul le taux de la tranche k varie de ± 0,01 et l'état initial.
Aucune population n'est modifiée ; aucune grandeur n'est réglée. Diagnostic, hors de `make valider`.

Usage : `uv run --no-sync python -m validation.b10 [--graines 1-30] [--interim DOSSIER]` ; sortie par défaut :
`validation/diagnostics/B10-biais-sommet-ir.json`.
"""

from __future__ import annotations

import argparse
import copy
import json
import tempfile
from pathlib import Path

import numpy as np
import yaml

from .ir_rec import References, masque_dixieme
from .verdict import juger, quantiles

RACINE = Path(__file__).resolve().parent.parent
TRANCHES = (1, 2, 3, 4, 5)
VARIATION = 0.01
# Classes de jouabilité d'un taux (pré-enregistrement B10, § 3).
SEUILS = {"negligeable": (0.95, 1.05), "affiche": (0.80, 1.25)}
# Colonne d'impôt net du tableau du taux marginal (intermédiaire non versionné, informatif) ; dossier par défaut :
# data/interim/ du dépôt, ou celui donné par --interim.
TAUX_MARGINAL_REL = Path("dgfip_ir_stats") / "taux_marginal.parquet"


def params_modifies(params: dict, k: int, delta: float) -> bytes:
    """Copie des paramètres où seul le taux de la tranche k varie de delta (valeur légale fixe)."""
    p = copy.deepcopy(params)
    pid = f"fiscal.ir.bareme.tranche_{k}.taux"
    trouve = False
    for x in p["parametres"]:
        if x["id"] == pid:
            v = round(x["centrale"] + delta, 10)
            x["centrale"] = x["basse"] = x["haute"] = v
            trouve = True
    if not trouve:
        raise KeyError(pid)
    return json.dumps(p).encode()


def variantes() -> list[tuple[int, int]]:
    """(tranche, signe) : + 1 point pour chaque tranche, − 1 point sauf pour la tranche à 0 %."""
    return [(k, s) for k in TRANCHES for s in (1, -1) if not (k == 1 and s < 0)]


def classe(r: float) -> str:
    if SEUILS["negligeable"][0] <= r <= SEUILS["negligeable"][1]:
        return "negligeable"
    if SEUILS["affiche"][0] <= r <= SEUILS["affiche"][1]:
        return "affiche"
    return "injouable"


def mesurer_graine(moteur, octets: bytes, graine: int, base: bytes, var: dict, terr: bytes, refs: References) -> dict:
    doc = json.loads(octets)
    territoire = np.asarray(doc["menages"]["territoire"])[np.asarray(doc["foyers"]["menage"], dtype=int)]

    def sorties(p: bytes) -> dict:
        return json.loads(moteur.Partie(octets, p, terr, graine).sorties_foyers())

    s0 = sorties(base)
    w = np.asarray(s0["poids"], dtype=float)
    ds = np.asarray(s0["ir_droits_simples_euros"], dtype=float)
    rfr = np.asarray(s0["revenu_fiscal_reference_euros"], dtype=float)
    n = np.asarray(s0["parts_fiscales"], dtype=float)
    tm = np.asarray(s0["tranche_marginale"], dtype=int)
    q = rfr / n
    deltas = {}
    for (k, s), p in var.items():
        dsv = np.asarray(sorties(p)["ir_droits_simples_euros"], dtype=float)
        deltas[(k, s)] = w * (dsv - ds)

    groupes = {f"tranche_{k}": tm == k for k in TRANCHES}
    for d in refs.dixiemes:
        groupes[f"dixieme_{d.dixieme}"] = masque_dixieme(q, d)
    for t in refs.cible_territoires:
        groupes[f"territoire_{t}"] = territoire == t
    groupes["total"] = np.ones_like(w, dtype=bool)

    out = {}
    for nom, m in groupes.items():
        out[nom] = {
            "foyers": float(w[m].sum()),
            "parts": float((w * n)[m].sum()),
            "rfr_euros": float((w * rfr)[m].sum()),
            "impot_euros": float((w * ds)[m].sum()),
            **{f"rendement_t{k}_{'+' if s > 0 else '-'}_euros": float(dv[m].sum()) for (k, s), dv in deltas.items()},
        }
    return out


def publies(refs: References, interim: Path | None = None) -> dict:
    """Valeurs publiées comparées (pré-enregistrement B10, § 1)."""
    pub: dict[str, dict] = {}
    impot_net = {}
    fichier = (interim or RACINE / "data" / "interim") / TAUX_MARGINAL_REL
    if fichier.exists():  # colonne d'impôt net, absente des copies versionnées (informatif)
        import pyarrow.parquet as pq

        for r in pq.read_table(fichier).to_pylist():
            if r["onglet"] == "2024" and r["niveau"] == "tranche":
                impot_net[int(r["tranche_marginale"])] = r["impot_net_millions_euros"] * 1e6
    for k in TRANCHES:
        pub[f"tranche_{k}"] = {"foyers": refs.temoins_publies[k], "impot_net_euros_autre_definition": impot_net.get(k)}
    foyers_par003 = sum(refs.temoins_publies.values())  # 41,4 millions, non-résidents compris (taux marginal)
    for d in refs.dixiemes:
        f = foyers_par003 / 10
        pub[f"dixieme_{d.dixieme}"] = {
            "foyers": f,
            "parts": f * d.parts_publie,
            "rfr_euros": f * d.parts_publie * refs.rfr_par_part_dixiemes[d.dixieme],
            "impot_euros": f * d.parts_publie * d.impot_par_part_publie_euros,
        }
    ircom = json.loads((RACINE / "validation" / "donnees" / "ircom_regions.json").read_text(encoding="utf-8"))
    tot = {x["territoire"]: x for x in ircom["lignes"] if x["niveau"] == "total" and x["territoire"]}
    for t, imp in refs.cible_territoires.items():
        pub[f"territoire_{t}"] = {
            "foyers": float(tot[t]["nb_foyers"]),
            "rfr_euros": float(tot[t]["rfr_euros"]),
            "impot_euros": imp,
        }
    pub["total"] = {
        "foyers": refs.foyers_residents,
        "rfr_euros": refs.rfr_residents,
        "impot_euros": refs.cible_totale,
    }
    return pub


TEXTE = (
    "Dans le modèle, {grandeur} vaut {pct} % de la valeur publiée (bande de {b0} à {b1} %)."
    " Tout changement de ce paramètre, dans un sens comme dans l'autre, a donc un effet calculé environ"
    " {fois} fois celui qu'indiquent les données publiées."
)
TEXTE_COURT = "Dans le modèle, {grandeur} vaut {pct} % de la valeur publiée (bande de {b0} à {b1} %)."
LIBELLES = {
    "foyers": "le nombre de foyers",
    "rfr_euros": "le revenu fiscal de référence",
    "impot_euros": "l'impôt au barème",
    "parts": "le nombre de parts",
}


def _fr(x: float, nd: int = 0) -> str:
    return f"{x:.{nd}f}".replace(".", ",")


def entree(nom: str, grandeur: str, vals: list[float], publie: float, commande: bool, unite: str) -> dict:
    vals = np.asarray(vals, dtype=float)
    rapports = vals / publie
    med, q10, q90 = quantiles(list(rapports))
    libelle = LIBELLES.get(grandeur, grandeur)
    gabarit = TEXTE if commande else TEXTE_COURT
    return {
        "id": f"{nom}.{grandeur}",
        "niveau": nom.split("_")[0],
        "groupe": nom,
        "grandeur": grandeur,
        "unite": unite,
        "modele": float(np.median(vals)),
        "publie": float(publie),
        "rapport": med,
        "bande": [q10, q90],
        "classe": classe(med),
        "texte": gabarit.format(
            grandeur=libelle, pct=_fr(100 * med), b0=_fr(100 * q10), b1=_fr(100 * q90), fois=_fr(med, 2)
        ),
    }


def rendement_controle(vals_plus: list[float], vals_moins: list[float], spec: dict, unite_div: float) -> dict:
    """Verdict d'un contrôle RDT-IR-* selon la règle gelée (fourchette au millésime 2024)."""
    plus = [v / unite_div for v in vals_plus]
    moins = [-v / unite_div for v in vals_moins]
    f = spec.get("fourchette_millesime_cible") or spec.get("fourchette_au_millesime")
    basse, haute = f["basse"], f["haute"]
    if spec["id"] == "RDT-IR-T2":  # transport de 2020 à 2024 (n = 4), règle du fichier gelé
        n = 4
        tr = spec["transport"]
        facteurs = sorted([(1 + tr["g_bas"]) ** n, (1 + tr["g_haut"]) ** n])
        basse, haute = basse * facteurs[0], haute * facteurs[1]
    rp = juger(plus, basse, haute)
    rm = juger(moins, basse, haute)
    asym = abs(rp.mediane - rm.mediane) / ((rp.mediane + rm.mediane) / 2)
    ok = rp.verdict == "réussi" and rm.verdict == "réussi" and asym <= spec["asymetrie_max"]
    return {
        "id": spec["id"],
        "statut": spec["statut"],
        "fourchette_2024": [basse, haute],
        "plus": rp.vers_dict(),
        "moins_valeur_absolue": rm.vers_dict(),
        "asymetrie": asym,
        "asymetrie_max": spec["asymetrie_max"],
        "verdict": "réussi" if ok else "échec",
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--graines", default="1-30")
    ap.add_argument("--sortie", default="validation/diagnostics/B10-biais-sommet-ir.json")
    ap.add_argument("--interim", type=Path, default=None, help="dossier data/interim (impôt net, informatif)")
    a = ap.parse_args(argv)
    g0, g1 = (int(x) for x in a.graines.split("-"))
    graines = list(range(g0, g1 + 1))

    import france2027_moteur as moteur

    from pipeline import population
    from pipeline.build import params as build_params

    refs = References.charger(RACINE)
    params = build_params.construire()
    base = json.dumps(params).encode()
    var = {(k, s): params_modifies(params, k, s * VARIATION) for k, s in variantes()}
    terr = (RACINE / "data" / "jeu" / "territoires.json").read_bytes()
    with tempfile.TemporaryDirectory() as tmp:
        chemin = Path(tmp) / "params.json"
        chemin.write_bytes(base)
        entrees = population.Entrees.charger(params_json=chemin)
        tirages = []
        for g in graines:
            r = population.construire(g, entrees)
            tirages.append(mesurer_graine(moteur, r.octets(), g, base, var, terr, refs))
            print(f"graine {g} : {tirages[-1]['total']['impot_euros'] / 1e9:.3f} Md€", flush=True)

    pub = publies(refs, a.interim)
    entrees_aff = []
    for nom, p in pub.items():
        for grandeur in ("foyers", "parts", "rfr_euros", "impot_euros"):
            if p.get(grandeur):
                commande = nom.startswith("tranche_") and grandeur in ("foyers", "rfr_euros")
                unite = "foyers" if grandeur == "foyers" else ("parts" if grandeur == "parts" else "euros")
                entrees_aff.append(
                    entree(nom, grandeur, [t[nom][grandeur] for t in tirages], p[grandeur], commande, unite)
                )

    spec = yaml.safe_load((RACINE / "validation" / "specifications" / "rendement-d-un-point.yaml").read_text())
    specs = {c["id"]: c for c in spec["controles"]}
    controles = {
        "RDT-IR-T5": rendement_controle(
            [t["total"]["rendement_t5_+_euros"] for t in tirages],
            [t["total"]["rendement_t5_-_euros"] for t in tirages],
            specs["RDT-IR-T5"],
            1e6,
        ),
        "RDT-IR-T2": rendement_controle(
            [t["total"]["rendement_t2_+_euros"] for t in tirages],
            [t["total"]["rendement_t2_-_euros"] for t in tirages],
            specs["RDT-IR-T2"],
            1e9,
        ),
    }
    resume_groupes = {}
    for nom in tirages[0]:
        resume_groupes[nom] = {}
        for cle in tirages[0][nom]:
            med, q10, q90 = quantiles([t[nom][cle] for t in tirages])
            resume_groupes[nom][cle] = {"mediane": med, "q10": q10, "q90": q90}
    sortie = {
        "format": "france2027.validation.b10_biais_sommet_ir",
        "version_format": 1,
        "titre": "B10 : biais du sommet de la population sur l'IR, rendement d'un point du barème",
        "regles": "validation/preenregistrement/B10-sommet-ir.md ; validation/specifications/rendement-d-un-point.yaml",
        "graines": graines,
        "publie": pub,
        "affichage": entrees_aff,
        "controles_rendement": controles,
        "groupes": resume_groupes,
    }
    chemin = RACINE / a.sortie
    chemin.write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"écrit : {chemin}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
