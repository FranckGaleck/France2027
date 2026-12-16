"""Contrôle des messages de commit (`tools/check_commits.py`), sans réseau."""

import subprocess

import pytest

from tools import check_commits as cc

VALIDES = [
    "feat(moteur): FIS-001 en entiers exacts",
    "chore(ci): exiger le moteur dans le job web",
    "fix(carte): précision des écarts, légende",
    "perf(moteur): boucle sans allocation",
    "docs(adr): consignes du J1, partie 2 (plan validé)",
    "test(determinisme): banc de 24 mois",
    "refactor(pipeline): découpage du constructeur",
]
INVALIDES = [
    "feat: sans portée",
    "ci: interdit comme type",
    "ci(web): interdit comme type",
    "feature(moteur): type inconnu",
    "Feat(moteur): majuscule",
    "feat(): portée vide",
    "feat(moteur):sans espace",
    "feat(moteur): ",
    "feat(moteur) description sans deux-points",
    "mise à jour du README",
    'Revert "feat(moteur): x"',
]


@pytest.mark.parametrize("sujet", VALIDES)
def test_sujet_valide(sujet):
    assert cc.sujet_valide(sujet)


@pytest.mark.parametrize("sujet", INVALIDES)
def test_sujet_invalide(sujet):
    assert not cc.sujet_valide(sujet)


def test_fusions_ignorees():
    assert cc.sujets_invalides(["Merge pull request #3 from x/y", "Merge branch 'main' into z"]) == []
    assert cc.sujets_invalides(["Merge pull request #3", "feat: non"]) == ["feat: non"]


def _git(depot, *args):
    subprocess.run(["git", "-C", str(depot), *args], check=True, capture_output=True)


def test_seuls_les_commits_de_la_pr_sont_controles(tmp_path, monkeypatch):
    """Un historique de base non conforme n'est pas contrôlé ; la PR (base..head) l'est, fusions exclues."""
    cmd = ["-c", "user.name=t", "-c", "user.email=t@example.org", "-c", "commit.gpgsign=false"]

    def commit(msg):
        _git(tmp_path, *cmd, "commit", "--allow-empty", "-m", msg)

    _git(tmp_path, "init", "-q", "-b", "main")
    commit("ancien message sans convention")
    _git(tmp_path, "tag", "base")
    _git(tmp_path, "checkout", "-q", "-b", "pr")
    commit("feat(moteur): bon")
    commit("chore: sans portée")
    _git(tmp_path, "checkout", "-q", "main")
    commit("autre commit de main non conforme")
    _git(tmp_path, *cmd, "merge", "--no-ff", "-q", "-m", "Merge branch 'pr'", "pr")

    monkeypatch.chdir(tmp_path)
    sujets = cc.sujets_de_la_pr("base", "pr")
    assert sujets == ["chore: sans portée", "feat(moteur): bon"]
    assert cc.sujets_invalides(sujets) == ["chore: sans portée"]
    assert cc.main(["base", "pr"]) == 1
    assert cc.sujets_de_la_pr("base", "base") == []
    assert cc.main(["base", "base"]) == 0
