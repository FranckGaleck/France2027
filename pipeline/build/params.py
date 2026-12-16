"""params.json : le registre des paramètres (params/registre/*.yaml et params/jeu/*.yaml) pour le moteur.

Contrat : ADR 0003 D15 et docs/DATA_CONTRACTS.md. Une entrée par paramètre, avec tous les champs du
YAML, `nature` toujours explicite (`monde` si absente), `fichier` (chemin du YAML relatif à params/),
triée par `id`. Clés racines `contraintes_tirage` (params/ecoles/contraintes.yaml réduit, ADR 0003-A6, point 1) et
`textes_prepares` (content/textes_prepares/*.yaml réduits, ADR 0003-A7, point 7).
`pipeline check` échoue si le fichier n'est pas à jour avec les YAML.
"""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

from ..core import paths
from ..core.store import dumps_jeu, write_jeu

REQUIRES: list[str] = []
PRODUCES = ["params.json"]
FORMAT = "france2027.params"
SOUS_DOSSIERS = ("registre", "jeu")
CHAMPS_ETUDE = ("question_etude", "exclusion_etude", "localisation_c2")
STATUTS_IMPLEMENTES = {"implementee", "validee-donnees"}


def _texte_dates(v):
    if isinstance(v, (dt.date, dt.datetime)):
        return v.isoformat()
    if isinstance(v, dict):
        return {k: _texte_dates(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_texte_dates(x) for x in v]
    return v


def _validateur() -> Draft202012Validator:
    schema = json.loads((paths.ROOT / "schemas" / "parametre.schema.json").read_text(encoding="utf-8"))
    return Draft202012Validator(schema)


def construire() -> dict:
    validateur = _validateur()
    entrees, vus = [], {}
    for sous in SOUS_DOSSIERS:
        dossier = paths.PARAMS / sous
        for chemin in sorted(dossier.glob("*.yaml")) if dossier.exists() else []:
            contenu = yaml.safe_load(chemin.read_text(encoding="utf-8")) or []
            for e in contenu if isinstance(contenu, list) else [contenu]:
                e = _texte_dates(dict(e))
                fichier = f"{sous}/{chemin.name}"
                erreurs = [err.message for err in validateur.iter_errors(e)]
                if erreurs:
                    raise ValueError(f"{fichier} : paramètre {e.get('id')} invalide : {erreurs}")
                if e["id"] in vus:
                    raise ValueError(f"paramètre {e['id']} en double ({vus[e['id']]} et {fichier})")
                vus[e["id"]] = fichier
                e.setdefault("nature", "monde")
                refus = [m for _, m in _controle_champs(e)]
                if refus:
                    raise ValueError(f"{fichier} : {' ; '.join(refus)}")
                e["fichier"] = fichier
                entrees.append(e)
    entrees.sort(key=lambda e: e["id"])
    lus = parametres_lus_par_mecanismes_implementes()
    entrees = [filtrer_champs_etude(e, lus) for e in entrees]
    return {
        "format": FORMAT,
        "version_format": 1,
        "parametres": entrees,
        "contraintes_tirage": contraintes_tirage({e["id"]: e for e in entrees}),
        "textes_prepares": textes_prepares({e["id"]: e for e in entrees}),
    }


def textes_prepares(parametres: dict[str, dict]) -> list[dict]:
    """content/textes_prepares/*.yaml réduits à {id, cle_ordre, parametre, delta}, triés par id (ADR 0003-A7,
    point 7 ; schéma `textes_prepares.schema.json`).

    Seuls les textes dont `parametre` (un paramètre légal) et `delta` (un nombre) sont fixés entrent : la paire de
    juillet 2027 attend l'enveloppe E et les paramètres de TRA-001 et MAC-001 (`parametres: a_fixer_par_la_fiche`),
    la liste est donc vide aujourd'hui."""
    dossier = paths.CONTENU / "textes_prepares"
    sortie = []
    for chemin in sorted(dossier.glob("*.yaml")) if dossier.exists() else []:
        contenu = yaml.safe_load(chemin.read_text(encoding="utf-8")) or {}
        for t in contenu.get("textes") or []:
            if not isinstance(t.get("parametre"), str) or isinstance(t.get("delta"), bool):
                continue
            if not isinstance(t.get("delta"), (int, float)):
                continue
            p = parametres.get(t["parametre"])
            if p is None or p["nature"] != "legal":
                raise ValueError(f"{chemin.name} : {t.get('id')} : {t['parametre']} n'est pas un paramètre légal")
            sortie.append({k: t[k] for k in ("id", "cle_ordre", "parametre", "delta")})
    schema = json.loads((paths.ROOT / "schemas" / "textes_prepares.schema.json").read_text(encoding="utf-8"))
    erreurs = [err.message for err in Draft202012Validator(schema).iter_errors(sortie)]
    if erreurs:
        raise ValueError(f"textes_prepares invalides : {erreurs}")
    if len({t["id"] for t in sortie}) != len(sortie):
        raise ValueError("textes_prepares : identifiant en double")
    return sorted(sortie, key=lambda t: t["id"])


def contraintes_tirage(parametres: dict[str, dict]) -> list[dict]:
    """params/ecoles/contraintes.yaml réduit à {id, a, relation, b}, trié par id (ADR 0003-A6, point 1).

    Schéma `contraintes.schema.json` ; a et b dans P (nature monde, distribution non fixe). Les autres contrôles
    (centrales, acceptation, fiche) sont ceux de `make check` (tools/registres.py) ; le moteur refuse aussi des
    centrales qui violent une contrainte."""
    chemin = paths.PARAMS / "ecoles" / "contraintes.yaml"
    if not chemin.exists():
        return []
    schema = json.loads((paths.ROOT / "schemas" / "contraintes.schema.json").read_text(encoding="utf-8"))
    validateur = Draft202012Validator(schema)
    sortie, vus = [], set()
    for c in yaml.safe_load(chemin.read_text(encoding="utf-8")) or []:
        erreurs = [err.message for err in validateur.iter_errors(c)]
        if erreurs:
            raise ValueError(f"ecoles/contraintes.yaml : contrainte {c.get('id')} invalide : {erreurs}")
        if c["id"] in vus:
            raise ValueError(f"ecoles/contraintes.yaml : contrainte {c['id']} en double")
        vus.add(c["id"])
        for cote in ("a", "b"):
            p = parametres.get(c[cote])
            if p is None or p["nature"] != "monde" or p["distribution"] == "fixe":
                raise ValueError(f"ecoles/contraintes.yaml : {c['id']} : {c[cote]} n'est pas un paramètre de P")
        sortie.append({k: c[k] for k in ("id", "a", "relation", "b")})
    return sorted(sortie, key=lambda c: c["id"])


def build() -> None:
    write_jeu("params.json", construire())


def _controle_champs(e: dict) -> list[tuple[str, str]]:
    """Champs de l'ADR 0003-A4b, points 22 et 23 : `indexation` sur un paramètre légal seulement (« smic » refusé
    jusqu'à la fiche du SMIC, J1-C3) ; `question_etude` et `localisation_c2` sur un paramètre de P seulement
    (nature monde, distribution non fixe). ADR 0005-A1, point 2 : `serie` sur un paramètre légal seulement."""
    out = []
    pid = e.get("id")
    if "serie" in e and e.get("nature") != "legal":
        out.append(("ECHEC", f"params.json : {pid} : serie réservée aux paramètres légaux"))
    if "indexation" in e:
        if e.get("nature") != "legal":
            out.append(("ECHEC", f"params.json : {pid} : indexation réservée aux paramètres légaux"))
        elif e["indexation"] == "smic":
            out.append(("ECHEC", f"params.json : {pid} : indexation « smic » refusée jusqu'à la fiche du SMIC (J1-C3)"))
    dans_p = e.get("nature") == "monde" and e.get("distribution") != "fixe"
    for champ in CHAMPS_ETUDE:
        if champ in e and not dans_p:
            out.append(("ECHEC", f"params.json : {pid} : {champ} réservé aux paramètres de P (monde, non fixe)"))
    if "question_etude" in e and "exclusion_etude" in e:
        out.append(("ECHEC", f"params.json : {pid} : question_etude et exclusion_etude s'excluent (ADR 0003-A6)"))
    return out


def parametres_lus_par_mecanismes_implementes() -> set[str]:
    """Paramètres cités dans `parametres:` d'une fiche au statut `implementee` ou `validee-donnees` (ADR 0003-A6,
    point 2)."""
    lus: set[str] = set()
    dossier = paths.MECANISMES
    for chemin in sorted(dossier.glob("*.md")) if dossier.exists() else []:
        texte = chemin.read_text(encoding="utf-8")
        if chemin.name.startswith("_") or not texte.startswith("---"):
            continue
        entete = yaml.safe_load(texte.split("---", 2)[1]) or {}
        if entete.get("statut") in STATUTS_IMPLEMENTES:
            lus.update(entete.get("parametres") or [])
    return lus


def filtrer_champs_etude(e: dict, lus: set[str]) -> dict:
    """Filtre du constructeur (ADR 0003-A6, point 2) : `question_etude` et `localisation_c2` recopiés pour les seuls
    paramètres lus par un mécanisme implémenté ; `exclusion_etude` jamais recopié."""
    retires = {"exclusion_etude"} | (set() if e["id"] in lus else {"question_etude", "localisation_c2"})
    return {k: v for k, v in e.items() if k not in retires}


def check(jeu_dir: Path) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    p = jeu_dir / "params.json"
    if not p.exists():
        return [("ECHEC", "params.json absent : lancer `python -m pipeline params`")]
    d = json.loads(p.read_text(encoding="utf-8"))
    if d.get("format") != FORMAT or d.get("version_format") != 1:
        out.append(("ECHEC", f"params.json : format {d.get('format')!r} v{d.get('version_format')!r} inattendu"))
        return out
    params = d.get("parametres", [])
    ids = [e.get("id") for e in params]
    if ids != sorted(ids) or len(set(ids)) != len(ids):
        out.append(("ECHEC", "params.json : identifiants non triés ou en double"))
    if "usage" in d:
        out.append(("ECHEC", "params.json : le paquet du jeu ne porte pas usage (ADR 0005, point 4)"))
    validateur = _validateur()
    lus = parametres_lus_par_mecanismes_implementes()
    for e in params:
        if str(e.get("fichier", "")).startswith("millesimes/"):
            out.append(("ECHEC", f"params.json : {e.get('id')} vient de params/millesimes (ADR 0005, point 3)"))
        if e.get("nature") not in ("monde", "legal", "jeu"):
            out.append(("ECHEC", f"params.json : {e.get('id')} sans nature explicite"))
        if not e.get("fichier"):
            out.append(("ECHEC", f"params.json : {e.get('id')} sans fichier d'origine"))
        out += _controle_champs(e)
        if "exclusion_etude" in e:
            out.append(("ECHEC", f"params.json : {e.get('id')} : exclusion_etude n'est jamais recopié (ADR 0003-A6)"))
        if e.get("id") not in lus and ("question_etude" in e or "localisation_c2" in e):
            out.append(
                ("ECHEC", f"params.json : {e.get('id')} : champ d'étude sur un paramètre qu'aucun mécanisme implémenté ne lit")
            )
        brut = {k: v for k, v in e.items() if k != "fichier"}
        for err in validateur.iter_errors(brut):
            out.append(("ECHEC", f"params.json : {e.get('id')} : {err.message}"))
    try:
        attendu = dumps_jeu(construire())
    except ValueError as exc:
        out.append(("ECHEC", f"params/ : {exc}"))
    else:
        if p.read_text(encoding="utf-8") != attendu:
            out.append(
                (
                    "ECHEC",
                    "params.json n'est pas à jour avec params/registre et params/jeu : "
                    "lancer `python -m pipeline params`",
                )
            )
    if not any(n == "ECHEC" for n, _ in out):
        natures = {n: sum(1 for e in params if e["nature"] == n) for n in ("monde", "legal", "jeu")}
        out.append(("OK", f"params.json : {len(params)} paramètres à jour ({natures})"))
    return out
