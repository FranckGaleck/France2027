"""Dossiers du projet.

Porté d'Europe-Civilization (pipeline/core/paths.py, MIT, © Andrej Karpathy, © Mathieu Astruc et
contributeurs). Les modules lisent ces chemins par attribut (`paths.CACHE`), pour que les tests
puissent les rediriger vers un dossier temporaire.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
CACHE = DATA / "cache"  # téléchargements bruts, un dossier par source, avec manifest.json (non versionné)
INTERIM = DATA / "interim"  # intermédiaires Parquet, un dossier par source (non versionné)
JEU = DATA / "jeu"  # fichiers lus par le jeu (versionnés)
PARAMS = ROOT / "params"
CONTENU = ROOT / "content"
MECANISMES = ROOT / "docs" / "mecanismes"  # fiches : leur statut décide des champs d'étude recopiés (ADR 0003-A6)
REGISTRE_SOURCES = ROOT / "sources" / "registre.yaml"
NOMENCLATURES = ROOT / "pipeline" / "nomenclatures"
VALIDATION_DONNEES = ROOT / "validation" / "donnees"  # copies hors ligne des données de validation (versionnées)
EPISODES = ROOT / "validation" / "episodes"
PAQUETS = ROOT / "validation" / "paquets"  # paquets de validation par millésime (ADR 0005), jamais sous data/jeu
