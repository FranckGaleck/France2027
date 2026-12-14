"""Suite de validation économique : `make valider` ou `uv run python -m validation.runner [--episode ID]`.

Pour chaque épisode de `validation/episodes/` d'usage `calibrage` ou `validation` dont le jalon est inférieur ou
égal au jalon courant (`validation/jalon_courant.yaml`), l'évaluateur de l'épisode joue le moteur sur un
ensemble de populations à graines fixes (1 à 30 par défaut) et la règle de `docs/spec/60-validation.md` donne
le verdict (`validation/verdict.py`). Rapport : `validation/rapports/<commit>.md` et `.json` (suffixe
`-modifie` si l'arbre de travail diffère du commit).

Règle « un épisode est bloquant à partir de la PR qui le livre » (ADR 0004, T0.5) : un épisode qui porte le champ
`bloquant_des` (référence de la phase ou du bloc qui le livre, par exemple `J1-0` ou `J1-C5`) n'est bloquant que si
cette référence figure dans la liste `livraisons` de `validation/jalon_courant.yaml`, que la PR de livraison complète ;
sinon il est évalué s'il a un évaluateur, rapporté, et non bloquant. Un épisode sans ce champ est bloquant dès que son
jalon est atteint. Avec `--cloture` (clôture du jalon, tag), tout épisode sélectionné est bloquant.

Code de sortie : 0 si chaque épisode bloquant réussit ou si son échec est couvert par une décision écrite
de `validation/decisions.yaml` pour le jalon courant ; 1 sinon ; 2 si la suite ne peut pas tourner (module du
moteur absent, épisode inconnu). Sans réseau ; le rapport ne dépend ni de l'heure ni de la machine.
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import time
from collections.abc import Callable
from pathlib import Path

import yaml

from . import ir_rec
from .verdict import ECHEC, REUSSI

RACINE = Path(__file__).resolve().parents[1]
USAGES_EVALUES = ("calibrage", "validation")
GRAINES_DEFAUT = 30

# Évaluateur par épisode : (épisode, graines, racine) -> résultat (dict avec au moins id, verdict, bloquant).
EVALUATEURS: dict[str, Callable[..., dict]] = {ir_rec.ID: ir_rec.evaluer}


# ------------------------------------------------------------------------------------------- sélection


def jalon_courant(racine: Path) -> int:
    chemin = racine / "validation" / "jalon_courant.yaml"
    if not chemin.exists():
        return 0
    return int((yaml.safe_load(chemin.read_text(encoding="utf-8")) or {}).get("jalon_courant", 0))


def livraisons(racine: Path) -> list[str]:
    """Références des phases ou blocs livrés au jalon courant (`livraisons` de jalon_courant.yaml)."""
    chemin = racine / "validation" / "jalon_courant.yaml"
    if not chemin.exists():
        return []
    return [str(x) for x in (yaml.safe_load(chemin.read_text(encoding="utf-8")) or {}).get("livraisons") or []]


def est_bloquant(episode: dict, livrees: list[str], cloture: bool = False) -> bool:
    """Bloquant si la clôture est demandée, si l'épisode ne porte pas `bloquant_des`, ou si sa livraison est faite."""
    ref = episode.get("bloquant_des")
    return cloture or ref is None or str(ref) in livrees


def charger_episodes(racine: Path) -> list[dict]:
    episodes = []
    for chemin in sorted((racine / "validation" / "episodes").glob("*.yaml")):
        ep = yaml.safe_load(chemin.read_text(encoding="utf-8")) or {}
        ep.setdefault("id", chemin.stem)
        episodes.append(ep)
    return episodes


def selectionner(episodes: list[dict], courant: int, episode_id: str | None = None) -> list[dict]:
    """Épisodes d'usage calibrage ou validation dont le jalon est atteint ; un seul si `episode_id` est donné."""
    if episode_id is not None:
        choisis = [e for e in episodes if e["id"] == episode_id]
        if not choisis:
            raise KeyError(f"épisode inconnu : {episode_id}")
        return choisis
    return [
        e
        for e in episodes
        if e.get("usage") in USAGES_EVALUES and isinstance(e.get("jalon"), int) and e["jalon"] <= courant
    ]


def charger_decisions(racine: Path) -> list[dict]:
    chemin = racine / "validation" / "decisions.yaml"
    if not chemin.exists():
        return []
    return list((yaml.safe_load(chemin.read_text(encoding="utf-8")) or {}).get("decisions") or [])


def decision_pour(decisions: list[dict], episode_id: str, courant: int) -> dict | None:
    """Décision écrite qui couvre l'échec d'un épisode au jalon courant (60-validation : « sans décision écrite »)."""
    for d in decisions:
        if d.get("episode") == episode_id and d.get("jalon") == courant and d.get("decision") and d.get("reference"):
            return d
    return None


# --------------------------------------------------------------------------------------------- git


def nom_rapport(racine: Path) -> tuple[str, str | None, bool]:
    """(nom de fichier, commit, arbre modifié). Les rapports eux-mêmes ne comptent pas comme modification."""
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "--short=12", "HEAD"], cwd=racine, capture_output=True, text=True, check=True
        ).stdout.strip()
        etat = subprocess.run(
            ["git", "status", "--porcelain"], cwd=racine, capture_output=True, text=True, check=True
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return "sans-commit", None, True
    modifie = any(
        ligne[3:].strip().strip('"') and not ligne[3:].strip().strip('"').startswith("validation/rapports/")
        for ligne in etat.splitlines()
    )
    return (f"{commit}-modifie" if modifie else commit), commit, modifie


# ------------------------------------------------------------------------------------------ formats


def nb(x: float | None, chiffres: int = 0) -> str:
    """Nombre à la française : espace fine insécable pour les milliers, virgule décimale."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "—"
    texte = f"{x:,.{chiffres}f}"
    return texte.replace(",", " ").replace(".", ",")


def pct(x: float | None, chiffres: int = 1) -> str:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "—"
    return f"{'+' if x > 0 else ''}{nb(100 * x, chiffres)} %"


def _intervalle(r: dict, echelle: float = 1.0, chiffres: int = 0) -> str:
    return f"{nb(r['q10'] / echelle, chiffres)} à {nb(r['q90'] / echelle, chiffres)}"


GRANDEURS_HORS_IMPOT = {
    "foyers": ("Foyers représentés", 1.0, "foyers", 0),
    "rfr_euros": ("Revenu fiscal de référence", 1e9, "Md€", 3),
    "revenu_imposable_euros": ("Revenu net imposable (R)", 1e9, "Md€", 3),
    "complement_rfr_euros": ("Complément de RFR (RFR − R)", 1e9, "Md€", 3),
    "salaires_ircom_euros": ("Salaires au sens d'IRCOM (imposables + S1, S2, S4, S5)", 1e9, "Md€", 3),
    "salaires_euros": ("Salaires imposables (déclarants 1 et 2)", 1e9, "Md€", 3),
    "pensions_euros": ("Pensions (déclarants 1 et 2)", 1e9, "Md€", 3),
    "autres_revenus_nets_euros": ("Autres revenus nets (résidu)", 1e9, "Md€", 3),
    "parts_moyennes": ("Parts moyennes par foyer", 1.0, "parts", 3),
}


def markdown_ir_rec(r: dict) -> list[str]:
    res = r["resume"]
    c = r["cible"]
    v = r["graine_versionnee"]
    lignes = [
        f"## {r['id']} — {r['titre']}",
        "",
        f"Grandeur : {r['grandeur']}.",
        "",
        f"Usage : {r['usage']} (jalon {r['jalon']}). {r['qualification']}",
        "",
        "| Cible | Médiane | Intervalle à 80 % | Min. – max. | Graine 1 (population versionnée) | Verdict |",
        "| --- | --- | --- | --- | --- | --- |",
        f"| {nb(c['basse'], 3)} à {nb(c['haute'], 3)} Md€ (centrale {nb(c['centrale'], 3)}) "
        f"| {nb(res['mediane'], 3)} Md€ ({pct(res['mediane'] / c['centrale'] - 1)}) "
        f"| {nb(res['q10'], 3)} à {nb(res['q90'], 3)} Md€ | {nb(res['minimum'], 3)} – {nb(res['maximum'], 3)} "
        f"| {nb(v['valeur'], 3)} Md€ | **{r['verdict']}** |",
        "",
        f"Ensemble : {res['n']} populations, graines {r['graines'][0]} à {r['graines'][-1]} "
        f"(`pipeline.population.construire`), moteur créé avec la même graine, état initial. Médiane dans la "
        f"fourchette : {'oui' if res['mediane_dans_fourchette'] else 'non'} ; intervalle à 80 % qui la recoupe : "
        f"{'oui' if res['intervalle_recoupe'] else 'non'}. Population versionnée reproduite à l'octet par le "
        f"pipeline (graine 1) : {'oui' if v['reproduite_par_le_pipeline'] else 'non'}. Écart maximal entre "
        f"l'agrégat national du moteur et la somme pondérée des foyers : {nb(r['controle_somme_foyers_euros'], 2)} €.",
        "",
        "### Témoins : foyers par tranche marginale (hors calage, informatifs au J0)",
        "",
        "Classement par le quotient R / N (sortie `tranche_marginale` de FIS-001). Publié : tableau du taux "
        "marginal, onglet 2024 (non-résidents en partie compris, voir l'épisode).",
        "",
        "| Témoin | Tranche | Publié | Fourchette gelée | Médiane | Intervalle à 80 % | Écart médiane | Graine 1 "
        "| Droits simples de la tranche (médiane) | Statut |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for t in r["temoins"]:
        s = t["resume"]
        lignes.append(
            f"| `{t['id']}` | {t['tranche_marginale']} ({nb(100 * t['taux_marginal'])} %) | {nb(t['publie'])} "
            f"| {nb(s['basse'])} à {nb(s['haute'])} | {nb(s['mediane'])} | {_intervalle(s)} "
            f"| {pct(s['mediane'] / t['publie'] - 1)} | {nb(t['graine_versionnee'])} "
            f"| {nb(t['impot_mediane_euros'] / 1e9, 2)} Md€ | {t['statut']} |"
        )
    lignes += [
        "",
        "### Répartition informative par territoire (impôt au barème, tableaux PAR_003 régionaux)",
        "",
        "| Territoire | Publié (Md€) | Médiane (Md€) | Intervalle à 80 % | Écart médiane | Graine 1 |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for t in r["territoires"]:
        lignes.append(
            f"| {t['id']} | {nb(t['publie'] / 1e9, 3)} | {nb(t['mediane'] / 1e9, 3)} | {_intervalle(t, 1e9, 3)} "
            f"| {pct(t['ecart_mediane'])} | {nb(t['graine_versionnee'] / 1e9, 3)} |"
        )
    lignes += [
        "",
        "### Répartition informative par dixième national de RFR par part (PAR_003 national, onglet a2024)",
        "",
        "Bornes publiées (k€ de RFR par part, arrondies à 10 €), non-résidents compris dans le tableau publié : "
        "chaque dixième publié contient 10 % des foyers. Médianes de l'ensemble. La colonne des parts est une "
        "marge de calage (marge 6) ; celle de l'impôt est informative (même tableau, pas un test indépendant).",
        "",
        "| Dixième | Bornes (k€/part) | Part des foyers | Parts publiées | Parts modèle | Impôt par part publié (€) "
        "| Impôt par part modèle (€) | Écart | RFR par part modèle (€) | Complément par part modèle (€) "
        "| Impôt du dixième modèle (Md€) |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for d in r["dixiemes"]:
        bi = "—" if d["borne_inferieure_euros"] is None else nb(d["borne_inferieure_euros"] / 1e3, 2)
        bs = "—" if d["borne_superieure_euros"] is None else nb(d["borne_superieure_euros"] / 1e3, 2)

        def med(cle: str, echelle: float = 1.0, chiffres: int = 0, d=d) -> str:
            return "—" if d[cle] is None else nb(d[cle]["mediane"] / echelle, chiffres)

        ecart = (
            None
            if d["impot_par_part_euros"] is None or d["impot_par_part_publie_euros"] == 0
            else d["impot_par_part_euros"]["mediane"] / d["impot_par_part_publie_euros"] - 1
        )
        lignes.append(
            f"| {d['dixieme']} | {bi} – {bs} | {med('effectif_part', 0.01, 1)} % | {nb(d['parts_publie'], 2)} "
            f"| {med('parts', 1, 2)} | {nb(d['impot_par_part_publie_euros'])} | {med('impot_par_part_euros')} "
            f"| {pct(ecart)} | {med('rfr_par_part_euros')} | {med('complement_par_part_euros')} "
            f"| {med('impot_total_euros', 1e9, 2)} |"
        )
    lignes += [
        "",
        "### Grandeurs hors impôt de la population (diagnostic)",
        "",
        "| Grandeur | Publié | Médiane | Intervalle à 80 % | Écart médiane | Graine 1 | Référence |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for h in r["hors_impot"]:
        libelle, echelle, unite, ch = GRANDEURS_HORS_IMPOT[h["grandeur"]]
        publie = "—" if h["publie"] is None else f"{nb(h['publie'] / echelle, ch)} {unite}"
        lignes.append(
            f"| {libelle} | {publie} | {nb(h['mediane'] / echelle, ch)} {unite} | {_intervalle(h, echelle, ch)} "
            f"| {pct(h['ecart_mediane'], 2)} | {nb(h['graine_versionnee'] / echelle, ch)} | {h['source']} |"
        )
    f = r["foyers_droits_simples_positifs"]
    imposes = r.get("foyers_imposes_ircom_residents")
    lignes += [
        "",
        f"Foyers à droits simples positifs (médiane) : {nb(f['mediane'])} (intervalle à 80 % : {_intervalle(f)}). "
        "Aucun total publié de cette grandeur ; IRCOM compte "
        + (f"{nb(imposes)} foyers résidents " if imposes else "les foyers ")
        + "à impôt net positif, après réductions et crédits : autre définition, informative.",
        "",
    ]
    lignes += markdown_sommet(r.get("controle_sommet"))
    controles = r.get("controles_corrections") or []
    if controles:
        lignes += [
            "### Contrôles hors impôt des corrections C2 à C4 (structure de la population, ni marges ni témoins)",
            "",
            "Tolérances fixées par `validation/diagnostics/IR-REC-2026-12-14.md` avant la correction. Mesures sur "
            "les sorties du moteur (RFR, parts) et les colonnes du fichier ; relevés de `validation/donnees/` "
            "(`decl2042_cases.json` avec les coefficients de l'annexe `docs/mecanismes/annexes/FIS-001-rfr.md`, "
            "`par003_rfr_dixiemes.json`, `ircom_regions.json`). Effectif égal : déciles du modèle à poids égal.",
            "",
            "| Code | Contrôle | Relevé | Médiane | Intervalle à 80 % | Tolérance | Tirages dans la tolérance "
            "| Médiane dans la tolérance |",
            "| --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
        for c in controles:
            s = c["resume"]
            ch = 3 if c["unite"] in ("Md€", "k€") else 2
            if s is None:
                lignes.append(
                    f"| {c['code']} | {c['libelle']} | {nb(c['releve'], ch)} {c['unite']} | — | — "
                    f"| {c['tolerance']} | non mesuré | — |"
                )
                continue
            lignes.append(
                f"| {c['code']} | {c['libelle']} | {nb(c['releve'], ch)} {c['unite']} | {nb(s['mediane'], ch)} "
                f"| {nb(s['q10'], ch)} à {nb(s['q90'], ch)} | {c['tolerance']} "
                f"| {c['tirages_dans_tolerance']} sur {c['n']} "
                f"| {'oui' if c['mediane_dans_tolerance'] else '**non**'} |"
            )
        lignes.append("")
    return lignes


def markdown_sommet(cs: dict | None) -> list[str]:
    """Contrôle du sommet pré-enregistré (validation/preenregistrement/IR-REC-sommet.md, § 5, § 6 et § 12)."""
    if cs is None:
        return [
            "### Contrôle du sommet pré-enregistré",
            "",
            "Non mesuré : montants par poste du complément de RFR non fournis par la construction.",
            "",
        ]
    s = cs["resume"]
    sa = cs["resume_arrondie"]
    sv = cs["resume_part_vraie"]
    lignes = [
        "### Contrôle du sommet pré-enregistré (hors impôt, ne change pas le verdict de l'épisode)",
        "",
        f"Grandeur : {cs['grandeur']}. Règle de mesure : `validation/preenregistrement/IR-REC-sommet.md`, § 5, "
        "recalculée ici depuis les sorties du moteur (poids, parts, RFR) et les montants par poste du complément "
        "de RFR fournis par la construction ; fourchette du § 4 et de l'erratum du § 12, recopiée dans "
        "`validation/donnees/ir_rec_sommet.json`. Valeur publiée de 2020 (même grandeur, sans transport) : "
        f"{nb(cs['publie_2020_g1'], 1)} %.",
        "",
        "| Fourchette (borne basse 0,55 × min(1, ᾱ / 0,96)) | Médiane | Intervalle à 80 % | Min. – max. | Graine 1 "
        "| ᾱ (médiane) | Foyers synthétiques de G1 (médiane) | Verdict |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
        f"| {nb(100 * cs['basse'], 2)} à {nb(100 * cs['haute'], 2)} % | {nb(100 * s['mediane'], 2)} % "
        f"| {nb(100 * s['q10'], 2)} à {nb(100 * s['q90'], 2)} % "
        f"| {nb(100 * s['minimum'], 2)} – {nb(100 * s['maximum'], 2)} % "
        f"| {'—' if cs['graine_versionnee'] is None else nb(100 * cs['graine_versionnee'], 2) + ' %'} "
        f"| {nb(cs['alpha_median'], 6)} | {nb(cs['foyers_g1']['mediane'])} | **{cs['verdict']}** |",
        "",
        f"Même verdict avec la borne basse arrondie du § 4 ({nb(100 * cs['basse_arrondie'])} %) : {sa['verdict']} ; "
        f"avec la fourchette de la part vraie ({nb(100 * cs['fourchette_part_vraie'][0])} à "
        f"{nb(100 * cs['fourchette_part_vraie'][1])} %) : {sv['verdict']}. ",
    ]
    if cs["ecart_max_construction"] is not None:
        lignes[-1] += (
            "Écart maximal, sur les graines, avec la mesure de la construction (`controles.part_sommet`) : "
            f"{nb(100 * cs['ecart_max_construction'], 6)} point"
            + ("" if cs["ecart_max_alphas"] is None else f" ; écart maximal des α_p : {nb(cs['ecart_max_alphas'], 9)}")
            + "."
        )
    lignes += [
        "",
        "Indicateurs du § 6, sans verdict ni fourchette : même part sur les neuf bandes de 0,1 % des parts entre "
        "les centiles 99 et 99,9, à côté des valeurs publiées de 2020 (lecture du graphique, ± 0,5 point), qui ne "
        "sont pas transportées en 2024.",
        "",
        "| Bande de parts (centiles) | Publié 2020 | Médiane | Intervalle à 80 % |",
        "| --- | --- | --- | --- |",
    ]
    for f in cs["fractiles"]:
        pub = "—" if f["publie_2020"] is None else f"{nb(f['publie_2020'], 1)} %"
        lignes.append(
            f"| {f['groupe']} | {pub} | {nb(100 * f['mediane'], 1)} % "
            f"| {nb(100 * f['q10'], 1)} à {nb(100 * f['q90'], 1)} % |"
        )
    lignes.append("")
    return lignes


def _non_bloquant(r: dict) -> str:
    if r.get("bloquant"):
        return ""
    return f" (non bloquant avant {r['bloquant_des']})" if r.get("bloquant_des") else " (non bloquant)"


def markdown(rapport: dict) -> str:
    lignes = [
        f"# Rapport de validation économique — {rapport['nom']}",
        "",
        "Produit par `make valider` (`validation/runner.py`) ; ne pas éditer à la main. Règle de verdict : "
        "`docs/spec/60-validation.md` (médiane de l'ensemble dans la fourchette et intervalle à 80 % qui la "
        "recoupe ; quantiles empiriques, interpolation linéaire).",
        "",
        f"- Commit : `{rapport['commit']}`{' (arbre de travail modifié)' if rapport['arbre_modifie'] else ''}",
        f"- Jalon courant : {rapport['jalon_courant']}"
        + (" (clôture : tout épisode sélectionné est bloquant)" if rapport.get("cloture") else ""),
        f"- Livraisons faites (règle « bloquant à sa PR ») : {', '.join(rapport.get('livraisons') or []) or 'aucune'}",
        f"- Moteur : {rapport['version_moteur']}",
        f"- Graines : {rapport['graines'][0]} à {rapport['graines'][-1]} ({len(rapport['graines'])} populations)",
        "",
        "## Synthèse",
        "",
        "| Épisode | Usage | Cible | Médiane | Intervalle à 80 % | Graine 1 | Verdict | Décision écrite |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in rapport["episodes"]:
        if "resume" in r:
            s = r["resume"]
            lignes.append(
                f"| {r['id']} | {r['usage']} | {nb(s['basse'], 3)} à {nb(s['haute'], 3)} {r['unite']} "
                f"| {nb(s['mediane'], 3)} | {nb(s['q10'], 3)} à {nb(s['q90'], 3)} "
                f"| {nb(r['graine_versionnee']['valeur'], 3)} | **{r['verdict']}**{_non_bloquant(r)} "
                f"| {r['decision']['reference'] if r.get('decision') else '—'} |"
            )
        else:
            lignes.append(
                f"| {r['id']} | {r.get('usage')} | — | — | — | — | **{r['verdict']}**{_non_bloquant(r)} | "
                f"{r['decision']['reference'] if r.get('decision') else '—'} |"
            )
    lignes += ["", f"Conclusion : **{rapport['conclusion']}**", ""]
    for r in rapport["episodes"]:
        if r["id"] == ir_rec.ID and "resume" in r:
            lignes += markdown_ir_rec(r)
        elif "motif" in r:
            lignes += [f"## {r['id']}", "", r["motif"], ""]
    return "\n".join(lignes).rstrip() + "\n"


# ------------------------------------------------------------------------------------------- exécution


def _json_propre(x):
    """NaN et infinis -> null (JSON strict)."""
    if isinstance(x, float):
        return x if math.isfinite(x) else None
    if isinstance(x, dict):
        return {k: _json_propre(v) for k, v in x.items()}
    if isinstance(x, list | tuple):
        return [_json_propre(v) for v in x]
    return x


def executer(
    racine: Path = RACINE,
    episode_id: str | None = None,
    graines: list[int] | None = None,
    sortie: Path | None = None,
    evaluateurs: dict[str, Callable[..., dict]] | None = None,
    version_moteur: str | None = None,
    cloture: bool = False,
) -> tuple[dict, int]:
    """Lance la suite ; écrit le rapport si `sortie` est donné ; renvoie (rapport, code de sortie)."""
    evaluateurs = EVALUATEURS if evaluateurs is None else evaluateurs
    graines = list(range(1, GRAINES_DEFAUT + 1)) if graines is None else graines
    courant = jalon_courant(racine)
    episodes = selectionner(charger_episodes(racine), courant, episode_id)
    decisions = charger_decisions(racine)
    livrees = livraisons(racine)
    resultats = []
    for ep in episodes:
        evaluateur = evaluateurs.get(ep["id"])
        bloquant = est_bloquant(ep, livrees, cloture)
        if evaluateur is None:
            motif = f"Aucun évaluateur pour {ep['id']} (jalon {ep.get('jalon')}) : à écrire dans validation/."
            if not bloquant:
                motif += f" Non bloquant avant la livraison {ep['bloquant_des']} (règle « bloquant à sa PR »)."
            r = {
                "id": ep["id"],
                "usage": ep.get("usage"),
                "bloquant": bloquant,
                "verdict": "non évalué",
                "motif": motif,
            }
        else:
            r = evaluateur(ep, graines, racine)
            r["bloquant"] = bool(r.get("bloquant")) and bloquant
        r["bloquant_des"] = ep.get("bloquant_des")
        r["decision"] = decision_pour(decisions, ep["id"], courant) if r["verdict"] != REUSSI else None
        resultats.append(r)
    bloquants = [r for r in resultats if r.get("bloquant") and r["verdict"] != REUSSI]
    non_couverts = [r for r in bloquants if not r.get("decision")]
    if not resultats:
        conclusion = "aucun épisode à évaluer au jalon courant"
    elif non_couverts:
        conclusion = f"{ECHEC} ({', '.join(r['id'] for r in non_couverts)} sans décision écrite)"
    elif bloquants:
        conclusion = f"{ECHEC} couvert par décision écrite ({', '.join(r['id'] for r in bloquants)})"
    else:
        conclusion = "tous les épisodes bloquants réussissent"
    nom, commit, modifie = nom_rapport(racine)
    rapport = {
        "format": "france2027.validation.rapport",
        "version_format": 1,
        "nom": nom,
        "commit": commit,
        "arbre_modifie": modifie,
        "jalon_courant": courant,
        "livraisons": livrees,
        "cloture": cloture,
        "version_moteur": version_moteur,
        "graines": graines,
        "conclusion": conclusion,
        "episodes": resultats,
    }
    if sortie is not None:
        sortie.mkdir(parents=True, exist_ok=True)
        (sortie / f"{nom}.json").write_text(
            json.dumps(_json_propre(rapport), ensure_ascii=False, indent=1, allow_nan=False) + "\n", encoding="utf-8"
        )
        (sortie / f"{nom}.md").write_text(markdown(rapport), encoding="utf-8")
    return rapport, (1 if non_couverts else 0)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Suite de validation économique (docs/spec/60-validation.md)")
    parser.add_argument("--episode", help="identifiant d'un seul épisode (par défaut : ceux du jalon courant)")
    parser.add_argument("--graines", type=int, default=GRAINES_DEFAUT, help="taille de l'ensemble (graines 1 à n)")
    parser.add_argument(
        "--cloture", action="store_true", help="clôture du jalon : tout épisode sélectionné est bloquant"
    )
    parser.add_argument("--sortie", type=Path, default=RACINE / "validation" / "rapports", help="dossier du rapport")
    args = parser.parse_args(argv)
    if args.graines < 1:
        parser.error("--graines doit être au moins 1")
    try:
        import france2027_moteur
    except ImportError:
        print("module france2027_moteur absent : lancer `make py` (make valider le fait).", file=sys.stderr)
        return 2
    debut = time.perf_counter()
    try:
        rapport, code = executer(
            episode_id=args.episode,
            graines=list(range(1, args.graines + 1)),
            sortie=args.sortie,
            version_moteur=france2027_moteur.version_moteur(),
            cloture=args.cloture,
        )
    except KeyError as exc:
        print(exc, file=sys.stderr)
        return 2
    for r in rapport["episodes"]:
        if "resume" in r:
            s = r["resume"]
            print(
                f"{r['id']} : médiane {nb(s['mediane'], 3)} {r['unite']}, intervalle à 80 % {nb(s['q10'], 3)} à "
                f"{nb(s['q90'], 3)}, cible {nb(s['basse'], 3)} à {nb(s['haute'], 3)} : {r['verdict']}"
            )
        else:
            print(f"{r['id']} : {r['verdict']}")
    print(f"Conclusion : {rapport['conclusion']}")
    print(f"Rapport : {args.sortie / (rapport['nom'] + '.md')} ({time.perf_counter() - debut:.0f} s)")
    return code


if __name__ == "__main__":
    sys.exit(main())
