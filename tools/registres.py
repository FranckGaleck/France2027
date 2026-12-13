"""Lecture et contrôle des registres de France2027 (paramètres, sources, épisodes, fiches).

Utilisé par check_params.py, check_sources.py, check_tracabilite.py et les tests.
Dépendances : pyyaml, jsonschema.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

RACINE = Path(__file__).resolve().parents[1]
STATUTS_FICHE_ACCEPTES = {"validee", "implementee", "validee-donnees"}
MOTIF_ANNOTATION = re.compile(r"""(?:#\[mecanisme\(\s*"([A-Z]+-\d{3})"\s*\)\]|#\s*mecanisme:\s*([A-Z]+-\d{3}))""")


@dataclass
class Rapport:
    erreurs: list[str] = field(default_factory=list)

    def ajouter(self, message: str) -> None:
        self.erreurs.append(message)

    @property
    def ok(self) -> bool:
        return not self.erreurs


def charger_schema(nom: str, racine: Path = RACINE) -> Draft202012Validator:
    schema = json.loads((racine / "schemas" / f"{nom}.schema.json").read_text(encoding="utf-8"))
    return Draft202012Validator(schema)


def lire_yaml_liste(chemin: Path) -> list[dict]:
    contenu = yaml.safe_load(chemin.read_text(encoding="utf-8"))
    if contenu is None:
        return []
    if isinstance(contenu, dict):
        return [contenu]
    if isinstance(contenu, list):
        return contenu
    raise ValueError(f"{chemin} : attendu une liste ou un objet YAML")


def charger_sources(racine: Path = RACINE) -> dict[str, dict]:
    chemin = racine / "sources" / "registre.yaml"
    if not chemin.exists():
        return {}
    return {s["id"]: s for s in lire_yaml_liste(chemin) if isinstance(s, dict) and "id" in s}


def controler_sources(racine: Path = RACINE) -> Rapport:
    rapport = Rapport()
    chemin = racine / "sources" / "registre.yaml"
    if not chemin.exists():
        return rapport
    validateur = charger_schema("source", racine)
    vus: set[str] = set()
    for entree in lire_yaml_liste(chemin):
        ident = entree.get("id", "?")
        for err in validateur.iter_errors(entree):
            rapport.ajouter(f"source {ident} : {err.message}")
        if ident in vus:
            rapport.ajouter(f"source {ident} : identifiant en double")
        vus.add(ident)
        if entree.get("statut") == "verifiee" and not (entree.get("verifie_par") and entree.get("verifie_le")):
            rapport.ajouter(f"source {ident} : statut verifiee sans verifie_par ni verifie_le")
    return rapport


def charger_parametres(racine: Path = RACINE) -> list[tuple[Path, dict]]:
    dossier = racine / "params" / "registre"
    if not dossier.exists():
        return []
    sortie = []
    for chemin in sorted(dossier.glob("*.yaml")):
        for entree in lire_yaml_liste(chemin):
            sortie.append((chemin, entree))
    return sortie


def controler_parametres(racine: Path = RACINE) -> Rapport:
    rapport = Rapport()
    validateur = charger_schema("parametre", racine)
    sources = charger_sources(racine)
    vus: set[str] = set()
    for chemin, p in charger_parametres(racine):
        ident = p.get("id", "?")
        lieu = f"{chemin.name}:{ident}"
        for err in validateur.iter_errors(p):
            rapport.ajouter(f"paramètre {lieu} : {err.message}")
        if ident in vus:
            rapport.ajouter(f"paramètre {lieu} : identifiant en double")
        vus.add(ident)
        try:
            if not (p["basse"] <= p["centrale"] <= p["haute"]):
                rapport.ajouter(f"paramètre {lieu} : il faut basse ≤ centrale ≤ haute")
        except (KeyError, TypeError):
            pass
        refs = p.get("sources") or []
        if p.get("statut") == "source":
            if not refs:
                rapport.ajouter(f"paramètre {lieu} : statut source sans source")
            for ref in refs:
                src = sources.get(ref.get("id"))
                if src is None:
                    rapport.ajouter(f"paramètre {lieu} : source {ref.get('id')} absente du registre")
                elif src.get("statut") != "verifiee":
                    rapport.ajouter(f"paramètre {lieu} : source {ref.get('id')} non vérifiée")
                if not ref.get("page"):
                    rapport.ajouter(f"paramètre {lieu} : page ou tableau manquant pour {ref.get('id')}")
        else:
            for ref in refs:
                if ref.get("id") not in sources:
                    rapport.ajouter(f"paramètre {lieu} : source {ref.get('id')} absente du registre")
    return rapport


def controler_episodes(racine: Path = RACINE) -> Rapport:
    rapport = Rapport()
    dossier = racine / "validation" / "episodes"
    if not dossier.exists():
        return rapport
    validateur = charger_schema("episode", racine)
    sources = charger_sources(racine)
    for chemin in sorted(dossier.glob("*.yaml")):
        for ep in lire_yaml_liste(chemin):
            ident = ep.get("id", chemin.stem)
            for err in validateur.iter_errors(ep):
                rapport.ajouter(f"épisode {ident} : {err.message}")
            cible = ep.get("cible") or {}
            if cible.get("statut") == "extraite":
                if "basse" not in cible or "haute" not in cible:
                    rapport.ajouter(f"épisode {ident} : cible extraite sans basse et haute")
                elif cible["basse"] > cible["haute"]:
                    rapport.ajouter(f"épisode {ident} : basse > haute")
            for ref in ep.get("sources") or []:
                if ref not in sources:
                    rapport.ajouter(f"épisode {ident} : source {ref} absente du registre")
    return rapport


def lire_fiche(chemin: Path) -> dict:
    texte = chemin.read_text(encoding="utf-8")
    if not texte.startswith("---"):
        return {}
    morceaux = texte.split("---", 2)
    if len(morceaux) < 3:
        return {}
    return yaml.safe_load(morceaux[1]) or {}


def charger_fiches(racine: Path = RACINE) -> dict[str, dict]:
    dossier = racine / "docs" / "mecanismes"
    if not dossier.exists():
        return {}
    fiches = {}
    for chemin in sorted(dossier.glob("*.md")):
        if chemin.name.startswith("_"):
            continue
        fm = lire_fiche(chemin)
        fiches[fm.get("id", chemin.stem)] = fm
    return fiches


DOSSIERS_CODE = ("engine", "pipeline", "calibrage", "validation", "playtest", "web/src")
EXTENSIONS_CODE = {".rs", ".py", ".ts", ".tsx"}


def annotations(racine: Path = RACINE) -> dict[str, list[Path]]:
    trouvees: dict[str, list[Path]] = {}
    for nom in DOSSIERS_CODE:
        dossier = racine / nom
        if not dossier.exists():
            continue
        for chemin in dossier.rglob("*"):
            if chemin.suffix not in EXTENSIONS_CODE or not chemin.is_file():
                continue
            for m in MOTIF_ANNOTATION.finditer(chemin.read_text(encoding="utf-8", errors="ignore")):
                trouvees.setdefault(m.group(1) or m.group(2), []).append(chemin)
    return trouvees


def controler_tracabilite(racine: Path = RACINE) -> Rapport:
    rapport = Rapport()
    fiches = charger_fiches(racine)
    ids_parametres = {p.get("id") for _, p in charger_parametres(racine)}
    for ident, chemins in sorted(annotations(racine).items()):
        fiche = fiches.get(ident)
        if fiche is None:
            rapport.ajouter(f"mécanisme {ident} codé sans fiche ({chemins[0]})")
        elif fiche.get("statut") not in STATUTS_FICHE_ACCEPTES:
            rapport.ajouter(f"mécanisme {ident} codé alors que sa fiche est au statut {fiche.get('statut')}")
    codes = annotations(racine)
    for ident, fiche in sorted(fiches.items()):
        if fiche.get("statut") in {"implementee", "validee-donnees"} and ident not in codes:
            rapport.ajouter(f"fiche {ident} marquée {fiche.get('statut')} sans code annoté")
        if fiche.get("statut") in STATUTS_FICHE_ACCEPTES:
            for param in fiche.get("parametres") or []:
                if param not in ids_parametres:
                    rapport.ajouter(f"fiche {ident} : paramètre {param} absent du registre")
    return rapport
