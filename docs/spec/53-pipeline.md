## Pipeline de données

Le pipeline garde le flux du dépôt, source → intermédiaire → constructeur → fichier vérifié, et ajoute deux étages : la population synthétique et l'état initial du moteur. Tout ce que le jeu charge est produit par `make data` et vérifié par `make data-check` ; les fichiers construits sont versionnés, comme dans le dépôt, pour que le jeu tourne sans télécharger les sources.

### Étapes

1. **Sources** (`pipeline/sources/<id>.py`) : téléchargement en cache avec manifeste (URL, sha256, taille, date), mode hors ligne. Une source par fournisseur : insee\_comptes, insee\_filosofi, insee\_recensement, dgfip\_ircom, dvf, sitadel, rpls, afp\_dette, bdf\_webstat, eurostat, ocde, elections, ign\_admin\_express, circonscriptions, cnccfp, assemblee, senat, plf.
2. **Intermédiaires** (`data/interim/`, Parquet) : données nettoyées, codes harmonisés (code officiel géographique millésimé, NUTS 2024, nomenclature A17).
3. **Agrégation territoriale** : communes → départements, circonscriptions et zones d'emploi par tables de passage officielles ; les communes ne sortent jamais du pipeline.
4. **Population synthétique** : tirage de ménages types puis calage des poids (raking sur marges) sur les tableaux publiés : pyramide des âges et statut d'activité par département, déciles de niveau de vie Filosofi, statut d'occupation, répartition de l'impôt sur le revenu par tranche (DGFiP), patrimoine par décile (Insee). Contrôle : écart ≤ 2 % sur chaque marge, ≤ 3 % sur les recettes de chaque impôt recalculées.
5. **Oracle fiscal** : pour 500 cas types, notre calculateur et OpenFisca-France doivent donner le même impôt à 1 euro près. OpenFisca tourne dans un environnement séparé du pipeline ; seuls les résultats numériques des cas types sont versionnés.
6. **État initial** : comptes de secteurs, tableau entrées-sorties agrégé, encours de dette par maturité, paramètres légaux à la date de départ, positions des partis, sièges. Sortie : `game/data/etat_initial.bin` et ses contrôles.
7. **Carte** : grille recadrée, relief, eau, villes, contours des départements et circonscriptions rattachés aux cases.

### Fichiers produits (cible J1)

| Fichier | Contenu | Taille cible |
| --- | --- | --- |
| `carte.json` | Grille recadrée (environ 15 000 cases), relief, eau, propriétaire de chaque case | 1,5 Mo |
| `territoires.json` | Régions et départements : indicateurs de départ et contours simplifiés | 0,8 Mo |
| `menages.bin` | Population synthétique (5 000 ménages au J1) | 0,3 Mo |
| `etat_initial.bin` | État complet du moteur | 0,2 Mo |
| `params/*.yaml`, `rules/`, `events/`, `content/` | Registre, règles, événements, textes | 0,5 Mo |
| `sources.json` | Almanach : chaque fichier source, URL, date, empreinte, licence | 0,1 Mo |

### Règles

- `null` signifie « pas de donnée », jamais zéro (règle héritée du dépôt).
- Toute estimation qui comble un trou est marquée `estime` avec sa méthode.
- Chaque constructeur a sa fonction `check()` et son entrée dans `docs/DATA_CONTRACTS.md`.
- Mise à jour annuelle : un millésime de données = une version du scénario de départ ; les anciennes restent jouables.
