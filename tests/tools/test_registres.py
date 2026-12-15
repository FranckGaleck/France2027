"""Tests des contrôles de registres, sur des dépôts miniatures construits dans tmp_path."""

import shutil
from pathlib import Path

import yaml
from registres import (
    RACINE,
    annotations,
    charger_parametres,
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


# --- Paramètres légaux et millésime (ADR 0003) ---

PARAM_LEGAL = {
    "id": "fiscal.ir.exemple.seuil",
    "libelle": "Seuil d'exemple du barème",
    "unite": "euros",
    "centrale": 11000,
    "basse": 11000,
    "haute": 11000,
    "distribution": "fixe",
    "domaine_validite": "législation du millésime",
    "statut": "source",
    "nature": "legal",
    "millesime": 2025,
    "sources": [{"id": "etude-a", "page": "article 2"}],
}


def test_parametre_legal_valide(tmp_path):
    racine = depot(tmp_path)
    ecrire(racine / "sources/registre.yaml", [SOURCE_OK])
    ecrire(racine / "params/registre/a.yaml", [PARAM_LEGAL])
    assert controler_parametres(racine).ok


def test_parametre_legal_sans_millesime(tmp_path):
    racine = depot(tmp_path)
    ecrire(racine / "sources/registre.yaml", [SOURCE_OK])
    sans = {k: v for k, v in PARAM_LEGAL.items() if k != "millesime"}
    ecrire(racine / "params/registre/a.yaml", [sans])
    assert any("millesime" in e for e in controler_parametres(racine).erreurs)
    ecrire(racine / "params/registre/a.yaml", [dict(sans, date_effet="2026-01-01")])
    assert controler_parametres(racine).ok


def test_parametre_legal_incertain(tmp_path):
    racine = depot(tmp_path)
    ecrire(racine / "sources/registre.yaml", [SOURCE_OK])
    ecrire(racine / "params/registre/a.yaml", [dict(PARAM_LEGAL, haute=12000, distribution="triangulaire")])
    erreurs = controler_parametres(racine).erreurs
    assert any("distribution fixe" in e for e in erreurs)
    assert any("basse = centrale = haute" in e for e in erreurs)


def test_unites_du_co2_au_schema(tmp_path):
    """ADR 0003-A6, point 3 : tonnes_co2 et euros_par_tonne_co2 acceptées par le schéma (lues par le moteur à C1-4)."""
    racine = depot(tmp_path)
    ecrire(racine / "sources/registre.yaml", [SOURCE_OK])
    taux = dict(PARAM_LEGAL, id="fiscal.energie.exemple.taux", unite="euros_par_tonne_co2", centrale=10.0)
    taux.update(basse=10.0, haute=10.0)
    ecrire(racine / "params/registre/a.yaml", [taux, dict(PARAM_OK, unite="tonnes_co2")])
    assert controler_parametres(racine).ok


def test_parametre_unite_inconnue(tmp_path):
    racine = depot(tmp_path)
    ecrire(racine / "sources/registre.yaml", [SOURCE_OK])
    ecrire(racine / "params/registre/a.yaml", [dict(PARAM_OK, unite="euros_par_lune")])
    assert not controler_parametres(racine).ok


# --- Épisodes : références avec page, gel et non-circularité (ADR 0002 décision 3, ADR 0003) ---

SOURCE_B = dict(SOURCE_OK, id="stat-b", titre="Statistiques B")
SOURCE_C = dict(SOURCE_OK, id="stat-c", titre="Statistiques C")

EPISODE_GELE = {
    "id": "IR-X",
    "titre": "Recettes d'exemple",
    "grandeur": "Droits simples",
    "definition": "Droits simples issus du barème, après quotient et décote, avant réductions et crédits.",
    "millesime": 2024,
    "cible": {"statut": "extraite", "basse": 97.0, "haute": 103.0, "unite": "Md€"},
    "usage": "calibrage",
    "jalon": 0,
    "sources": [{"id": "etude-a", "tableau": "T1"}],
    "marges_calage": [
        {"id": "foyers_par_tranche_rfr", "grandeur": "Foyers par tranche", "source": {"id": "stat-b", "tableau": "T3"}}
    ],
    "temoins": [{"id": "foyers_imposables", "grandeur": "Foyers imposables", "source": {"id": "stat-c", "page": "12"}}],
    "gele_le": "2026-12-14",
}


def ecrire_episode(racine: Path, episode: dict) -> None:
    ecrire(racine / "sources/registre.yaml", [SOURCE_OK, SOURCE_B, SOURCE_C])
    ecrire(racine / "validation/episodes/IR-X.yaml", episode)


def test_episode_gele_valide(tmp_path):
    racine = depot(tmp_path)
    ecrire_episode(racine, EPISODE_GELE)
    assert controler_episodes(racine).ok


def test_episode_reference_objet_inconnue(tmp_path):
    racine = depot(tmp_path)
    ecrire_episode(racine, dict(EPISODE_GELE, sources=[{"id": "inconnue", "page": "3"}]))
    assert any("inconnue absente" in e for e in controler_episodes(racine).erreurs)


def test_episode_calibrage_extrait_non_gele(tmp_path):
    racine = depot(tmp_path)
    incomplet = {k: v for k, v in EPISODE_GELE.items() if k not in {"marges_calage", "temoins", "gele_le"}}
    ecrire_episode(racine, incomplet)
    erreurs = controler_episodes(racine).erreurs
    assert any("marges_calage" in e for e in erreurs)
    assert any("témoin" in e for e in erreurs)
    assert any("gele_le" in e for e in erreurs)


def test_episode_strict_seulement_au_jalon_courant(tmp_path):
    racine = depot(tmp_path)
    incomplet = {k: v for k, v in EPISODE_GELE.items() if k not in {"marges_calage", "temoins", "gele_le"}}
    ecrire_episode(racine, dict(incomplet, jalon=1))
    assert controler_episodes(racine).ok
    (racine / "validation/jalon_courant.yaml").write_text("jalon_courant: 1\n", encoding="utf-8")
    assert not controler_episodes(racine).ok


def test_episode_source_sans_page(tmp_path):
    racine = depot(tmp_path)
    ecrire_episode(racine, dict(EPISODE_GELE, sources=["etude-a"]))
    assert any("page ou tableau manquant" in e for e in controler_episodes(racine).erreurs)


def test_episode_marge_sur_tableau_de_la_cible(tmp_path):
    racine = depot(tmp_path)
    marge = {"id": "recettes", "grandeur": "Recettes", "source": {"id": "etude-a", "tableau": "T1"}}
    ecrire_episode(racine, dict(EPISODE_GELE, marges_calage=[marge]))
    assert any("tableau de la cible" in e for e in controler_episodes(racine).erreurs)


def test_episode_temoin_dans_les_marges(tmp_path):
    racine = depot(tmp_path)
    temoin = {"id": "foyers_par_tranche_rfr", "grandeur": "Foyers", "source": {"id": "stat-b", "tableau": "T3"}}
    ecrire_episode(racine, dict(EPISODE_GELE, temoins=[temoin]))
    erreurs = controler_episodes(racine).erreurs
    assert any("figure aussi dans les marges" in e for e in erreurs)
    assert any("tableau de calage" in e for e in erreurs)


def test_episode_source_non_verifiee_en_mode_strict(tmp_path):
    racine = depot(tmp_path)
    ecrire(
        racine / "sources/registre.yaml",
        [SOURCE_OK, dict(SOURCE_B, statut="a_verifier", verifie_par=None, verifie_le=None), SOURCE_C],
    )
    ecrire(racine / "validation/episodes/IR-X.yaml", EPISODE_GELE)
    assert any("non vérifiée" in e for e in controler_episodes(racine).erreurs)


def test_annotations_ignore_dossiers_generes(tmp_path):
    racine = depot(tmp_path)
    ligne = '#[mecanisme("FIS-001")]\n'
    (racine / "engine/src/lib.rs").write_text(ligne, encoding="utf-8")
    for exclu in ("engine/target/debug", "web/src/node_modules/x", "web/src/moteur/pkg"):
        (racine / exclu).mkdir(parents=True)
        (racine / exclu / "bruit.rs").write_text('#[mecanisme("ZZZ-999")]\n', encoding="utf-8")
    trouvees = annotations(racine)
    assert set(trouvees) == {"FIS-001"}


def _param_jeu(ident: str, nature: str | None = "jeu") -> dict:
    p = dict(PARAM_OK, id=ident, statut="hypothese_de_jeu", sources=[])
    if nature:
        p["nature"] = nature
    return p


def test_parametres_lit_registre_et_jeu(tmp_path):
    racine = depot(tmp_path)
    (racine / "params/jeu").mkdir()
    ecrire(racine / "sources/registre.yaml", [SOURCE_OK])
    ecrire(racine / "params/registre/a.yaml", [PARAM_OK])
    ecrire(racine / "params/jeu/b.yaml", [_param_jeu("jeu.exemple.seuil")])
    assert {p["id"] for _, p in charger_parametres(racine)} == {"fiscal.exemple.taux", "jeu.exemple.seuil"}
    assert controler_parametres(racine).ok


def test_parametre_doublon_entre_dossiers(tmp_path):
    racine = depot(tmp_path)
    (racine / "params/jeu").mkdir()
    ecrire(racine / "params/registre/a.yaml", [PARAM_OK])
    ecrire(racine / "params/jeu/b.yaml", [_param_jeu(PARAM_OK["id"])])
    assert any("présent dans params/registre et params/jeu" in e for e in controler_parametres(racine).erreurs)


def test_parametre_jeu_nature_incoherente(tmp_path):
    racine = depot(tmp_path)
    (racine / "params/jeu").mkdir()
    ecrire(racine / "params/jeu/b.yaml", [_param_jeu("jeu.exemple.a", nature="monde")])
    ecrire(racine / "params/registre/c.yaml", [_param_jeu("jeu.exemple.b")])
    erreurs = controler_parametres(racine).erreurs
    assert any("params/jeu est de nature jeu" in e for e in erreurs)
    assert any("vit dans params/jeu" in e for e in erreurs)


def test_episode_bloquant_des_et_livraisons(tmp_path):
    racine = depot(tmp_path)
    ecrire_episode(racine, dict(EPISODE_GELE, bloquant_des="J1-C5"))
    assert controler_episodes(racine).ok
    ecrire_episode(racine, dict(EPISODE_GELE, bloquant_des="bloc 5"))
    assert not controler_episodes(racine).ok
    ecrire_episode(racine, EPISODE_GELE)
    texte = "jalon_courant: 0\nlivraisons: [J1-0, mauvais]\n"
    (racine / "validation/jalon_courant.yaml").write_text(texte, encoding="utf-8")
    assert any("mauvais" in e for e in controler_episodes(racine).erreurs)


# --- Séries de longueur variable et dossiers de millésime (ADR 0005, point 2 ; A1, point 2 ; test 10) ---


def _tranche(k: int, champ: str, millesime: int = 2024, serie: bool = True) -> dict:
    p = dict(
        PARAM_LEGAL,
        id=f"fiscal.ir.bareme.tranche_{k}.{champ}",
        libelle=f"Barème, tranche {k}, {champ}",
        unite="part" if champ == "taux" else "euros",
        centrale=0.1 * k,
        basse=0.1 * k,
        haute=0.1 * k,
        millesime=millesime,
    )
    if serie:
        p["serie"] = f"fiscal.ir.bareme.tranche_<k>.{champ}"
    return p


def _bareme(n: int, millesime: int = 2024) -> list[dict]:
    return [_tranche(k, c, millesime) for k in range(1, n + 1) for c in ("seuil", "taux")]


def _depot_series(tmp_path: Path, registre: list[dict], millesime: list[dict] | None = None, a: int = 2012) -> Path:
    racine = depot(tmp_path)
    ecrire(racine / "sources/registre.yaml", [SOURCE_OK])
    ecrire(racine / "params/registre/a.yaml", registre)
    if millesime is not None:
        (racine / f"params/millesimes/{a}").mkdir(parents=True)
        ecrire(racine / f"params/millesimes/{a}/a.yaml", millesime)
    return racine


def test_series_du_registre_valides(tmp_path):
    rapport = controler_parametres(_depot_series(tmp_path, _bareme(5) + [PARAM_LEGAL]))
    assert rapport.ok, rapport.erreurs


def test_serie_a_trou_refusee(tmp_path):
    registre = [p for p in _bareme(5) if p["id"] != "fiscal.ir.bareme.tranche_3.taux"]
    registre = [p for p in registre if "tranche_3.seuil" not in p["id"]]
    erreurs = controler_parametres(_depot_series(tmp_path, registre)).erreurs
    assert any("sans trou ni doublon" in e for e in erreurs), erreurs


def test_series_d_une_famille_de_longueurs_differentes_refusees(tmp_path):
    registre = _bareme(5) + [_tranche(6, "taux")]
    erreurs = controler_parametres(_depot_series(tmp_path, registre)).erreurs
    assert any("longueurs différentes" in e for e in erreurs), erreurs


def test_identifiant_de_serie_sans_champ_serie_refuse(tmp_path):
    registre = _bareme(4) + [_tranche(5, "seuil", serie=False), _tranche(5, "taux")]
    erreurs = controler_parametres(_depot_series(tmp_path, registre)).erreurs
    assert any("sans porter serie" in e for e in erreurs), erreurs


def test_modele_sans_jeton_ou_identifiant_hors_modele_refuse(tmp_path):
    sans_jeton = dict(_tranche(1, "taux"), serie="fiscal.ir.bareme.tranche_1.taux")
    erreurs = controler_parametres(_depot_series(tmp_path / "a", [sans_jeton])).erreurs
    assert any("doit contenir une fois <k>" in e for e in erreurs), erreurs
    assert any("does not match" in e and "<k>" in e for e in erreurs), erreurs
    hors_modele = dict(_tranche(1, "taux"), serie="fiscal.ir.bareme.palier_<k>.taux")
    erreurs = controler_parametres(_depot_series(tmp_path / "b", [hors_modele])).erreurs
    assert any("ne correspond pas au modèle" in e for e in erreurs), erreurs


def test_serie_reservee_aux_parametres_legaux(tmp_path):
    monde = dict(PARAM_OK, id="macro.x.tranche_1.taux", serie="macro.x.tranche_<k>.taux")
    erreurs = controler_parametres(_depot_series(tmp_path, [monde])).erreurs
    assert any("réservée aux paramètres légaux" in e for e in erreurs), erreurs


def test_millesime_a_six_tranches_contre_registre_a_cinq_accepte(tmp_path):
    racine = _depot_series(tmp_path, _bareme(5) + [PARAM_LEGAL], _bareme(6, 2012) + [dict(PARAM_LEGAL, millesime=2012)])
    rapport = controler_parametres(racine)
    assert rapport.ok, rapport.erreurs
    assert not rapport.avertissements


def test_millesime_identifiant_hors_serie_en_plus_refuse(tmp_path):
    en_plus = dict(PARAM_LEGAL, id="fiscal.exemple.autre", millesime=2012)
    millesime = _bareme(5, 2012) + [dict(PARAM_LEGAL, millesime=2012), en_plus]
    erreurs = controler_parametres(_depot_series(tmp_path, _bareme(5) + [PARAM_LEGAL], millesime)).erreurs
    assert any("fiscal.exemple.autre absent des paramètres légaux du registre" in e for e in erreurs), erreurs


def test_millesime_identifiant_en_moins_avertit_puis_refuse_quand_le_paquet_existe(tmp_path):
    racine = _depot_series(tmp_path, _bareme(5) + [PARAM_LEGAL], _bareme(5, 2012))
    rapport = controler_parametres(racine)
    assert rapport.ok and any("en préparation" in a for a in rapport.avertissements), rapport.avertissements
    paquet = racine / "validation/paquets/2012/params.json"
    paquet.parent.mkdir(parents=True)
    paquet.write_text("{}", encoding="utf-8")
    erreurs = controler_parametres(racine).erreurs
    assert any("doit être complet" in e for e in erreurs), erreurs


def test_millesime_serie_non_declaree_au_registre_refusee(tmp_path):
    sans_serie = [_tranche(k, c, serie=False) for k in range(1, 6) for c in ("seuil", "taux")]
    erreurs = controler_parametres(_depot_series(tmp_path, sans_serie, _bareme(5, 2012))).erreurs
    assert any("non déclarée au registre" in e for e in erreurs), erreurs


def test_millesime_regles_1_et_2(tmp_path):
    autre_annee = dict(PARAM_LEGAL, millesime=2020)
    monde = dict(PARAM_OK, millesime=2012)
    racine = _depot_series(tmp_path, [PARAM_LEGAL], [autre_annee, autre_annee, monde])
    erreurs = controler_parametres(racine).erreurs
    assert any("millesime 2020 ≠ dossier 2012" in e for e in erreurs), erreurs
    assert any("en double dans le dossier" in e for e in erreurs), erreurs
    assert any("que des paramètres légaux" in e for e in erreurs), erreurs


# --- Champs d'étude (ADR 0003-A6, point 2, contrôle 1) ---

MOTIF_EXCLUSION = "paramètre calibré sur une convention comptable, sans étude possible"


def _depot_etude(tmp_path: Path, parametre: dict, statut_fiche: str = "implementee") -> Path:
    racine = depot(tmp_path)
    ecrire(racine / "sources/registre.yaml", [SOURCE_OK])
    ecrire(racine / "params/registre/a.yaml", [parametre])
    (racine / "docs/mecanismes/TRA-009.md").write_text(
        f"---\nid: TRA-009\nstatut: {statut_fiche}\nparametres: [{parametre['id']}]\n---\n\nTexte.\n",
        encoding="utf-8",
    )
    return racine


def test_parametre_de_p_lu_par_un_mecanisme_implemente_sans_champ_d_etude(tmp_path):
    erreurs = controler_parametres(_depot_etude(tmp_path, PARAM_OK)).erreurs
    assert any("exactement un champ" in e for e in erreurs), erreurs
    assert controler_parametres(_depot_etude(tmp_path / "b", PARAM_OK, "revue")).ok


def test_parametre_de_p_lu_avec_question_ou_exclusion(tmp_path):
    for i, champ in enumerate(({"question_etude": "question_a"}, {"exclusion_etude": MOTIF_EXCLUSION})):
        rapport = controler_parametres(_depot_etude(tmp_path / str(i), dict(PARAM_OK, **champ)))
        assert rapport.ok, rapport.erreurs


def test_question_et_exclusion_s_excluent(tmp_path):
    p = dict(PARAM_OK, question_etude="question_a", exclusion_etude=MOTIF_EXCLUSION)
    erreurs = controler_parametres(_depot_etude(tmp_path, p, "revue")).erreurs
    assert any("s'excluent" in e for e in erreurs), erreurs


def test_champs_d_etude_hors_de_p_refuses(tmp_path):
    p = dict(PARAM_LEGAL, exclusion_etude=MOTIF_EXCLUSION)
    erreurs = controler_parametres(_depot_etude(tmp_path, p, "revue")).erreurs
    assert any("exclusion_etude réservé aux paramètres de P" in e for e in erreurs), erreurs
