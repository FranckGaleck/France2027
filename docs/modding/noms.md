# Modding : remplacer les noms de partis et de personnages

Date : 2026-12-14. Auteur : narrative-designer. Références : ADR 0006 (points 15 à 19), ADR 0008 (points 1, 4 et 5),
ADR 0003 (D11). Le chargement officiel des mods (atelier Steam, mods signalés « non officiels ») est prévu au J7 de
la roadmap ; ce document décrit les fichiers à modifier, pas un outil qui n'existe pas encore.

Les noms de partis et de personnages sont des **données d'affichage**. Le jeu de base contient des partis et des
personnages fictifs ; un joueur peut y mettre ses propres versions.

## 1. Où vivent les noms

| Élément | Fichier | Contenu |
| --- | --- | --- |
| Noms de partis | `content/i18n/<langue>/entites.yaml`, section `partis` | `nom`, `genre`, `nombre`, `elision`, `formes` (ADR 0008, point 4.1) |
| Noms de personnages (dont la ministre) | `content/i18n/<langue>/entites.yaml`, section `personnages` | même forme |
| Genre d'une personne (fait de contenu) | `content/personnages/` | genre de la personne, le même dans toutes les langues (ADR 0008, point 4.4) |
| Phrases de présentation des familles | `content/i18n/<langue>/textes/` ou `entites.yaml` | texte affiché, sans chiffre |
| Voix des personnages | `content/i18n/<langue>/textes/` | fragments avec emplacements |
| Identifiants et familles | `content/partis.yaml` | `id` et `famille` seulement (ADR 0008, point 1.3 : `nom_affiche` en part) |

L'humain a retenu le **jeu 1 « le mot voisin »** le 2026-12-14. Il est inscrit dans
`content/i18n/fr/entites.yaml` (section `partis`, avec les sigles) : c'est le fichier à remplacer pour un mod de noms.
La justification du jeu, et le jeu 2 archivé « non retenu », sont dans `docs/narration/j1-noms-de-partis.md`.
`content/partis.yaml` porte encore `nom_affiche: "à nommer"` jusqu'à la migration prévue par l'ADR 0008 (point 1.3).
Les personnages n'existent pas encore dans `content/personnages/`.

## 2. Comment les remplacer

1. Copier `content/i18n/fr/entites.yaml` dans un dossier de mod.
2. Changer `nom` pour chaque parti ou personnage. Renseigner aussi `genre` (m ou f), `nombre` (s ou p) et `elision`
   (le nom commence-t-il par une voyelle ou un h muet ?). Sans ces trois champs, l'article est faux (« le
   Écologie ») ; `make i18n` calcule les formes à partir d'eux (ADR 0008, point 4.2). Une forme écrite dans
   `formes` l'emporte.
3. Garder **les mêmes identifiants** (`gauche_radicale`, `droite`, `aurelie_vantrenne`...) : seul le texte change.
4. Lancer `make i18n` puis `make check` : le contrôle `check_i18n` refuse un identifiant manquant, un champ inconnu
   ou un emplacement vide.
5. Pour un nouveau nom de personnage, mettre le genre de la personne dans `content/personnages/`.

Le **mode d'installation** d'un mod (dossier de mod, langue-mod du type `fr-parodie`) n'est **pas défini** par
l'ADR 0008 : il le sera au J7. Je propose, à confirmer par `architecte`, qu'un mod de noms soit une langue de
plus dans `content/i18n/langues.yaml`, qui ne définit que `entites.yaml` et se replie sur `fr` pour le reste.

## 3. Ce qui n'est pas modifiable

- **Les identifiants de famille et de parti** (`id` et `famille` de `partis.yaml`) : le moteur ne connaît qu'eux.
  Renommer ou ajouter un identifiant change le calibrage, l'électorat et les règles : c'est un autre jeu, pas un mod
  de noms.
- **Les règles, les paramètres et les conditions des fragments** : `params/`, `rules/`, `content/textes/`.
- **La table de correspondance vers les partis réels** (calibrage, dans `pipeline/`) : elle reste publique et
  sourcée, et ne se lit jamais par le nom affiché.
- **Les mentions de crédits** : « personnages et partis fictifs ; toute ressemblance est fortuite » (ADR 0006,
  point 19) reste affichée avec un mod.

Règle de contenu (ADR 0006, points 15 et 16) pour le jeu de base : aucun nom, sigle ou logo réel n'est repris
et aucun jeu de mots ne vise une personne réelle. Un mod est de la responsabilité de son auteur : il est signalé
« non officiel ».

**Avertissement (conformité).** Un mod qui reprend des noms de partis réels, des noms de personnes réelles, des
sigles ou des logos réels relève de **son seul auteur** : le jeu de base et son éditeur n'en répondent pas. Ces
noms peuvent engager la responsabilité de l'auteur du mod (droit des marques, droit à l'image, diffamation, droit
électoral). Le jeu ne les fournit pas, ne les relit pas, et les signale « non officiels ».

## 4. Un mod ne change pas les règles

Un mod de noms change l'**affichage** seulement.

**Vérification dans l'ADR 0008 et l'ADR 0003** :

- L'empreinte qui verrouille les sauvegardes est `empreinte_donnees` (ADR 0003, D11). Elle porte sur la forme
  canonique des **données du moteur** : identifiants, unités, valeurs, ménages, foyers, territoires. Les noms
  de partis et de personnages ne sont dans aucun des trois fichiers du paquet (`menages.json`, `params.json`,
  `territoires.json`) : **ils sont hors de l'empreinte.**
- La langue et les catalogues ne sont ni dans l'état, ni dans le journal, ni dans la sauvegarde (ADR 0008,
  point 5.1) : changer une phrase ou un nom ne change aucun tirage ni aucune empreinte.
- Les fragments de texte sont compilés dans `textes.<hash>.json`, avec leur propre empreinte, **hors de
  `empreinte_donnees`** : un mod qui change leur texte n'invalide aucune sauvegarde, mais la même sauvegarde peut
  afficher une autre variante (ADR 0008, point 3).

**Mention à afficher** : « Un mod de noms ne change pas les règles du jeu : seulement ce que vous lisez. Une
sauvegarde reste valide, et les résultats sont les mêmes avec ou sans le mod. »

**Écarts à signaler** :

1. Il n'existe pas d'« empreinte des règles » dans les ADR : le terme exact est `empreinte_donnees`. Si l'humain
   attend une empreinte séparée pour les règles (`rules/`), elle n'existe pas encore.
2. L'ADR 0008 (contexte et point 1.4) dit que traduire un `libelle` du registre « changerait `empreinte_donnees` »,
   alors que l'ADR 0003 (D11) dit que corriger un libellé ne l'invalide pas. **Les deux ne sont pas cohérentes** ;
   cela ne concerne pas les noms de partis, mais `architecte` doit trancher.
3. Les noms de partis sont dans `entites.yaml`, hors du paquet : à confirmer par `dev-moteur` à l'implémentation
   (aucun nom ne doit entrer dans `Donnees`).

## 5. Conseils d'écriture pour un mod

- Garder le même registre pour toutes les familles : un mod qui moque une famille seulement ne passe pas la
  relecture de `neutralite` s'il est proposé au jeu de base.
- Ne pas nommer de personne réelle, ne pas reprendre de logo.
- Vérifier le sigle (pas d'argot, pas de sigle réel) : liste des pièges dans
  `docs/neutralite/revue-noms-ministre-j1.md`.
- Écrire toutes les phrases avec des emplacements, jamais avec un chiffre écrit à la main.
