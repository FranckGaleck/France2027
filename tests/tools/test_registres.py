"""Tests des contrôles de registres, sur des dépôts miniatures construits dans tmp_path."""

import shutil
from pathlib import Path

import yaml
from registres import (
    RACINE,
    controler_episodes,
    controler_parametres,
    controler_sources,
    controler_tracabilite,
)


def depot(tmp_path: Path) -> Path:
    shutil.copytree(RACINE / "schemas", tmp_path / "schemas")
    for d in ("sources", "params/registre", "validation/episodes", "docs/mecanismes", "engine/src"):
        (tmp_path / d).mkdir(parents=True)
    return tmp_path


def ecrire(chemin: Path, donnees) -> None:
    chemin.write_text(yaml.safe_dump(donnees, allow_unicode=True), encoding="utf-8")


SOURCE_OK = {
    "id": "etude-a",
    "titre": "Étude A",
    "url": "https://exemple.org/a",
    "type": "article",
    "statut": "verifiee",
    "verifie_par": "verificateur-sources",
    "verifie_le": "2027-01-10",
}
PARAM_OK = {
    "id": "fiscal.exemple.taux",
    "libelle": "Taux d'exemple",
    "unite": "part",
    "centrale": 0.2,
    "basse": 0.1,
    "haute": 0.3,
    "distribution": "triangulaire",
    "domaine_validite": "petites variations",
    "statut": "source",
    "sources": [{"id": "etude-a", "page": "tableau 2"}],
}


def test_depot_reel_sans_erreur():
    assert controler_sources().ok
    assert controler_parametres().ok
    assert controler_episodes().ok
    assert controler_tracabilite().ok


def test_parametre_valide(tmp_path):
    racine = depot(tmp_path)
    ecrire(racine / "sources/registre.yaml", [SOURCE_OK])
    ecrire(racine / "params/registre/a.yaml", [PARAM_OK])
    assert controler_parametres(racine).ok


def test_parametre_bornes_incoherentes(tmp_path):
    racine = depot(tmp_path)
    ecrire(racine / "sources/registre.yaml", [SOURCE_OK])
    ecrire(racine / "params/registre/a.yaml", [dict(PARAM_OK, centrale=0.5)])
    assert any("basse ≤ centrale ≤ haute" in e for e in controler_parametres(racine).erreurs)


def test_parametre_source_non_verifiee(tmp_path):
    racine = depot(tmp_path)
    ecrire(racine / "sources/registre.yaml", [dict(SOURCE_OK, statut="a_verifier", verifie_par=None, verifie_le=None)])
    ecrire(racine / "params/registre/a.yaml", [PARAM_OK])
    assert any("non vérifiée" in e for e in controler_parametres(racine).erreurs)


def test_parametre_sans_page(tmp_path):
    racine = depot(tmp_path)
    ecrire(racine / "sources/registre.yaml", [SOURCE_OK])
    ecrire(racine / "params/registre/a.yaml", [dict(PARAM_OK, sources=[{"id": "etude-a"}])])
    assert any("page" in e for e in controler_parametres(racine).erreurs)


def test_source_verifiee_sans_trace(tmp_path):
    racine = depot(tmp_path)
    ecrire(racine / "sources/registre.yaml", [dict(SOURCE_OK, verifie_par=None)])
    assert not controler_sources(racine).ok


def test_episode_reference_source_inconnue(tmp_path):
    racine = depot(tmp_path)
    ecrire(racine / "sources/registre.yaml", [SOURCE_OK])
    ecrire(
        racine / "validation/episodes/X.yaml",
        {
            "id": "X",
            "titre": "t",
            "grandeur": "g",
            "cible": {"statut": "a_extraire"},
            "usage": "validation",
            "jalon": 1,
            "sources": ["inconnue"],
        },
    )
    assert any("absente" in e for e in controler_episodes(racine).erreurs)


def test_mecanisme_code_sans_fiche(tmp_path):
    racine = depot(tmp_path)
    (racine / "engine/src/ir.rs").write_text('#[mecanisme("FIS-001")]\nfn ir() {}\n', encoding="utf-8")
    assert any("sans fiche" in e for e in controler_tracabilite(racine).erreurs)


def test_mecanisme_code_avec_fiche_brouillon(tmp_path):
    racine = depot(tmp_path)
    (racine / "engine/src/ir.rs").write_text('#[mecanisme("FIS-001")]\nfn ir() {}\n', encoding="utf-8")
    (racine / "docs/mecanismes/FIS-001.md").write_text("---\nid: FIS-001\nstatut: brouillon\n---\n", encoding="utf-8")
    assert any("brouillon" in e for e in controler_tracabilite(racine).erreurs)


def test_mecanisme_code_avec_fiche_validee(tmp_path):
    racine = depot(tmp_path)
    ecrire(racine / "sources/registre.yaml", [SOURCE_OK])
    ecrire(racine / "params/registre/a.yaml", [PARAM_OK])
    (racine / "engine/src/ir.rs").write_text('#[mecanisme("FIS-001")]\nfn ir() {}\n', encoding="utf-8")
    (racine / "docs/mecanismes/FIS-001.md").write_text(
        "---\nid: FIS-001\nstatut: implementee\nparametres: [fiscal.exemple.taux]\n---\n", encoding="utf-8"
    )
    assert controler_tracabilite(racine).ok
