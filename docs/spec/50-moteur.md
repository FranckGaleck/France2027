## Moteur de simulation

Le moteur est une fonction pure : état suivant = f(état, commandes du joueur, paramètres, graine). Deux parties avec la même graine et les mêmes commandes produisent le même état au bit près, sur Chrome, Firefox, Safari et dans les tests Python. La performance n'est pas le problème : le modèle complet tient dans quelques dizaines de milliers de cellules.

### Modèle de données

| Entité | Cardinalité (J1 → cible) | Contenu |
| --- | --- | --- |
| Territoire | 14 → 101 départements | Population, emploi par branche, logement, revenus, poids électoral |
| Circonscription | agrégé → 577 | Composition sociale (poids des segments), résultats passés |
| Ménage synthétique | 5 000 → 30 000 | Caractéristiques, poids, revenus par source, patrimoine, impôts, prestations |
| Segment | ~30 | Regroupement d'affichage et d'opinion |
| Branche | 10 → 17 (A17) | Production, valeur ajoutée, emploi, prix, capital |
| Secteur institutionnel | 6 | Stocks et flux du cadre stock-flux |
| Bloc étranger | 5 + reste du monde | Macro réduite, fiscalité synthétique, règle de réaction |
| Parti, groupe parlementaire, groupe d'intérêt | ~8, ~10, ~8 | Positions, sièges, ressources, chefs |
| Texte de loi | variable | Leviers, calendrier, étape de procédure, votes |
| Paramètre | ~300 à terme | Valeur du monde caché, distribution, source |

Toutes les grandeurs portent une unité dans le type (euros courants, euros constants, personnes, points de pourcentage, taux). Une addition d'euros et de pourcentages ne compile pas.

### Pas de temps et calendrier

- Calendrier au jour pour la procédure parlementaire et les événements ; le joueur avance par semaine ou par mois, ou en continu avec pause.
- Bloc opinion et politique : mensuel. Bloc économique : trimestriel, avec indicateurs mensuels interpolés pour l'affichage (chômage, prix).
- Horizon d'une partie : jusqu'à 15 ans.

### Déterminisme

- Générateur pseudo-aléatoire à flux séparés par sous-système (PCG ou xoshiro), dérivés de la graine de partie : ajouter un tirage dans un sous-système ne décale pas les autres.
- Fonctions mathématiques (exp, log, pow) issues d'une bibliothèque logicielle déterministe, pas de celles du navigateur, dont les résultats peuvent différer d'un moteur JavaScript à l'autre.
- Pas d'optimisations flottantes agressives, ordre de sommation fixé, aucun parallélisme dans un pas de simulation (le parallélisme se fait entre membres de l'ensemble).
- Empreinte de l'état (hachage) calculée à chaque pas ; la CI rejoue des parties de référence et compare les empreintes dans Chromium, Firefox, WebKit et Python.

### Sauvegarde et rejeu

- Sauvegarde = instantané binaire de l'état, versionné et compressé (cible : moins de 1 Mo), plus le journal des commandes depuis le début.
- Rejeu = état initial + graine + journal. Il sert au débogage, aux rapports de bug et à l'échange de parties entre joueurs.
- Migration : chaque version de format de sauvegarde a sa fonction de migration testée.

### Budget de performance

| Mesure | J1 | Cible finale | Machine de référence |
| --- | --- | --- | --- |
| Téléchargement initial (compressé) | ≤ 5 Mo | ≤ 10 Mo, hors modèle LLM local | — |
| Temps avant interaction | ≤ 3 s | ≤ 3 s | Portable milieu de gamme, 4 cœurs |
| Un mois simulé (WASM, Web Worker) | ≤ 20 ms | ≤ 50 ms | Id. |
| Prévision d'ensemble (30 tirages × 12 trimestres) | ≤ 2 s | ≤ 5 s, répartie sur les cœurs | Id. |
| Carte (déplacement, zoom) | 60 images/s | 60 images/s | Id., et 30 images/s sur téléphone récent |
| Mémoire | ≤ 300 Mo | ≤ 500 Mo | — |
| Suite de validation complète | ≤ 5 min en CI | ≤ 15 min | Runner GitHub standard |

Un test de performance en CI échoue si un budget est dépassé de plus de 20 %. Les résultats sont consignés dans `perf/historique.jsonl`.
