"""Contrôle les critères publiés (playtest/criteres.yaml) et les paramètres d'équilibrage (params/jeu/equilibrage.yaml).

Règles vérifiées :
- schéma `schemas/criteres.schema.json` ;
- présence de tous les critères et abus du design §13 (P1 à P12, R1 à R7, A1 à A6) ;
- critères prioritaires (design §17.7, ADR 0004 point 13) : P0a, P0b et P0c présents, marqués prioritaires, en
  tête de la liste et dans cet ordre, seuls à être marqués ; P0a et P0b bloquants ;
- publication versionnée : versions d'historique 1..n, la dernière égale à `version`, et l'empreinte du contenu
  égale à celle de la dernière version (toute modification demande une nouvelle version et une raison écrite) ;
- mesurabilité : un seuil non automatique ne s'appuie que sur une question posée aux testeurs ou sur le relevé
  de l'observateur ; les événements et questions cités sont définis ;
- paramètres d'équilibrage : schéma du registre, nature `jeu`, statut `hypothese_de_jeu` ou `source`.

Usage : `python tools/check_criteres.py` (contrôle) ; `--empreinte` affiche l'empreinte du contenu actuel.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import yaml
from registres import RACINE, Rapport, charger_schema, lire_yaml_liste

CHEMIN_CRITERES = Path("playtest") / "criteres.yaml"
CHEMIN_EQUILIBRAGE = Path("params") / "jeu" / "equilibrage.yaml"
CRITERES_DESIGN = [f"P{i}" for i in range(1, 13)] + [f"R{i}" for i in range(1, 8)]
ABUS_DESIGN = [f"A{i}" for i in range(1, 7)]
CRITERES_PRIORITAIRES = ["P0a", "P0b", "P0c"]
PRIORITAIRES_BLOQUANTS = {"P0a", "P0b"}
SOURCES_HUMAINES = {"questionnaire", "observation"}
# La validation du directeur de jeu se note sans changer de version ; tout le reste est figé par l'empreinte.
CHAMPS_HORS_EMPREINTE = {"historique", "validation"}


def empreinte(donnees: dict) -> str:
    """Empreinte du contenu publié : tout sauf l'historique et la validation, sérialisé de façon canonique."""
    contenu = {k: v for k, v in donnees.items() if k not in CHAMPS_HORS_EMPREINTE}
    texte = json.dumps(contenu, sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str)
    return "sha256:" + hashlib.sha256(texte.encode("utf-8")).hexdigest()


def lire_criteres(racine: Path = RACINE) -> dict | None:
    chemin = racine / CHEMIN_CRITERES
    if not chemin.exists():
        return None
    return yaml.safe_load(chemin.read_text(encoding="utf-8"))


def controler_publication(donnees: dict, rapport: Rapport) -> None:
    historique = donnees.get("historique") or []
    versions = [h.get("version") for h in historique]
    if versions != list(range(1, len(versions) + 1)):
        rapport.ajouter(f"critères : versions d'historique {versions}, attendu 1..n sans trou")
    if historique and historique[-1].get("version") != donnees.get("version"):
        rapport.ajouter("critères : la dernière version de l'historique diffère du champ version")
    if historique and historique[-1].get("empreinte") != empreinte(donnees):
        rapport.ajouter(
            "critères : contenu modifié sans nouvelle version (empreinte différente de la dernière version ; "
            "ajouter une version, une raison et la nouvelle empreinte)"
        )
    if historique and historique[-1].get("date") != donnees.get("publie_le"):
        rapport.ajouter("critères : publie_le diffère de la date de la dernière version")
    for element in (donnees.get("criteres") or []) + (donnees.get("signaux") or []) + (donnees.get("abus") or []):
        if element.get("version", 0) > donnees.get("version", 0):
            rapport.ajouter(f"critères : {element.get('id')} porte une version postérieure au fichier")


def controler_priorite(donnees: dict, rapport: Rapport) -> None:
    criteres = donnees.get("criteres") or []
    ids = [c.get("id") for c in criteres]
    for ident in CRITERES_PRIORITAIRES:
        if ident not in ids:
            rapport.ajouter(f"critères : critère prioritaire {ident} (design §17.7) absent")
    marques = [c.get("id") for c in criteres if c.get("prioritaire")]
    if marques != CRITERES_PRIORITAIRES:
        rapport.ajouter(f"critères : prioritaires marqués {marques}, attendu {CRITERES_PRIORITAIRES}")
    if ids[: len(CRITERES_PRIORITAIRES)] != CRITERES_PRIORITAIRES:
        rapport.ajouter("critères : les critères prioritaires doivent ouvrir la liste, dans l'ordre P0a, P0b, P0c")
    for critere in criteres:
        if critere.get("id") in PRIORITAIRES_BLOQUANTS and critere.get("consequence_echec") != "bloquant_fin_j1":
            rapport.ajouter(f"critère {critere.get('id')} : un critère prioritaire bloquant doit être bloquant_fin_j1")


def controler_mesurabilite(donnees: dict, rapport: Rapport) -> None:
    definitions = donnees.get("definitions") or {}
    evenements = set(definitions.get("evenements_telemetrie") or {})
    questions = set(definitions.get("questionnaires") or {})
    for critere in donnees.get("criteres") or []:
        ident = critere.get("id")
        sources = set(critere.get("sources") or [])
        for seuil in critere.get("seuils") or []:
            if not seuil.get("automatique") and not (sources & SOURCES_HUMAINES):
                rapport.ajouter(
                    f"critère {ident} : seuil {seuil.get('id')} non automatique sans question ni relevé d'observation"
                )
            for ev in seuil.get("evenements") or []:
                if ev not in evenements:
                    rapport.ajouter(f"critère {ident} : événement {ev} non défini")
            for q in seuil.get("questions") or []:
                if q not in questions:
                    rapport.ajouter(f"critère {ident} : question {q} non définie")
            if seuil.get("operateur") == "entre":
                bas, haut = seuil["bornes"]
                if bas > haut:
                    rapport.ajouter(f"critère {ident} : seuil {seuil.get('id')} avec bornes inversées")
    for signal in donnees.get("signaux") or []:
        for ev in signal.get("evenements") or []:
            if ev not in evenements:
                rapport.ajouter(f"signal {signal.get('id')} : événement {ev} non défini")
        for q in signal.get("questions") or []:
            if q not in questions:
                rapport.ajouter(f"signal {signal.get('id')} : question {q} non définie")
    for nom, objectif in (definitions.get("objectifs_communs") or {}).items():
        if objectif.get("seuil") is None and objectif.get("statut") == "publie":
            rapport.ajouter(f"objectif {nom} : statut publie sans seuil")
    indicateurs = definitions.get("indicateurs_bilan") or {}
    for nom, objectif in (definitions.get("objectifs_communs") or {}).items():
        if objectif.get("variable") not in indicateurs:
            rapport.ajouter(f"objectif {nom} : variable {objectif.get('variable')} absente des indicateurs du bilan")


def controler_criteres(racine: Path = RACINE) -> Rapport:
    rapport = Rapport()
    donnees = lire_criteres(racine)
    if donnees is None:
        rapport.ajouter(f"critères : {CHEMIN_CRITERES} absent")
        return rapport
    validateur = charger_schema("criteres", racine)
    erreurs = list(validateur.iter_errors(donnees))
    for err in erreurs:
        lieu = "/".join(str(p) for p in err.absolute_path)
        rapport.ajouter(f"critères {lieu} : {err.message}")
    if erreurs:
        return rapport
    ids = [c["id"] for c in donnees["criteres"]]
    for ident in sorted({i for i in ids if ids.count(i) > 1}):
        rapport.ajouter(f"critères : {ident} en double")
    for ident in CRITERES_DESIGN:
        if ident not in ids:
            rapport.ajouter(f"critères : {ident} (design §13) absent")
    ids_abus = [a["id"] for a in donnees["abus"]]
    for ident in ABUS_DESIGN:
        if ident not in ids_abus:
            rapport.ajouter(f"critères : abus {ident} (design §13.3) absent")
    controler_publication(donnees, rapport)
    controler_priorite(donnees, rapport)
    controler_mesurabilite(donnees, rapport)
    return rapport


def controler_equilibrage(racine: Path = RACINE) -> Rapport:
    rapport = Rapport()
    chemin = racine / CHEMIN_EQUILIBRAGE
    if not chemin.exists():
        return rapport
    validateur = charger_schema("parametre", racine)
    vus: set[str] = set()
    for p in lire_yaml_liste(chemin):
        ident = p.get("id", "?")
        for err in validateur.iter_errors(p):
            rapport.ajouter(f"équilibrage {ident} : {err.message}")
        if ident in vus:
            rapport.ajouter(f"équilibrage {ident} : identifiant en double")
        vus.add(ident)
        if p.get("nature") != "jeu":
            rapport.ajouter(f"équilibrage {ident} : un paramètre d'équilibrage a la nature jeu")
        if p.get("statut") not in {"hypothese_de_jeu", "source"}:
            rapport.ajouter(f"équilibrage {ident} : statut hypothese_de_jeu ou source attendu")
        try:
            if not (p["basse"] <= p["centrale"] <= p["haute"]):
                rapport.ajouter(f"équilibrage {ident} : il faut basse ≤ centrale ≤ haute")
        except (KeyError, TypeError):
            pass
    return rapport


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--empreinte", action="store_true", help="afficher l'empreinte du contenu actuel")
    args = parser.parse_args(argv)
    if args.empreinte:
        donnees = lire_criteres()
        if donnees is None:
            print(f"{CHEMIN_CRITERES} absent")
            return 1
        print(empreinte(donnees))
        return 0
    erreurs = controler_criteres().erreurs + controler_equilibrage().erreurs
    for e in erreurs:
        print(f"ERREUR {e}")
    print(f"check_criteres : {len(erreurs)} erreur(s)")
    return 1 if erreurs else 0


if __name__ == "__main__":
    sys.exit(main())
