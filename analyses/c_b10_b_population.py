"""Correction C-B10-b, contrôles de la population (tâche J1-B10b) : avant et après, graines 1 à 30.

Construit les populations des graines 1 à 30 deux fois, sans les marges 7 et 8 (état versionné) puis avec
(`plan.marges_tranches_quotient` porté à vrai en mémoire, rien n'est écrit dans `pipeline/`), et mesure, sans aucun
impôt : écarts de toutes les marges, contrôles hors impôt C2 à C4, contrôle du sommet S, foyers par tranche de quotient
(R / N, même règle que la sortie `tranche_marginale` de FIS-001) rapportés à la valeur publiée du tableau du taux
marginal, et indicateurs des poids (effectif de Kish, rapport poids calé / poids de sondage, part des couples, nombre
de calages du point fixe). Règle de verdict : `validation/verdict.py` (médiane et intervalle [q10 ; q90]).

Usage : `uv run --no-sync python analyses/c_b10_b_population.py SORTIE.json` (environ 1 min 30).
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))

from pipeline import population  # noqa: E402
from pipeline.population import construction, marges  # noqa: E402
from validation.verdict import quantiles  # noqa: E402

GRAINES = list(range(1, 31))


def mesurer(e: population.Entrees, tq: marges.TranchesQuotient) -> dict:
    par_graine = []
    for g in GRAINES:
        r = population.construire(g, e)
        doc = r.document
        w = np.asarray(doc["menages"]["poids"], dtype=float)
        tir_r, rfr = population.revenus(
            *(
                np.asarray(doc["foyers"][k], dtype=np.int64)
                for k in (
                    "salaires_declarant1_euros",
                    "salaires_declarant2_euros",
                    "pensions_declarant1_euros",
                    "pensions_declarant2_euros",
                    "autres_revenus_nets_euros",
                    "charges_deductibles_euros",
                    "nb_declarants_65_ans_ou_plus",
                    "complement_rfr_euros",
                )
            ),
            e.legislation,
        )
        c = population._colonnes_numpy(doc)
        quarts = population.parts_en_quarts(c["sit"], c["nb_enfants_charge"], c["t"], c["l"], e.legislation)
        k = construction.tranches_quotient(tir_r, quarts, tq.seuils)
        par_graine.append(
            {
                "graine": g,
                "foyers_tranche": [float(w[k == kk].sum()) for kk in range(1, 6)],
                "synthetiques_tranche": [int(np.count_nonzero(k == kk)) for kk in range(1, 6)],
                "couples": float(w[c["sit"] == 1].sum() / w.sum()),
                "kish": r.rapport["poids"]["n_effectif"],
                "g_min": r.rapport["poids"]["g_min"],
                "g_max": r.rapport["poids"]["g_max"],
                "calages": len(r.rapport["essais"]),
                "bornes": [x["bornes"] for x in r.rapport["essais"]],
            }
        )
    ens = population.ensemble(GRAINES, e)
    tranches = []
    for kk in range(1, 6):
        vals = [p["foyers_tranche"][kk - 1] for p in par_graine]
        rap = [v / tq.publies[kk - 1] for v in vals]
        med, q10, q90 = quantiles(rap)
        tranches.append(
            {
                "tranche": kk,
                "publie": tq.publies[kk - 1],
                "cible_residents": tq.cibles[kk - 1],
                "foyers_mediane": float(np.median(vals)),
                "rapport_publie": {"mediane": med, "q10": q10, "q90": q90},
                "synthetiques_mediane": float(np.median([p["synthetiques_tranche"][kk - 1] for p in par_graine])),
            }
        )

    def resume(cle):
        med, q10, q90 = quantiles([p[cle] for p in par_graine])
        return {
            "mediane": med,
            "q10": q10,
            "q90": q90,
            "min": min(p[cle] for p in par_graine),
            "max": max(p[cle] for p in par_graine),
        }

    return {
        "tranches_quotient": tranches,
        "marges": {str(k): v.vers_dict() for k, v in ens["marges"].items()},
        "controles": [{k: (v.vers_dict() if k == "resume" else v) for k, v in c.items()} for c in ens["controles"]],
        "sommet": {
            "resume": ens["sommet"]["resume"].vers_dict(),
            "resume_sans_mesure": ens["sommet"]["resume_sans_mesure"].vers_dict(),
        },
        "segments_illisibles": sorted(
            {
                s.id
                for s in population.SEGMENTS.segments
                for m in ens["segments"][s.id]
                if not population.segments.lisible(population.SEGMENTS, m)
            }
        ),
        "poids": {k: resume(k) for k in ("couples", "kish", "g_min", "g_max", "calages")},
        "bornes_utilisees": sorted({str(p["bornes"][-1]) for p in par_graine}),
        "par_graine": par_graine,
    }


def main(sortie: str) -> int:
    base = population.Entrees.charger()
    struct = copy.deepcopy(base.structure)
    struct["plan"]["marges_tranches_quotient"] = True
    avec = population.Entrees.charger(structure=struct)
    tq = avec.marges.tranches_quotient
    out = {
        "format": "france2027.analyses.c_b10_b_population",
        "regles": "validation/preenregistrement/B10-sommet-ir.md, § 4 (C-B10-b)",
        "graines": GRAINES,
        "avant": mesurer(base, tq),
        "apres": mesurer(avec, tq),
    }
    Path(sortie).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for nom in ("avant", "apres"):
        print(nom)
        for t in out[nom]["tranches_quotient"]:
            r = t["rapport_publie"]
            print(f"  tranche {t['tranche']} : {r['mediane']:.3f} [{r['q10']:.3f} ; {r['q90']:.3f}]")
        for k, v in out[nom]["marges"].items():
            print(
                f"  marge {k} : max médian {100 * v['mediane']:.4f} %, max {100 * v['maximum']:.4f} % : {v['verdict']}"
            )
        for c in out[nom]["controles"]:
            r = c["resume"]
            print(
                f"  {c['code']} {c['libelle']} : {r['mediane']:.4f} [{r['q10']:.4f} ; {r['q90']:.4f}] "
                f"{c['graines_dans_tolerance']}/30 {r['verdict']}"
            )
        s = out[nom]["sommet"]["resume"]
        print(f"  S : {100 * s['mediane']:.2f} [{100 * s['q10']:.2f} ; {100 * s['q90']:.2f}] {s['verdict']}")
        print("  poids", out[nom]["poids"], out[nom]["bornes_utilisees"], "illisibles", out[nom]["segments_illisibles"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
