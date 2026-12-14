"""Tests du contrôle textuel de l'aveuglement (tools/check_aveuglement.py ; ADR 0003-A4b, point 8)."""

from pathlib import Path

import pytest
from check_aveuglement import DOSSIER_CONSEIL, controler_aveuglement


def ecrire(racine: Path, relatif: str, texte: str) -> None:
    chemin = racine / relatif
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(texte, encoding="utf-8")


def test_depot_reel_sans_erreur():
    assert controler_aveuglement().erreurs == []


def test_depot_vide(tmp_path: Path):
    assert controler_aveuglement(tmp_path).erreurs == []


@pytest.mark.parametrize(
    "texte",
    [
        "use f27_core::{Cle, Graine};\n",
        "let g = tirage_indexe(cle, ENSEMBLE, &c);\n",
        "fn f(g: f27_core::Graine) {}\n",
    ],
)
def test_conseil_refuse_graine_et_tirage_reel(tmp_path: Path, texte: str):
    ecrire(tmp_path, f"{DOSSIER_CONSEIL}/src/ensemble.rs", texte)
    erreurs = controler_aveuglement(tmp_path).erreurs
    assert len(erreurs) == 1
    assert "ensemble.rs:1" in erreurs[0]


def test_conseil_accepte_la_cle_derivee(tmp_path: Path):
    texte = (
        "use f27_core::{CleConseillers, tirage_conseillers};\n"
        "// la graine de la partie n'est jamais vue ; GraineX et tirage_indexes ne sont pas les noms interdits\n"
        "struct GraineX; fn tirage_indexes() {}\n"
    )
    ecrire(tmp_path, f"{DOSSIER_CONSEIL}/src/ensemble.rs", texte)
    assert controler_aveuglement(tmp_path).erreurs == []


@pytest.mark.parametrize(
    "texte",
    [
        "import france2027_moteur as moteur\n",
        "from france2027_moteur import Partie\n",
        "p = Partie(menages, params, territoires, 1)\n",
        "p = moteur.Partie.charger(octets)\n",
        "monde = partie.acces_test_monde_cache()\n",
    ],
)
@pytest.mark.parametrize("dossier", ["playtest/robots", "playtest/bots"])
def test_robots_sans_partie_ni_moteur(tmp_path: Path, texte: str, dossier: str):
    ecrire(tmp_path, f"{dossier}/statu_quo.py", texte)
    assert controler_aveuglement(tmp_path).erreurs, texte


def test_robot_qui_lit_la_vue(tmp_path: Path):
    texte = "import json\n\ndef jouer(vue_json: str) -> list[dict]:\n    vue = json.loads(vue_json)\n    return []\n"
    ecrire(tmp_path, "playtest/robots/statu_quo.py", texte)
    assert controler_aveuglement(tmp_path).erreurs == []
