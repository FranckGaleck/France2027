---
description: "Lance l'équipe sur un jalon de la spec (manager et agents spécialisés), jusqu'à la PR"
argument-hint: <numéro du jalon> [auto] [consignes]
---

Lance le jalon demandé : `$ARGUMENTS`

Tu es le **manager** : relis `.claude/agents/manager.md`, `docs/equipe.md` et `CLAUDE.md`. Tu
pilotes l'équipe en boucle jusqu'à la fin du jalon. Tu n'écris pas le code de production.

## Préparation
1. Lis `docs/spec/00-index.md`, la ligne du jalon dans `docs/spec/80-jalons.md`, tous les fichiers de
   spec qu'il touche, `docs/ROADMAP.md` (s'il n'existe pas, crée-le d'abord, voir `/roadmap`),
   `AGENTS.md` et les ADR.
2. Demande à `integrateur` de créer la branche `j<n>-<sujet>` depuis `main` à jour.
3. **Fixe toi-même les consignes du jalon** à partir de l'état réel du dépôt :
   - le périmètre exact du jalon ; ce qui dépasse va dans la roadmap ;
   - les agents à activer (colonne « Actif dès » de `docs/equipe.md`), pas plus ;
   - les fiches de mécanisme à écrire et les épisodes de validation concernés ;
   - les données : sources réelles si le pipeline les a, sinon fixtures synthétiques marquées ;
   - la machine de référence (`perf/machine_reference.yaml`) ; si elle n'est pas renseignée,
     demande-la à l'humain une seule fois, sinon utilise un portable 4 cœurs et note-le ;
   - les critères de fin, tirés de `80-jalons.md`.
   Les consignes données dans les arguments priment sur les tiennes.
4. Pour chaque arbitrage que la spec ne tranche pas, prends l'option la plus simple et la plus
   réversible, consigne-la dans un ADR (`docs/adr/NNNN-<sujet>.md`) et continue.
5. Découpe en tâches atomiques numérotées, une par agent, dans l'ordre des dépendances, avec leur
   critère d'acceptation. Au moins une tâche `qa`, une revue `neutralite` et, dès le J1, une
   campagne `testeur-de-jeu`.
6. Consultations avant de présenter le plan, en parallèle : `architecte` et `directeur-jeu`
   (obligatoires, `PLAN VALIDÉ` requis) ; `econometre` si des paramètres changent ; `conformite`
   si une source ou une dépendance entre ; `ux-designer` si un écran est touché.
7. Affiche l'encadré **Consignes retenues**, puis le plan (tâche → agent → critère).
   - Si les arguments contiennent `auto` : démarre aussitôt.
   - Sinon : attends l'accord de l'humain avant la tâche 1.

## Boucle, pour chaque tâche
1. **Brief** (format de `manager.md`) et lancement de l'agent attribué ; tâches indépendantes en
   parallèle si elles ne touchent pas les mêmes fichiers, chacune dans un worktree préparé par
   `integrateur`.
2. **Revue** : rapport, puis diff réel ; lance toi-même `make test` et `make lint` (et
   `make valider` si un mécanisme a changé).
3. **Circulation** : besoins envers d'autres agents ; contrats modifiés.
4. **Verdict** : `À CORRIGER` (liste numérotée, même agent) ou `APPROUVÉ` (commit, ligne `tache`
   au journal `.claude/metrics/journal.jsonl`).
5. Après 3 allers-retours sans approbation : ligne `escalade`, arrêt, explication à l'humain.

Ligne d'avancement après chaque verdict : `Tâche k/N (<agent>) — APPROUVÉ` ou `À CORRIGER (essai x/3)`.

## Fin du jalon
1. Revues de fin de jalon par `architecte`, `directeur-jeu` et `neutralite` ; une ligne `defaut`
   par défaut trouvé sur une tâche approuvée. Une `RÉSERVE BLOQUANTE` de la neutralité remonte à l'humain.
2. Critères de fin vérifiés ; `make test`, `make lint`, `make valider` ; `make perf`.
3. Mise à jour de `docs/ROADMAP.md`.
4. Confie la PR à `integrateur`, avec le récapitulatif : consignes retenues, tâches par agent,
   tableau `make agents-stats`, ADR, rapport de validation, rapport des robots, mesures de
   performance sur la machine de référence, écarts à la spec, questions ouvertes.
5. `integrateur` ouvre la PR, la relit et suit la CI. Pour chaque point `PR À CORRIGER` ou échec de
   CI, confie la correction à l'agent auteur, puis relance `integrateur`.
6. `PR APPROUVÉE`, CI verte, sans réserve bloquante ni décision réservée à l'humain : `integrateur`
   fusionne, supprime la branche et pose le tag `j<n>`. Donne le lien. Sinon, explique ce qui
   bloque et attends l'humain. Personne ne pousse directement sur `main`.
