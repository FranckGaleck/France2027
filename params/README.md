# Registre des paramètres

Tout nombre qui influence un résultat du moteur vit ici, jamais dans le code.

- `registre/*.yaml` : listes de paramètres validés par `schemas/parametre.schema.json`.
- `ecoles/<nom>.yaml` : préréglages d'école ; ils ne déplacent un paramètre qu'entre `basse` et `haute`.
- `jeu/` : paramètres de jeu (ressources, coûts des nœuds, équilibrage) ; ils ne touchent jamais aux équations.

Statuts : `source` (source vérifiée, page citée), `hypothese_de_jeu` (assumé et affiché comme tel),
`a_verifier` (valeur de départ, interdite dans un mécanisme validé).

Contrôle : `make check` (`tools/check_params.py`). Les joueurs peuvent modifier ces fichiers en mode
bac à sable ; la partie porte alors le badge « modèle modifié, hors validation ».
