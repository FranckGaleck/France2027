# Contrats de données

Contrat entre le pipeline (`pipeline/`), le moteur (`engine/`) et l'interface (`web/`) : chaque
fichier produit, son contenu, ses unités, ses lecteurs. Rédigé par `data-engineer` à partir du J0,
sur le modèle de `third_party/europe-civilization/docs/DATA_CONTRACTS.md`. Toute modification
d'un contrat est faite ici d'abord, puis des deux côtés.

Conventions reprises du dépôt d'origine : `null` signifie pas de donnée, jamais zéro ; parts en
fractions de 0 à 1 ; montants en euros courants entiers ; identifiants officiels (code officiel
géographique millésimé, NUTS 2024).
