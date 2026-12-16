"""Paramètres de jeu de repli des tests du moteur (ADR 0003-A4a, point 1).

Le moteur exige `jeu.calendrier.depart_annee` et `depart_mois` à la création d'une partie, sans valeur de repli.
Tant que `data/jeu/params.json` n'a pas été reconstruit depuis `params/jeu/calendrier.yaml`, les tests qui lisent
le paquet de jeu ajoutent ces deux paramètres (mêmes valeurs que le YAML). `CONSEILLERS` : ensemble de test
(JEU-001 en brouillon, aucune valeur validée).
"""

from __future__ import annotations

import json

CALENDRIER = [
    ("jeu.calendrier.depart_annee", "entier", 2027),
    ("jeu.calendrier.depart_mois", "entier", 6),
]
CONSEILLERS = [
    ("jeu.conseillers.nb_membres", "entier", 30),
    ("jeu.conseillers.quantile_bas", "part", 0.1),
    ("jeu.conseillers.quantile_haut", "part", 0.9),
]


def avec_parametres_jeu(doc: dict, extra=CALENDRIER) -> dict:
    """Ajoute à un document `params.json` les paramètres de `extra` absents, puis trie par identifiant."""
    presents = {p["id"] for p in doc["parametres"]}
    for ident, unite, valeur in extra:
        if ident in presents:
            continue
        doc["parametres"].append(
            {
                "id": ident,
                "libelle": "repli de test",
                "unite": unite,
                "centrale": valeur,
                "basse": valeur,
                "haute": valeur,
                "distribution": "fixe",
                "domaine_validite": "tests",
                "statut": "hypothese_de_jeu",
                "nature": "jeu",
                "sources": [],
                "verifie_par": None,
                "verifie_le": None,
                "note": "repli de test",
                "fichier": "tests",
            }
        )
    doc["parametres"].sort(key=lambda p: p["id"])
    return doc


def octets_avec_parametres_jeu(octets: bytes, extra=CALENDRIER) -> bytes:
    return json.dumps(avec_parametres_jeu(json.loads(octets), extra)).encode()
