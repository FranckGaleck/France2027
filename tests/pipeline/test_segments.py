"""Segments de population (J1-B0) : définitions, partition, règle d'appartenance, colonne de menages.json,
couverture par R1. Sans réseau ; aucun impôt calculé."""

from __future__ import annotations

import copy
import json
import re
from pathlib import Path

import numpy as np
import pytest
import yaml

from pipeline import population
from pipeline.population import segments
from pipeline.population.fiscal import Legislation

RACINE = Path(__file__).resolve().parents[2]
LEG = Legislation.depuis_fichier(RACINE / "data/jeu/params.json")
TERRITOIRES = json.loads((RACINE / "data/jeu/territoires.json").read_text(encoding="utf-8"))["territoires"]
DEFS = segments.charger()


@pytest.fixture(scope="module")
def entrees():
    return population.Entrees.charger()


@pytest.fixture(scope="module")
def versionne():
    return json.loads((RACINE / "data/jeu/menages.json").read_text(encoding="utf-8"))


# ------------------------------------------------------------------------------------------ définitions


def test_une_trentaine_de_segments_identifiants_et_noms_uniques():
    assert 25 <= len(DEFS.segments) <= 35
    ids = [s.id for s in DEFS.segments]
    noms = [s.nom for s in DEFS.segments]
    assert len(set(ids)) == len(ids) and len(set(noms)) == len(noms)
    assert all(re.fullmatch(r"[a-z][a-z0-9_]{2,39}", i) for i in ids)
    assert population.COLONNE_SEGMENT == {"nom": "segment", "type": "code", "valeurs": ids}
    assert population.COLONNES[-1] is population.COLONNE_SEGMENT
    assert [c["nom"] for c in population.COLONNES[:-1]] == [c["nom"] for c in population.COLONNES_FIS001]


def test_partition_exhaustive_du_domaine():
    # Chaque combinaison (source, foyer, enfants 0 à 12, territoire, dixième 1 à 10) : un et un seul segment.
    assert segments.verifier_partition(DEFS) == []
    # Une définition qui se recouvre est détectée.
    bis = copy.deepcopy(DEFS)
    bis.segments.append(bis.segments[0])
    assert segments.verifier_partition(bis)


def test_noms_descriptifs_sans_orientation_politique():
    interdits = (
        "gauche", "droite", "centre", "extrême", "extreme", "électeur", "electeur", "vote", "parti", "militant",
        "progressiste", "conservateur", "libéral", "liberal", "souverainiste", "écologiste", "populiste",
        "nationaliste", "socialiste", "républicain", "patriote", "élite", "riche", "pauvre", "assisté",
        "privilégié", "nanti", "profiteur",
    )  # fmt: skip
    for s in DEFS.segments:
        texte = f"{s.id} {s.nom} {s.regle}".lower()
        assert not any(re.search(rf"\b{m}", texte) for m in interdits), s.id


def test_definitions_refusent_une_variable_inconnue(tmp_path):
    doc = yaml.safe_load(segments.DEFINITIONS.read_text(encoding="utf-8"))
    doc["segments"][0]["conditions"]["orientation"] = ["x"]
    p = tmp_path / "segments.yaml"
    p.write_text(yaml.safe_dump(doc, allow_unicode=True), encoding="utf-8")
    with pytest.raises(ValueError, match="variable inconnue"):
        segments.charger(p)
    doc["segments"][0]["conditions"].pop("orientation")
    doc["segments"][0]["couvert_r1"] = True  # sans motif_r1
    p.write_text(yaml.safe_dump(doc, allow_unicode=True), encoding="utf-8")
    with pytest.raises(ValueError, match="motif_r1"):
        segments.charger(p)


# -------------------------------------------------------------------------------------- règle d'appartenance


def test_source_principale():
    s = segments.source_principale(
        np.array([10, 5, 0, 0, 0, 7, 3]), np.array([10, 9, 0, 4, 0, 0, 3]), np.array([0, 9, 0, 4, 1, 7, 9])
    )
    # Égalités : salaires avant pensions avant autres ; montant nul jamais retenu ; rien → autres.
    assert s.tolist() == ["salaires", "pensions", "autres", "pensions", "autres", "salaires", "autres"]


def _document_jouet(foyers: list[dict], territoires: list[str]) -> dict:
    cols = [c["nom"] for c in population.COLONNES_FIS001]
    defaut = {c: 0 for c in cols} | {
        "situation_familiale": "celibataire",
        "parent_isole": False,
        "ancien_parent_isole": False,
        "zone_outre_mer": "metropole",
    }
    n = len(foyers)
    return {
        "menages": {"id": list(range(1, n + 1)), "territoire": territoires, "poids": [1.0] * n},
        "foyers": {"id": list(range(1, n + 1)), "menage": list(range(n))}
        | {c: [(defaut | f)[c] for f in foyers] for c in cols},
    }


def test_segments_de_foyers_calcules_a_la_main(entrees):
    # Bornes publiées des dixièmes (PAR_003, comme la marge 6) : … 22 770, 27 310, 35 880 € de RFR par part.
    assert entrees.marges.bornes_parts[-3:] == [22_770, 27_310, 35_880]
    foyers = [
        # Cas C1 de FIS-001 : 30 000 € de salaires → RFR 27 000 €, 1 part → dixième 8.
        {"salaires_declarant1_euros": 30_000},
        # 50 000 € de salaires → 45 000 € par part → dixième 10, Île-de-France.
        {"salaires_declarant1_euros": 50_000},
        # Cas C12 : couple de retraités, RFR 65 601 €, 2 parts → 32 800 € par part → dixième 9.
        {
            "situation_familiale": "marie_pacse",
            "nb_declarants_65_ans_ou_plus": 2,
            "pensions_declarant1_euros": 40_000,
            "pensions_declarant2_euros": 30_000,
        },
        # Parent isolé (case T), un enfant, 20 000 € de salaires → RFR 18 000 €, 2 parts → dixième 3.
        {"nb_enfants_charge": 1, "parent_isole": True, "salaires_declarant1_euros": 20_000},
        # Aucun revenu, outre-mer.
        {"zone_outre_mer": "guadeloupe_martinique_reunion"},
        # Autres revenus seulement : 100 000 € → dixième 10 ; salaires plus faibles que les autres revenus.
        {"salaires_declarant1_euros": 10_000, "autres_revenus_nets_euros": 91_000},
        # Couple, trois enfants (4 parts), salaires 70 000 € → RFR 63 000 €, 15 750 € par part → dixième 5.
        {"situation_familiale": "marie_pacse", "nb_enfants_charge": 3, "salaires_declarant1_euros": 70_000},
    ]
    doc = _document_jouet(foyers, ["FRK", "FR1", "FRB", "FRB", "FRY", "FR1", "FRJ"])
    seg, dix = segments.depuis_document(doc, TERRITOIRES, LEG, entrees.marges.bornes_parts, DEFS)
    assert dix.tolist() == [8, 10, 9, 3, 1, 10, 5]
    assert seg == [
        "salaries_regions_seuls_d7_9",
        "salaries_idf_d10",
        "retraites_couples_d7_9",
        "parents_seuls_regions_d1_3",
        "outremer_retraites_autres",
        "autres_revenus_d10",
        "familles_nombreuses_regions",
    ]


def test_segment_independant_des_poids(versionne, entrees):
    # Sans repondération : la règle ne lit pas les poids.
    doc = copy.deepcopy(versionne)
    doc["menages"]["poids"] = [1.0] * len(doc["menages"]["poids"])
    seg, _ = segments.depuis_document(doc, entrees.territoires, entrees.legislation, entrees.marges.bornes_parts)
    assert seg == versionne["foyers"]["segment"]


# ------------------------------------------------------------------------------- colonne de menages.json


def test_colonne_du_fichier_versionne(versionne, entrees):
    assert versionne["colonnes_foyers"] == population.COLONNES
    assert list(versionne["foyers"])[-1] == "segment"
    seg, dix = segments.depuis_document(
        versionne, entrees.territoires, entrees.legislation, entrees.marges.bornes_parts
    )
    assert seg == versionne["foyers"]["segment"]
    # Tous les segments sont présents ; dernier dixième à environ 10 % des foyers (bornes publiées, contrôle C3).
    assert set(seg) == set(DEFS.ids)
    w = np.array(versionne["menages"]["poids"])
    assert 0.09 <= float(w[dix == 10].sum() / w.sum()) <= 0.11


def test_verifier_document_refuse_un_segment_inconnu(versionne):
    doc = copy.deepcopy(versionne)
    doc["foyers"]["segment"][0] = "inconnu"
    assert any("segment" in e for e in population.verifier_document(doc, TERRITOIRES))
    doc = copy.deepcopy(versionne)
    del doc["foyers"]["segment"]
    doc["colonnes_foyers"] = doc["colonnes_foyers"][:-1]
    assert population.verifier_document(doc, TERRITOIRES)


# ------------------------------------------------------------------------------ lisibilité et couverture R1


@pytest.mark.parametrize("graine", [1, 2])
def test_lisibilite_et_r1_sur_une_graine(graine, entrees, versionne):
    if graine == 1:
        doc = versionne
    else:
        doc = population.construire(graine, entrees).document
    seg, dix = segments.depuis_document(doc, entrees.territoires, entrees.legislation, entrees.marges.bornes_parts)
    mes = segments.mesurer(DEFS, seg, dix, doc["menages"]["poids"])
    assert sum(m.foyers for m in mes.values()) == len(seg)
    assert sum(m.part for m in mes.values()) == pytest.approx(1.0, abs=1e-12)
    for s in DEFS.segments:
        assert segments.lisible(DEFS, mes[s.id]), (s.id, mes[s.id])
        assert segments.couvert_r1_calcule(s, mes[s.id].part_dernier_dixieme, DEFS.seuil_r1) == s.couvert_r1, s.id


def test_r1_regle_d2():
    # Point 1 de D2 : critère de dixième qui atteint le dernier dixième, ou plus de la moitié des foyers dans ce
    # dixième. Ici, les segments couverts sont exactement ceux dont la règle s'arrête au dixième 10.
    couverts = {s.id for s in DEFS.segments if s.couvert_r1}
    par_critere = {s.id for s in DEFS.segments if s.critere_dernier_dixieme()}
    assert couverts == par_critere and couverts
    s = next(x for x in DEFS.segments if not x.couvert_r1)
    assert not segments.couvert_r1_calcule(s, 0.5, DEFS.seuil_r1)
    assert segments.couvert_r1_calcule(s, 0.5001, DEFS.seuil_r1)
