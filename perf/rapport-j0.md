# Budget de performance du J0 : rapport de mesure

Mesure de référence : `make perf` du 14 décembre 2026, 01:43 UTC, commit `06de9d4ea1` (arbre de travail modifié
par les tâches parallèles du J0), ligne 1 de `perf/historique.jsonl`. Résultats bruts :
`perf/.construction/derniere-mesure.json` (non versionné, refait à chaque mesure).

## Machine et conditions

| Élément | Valeur |
| --- | --- |
| Processeur | Intel Core i5-13500H (lu dans `/proc/cpuinfo`), 16 processeurs logiques |
| Système | WSL2 (noyau 6.18.58.1-microsoft-standard-WSL2) sur Windows 11, portable de référence |
| Mémoire vue par WSL2 | 6,6 Go ; au début de la mesure : 2,2 Go disponibles, swap de 2 Go plein |
| Charge | 4,6 en début de mesure (moyenne sur 1 min) ; d'autres agents travaillaient en parallèle |
| Navigateurs | Chromium 160 et Firefox 162 de Playwright, sans affichage, fenêtre 1920 × 1080, échelle 1 |
| Rendu graphique | **Logiciel** : SwiftShader (Chromium), llvmpipe (Firefox) |
| Outils | Rust 1.100.1 (release, `codegen-units = 1`, `lto = "thin"`), Python 3.12, Node 22.24 |

Ce que cette machine ne permet pas de mesurer : le navigateur Windows de l'humain et ses GPU (Intel Iris Xe,
NVIDIA RTX 4060 Laptop). Sous WSL2 sans affichage, le canvas est rendu par le processeur (SwiftShader ou llvmpipe),
pas par l'Iris Xe ni par la RTX 4060. Les durées du moteur valent pour la machine de référence (même processeur ;
la virtualisation de WSL2 coûte peu en calcul). Le rendu et la mémoire mesurés ici sont des ordres de grandeur, pas
la mesure du budget sur la machine de l'humain.

## Verdict par budget

Les budgets sont ceux du J1 (`docs/spec/50-moteur.md`), mesurés dès le J0. Mo = millions d'octets.

| Indicateur | Budget | Mesure | Statut |
| --- | --- | --- | --- |
| Un mois simulé, WASM en Web Worker (p95, pire navigateur) | ≤ 20 ms | 7,2 ms (Chromium 6,8 ; Firefox 7,2) | **tenu** |
| Téléchargement initial (gzip, chargement à froid) | ≤ 5 Mo | 0,36 Mo | **tenu** |
| Temps avant interaction, page carte (médiane, serveur local) | ≤ 3 s | 0,34 s (Chromium 0,27 ; Firefox 0,34) | **tenu** |
| Id., liaison simulée de 20 Mbit/s et 40 ms | ≤ 3 s | 0,64 s (Chromium 0,55 ; Firefox 0,64) | **tenu** |
| Images par seconde, déplacement et zoom, rendu logiciel | 60 | 57,9 à 59,7 (rafraîchissement à 60 Hz) | **tenu ici** (indicatif) |
| Images par seconde sur l'Iris Xe et la RTX 4060 | 60 | — | **non mesurable ici** |
| Mémoire ajoutée par la page carte (pire navigateur) | ≤ 300 Mo | 205 Mo (Chromium 205 ; Firefox 103) | **tenu**, marge incertaine |
| Prévision d'ensemble (30 tirages × 12 trimestres) | ≤ 2 s | — | **non mesurable ici** (absente au J0) |
| Suite de validation complète | ≤ 5 min en CI | — | hors de ce harnais (CI) |

Aucun budget n'est dépassé : aucune optimisation n'a été faite (règle : profiler et corriger au-delà de 20 % de
dépassement). Les pistes de la dernière section sont des propositions pour les auteurs du code concerné.

## Moteur

Paquet réel `data/jeu` (5 000 foyers, FIS-001), graine `0000-0001`, 180 mois (l'horizon d'une partie). Chaque
mois, une commande fixe le taux de la tranche 2 à sa valeur centrale du registre ± 0,001, en alternance, puis le pas
est chronométré (`avancer_mois`, empreinte d'état comprise). Création et agrégats : 10 répétitions. Durées en ms.

| Hôte | Création d'une partie (méd.) | Pas mensuel (méd.) | Pas mensuel (p95) | Agrégats par territoire (méd.) | Sorties par foyer (méd.) |
| --- | --- | --- | --- | --- | --- |
| Natif (Rust) | 10,2 | 2,13 | 2,96 | 0,31 | 1,45 |
| Python (PyO3) | 9,9 | 2,12 | 3,13 | 0,40 | 4,76 |
| WASM sous Node 22 | 17,3 | 4,57 | 7,06 | 0,58 | 5,50 |
| WASM, Web Worker de Chromium | 19,6 | 4,38 | 6,77 | 1,37 | 4,02 |
| WASM, Web Worker de Firefox | 23,2 | 4,68 | 7,16 | 0,87 | 5,32 |

En WASM et en Python, les agrégats comprennent l'analyse du JSON rendu, comme dans le pont du jeu.

- Les cinq hôtes donnent la même empreinte finale au mois 180 : la mesure ne change aucun résultat du moteur.
  `make perf` échoue sinon.
- Décomposition d'un pas natif (médianes) : copie de l'état 0,13 ms ; pas sans empreinte 1,86 ms (copie et
  FIS-001 sur les 5 000 foyers) ; empreinte de l'état 0,98 ms (sérialisation et BLAKE3 de tout l'état, population
  comprise).
- WASM est environ 2,1 fois plus lent que le natif, comme attendu.
- Sauvegarde après 180 mois : 196 Ko (cible de la spec : moins de 1 Mo).
- Mémoire linéaire WASM après 3 créations de partie et 180 mois : 9,7 Mo (1,1 Mo à l'instanciation).
- Prévision d'ensemble (J1), extrapolée à titre indicatif : 30 tirages × 36 mois × 4,7 ms donnent 5,1 s sur un
  seul cœur, contre 2 s au budget du J1. Avec 4 Workers, on serait vers 1,3 s. Le moteur du J1 sera différent
  (pas trimestriel, cœur macro), mais l'ordre de grandeur dit que la prévision devra être parallèle dès le J1, ou
  que le pas devra coûter moins de 1,8 ms par mois sur un cœur.

## Chargement

Serveur local du harnais (`perf/navigateur/serveur.mjs`) : gzip de niveau 6, `Cache-Control: no-store`, isolation
COOP et COEP. Chaque chargement se fait à froid, dans un nouveau contexte de navigateur ; 5 chargements par
navigateur, plus 3 sur la liaison simulée.

| Bloc | Brut | gzip |
| --- | --- | --- |
| Page (HTML, JS, CSS) | 62 Ko | 24 Ko |
| Module WASM du moteur | 563 Ko | 195 Ko |
| Données réellement chargées (`carte.json`, `menages.json`, `params.json`, `territoires.json`) | 751 Ko | 145 Ko |
| Total transféré au chargement à froid | — | **363 Ko** |
| Pour mémoire : tout `data/jeu`, `sources.json` compris | 765 Ko | 149 Ko |

Le temps avant interaction est mesuré de la navigation au premier dessin de la carte avec le calque du moteur (la
légende chiffrée est affichée), dans la page elle-même. Médianes : premier dessin à 0,19 s dans Chromium et à
0,24 s dans Firefox ; carte avec calque à 0,27 s et à 0,34 s. Le p95 reste sous 0,37 s.

`territoires.json` est demandé deux fois : une fois par la carte, une fois par le Worker (0,5 Ko, sans effet
mesurable).

## Rendu de la carte

Scénario : trois zooms au clavier (`+`), puis déplacement au clavier pendant 4 × 0,8 s (la carte est redessinée à
chaque image), puis 48 crans de molette alternés pendant 3,2 s. Le temps de chaque image vient de
`requestAnimationFrame`, qui est cadencé à 60 Hz. Les images par seconde sont donc plafonnées à 60 : on lit
surtout les images manquées et le coût du dessin.

| Navigateur, phase | Images/s | Images manquées | Coût du dessin dans le fil principal (méd. / p95) |
| --- | --- | --- | --- |
| Chromium, déplacement | 59,1 | 3 sur 194 | 0,23 / 0,5 ms |
| Chromium, zoom | 57,9 | 9 sur 309 | 0,22 / 0,6 ms |
| Firefox, déplacement | 59,7 | 2 sur 195 | 9,1 / 15,1 ms |
| Firefox, zoom | 58,4 | 6 sur 265 | 7,8 / 17,5 ms |

- Dans Chromium, le canvas 2D n'est pas tramé dans le fil principal mais dans le processus GPU, ici avec
  SwiftShader : le coût du fil principal ne dit rien du coût de tramage.
- Dans Firefox avec llvmpipe, le dessin d'une image prend 8 à 9 ms dans le fil principal, et le p95 atteint 15 à
  17 ms, à la limite des 16,7 ms d'une image à 60 Hz. Un profil ponctuel (enveloppes chronométrées autour des
  appels du canvas, hors harnais) attribue environ 9 ms par image aux 52 `fill()` des aplats hexagonaux, 1,2 ms
  aux 18 `stroke()` des contours, et moins de 1 ms au reste.
- Une mesure faite pendant une forte charge de la machine (moyenne de 47 sur 1 min) est tombée à 3,5 images/s dans
  Chromium et à 20 dans Firefox. Le rendu logiciel sature dès que le processeur est occupé.
- Sur la machine de l'humain, le résultat dépendra du GPU que le navigateur utilise. Un portable hybride met
  souvent le navigateur sur l'Iris Xe (cas défavorable, voir `machine_reference.yaml`). Il faut aussi savoir si le
  canvas 2D y est accéléré : c'est le cas habituel de Chrome et Edge sous Windows ; pour Firefox, ce n'est pas
  vérifié ici. Chrome et Edge sont installés côté Windows. Le champ `navigateur` de `machine_reference.yaml` reste
  à remplir par l'humain.

Statut : tenu en rendu logiciel, à 57,9 images/s au pire, soit plus de 95 % de la fréquence d'affichage. Ce chiffre
est indicatif et ne fait pas échouer `make perf`. Le budget de 60 images/s sur l'Iris Xe et la RTX 4060 est non
mesurable ici.

## Mémoire

Méthode : mémoire de l'arbre de processus du navigateur (PSS, plus la PSS passée en swap : le swap de WSL2 était
plein), lue dans `/proc/<pid>/smaps_rollup`. On mesure dans un navigateur neuf, d'abord avec une page vide, puis
après le chargement de la carte, puis après le scénario de rendu. L'indicateur est le surplus par rapport à la page
vide, au pire des deux instants.

| Navigateur | Page vide | Avec la carte, après chargement | Après rendu | Surplus retenu | Processus de la page |
| --- | --- | --- | --- | --- | --- |
| Chromium | 107 Mo | 192 Mo | 312 Mo | **205 Mo** | 148 Mo (renderer) |
| Firefox | 411 Mo | 514 Mo | 493 Mo | **103 Mo** | 92 Mo (contenu) |

- Le jeu lui-même pèse peu : tas JS de la page 2,8 Mo (Chromium), mémoire linéaire WASM 9,7 Mo au plus,
  canvas de 1920 × 1080 environ 8 Mo. Le reste est la mémoire propre au navigateur pour une page qui dessine :
  renderer, processus GPU avec ses caches de tramage logiciel, processus parent de Firefox.
- Le surplus varie fortement d'une mesure à l'autre selon la pression mémoire de la machine. Au fil des mises au
  point du harnais, on a relevé de 57 à 205 Mo dans Chromium et de 82 à 235 Mo dans Firefox. Toutes ces valeurs
  sont sous 300 Mo, mais la plus haute en est à 78 %.
- Un navigateur entier avec la page carte occupe 312 Mo (Chromium) et 493 Mo (Firefox, sans affichage). C'est
  à rapprocher de la contrainte de `machine_reference.yaml` : 93 % de la RAM déjà occupée au relevé.

Statut : tenu (205 Mo au pire, contre 300 Mo), avec une marge incertaine. À vérifier dans le gestionnaire des tâches
de Windows, sur le navigateur de l'humain.

## À mesurer sur la machine de l'humain (procédure proposée)

Le harnais ne lance aucun programme côté Windows : ce serait ouvrir des fenêtres sur le bureau de l'humain sans
qu'il l'ait demandé. Procédure manuelle (10 minutes) :

1. Dans WSL2 : `make dev` (ou `cd web && npx vite preview` après `npm run build`), puis ouvrir l'adresse dans Chrome
   ou Edge sous Windows.
2. Ouvrir DevTools, onglet Performance, et enregistrer un déplacement et un zoom de 5 s sur la carte. Relever les
   images par seconde et le GPU (`chrome://gpu` : ligne « Canvas : Hardware accelerated »). Le faire deux fois :
   navigateur sur l'Iris Xe, puis sur la RTX 4060 (Paramètres Windows > Affichage > Graphiques).
3. Ouvrir le gestionnaire des tâches du navigateur (Maj + Échap) et relever la mémoire de l'onglet et du processus
   GPU, avec WSL2 ouvert.
4. Reporter les chiffres et le navigateur dans `perf/machine_reference.yaml` (champ `navigateur`).

## Pistes, non appliquées (aucun dépassement)

| Piste | Gain attendu | Effet sur l'empreinte | Responsable |
| --- | --- | --- | --- |
| Carte : garder les aplats dans un canvas hors écran à l'échelle courante, puis ne faire qu'un `drawImage` pendant un déplacement ; redessiner les aplats à la fin d'un zoom | Firefox en rendu logiciel : de 9 ms à environ 1 à 2 ms par image (à mesurer) | aucune (affichage) | `dev-carte` |
| Carte : écarter aussi les colonnes hors de la vue, pas seulement les bandes de lignes | proportionnel au zoom | aucune | `dev-carte` |
| Moteur : ne pas reconstruire les foyers de FIS-001 à chaque pas tant que la population ne change pas (J0 : elle ne change jamais) | une partie de 1,7 ms par pas natif | aucune, si le calcul reste identique | `dev-moteur` |
| Moteur : empreinte incrémentale (préfixe constant de la population haché une fois), seulement si l'ordre de sérialisation le permet sans rien changer aux octets hachés | jusqu'à 1 ms par pas natif | doit rester **identique** au bit près, sinon à écarter | `dev-moteur`, `architecte` |
| WASM : passer `wasm-opt -Oz` (binaryen, absent de la machine) après `wasm-bindgen` | 15 à 30 % sur 195 Ko gzip | aucune si le module reste équivalent ; banc de déterminisme à relancer | `devops` |
| Prévision d'ensemble du J1 : un Worker par membre de l'ensemble dès le départ | facteur égal au nombre de cœurs | aucune (aucun parallélisme dans un pas) | `dev-interface`, `architecte` |

## Reproduire

- `make perf` : construction hors ligne (module WASM, interface dans `perf/.construction/web-dist`, roue Python
  dans `perf/.construction/py`, banc natif `perf/natif`), puis les mesures. Ajoute une ligne à
  `perf/historique.jsonl`. Dure moins d'une minute quand tout est déjà compilé, environ 2 minutes à froid.
- `uv run python perf/mesurer.py --rapide --sans-historique` : essai du harnais. Il existe aussi
  `--navigateurs chromium`, `--sans-navigateur` et `--sans-construction`.
- Code de sortie 1 dans trois cas : un budget mesurable dépassé de plus de 20 %, des empreintes finales qui
  diffèrent entre hôtes, un navigateur qui n'a pas pu être mesuré.
- La mesure est marquée `perturbee` dans l'historique si la charge sur 1 min dépasse la moitié des processeurs
  logiques. Deux lignes ne se comparent qu'à charge et pression mémoire voisines (champs `hote.charge`,
  `memoire_disponible_go`, `swap_utilise_go`).
