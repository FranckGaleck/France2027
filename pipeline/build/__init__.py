"""Constructeurs : intermédiaires → data/jeu/. Chaque module déclare REQUIRES (intermédiaires lus),
PRODUCES (fichiers écrits), build() et check(jeu_dir) → [(niveau, message)], niveau parmi OK, NOTE,
ALERTE, ECHEC. Ordre fixe ; `RUN_LAST` place un constructeur à la fin."""

from . import almanach, carte, params, territoires

BUILDERS = {"params": params, "territoires": territoires, "carte": carte, "almanach": almanach}
