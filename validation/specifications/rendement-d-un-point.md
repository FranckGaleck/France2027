# Spécification : contrôle du rendement d'un point des leviers exposés

- Auteur : econometre (tâche J1-B10), 2026-12-14
- Décision servie : ADR 0006, points 5 et 6 ; `docs/ROADMAP.md`, J1, critère « rendement d'un point de chaque
  levier exposé, dans la fourchette des chiffrages publiés ».
- Données gelées : `validation/specifications/rendement-d-un-point.yaml` (références, transports, marges,
  fourchettes), **gelé avant tout calcul** du rendement d'un point dans le moteur.
- Ce fichier ne change plus sans décision écrite dans `validation/decisions.yaml`.

## 1. Objet

Un levier exposé au public produit, pour une unité (un point de taux, 1 %, 10 € par tonne), un effet statique
sur les recettes ou les dépenses publiques. Ce contrôle vérifie que cet effet est dans la fourchette des
chiffrages publiés. Il ne valide pas les effets de comportement ni les effets macroéconomiques : ceux-ci relèvent
des épisodes (CICE, IR-2020, et, en J1b, ISF-IFI-2018, RETR-2010, TAUX-2022).

C'est un contrôle de **calibrage mécanique**. Il ne remplace pas un épisode de validation.

## 2. Grandeur mesurée dans le moteur

Pour chaque contrôle `c` du fichier gelé :

1. **État** : état initial du moteur (mois 0, aucune commande), pour chaque membre de l'ensemble : graines 1 à 30
   de la population pour les leviers des ménages (comme IR-REC) ; membres de l'ensemble des conseillers pour les
   blocs macro, quand ils existent.
2. **Variation** : on applique `+1 unité` au seul paramètre légal du levier (les autres paramètres sont
   inchangés), puis `−1 unité`, chacune sur une copie de l'état initial.
3. **Mesure** : différence de la grandeur `grandeur` du contrôle entre l'état modifié et l'état initial, dans la
   **première année pleine**, sans effet de comportement ni bouclage macroéconomique (effet mécanique,
   première ronde). La grandeur est exactement celle de la source : par exemple, droits simples de l'IR pour le
   barème ; valeur du point au sens de la DSS pour la CSG ; TVA nette théorique, brute ou nette des
   administrations publiques, pour la TVA (le moteur déclare sa définition, la fourchette correspondante
   s'applique).
4. **Millésime** : le moteur déclare le millésime `m0` de l'assiette de son état initial (2024 pour l'IR). La
   fourchette du fichier est transportée de `m` à `m0` par la règle du champ `transport` (§ 3).
5. **Ce que la mesure ne lit jamais** : les cibles et témoins des épisodes ; aucun paramètre n'est réglé sur ce
   contrôle (un réglage ferait du contrôle une contrainte de construction, sans valeur de vérification).

## 3. Fourchette et verdict

- **Transport** : `n = m0 − m` ; facteurs `(1 + g_bas)^n` et `(1 + g_haut)^n` ; le plus petit multiplie la borne
  basse, le plus grand la borne haute. Pour RDT-IR-T5, le transport de 2012 à 2024 est un facteur explicite
  (1,2815 à 2,0), déjà appliqué à la fourchette du fichier.
- **Verdict** (`regle_verdict` du fichier) : médiane de l'effet de `+1` dans la fourchette, intervalle
  [q10 ; q90] qui la recoupe ; même règle pour la valeur absolue de l'effet de `−1` ; écart relatif des deux
  médianes au plus `asymetrie_max`. Trois conditions remplies : « réussi ». Sinon : « échec », sans
  ajustement.
- **Statuts** :
  - `evaluable` : verdict ordinaire.
  - `ordre_de_grandeur` (RDT-IR-T2, RDT-CARBONE : chiffrages composites) : verdict ordinaire ; un « réussi » est
    affiché « rendement contrôlé en ordre de grandeur ».
  - `non_evaluable` (RDT-IR-T3, RDT-IR-T4, RDT-EMPLOI-PUBLIC) : aucune référence publiée trouvée ; verdict
    « non évaluable », qui vaut un échec pour l'exposition (§ 5). Une référence ne s'ajoute que par décision
    écrite, **avant** que le moteur ait calculé l'effet du levier.

## 4. Tableau des contrôles gelés

| Contrôle | Unité | Référence publiée (source, page) | Valeur par unité | Fourchette (millésime) | Statut |
| --- | --- | --- | --- | --- | --- |
| RDT-IR-T5 (45 %) | 1 point | AN, rapport d'information n° 2172 (2014), p. 51-52 : 343,6 M€ pour 4 points, revenus 2012 | 85,9 M€ (2012) | 99 à 189 M€ (2024) | evaluable |
| RDT-IR-T2 (11 %) | 1 point | Fipeco, réformes du quinquennat (2022), p. 7 et 9 : 5,4 Md€ pour la réforme de 2020 (composite) | 1,8 Md€ (2020) | 1,17 à 2,43 Md€ (2020) | ordre_de_grandeur |
| RDT-IR-T3 (30 %) | 1 point | aucune | — | — | non_evaluable |
| RDT-IR-T4 (41 %) | 1 point | aucune | — | — | non_evaluable |
| RDT-CSG | 1 point, tous les taux | DSS, REPSS Financement (PLACSS 2024), p. 31 : 17,6 Md€ ; Fipeco, IR et CSG (2026), p. 5 : 18 Md€ (2025) | 17,6 Md€ (2024) | 16,72 (2024) à 18,9 (2025) Md€ | evaluable |
| RDT-TVA-NORMAL | 1 point du taux de 20 % | Fipeco, TVA (2026), p. 3, d'après la DG Trésor : 8,9 Md€ brut, 11,5 / 14 net des APU ; Trésor-Éco n° 371 (non ouvert) | 8,9 brut ; 7,31 net (2025) | brut 8,28 à 9,52 ; net 6,80 à 8,03 Md€ (2025) | evaluable |
| RDT-IS | 1 point | Fipeco (2022), p. 1 et 9, d'après le RESF du PLF 2022 : 11,1 Md€ pour 8,33 points | 1,332 Md€ (2022) | 1,0 à 1,665 Md€ (2022) | evaluable |
| RDT-ALLEG-MALADIE | 1 point de réduction | DSS, REPSS Financement, p. 46, tableau 1 : 26,4 Md€ pour 6 points | 4,40 Md€ (2024) | 3,96 à 4,84 Md€ (2024) | evaluable |
| RDT-ALLEG-RG | 1 % du coefficient | même tableau : 39,4 Md€ | 0,394 Md€ (2024) | 0,355 à 0,433 Md€ (2024) | evaluable |
| RDT-CARBONE | + 10 €/t CO2 | Sénat, rapport général n° 108 (2017-2018), t. III, annexe 11, section III : 3,7 Md€ ; Fipeco (2022), p. 8 : 14 Md€ (composites) | ≤ 2,51 à 2,62 Md€ | 1,26 à 2,75 Md€ (2018) | ordre_de_grandeur |
| RDT-POINT-INDICE | + 1 % | Sénat, avis n° 134 (2023-2024), t. V, tableau : 7,6 Md€ pour + 3,5 % | 2,171 Md€ (2023) | 1,954 à 2,389 Md€ (2023) | evaluable |
| RDT-EMPLOI-PUBLIC | 10 000 ETP | aucune | — | — | non_evaluable |
| RDT-MINIMA | + 1 % | DREES, Minima sociaux 2025, fiche 07, p. 78, tableau 1 : 31 625 M€ (2023) | 0,316 Md€ (2023) | 0,300 à 0,332 Md€ (2023) | evaluable |

Les marges de méthode (5 à 35 %) et les croissances admises de l'assiette sont des **hypothèses de contrôle**,
écrites et justifiées dans le fichier gelé. Elles ne sont pas tirées d'une source.

## 5. Règle de la CI : un levier exposé passe ce contrôle

Mise en œuvre : devops (contrôle de CI) et econometre (évaluateur), à relayer par le manager.

1. **Liste des leviers exposés** : `params/jeu/leviers_exposes.yaml` (donnée prévue par la roadmap, tenue par le
   manager et game-designer-systemes). Chaque levier y porte :
   - `controles_rendement` : la liste des identifiants `RDT-…` qui couvrent ses paramètres. Pour le barème de
     l'IR : un contrôle par taux réglable par le joueur.
   - `fiche`, `episode` et, le cas échéant, `biais_affiche` : la référence de l'affichage du biais (B10).
2. **Évaluateur** : `validation/rendement.py` (econometre, à écrire quand les leviers existent dans le moteur,
   bloc J1-C2 ; pour le barème, dès maintenant). Il applique le § 2 et le § 3 et écrit, dans le rapport de
   `make valider`, une section `rendement_point` : pour chaque contrôle, les valeurs de `+1` et `−1`, médiane,
   intervalle, fourchette transportée, asymétrie et verdict.
3. **Contrôle de la CI** (`tools/check_exposition.py`, devops, lancé par `make check` sur la liste et par la CI
   après `make valider` sur le rapport) : la CI **échoue** si un levier de la liste :
   - n'a pas de contrôle `RDT-…` pour chacun de ses paramètres réglables ;
   - a un contrôle `non_evaluable` ou absent du fichier gelé ;
   - a un contrôle dont le verdict du rapport de validation du même commit n'est pas « réussi » ;
   - n'a pas sa fiche au statut `validee`, ou son épisode n'est ni vert ni couvert par un `biais_affiche` (ADR
     0006, point 6) ;
   - n'est réglable que dans un sens.
4. **Levier fermé** : il l'est pour tous, avec le même texte dans les deux sens (ADR 0006, point 6). Un taux du
   barème dont le contrôle échoue ou n'est pas évaluable reste fixé à sa valeur légale ; s'exposer un barème
   partiel (certains taux seulement) est une décision de game design et de neutralité, pas de ce contrôle.
5. **Aucune exception par voie ou par famille** : le contrôle porte sur le levier, jamais sur qui l'actionne.

## 6. Limites

- Les références sont des chiffrages officiels ou d'experts, statiques pour la plupart, à des millésimes
  différents de l'état initial : le transport ajoute une incertitude couverte par les croissances admises.
- RDT-IR-T2 et RDT-CARBONE reposent sur des chiffrages composites : leur pouvoir de détection est faible.
- La référence de la tranche à 45 % date de 2012 ; le transport repose sur le seuil indexé et le nombre de foyers
  publié en 2024 (borne basse) et sur une hypothèse de contrôle (borne haute).
- Trois contrôles ne sont pas évaluables faute de chiffrage publié trouvé. La recherche continue
  (verificateur-sources, eco-fiscalite, eco-travail) ; une référence trouvée s'ajoute par décision écrite avant
  tout calcul du levier.
- Toutes les sources nouvelles sont au statut `a_verifier` dans `sources/registre.yaml` : verificateur-sources
  les ouvre avant que ce contrôle serve à exposer un levier.
