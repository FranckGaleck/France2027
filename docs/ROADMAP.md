# Roadmap

Tenue par le manager. Source des jalons : `docs/spec/80-jalons.md`. Une fonctionnalité hors du jalon
en cours s'inscrit ici, pas dans le code.

| Jalon | Objet | État |
| --- | --- | --- |
| J0 | Fondations : moteur minimal déterministe, pipeline, registres, un mécanisme de bout en bout (IR) | clos le 2026-12-14, avec IR-REC en échec par décision écrite (voir bilan) |
| J1 | Tranche verticale « Budget 2028 » | en cours (branche `j1-budget-2028`), ADR 0004 |
| J2 | Fiscalité complète | à faire |
| J3 | Politique complète | à faire |
| J4 | Europe et monde | à faire |
| J5 | IA et marchés | à faire |
| J6 | Retraites et protection sociale | à faire |
| J7 | Bêta publique | à faire |

## Bilan du J0 (branche `j0-fondations`)

| Critère de fin | État |
| --- | --- |
| `make test` et `make lint` verts | tenu |
| Épisode IR-REC dans ± 3 % | **non tenu** : médiane 94,070 Md€ (−3,9 %) après une passe de correction ; clos par décision écrite de l'humain (`validation/decisions.yaml`, ADR 0002 décision 16) |
| Même empreinte après rejeu dans Chromium, Firefox, WebKit et Python | tenu sur natif, Python, Node, Chromium et Firefox ; WebKit prouvé par la CI de la PR |
| Fiche FIS-001 validée | tenu (statut `implementee`) |
| Sources vérifiées par le vérificateur | partiel : les 37 paramètres légaux sont sourcés sur des sources vérifiées ; 47 entrées sur 79 du registre restent `a_verifier` (CGI sur Légifrance, inaccessible aux agents ; brochure IR 2025 et BOFiP ajoutés pour la composition du RFR) |
| Budget de performance mesuré sur la machine de l'humain | tenu pour tout ce qui est mesurable sous WSL2 ; images par seconde sur Iris Xe et RTX 4060 à mesurer à la main (`perf/rapport-j0.md`) |
| Décision Rust ou TypeScript dans un ADR | tenu : ADR 0001, Rust maintenu (outillage Rust 4,9 % du temps actif) |

## J1 — prérequis, dans l'ordre

### Décisions de l'humain avant le lancement
1. Rythme (design.md §15, décision 1).
2. Sens de « finir une partie » pour le critère du J1 (décision 2 ; recommandation : partie de 3 ans).
3. Famille choisie et arbres ouverts (décision 3).
4. La décision 4 (études et C1) suit la lecture (a) par défaut, sauf objection avant la fiche JEU-001.
5. Vérifications manuelles : CGI art. 1417 IV et les 9 articles du barème sur Légifrance, liens JORFTEXT
   des lois 2025-127 art. 2 et 2026-103 art. 4 ; procédure de mesure graphique de `perf/rapport-j0.md`
   (10 min, champ `navigateur` de `perf/machine_reference.yaml`).

### Contrats avant le code (architecte)
- Amendement A4 de l'ADR 0003 : API de prévision d'ensemble et graines dérivées des membres (D5, D12),
  unités de jeu dans `parametre.schema.json` (A2), commande atomique sur plusieurs paramètres (A1-4),
  politique de version des sauvegardes (incrément à chaque fusion, `VersionIncompatible` sans migration
  avant la bêta, un `.sav` par version, sha256 figé), ordre des champs de `Etat` et cache des foyers de
  FIS-001 (empreinte incrémentale, mesure dev-perf).
- Prévision d'ensemble parallèle dès le J1 : groupe de Workers, résultats agrégés dans l'ordre des
  membres, test « parallèle = séquentiel au bit près » (budget : premier retour < 300 ms, ensemble ≤ 2 s).

### IR-REC, première tâche économique
- La décision du J0 expire quand `jalon_courant` passe à 1 : `make valider` et la CI redeviennent rouges.
  Ordre : contrôle du sommet choisi et écrit avant tout calcul par un agent autre que l'auteur de la
  population, sur une source hors impôt ; correction ; puis incrément du jalon courant. Sinon, IR-REC
  reste un épisode de calibrage et la validation passe par un épisode distinct (IR-2020 ou QF-2013).
- Condition (neutralité R1, directeur de jeu) : le levier du barème, le PFU, le régime des impatriés (L3)
  et les gagnants et perdants par décile ou par région ne sont pas exposés tant que le sommet n'est pas
  corrigé ou que son biais chiffré n'est pas affiché.
- Mesurer le rendement d'un point de taux par tranche, modèle contre chiffrage publié (econometre).
- Leviers liés au couple et à l'âge : contrôle de situation familiale (36,0 % contre 31,4 %) et source
  d'âge avant exposition ; imputer 2OP et les revenus au quotient (data-scientist).
- Supprimer la seconde implémentation Python de FIS-001 (`pipeline/population/fiscal.py`) : comparaison
  en pytest, puis fonction pure de liquidation exposée par la liaison Python.
- Oracle Fraction : arrondi de B et cas à 0,25 part (qa, dev-moteur) ; grille complète 2025 en CI
  nocturne. `REJEU_DIVERGENT` pour une commande refusée au rejeu (dev-moteur).
- Rapport de validation : « contrôles C3-C4 utilisés pour choisir la forme a priori, non indépendants ».

### Jeu et interface
- Fiches en premier : `POL-` (rejet prévu, horizon *h*, aversion à la perte, popularité vers capital
  politique), puis `JEU-001` (econometre auteur). Unités de jeu (capital politique, capacité, places).
- Boucle mensuelle jouable tôt sur un seul levier (barème de l'IR), partie test interne par
  `testeur-de-jeu` à mi-jalon, puis les 12 leviers.
- Atelier de loi par étapes : règles affichées tout de suite, prévision progressive, « Déposer » actif à
  ensemble complet, test coût affiché = coût payé ; amendement de design.md §5 et §6.4 (directeur-jeu).
- Étiquette « effet mécanique, avant comportements » sur toute variation, testée à la hausse et à la
  baisse (dev-interface, qa).
- Refus de commande structurés (code, paramètre envoyé, contrainte, paramètre lié, valeur admissible),
  bornes exposées par le moteur, messages dans les unités du joueur.
- Carte : domaine de couleur fixé pour la partie, classes chiffrées, échelle divergente neutre pour les
  variations, palette sans teinte de famille politique pour les calques économiques (directeur-artistique),
  médiane de l'ensemble de graines avec sa bande ou population plus grande, clic vers la fiche du
  territoire, infobulle qui ne masque pas la région, sélecteur de calque, curseur temporel, carte branchée
  sur la partie du joueur, outre-mer désagrégé dès que les données le permettent ; cache des aplats en
  déplacement (perf Firefox).
- Écran Sources : mention « Source : DGFiP, statistiques de l'IR (impots.gouv.fr), mise à jour du
  <date> », licence Etalab 2.0, une ligne par classeur ou par lot.
- `ux-designer` actif dès le début ; `playtest/criteres.yaml` publié avant la première campagne ; 5
  testeurs extérieurs recrutés tôt.
- Contenu (revues de design.md v2) : K3 instabilité par mobilisation en extension `FIN-` ; C7 variable de
  crédibilité ; K1 « adjudication critique » en règle de jeu ; réserve de neutralité pour chaque nœud ;
  classement de capacité vérifié par institutions-fr et eco-travail (SD2, SD4, L3, L4) ; robots qui
  rapportent blocages de capacité et réserves actives ; sources D1 (Code du travail L3231-4) et asymétrie
  TVA à vérifier ; crédit d'impôt par enfant et imposition individuelle jouables (J1 ou J2).

### Outillage et qualité
- devops : documenter les prérequis hors dépôt (compilateur C dans `~/.local`, `LD_LIBRARY_PATH` de
  Playwright) ; port et dossier de build configurables pour les e2e locaux ; `wasm-opt -Oz` sans
  `--fast-math`, banc de déterminisme relancé ; WebKit sur chaque PR.
- conformite : licence de l'export 2042 (clause générale du portail) ; numpy et CC0-1.0 ; nettoyage du
  point ouvert 2 de `docs/licenses.md`.
- Page de banc hors du build de production (avant la bêta).
- CI : `F2027_EXIGER_MOTEUR=1` aussi sur le job web (vitest) ; `web/test-results/` envoyé en artefact
  quand le job web échoue ; types de commit `perf` et `ci` à ajouter ou à proscrire dans la convention.
- Journal des tâches : durée active mesurée et part d'outillage par tâche (condition de révision 1 de
  l'ADR 0001).
- Alignement de `docs/spec/60-validation.md` sur l'épisode IR-REC (tranches de RFR au lieu de déciles).
- Épisodes à préparer : IR-2020, QF-2013.

## Au-delà du J1
- J2-J3 : tester le rythme de la partie de 3 ans avec des testeurs extérieurs (décision 2 de l'humain).
- J2 : 30 000 ménages, oracle OpenFisca, départements, tous les impôts, binaire `menages.bin` (budget
  0,3 Mo).
- Capital diplomatique au J4 ; zones franches reportées (design.md §6 et §9.2).
