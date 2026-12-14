# ADR 0001 — Moteur en Rust ou en TypeScript (point de décision de fin du J0)

- Statut : acceptée
- Date : 2026-12-14
- Auteur : architecte (tâche 19 du J0), consulté : manager
- Références : `docs/spec/52-stack.md` (point de décision), `docs/spec/50-moteur.md`, `docs/spec/80-jalons.md`
  (critère « décision Rust ou TypeScript consignée dans un ADR ») ; ADR 0002, point 11 (règle de décompte) ;
  ADR 0003 (D1 à D16, A1, A2) ; `perf/rapport-j0.md` ; `.claude/metrics/journal.jsonl`.

## Contexte

`52-stack.md` recommande un moteur Rust compilé en WASM et en module Python, avec un repli en TypeScript :
« si l'outillage (compilation WASM, liaisons Python) a coûté plus d'un tiers du jalon, on bascule sur le repli
TypeScript avant d'écrire le premier modèle d'économie ». L'ADR 0002 (point 11) fixe la règle :

- **numérateur** « outillage Rust » : installation, liaisons WASM et Python, jobs CI moteur, WASM et Python,
  corrections dues à la compilation croisée ;
- **dénominateur** : toutes les tâches du jalon, en durée réelle d'agent et en allers-retours.

Cette règle est appliquée telle quelle. Les tests, fixtures, références, bancs de mesure et l'adaptateur de l'API
ne sont pas dans le numérateur : un moteur TypeScript en aurait eu besoin aussi.

## Décompte

### Source des durées

Le journal `.claude/metrics/journal.jsonl` ne porte aucune durée (seulement `essais` et `verdict`), et les
estimations des agents ne sont pas fiables : T1 (devops) déclare « environ 55 min » quand sa transcription en
compte 9,4 actives. Les durées réelles sont donc lues dans les horodatages des transcriptions des sous-agents de la
session du J0 (une par lancement, 33 au total, la présente tâche exclue) :

- **durée active** = somme des intervalles entre deux événements successifs, chacun plafonné à 5 min. Le plafond
  retire l'interruption de la session (environ 1 h 43, de 23 h 57 à 1 h 41 heure de Paris ; 2 h 43 pour T13), qui touchait toutes les
  tâches en cours (T8b, T9, T12, T13, T15) ;
- **outillage mesuré** = pour chaque appel d'outil qui relève du numérateur, temps de génération de l'appel plus
  temps d'exécution jusqu'au résultat. Relèvent du numérateur : commandes `rustup`, `cargo install`, `maturin`,
  `wasm-bindgen`, cible `wasm32`, `cargo deny`, `make wasm`/`make py`, compilateur C et éditeur de liens ;
  écritures dans `engine/crates/{wasm,py}/`, `rust-toolchain.toml`, `deny.toml`, `engine/Cargo.toml` et
  `.github/workflows/` (la CI entière est comptée, jobs Python et web compris : borne haute).

Dénominateur : **445,9 min actives** pour 33 lancements. Le temps propre du manager (135 min actives) n'y est pas ;
l'ajouter ferait baisser toutes les parts ci-dessous.

### Trois lectures

| Tâche | Durée active (min) | A. mesurée (min) | B. déclarée, requalifiée (min) | C. pessimiste (min) |
| --- | --- | --- | --- | --- |
| T1 devops, outillage initial | 9,4 | 4,6 | 5,2 (55 % déclarés) | 5,2 |
| T10 dev-moteur, moteur et liaisons | 21,9 | 4,4 | 8,8 (40 % déclarés) | 8,8 |
| T11 devops, CI moteur, wasm-bindgen, maturin, cargo-deny | 3,2 | 1,2 | 1,9 (60 % déclarés) | 1,9 |
| T12 dev-moteur, FIS-001 | 45,8 | 1,2 | 1,2 (liaisons et reconstructions seules) | 22,9 (50 % : tout son « outillage », tests et fixtures compris) |
| T17 dev-perf, mesures | 30,9 | 1,8 | 1,8 (banc natif hors workspace, roue maturin, build WASM) | 21,6 (70 % déclarés, harnais entier) |
| T13 dev-interface, pont Worker | 27,4 | 0,6 | 0,6 | 27,4 (tâche entière) |
| T16 qa, banc multi-hôtes | 20,9 | 0,3 | 0,3 | 20,9 (tâche entière) |
| Autres (T2, T3, T14, contrat population) | — | 1,9 | 1,9 | 1,9 |
| Toutes les autres tâches | — | 0 | 0 | 0 |
| **Total** | **445,9** | **16,0** | **21,7** | **110,6** |
| **Part du jalon** | | **3,6 %** | **4,9 %** | **24,8 %** |

- **A** sous-estime : elle ne voit pas les tours de réflexion sans appel d'outil (sur T1, T10, T11, elle donne
  48 %, 20 % et 37 % contre 55 %, 40 % et 60 % déclarés).
- **B** est la lecture retenue : parts déclarées par les agents pour les trois tâches d'outillage, appliquées aux
  durées réelles ; ailleurs, la mesure A, parce que ce que T12 et T17 appellent « outillage » (adaptateur d'API,
  fixtures, tests, harnais de mesure) n'est pas dans le numérateur de la règle.
- **C** compte tout ce qu'un agent a nommé outillage, plus la totalité du pont Worker et du banc multi-hôtes, qui
  existeraient avec un moteur TypeScript. C'est une borne volontairement absurde ; elle reste sous le tiers.

### Allers-retours

21 tâches au journal, 23 essais : 2 allers-retours, sur T4 (document de design) et T15 (carte), sans rapport avec
Rust. La revue qa a trouvé 4 défauts sur des tâches approuvées (D1 à D8) : assertions faibles, saut silencieux
d'un test de données, test de macro manquant. **Aucun n'est dû à l'outillage Rust.** Part de l'outillage Rust dans
les allers-retours : **0 sur 2**.

### Recoupements dans l'historique git (`git log j0-fondations ^main`, 33 commits)

- Fichiers du numérateur : 10 sur 236 (`engine/crates/wasm/*`, `engine/crates/py/*`, `rust-toolchain.toml`,
  `deny.toml`, `ci.yml`, `nightly.yml`, `Makefile`), 648 lignes ajoutées sur 27 575 hors données, verrous et
  fixtures (2,3 %, borne haute puisque CI et `Makefile` servent aussi Python et le web).
- Commits qui les touchent : 4 sur 33 (`ec2b834`, `5e7dd08`, `5481b19`, et `06de9d4` pour l'étape de validation de la CI).
- Liaisons : 356 lignes de Rust (`wasm` 156, `py` 200) contre 6 803 pour `core`, `api`, `econ` et `macros`.
- Corrections dues à la compilation croisée : une seule, d'environ 1 min (`test = false` dans `f27-py`, pour que
  `cargo test` ne cherche pas à lier libpython). WASM et PyO3 0.30 ont compilé du premier coup (rapport T10).

### Coûts hors règle, relevés pour mémoire

- Compilateur C absent de la machine (environ 10 min dans T1, `~/.local/bin/cc` hors dépôt) : propre à ce poste,
  il ne se reproduit pas en CI, mais un nouveau poste le paiera.
- WebKit impossible en local (bibliothèques système de Playwright) : sans rapport avec Rust ; se paierait aussi avec
  un moteur TypeScript.

## Décision

**Rust est maintenu.** La règle tranche : l'outillage Rust a coûté **4,9 % du jalon** en durée réelle d'agent
(3,6 % mesurés, 24,8 % dans la lecture la plus défavorable) et **0 aller-retour sur 2**, loin du seuil d'un tiers.
Pas de bascule vers TypeScript.

Ce que le J0 a démontré, au-delà de la règle :

- **Déterminisme** : empreinte BLAKE3 identique au bit près en natif, Python, WASM sous Node, Chromium et Firefox,
  sur 24 mois et 5 000 foyers (banc qa) ; WebKit reste à confirmer en CI.
- **Liquidation exacte** : l'amendement A1 de l'ADR 0003 calcule l'impôt en entiers `i128` ; en TypeScript, il
  faudrait `BigInt` (lent sur 5 000 foyers à chaque pas) ou une preuve de bornes sous 2^53.
- **Un seul moteur** : le même code sert le jeu (Worker), pytest, la validation (`make valider`) et le banc de
  performance.
- **Performance** : pas mensuel de 2,1 ms en natif et de 4,4 à 7,2 ms en WASM dans un Worker (budget 20 ms) ;
  module de 195 Ko gzip ; sauvegarde de 196 Ko après 180 mois.

## Alternatives écartées

- **Bascule vers TypeScript** : la règle ne la déclenche pas. Elle coûterait le portage de 6 803 lignes de moteur
  et de FIS-001, une bibliothèque mathématique maison, la liquidation en `BigInt`, un processus Node pour le
  calibrage Python, et un nouveau banc de déterminisme. `52-stack.md` place la bascule « avant d'écrire le premier
  modèle d'économie » ; FIS-001 est écrit, la fenêtre se referme.
- **Hybride** (TypeScript dans le jeu, Rust pour la validation) : deux moteurs qui divergent, contraire au
  critère 2 de `52-stack.md`.

## Conséquences pour le J1

### Prévision d'ensemble : parallèle entre membres dès le J1

La prévision extrapolée (30 tirages × 36 mois × 4,7 ms) prend 5,1 s sur un cœur, pour un budget de 2 s. Règles :

1. **Parallélisme entre membres seulement**, jamais dans un pas (`50-moteur.md`, ADR 0003-D7).
2. **Navigateur** : un groupe de Workers de prévision, distinct du Worker de la partie, de taille
   `min(membres, max(1, hardwareConcurrency − 1))`, plafonnée à 4 au départ (environ 10 Mo de mémoire linéaire
   par instance) ; dev-perf ajuste le plafond sur mesure. Le module WASM est compilé une fois puis transmis aux
   Workers ; chaque membre part de l'instantané de l'état courant (format de D9) et d'une graine dérivée par un flux
   nommé (D5). La façon de dériver cette graine sera fixée par l'amendement du J1.
3. **Agrégation dans l'ordre des indices des membres**, jamais dans l'ordre d'arrivée : le résultat ne dépend pas de
   l'ordonnancement. Un test compare le résultat parallèle au résultat séquentiel, au bit près.
4. **Pas de threads WASM** (atomics, `SharedArrayBuffer`, wasm-bindgen-rayon) : ils exigent l'isolation COOP et COEP
   chez l'hébergeur et une chaîne nightly, et ouvrent la porte au parallélisme dans un pas.
5. **Python** (validation, calibrage) : un processus par membre (`concurrent.futures`) ; on ne libère pas le GIL
   au J1.
6. **Coût par pas** : l'empreinte coûte 0,98 ms sur les 2,13 ms d'un pas natif. Une prévision n'a besoin que de
   l'empreinte finale de chaque membre. Un mode sans empreinte intermédiaire est une option du J1, à décider par
   amendement de D4 et D12 si la mesure le justifie. La spec prévoit aussi un bloc économique trimestriel : 12 pas
   au lieu de 36.
7. dev-perf ajoute la prévision d'ensemble à `make perf`, avec son budget et la règle des 20 % de dépassement.

L'API de prévision (D12) et la dérivation des graines des membres (D5) changent un contrat : elles passent par un
amendement de l'ADR 0003 au début du J1, avant le code.

### Autres conséquences

- La chaîne reste épinglée (ADR 0003-D13). Les liaisons n'évoluent que par amendement de D12.
- devops : documenter le compilateur C et `LD_LIBRARY_PATH` comme prérequis hors dépôt. Le premier passage de la CI
  sur GitHub valide le cache de `wasm-bindgen-cli`, l'action `taiki-e` et WebKit (la CI fait foi, ADR 0002-D12).
  `wasm-opt` est réévalué pour le budget de téléchargement, jamais avec `--fast-math`.
- manager : inscrire au journal une durée active mesurée (horodatages des transcriptions) et une part d'outillage
  par tâche, pour que la mesure du J1 ne repose plus sur des estimations.

## Conditions de révision

La décision est revue, par un nouvel ADR qui chiffre le portage, si l'une de ces conditions se produit :

1. Au J1, la même méthode donne une part d'outillage Rust supérieure à un tiers du jalon, ou à la moitié de deux
   tâches moteur consécutives.
2. Une divergence d'empreinte entre hôtes (WebKit en CI notamment), imputable à la chaîne WASM, n'est pas corrigée
   en une passe.
3. Un maillon de la chaîne (`wasm-bindgen`, PyO3, maturin) casse durablement : abandon, ou incompatibilité avec la
   version de Python du projet, sans remplacement en moins d'un jour d'agent.
4. Le module WASM du moteur dépasse 1,5 Mo gzip après `wasm-opt` et menace le budget de téléchargement de 5 Mo.

Ne sont pas des motifs de bascule :

- un dépassement du budget de calcul : TypeScript serait plus lent et n'a pas d'entier 128 bits natif ;
- le coût propre à un poste (compilateur C absent).

Après le J1, chaque mécanisme écrit en Rust renchérit le retour en arrière : la décision devient pratiquement
irréversible.
