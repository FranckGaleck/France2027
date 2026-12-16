"""Constructeur ir_rec_sommet (validation/donnees/ir_rec_sommet.json), sans réseau ni cache."""

from __future__ import annotations

import json
import shutil

import pytest

from pipeline.build import ir_rec_sommet as som
from pipeline.build import validation as val
from pipeline.core import paths
from pipeline.sources import dgfip_ir_2042 as d2042

FICHIER = paths.ROOT / "validation" / "donnees" / som.NOM


@pytest.fixture
def donnees(tmp_path, monkeypatch, dossiers):
    """Copie de validation/donnees/ dans tmp_path ; cache vide (comme en CI)."""
    cible = tmp_path / "donnees"
    shutil.copytree(paths.ROOT / "validation" / "donnees", cible)
    monkeypatch.setattr(paths, "VALIDATION_DONNEES", cible)
    return cible


def niveaux(res):
    return [n for n, _ in res]


def ecrire(dossier, d):
    (dossier / som.NOM).write_text(val.dumps(d), encoding="utf-8")


# --- fichier versionné ----------------------------------------------------------------------------------------


def test_check_fichier_versionne_sans_cache(donnees, dossiers):
    res = som.check(dossiers["jeu"])
    assert "ECHEC" not in niveaux(res), [m for n, m in res if n == "ECHEC"]
    assert any(n == "NOTE" and "fraîcheur" in m for n, m in res)
    assert any(n == "OK" and "lignes" in m for n, m in res)


def test_structure_du_fichier():
    d = json.loads(FICHIER.read_text(encoding="utf-8"))
    assert d["format"] == "france2027.validation.ir_rec_sommet" and d["version_format"] == 1
    assert d["episode"] == "IR-REC" and d["usage"] == "contrôle du sommet pré-enregistré (jamais une marge)"
    assert list(d["colonnes"]) == list(som.COLONNES)
    assert all(list(r) == list(som.COLONNES) for r in d["lignes"])
    assert [p["id"] for p in d["provenance"]] == ["a", "b", "c", "d2020", "d2021", "d2024"]
    for p in d["provenance"]:
        assert len(p["sha256"]) == 64 and isinstance(p["octets"], int) and p["licence"] and p["mention"]
    # Copies DILA citées à côté de l'URL officielle de France Stratégie (docs/licenses.md).
    prov = {p["id"]: p for p in d["provenance"]}
    assert prov["a"]["url"].startswith("https://www.strategie-plan.gouv.fr/")
    for k in ("b", "c"):
        assert prov[k]["url"].startswith("https://www.strategie-plan.gouv.fr/")
        assert prov[k]["copie_dila"]["url"].startswith("https://www.vie-publique.fr/")
    # Exports 2020 et 2021 : empreintes figées dans la source.
    for annee, (fichier, sha) in d2042.HISTORIQUE.items():
        assert (prov[f"d{annee}"]["fichier"], prov[f"d{annee}"]["sha256"]) == (fichier, sha)
    assert prov["d2024"]["sha256"] == d2042.SHA256


def test_serie_publiee_recopiee_sans_arrondi():
    d = json.loads(FICHIER.read_text(encoding="utf-8"))
    serie = [r for r in d["lignes"] if r["bloc"] == "serie_publiee"]
    g1 = {r["annee"]: (r["valeur"], r["nature"]) for r in serie if r["groupe"] == "> 99,9"}
    assert g1 == {
        2017: (45, "lecture_graphique"),
        2018: (58, "lecture_graphique"),
        2019: (56, "lecture_graphique"),
        2020: (54, "ecrit"),
    }
    frac = [r["valeur"] for r in serie if r["annee"] == 2020 and r["groupe"] != "> 99,9"]
    assert frac == [7.2, 8.1, 8.6, 9.6, 10.6, 12.1, 14.9, 18.1, 24.6]
    assert all(r["unite"] == "pourcent du RFR" and r["libelle"] is None and r["nombre"] is None for r in serie)


def test_masses_sommes_et_unites():
    d = json.loads(FICHIER.read_text(encoding="utf-8"))
    masses = {(r["annee"], r["groupe"]): r for r in d["lignes"] if r["bloc"] == "masse_2042"}
    assert set(masses) == {(a, c) for a, codes in som.MASSES.items() for c in codes}
    assert all(r["unite"] == "euros" and isinstance(r["valeur"], int) and r["valeur"] > 0 for r in masses.values())
    capital = {a: sum(masses[(a, c)]["valeur"] for c in som.CASES_CAPITAL) for a in (2020, 2021)}
    # Pré-enregistrement, § 2 : 42,85 Md€ (somme des quatre arrondis) et 62,76 Md€.
    assert capital == {2020: 42_840_825_325, 2021: 62_763_924_893}
    assert round(capital[2021] / 1e9, 2) == 62.76
    assert round(sum(round(masses[(2020, c)]["valeur"] / 1e9, 2) for c in som.CASES_CAPITAL), 2) == 42.85
    salaires = {a: sum(masses[(a, c)]["valeur"] for c in som.CASES_SALAIRES) for a in som.MASSES}
    assert {a: round(v / 1e9, 1) for a, v in salaires.items()} == {2020: 654.5, 2021: 681.3, 2024: 791.2}
    decl = json.loads((FICHIER.parent / "decl2042_cases.json").read_text(encoding="utf-8"))
    d24 = {r["case"]: r["montant"] for r in decl["lignes"]}
    assert all(masses[(2024, c)]["valeur"] == d24[c] for c in som.CASES_SALAIRES)


def test_bloc_preenregistrement_recopie():
    d = json.loads(FICHIER.read_text(encoding="utf-8"))
    b = d["preenregistrement"]
    assert b == som.bloc_preenregistrement()
    assert b["statut"] == "recopie" and "§ 12" in b["renvoi"] and "§ 13" in b["renvoi"]
    # Pré-enregistrement, § 4 et § 12.2 : 55 % à 73 %, borne basse 0,55 × min(1, ᾱ / 0,96), 50 % aujourd'hui.
    assert b["fourchette_s"] == {"basse": 0.55, "haute": 0.73, "bornes_incluses": True}
    m = b["borne_basse_mesure"]
    assert (m["facteur"], m["alpha_reference"]) == (0.55, 0.96)
    assert m["structure_actuelle"] == {"alpha": 0.872083, "borne_basse": 0.50}
    assert b["enveloppe_transportee"] == {"basse": 0.5665, "haute": 0.7186, "centre": 0.646}


def test_bloc_preenregistrement_en_attente(monkeypatch):
    monkeypatch.setattr(som, "PREENREGISTREMENT", None)
    b = som.bloc_preenregistrement()
    assert b["statut"] == "en_attente" and b["fourchette_s"] is None  # null : pas de valeur, jamais zéro
    assert niveaux(som._controle_preenregistrement({"preenregistrement": b})) == ["ALERTE"]


# --- check() : écarts détectés ---------------------------------------------------------------------------------


def _modifier(donnees, f):
    d = json.loads((donnees / som.NOM).read_text(encoding="utf-8"))
    f(d)
    ecrire(donnees, d)


def test_check_detecte_une_masse_modifiee(donnees, dossiers):
    def f(d):
        r = next(r for r in d["lignes"] if r["bloc"] == "masse_2042" and r["groupe"] == "2DC")
        r["valeur"] += 10_000_000

    _modifier(donnees, f)
    assert any(n == "ECHEC" and "2DC 2020" in m for n, m in som.check(dossiers["jeu"]))


def test_check_detecte_une_unite_ou_une_serie_modifiee(donnees, dossiers):
    _modifier(donnees, lambda d: d["lignes"][-1].update(unite="milliers d'euros"))
    assert any(n == "ECHEC" and "unité" in m for n, m in som.check(dossiers["jeu"]))
    shutil.copy(FICHIER, donnees / som.NOM)
    _modifier(donnees, lambda d: d["lignes"][3].update(valeur=53.8))
    assert any(n == "ECHEC" and "SERIE" in m for n, m in som.check(dossiers["jeu"]))


def test_check_detecte_une_provenance_incomplete(donnees, dossiers):
    _modifier(donnees, lambda d: d["provenance"][0].pop("sha256"))
    assert any(n == "ECHEC" and "provenance a" in m for n, m in som.check(dossiers["jeu"]))


def test_check_detecte_un_bloc_preenregistrement_modifie(donnees, dossiers):
    _modifier(donnees, lambda d: d["preenregistrement"]["fourchette_s"].update(basse=0.5))
    assert any(n == "ECHEC" and "preenregistrement" in m for n, m in som.check(dossiers["jeu"]))
    shutil.copy(FICHIER, donnees / som.NOM)
    _modifier(donnees, lambda d: d["preenregistrement"]["borne_basse_mesure"]["structure_actuelle"].update(alpha=0.96))
    assert any(n == "ECHEC" and "incohérente" in m for n, m in som.check(dossiers["jeu"]))


def test_check_fichier_absent(donnees, dossiers):
    (donnees / som.NOM).unlink()
    assert niveaux(som.check(dossiers["jeu"])) == ["ECHEC"]


# --- construction sur des exports fictifs ----------------------------------------------------------------------


def _export(annee, cases):
    return json.dumps(
        [{"annee": str(annee), "libelle": f"case {c}", "nom": c, "nombre": 3.0, "montant": m} for c, m in cases]
    )


def _entrees():
    fichiers = {a: f for a, (f, _s) in d2042.HISTORIQUE.items()} | {2024: d2042.FICHIER}
    shas = {a: s for a, (_f, s) in d2042.HISTORIQUE.items()} | {2024: d2042.SHA256}
    manifest = {
        fichiers[a]: {"url": d2042.url_export(a), "sha256": shas[a], "bytes": 10, "retrieved": "2026-12-14"}
        for a in som.MASSES
    }
    textes = {
        a: _export(a, [(c, 1000.0 * (k + 1)) for k, c in enumerate(som.MASSES[a])] + [("7XY", 5.0)]) for a in som.MASSES
    }
    return manifest, textes


def test_construire_sur_exports_fictifs():
    d = som.construire(*_entrees())
    assert json.loads(val.dumps(d)) == d
    masses = [r for r in d["lignes"] if r["bloc"] == "masse_2042"]
    assert [(r["annee"], r["groupe"]) for r in masses] == [(a, c) for a, cs in som.MASSES.items() for c in cs]
    assert "7XY" not in {r["groupe"] for r in masses}  # seules les cases demandées sont copiées
    assert masses[0]["valeur"] == 1000 and masses[0]["source"] == "d2020"
    assert [p["filtre"] for p in d["provenance"][3:]] == ["annee = 2020", "annee = 2021", "annee = 2024"]


def test_construire_refuse_un_export_republie_ou_incomplet():
    manifest, textes = _entrees()
    manifest[d2042.HISTORIQUE[2020][0]]["sha256"] = "0" * 64
    with pytest.raises(ValueError, match="republié"):
        som.construire(manifest, textes)
    manifest, textes = _entrees()
    textes[2021] = _export(2021, [("2DC", 1.0)])
    with pytest.raises(ValueError, match="2TR"):
        som.construire(manifest, textes)
    manifest, textes = _entrees()
    textes[2021] = _export(2020, [("2DC", 1.0)])
    with pytest.raises(ValueError, match="année"):
        som.construire(manifest, textes)


def test_url_export_par_annee():
    assert d2042.url_export(d2042.ANNEE) == d2042.URL
    assert d2042.url_export(2020).endswith("annee=date'2020'")
