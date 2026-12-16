# Relais du manager — J1 (reconstitué le 2026-12-14 après le plantage de WSL)

## Série de 10 tâches approuvée par l'humain le 2026-12-15 (au moins la moitié sur l'expérience)
1. ux-designer J1-UX4 — lancée
2. dev-interface J1-B4b (boucle jouable, démo interne v0 le 23 décembre) — lancée (place développeur 1)
3. designer-evenements J1-EV3 — lancée
4. narrative-designer J1-N11 — lancée
5. panel-joueurs J1-PJ0 (passage 0 sur maquettes) — lancée ; puis chaque semaine (protocole §13.6)
6. dev-ux J1-DX1 (écran de fin du mois 12, révélation, crochet de rejeu, carte de fin DIF-3) — **en attente** d'une place de développeur (après J1-B4b ou J1-C1-3c)
7. econometre J1-C1-V1 (MAC-001 et TRA-001 en validee, contrôle RDT-IR-G) — lancée ; FIN et FIS en validee dans une seconde étape après J1-C1-FIS7
8. eco-fiscalite J1-C1-FIS7 (levier IR global, réserves FIN et FIS, leviers.yaml) — lancée
9. data-engineer J1-C1-3c (ADR 0005-A1, 0003-A6 : séries, contraintes, unités CO2, textes_prepares, fusions) — lancée (place développeur 2)
10. dev-moteur J1-C1-4 (cœur macro, A6, A7 points 1-2, retrait du multiplicateur, carbone) — **en attente** de J1-C1-3c et des fiches validee

Besoins entre agents à créer en tâches. Cocher en supprimant la ligne une fois la tâche lancée.

## Chemin critique C1 (cœur macro) et barème
- Revues avant `validee` de MAC-001, TRA-001, FIN-001, FIS-002 à 005 : eco-travail (R2) FAIT, neutralite (N9) FAIT ; FAIT : econometre (J1-C1-R1), verificateur-sources (VS4) ; en cours : econometre (J1-C1-R3, statuts et RDT-IS), eco-macro (J1-C1-M2, réserves R-M et R-T), eco-fiscalite (J1-C1-FIS6, barèmes a(r) et c(r), bloquant pour C1-4). Puis architecte (champs `etat_depart` figés avec eco-macro et eco-fiscalite, `ExogenesTrimestre`).
- data-engineer C1-3b : μ_k (entrées-sorties), revenus distribués, détention de la dette ; recettes_observees, assiettes_legales, depenses[θ][k], chômage, APUL, retraités, part taux normal ; tranches de salaire (jeu et 2012) ; champs `question_etude` et `localisation_c2` au schéma des fiches ; `B10-biais-sommet-ir.json` dans `data/jeu/`.
- dev-moteur C1-4 : MAC/TRA/FIN + `pib.croissance_annuelle` (ADR 0010-A1 point 8) ; retirer le repli `avec_parametres_jeu`, constantes v2 et contrôle SHA256SUMS en Rust ; READMEs du moteur.
- econometre C1-5 (CICE) ; C-B10-b (calage foyers par tranche) avec data-scientist en phase C, avant le 15 janvier pour la décision, reconstruction groupée.
- devops : unités `euros_par_tonne_co2`, `tonnes_co2` (décommenter `fiscal.energie.carbone.taux`) ; motif `J1b` dans le schéma des épisodes ; `tools/check_exposition.py` (spécification rendement d'un point §5).
- Relevés humains : AFT (maturité, titres indexés), Trésor-Éco 371, textes de loi (CSS, CGI, CIBS…), directives 2006/112/CE et 2022/2523.

### Suites de la revue de neutralité J1-N9 (`docs/neutralite/revue-c1-fis-j1.md`)
- eco-fiscalite, après J1-C1-FIS6 (barèmes) : R-P1 (domaine du déficit selon l'échantillon de la source), R-P2 (`I_0` mesuré au départ, avec politologue), R-P3 (indexation du point d'indice en `hypothese_de_jeu`, bandeau dans les deux sens), R-P5 (renommer `ue.pilier2.taux_minimum` → `jeu.is.plancher_pilier2`, avec eco-europe), R-F2a (règle 4 de D2 dans FIS-002 et `leviers.yaml`), R-F2b (« levier à fort rendement »), R-F3 (Limites de φ = 1 en baisse), R-F4 (biais IS « bénéfices fixes », règle BIAIS-COMMUN 5 %), `AUT` avant/après IS (réponse d'eco-macro J1-C1-M2), remarques de forme FIS-005.
- `leviers.yaml` (R-L1) : barème avec `biais: levier.biais.sommet_ir` et condition IR-REC vert ou B10 affiché ; conditions de la CSG reprises de `demo.yaml` ; règle BIAIS-COMMUN en en-tête. Confier à eco-fiscalite avec la tâche ci-dessus.
- Au passage en `validee` : `neutralite: favorable_avec_reserves` dans les `revues` des 7 fiches, renvoyant à la revue.
- narrative-designer : textes des biais `benefices_fixes` et `emissions_fixes` (deux faces ; dire que l'effet sur les émissions n'est pas calculé) ; bandeau de D2 (R-P3) ; fragments de K1 symétriques (R-P4 : déclenchement par la seule prime, aucune mesure désignée, décrue rapportée comme la montée).
- game-designer-equilibrage : robots, vérifier que « déficit » ne domine pas sur 12 mois ; si oui, corriger par l'information, les objectifs ou le seuil de K1, jamais par les β.

### C1-4, point « types et données » (2026-12-16, commit ac05eb9 dans le worktree de dev-moteur)
- Décisions : `revisions_actives` = 0 ; étapes 8, 10, 11 de JEU-001 hors de C1-4 ; leviers `expose: false` refusés par `levier.ferme` (voulu) — **le manager fixe la liste `expose` par décision écrite avant la fusion de C1-4**, pour que la démo interne garde au moins un levier.
- econometre (tâche à lancer, accord humain) : inscrire `jeu.conseillers.nb_membres` (30), `quantile_bas` (0,10), `quantile_haut` (0,90), `jeu.publication.delai_trimestres` (1), `jeu.publication.revisions_actives` (0), `jeu.calendrier.indice_bilan` (12) et `indice_fin` (36) — hypothese_de_jeu, table de JEU-001 ; puis le lot `fix(params)` au signal de dev-moteur : seuils TRA-001 0,9 et 1,8, retrait de `macro.multiplicateur.depense.an1` (make i18n, clé en), décommenter `fiscal.energie.carbone.taux` (euros_par_tonne_co2, legal, indexation aucune).
- data-engineer (tâche à lancer, accord humain) : clé `leviers` dans params.json (liste triée par id, {id, parametres triés, fiche, episode, biais, etiquette, expose, etat, motif, conditions, parametre_propose}) dans la même régénération que le carbone ; `macro.json` v2 selon le contrat que dev-moteur fige dans `DATA_CONTRACTS.md` : etat_depart en (t0−1, t0), EBE, achats et investissement publics en volume, bloc `calage` (E^cons, E^inv, E^EBE, δ^cal, τ^pub, w^pub_0, b^pub), `coefficients.mu_P` (absent, lu par la section 1), `mu_G_achats`, `unites.periodes`, valeurs de départ du fournisseur « FIN-001 non branché » (taux apparents, D2, D3, part_transferts par segment).

### C1-4, point « état et équations » (2026-12-16, commits 0f5ac25 et b9edf1b chez dev-moteur)
- Contrat `macro.json` v2 figé dans `docs/DATA_CONTRACTS.md` (bloc strict `coeur`, `segments[].part_transferts`) : base du brief de data-engineer.
- Décisions : flottants de calage sans arrondi (repr f64 la plus courte, contrôle de relecture) ; `mu_G_achats` ≈ 0,242 converti par data-engineer selon M3 ; `taux_epargne_reference` (s̄^2017) dans `macro.json` avec sa source (econometre peut contester).
- Manques v1 pour data-engineer : `mu_p`, `taux_epargne_reference`, `part_transferts`.

### J1-B4c (2026-12-16) — correction de la boucle après C1-4
- Cause : refus `HORS_CALENDRIER` du prix du budget en septembre écrasait la prévision ; l'interface range maintenant le refus à part (« chiffré en octobre »).
- dev-moteur (non bloquant) : lecture `prixAuMois(commande, mois_de_depot)` si directeur-jeu veut le prix dès septembre (maquette « Prix si le texte est déposé en {mois} ») ; `date_possible` du refus `calendrier.texte_budgetaire` (aujourd'hui `null`) ; `depuis_lancement[].reference` peut être `null` côté Rust alors que le contrat le dit non nul.
- directeur-jeu : prix du budget en septembre ou « chiffré en octobre » ?
- dev-interface (plus tard) : brancher `macro.json` dans le pont (`DonneesBrutes`, `executeur.ts`, `donnees.ts`) quand la v2 du jeu existe.
- dev-ux : importer `DepuisLancement` et `PositionPublie` depuis `moteur/types` dans `fin/types-attendus.ts`, puis retirer le ré-export de `vue-a-venir.ts`.
- **Méthode du manager** : `make e2e` en local (Chromium avec les bibliothèques extraites) avant d'approuver une tâche qui touche web/ ; CI suivie après chaque push.

### J1-C1-4 intégré (2026-12-16) — cœur macro MAC-001 et TRA-001
- Références régénérées une fois (partie_j0, banc_j0, sauvegarde v2, vecteurs d'alea) ; version_format 2 ; make test, lint et valider verts sur l'arbre intégré (IR-REC couvert par décision).
- Décision confirmée : `vue_joueur.leviers` = `null` quand la clé est absente (repli de l'atelier gardé pour la démo interne), `[]` = tous fermés.
- Le cœur ne tourne sur le vrai paquet qu'avec `macro.json` v2 (data-engineer) ; aujourd'hui seulement sur la fixture `engine/tests/fixtures/macro_v2.json`.
- data-engineer : `macro.json` v2 du jeu (bloc `coeur`, flottants les plus courts, `mu_G_achats`, s̄^2017, `mu_p`, `part_transferts`, parts des tranches normalisées) ; `nature` (observe/scenario) dans l'historique initial.
- eco-macro : définition de E^EBE (−187 Md€ sur la fixture) avant le vrai `macro.json`.
- devops et qa : empreinte de prévision et partie avec `macro.json` dans le banc multi-hôtes (A4b point 25) ; `tools/leviers.py`.
- dev-perf : `perf/mesurer.py` avec `macro.json`.
- dev-interface : fondre `vue-a-venir.ts` dans `moteur/types.ts` ; brancher les composants de dev-ux.
- CICE non mesurable tant que FIN-001 n'est pas branché et FIS-006 pas `validee`.

### J1-C1-P5 (2026-12-16) — lot fix(params) prêt, intégré par dev-moteur dans sa branche
- Commit 3efc507 sur la branche locale `worktree-agent-a7d997c1544a2e455` (worktree à garder jusqu'à l'intégration de C1-4 ; ne pas le pousser seul : unité CO2 inconnue du moteur actuel).
- eco-fiscalite : mettre à jour la table de FIS-005 (taux carbone `source`, plus en commentaire ; page du guide 2026 p. 8-9 ; pas de 0,01 €/tCO2).
- verificateur-sources : confirmer le 31 % de Mésange p. 46-47 (source des seuils 0,9 et 1,8 de TRA-001).

### C1-4, point « publication et prévision » (2026-12-16, commits 9828b17, 6b96191, 2ea803f chez dev-moteur)
- `macro.json` v2 en 4e argument facultatif (wasm 5e, py `macro_json=`), v1 refusée ; T^dir par FIS-001 ; trimestre réel au 3e mois ; prévisions Ans3 et Ans10 sur les 7 variables avec `reference {mediane, bas, haut}`. Fixture `engine/tests/fixtures/macro_v2.json` (valeurs de fixture, pas le fichier du jeu).
- **Bloquant pour les vraies données — eco-macro** : sur la fixture, `ecart_ebe` = −187 Md€ par trimestre. L'EBE de MAC-001 (S11 + S12 + EI) n'est pas « PIB − rémunérations − impôts nets » (cette identité couvre toute l'économie, dont APU, ménages hors EI et loyers imputés, ISBLSM). Revoir la définition de E^EBE et de l'invariant I4 avant que data-engineer la calcule.

### Suites de J1-DX1 (2026-12-16) — fin du mois 12 intégrée
- Décision du manager : journal de la « une » = `journaux[rang mod 6]` (commentaire de `presse_une.yaml`, blocs alternés) ; ux-designer aligne `docs/ux/j1-moments.md` §5.6.
- dev-interface (lot suivant) : brancher `<Revelation>`, `<EcranFin>` (remplace `data-testid="fin"` de `JeuApp.tsx`), `unesNouvelles` + `<MomentUne>` après chaque avance, `<BulleGuide>` à la place de `jeu/ecrans/Bulle.tsx` ; état « plus tard » distinct de « vue » dans `Jeu` ; identifiants DOM stables des cibles des bulles ; réglage « moins d'animations » ; ranger `RevelationA7` et `FaitPublic` (`fin/types-attendus.ts`) dans `vue-a-venir.ts` ou le pont.
- dev-moteur (A7, EV-M) : `revelation.parametres_determinants` et `erreurs_de_prevision` avec champs D9 ; `publications.depuis_lancement` ; `VueJoueur.faits` ; trait de la ministre ; `personnage` sur `carte.choix` ; `ecole` du monde ; D6 (temps 3 « pari d'avril »).
- narrative-designer : fragments `fin_carte.yaml` (table §5.1 provisoire dans `web/src/fin/carte/faits.ts`) ; `textes.rejeu.aide.exemple` ; seuils des accroches de variation.
- directeur-artistique : polices embarquées de la carte de fin.
- devops : variables de build `VITE_F2027_ADRESSE_STEAM`, `VITE_F2027_DOMAINE`, `VITE_F2027_STUDIO` (https seulement) ; WebKit en CI pour `fin.spec.ts` ; contrôle « pas de repli de levier dans une construction publique ».
- dev-perf : mesurer la vrille de la « une » et la chute du triangle sur les téléphones de référence (60 i/s mesurés en Chromium émulé, sans ralentissement du processeur).
- Humain : nom du studio et domaine à fournir le moment venu (variables de build, aucun lien avec ses comptes).

### Point de départ de C1-4 (2026-12-16) — décisions du manager
- FIN-001 `brouillon` : C1-4 code `EntreesFinances` avec un fournisseur « FIN-001 non branché » (taux apparents de départ, dépenses et transferts sur le sentier de référence). I5, I6, IS et effets macro des leviers fiscaux non testés tant que FIN-001 n'est pas `validee`. Confirmation demandée à eco-macro et eco-fiscalite.
- **Tâche à proposer à l'humain** : FIN-001 et FIS-006 vers `validee` (eco-fiscalite : `domaine_validite` de β_d, exposer T^D2 et S^D3 ; econometre et verificateur-sources : lecture de Baldacci-Kumar p. 17 ; revues eco-travail et eco-macro pour FIS-006 ; relevés humains non bloquants selon SOURCES-FERMEES).
- eco-macro : préciser dans MAC-001 que le « sentier exact » ne tient qu'avec N^pub = 0 et E^cons = E^inv = 0 (Y^nm croît à g_PA, pas g*).
- data-engineer : recopier `leviers.yaml` dans `params.json` (clé `leviers` absente), avec `etat`, `motif`, `conditions`, `parametre_propose`.

### Suites de J1-C1-M3 (2026-12-16) — MAC-001 et TRA-001 `validee`
- dev-moteur C1-4 : à lancer. Liste de M3 (ordre des calculs, `A` hors état, κ dans `Donnees`, `EtatMacro`, `EurosParTete`, `AUT` sur `EBE_{t−1}`, EBE par τ^cot + CICE_t et flux D.39, écarts de calage en données, tests du point 10, barèmes sous FIS-006 fusionnables seulement si FIS-006 `validee`, sinon c^TRA ≡ 0, seuils lus dans les paramètres).
- data-engineer P3 (avant ou pendant C1-4) : valeurs t0−1 (salaire moyen, chômage, emploi public, population active, EBE), t0 des nouveaux champs (achats et investissement publics en volume, EBE S11+S12+S14A), période des flux dans `unites`, écarts E^cons, E^inv, E^EBE, δ^cal (τ^pub = D121/D11, 30,08 %), w^pub_0 et b^pub, μ_G sur base achats (≈ 0,242), normalisation exacte m_k, table des tranches 2012, contrôle I4 en t0 dans `make data-check`.
- eco-fiscalite : exposer T^D2_t et S^D3_t séparément dans FIN-001.
- neutralite et eco-fiscalite (avis, lot hebdomadaire) : choix w^pub_0 = rémunération par tête (effet comptable d'un emploi public × 1,51 par rapport au salaire brut ; écart de calage des APU de +31 à −1,3 Md€).
- verificateur-sources : paragraphe et page du SEC 2010 sur la production non marchande évaluée au coût.
- econometre : grille de sensibilité CICE recentrée sur 0,9 ; tolérance du contrôle de masse ; `fix(params)` des seuils dans la PR de C1-4 ; inscrire l'ensemble `jeu.conseillers.*` dans params.json (absent).

### Suites de J1-B4b (2026-12-16) — boucle jouable v0 intégrée
- Décisions du manager :
  1. Repli de l'atelier sur le barème de l'IR (tranche de test, biais `sommet_ir` affiché, `provisoire: true`) **admis pour la démo interne v0 seulement**. Interdit dans tout paquet public : il disparaît quand le moteur expose `leviers` (C1-4, levier IR global FIS-007). devops : contrôle qui refuse le repli dans une construction publique.
  2. Masquage de « Déposer » hors du mois de dépôt admis comme règle d'affichage provisoire ; dev-moteur ajoute le refus `HORS_CALENDRIER` (ou fenêtre de dépôt dans `Prix`, D2) dans C1-4 ou EV-M1 — la règle du jeu doit vivre dans le moteur.
- dev-moteur C1-4 : `textes_prepares` et lots de la paire (D4) ; `publications.depuis_lancement`, `prevu`, `position` (D8) ; leviers exposés ; **ensemble `jeu.conseillers.*` absent de `data/jeu/params.json`** (membres = 0, prévision « sans ensemble » sur vraies données ; F7 visible seulement avec l'ensemble de test) — à inscrire (econometre) ; agenda ordonné (D5) ; hypothèse de croissance (D6).
- dev-moteur section 21 : commande de lancement (famille, objectifs ; D1, D7).
- architecte : D3 (lieu des brouillons, perdus au rechargement).
- A5 / EV-M : cartes d'événement (E1), choix des fragments de la ministre, popularité, mouvements, `Prix.insuffisance`.
- dev-ux : points d'accroche `data-bulle`, `data-testid`, `.session`.
- dev-interface (lot suivant) : `levier_affiche` en clé i18n ; bulles vues sauvegardées (réglages de l'hôte) ; ordre de la paire par parité de la graine quand le moteur le sert ; `format.signe.*` (ADR 0008-A2).
- Outillage : Chromium headless tourne en local avec libnss3, libnspr4 et libasound extraites dans le scratchpad (méthode de dev-interface) ; Playwright local 14/14.
- panel-joueurs : passage 1 possible sur la v0 dès maintenant (boucle juin → octobre, emplacements marqués).

### Suites de J1-C1-FIS7 et J1-C1-A2 (2026-12-15)
- MAC-001 et TRA-001 : toutes les revues rendues (favorables ou avec réserves). eco-macro J1-C1-M3 lancée (P1 : alignement sur ADR 0003-A8, réserves M1, M2, T1 à T3, forme du champ `revues`). Puis passage en `validee` par le manager.
- dev-moteur C1-4 : brief après M3 et prérequis P2 (FIS-006 `validee`, sinon C1-4 livre `c^TRA` nul et CICE non évaluable), P3 (data-engineer : t0−1, période des flux, écarts de calage, `δ`, taux apparent publié), P5 (econometre : seuils 0,9 et 1,8 SMIC en `fix(params)` avant l'unique régénération, retrait du multiplicateur). Version_format « main + 1 ». Annotation FIS-006 sur le code du barème.
- econometre : inscrire `fiscal.ir.bareme.ecart_indexation` (FIS-007, forme A recommandée ; bornes ±0,10 en hypothèse de jeu), borne haute de μ_apu à 0,18 après relevé humain, fourchette de `B_r` 360–451 Md€, donnée E = 166,5 Mt (140–172), domaine de β_d (solde −18 % à +12 %, dette ≤ 145 %) ; aligner A5.1 de RDT-IR-G1 sur `J_A` (plafonds outre-mer non indexés), décision écrite avant calcul ; note de millésime CSG au registre (« année du RFR ») ; facteur f de l'IS.
- eco-fiscalite (tâche dédiée) : `params/millesimes/2012` complet avant C1-5 ; `params/millesimes/2020` avant J1-IR2020 (ADR 0005-A2). FIS-006 vers `validee` (revues eco-travail, eco-macro).
- verificateur-sources : lecture de Baldacci et Kumar p. 17 (effet de niveau) ; « hors Mayotte » de TF206 (Insee Première n° 1749) ; Trésor-Éco 371 « net » (relevé humain).
- data-engineer : champs `etat`, `motif`, `conditions`, `parametre_propose` de `leviers.yaml` au schéma ; π_s et table TVA par poste (`a_relever`) ; assiette du remplacement par taux de CSG (5 champs `a_relever`) ; index des voix G6 (ADR 0008-A2).
- devops : contrôles `signe: toujours` (ADR 0008-A2), règle des voix servie par le moteur, exclusion de `voix/` ; forme YAML du champ `revues` dans toutes les fiches (virgules = clés parasites).
- dev-interface : `format.ts` et clés `format.signe.*` (ADR 0008-A2).
- narrative-designer : remplacer les types signés par `signe: toujours`.
- neutralite : relire ADR 0003-A8 points 3, 6, 12 et ADR 0008-A2 point 2 ; FIS-007 (forme A).
- ROADMAP : tâche « hors du domaine des données » (doublement des fourchettes), renvoyée hors de C1-4.
- Humain : rien à décider sur l'IR global (eco-fiscalite recommande la forme A, seule évaluable ; G2 non proposé).

### Suites de J1-C1-3c (2026-12-15)
- architecte : écart à ADR 0005 point 3 — `params/millesimes/2012` incomplet (26/83), `millesimes/2020` absent ; identifiant manquant = AVERTISSEMENT tant que le paquet n'existe pas, erreur ensuite ; aucun `validation/paquets/<a>/params.json` construit aujourd'hui. À valider.
- eco-fiscalite : compléter `params/millesimes/2012` (57 entrées) et créer `params/millesimes/2020` pour construire les paquets ; FIS-003 et FIS-005 citent « TF106, postes 045 et 0722 » alors que macro.json lit TF206, postes 045 et 072 ; « hors Mayotte » de TF206 à confirmer.
- econometre : `macro.multiplicateur.depense.an1` à passer en `hypothese_de_jeu` (prévu par sa note après fusion) — ou retiré avec le multiplicateur dans C1-4.
- devops : contrôle textuel n° 8 d'ADR 0005 (`pour_evaluation` absent de `web/src` et `playtest`) ; caches des sources macro absents en CI (le check note l'absence sans comparer).
- game-designer-systemes : schéma YAML des textes préparés (A7) ; `parametres: a_fixer_par_la_fiche` sur la paire de juillet, donc `textes_prepares` vide.
- dev-moteur C1-4 : prérequis données faits (séries, contraintes, unités CO2, textes_prepares, paquet 2020).

### Suites de J1-UX4 (2026-12-15)
- dev-interface (B4b) : relayé (maquettes 01, 02, 34, 21, 06 à 11, 35, 37 ; §8.1 D1 à D10).
- dev-ux (tâche 6) : révélation en temps successifs (20, 40), bulles du guide, animation d'option vers « Ce qui est en jeu », feuilles du bas 36, 39, 40 ; captures à rendre en CI ou hors WSL (`rendre-captures.mjs`).
- dev-moteur et architecte : D1 à D10 (§8.1 de `docs/ux/j1-parcours.md`) ; D3 (où vit un brouillon) à trancher par l'architecte ; confirmer qu'un événement tiré revient au même mois au rejeu (« mêmes chocs ») ; fourchette des conseillers d'avant étude disponible pour la révélation.
- narrative-designer : voix d'événement en une ligne (100 car.) ; `evenements.<id>.simplification_courte` ; ligne « Voix mises en scène, sans effet » ; `textes.rejeu.aide.exemple` ; formes de la pastille Cap ; bulles ; lignes de juin ; dialogue du budget non déposé ; avec marketing, `accueil_mobile.deroule`, `.prerequis`, `.envoyer`, `.envoyer_aide`.
- directeur-artistique : portraits de la ministre et de sa succession ; bulle du guide ; pastille Cap ; pastille d'attribution des voix ; icône de marqueur à échéance ; triangle de la vraie valeur.
- directeur-jeu (avec avis de neutralite) : repli des simplifications (déplié à la première carte d'un type) ; mention « mise en scène » ; ordre des familles au lancement.
- Tutoriel estimé de 43 à 58 min : borne basse de P7c à surveiller au panel.

### Suites de J1-N11, J1-C1-V1 et J1-EV3 (2026-12-15)
- MAC-001 et TRA-001 en `revue` : attendent les avis architecte (J1-C1-A2 lancée) et eco-fiscalite (ajouté à FIS7). Puis passage en `validee` par le manager.
- dev-moteur C1-4 : inscrire les seuils bas de TRA-001 à 0,9 et 1,8 SMIC (contrôle R2, n_bas = 33,4 %) dans la PR de C1-4, une seule régénération des références de déterminisme.
- data-engineer : NOTE de B10 → message OK citant l'addendum ; filtre des champs d'étude (params.json reviendra à l'état d'avant pour question_etude).
- verificateur-sources : 4 sources de doctrine M2 (keynes, lucas-sargent, crepon-desplatz, eurostat-sec-2010), `plf-2024-evaluations-prealables`, `plf-2025-evaluations-prealables`, Friedman 1957. Tant que non vérifiées : ni « monde choisi » ni classement d'école (R-M2) montrés aux joueurs extérieurs.
- eco-travail et eco-macro : seuil bas de TRA-001 sous le SMIC (lecture de R2 et R3).
- **Humain** : RDT-IR-G2 (variation de tous les taux) non évaluable ; l'ouvrir relève de l'humain. Ne le poser que si eco-fiscalite recommande G2.
- directeur-jeu : place d'E11 et E12 dans la liste de coupe (proposition `e9, e8, e12, e11, e5`) ; écarts 16 à 20 de `docs/evenements/demo.md` §8 ; phrase de la lettre de démission de la ministre (N11) ; format des notes du panel.
- narrative-designer (lot suivant) : marqueur `affaire_ouverte`, 7 fragments de secteur d'E2, libellés des deux leviers d'E10, titre d'E4 K3 selon `forme`, textes d'E11, d'E12 et des voix `voix.entree_en_vigueur` ; `ministre_genre` à passer par l'entité `ministre` ; aucune réplique pour un texte rejeté.
- game-designer-systemes (avant le 18 janvier) : contrepartie d'E9 (piste 2, `jeu.evenements.engagement.reduction_ralliement`) et révision de l'hypothèse en mars au prix du mois.
- dev-moteur EV-M1 (4 janvier) : B22 faits datés, `exige_perimetre`, 4 options au plus, deux paquets ; fait `levier.expose` ; B18 fait n° 10 `mesure.entree_en_vigueur`. EV-M4 : B16, B19, B21. B20 attend J1-C3. B23 en phase D.
- devops (EV-S) : `docs/evenements/evenement.schema.json` (3 formes) vers `schemas/` ; contrôles 10 à 14 du §14 ; `voix/` exclu du constructeur ; remplacer le script provisoire de designer-evenements par `tools/check_evenements.py`.
- architecte : schéma de `content/presse/journaux.yaml` et `presse_une.yaml` ; argument `personnage_genre` (N11) ; voix G6, fait n° 10, `points_signe` (posés dans J1-C1-A2).
- dev-ux : légende de la bulle G6 (`parti`/`acteur`), choix du journal et de la variante (`presse_une.yaml`), `moment.hemicycle.titre.*`, crochet de rejeu (`parametre`, `quart`, `fin`).
- dev-interface : 4 formes de seuil (`sens`, signe, `seuil` en valeur absolue) ; identifiants des rendez-vous à aligner sur l'agenda du moteur.
- conformite : homonymies des 6 journaux (doute sur « Sillon Vert »), noms N10, ministre et successeurs, « Debout le Pays ».
- neutralite (lot avant la démo v0) : N10 et N11 (équilibre global 89/89, noms de journaux, chapôs « 49.3 » et mise en cause, accusations génériques de la ligne de crise), E11, E12, voix G6, secteurs d'E2, faits datés, points du panel.

### Suites du passage 0 du panel (J1-PJ0, `playtest/panel/2026-12-15-passage-0.md`)
- Décision du manager : la démo v0 suit le **parcours B** (§13.7 bis) ; relayé à dev-interface (B4b) et ux-designer (UX4).
- Panel suivant : sur la démo v0 du 23 décembre (et non le 22), puis chaque semaine.
- neutralite (revue par lot de la semaine) : une seule voix tirée par carte alors que G6 parle de paires ; « Debout le Pays » à un mot d'un nom réel (aussi conformite) ; carte de rejet ambre et brun lisible comme une carte électorale ; écart de coût de ralliement par famille au lancement ; économie qui coûte plus de capital qu'une dépense (maquettes 13 et 21).
- directeur-jeu : format des notes du panel (sur 10 ou de 1 à 5) ; réalisme de la démission d'avril ; titre d'E2b et E10 variante b à appliquer (designer-evenements EV3 et narrative N11).
- Accueil mobile M0 : décrochage du profil TikTok à 0:30 (« environ 2 heures », envoi du lien) → ux-designer UX4 point 5.
- dev-interface : barème et PFU grisés en octobre frustrent le profil Democracy 4 → afficher le levier IR global s'il ouvre (FIS7, RDT-IR-G).

### Suites de J1-GX1 (game-designer-experience, intégré 710c2ff, `docs/experience/`)
- ux-designer (J1-UX4, après UX3) : écarts du §3 de `cinq-premieres-minutes.md` dans `docs/ux/` (lancement en deux écrans, juin raccourci, brouillon de juillet en juin, T2.2-T2.5 en octobre, bulles de première rencontre) ; maquettes pastille Cap + panneau, bande des 4 chiffres, « Ce qui est en jeu », révélation en temps successifs (maquette 20) ; octobre allégé. Attendre les arbitrages de directeur-jeu (J1-DJ5).
- narrative-designer (J1-N11, après N10) : table de répartie G6 (voix contente / voix qui grince par fait signé) ; répliques de la ministre (accueil de juin, bandeau, dépôt, octobre, avril, révélation) ; crochet de rejeu ; libellés de clarté (« la démo s'arrête en mai 2028 », seuil négatif).
- dev-ux (première tâche, dès qu'une place de développeur se libère) : `retours-par-decision.md` P1 puis P2.
- dev-interface : pastille Cap, bande BILAN_V1, prochain rendez-vous, « Ce qui est en jeu », lancement en deux écrans, brouillon de juillet en juin, E1 après le dépôt (après DJ5 et architecte A1 point 5).
- panel-joueurs : protocole de `frictions.md` (temps jusqu'au premier choix, bandeau, dépôt ; 3 questions de clarté aux mois 3, 7, 10 ; « quel moment racontez-vous ? »).
- game-designer-equilibrage : borne basse de P7c (55 min) ; question libre facultative en Q-A.
- designer-evenements + game-designer-systemes : un rendez-vous par mois dans la part non guidée (friction 3).
- architecte + dev-moteur : champs de `VueJoueur` (relayé à architecte J1-C1-A1 point 5).

### Suites de J1-C1-M2 (eco-macro, intégré e1434b4)
- eco-fiscalite (après FIS6) : écrire « `AUT` avant IS » dans FIN-001 et FIS-004 (SEC 2010 § 8.26-8.30) ; ajouter « la distribution des bénéfices » au texte du biais IS (R-F4).
- verificateur-sources : vérifier `keynes-1936-theorie-generale`, `lucas-sargent-1978-after-keynesian`, `insee-es348-crepon-desplatz-2001`, `eurostat-sec-2010` ; ouvrir Friedman 1957 (NBER, 403 aux agents → relevé humain si besoin) pour le miroir `λ_C` bas de l'école de l'offre.
- dev-moteur (C1-4) : classement « école du monde » de MAC-001 (R-M2) avec ses trois tests.

### Suites de J1-VS4 (verificateur-sources)
- Fusions de sources, **après** la fin de data-engineer J1-C1-3b (elles touchent le pipeline) et selon l'avis d'econometre (J1-C1-R3) : `mesange-2017` → `insee-g2017-04-mesange` ; `bce-irs-taux-long-terme-fr-de` → `bce-irs-taux-longs-fr-de-2009` ; `repss-financement-placss-2024` → `dss-repss-financement-placss-2024` (garder l'id cité par les fichiers gelés) ; `insee-impots-categorie-2025` dans `insee-comptes-apu-2025` ; `insee-bdf-2017-depenses` + `insee-budget-famille-2017-tf206` en une entrée de page. Ne pas fusionner les deux séries de dette (annuelle et trimestrielle).
- eco-fiscalite : millésime des seuils d'exonération de la CSG des pensions (seuils de 2026 sous `millesime: 2024`) ; calcul écrit de `part_menages` = 0,66 ; périmètres 41 % (SDES, GES) et 58 % (CGDD, CO2) de l'assiette carbone.
- data-engineer : écarter les séries départementales « arrêtées » du flux d'emploi ; confirmer le champ de TF206 (« hors Mayotte »).
- Relevés humains : `docs/sources/releves-humains.md`.

## Événements (coupe-circuit 18 janvier)
- EV-S devops : schéma A5, `check_evenements.py`, contrôles textuels (`api::cartes`, `statu_quo` absent de `web/src/`), ids de `base`.
- EV-D data-engineer (décembre, intégrée avec EV-M1) ; EV-M1 dev-moteur 4-8 janvier ; EV-M3 ; EV-I.
- capacites de `regles.yaml` réduites à `CAPACITES_SERVIES` à l'intégration EV-D+EV-M1.
- architecte : `affichage.rejet_prevu` ; suffixe `/<objet>` pour `e6/reponse` et `e6/groupe` ; valeur `fin`.
- neutralite : relire `statu_quo` des 13 cartes et les faits publics.
- gds + neutralite : seuil du recul dans K3 ; décrets au format des cartes.
- directeur-jeu : §11.3 (titres E4/E2b, E9 avant D1, E10 variante b) ; **démo sans mobilisation** si ni K3 ni P1-d levée ; deux objectifs déclarés ; « Modèle modifié » prioritaire sur « Défi de la semaine ».
- politologue : encadré POL-004, colonne `id` des bases, sources des demandes D1, `rejet_prevu_saturation` avant EV-M4.
- narrative-designer : ~45 fragments d'événements + libellés ; simplification E4 ; ~80 fragments de carte de fin ; texte biais carbone ; formes `fr` des 7 bases ; textes M0 (« chaque chiffre a sa source » trop fort).
- dev-moteur B13 (R de la mesure amendée), B14 (`mesure.leviers_biais_affiche`), B15 (`origine.<nom>`, départage `e6/groupe`).
- game-designer-equilibrage : critères v4 (K1 à K6 de J1-DJ2), seuils des paramètres d'événements, croissance annuelle, ⟨n⟩ du défi 2.

## Diffusion
- devops : matrice CI des projets Playwright mobiles (chromium-mobile, webkit-mobile) — diff de dev-interface J1-DIF-1.
- dev-interface : J1-DIF-2 (lien de défi, attend `pib.croissance_annuelle`), J1-DIF-3 (carte de fin), J1-I18N-2 (t() définitif, 11 textes en dur de la carte), J1-HOTE-1 (sauvegarde en arrière-plan, Hote.liens), transmission du `WebAssembly.Module` aux Workers.
- dev-perf J1-DIF-PERF (avant le 1er février ; `perf/machine_reference.yaml`, `f_bas`).
- qa J1-DIF-5 ; test R-C9 (en-tête 42 caractères) ; test R1 sur la carte d'E4 ; exclusivité des deux formes d'E4.
- devops : schéma `fin_carte.yaml` (avec narrative-designer).
- directeur-artistique + conformite : polices embarquées et licences.
- veille : faits Safari iOS « à confirmer » (ADR 0010).
- testeur-de-jeu + neutralite : cartes d'exemple de M0 (après DIF-3).
- Tâche moteur de la section 21 (lancement, objectifs, gain ponctuel) : J1-B3c, dev-moteur.
- Manager : `50-moteur.md` colonne téléphone de référence.

## Divers
- conformite CF4 (avec accès web) : homonymies ÉCQ, CST, « Les Constitutionnels » ; licence SDMX BDM, conditions BCE.
- eco-comparee : un cas comparé par voie (SD et libérale).
- qa/dev-carte : rien en suspens sur `carte.spec.ts` (corrigé).
- Bibliothèques Playwright locales (`libasound2t64`, `libnss3`, `libnspr4`) : demandé à l'humain.
