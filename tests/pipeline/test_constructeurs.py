"""Constructeurs et leurs check() : params, territoires, carte, almanach (sans réseau)."""

import json
import shutil
from types import SimpleNamespace

import pytest
import yaml

from pipeline.build import almanach, carte, params, territoires
from pipeline.core import emprise, nomenclatures, paths
from pipeline.core.source import SourceInfo
from pipeline.core.store import dumps_jeu

PARAM = {
    "id": "fiscal.exemple.taux",
    "libelle": "Taux d'exemple",
    "unite": "part",
    "centrale": 0.2,
    "basse": 0.1,
    "haute": 0.3,
    "distribution": "triangulaire",
    "domaine_validite": "petites variations",
    "statut": "a_verifier",
    "sources": [{"id": "etude-a"}],
}


@pytest.fixture
def params_tmp(tmp_path, monkeypatch):
    for d in ("registre", "jeu"):
        (tmp_path / "params" / d).mkdir(parents=True)
    monkeypatch.setattr(paths, "PARAMS", tmp_path / "params")
    monkeypatch.setattr(paths, "MECANISMES", tmp_path / "mecanismes")
    monkeypatch.setattr(paths, "CONTENU", tmp_path / "content")
    return tmp_path / "params"


def fiche(params_tmp, ident: str, statut: str, parametres: list[str]) -> None:
    dossier = params_tmp.parent / "mecanismes"
    dossier.mkdir(exist_ok=True)
    entete = yaml.safe_dump({"id": ident, "statut": statut, "parametres": parametres})
    (dossier / f"{ident}.md").write_text(f"---\n{entete}---\n\nTexte.\n", encoding="utf-8")


def ecrire(chemin, donnees):
    chemin.write_text(yaml.safe_dump(donnees, allow_unicode=True), encoding="utf-8")


def test_params_construit_trie_nature_fichier(params_tmp, dossiers):
    ecrire(
        params_tmp / "registre" / "b.yaml",
        [
            PARAM,
            {
                **PARAM,
                "id": "a.legal.seuil",
                "nature": "legal",
                "distribution": "fixe",
                "basse": 0.2,
                "haute": 0.2,
                "millesime": 2024,
                "verifie_le": "2026-12-13",
            },
        ],
    )
    ecrire(params_tmp / "jeu" / "c.yaml", [{**PARAM, "id": "jeu.rythme", "nature": "jeu"}])
    d = params.construire()
    ids = [e["id"] for e in d["parametres"]]
    assert ids == sorted(ids) == ["a.legal.seuil", "fiscal.exemple.taux", "jeu.rythme"]
    par_id = {e["id"]: e for e in d["parametres"]}
    assert par_id["fiscal.exemple.taux"]["nature"] == "monde"  # explicite même absente du YAML
    assert par_id["fiscal.exemple.taux"]["fichier"] == "registre/b.yaml"
    assert par_id["jeu.rythme"]["fichier"] == "jeu/c.yaml"
    assert par_id["a.legal.seuil"]["verifie_le"] == "2026-12-13"
    params.build()
    assert [n for n, _ in params.check(dossiers["jeu"])] == ["OK"]
    # Un YAML modifié rend params.json périmé : le check échoue.
    ecrire(params_tmp / "jeu" / "c.yaml", [{**PARAM, "id": "jeu.rythme", "nature": "jeu", "centrale": 0.25}])
    assert any(n == "ECHEC" and "pas à jour" in m for n, m in params.check(dossiers["jeu"]))


def test_params_doublon_et_schema(params_tmp):
    ecrire(params_tmp / "registre" / "a.yaml", [PARAM])
    ecrire(params_tmp / "jeu" / "b.yaml", [PARAM])
    with pytest.raises(ValueError, match="double"):
        params.construire()
    ecrire(params_tmp / "jeu" / "b.yaml", [{**PARAM, "id": "x.y", "unite": "kg"}])
    with pytest.raises(ValueError, match="invalide"):
        params.construire()


@pytest.mark.parametrize(
    "ajout, motif",
    [
        ({"indexation": "prix"}, "indexation réservée"),
        ({"nature": "legal", "distribution": "fixe", "indexation": "smic"}, "smic"),
        ({"nature": "legal", "distribution": "fixe", "question_etude": "question_1"}, "question_etude réservé"),
        ({"distribution": "fixe", "localisation_c2": ["chomage.taux"]}, "localisation_c2 réservé"),
        ({"nature": "jeu", "question_etude": "question_1"}, "question_etude réservé"),
        ({"distribution": "fixe", "exclusion_etude": "x" * 20}, "exclusion_etude réservé"),
    ],
)
def test_params_champs_a4b_refuses(params_tmp, ajout, motif):
    ecrire(params_tmp / "registre" / "a.yaml", [{**PARAM, **ajout}])
    with pytest.raises(ValueError, match=motif):
        params.construire()


def test_params_champs_a4b_acceptes_et_schema(params_tmp):
    legal = {**PARAM, "id": "a.legal.taux", "nature": "legal", "distribution": "fixe", "indexation": "prix"}
    monde = {**PARAM, "question_etude": "elasticite_travail", "localisation_c2": ["chomage.taux", "prix.inflation"]}
    ecrire(params_tmp / "registre" / "a.yaml", [legal, monde])
    fiche(params_tmp, "TRA-009", "implementee", ["fiscal.exemple.taux"])
    d = {e["id"]: e for e in params.construire()["parametres"]}
    assert d["a.legal.taux"]["indexation"] == "prix"
    assert d["fiscal.exemple.taux"]["localisation_c2"] == ["chomage.taux", "prix.inflation"]
    # Dérivée de publication hors de V_C2, identifiant de question hors motif : refusés par le schéma.
    for mauvais in (
        {"localisation_c2": ["pib.croissance_annuelle"]},
        {"question_etude": "Q 1"},
        {"question_etude": "q1"},  # motif d'A6 : une lettre puis 2 à 63 caractères
        {"exclusion_etude": "trop court"},
        {"indexation": "x"},
    ):
        ecrire(params_tmp / "registre" / "a.yaml", [{**PARAM, **mauvais}])
        with pytest.raises(ValueError, match="invalide"):
            params.construire()


def test_params_filtre_des_champs_d_etude(params_tmp, dossiers):
    """ADR 0003-A6, point 2 : question_etude et localisation_c2 recopiés pour les seuls paramètres lus par un
    mécanisme implémenté ; exclusion_etude jamais recopié ; les deux champs s'excluent."""
    motif = "paramètre calibré sur une convention comptable, sans étude possible"
    lu = {**PARAM, "id": "a.lu", "question_etude": "question_a", "localisation_c2": ["chomage.taux"]}
    exclu = {**PARAM, "id": "b.exclu", "exclusion_etude": motif}
    non_lu = {**PARAM, "id": "c.non_lu", "question_etude": "question_c", "localisation_c2": ["prix.inflation"]}
    ecrire(params_tmp / "registre" / "a.yaml", [lu, exclu, non_lu])
    fiche(params_tmp, "TRA-009", "implementee", ["a.lu", "b.exclu"])
    fiche(params_tmp, "TRA-010", "revue", ["c.non_lu"])
    d = {e["id"]: e for e in params.construire()["parametres"]}
    assert d["a.lu"]["question_etude"] == "question_a" and d["a.lu"]["localisation_c2"] == ["chomage.taux"]
    assert "exclusion_etude" not in d["b.exclu"]
    assert not {"question_etude", "localisation_c2"} & set(d["c.non_lu"])
    params.build()
    assert [n for n, _ in params.check(dossiers["jeu"])] == ["OK"]
    # Une copie hors filtre est refusée par le check.
    p = dossiers["jeu"] / "params.json"
    brut = json.loads(p.read_text(encoding="utf-8"))
    for e in brut["parametres"]:
        if e["id"] == "c.non_lu":
            e["question_etude"] = "question_c"
        if e["id"] == "b.exclu":
            e["exclusion_etude"] = motif
    p.write_text(dumps_jeu(brut), encoding="utf-8")
    messages = [m for n, m in params.check(dossiers["jeu"]) if n == "ECHEC"]
    assert any("aucun mécanisme implémenté" in m for m in messages), messages
    assert any("jamais recopié" in m for m in messages), messages
    ecrire(params_tmp / "registre" / "a.yaml", [{**lu, "exclusion_etude": motif}])
    with pytest.raises(ValueError, match="s'excluent"):
        params.construire()


def test_params_textes_prepares(params_tmp):
    """ADR 0003-A7, point 7 : textes dont le paramètre et l'écart sont fixés, réduits à {id, cle_ordre, parametre,
    delta} ; les autres (paire de juillet 2027 aujourd'hui) n'entrent pas."""
    legal = {**PARAM, "id": "a.legal.taux", "nature": "legal", "distribution": "fixe", "basse": 0.2, "haute": 0.2}
    ecrire(params_tmp / "registre" / "a.yaml", [PARAM, legal])
    assert params.construire()["textes_prepares"] == []
    pret = {"id": "t_b", "cle_ordre": "b", "parametre": "a.legal.taux", "delta": 0.01, "intitule": "…"}
    attente = {"id": "t_a", "cle_ordre": "a", "parametres": "a_fixer_par_la_fiche"}
    (params_tmp.parent / "content" / "textes_prepares").mkdir(parents=True)
    fichier = params_tmp.parent / "content" / "textes_prepares" / "juillet.yaml"
    ecrire(fichier, {"statut": "proposition", "textes": [pret, attente]})
    assert params.construire()["textes_prepares"] == [{k: pret[k] for k in ("id", "cle_ordre", "parametre", "delta")}]
    for mauvais, motif in (
        ({"parametre": "fiscal.exemple.taux"}, "pas un paramètre légal"),
        ({"delta": -0.01}, "invalides"),
    ):
        ecrire(fichier, {"textes": [{**pret, **mauvais}]})
        with pytest.raises(ValueError, match=motif):
            params.construire()


def test_params_contraintes_tirage(params_tmp):
    """ADR 0003-A6, point 1 : {id, a, relation, b} recopiés sous contraintes_tirage, triés par id."""
    haut = {**PARAM, "id": "travail.x.haut", "centrale": 0.15, "basse": 0.1, "haute": 0.2}
    ecrire(params_tmp / "registre" / "a.yaml", [PARAM, haut])
    assert params.construire()["contraintes_tirage"] == []
    (params_tmp / "ecoles").mkdir()
    contrainte = {
        "id": "x.r1",
        "a": "fiscal.exemple.taux",
        "relation": "superieur_ou_egal",
        "b": "travail.x.haut",
        "fiche": "TRA-009",
        "statut": "hypothese_de_jeu",
        "sources": [],
        "note": "Effet mesuré de la condition sur les moyennes des deux lois.",
    }
    ecrire(params_tmp / "ecoles" / "contraintes.yaml", [{**contrainte, "id": "x.r2"}, contrainte])
    d = params.construire()
    assert list(d) == ["format", "version_format", "parametres", "contraintes_tirage", "textes_prepares"]
    assert [c["id"] for c in d["contraintes_tirage"]] == ["x.r1", "x.r2"]
    assert d["contraintes_tirage"][0] == {k: contrainte[k] for k in ("id", "a", "relation", "b")}
    for mauvais, motif in (({"relation": "egal"}, "invalide"), ({"b": "fiscal.absent"}, "pas un paramètre de P")):
        ecrire(params_tmp / "ecoles" / "contraintes.yaml", [{**contrainte, **mauvais}])
        with pytest.raises(ValueError, match=motif):
            params.construire()


def regions_synthetiques():
    """Un petit carré par région COG : métropole autour du centre de la carte, outre-mer dans les encarts."""
    out = []
    metro = [c for t in nomenclatures.territoires()["territoires"] if not t["outre_mer"] for c in t["cog_regions"]]
    for k, code in enumerate(metro):
        lon, lat = -1.0 + (k % 5) * 1.2, 44.0 + (k // 5) * 1.2
        out.append(
            {
                "code_insee": code,
                "nom": f"R{code}",
                "geometrie_geojson": json.dumps(
                    {
                        "type": "MultiPolygon",
                        "coordinates": [
                            [[[lon, lat], [lon + 1.1, lat], [lon + 1.1, lat + 1.1], [lon, lat + 1.1], [lon, lat]]]
                        ],
                    }
                ),
            }
        )
    for e in emprise.ENCARTS:
        (l0, l1), (b0, b1) = e["lon"], e["lat"]
        out.append(
            {
                "code_insee": e["cog_region"],
                "nom": e["nom"],
                "geometrie_geojson": json.dumps(
                    {"type": "MultiPolygon", "coordinates": [[[[l0, b0], [l1, b0], [l1, b1], [l0, b1], [l0, b0]]]]}
                ),
            }
        )
    return out


PAYS = [
    {
        "code": "DE",
        "code_a3": "DEU",
        "nom": "Allemagne",
        "fenetre": "europe",
        "anneaux_json": json.dumps([[[8, 47], [12, 47], [12, 52], [8, 52], [8, 47]]]),
    }
]


def test_territoires_construction_et_controles():
    nom = nomenclatures.territoires()
    ign = [{"code_insee": r["code_insee"], "nom": r["nom"]} for r in regions_synthetiques()]
    ign = [
        {**r, "nom": next((t["nom"] for t in nom["territoires"] if t["cog_regions"] == [r["code_insee"]]), r["nom"])}
        for r in ign
    ]
    d = territoires.construire(nom, ign)
    assert [t["id"] for t in d["territoires"]][-1] == "FRY"
    assert len(d["territoires"]) == 14
    with pytest.raises(ValueError, match="nom"):
        territoires.construire(nom, [{**r, "nom": "Autre"} if r["code_insee"] == "53" else r for r in ign])
    with pytest.raises(ValueError, match="COG"):
        territoires.construire(nom, ign[1:])


def test_carte_synthetique_passe_ses_controles():
    terr = nomenclatures.territoires()["territoires"]
    d = carte.construire(regions_synthetiques(), PAYS, terr)
    assert d["pays"][0]["code"] == "FR" and [p["code"] for p in d["pays"]] == ["FR", "DE"]
    tj = territoires.construire(nomenclatures.territoires(), None)
    echecs = [m for n, m in carte.verifier(d, tj) if n == "ECHEC"]
    assert not echecs, echecs
    assert len(dumps_jeu(d, compact=True).encode()) < carte.TAILLE_MAX
    # Deux constructions identiques donnent le même fichier (déterminisme).
    assert dumps_jeu(carte.construire(regions_synthetiques(), PAYS, terr), compact=True) == dumps_jeu(d, compact=True)


def test_carte_controle_detecte_une_incoherence():
    terr = nomenclatures.territoires()["territoires"]
    d = carte.construire(regions_synthetiques(), PAYS, terr)
    i = d["cases"]["pays"].index(0)
    d["cases"]["territoire"][i] = -1
    assert any(n == "ECHEC" for n, _ in carte.verifier(d, None))


def test_almanach_construction(dossiers):
    info = SourceInfo(
        id="essai",
        titre="T",
        editeur="E",
        page="https://e/",
        licence="LO 2.0",
        mention="Source : E",
        registre="dgfip-ircom-2025-revenus-2024",
        description="D",
    )
    src = SimpleNamespace(info=info, id="essai")
    man = {
        "a.zip": {"url": "https://e/a.zip", "sha256": "0" * 64, "bytes": 3, "retrieved": "2026-12-13T00:00:00+00:00"},
        "inutile.zip": {"url": "u", "sha256": "1" * 64, "bytes": 1, "retrieved": "x"},
    }
    d = almanach.construire([src], {"essai": man}, {"essai": {"millesime": "2024", "fichiers": ["a.zip"]}})
    (s,) = d["sources"]
    assert [f["chemin"] for f in s["fichiers"]] == ["a.zip"]  # seuls les fichiers utilisés sont cités
    with pytest.raises(ValueError, match="manifeste"):
        almanach.construire([src], {"essai": {}}, {"essai": {"millesime": "2024", "fichiers": ["a.zip"]}})


def test_fichiers_versionnes_passent_leurs_controles(dossiers):
    """data/jeu/ versionné, contrôlé sans cache ni intermédiaires (comme en CI). La fraîcheur de params.json
    par rapport aux YAML est contrôlée par `make data-check`, pas ici."""
    for nom in ("territoires.json", "carte.json", "sources.json"):
        shutil.copy(paths.ROOT / "data" / "jeu" / nom, dossiers["jeu"] / nom)
    for mod in (territoires, carte, almanach):
        resultats = mod.check(dossiers["jeu"])
        assert not [m for n, m in resultats if n == "ECHEC"], resultats
        assert any(n == "OK" for n, _ in resultats)
