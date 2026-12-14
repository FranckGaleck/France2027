"""Constructeurs : intermédiaires → data/jeu/. Chaque module déclare REQUIRES (intermédiaires lus),
PRODUCES (fichiers écrits), build() et check(jeu_dir) → [(niveau, message)], niveau parmi OK, NOTE,
ALERTE, ECHEC. Ordre fixe ; `RUN_LAST` place un constructeur à la fin. `population` suit `validation`,
dont il lit les copies hors ligne (validation/donnees/).
`ir_rec_sommet` écrit validation/donnees/ir_rec_sommet.json (contrôle du sommet d'IR-REC) depuis le cache."""

from . import almanach, carte, ir_rec_sommet, params, population, territoires, validation

BUILDERS = {
    "params": params,
    "territoires": territoires,
    "carte": carte,
    "validation": validation,
    "ir_rec_sommet": ir_rec_sommet,
    "population": population,
    "almanach": almanach,
}
