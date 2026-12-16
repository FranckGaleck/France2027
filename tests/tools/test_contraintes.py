"""Contrôles de params/ecoles/contraintes.yaml (ADR 0003-A6, points 1 et 6), sur des dépôts miniatures."""

import shutil
from pathlib import Path

import pytest
import yaml
from registres import (
    RACINE,
    charger_contraintes,
    charger_parametres,
    controler_contraintes,
    probabilite_acceptation,
    probabilite_superieur,
)

SOURCE = {
    "id": "etude-a",
    "titre": "Étude A",
    "url": "https://exemple.org/a",
    "type": "article",
    "statut": "verifiee",
    "verifie_par": "verificateur-sources",
    "verifie_le": "2027-01-10",
}


def _param(ident: str, centrale: float, basse: float, haute: float, **autres) -> dict:
    return {
        "id": ident,
        "libelle": f"Paramètre {ident}",
        "unite": "sans_dimension",
        "centrale": centrale,
        "basse": basse,
        "haute": haute,
        "distribution": "triangulaire",
        "domaine_validite": "petites variations",
        "statut": "hypothese_de_jeu",
        "sources": [],
        **autres,
    }


BAS = _param("travail.x.bas", 0.68, 0.30, 1.00)
HAUT = _param("travail.x.haut", 0.33, 0.15, 0.50)
CONTRAINTE = {
    "id": "x.r1",
    "a": "travail.x.bas",
    "relation": "superieur_ou_egal",
    "b": "travail.x.haut",
    "fiche": "TRA-009",
    "statut": "source",
    "sources": [{"id": "etude-a", "page": "p. 47"}],
    "note": "Effet mesuré de la condition sur les moyennes des deux lois.",
}
FICHE = "---\nid: TRA-009\nstatut: revue\nparametres: [travail.x.bas, travail.x.haut]\n---\n\nTexte.\n"


def ecrire(chemin: Path, donnees) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(yaml.safe_dump(donnees, allow_unicode=True), encoding="utf-8")


def depot(tmp_path: Path, contraintes: list[dict], params: list[dict] | None = None) -> Path:
    shutil.copytree(RACINE / "schemas", tmp_path / "schemas")
    ecrire(tmp_path / "sources/registre.yaml", [SOURCE])
    ecrire(tmp_path / "params/registre/a.yaml", params if params is not None else [BAS, HAUT])
    ecrire(tmp_path / "params/ecoles/contraintes.yaml", contraintes)
    (tmp_path / "docs/mecanismes").mkdir(parents=True)
    (tmp_path / "docs/mecanismes/TRA-009.md").write_text(FICHE, encoding="utf-8")
    return tmp_path


def test_contrainte_valide(tmp_path):
    rapport = controler_contraintes(depot(tmp_path, [CONTRAINTE]))
    assert rapport.ok, rapport.erreurs


def test_depot_reel_tra001_r1():
    assert controler_contraintes().ok
    contraintes = charger_contraintes()
    assert [(c["a"], c["relation"], c["b"]) for c in contraintes] == [
        (
            "travail.cout.elasticite_emploi_bas_salaires",
            "superieur_ou_egal",
            "travail.cout.elasticite_emploi_hauts_salaires",
        )
    ]
    lois = {p["id"]: p for _, p in charger_parametres()}
    # Mesure d'econometre (C1-recalage-et-tirages.md, § 3) : 1,7 % des paires rejetées.
    assert 0.980 < probabilite_acceptation(contraintes, lois) < 0.986


def test_quadrature_exacte_sur_cas_connus():
    u = {"distribution": "uniforme", "basse": 0.0, "centrale": 0.5, "haute": 1.0}
    assert probabilite_superieur(u, u) == pytest.approx(0.5, abs=1e-9)
    t = {"distribution": "triangulaire", "basse": 0.0, "centrale": 0.5, "haute": 1.0}
    assert probabilite_superieur(t, t) == pytest.approx(0.5, abs=1e-9)
    haut = {"distribution": "uniforme", "basse": 2.0, "centrale": 2.5, "haute": 3.0}
    assert probabilite_superieur(haut, u) == pytest.approx(1.0, abs=1e-12)
    assert probabilite_superieur(u, haut) == pytest.approx(0.0, abs=1e-12)
    # U(0, 1) contre U(0,5 ; 1,5) : P(X ≥ Y) = 1/8.
    decale = {"distribution": "uniforme", "basse": 0.5, "centrale": 1.0, "haute": 1.5}
    assert probabilite_superieur(u, decale) == pytest.approx(0.125, abs=1e-9)


@pytest.mark.parametrize(
    "contrainte, params, motif",
    [
        (CONTRAINTE, [_param("travail.x.bas", 0.30, 0.10, 1.00), HAUT], "centrales violent"),
        (CONTRAINTE, [_param("travail.x.bas", 0.34, 0.00, 0.36), HAUT], "probabilité d'acceptation"),
        (CONTRAINTE, [dict(BAS, distribution="fixe", basse=0.68, haute=0.68), HAUT], "n'est pas un paramètre de P"),
        (CONTRAINTE, [dict(BAS, nature="jeu"), HAUT], "n'est pas un paramètre de P"),
        (dict(CONTRAINTE, b="travail.x.absent"), [BAS, HAUT], "n'est pas un paramètre de P"),
        (CONTRAINTE, [dict(BAS, unite="part"), HAUT], "unités différentes"),
        (dict(CONTRAINTE, b="travail.x.bas"), [BAS, HAUT], "identiques"),
        (dict(CONTRAINTE, relation="inferieur"), [BAS, HAUT], "superieur_ou_egal"),
        (dict(CONTRAINTE, fiche="TRA-404"), [BAS, HAUT], "fiche TRA-404 absente"),
        (dict(CONTRAINTE, sources=[{"id": "inconnue", "page": "p. 1"}]), [BAS, HAUT], "absente du registre"),
    ],
)
def test_contrainte_refusee(tmp_path, contrainte, params, motif):
    erreurs = controler_contraintes(depot(tmp_path, [contrainte], params)).erreurs
    assert any(motif in e for e in erreurs), erreurs


def test_fiche_qui_ne_liste_pas_les_parametres(tmp_path):
    racine = depot(tmp_path, [CONTRAINTE])
    (racine / "docs/mecanismes/TRA-009.md").write_text(FICHE.replace("travail.x.haut", "travail.x.autre"))
    assert any("ne liste pas" in e for e in controler_contraintes(racine).erreurs)


def test_identifiant_en_double(tmp_path):
    erreurs = controler_contraintes(depot(tmp_path, [CONTRAINTE, CONTRAINTE])).erreurs
    assert any("en double" in e for e in erreurs), erreurs
