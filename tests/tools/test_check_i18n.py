"""Tests du contrôle des catalogues de traduction (tools/check_i18n.py, i18n_syntaxe.py, i18n_generer.py)."""

import json
import shutil
from pathlib import Path

import i18n_generer as gen
import i18n_syntaxe as syn
import pytest
import yaml
from check_i18n import controler
from registres import RACINE


@pytest.fixture
def depot(tmp_path: Path) -> Path:
    """Copie du dépôt réduite à ce que lit le contrôle, avec un catalogue d'essai riche (fr et en)."""
    shutil.copytree(RACINE / "schemas", tmp_path / "schemas")
    shutil.copytree(RACINE / "params", tmp_path / "params")
    shutil.copytree(RACINE / "content" / "i18n", tmp_path / "content" / "i18n")
    base = tmp_path / "content" / "i18n"
    ecrire(
        base / "fr" / "interface.yaml",
        {
            "langue": {"nom": "Français"},
            "sauvegardes": {"titre": "{n, plural, one {# sauvegarde} other {# sauvegardes}}"},
            "levier": {"sens": "{sens, select, hausse {une hausse} baisse {une baisse} other {aucun changement}}"},
            "parti": {"soutien": "Soutien {parti, forme, de}\u202f:\u00a0<em>{taux}</em>"},
        },
    )
    ecrire(
        base / "en" / "interface.yaml",
        {
            "langue": {"nom": "English"},
            "sauvegardes": {"titre": "{n, plural, one {# save} other {# saves}}"},
            "levier": {"sens": "{sens, select, hausse {a rise} baisse {a fall} other {no change}}"},
            "parti": {"soutien": "Support {parti, forme, de}: <em>{taux}</em>"},
        },
    )
    gen.squelette(tmp_path)
    (tmp_path / "web" / "src" / "i18n").mkdir(parents=True)
    regenerer(tmp_path)
    assert controler(tmp_path).erreurs == []
    return tmp_path


def ecrire(chemin: Path, donnees: dict) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(yaml.safe_dump(donnees, sort_keys=False, allow_unicode=True), encoding="utf-8")


def lire(chemin: Path) -> dict:
    return yaml.safe_load(chemin.read_text(encoding="utf-8"))


def regenerer(racine: Path) -> None:
    (racine / gen.DOSSIER_I18N / "fr" / "parametres.yaml").write_text(gen.texte_parametres_fr(racine), encoding="utf-8")
    (racine / gen.FICHIER_CLES).write_text(gen.texte_cles_ts(racine), encoding="utf-8")


def modifier(racine: Path, langue: str, fichier: str, f) -> None:
    chemin = racine / gen.DOSSIER_I18N / langue / fichier
    donnees = lire(chemin)
    f(donnees)
    ecrire(chemin, donnees)


def erreurs(racine: Path) -> str:
    return "\n".join(controler(racine).erreurs)


def test_depot_reel_conforme():
    assert controler(RACINE).erreurs == []


# --- parité ---------------------------------------------------------------------------------------------


def test_cle_absente_en_anglais(depot):
    modifier(depot, "en", "interface.yaml", lambda d: d["sauvegardes"].pop("titre"))
    assert "clé absente : sauvegardes.titre" in erreurs(depot)


def test_cle_en_trop_en_anglais(depot):
    modifier(depot, "en", "interface.yaml", lambda d: d.update(extra={"x": "x"}))
    assert "clé inconnue de fr : extra.x" in erreurs(depot)


def test_emplacement_manquant_ou_inconnu(depot):
    modifier(depot, "en", "interface.yaml", lambda d: d["parti"].update(soutien="Support {parti, forme, de}"))
    assert "emplacements absents de la traduction : taux" in erreurs(depot)
    modifier(depot, "en", "interface.yaml", lambda d: d["parti"].update(soutien="{parti, forme, de} {taux} {autre}"))
    assert "emplacements inconnus de fr : autre" in erreurs(depot)


def test_nature_d_emplacement_differente(depot):
    modifier(
        depot, "en", "interface.yaml", lambda d: d["parti"].update(soutien="{taux} {parti, plural, one {a} other {b}}")
    )
    assert "de nature différente" in erreurs(depot)


def test_arguments_derives_hors_parite(depot):
    modifier(
        depot,
        "fr",
        "interface.yaml",
        lambda d: d["parti"].update(soutien="{parti_elision, select, oui {l'} other {le }}{parti, forme, nom} {taux}"),
    )
    regenerer(depot)
    modifier(depot, "en", "interface.yaml", lambda d: d["parti"].update(soutien="{parti, forme, nom} {taux}"))
    assert erreurs(depot) == ""


# --- pluriel et select ----------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("message", "attendu"),
    [
        ("{n, plural, one {# sauvegarde}}", "catégorie « other » manquante"),
        ("{n, plural, other {# sauvegardes}}", "catégorie « one » manquante"),
        ("{n, plural, one {a} few {b} other {c}}", "catégorie « few » inconnue"),
        ("{s, select, a {x}}", "sans branche other"),
    ],
)
def test_pluriel_et_select(depot, message, attendu):
    modifier(depot, "fr", "interface.yaml", lambda d: d["sauvegardes"].update(titre=message))
    assert attendu in erreurs(depot)


def test_many_permis_en_francais_pas_en_anglais(depot):
    msg = "{n, plural, one {a} many {b} other {c}}"
    modifier(depot, "fr", "interface.yaml", lambda d: d["sauvegardes"].update(titre=msg))
    modifier(depot, "en", "interface.yaml", lambda d: d["sauvegardes"].update(titre=msg))
    regenerer(depot)
    texte = erreurs(depot)
    assert "en/interface.yaml" in texte and "« many » inconnue en en" in texte
    assert "fr/interface.yaml" not in texte


# --- null et état des langues ---------------------------------------------------------------------------


def test_null_permis_en_cours_refuse_publiee(depot):
    modifier(depot, "en", "interface.yaml", lambda d: d["sauvegardes"].update(titre=None))
    assert erreurs(depot) == ""
    chemin = depot / "content" / "i18n" / "langues.yaml"
    d = lire(chemin)
    d["langues"]["en"]["etat"] = "publiee"
    ecrire(chemin, d)
    assert "null interdit dans une langue publiee" in erreurs(depot)


def test_null_interdit_en_francais(depot):
    modifier(depot, "fr", "interface.yaml", lambda d: d["langue"].update(nom=None))
    assert "null interdit dans une langue publiee" in erreurs(depot)


def test_reference_obligatoire(depot):
    chemin = depot / "content" / "i18n" / "langues.yaml"
    d = lire(chemin)
    d["langues"]["fr"]["reference"] = False
    ecrire(chemin, d)
    assert "seule langue de référence" in erreurs(depot)


# --- syntaxe --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "message",
    [
        "{n, number}",
        "{d, date, short}",
        "{n, selectordinal, one {a} other {b}}",
        '<a href="x">lien</a>',
        "<em>non fermée",
        "{x",
        "x}",
        "{x, forme, inconnue}",
        "{Nom}",
    ],
)
def test_syntaxe_refusee(message):
    with pytest.raises(syn.ErreurSyntaxe):
        syn.analyser(message)


def test_syntaxe_acceptee_et_emplacements():
    noeuds = syn.analyser(
        "<strong>{n, plural, one {# fois} other {# fois}}</strong> {parti, forme, de} {s, select, a {x} other {y}} {t}"
    )
    assert syn.emplacements(noeuds) == {
        "n": {"plural"},
        "parti": {"forme"},
        "s": {"select"},
        "t": {"plain"},
    }
    assert syn.controler_message(noeuds, "fr") == []


def test_syntaxe_refusee_dans_le_depot(depot):
    modifier(depot, "fr", "interface.yaml", lambda d: d["langue"].update(nom="{n, number}"))
    assert "interdit" in erreurs(depot)


# --- typographie ----------------------------------------------------------------------------------------


@pytest.mark.parametrize("message", ["Revenu : net", "Quoi ?", "Oui ; non", "Stop !", "un « mot »", "« mot\u00a0»"])
def test_typographie_fr_espace_ordinaire_refusee(depot, message):
    modifier(depot, "fr", "interface.yaml", lambda d: d["langue"].update(nom=message))
    assert "espace ordinaire" in erreurs(depot)


@pytest.mark.parametrize(
    "message", ["Revenu\u00a0: net", "Quoi\u202f?", "«\u00a0mot\u00a0»", "{n}\u00a0: x", "Sans ponctuation"]
)
def test_typographie_fr_insecable_acceptee(depot, message):
    modifier(depot, "fr", "interface.yaml", lambda d: d["langue"].update(nom=message))
    assert "espace ordinaire" not in erreurs(depot)


def test_typographie_anglaise_libre(depot):
    modifier(depot, "en", "interface.yaml", lambda d: d["langue"].update(nom="Name: x"))
    assert erreurs(depot) == ""


def test_typographie_fr_de_remplacement():
    assert syn.typographie_fr("Taux : « x » ?") == "Taux\u00a0: «\u00a0x\u00a0»\u202f?"


# --- schémas --------------------------------------------------------------------------------------------


def test_segment_de_cle_invalide(depot):
    modifier(depot, "fr", "interface.yaml", lambda d: d.update({"Mauvaise-Cle": "x"}))
    assert "Mauvaise-Cle" in erreurs(depot)


def test_codes_d_erreur_en_majuscules_permis(depot):
    for langue, texte in (("fr", "Paquet différent"), ("en", "Different package")):
        modifier(depot, langue, "interface.yaml", lambda d, t=texte: d.update(erreurs={"PAQUET_DIFFERENT": t}))
    regenerer(depot)
    assert erreurs(depot) == ""


# --- entités --------------------------------------------------------------------------------------------


def test_entites_parite_et_champs(depot):
    modifier(depot, "fr", "entites.yaml", lambda d: d.update(territoires={"BRE": {"nom": "Bretagne", "genre": "f"}}))
    texte = erreurs(depot)
    assert "« nombre » obligatoire en fr" in texte and "« elision » obligatoire en fr" in texte
    assert "en/entites.yaml : territoires.BRE absent" in texte
    gen.squelette(depot)
    modifier(
        depot,
        "fr",
        "entites.yaml",
        lambda d: d["territoires"]["BRE"].update(nombre="s", elision=False),
    )
    gen.squelette(depot)
    assert erreurs(depot) == ""


def test_entite_inconnue_de_fr_et_nom_null_en_fr(depot):
    modifier(depot, "en", "entites.yaml", lambda d: d.update(partis={"x": {"nom": "X"}}))
    assert "partis.x inconnu de fr" in erreurs(depot)
    modifier(depot, "fr", "entites.yaml", lambda d: d.update(partis={"x": {"nom": None}}))
    assert "nom null interdit en fr" in erreurs(depot)


def test_formes_francaises():
    f = gen.formes_entite
    assert f("fr", {"nom": "Sénat", "genre": "m", "nombre": "s", "elision": False})["de"] == "du Sénat"
    assert f("fr", {"nom": "Assemblée", "genre": "f", "nombre": "s", "elision": True})["a"] == "à l'Assemblée"
    assert f("fr", {"nom": "Écologistes", "genre": "m", "nombre": "p", "elision": True})["defini"] == "les Écologistes"
    bretagne = {"nom": "Bretagne", "genre": "f", "nombre": "s", "elision": False, "formes": {"lieu": "en Bretagne"}}
    assert f("fr", bretagne)["lieu"] == "en Bretagne"
    assert f("fr", bretagne)["defini"] == "la Bretagne"
    assert f("en", {"nom": "Senate"})["de"] == "of the Senate"
    assert f("en", {"nom": None})["defini"] is None


# --- génération et fichiers à jour ----------------------------------------------------------------------


def test_fichiers_generes_perimes(depot):
    modifier(depot, "fr", "interface.yaml", lambda d: d["langue"].update(nouveau="{n, plural, one {a} other {b}}"))
    modifier(depot, "en", "interface.yaml", lambda d: d["langue"].update(nouveau="{n, plural, one {a} other {b}}"))
    assert "cles.gen.ts : périmé" in erreurs(depot)
    regenerer(depot)
    assert erreurs(depot) == ""


def test_parametres_fr_edites_a_la_main(depot):
    chemin = depot / "content" / "i18n" / "fr" / "parametres.yaml"
    chemin.write_text(chemin.read_text(encoding="utf-8").replace("Élasticité", "Elasticite", 1), encoding="utf-8")
    assert "parametres.yaml : périmé" in erreurs(depot)


def test_libelles_du_registre_dans_le_catalogue_fr():
    catalogue = gen.catalogue_parametres()["parametres"]
    assert catalogue["comportement"]["eri"]["ensemble"].startswith("Élasticité")
    assert sum(1 for _ in gen.aplatir(catalogue)) == len(gen.charger_parametres(RACINE))


def test_squelette_ajoute_les_cles_en_null(depot):
    modifier(depot, "fr", "interface.yaml", lambda d: d.update(nouveau={"cle": "Texte"}))
    modifie = gen.squelette(depot)
    assert depot / "content" / "i18n" / "en" / "interface.yaml" in modifie
    assert lire(depot / "content" / "i18n" / "en" / "interface.yaml")["nouveau"] == {"cle": None}
    assert gen.squelette(depot) == []  # idempotent


def test_squelette_cree_les_fichiers_de_textes(depot):
    ecrire(depot / "content" / "i18n" / "fr" / "textes" / "ministre.yaml", {"m_001": "Bonjour {nom}"})
    gen.squelette(depot)
    assert lire(depot / "content" / "i18n" / "en" / "textes" / "ministre.yaml") == {"m_001": None}
    assert erreurs(depot) == ""


def test_types_typescript_des_cles(depot):
    ts = gen.texte_cles_ts(depot)
    assert '"sauvegardes.titre": { readonly n: number };' in ts
    assert '"levier.sens": { readonly sens: string };' in ts
    assert '"parti.soutien": { readonly parti: Entite; readonly taux: Valeur };' in ts
    assert '"langue.nom": Record<string, never>;' in ts
    assert "export type Cle = keyof ArgsCles;" in ts


def test_pseudo_langue():
    noeuds = syn.analyser("Le parti {parti, forme, defini} a <em>{n, plural, one {# voix} other {# voix}}</em>")
    p = syn.pseudo(noeuds)
    assert p[0] == ("texte", "⟦") and p[-1][1].endswith("⟧")
    assert syn.emplacements(p) == syn.emplacements(noeuds)
    texte = "".join(n[1] for n in p if n[0] == "texte")
    assert "Le" not in texte
    assert len(texte) > len("Le parti  a ") * 1.3


def test_compilation_sans_reseau_et_avec_xx(depot):
    compile_ = gen.compiler(depot)
    assert set(compile_) == {"fr", "en", "xx"}
    assert compile_["xx"]["etat"] == "test"
    assert compile_["en"]["messages"]["parti.soutien"][0][0] == "texte"
    ecrits = gen.ecrire_compile(depot)
    assert {p.name.split(".")[0] for p in ecrits} == {"fr", "en", "xx"}
    manifeste = json.loads((depot / gen.DOSSIER_COMPILE / "manifeste.json").read_text(encoding="utf-8"))
    assert manifeste["en"]["etat"] == "en_cours"


@pytest.mark.parametrize(
    ("langue", "n", "attendu"),
    [
        ("fr", 0, "one"),
        ("fr", 1, "one"),
        ("fr", 1.5, "one"),
        ("fr", 2, "other"),
        ("fr", 1_000_000, "many"),
        ("fr", 1_500_000, "other"),
        ("en", 1, "one"),
        ("en", 0, "other"),
        ("en", 1.5, "other"),
    ],
)
def test_categories_de_pluriel(langue, n, attendu):
    assert syn.categorie_pluriel(langue, n) == attendu
