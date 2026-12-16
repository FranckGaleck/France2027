"""Contrôles textuels de l'aveuglement des conseillers et des robots (ADR 0003-A4a, point 4 ; A4b, point 8).

Cargo unifie les fonctionnalités dans un même build : le compilateur ne peut pas imposer seul ces règles.

Règles vérifiées :
- sous `engine/crates/conseil/` : aucun emploi des noms `Graine` ni `tirage_indexe` (mots entiers). Les
  conseillers ne voient que la clé dérivée (`CleConseillers`) et tirent par `tirage_conseillers` ;
- sous `playtest/robots/` (et `playtest/bots/`, l'ancien nom du dossier) : aucune création de `Partie`, aucun
  import du module du moteur (`france2027_moteur`), aucun appel d'un accès de test (`acces_test`). Le robot reçoit
  le JSON de `vue_joueur` et rend des commandes ; c'est le harnais qui tient la `Partie`.

Usage : `python tools/check_aveuglement.py`.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from registres import RACINE, Rapport

DOSSIER_CONSEIL = Path("engine") / "crates" / "conseil"
DOSSIERS_ROBOTS = (Path("playtest") / "robots", Path("playtest") / "bots")
SUFFIXES_ROBOTS = {".py", ".ts", ".js", ".mjs"}

INTERDITS_CONSEIL = [
    (re.compile(r"\bGraine\b"), "Graine : les conseillers ne voient que la clé dérivée (A4b, point 8)"),
    (
        re.compile(r"\btirage_indexe\b"),
        "tirage_indexe : réservé au côté réel, les conseillers tirent par tirage_conseillers (A4b, point 8)",
    ),
]

INTERDITS_ROBOTS = [
    (re.compile(r"\bPartie\s*\("), "création d'une Partie : c'est le harnais qui la tient (A4b, point 8)"),
    (
        re.compile(r"\bPartie\s*\.\s*(charger|rejouer)\b"),
        "création d'une Partie par chargement ou rejeu (A4b, point 8)",
    ),
    (re.compile(r"\bnew\s+Partie\b"), "création d'une Partie : c'est le harnais qui la tient (A4b, point 8)"),
    (re.compile(r"\bfrance2027_moteur\b"), "import du module du moteur (A4b, point 8)"),
    (re.compile(r"\bacces_test"), "accès de test au monde caché (A4a, point 4)"),
]


def _controler(fichier: Path, racine: Path, interdits: list, rapport: Rapport) -> None:
    try:
        texte = fichier.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return
    for numero, ligne in enumerate(texte.splitlines(), start=1):
        for motif, raison in interdits:
            if motif.search(ligne):
                rapport.ajouter(f"{fichier.relative_to(racine)}:{numero} : {raison}")


def controler_aveuglement(racine: Path = RACINE) -> Rapport:
    rapport = Rapport()
    conseil = racine / DOSSIER_CONSEIL
    if conseil.is_dir():
        for fichier in sorted(conseil.rglob("*")):
            if fichier.is_file() and fichier.suffix in {".rs", ".toml"}:
                _controler(fichier, racine, INTERDITS_CONSEIL, rapport)
    for dossier in DOSSIERS_ROBOTS:
        chemin = racine / dossier
        if not chemin.is_dir():
            continue
        for fichier in sorted(chemin.rglob("*")):
            if fichier.is_file() and fichier.suffix in SUFFIXES_ROBOTS:
                _controler(fichier, racine, INTERDITS_ROBOTS, rapport)
    return rapport


def main() -> int:
    rapport = controler_aveuglement()
    for e in rapport.erreurs:
        print(f"ERREUR {e}")
    if not rapport.ok:
        return 1
    print("Aveuglement : conseillers sans graine ni tirage réel ; robots sans Partie ni module du moteur.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
