# Fixtures du moteur

Fixtures de test, **sans valeur économique** : petits fichiers synthétiques conformes au contrat D15 de
`docs/adr/0003-architecture-moteur-j0.md` (`menages.json`, `params.json`, `territoires.json`). Toutes les
valeurs sont fictives ; elles servent aux tests du moteur (Rust et Python) et au fichier de référence
`../reference/partie_j0.json`. Les paramètres légaux de fixture sont au statut `a_verifier` (un paramètre
légal n'est jamais une hypothèse de jeu) ; les autres au statut `hypothese_de_jeu`.

Modifier une fixture change l'empreinte du paquet et les empreintes de référence : régénérer
`../reference/partie_j0.json` et `../sauvegardes/` et le justifier dans le message de commit.
