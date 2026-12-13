# Registre des sources

`registre.yaml` liste chaque source citée par une fiche, un paramètre ou un épisode
(schéma `schemas/source.schema.json`). Statuts : `verifiee` (document ouvert, valeur et page
retrouvées, avec `verifie_par` et `verifie_le`), `a_verifier`, `refusee` (avec la raison en note).

Les sources de départ viennent de la recherche initiale de décembre 2026 et sont toutes `a_verifier`.
Les liens sont contrôlés chaque nuit (`tools/check_sources.py --en-ligne`).
