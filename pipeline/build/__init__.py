"""Constructeurs : intermédiaires → data/jeu/. Chaque module déclare REQUIRES (intermédiaires lus),
PRODUCES (fichiers écrits), build() et check(jeu_dir) → [(niveau, message)], niveau parmi OK, NOTE,
ALERTE, ECHEC. Ordre fixe ; `RUN_LAST` place un constructeur à la fin. `population` suit `validation`,
dont il lit les copies hors ligne (validation/donnees/).
`ir_rec_sommet` écrit validation/donnees/ir_rec_sommet.json (contrôle du sommet d'IR-REC) depuis le cache.
`validation_2020` écrit validation/donnees/2020/ (épisode IR-2020, ADR 0005) depuis le cache.
`macro` écrit data/jeu/macro.json et validation/paquets/2012/ (ADR 0003, A4b, point 15) ; il suit `population`,
dont il lit menages.json (segments).
`params_millesimes` écrit validation/paquets/<a>/params.json pour chaque dossier complet de params/millesimes/
(ADR 0005, point 3 ; A1) ; il suit `macro`, dont il lit le `trimestre_depart` du paquet (calendrier dérivé).
`b10` recopie dans data/jeu/ les écarts de validation/diagnostics/B10-biais-sommet-ir.json (affichés par l'interface)."""

from . import (
    almanach,
    b10,
    carte,
    ir_rec_sommet,
    macro,
    params,
    params_millesimes,
    population,
    territoires,
    validation,
    validation_2020,
)

BUILDERS = {
    "params": params,
    "territoires": territoires,
    "carte": carte,
    "validation": validation,
    "ir_rec_sommet": ir_rec_sommet,
    "validation_2020": validation_2020,
    "population": population,
    "macro": macro,
    "params_millesimes": params_millesimes,
    "b10": b10,
    "almanach": almanach,
}
