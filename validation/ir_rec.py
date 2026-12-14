"""Évaluateur de l'épisode IR-REC (`validation/episodes/IR-REC.yaml`, gelé le 2026-12-13).

Grandeur comparée (définition de l'épisode) : somme pondérée de la sortie `ir_droits_simples_euros` de FIS-001,
lue dans `agregat_national.ir_droits_simples_total_euros`, à l'état initial (aucune réforme, aucun mois joué).
Ensemble : une population par graine (`pipeline.population.construire`), le moteur créé avec la même graine.

Comparaisons rapportées à côté du verdict, jamais bloquantes au J0 (ADR 0002-D2) :
- témoins : foyers par tranche marginale (sortie `tranche_marginale` 1 à 5), fourchettes gelées de l'épisode ;
- répartitions informatives : impôt au barème moyen par part par dixième national de RFR par part (PAR_003
  national, onglet a2024) et impôt au barème par territoire (14 tableaux régionaux de la cible) ;
- grandeurs hors impôt de la population (RFR, revenu imposable, complément de RFR, salaires, pensions,
  effectifs par dixième), pour le diagnostic.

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

from .verdict import juger, quantiles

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
    complement_rfr_releve: float  # relevé 2042, non-résidents compris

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
        totaux = [
            ligne
            for ligne in lire("ircom_regions.json")["lignes"]
            if ligne["niveau"] == "total" and ligne["territoire"]
        ]
        structure = yaml.safe_load(
            (racine / "pipeline" / "population" / "structure_a_priori.yaml").read_text(encoding="utf-8")
        )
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
        )

    @property
    def cible_totale(self) -> float:
        return float(sum(self.cible_territoires.values()))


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


def statistiques_tirage(sorties: dict, foyers: dict, territoires: list[dict], national: dict, refs: References) -> dict:
    """Grandeurs d'un tirage, en euros et en foyers, à partir des sorties du moteur et des colonnes du fichier."""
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
    return {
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
            "pensions_euros": float((w * pensions).sum()),
            "autres_revenus_nets_euros": float((w * autres).sum()),
            "parts_moyennes": float((w * n).sum()) / total_w,
        },
        "foyers_droits_simples_positifs": float(w[ds > 0].sum()),
    }


# ------------------------------------------------------------------------------------------ l'ensemble


Fournisseur = Callable[[int], bytes]


def fournisseur_pipeline() -> Fournisseur:
    """Populations de `pipeline.population.construire` (entrées versionnées chargées une fois)."""
    from pipeline import population

    entrees = population.Entrees.charger()
    return lambda graine: population.construire(graine, entrees).octets()


def _resume(valeurs: list[float], **extra) -> dict:
    med, q10, q90 = quantiles(valeurs)
    return {"mediane": med, "q10": q10, "q90": q90, **extra}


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
    reproduite = None
    for g in graines:
        octets = fournisseur(g)
        if g == GRAINE_VERSIONNEE:
            reproduite = octets == menages_versionne
        doc = json.loads(octets)
        partie = moteur.Partie(octets, params, territoires_json, g)
        tirages.append(
            statistiques_tirage(
                json.loads(partie.sorties_foyers()),
                doc["foyers"],
                json.loads(partie.agregats_territoires()),
                json.loads(partie.agregat_national()),
                refs,
            )
        )
    # Population versionnée (ADR 0002-D2) : rapportée à côté, qu'elle fasse partie de l'ensemble ou non.
    if GRAINE_VERSIONNEE in graines:
        versionnee = tirages[graines.index(GRAINE_VERSIONNEE)]
    else:
        doc = json.loads(menages_versionne)
        partie = moteur.Partie(menages_versionne, params, territoires_json, GRAINE_VERSIONNEE)
        versionnee = statistiques_tirage(
            json.loads(partie.sorties_foyers()),
            doc["foyers"],
            json.loads(partie.agregats_territoires()),
            json.loads(partie.agregat_national()),
            refs,
        )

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
        "salaires_euros": (refs.salaires_residents, "IRCOM 2025, salaires des résidents (marge 4, calée)"),
        "pensions_euros": (refs.pensions_residents, "IRCOM 2025, pensions des résidents (marge 5, calée)"),
        "complement_rfr_euros": (
            refs.complement_rfr_releve,
            "déclaration n° 2042, 11 cases de revenus de capitaux et plus-values (structure a priori, non calée ; "
            "non-résidents compris)",
        ),
        "revenu_imposable_euros": (None, "aucun total publié dans les copies hors ligne"),
        "autres_revenus_nets_euros": (None, "résidu de construction, sans total publié"),
        "parts_moyennes": (None, "PAR_003 national : 1,63 (non-résidents compris), hors copies hors ligne"),
    }
    hors_impot = []
    for cle, (publie, source) in publies_hors_impot.items():
        vals = [x["hors_impot"][cle] for x in tirages]
        res = _resume(vals, graine_versionnee=versionnee["hors_impot"][cle])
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
