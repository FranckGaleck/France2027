# Parcours du J1 : la première année (mois 1 à 12)

- Auteur : `ux-designer` (version du prompt 1), tâche J1-A5 ; révision J1-UX4 du 2026-12-15 (§0)
- Date : 2026-12-14, révisé le 2026-12-15
- Statut : proposition, entrée de B4 et de B4b (`dev-interface`) et de la phase D (écran de lancement, tutoriel,
  bilan). La révision J1-UX4 reporte les décisions du directeur de jeu sur J1-GX1 (`j1-perimetre-demo.md` §13.7 bis)
  et les registres de voix du §13.4
- Entrées de la révision : `docs/experience/` (J1-GX1 : `cinq-premieres-minutes.md`, `frictions.md`,
  `clarte-objectif.md`, `retours-par-decision.md`, `rythme-annee.md`), `j1-perimetre-demo.md` §11.4, §13.4, §13.7 bis,
  ADR 0003-A7 (données publiées pour la clarté de l'objectif et la révélation), `design.md` §17.5 et §17.6
- Sources internes : `docs/spec/design.md` révision 3 avec l'amendement A6b (b7d5f42 : §2, §8, §11.1 à §13.1),
  `51-carte-et-interface.md`,
  `10-vision-et-jouabilite.md`, `docs/adr/0004-consignes-j1.md`, `docs/neutralite/revue-fin-j0.md`,
  `docs/ux/palette.md`, `web/src/theme/`, `docs/mecanismes/JEU-001.md`
- Documents liés : `j1-tutoriel.md` (script des mois 1 à 7), `j1-chiffres.md` (états, étiquettes R2,
  bandes R3), `j1-accessibilite.md` (listes de contrôle), `maquettes/` (HTML statique et captures PNG)

Aucune valeur économique dans ce document. Les valeurs des maquettes sont des exemples fictifs d'affichage.
Les textes de jeu définitifs (titres du journal, avis, phrases des cascades) sont des fragments de
`content/textes/` (`narrative-designer`) ; les libellés d'interface cités ici sont des propositions.

---

## 0. Révision J1-UX4 : ce qui change (2026-12-15)

**Règle de lecture des numéros de friction.** Dans cette révision, « GX-F*n* » désigne la friction de rang *n* de
`docs/experience/frictions.md` (J1-GX1) ; « F*n* » seul désigne la table du §7 de ce document (J1-A5).

| # | Changement | Où | Décision |
| --- | --- | --- | --- |
| 1 | **Lancement en deux écrans** (famille, puis cap), graine et guide repliés sous « Options » : environ 1 min 40 au lieu de 3 à 5 min | §4.1, maquette 01 | §13.7 bis ; GX-F1 |
| 2 | **Juin raccourci** (2 à 4 min) : la ministre en deux lignes, puis le **brouillon du texte de juillet** ; plus de questions de lecture en liste | §4.1 bis, maquettes 02 et 34 | §13.7 bis, point 1 ; GX-F1 |
| 3 | **Brouillon de juin** : deux textes à deux sens, sans présélection, ordre selon la parité de la graine ; « Ne rien préparer » au même rang ; il n'engage rien | §4.1 bis, maquette 34 | §13.7 bis, point 1 |
| 4 | **Prévision recalculée** en juillet pendant l'avance ; celle de juin reste visible en gris | §4.5, maquette 21 | §13.7 bis, point 1 |
| 5 | **Trait de la ministre jamais affiché** : il colore ses fragments, aucun mot « prudente » ou « volontariste » à l'écran | §4.1 bis, §4.16 | MV1, §13.7 bis |
| 6 | **E1 après le dépôt** de juillet (carte d'événement) | §4.5, maquette 37 | §13.7 bis, point 1 |
| 7 | **T2.2 à T2.5 passent en octobre** ; juillet ne garde que le dépôt, le Parlement et E1 | §3.2, `j1-tutoriel.md` | §13.7 bis ; variante V1 |
| 8 | **Bulles de première rencontre** au lieu du carnet ; le carnet devient une liste consultable (« Guide ») | §5, `j1-tutoriel.md` §2 | J1-GX1 ; GX-F1, GX-F8 |
| 9 | **Brouillon du budget en septembre** ; octobre garde publication, prévision recalculée, **hypothèse de croissance** et dépôt ; demandes des groupes en novembre | §3.2, §4.6, §4.8 | §13.7 bis, point 2 ; GX-F2 |
| 10 | Pastille « Cap », panneau du cap, 4 chiffres de l'année, prochain rendez-vous, « Ce qui est en jeu » | §4.15, maquettes 35 et 36 | GX-F5, GX-F9 |
| 11 | Carte d'événement, marqueurs à échéance, fil des voix (deux registres) | §4.16, maquettes 37 à 39 | §13.2, §13.4 |
| 12 | Révélation en temps successifs, crochet de rejeu, boutons de rejeu en tête | §4.14, maquettes 20 et 40 | GX-F4 ; ADR 0003-A7, point 6 |

**Règle commune, rappelée pour toute la révision** : aucun chiffre n'est calculé par l'interface. Chaque champ
affiché vient de `VueJoueur`, d'une `Prevision`, d'un `Prix` ou de la révélation, selon l'ADR 0003-A7 ; l'interface
choisit quoi afficher, elle ne soustrait, ne classe et ne date rien. Les besoins de données qui manquent encore sont
au §8.

## 1. Ce que le parcours doit produire

| Pilier (design.md §1) | Ce que l'écran doit rendre évident | Où |
| --- | --- | --- |
| Rareté | Ce qu'il reste de chaque ressource, et ce qui manque pour une action | Barre permanente, bandeau de coût, variante « ressource manquante » |
| Prix visible | Le coût avant le bouton, le même que le coût payé | Bandeau de coût (atelier, décrets, nœuds, Parlement) |
| Conséquence lisible | Pourquoi un chiffre a bougé, en un clic | « Pourquoi ? » sur chaque tuile, cascade par canal |
| Surprise juste | L'écart entre la prévision et le publié, et le canal qui l'explique | Mois de résultats, repère hors bande, révélation |
| Apprentissage | Ce que le joueur ferait autrement | Bilan d'étape, écart à la France tendancielle, graine |

Principe commun à tous les écrans (51-carte-et-interface) : **un résumé en une ligne en tête, le détail à la
demande**. Chaque écran a une ligne « résumé » ; tout le reste se replie.

## 2. Architecture des écrans

### 2.1 Cadre permanent

```
┌ Barre : Cap │ date · mois n sur 12 · prochain : ⟨rendez-vous⟩ │ Capital politique │ Capacité │ Ordre du jour │ Popularité │ Menu │ Mois suivant │ Jusqu'au prochain événement ┐
├ Navigation : Tableau de bord · Carte · Atelier de loi · Parlement · Arbres · Journal · Agenda · Guide ┤
│ Contenu de l'écran (résumé en une ligne, puis détail) ; au plus une bulle du guide, ancrée à l'élément visé           │
└──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

- **Barre** : toujours visible ; chaque ressource s'ouvre sur son détail (stock, plafond, gains et
  dépenses du mois, « Pourquoi ce chiffre ? »). La capacité est un rang de 10 à 16 blocs étiquetés (mesure
  qui occupe, date de libération), plein = occupé, hachuré = en préparation, vide = libre (design.md §6.2).
- **Pastille « Cap »** à gauche de la date, et **prochain rendez-vous** après la date (révision J1-UX4, §4.15) :
  « Octobre 2027 · mois 5 sur 12 · prochain : dépôt du budget ». Les deux restent visibles sur tous les écrans du
  jeu, bilan excepté.
- **Menu** (non dessiné dans les maquettes) : Pause, Sauvegarder et quitter, Réglages (pauses automatiques,
  accessibilité, prévision automatique ou sur demande), Glossaire, À propos de cette version (liste des
  éléments en cours de validation, §11.4).
- **Navigation** : sept écrans au J1. « Gagnants et perdants » et « Avis » s'ouvrent depuis l'atelier
  (étape 4) et depuis le Parlement ; « Pourquoi ce chiffre ? » s'ouvre depuis n'importe quel chiffre.
- **Guide** (révision J1-UX4, remplace le carnet en panneau) : des **bulles de première rencontre**, ancrées à
  l'élément, une seule fois chacune, mois 1 à 7 ; la liste des notions déjà rencontrées reste consultable depuis la
  navigation (« Guide ») et depuis le menu. Jamais modal, aucune colonne réservée : l'écran garde toute sa largeur
  (§5).

### 2.2 Inventaire des écrans et maquettes

| # | Écran | Maquette | Nom de télémétrie `ecran.nom` |
| --- | --- | --- | --- |
| 1 | Lancement en deux écrans (indice 0) : famille, puis cap | `01-lancement.html` (révisée J1-UX4) | `lancement.famille`, `lancement.cap` |
| 2 | Tableau de bord, juin : la ministre et le premier dossier | `02-tableau-de-bord.html` (révisée J1-UX4) | `tableau_de_bord` |
| 2 bis | Juin : brouillon du texte de juillet (atelier réduit à « Composer ») | `34-juin-brouillon-juillet.html` (nouvelle) | `atelier.brouillon_juillet` |
| 3 | Tableau de bord, mois de résultats et pause automatique | `03-mois-de-resultats-pause.html` | `tableau_de_bord` (+ `pause_auto`) |
| 4 | Pourquoi ce chiffre ? (3 niveaux) | `04-pourquoi-ce-chiffre.html` | `pourquoi` |
| 5 | Carte, calque « ce qui a bougé ce mois-ci » | `05-carte-ce-qui-a-bouge.html` | `carte` |
| 6 | Juillet : session extraordinaire, dépôt du brouillon | `21-juillet-session-extraordinaire.html` (révisée J1-UX4) | `atelier.session_juillet` |
| 7 | Atelier, étape 1 « Partir de la base » | `06-atelier-1-base.html` | `atelier.base` |
| 8 | Atelier, étape 2 « Composer » | `07-atelier-2-composer.html` | `atelier.composer` |
| 9 | Atelier, étape 3 « Prévoir », en cours | `08-atelier-3-prevision-en-cours.html` | `atelier.prevoir` |
| 10 | Atelier, étape 3 « Prévoir », complète | `09-atelier-3-prevu.html` | `atelier.prevoir` |
| 11 | Atelier, étape 4 « Peser » : gagnants et perdants, avis | `10-atelier-4-peser.html` | `gagnants_perdants`, `avis` |
| 12 | Atelier, étape 5 « Déposer » (et variantes) | `11-atelier-5-deposer.html` | `atelier.deposer` |
| 13 | Parlement | `12-parlement.html` | `parlement` |
| 14 | Carte de décret | `13-carte-de-decret.html` | `decret` |
| 15 | Arbres, déblocage d'un nœud | `14-arbres-noeud.html` | `arbres` |
| 16 | Question en jeu P4 (version de test) | `15-question-p4.html` | `question_p4` |
| 17 | « À vous » | `16-a-vous.html` | `a_vous` |
| 18 | Bilan : objectifs et année | `17-bilan-objectifs-annee.html` | `bilan.objectifs`, `bilan.annee` |
| 19 | Bilan : choix de la suite | `18-bilan-choix-suite.html` | `bilan.suite` |
| 20 | Bilan : écart à la France tendancielle | `19-bilan-ecart-tendanciel.html` | `bilan.ecart` |
| 21 | Révélation du monde caché, en temps successifs | `20-revelation.html` (refaite J1-UX4) ; téléphone : `40-mobile-revelation.html` | `revelation` |
| 22 | Pause « étude rendue » et panneau des études | `22-etude-rendue.html` | `tableau_de_bord` (+ `pause_auto`), `etudes` |
| 23 | Pastille « Cap » et panneau du cap ; 4 chiffres de l'année ; prochain rendez-vous ; « Ce qui est en jeu » | `35-cap-et-enjeux.html` ; téléphone : `36-mobile-cap-et-enjeux.html` | `cap` (panneau) ; le reste dans `tableau_de_bord` |
| 24 | Carte d'événement (E1 après le dépôt, E2 et ses marqueurs) | `37-carte-evenement.html` ; téléphone : `39-mobile-evenement-voix.html` | `evenement` (+ `pause_auto` motif `evenement`) |
| 25 | « Ce qui a changé » et fil des voix | `38-fil-des-voix.html` ; téléphone : `39-mobile-evenement-voix.html` | `tableau_de_bord`, `journal` |

Écrans sans maquette propre, décrits ici : Journal et Agenda (listes simples, `journal`, `agenda`),
écran de pause et questionnaires (`pause`, `questionnaire`), réglages (`reglages`), liste du guide (`guide`).

**Captures de la révision J1-UX4** : Playwright ne démarre pas dans l'environnement de l'auteur. Les captures PNG
des maquettes 01, 02, 20, 21, 28 et 34 à 40 sont à régénérer par `node docs/ux/maquettes/rendre-captures.mjs` sur
une machine où il tourne ; les captures « avant » restent celles du dépôt (commit 2f50627).

Captures : `maquettes/captures/NN-nom.png` (1280 px de large), régénérées par
`node docs/ux/maquettes/rendre-captures.mjs`.

## 3. Le parcours mois par mois

### 3.1 Vue d'ensemble

```
session_debut
  └ Écran titre (« Nouvelle partie », « Reprendre ») ; la Partie est créée et les prévisions se préparent
      └ Lancement 1 « Votre famille » (choix 1, ≤ 50 s) ──▶ Lancement 2 « Votre cap » (choix 2, ≤ 1 min 40) ──▶ Commencer
      │
      ├ M1 juin (court, guidé) ─────────── carte qui s'allume · la ministre (2 lignes) · brouillon du texte de juillet (choix 3) · « Mois suivant »
      ├ M2 juillet (résultats + texte) ── publication sans arrêt · pause session extraordinaire · dépôt du brouillon (prévision recalculée) · ralliement ou 49.3 · E1
      ├ M3 août (creux) ───────────────── hémicycle (résultat du vote) · calque « ce qui a bougé » · études · « Jusqu'au prochain événement »
      ├ M4 septembre (budget, cadrage) ── base présentée par la ministre · brouillon du budget · capacité · arbres : 1er nœud · (rappel d'étude)
      ├ M5 octobre (budget + résultats) ─ pause publication · Pourquoi ? · prévision du brouillon recalculée · hypothèse de croissance · dépôt · [P4]
      ├ M6 novembre (budget) ──────────── demandes des groupes · décompte · carte de décret · opinion
      ├ M7 décembre (budget) ──────────── vote ou 49.3 · Conseil constitutionnel · SMIC (D1) · « À vous » ── mois_quitte(7) ── [Q-A]
      │
      ├ M8 janvier (résultats, non guidé) ─ publication T4 2027 · texte ordinaire · [P4]
      ├ M9 février (creux ; pause « étude rendue » si étude lancée en août) ── M10 mars (creux sauf événement)
      ├ M11 avril (résultats) ─────────── 1er trimestre sous le budget du joueur · [P4]
      └ M12 mai (creux sauf événement) ── mois_quitte(12) ──▶ bilan_ouvert
            └ Bilan : objectifs → année (études rendues, dont « rendue à l'ouverture du bilan ») → suite (« Terminer ») → écart réel → [Q-B] → révélation → [Q-C] → rejouer
session_fin
```

Entre crochets : éléments de la seule version de test.

### 3.2 Table du parcours

| Mois | Entrée du mois (premier écran) | Pauses automatiques attendues | Écrans du mois | Sortie | Durée visée |
| --- | --- | --- | --- | --- | --- |
| 0 | Écran titre, puis lancement en deux écrans | — | Famille ; cap (graine et guide sous « Options ») | « Commencer en juin 2027 » | environ 1 min 40 |
| 1 juin | Tableau de bord : la carte s'allume, puis la ministre (deux lignes, « votre premier dossier : la session de juillet ») | — | Atelier réduit à « Composer » sur la paire de juillet ; bandeau partiel puis complet ; agenda épinglé | « Mois suivant » (seule action mise en avant après « Préparer pour juillet ») | 2 à 4 min |
| 2 juillet | Tableau de bord : publication du 2e trimestre **sans pause** (design.md §11.1), puis pause « Session extraordinaire ouverte », brouillon en tête | `etape_parlementaire` (session extraordinaire) puis `evenement` (E1, après le dépôt) | Dépôt du brouillon (prévision recalculée, celle de juin en gris) ; décompte prévu, ralliement ou 49.3 ; carte E1 | « Mois suivant » | 3 à 5 min |
| 3 août | Tableau de bord : le résultat du vote ouvre le mois (hémicycle, 3 s) | `etape_parlementaire` (issue du texte) | Carte, calque « ce qui a bougé » ; panneau des études (introduites par une question, design.md §11.2) | « Jusqu'au prochain événement » (atterrit en septembre) | 3 à 5 min |
| 4 septembre | Tableau de bord ; la ministre présente la base du budget | `etape_parlementaire` (cadrage budgétaire) | Atelier du budget : base, puis **brouillon** (gratuit) avec « prévision à refaire après la publication d'octobre » ; détail de la capacité ; arbres ; rappel d'étude (une fois, si aucune n'est lancée) | « Mois suivant » | 8 à 10 min |
| 5 octobre | **Pause** publication du 3e trimestre | `publication` | Pourquoi ce chiffre ? ; brouillon de septembre avec sa prévision **recalculée** ; T2.2 à T2.5 en bulles ; **hypothèse de croissance** à l'étape « Déposer » ; dépôt ; gagnants et perdants, avis et comparaison **facultatifs** ; Parlement en lecture (décompte prévu) | [P4] puis « Mois suivant » | 10 à 13 min (P7b : médiane ≤ 20) |
| 6 novembre | Tableau de bord | `etape_parlementaire`, `evenement` (E5, E6), `decret` | Parlement : **demandes des groupes** (E6), décompte ; carte de décret ; carte (opinion) | « Mois suivant » | 7 à 9 min |
| 7 décembre | Tableau de bord | `etape_parlementaire` (vote), `decret` (SMIC), `noeud_pret` (si nœud de septembre) | Parlement (vote ou 49.3), Conseil constitutionnel, décret D1, « À vous » | « Passer en janvier 2028 » puis [Q-A] | 8 à 10 min |
| 8 janvier | **Pause** publication du 4e trimestre 2027 | `publication`, `fin_mise_en_oeuvre` éventuelle | Libre : tableau de bord, Pourquoi ?, atelier (texte ordinaire) | [P4] puis avance | 4 à 8 min |
| 9 février | Tableau de bord, ou pause « étude rendue » (étude lancée en août) | `etude_rendue`, selon événements (décret, nœud prêt, étape du texte) | Libre | avance | 1 à 5 min |
| 10 mars | Tableau de bord | idem | Libre | avance | 1 à 5 min |
| 11 avril | **Pause** publication du 1er trimestre 2028 | `publication` | Libre ; premier écart entre la prévision d'octobre et le publié sous le budget du joueur | [P4] puis avance | 4 à 8 min |
| 12 mai | Tableau de bord | selon événements ; `etude_rendue` si étude lancée en novembre | Libre | « Mois suivant » ouvre le bilan | 1 à 5 min |
| Bilan | Bilan, écran 1 | — | Objectifs, année, suite, écart, [Q-B], révélation, [Q-C] | « Rejouer ce monde », « Nouvelle partie » ou fermeture | 11 à 17 min hors questionnaires |

Total visé (révision J1-UX4) : tutoriel **43 à 58 min** (lancement compris), mois 8 à 12 entre 20 et 50 min
(P7d), première année 75 à 125 min (P7e). **Risque connu** : la borne basse de P7c (55 min) peut tomber. Le
directeur de jeu recommande d'en faire un signal (§13.7 bis, point 4) ; décision à `game-designer-equilibrage`.
Jalons des cinq premières minutes (`cinq-premieres-minutes.md`) : premier choix ≤ 50 s, cap ≤ 1 min 40, première
conséquence calculée ≤ 3 min (premier `bandeau_affiche`), première décision payée ≤ 5 min (première
`action_validee`), premier vote vers 5 min 30.

### 3.3 Règles de passage d'un mois à l'autre

1. **Premier écran d'un mois** : toujours le tableau de bord, sauf pause automatique, qui s'affiche en
   bandeau non modal en tête du tableau de bord (carte de décret : dialogue). Le focus clavier va au titre
   de la pause, sinon au résumé du mois. Télémétrie : `mois_affiche` (indice), `ecran` (`tableau_de_bord`),
   `pause_auto` (motif), `indicateur_hors_bande` pour chaque tuile marquée.
2. **« Mois suivant »** : avance d'un mois. **« Jusqu'au prochain événement »** : avance jusqu'à la
   prochaine pause automatique (réglages par défaut : toutes actives). Télémétrie : `mois_quitte` (indice
   du mois quitté, mode `mois_suivant` ou `prochain_evenement`). Les mois sautés n'émettent rien : ils se
   déduisent de l'écart entre l'indice de `mois_quitte` et celui du `mois_affiche` suivant (P7a les exclut,
   P8 les compte, design.md §13.1).
3. **Pendant l'avance** (cible 1 s, défaut au-delà de 3 s) : la barre affiche « calcul de ⟨mois⟩ en
   cours », le contenu reste lisible, les commandes qui envoient au moteur sont suspendues ; annonce au
   lecteur d'écran au début et à la fin.
4. **Décision en attente** : une carte de décret ou un vote du mois suspend l'avance tant qu'elle n'est pas
   tranchée (la carte reste dans l'agenda). Un texte non déposé n'empêche pas d'avancer ; un dialogue de
   confirmation dit ce qui se passe alors. **Règle connue depuis la révision 3 du design** (§12, §17.6 ;
   `j1-revue-institutions.md`, lignes 4a à 4d) : sans budget déposé en octobre, aucun texte budgétaire n'est voté ;
   au 1er janvier, la loi spéciale reconduit les impôts et les dépenses de l'État, sans mesure nouvelle ni
   indexation, et aucune hypothèse de croissance n'est jugée en avril. Texte du dialogue (proposition, à écrire par
   `narrative-designer`) : « Vous n'avez pas déposé de budget. Au 1er janvier, la loi spéciale reconduira les impôts
   et les dépenses de l'État ; la Sécurité sociale continue sous la législation en vigueur. Aucune hypothèse de
   croissance ne sera jugée en avril. » Boutons de même rang : « Revenir à l'atelier » et « Passer en
   ⟨mois⟩ sans déposer ». Le dialogue ne s'affiche qu'en octobre (dernier mois de dépôt), et pour le texte de
   juillet quand le joueur quitte juillet sans avoir choisi, avec la phrase « Le brouillon reste dans l'atelier. »
   (aucune règle nouvelle : ce que devient le brouillon ensuite suit le calendrier des textes du design).
5. **Fin de mois** : résumé en une ligne dans la barre (« capital politique +2 (popularité 44 %) »),
   repris en tête du journal.
6. **Quitter le mois 12** ouvre le bilan d'étape : `mois_quitte`(12) puis `bilan_ouvert`.
7. **Brouillons** (révision J1-UX4). Un brouillon est un lot composé et non déposé ; il n'engage rien et ne
   coûte rien (design §17.5). Il garde sa dernière prévision : quand le mois avance, le cache du moteur est vidé et
   la prévision est refaite pendant l'avance (ADR 0003-A7, point 7) ; tant qu'elle n'est pas complète, l'ancienne
   reste affichée **en gris**, avec l'état « prévision d'une version précédente » et sa date. L'hôte garde
   l'ancien objet `Prevision` tel quel ; il ne le recalcule ni ne l'ajuste. Où le brouillon est rangé (sauvegarde de
   l'hôte ou état du moteur) : à décider par `architecte` (§8).

## 4. Les écrans

Chaque fiche : but et résumé en une ligne ; contenu ; états et interactions ; chiffres (renvoi à
`j1-chiffres.md` §6) ; télémétrie ; accessibilité (renvoi à `j1-accessibilite.md`).

### 4.1 Lancement en deux écrans (maquette 01, révisée J1-UX4)

- **But** : choisir sa famille, puis son cap, en sachant ce que chaque choix change, et rien d'autre. Premier
  choix avant 50 s, cap clair avant 1 min 40 (GX-F1).
- **Écran titre** (avant le lancement) : nom du jeu, promesse en une phrase, carte hexagonale en teintes neutres ;
  « Nouvelle partie », et « Reprendre » s'il existe une sauvegarde. **Dès cet écran**, l'hôte crée la `Partie` (la
  graine est connue) et lance `previsions_a_preparer` : base `Ans3`, puis les quatre lots de la paire de juillet
  (ADR 0003-A7, point 7). Les choix du lancement ne périment pas ces prévisions (clé de cache par
  `empreinte_contexte`).
- **Écran 1, « Votre famille »** (`ecran` = `lancement.famille`).
  - Hémicycle de départ en gris en haut, le même pour toutes les familles. Les sept familles de
    `content/partis.yaml`, **dans l'ordre du fichier** (J1-GX1 propose l'ordre alphabétique : changement d'ordre à
    faire valider par `neutralite`, §8), même gabarit, même pastille de parti fictif (une seule teinte,
    palette.md §4).
  - Carte courte, quatre lignes : famille, parti fictif, sièges du groupe de soutien, **écart au coût moyen de
    ralliement** sur une ligne (design.md §6.1), avec « Pourquoi ce chiffre ? ». Formulation neutre : ni
    « facile » ni « difficile ».
  - **Survol ou focus** d'une carte : les sièges du groupe s'allument sur l'hémicycle (contour, 150 ms), en
    couleur d'accent, la même pour toutes les familles.
  - **Choix** (clic, Entrée ou Espace) : les sièges passent en accent (400 ms ; immédiat avec moins
    d'animations), puis une ligne du moteur : « ⟨n⟩ sièges · il manque ⟨m⟩ voix pour la majorité · au moins ⟨k⟩
    groupes à rallier ». Les trois nombres viennent du modèle des groupes (POL-003), jamais d'une soustraction de
    l'écran (§8). Bouton « Continuer » ; retour possible.
- **Écran 2, « Votre cap »** (`ecran` = `lancement.cap`).
  - Objectifs de la démo dans l'ordre alphabétique, un par ligne : indicateur publié, sens, seuil, échéance
    « mesuré en mai 2030 », et la part de mondes où l'objectif est atteint sans rien changer (« sans rien
    changer : environ ⟨1 monde sur 5⟩ », valeur de calage de `params/jeu/`, `hypothese_de_jeu`, la même pour
    toutes les familles). Seuls les objectifs dont l'indicateur est publié par le moteur existent dans la démo
    (ADR 0003-A7, point 3) ; « Être réélu » est mentionné comme indisponible.
  - **Un objectif par défaut dans le parcours le plus court** ; un lien discret « Ajouter un second objectif »
    ouvre le second choix (§13.3, point 1). Aucun objectif présélectionné.
  - Règle du gain en une ligne : « Un objectif : 10 points de capital politique s'il est atteint. Deux objectifs :
    5 chacun. » (valeurs de `params/jeu/ressources.yaml`).
  - Phrase de fin de démo : « La démo s'arrête en mai 2028 : vous y verrez où vos conseillers placent votre cap. »
  - **« Options »**, replié : graine (affichée, copiable, saisissable), guide (coché par défaut ; version de test :
    imposé, la case est remplacée par la phrase « Le guide est actif dans cette version de test »), note de la
    version de test avec lien vers la liste des éléments en cours de validation.
  - **Validation** : « Commencer en juin 2027 » actif dès qu'un objectif est choisi ; sinon la raison est écrite
    sous le bouton (« Choisissez un objectif »).
- **Ce qui ne change pas** : aucun arbre n'est fermé par ces choix ; la ligne « ouverte à toutes les familles »
  est sous le titre de chaque arbre et sur l'écran 1 (§13.4, N3).
- **Télémétrie** : `session_debut` (ouverture de l'application en configuration de test), `ecran`
  (`lancement.famille`, puis `lancement.cap`). Le lancement n'est pas une action de jeu : pas de
  `bandeau_affiche`.

### 4.1 bis Juin : la ministre et le brouillon du texte de juillet (maquettes 02 et 34, nouvelles en J1-UX4)

- **But** : faire le premier choix de jeu avant 2 min 40 et voir son prix calculé par le moteur avant 3 min, sans
  rien engager (§13.7 bis, point 1 ; GX-F1).
- **Enchaînement** (`cinq-premieres-minutes.md` §1) :
  1. La barre apparaît avec la pastille **Cap** et « Juin 2027 · mois 1 sur 12 · prochain : session de juillet »
     (§4.15).
  2. **La carte s'allume** (2 s, interruptible ; image finale directe avec moins d'animations) : popularité par
     région à l'indice 0, puis la légende (`j1-moments.md`, moment « carte »).
  3. **La ministre des Comptes publics** : portrait, nom, deux lignes au plus (« votre premier dossier : la
     session de juillet ; deux textes sont prêts »). Son **trait n'est jamais affiché** : il ne choisit que la
     variante de ses fragments (MV1). Bouton « Voir les deux textes ».
  4. **Atelier réduit à l'étape « Composer »** sur la paire de juillet (maquette 34) : deux cartes, une par texte,
     **chacune avec ses deux sens au même rang** (« hausse de ⟨E⟩ », « baisse de ⟨E⟩ ») ; ordre des cartes et des
     sens selon la parité de la graine (`content/textes_prepares/juillet_2027.yaml`, règle U3 et N2) ; rien de
     présélectionné. **« Ne rien préparer »** au même rang, sous les deux cartes, même gabarit de bouton.
  5. **Choix 3** (un texte et un sens). Tout de suite (≤ 0,1 s) : effet mécanique étiqueté, ligne de solde
     (« hausse du déficit de ⟨E⟩ » ou « baisse du déficit de ⟨E⟩ », lue dans le fichier de la paire), bandeau
     partiel. Puis les 30 points des conseillers tombent sur l'axe du solde au rythme réel du calcul (souvent
     déjà en cache : ils tombent alors en 300 ms) ; au 30e, médiane, bande, coût en capital politique, décompte
     prévu sur l'hémicycle réduit. La bulle du guide T1.3 (capital politique) s'ancre au terme « capital
     politique » du bandeau complet (§5). La ministre réagit en une ligne (fragment choisi par la règle de
     répartie G6, sans adjectif sur le choix).
  6. **« Préparer pour juillet »** range le brouillon ; l'agenda épingle « Juillet : déposer ⟨intitulé⟩ » (bulle
     T1.5 à l'épinglage). Le bouton « Mois suivant » devient la seule action mise en avant.
- **Le brouillon n'engage rien** : en juillet, le joueur peut le déposer, le modifier, prendre l'autre texte ou
  ne rien déposer, sans coût. « Ne rien préparer » range un brouillon vide ; juillet propose alors les deux
  textes comme en juin.
- **Bandeau en juin** : le bandeau complet porte le prix **tel qu'il serait payé en juillet** (session
  extraordinaire, coût de base du texte, rejet prévu), avec la mention « prix si le texte est déposé en juillet ;
  la prévision sera refaite après la publication du 2e trimestre ». Aucun bouton de dépôt en juin.
- **Télémétrie** : `ecran` (`atelier.brouillon_juillet`) ; `bandeau_affiche` pour chaque lot dont le bandeau
  complet s'affiche (c'est le premier, cible ≤ 3 min) ; aucune `action_validee` (préparer un brouillon n'est pas
  une commande du moteur). Proposition à `game-designer-equilibrage` : un événement `brouillon_prepare`
  (`t`, `empreinte_lot`) pour suivre le jalon « premier choix », sans critère attaché.

### 4.2 Tableau de bord (maquettes 02 et 03)

- **But** : lire la situation en moins d'une minute un mois creux (design.md §3).
- **Résumé** : une ligne générée à partir des événements du mois : indicateurs hors bande, échéance du mois,
  prochain événement.
- **« Ce qui a changé »** : au plus trois indicateurs, ceux qui sortent de leur bande en priorité, puis les
  révisions ; les autres tuiles restent dessous, repliables.
- **Tuiles** (6 indicateurs de JEU-001 : croissance, chômage, inflation, solde public, dette, prime de
  risque) : nom, période, valeur, état (publié, provisoire, prévu), bande, sens de variation, repère hors
  bande symétrique, bouton « Pourquoi ? ».
- **Repère hors bande d'un chiffre publié** (ancienne friction F5, levée par l'ADR 0003-A7, point 2) : la bande de
  référence est celle que les conseillers prévoyaient pour ce trimestre, rangée par le moteur à la publication
  (`publications.publiees[].prevu` : médiane, bas, haut ; un trimestre révisé garde la bande de sa première
  publication). Le libellé lit `position` (`dans`, `au_dessus`, `au_dessous`) : « dans la bande prévue », « hors de
  la bande prévue, au-dessus », « hors de la bande prévue, au-dessous ». La tuile écrit « prévu : ⟨médiane⟩ (bande
  ⟨bas⟩ à ⟨haut⟩) » sous la valeur publiée. `prevu` nul (trimestre sans projection) : aucune ligne, aucun repère.
- **Ordre des blocs (révision J1-UX4)** : résumé ; pause éventuelle ; « Ce qui a changé » (avec le fil des voix,
  §4.16) ; « Ce qui est en jeu » (§4.15) ; « L'année en 4 chiffres », repliée sauf la première fois après une
  publication (§4.15) ; tuiles ; agenda et journal.
- **Une mention de prudence par écran** (`j1-perimetre-demo.md` §11.4 ; GX-F8) : en pied de la zone des tuiles,
  toujours à la même place, une ligne qui nomme la réserve dominante de l'écran et renvoie à « Pourquoi ce
  chiffre ? ». Les états des chiffres gardent leur pictogramme et leur libellé ; ils ne s'empilent pas avec des
  étiquettes de prudence.
- **Agenda** sur trois mois (le mois et les deux suivants) ; **Journal** : trois titres (fragments), chacun
  s'ouvre sur le chiffre qu'il cite.
- **Pause automatique** : bandeau non modal en tête (« Pause : publication du 3e trimestre 2027 »), boutons
  « Voir ce qui a changé » et « Régler les pauses ».
- **Télémétrie** : `mois_affiche`, `ecran`, `pause_auto`, `indicateur_hors_bande`, `pourquoi_ouvert`
  (origine `tuile`).

### 4.3 Pourquoi ce chiffre ? (maquette 04)

- **But** : passer de « ce qui se passe » à « pourquoi » puis à « d'où ça vient » (10-vision, trois niveaux
  de lecture), en **trois clics au plus depuis le tableau de bord** (P4) :
  1. clic 1 : « Pourquoi ? » sur une tuile ou un terme de bandeau → **niveau 1**, cascade par canal (écart
     entre publié et prévu, ou effet d'une mesure) ;
  2. clic 2 : « Détail » d'un canal → **niveau 2**, paramètres en jeu, fourchette des conseillers, source au
     registre ;
  3. clic 3 : lien vers la **fiche de mécanisme** (niveau 3), servie avec le build (chemin relatif, comme
     FIS-001 au J0).
- **Forme** : panneau non modal au-dessus de l'écran d'origine, fil d'Ariane, retour par Échap. Chaque
  cascade a une vue tableau équivalente ; canal dominant nommé en une phrase (fragment).
- **Aveuglement** : les fourchettes sont celles des conseillers ; aucune valeur du monde caché avant la
  révélation (JEU-001).
- **Télémétrie** : `pourquoi_ouvert` à chaque niveau ; `origine` ∈ {`tuile`, `bandeau`, `cascade`,
  `atelier`, `carte`, `journal`, `parlement`, `decret`, `bilan`} ; `clics_depuis_tableau_de_bord` = nombre
  d'activations depuis le dernier `ecran(tableau_de_bord)`, `null` si le chemin ne part pas du tableau de
  bord. Contrôle automatique de P4 : pour chacune des 6 tuiles, la cascade (niveau 1) est atteinte en 1 clic.

### 4.4 Carte et calque « ce qui a bougé ce mois-ci » (maquette 05)

- **But** : voir où le pays a réagi, sans piloter la carte.
- **Calque par défaut d'un mois** : « ce qui a bougé ce mois-ci », popularité par région (design.md §3),
  échelle divergente à domaine fixe (palette.md §3), légende numérotée avec bornes, sens des teintes rappelé,
  source « sortie du modèle », précision de comparaison (R3), motifs en option, tableau de lecture.
- **Survol ou focus d'une région** : phrase du moteur avec la bande (« rejet en hausse chez les locataires
  du privé : hausse des loyers (sortie du modèle) »).
- **Curseur temporel** depuis juin 2027 ; animation désactivée si moins d'animations est demandé.
- **Condition §11.4** : le calque « Gagnants et perdants » par région est grisé avec la mention descriptive.
- **Télémétrie** : `ecran` (`carte`), `pourquoi_ouvert` (origine `carte`).

### 4.5 Juillet : session extraordinaire, dépôt du brouillon, puis E1 (maquettes 21 et 37, révisées J1-UX4)

- **But** : payer sa première décision avant 5 min, en sachant combien (P5), puis voir le monde répondre.
- **Entrée** : la publication du 2e trimestre passe sans pause (design.md §11.1) ; la bulle T1.2 (états d'un
  chiffre) s'ancre à la première tuile publiée, et T1.1 au premier « Ce qui a changé » (§5). Puis la pause
  `etape_parlementaire` « Session extraordinaire ouverte » s'affiche en tête, **avec le brouillon de juin
  en premier**.
- **Le brouillon** : son bandeau est **recalculé pendant l'avance du mois** (cache vidé au passage en juillet,
  ADR 0003-A7, point 7, condition 3). Tant que le calcul n'est pas fini, la prévision de juin reste visible
  **en gris**, état « prévision d'une version précédente (juin 2027) » ; « Déposer » reste désactivé avec sa raison
  écrite (« la prévision de juillet est en cours : 12 sur 30 »). Quand la nouvelle est complète, l'ancienne se
  replie sous « Voir la prévision de juin », toujours en gris : le joueur peut comparer, l'écran ne calcule aucun
  écart entre les deux.
- **Choix de même rang**, sous le bandeau : « Déposer ce texte » (bouton principal, sous son bandeau complet),
  « Modifier le brouillon » (atelier complet, étapes 1 à 5), « Prendre l'autre texte » (sa carte, avec ses deux
  sens, sans présélection, bandeau complet : ses lots sont aussi préparés), « Ne rien déposer cette session ».
  Brouillon vide (« Ne rien préparer » en juin) : les deux cartes de juin, à deux sens, dans le même ordre.
- **Paiement** (A4 de `retours-par-decision.md`) : le terme « capital politique » du bandeau rejoint la jauge, qui
  baisse du prix rangé par le moteur ; la place de la session se remplit ; l'hémicycle montre le décompte prévu et
  sa bande, avec « Rallier un groupe » et « 49.3 » si le décompte prévu est sous la majorité (jamais imposés).
- **E1, après le dépôt** (ou après « Ne rien déposer ») : carte d'événement « Rapport de la Cour des comptes »,
  trois options gratuites (étude, brouillon du budget, prendre acte), §4.16 et maquette 37. E1 reste certain au
  mois 2 ; il ne s'affiche jamais avant l'étape du dépôt (§13.7 bis, point 1).
- **Ordre des textes et des sens** : parité de la graine, comme en juin ; « Ne rien déposer cette session » de
  même rang.
- **Télémétrie** : `ecran` (`atelier.session_juillet`), `pause_auto` (`etape_parlementaire`, puis `evenement`),
  `bandeau_affiche` par lot affiché complet, `action_validee` (`session_extraordinaire`, puis `deposer_texte`), puis
  `action_validee` (`evenement`) pour E1.

### 4.6 Atelier de loi par étapes (maquettes 06 à 11)

Étapes en onglets, dans l'ordre de lecture, jamais imposées (design.md §6.4.2). Un repère ✓ marque une étape
vue ; « Déposer » n'est actif qu'avec une prévision complète du texte affiché.

| Étape | Ce que voit le joueur | État du bandeau | Ce qui déclenche un calcul | Maquette |
| --- | --- | --- | --- | --- |
| 1. Partir de la base | France « à règles inchangées » : solde, dette, prime de risque à 1, 3 et 10 ans, médiane et bande ; priorités notées ; premiers avis | Absent (rien n'est proposé) | Rien : calculée pendant l'avance du mois | 06 |
| 2. Composer | Leviers (12, dont 2 grisés si §11.4) et instruments débloqués ; pour chaque levier modifié : règle avant et après, bornes, refus structuré, **effet mécanique étiqueté** | **Partiel** : « Capital politique ⟨coût de base⟩ + rejet prévu : après la prévision · Capacité · Ordre du jour · Solde public : effet mécanique en année pleine » | Chaque modification : immédiat (cible 0,1 s) | 07 |
| 3. Prévoir | Progression (n sur 30), un point par tirage ; puis effets par canal et par horizon avec bande ; 10 ans en arrière-plan | « en cours (n sur 30) », puis **complet** | Part seule 1 s après la dernière modification, ou « Prévoir maintenant » ; toute modification relance | 08, 09 |
| 4. Peser | Gagnants et perdants par segment (jour d'après, 1 an, 3 ans), cascade d'un segment, avis | Complet | Aucun (lecture) | 10 |
| 5. Déposer | Contenu du texte, bandeau complet, ressources après dépôt, calendrier | Complet ; variante périmée ; variante ressource manquante | Aucun ; le clic envoie la commande | 11 |

**État du bandeau avant la prévision** (exigence du brief) : à l'étape 2, seuls les termes immédiats ont un
chiffre ; le rejet prévu affiche « après la prévision », le solde affiche l'effet mécanique étiqueté ; pendant
la prévision, « en cours (n sur 30) » ; aucun coût en capital politique n'apparaît avant le 30e tirage.

**Réglage d'accessibilité proposé** : « Prévision : automatique (après une seconde sans modification) / sur
demande ». La valeur par défaut reste automatique (design.md §6.4.2) ; « sur demande » évite à un joueur au
clavier ou au lecteur d'écran des relances à chaque pause dans sa saisie. Écart signalé au directeur de jeu
(§8, question 7).

**Télémétrie** : `ecran` à chaque étape ; `bandeau_affiche` quand le bandeau **complet** s'affiche pour une
version (une fois par `empreinte_lot`) ; `action_validee` (`deposer_texte`) au dépôt. Un bandeau partiel n'émet
pas `bandeau_affiche` (il ne porte pas le coût complet) ; la variante « ressource manquante » l'émet, avec
`ressources_manquantes` non vide.

**Brouillon du budget en septembre, dépôt en octobre (révision J1-UX4 ; §13.7 bis, point 2 ; GX-F2).**

| Mois | Ce que fait l'atelier du texte budgétaire | Ce qui reste pour le mois suivant |
| --- | --- | --- |
| Septembre | La ministre présente la base (étape 1, calculée pendant l'avance). Le joueur compose son **brouillon** (étapes 2 et 3, gratuites) ; la prévision part comme ailleurs. Le bandeau complet porte la mention « prévision à refaire après la publication d'octobre ». Aucun bouton « Déposer » (le dépôt est ouvert en octobre) | Le brouillon, épinglé dans l'agenda d'octobre (« Octobre : déposer le budget 2028 ») |
| Octobre | La pause de publication ouvre le mois. Le brouillon revient **avec sa prévision recalculée** pendant l'avance (celle de septembre en gris tant que la nouvelle n'est pas complète, §3.3 point 7). Les bulles T2.2 à T2.5 s'ancrent à leur élément (§5). À l'étape « Déposer » : **hypothèse de croissance** (basse, centrale, haute ; aucune présélection ; design §17.6), choisie sur la bande des conseillers **de ce mois**, puis dépôt | Le dépôt et l'hypothèse entrent dans « Ce qui est en jeu » avec « jugée en avril » (§4.15). Les demandes des groupes arrivent en novembre (E6) |

- **Étape « Déposer » en octobre** : sous le contenu du texte, le choix de l'hypothèse en trois options de même
  gabarit, dans l'ordre basse, centrale, haute (ordre de la règle, pas de recommandation de l'interface). Chaque
  option : seuil **provisoire** (quantile de la croissance du 1er trimestre 2028 prévue par les conseillers,
  calculé par le moteur), chance de réussite selon les conseillers (« 1 chance sur 4 »), gain si tenue et perte
  sinon, gain moyen « 0 selon vos conseillers », la phrase « Seuil ajusté des mesures adoptées d'ici avril » et,
  sur une ligne séparée, la recommandation de la ministre (« La ministre recommande l'hypothèse ⟨basse⟩ »), sans
  le mot de son trait. « Déposer » reste désactivé tant qu'aucune hypothèse n'est choisie, avec la raison écrite.
- **Facultatifs en octobre** : « Peser » (gagnants et perdants, avis) et « Comparer » restent ouverts, sans bulle
  du guide qui y pousse (anciennes T5.5 et T5.6) ; le Parlement d'octobre se lit (décompte prévu, bande), les
  demandes viennent en novembre.

### 4.7 Gagnants et perdants, avis (maquette 10)

- **Tableau par segment** (la trentaine de segments du rejet prévu) : colonnes jour d'après (mécanique,
  étiqueté), 1 an et 3 ans (prévus, bande), part des ménages perdants (prévue, bande) ; tri par toute
  colonne, au clavier ; par défaut, tri par perte à 1 an.
- **Cascade d'un segment** : ligne activée → contributions par canal.
- **Vue par décile, calque par région** : grisés avec la mention du §11.4 tant que la condition s'applique ;
  avec B10 livré, le biais chiffré s'affiche dans la vue par décile (texte validé par `neutralite`).
- **Avis** : trois centres d'études fictifs, une organisation syndicale, une organisation patronale ;
  fragments remplis par la prévision ; ordre alphabétique des noms fictifs, même mise en forme.
- **Question en attente** (design.md §11.4) : les segments définis par le niveau de revenu restent affichés
  tant que `neutralite` n'a pas répondu ; aucune question du tutoriel ne dépend d'eux.
- **Télémétrie** : `ecran` (`gagnants_perdants`, `avis`), `pourquoi_ouvert` (origine `cascade`).

### 4.8 Parlement (maquette 12)

- **Résumé** : texte, étape, décompte prévu par rapport à la majorité, demandes en attente.
- **Procédure** : étapes de `rules/institutions/` en fil horizontal.
- **Décompte prévu** avec bande ; hémicycle en double du tableau ; groupes désignés par leur parti fictif,
  sans teinte propre.
- **Demandes des groupes** (en **novembre** pour le budget, révision J1-UX4 ; en octobre, le Parlement montre le
  seul décompte prévu) : chaque demande est une modification de levier, avec son effet prévu (solde,
  voix, bande) et son bandeau au focus ; « Accepter » relance la prévision du texte avant la mise à jour du
  décompte ; « Rallier sans concession » coûte du capital politique.
- **Voie du 49.3** : affichée dès que le décompte prévu reste sous la majorité, avec son coût et le risque
  de censure estimé (bande), jamais imposée.
- **Décembre** : vote ou 49.3, motion de censure éventuelle, Conseil constitutionnel (deux règles du J1),
  promulgation, chacun en étape avec pause `etape_parlementaire`.
- **Télémétrie** : `ecran` (`parlement`), `pause_auto` (`etape_parlementaire`), `bandeau_affiche` et
  `action_validee` (`accepter_demande`, `rallier_groupe`, `recourir_49_3`).

### 4.9 Carte de décret (maquette 13)

- Dialogue ouvert par la pause `decret`. Titre, une phrase de contexte, deux à quatre options côte à côte,
  même gabarit, chacune avec son bandeau complet (prévu pendant l'avance du mois ; sinon progression et
  validation en attente, design.md §6.4.2) et ses segments les plus touchés.
- Aucune option présélectionnée ; options dans l'ordre de la carte (de part et d'autre du maintien) ;
  l'asymétrie éventuelle vient du droit et s'écrit (D1 : « pas d'option en dessous de la règle légale » avec
  sa référence).
- Échap ferme sans décider ; la carte reste dans l'agenda du mois et l'avance attend la décision.
- **Télémétrie** : `pause_auto` (`decret`), `ecran` (`decret`), `bandeau_affiche` par option affichée,
  `action_validee` (`decret`).

### 4.10 Arbres (maquette 14)

- Onglets : arbre commun, puis les voies par ordre alphabétique ; même mise en page pour chaque voie ; graphe
  doublé d'une vue liste.
- Nœud sélectionné : ce qu'il débloque, par où il passe (fiche, levier), risques modélisés, **bandeau
  immédiat** (capital politique selon le rang, 1 point de capacité pendant la préparation et ses dates, date
  où il sera prêt, dépense éventuelle par le moteur).
- Nœud non déblocable : prérequis manquants en texte ; le bandeau reste affiché avec ce qui manque (P9 compte
  les actions tentées, il faut donc que le bandeau s'affiche).
- L3 en version de test : mention « L'instrument de ce nœud n'est pas ouvert dans cette version de test »
  dans son bandeau (§11.4 point 5).
- **Études d'évaluation** (maquette 22) : panneau « Études », ouvert depuis cet écran et depuis le niveau 2 de
  « Pourquoi ce chiffre ? » (« Commander une étude sur ce paramètre »). Ouvertes à tous ; une à la fois, deux
  avec C1 ; délai **6 mois, 3 avec C1** (design.md §8, A6b) ; aucun capital politique ; dépense passée par le
  moteur ; bandeau complet ; date de résultat calculée et affichée avant le lancement (« résultat en février
  2028 »), et « après le bilan de mai » quand c'est le cas. Aucune question présélectionnée.
- **Étude rendue** : pause automatique `etude_rendue` au premier écran du mois de jeu *k* + *D* + 1 (étude
  lancée à l'indice *k*) ; le résultat montre la fourchette des conseillers avant et après (resserrée,
  déplacée), jamais la valeur du monde ; les prévisions faites avant passent en « prévision d'une version
  précédente ». Une étude rendue **à l'indice 12** n'ouvre pas de pause : elle apparaît au bilan (§4.14).
- **Télémétrie** : `ecran` (`arbres`, `etudes`), `bandeau_affiche` et `cout_affiche`, `action_validee`
  (`debloquer_noeud`, `lancer_etude`), `pause_auto` (`noeud_pret`, `fin_mise_en_oeuvre`, `etude_rendue`) plus
  tard.

### 4.11 Question en jeu P4 (maquette 15, version de test)

- Mois 5, 8 et 11, au clic sur « Mois suivant » ou « Jusqu'au prochain événement » : dialogue modal avant
  `mois_quitte`. Indicateur : le plus éloigné de sa bande parmi les publiés du mois (désigné par le moteur à
  partir des publications, pas par l'interface).
- Texte fixe : « En une phrase, pourquoi ⟨indicateur⟩ a-t-il bougé ? » ; champ libre ; « Je ne sais pas » ;
  aucune aide dans le dialogue.
- **Télémétrie** : `question_p4` (indice, indicateur, texte). Proposition : durée exclue de la durée active,
  comme un questionnaire (§8, question 9).

### 4.12 « À vous » (maquette 16)

- Fin de décembre 2027, après la promulgation (ou après la censure, avec la même structure). Contenu de
  design.md §11.3 : agenda de janvier à mai, places libres, ressources, nœuds en préparation et date, mesures
  en vigueur au 1er janvier, études en cours et date de résultat.
- Dernière question : « Que voulez-vous avoir changé d'ici mai ? » ; note facultative, gardée dans la liste du guide,
  jamais lue par le jeu.
- « Passer en janvier 2028 » = `mois_quitte`(7) ; version de test : Q-A (`questionnaire_debut`,
  `questionnaire_fin`, nom `Q-A`), puis `mois_affiche`(8). Les bulles du guide s'arrêtent ; plus aucune question ni mise
  en évidence.

### 4.13 Mois non guidés (mois 8 à 12)

Mêmes écrans, aides permanentes seulement : pauses automatiques par défaut, agenda, bandeau de coût,
« Pourquoi ce chiffre ? », glossaire. Ce que le joueur rencontre (design.md §11.3) : deux mois de résultats
(janvier, avril ; P4 aux mois 8 et 11), le texte ordinaire de l'année (dépôt en janvier dans l'atelier, même
parcours qu'en octobre, avec coût de base), nœuds prêts, décrets du calendrier, 0 à 2 crises.

**Crise** (pas de maquette au J1-A5, à faire avant la phase D) : bandeau de pause `crise` avec compte à
rebours en mois, réponses proposées par le moteur avec leur bandeau, entrée « crise » dans l'agenda. Une crise
qui tombe en saison budgétaire est annoncée dans l'agenda et présentée après l'étape budgétaire du mois
(design.md §5).

### 4.14 Bilan d'étape et révélation (maquettes 17 à 20, et 40)

Ordre de design.md §12.1, avec retour arrière possible entre les écrans 1 à 3 :

1. **Objectifs** : atteint, en cours ou manqué, mesure et seuil, valeur avec état (publié ou prévu avec bande).
2. **L'année** : textes, décrets, nœuds, 49.3 ; **études rendues**, dont celle rendue à l'indice 12 avec la
   mention « rendue à l'ouverture du bilan » et le déplacement de la fourchette des conseillers qu'elle produit
   (sans pause séparée, hors P8) ; études en cours et date de résultat ; capital politique gagné et dépensé par
   poste ; capacité occupée.
3. **La suite** : « Terminer la première année » et « Continuer jusqu'en mai 2030 », même forme, chacun avec
   ce qu'il montre et ce qu'il ferme ; version de test : « Terminer » seul, avec la phrase « Cette version de
   test s'arrête au mois 12 ». **Sous les boutons**, la ligne de la limite connue (design.md §12.1 point 3,
   texte exact) : « La graine est affichée et la partie peut être sauvegardée : rien n'empêche de revenir à ce
   choix après la révélation, ou de rejouer ce monde. Le jeu ne le contrôle pas ; la révélation est inscrite au
   journal de la partie. » Même style que les autres notes (pas de mise en garde, pas d'icône d'alerte).
4. **Écart à la France tendancielle** : après « Terminer », écart réel observé (date du dernier trimestre
   publié), puis projeté à 3 et 10 ans avec bande ; après « Continuer », écart estimé par les conseillers,
   étiqueté comme tel. Chaque ligne s'ouvre sur sa cascade. Pas de ventilation par décile ni par région tant
   que §11.4 s'applique.
5. **Questionnaire Q-B** (version de test), avant la révélation.
6. **Révélation, en temps successifs** (après « Terminer » seulement ; révision J1-UX4, maquettes 20 et 40 ;
   `retours-par-decision.md` A7 ; ADR 0003-A7, point 6). Un **bandeau de rejeu collant en tête**, dès le premier
   temps : « Rejouer ce monde », « Autre monde », « Passer à l'écran de fin », et ce que veut dire « mêmes chocs »
   (`textes.rejeu.aide.meme`, plus une phrase d'exemple à écrire : un événement tiré au hasard revient au même mois
   quand ses conditions sont réunies, par exemple la mise en cause de la ministre ; le mois est lu dans le journal
   de la partie). Puis :
   1. **La vraie valeur tombe** : pour `parametres_determinants[0]`, les 30 avis des conseillers en points, leur
      fourchette et leur médiane ; 3 s plus tard, la valeur du monde (triangle) et son **quart dit en mots**
      (`textes.rejeu.quart.*`). Les deux paramètres suivants au clic, un par un. Une phrase dit comment le moteur
      l'a désigné (année rejouée avec ce paramètre à la médiane des conseillers). Mouvement réduit : pas de chute.
   2. **Ce que vos conseillers ont manqué** : `erreurs_de_prevision[0]` (publié, médiane, bande, position), relié
      au paramètre du temps 1 (`canal` nul au J1) ; cascade à un clic ; les autres prévisions dans l'ordre du moteur.
   3. **Le pari d'avril et les études**, relus avec la vraie valeur (champs de l'hypothèse, D6 ; études rendues).
   4. **Le crochet de rejeu** (`rejeu.crochet`, J1-N11) : il ne suggère ni levier ni sens.
   5. **La réplique de clôture** de la ministre (ou de qui lui a succédé), selon son trait, jamais affiché.
   6. **Écran de fin** : « Rejouer ce monde » et « Autre monde » en tête, puis la carte de fin et la une finale ;
      école du monde, graine, et la **même ligne de limite connue** qu'à l'écran 3, derrière un lien.
   Version de test : un clic sur un bouton de rejeu ouvre d'abord **Q-C**, puis lance ; « Passer » mène à l'écran
   de fin, où Q-C précède aussi les boutons. La partie est close. Données manquantes : les 30 valeurs des
   conseillers, les bornes et l'unité par paramètre, la position de chaque erreur (§8.1, D9) ; sans elles, l'axe
   montre la fourchette et la vraie valeur seulement.

**Télémétrie** : `bilan_ouvert` (à l'ouverture de l'écran 1), `ecran` à chaque écran, `questionnaire_debut`
et `questionnaire_fin` (Q-B, Q-C), `revelation_ouverte`, `ecran` par temps de la révélation (`revelation.1` à
`revelation.6`), `rejouer` (`ce_monde` ou `autre_monde`),
`session_fin`.

### 4.15 Clarté de l'objectif : pastille « Cap », 4 chiffres, prochain rendez-vous, « Ce qui est en jeu » (maquettes 35 et 36, J1-UX4)

Règle (`clarte-objectif.md` §1) : à tout moment, sans clic, l'écran répond à « Que cherché-je ? », « Où en
suis-je ? », « Qu'est-ce qui vient ? ». **Aucun chiffre n'est calculé par l'interface** : ni écart, ni
pourcentage d'avancement, ni note, ni tri. Le jeu ne dit jamais quel levier ou quel sens rapproche du cap.

**Pastille « Cap »** (barre, à gauche de la date ; téléphone : barre compacte, deuxième ligne).

| État | Lu dans `VueJoueur.objectifs` (ADR 0003-A7, point 3) | Libellé (proposition, à écrire par `narrative-designer`) |
| --- | --- | --- |
| En cours | `atteint_a_ce_jour` faux, `mois_repasse` nul | « ⟨objectif⟩ · en cours · mesuré en mai 2030 » |
| Atteint à ce jour | `atteint_a_ce_jour` vrai | « ⟨objectif⟩ · atteint à ce jour » |
| Atteint puis repassé | `atteint` vrai, `atteint_a_ce_jour` faux, `mois_repasse` non nul | « ⟨objectif⟩ · atteint en ⟨mois_atteint⟩, plus atteint depuis ⟨mois_repasse⟩ » (même phrase pour un seuil à la hausse ou à la baisse) |
| Deux objectifs | deux éléments | Deux lignes dans la pastille, dans l'ordre de déclaration |

- Un **point discret** (accent, 9 px, avec le texte « nouvelle publication » pour le lecteur d'écran) quand
  l'indicateur du cap vient d'être publié ce mois ; il disparaît à l'ouverture du panneau.
- Jamais « manqué » pendant la démo (annexe des ressources §5.4). Aucune couleur selon l'état ni selon le sens.

**Panneau du cap** (clic ou Entrée sur la pastille ; téléphone : panneau du bas ; `ecran` = `cap`). Pour chaque
objectif :
1. seuil, sens et échéance (« baisse d'au moins ⟨S⟩ point d'ici mai 2030 ») ;
2. valeur de référence et sa date (`reference`, indice 0), dernière valeur publiée et sa date (`derniere`),
   variation publiée depuis la référence (`variation`) : trois chiffres publiés, sans bande, avec leur date ;
3. **projection des conseillers à mai 2030**, médiane et bande (`previsionEnCache(base, Ans3).objectifs`), avec
   la phrase « à législation en vigueur, sans nouvelle mesure, selon vos conseillers » : la projection ne
   montre jamais l'effet d'un brouillon (A7, point 3) ;
4. un axe qui porte la bande de la projection et le seuil (deux valeurs du moteur), **sans barre de
   progression** ni zone colorée « réussite » ;
5. la phrase « Mesuré en mai 2030 ; la démo s'arrête en mai 2028. » et la règle du gain en une ligne.
Projection absente (pas encore calculée) : « projection en cours », jamais une valeur sans bande.

**L'année en 4 chiffres** (bande repliable du tableau de bord ; téléphone : tête de l'onglet « Mois »). Les quatre
identifiants de `BILAN_V1`, dans l'ordre (croissance sur un an, chômage, inflation, dette), lus dans
`publications.depuis_lancement` : valeur publiée, trimestre, variation depuis le trimestre de référence, et la
ligne « Ce que montrera votre carte de fin ». Aucune couleur, aucun classement. Elle se déplie **une fois** au
mois de résultats, puis reste repliée en une ligne (« L'année en 4 chiffres · publié au ⟨trimestre⟩ »).
`derniere` nulle : « pas encore de publication depuis votre arrivée ; prochaine : ⟨mois⟩ ».

**Prochain rendez-vous** (barre, après la date) : « ⟨Mois année⟩ · mois ⟨n⟩ sur 12 · prochain : ⟨rendez-vous⟩ ».
Le rendez-vous est la première ligne de l'agenda ordonné par le moteur (§8.1, D5) : session, publication, dépôt du
budget, vote, jugement de l'hypothèse, résultat d'étude, bilan. Un mois sans décision attendue met en avant
« Jusqu'au prochain événement » et dit où il atterrit (« jusqu'en avril : publication »). Mois 12 : « Dernier
mois : le bilan suit » dès l'ouverture (`rythme-annee.md` §4, point 5).

**Ce qui est en jeu** (bloc du tableau de bord, sous « Ce qui a changé » ; 5 lignes au plus, dans l'ordre
d'échéance rendu par le moteur ; « Voir tout » au-delà). Une ligne = un libellé, son échéance en mois, et ce qui
peut arriver, chiffré par le moteur :

| Ligne | Source | Forme (proposition) |
| --- | --- | --- |
| Hypothèse de croissance (GX-F9) | Hypothèse (§8.1, D6) | « Hypothèse ⟨haute⟩ défendue en octobre · jugée en avril sur la croissance du 1er trimestre · seuil provisoire ⟨s⟩ · ⟨1 chance sur 4⟩ selon vos conseillers au dépôt · tenue : +3, non tenue : −1 ». Épinglée du dépôt jusqu'au jugement d'avril |
| Affaire ouverte (E2) | `cartes.marqueurs` (`probabilite_mensuelle`, `fin`) | Libellé et échéance de `evenements.marqueurs.affaire_ouverte` |
| Enquête, départ annoncé | `cartes.marqueurs` | Libellés des marqueurs |
| Engagement d'amender (E4) | `cartes.marqueurs` (`cout_a_echeance`) | Libellé et échéance, coût à l'échéance |
| Engagement avant décret (E9) | `cartes.engagements` | Libellé, décret, coût de rupture |
| Étude en cours | `etudes.en_cours` | « Étude ⟨question⟩ · résultat en ⟨mois⟩ » |
| Nœud en préparation | arbres (état du nœud) | « ⟨nœud⟩ · prêt en ⟨mois⟩ » |
| Réforme en mise en œuvre | Parlement (étape, date d'effet) | « ⟨texte⟩ · ⟨étape⟩ · premiers effets publiés en ⟨mois⟩ » |
| Compte à rebours de K1 | crise | « Tension sur la dette · décision avant ⟨mois⟩ », repère de forme, sans rouge |

**Avril : le pari jugé (GX-F9).** En mars, l'agenda porte « Avril : votre hypothèse de croissance est jugée ». En
avril, la pause de publication montre côte à côte le **seuil provisoire** du dépôt et le **seuil final**
recalculé par le moteur, la valeur publiée, tenue ou non, et la phrase « Le seuil a été recalculé avec la
législation en vigueur : vos mesures ne l'ont ni aidé ni gêné » ; « Pourquoi ? » ouvre la cascade de l'écart (canal
dominant). La lettre de la ministre, s'il y a départ, suit (E3, carte d'événement).

**Quand on le montre** : tableau de `clarte-objectif.md` §3 ; « À vous » (fin décembre) reprend cap, 4 chiffres et
« Ce qui est en jeu » jusqu'en mai sur une seule page.

**Télémétrie** : `ecran` (`cap`) à l'ouverture du panneau ; rien d'autre (aucune action).

### 4.16 Événements, marqueurs à échéance et fil des voix (maquettes 37 à 39, J1-UX4)

**Deux registres** (`j1-perimetre-demo.md` §13.4) : la **voix du jeu** (titre, constat, chiffres, étiquettes,
options, marqueurs) reste descriptive ; les **voix partisanes** (groupes et partis parodiques, organisations
fictives, journaux, la ministre dans son rôle) peuvent juger, exagérer et faire rire, **entre guillemets,
attribuées, jamais dans un titre, un chiffre ni la carte de fin**, et **en paires** : une voix qui grince, une
qui s'en félicite, choisies par la même règle de répartie (G6 de `retours-par-decision.md`). Le passage 0 du panel
(`playtest/panel/2026-12-15-passage-0.md`) le confirme : les voix sont ce que le joueur venu de TikTok lit ; une
seule voix par carte, tirée au poids, peut aligner trois outrances du même côté sur cinq cartes.

**Carte d'événement** (pause `evenement` ; dialogue non modal au-dessus du tableau de bord ; `ecran` =
`evenement`). Ordre de lecture, de haut en bas :

1. **En-tête** : catégorie et mois (« Événement · juillet 2027 »), **titre** (voix du jeu, fragment
   `evenements.<id>.titre`), portrait ou emblème générique de l'acteur.
2. **Les voix, en tête, une ligne chacune** : la paire de répliques, **100 caractères au plus par voix**
   (demande du panel), entre guillemets, chacune attribuée (pastille de parti fictif ou d'organisation, une seule
   teinte pour tous, nom fictif). Ordre de la paire : alphabétique des noms fictifs, jamais selon le sens. Au
   toucher ou au clic, la voix s'ouvre sur sa version longue si elle existe.
3. **Le constat** (voix du jeu) : deux à trois lignes, avec ses chiffres et leur bande, lus dans le contexte de la
   carte (`contexteCarte`, valeurs différées comprises). Exemple E1 : solde prévu, bande, trajectoire de
   référence, écart.
4. **Les options**, même gabarit, dans l'ordre de `cartes.en_attente[].options` (ordre d'affichage rendu par le
   moteur), **aucune présélection**. Chacune : libellé (`evenements.<id>.options.<option>`) ; **son bandeau**
   (`prix({"type": "ChoisirOption", …})` : capital politique, capacité, places, dépense) ; ce qu'elle crée
   (« crée : ⟨marqueur⟩ jusqu'en ⟨mois⟩ », lu dans la définition de la carte) ; la mention « Choix de récit : aucun
   chiffre ne change » pour une option `recit` ; « Ouvre l'atelier : les coûts ordinaires du texte s'appliquent »
   pour une option qui ouvre un outil ; le bouton **sous** son bandeau.
5. **Simplification de jeu, repliée** (pied de carte, une ligne toujours visible, jamais au survol) :
   « Simplification de jeu : ⟨résumé d'une ligne⟩ ▸ » ; le texte entier (jusqu'à 720 caractères aujourd'hui, E4)
   s'ouvre au clic ou au clavier. Le résumé d'une ligne est un fragment à écrire (`evenements.<id>.simplification_courte`).
   **À arbitrer** par `directeur-jeu`, avec l'avis de `neutralite` (les simplifications viennent de ses revues) ;
   proposition : déplié la première fois qu'un type de carte paraît dans la partie, replié ensuite.
6. **Mention « mise en scène »** des voix (« Les réactions citées sont une mise en scène : elles ne changent aucun
   chiffre ») : en entier à la première carte de chaque type qui porte des voix (passage 0 du panel), puis en une ligne
   courte « Voix mises en scène, sans effet ▸ ». Même proposition, même arbitrage.

- **Au choix** (A5 de `retours-par-decision.md`) : la carte choisie se soulève, les autres s'estompent ; paiement
  comme au dépôt (jauge, étiquette « −⟨prix⟩ ») ; l'option qui ouvre un outil y mène directement ; le marqueur
  créé entre dans « Ce qui est en jeu » (300 ms) et dans l'agenda ; les voix répondent en une ligne (P2).
- **Échap** ferme sans décider ; la carte reste dans l'agenda du mois ; l'avance attend la décision si la carte
  l'exige (`statu_quo` sinon, à la fin du mois, selon la règle des cartes).
- **Un événement à choix par mois au plus** ; deux temps forts le même mois : l'un après l'autre, le second annoncé
  dans l'agenda (`rythme-annee.md` §4).

**Marqueurs à échéance** (`cartes.marqueurs`, `cartes.engagements`).
- Visibles à trois endroits : **« Ce qui est en jeu »** (§4.15) ; **l'agenda**, au mois de leur fin ; et **sur
  l'élément qu'ils concernent** (pastille sous le portrait de la ministre : « Mise en cause en cours · jusqu'en
  mars 2028 » ; sur le texte au Parlement pour un engagement d'amender).
- Libellé et échéance : `evenements.marqueurs.<m>.libelle` et `.echeance`, avec `fin` (mois), `probabilite`
  (part, « 8 % par mois ») et `cout` (entier) lus dans la vue. **Aucun compte à rebours calculé par l'écran** :
  « jusqu'en ⟨mois⟩ » seulement, sauf si le moteur rend un nombre de mois restants.
- Fin d'un marqueur : une ligne dans « Ce qui a changé » (« L'affaire est close. », `evenements.commun.affaire_close`) ;
  la ligne quitte « Ce qui est en jeu ».
- Engagement rappelé au décret (E9) : la voix du jeu dit « Vous vous étiez engagé sur ⟨option⟩ ; le décret retient
  ⟨option⟩ » (`evenements.commun.engagement_rappel`) ; les deux organisations répondent en paire, dans leur voix
  (« promesse non tenue » d'un côté, satisfaction de l'autre ; §13.4, EV6 adoucie).

**Fil des voix dans « Ce qui a changé »** (§13.2, point 5).
- À l'**entrée en vigueur** d'une mesure et après un fait marquant (`faits` : `texte.issue`, `carte.choix`,
  `ministre.depart`…) : une ligne de la voix du jeu (« Le texte ⟨intitulé⟩ est entré en vigueur le 1er janvier »),
  puis **la paire de voix**, une ligne chacune, entre guillemets, attribuées. Elles ne portent **aucun nombre** et
  ne lisent que ce qui est déjà affiché (effet mécanique par segment, effet sur le solde), jamais le rejet prévu.
- « Grève » et « manifestation » n'y paraissent que comme un **appel** d'une organisation fictive (« ⟨organisation⟩
  appelle à manifester »), jamais comme un fait constaté par le jeu.
- Elles ne comptent pas dans le plafond d'un événement à choix par mois ; elles vont aussi au journal.
- **Journal** : trois titres de journaux fictifs, chacun attribué au journal et entre guillemets ; un titre chargé
  a son pendant dans le corpus (« Les agences sanctionnent » / « Les agences saluent »), vérifié par `neutralite`
  sur l'ensemble.

**Télémétrie** : `pause_auto` (motif `evenement`), `ecran` (`evenement`), `bandeau_affiche` par option affichée
avec un prix complet, `action_validee` (`evenement`, avec l'option). Le fil des voix n'émet rien.

## 5. Le guide : bulles de première rencontre (révision J1-UX4, remplace le carnet en panneau)

Le script est dans `j1-tutoriel.md` (§2 et §3). Forme commune :

- **Une bulle par notion, une seule fois**, à la **première rencontre** de l'élément visé (premier bandeau
  complet, première tuile publiée, premier « Ce qui a changé », premier calque d'août, premier épinglage de
  l'agenda…). Elle est ancrée à l'élément (flèche vers lui, contour en tirets de l'élément, sans animation), se
  place sans le masquer, et ne recouvre jamais un bouton d'action ni un bandeau de coût.
- **Contenu** : la question du script en gras (une phrase), une ligne d'aide facultative, deux boutons :
  « Compris » (ferme la bulle) et « Plus tard » (la range dans la liste du guide, sans la reposer). Aucune bulle
  ne contient de consigne, de levier, de sens ni d'option recommandée (`j1-tutoriel.md` §1).
- **Au plus une bulle visible à la fois.** Si deux notions sont rencontrées sur le même écran, la seconde attend
  la fermeture de la première (file dans l'ordre du script). Une bulle n'apparaît jamais pendant un moment
  spectaculaire, une pause « décision en attente » à son ouverture, ni pendant le calcul d'une prévision.
- **Jamais bloquante** : aucune action n'est désactivée par une bulle ; cliquer ailleurs la laisse ouverte, mais
  l'action se fait. Échap la ferme (comme « Plus tard »).
- **Liste du guide** (onglet « Guide » et menu) : toutes les notions rencontrées, dans l'ordre de rencontre,
  chacune rouvrable avec « Où regarder ? » (contour en tirets sur l'élément, sur demande seulement), et les
  notions à venir du mois en gris. Le guide se coupe dans « Options » (lancement) et dans le menu.
- **Mois 1 à 7 seulement** : après « À vous », plus aucune bulle ; la liste reste consultable.
- **Accessibilité** : la bulle est une région `role="note"` reliée à l'élément par `aria-describedby` ; le focus
  ne s'y déplace pas d'office ; elle est annoncée une fois (`aria-live="polite"`). Raccourci « G » pour ouvrir
  la liste du guide (à vérifier contre les raccourcis des lecteurs d'écran, `j1-accessibilite.md`).
- **Textes** : chaînes externalisées. Proposition : `content/tutoriel/budget-2028.yaml` (schéma à créer par
  `architecte`), relu par `narrative-designer` et `neutralite`.
- **Télémétrie** : la proposition `tuto_question` devient `guide_bulle` (`t`, `id`, `etat` ∈ {`affichee`,
  `comprise`, `plus_tard`}), facultative, sans critère attaché (décision de `game-designer-equilibrage`).

## 6. Télémétrie : points d'accroche de tout ce que mesure le §13.1

### 6.1 Événements

| Événement (§13.1) | Émis quand, dans ce parcours | Écran ou élément | Champs (valeurs proposées) |
| --- | --- | --- | --- |
| `session_debut` | Ouverture de l'application en configuration de test, avant le lancement | Application | `t` |
| `session_fin` | Fermeture, ou « Sauvegarder et quitter » suivi de la fermeture | Menu | `t` |
| `pause_debut`, `pause_fin` | Menu › Pause ; « Sauvegarder et quitter » ; reprise | Menu, écran de pause | `t` |
| `entree` | Toute entrée (clic, touche, défilement), au plus une par seconde | Global | `t` |
| `ecran` | Tout changement d'écran ou d'étape d'atelier, ouverture d'un dialogue (décret, Pourquoi ?, P4) | Navigation, onglets, dialogues | `t`, `nom` (§2.2) |
| `mois_affiche` | Premier écran d'un mois (tableau de bord ou pause en tête) | Tableau de bord | `t`, `indice` |
| `mois_quitte` | « Mois suivant », « Jusqu'au prochain événement », « Passer en janvier 2028 » | Barre, « À vous » | `t`, `indice`, `mode` ∈ {`mois_suivant`, `prochain_evenement`} |
| `pause_auto` | Affichage d'une pause automatique | Bandeau de pause, carte de décret | `t`, `indice`, `motif` ∈ {`publication`, `decret`, `etape_parlementaire`, `crise`, `fin_mise_en_oeuvre`, `noeud_pret`, `etude_rendue`, `evenement` (J1-UX4, §11.7 de l'annexe)} |
| `cout_affiche` | **Avec chaque `bandeau_affiche` complet**, dans le même tour d'affichage (P5c) | Bandeau de coût : les valeurs émises sont celles que le bandeau rend, lues sur le même objet (jamais recalculées pour la télémétrie) | `t`, `empreinte_lot`, `capital_politique`, `capacite`, `places` |
| `aide_observateur` | Version de test seulement : l'observateur presse sa touche au moment où il intervient (P3) | Raccourci réservé à l'observateur (proposition : Ctrl+Alt+A pour `aide`, Ctrl+Alt+I pour `incident_technique`, hors des touches des lecteurs d'écran), inactif hors configuration de test ; aucun retour visible ni sonore pour le testeur, seulement une ligne dans le fichier de session | `t`, `type` ∈ {`aide`, `incident_technique`} |
| `indicateur_hors_bande` | Une tuile porte le repère hors bande au premier affichage du mois (une fois par indicateur et par mois) | Tableau de bord, « ce qui a changé » | `t`, `indice`, `indicateur` |
| `bandeau_affiche` | Un bandeau **complet** s'affiche pour une action (atelier étape 3 à 5, texte de juillet, option de décret, demande ou ralliement, 49.3, nœud, étude), y compris quand une ressource manque | Bandeau de coût | `t`, `indice`, `action`, `empreinte_lot`, `ressources_manquantes` |
| `action_validee` | Commande envoyée au moteur (hors avance du temps) | Bouton sous le bandeau | `t`, `indice`, `action`, `empreinte_lot` |
| `pourquoi_ouvert` | Ouverture d'un niveau de « Pourquoi ce chiffre ? » | Tuile, bandeau, cascade, carte… | `t`, `origine`, `clics_depuis_tableau_de_bord` |
| `question_p4` | Réponse (ou « Je ne sais pas ») à la question P4, mois 5, 8 et 11 | Dialogue P4 | `t`, `indice`, `indicateur`, `texte` |
| `questionnaire_debut`, `questionnaire_fin` | Q-A après `mois_quitte`(7) ; Q-B après l'écart du bilan ; Q-C après la révélation | Écran de questionnaire | `t`, `nom` ∈ {`Q-A`, `Q-B`, `Q-C`} |
| `bilan_ouvert` | Écran 1 du bilan, après `mois_quitte`(12) | Bilan | `t` |
| `revelation_ouverte` | Écran de révélation | Révélation | `t` |
| `rejouer` | « Rejouer ce monde » ou « Nouvelle partie » | Révélation | `t`, `choix` ∈ {`ce_monde`, `autre_monde`} |

Nom d'écran ajouté par A6b : `etudes` (panneau des études). Valeurs proposées pour `action` (à aligner sur les commandes d'A4a) : `deposer_texte`,
`session_extraordinaire`, `accepter_demande`, `rallier_groupe`, `recourir_49_3`, `decret`,
`debloquer_noeud`, `lancer_etude`, `evenement` (J1-UX4). Noms d'écran ajoutés par J1-UX4 : `lancement.famille`,
`lancement.cap`, `atelier.brouillon_juillet`, `atelier.session_juillet`, `cap`, `evenement`, `guide`. Le retrait d'une mesure est un `deposer_texte` (un retrait est une mesure).

Exigence de conception tirée de P5 et P9 : **toute action qui coûte s'exécute depuis un bouton placé sous son
bandeau complet**, et une action impossible garde son bandeau visible avec ce qui manque (sinon elle ne serait
jamais « tentée »).

### 6.2 Critères et grandeurs dérivées

| Critère ou grandeur (§13) | Événements qui la portent | Point d'accroche dans le parcours |
| --- | --- | --- |
| Durée active | Tous, plafonnés à 180 s ; hors `pause_*` et `questionnaire_*` | Global |
| Durée d'un mois, mois sautés | `mois_affiche`, `mois_quitte` | Barre (§3.3) |
| P1, P2, P6, P11, P12 | `questionnaire_*` (Q-B, Q-C) ; `rejouer` | Bilan (§4.14) |
| P3 autonomie, blocages | `bilan_ouvert` ; `aide_observateur` (`aide` compte, `incident_technique` à part) ; `ecran` + `action_validee` (300 s sur un même écran) ; feuille d'observation | Raccourci de l'observateur ; aucune bulle du guide après le mois 7 |
| P4 lisibilité des causes | `question_p4` (mois 5, 8, 11) ; chemins de `pourquoi_ouvert` | Dialogue P4 ; « Pourquoi ? » à 1 clic de chaque tuile |
| P5 coût visible | `bandeau_affiche` puis `action_validee` de même `empreinte_lot` ; P5c : `cout_affiche` de même `empreinte_lot` comparé à la variation des ressources du journal rejoué | Bandeau au-dessus de chaque bouton d'action ; mêmes valeurs à l'écran et dans `cout_affiche` |
| P7 rythme | `session_debut`, `mois_affiche`, `mois_quitte`(7), `bilan_ouvert` | Barre, « À vous », bilan |
| P8 temps morts (mois 8 à 12) | `pause_auto` (dont `etude_rendue`), `indicateur_hors_bande`, `action_validee` par mois | Tableau de bord, pauses ; une étude rendue à l'indice 12 ne compte pas (bilan) |
| P9 tension sur les ressources | `bandeau_affiche` avec `ressources_manquantes` ; `action_validee` | Variante « ressource manquante » (maquette 11), nœuds et décrets inaccessibles |
| P10 variété | Journal des commandes (nœuds, leviers du texte budgétaire) | Atelier, arbres |

Proposition hors §13.1 (facultative, à décider par `game-designer-equilibrage`) : un événement
`tuto_question` (`t`, `id`, `etat` ∈ {`affichee`, `resolue`, `passee`}) pour savoir quelles questions du
tutoriel bloquent. Il ne sert à aucun critère existant.

## 7. Frictions repérées (parcours cognitif sur les maquettes)

Parcours testés : lancement → juin → juillet (texte, atelier complet) → août (saut) → septembre (nœud) →
octobre (atelier complet, Parlement) → novembre (décret) → décembre (vote, « À vous ») → avril (P4) → bilan →
révélation, en lecture des maquettes, au clavier seul (ordre de tabulation des maquettes) et en vérifiant que
chaque chiffre a son état. Pas encore de test avec des joueurs : les deux pilotes viendront après la phase B.

| # | Friction | Gravité | Correction proposée |
| --- | --- | --- | --- |
| F1 | Octobre concentre neuf questions et tout l'atelier : risque sur P7b (médiane ≤ 20 min) | Haute | **Appliquée en J1-UX4** (GX-F2) : brouillon du budget en septembre ; « avis » et « comparer » facultatifs ; Parlement d'octobre en lecture, demandes en novembre (§4.6, §4.8) |
| F2 | Trois états proches (publié, provisoire, prévu) sur la même tuile selon le mois | Moyenne | Icône + libellé + glossaire ; bulle T1.2 à la première publication (J1-UX4, GX-F8) ; à vérifier avec les pilotes |
| F3 | Différence entre effet mécanique et prévision mal comprise | Moyenne | Bulles T2.3 et T2.4 en octobre (J1-UX4) ; en juin, les 30 points tombent avant d'être nommés ; infobulle R2 |
| F4 | Prévision automatique après 1 s : relances répétées pour qui saisit lentement | Moyenne (accessibilité) | Réglage « sur demande » (§4.6) |
| F5 | « Hors bande » d'un chiffre publié : quelle prévision de référence ? | Levée par l'ADR 0003-A7, point 2 | Bande rangée par le moteur à la publication (`prevu`, `position`) ; libellés au §4.2 |
| F6 | Barre chargée à 1280 px : la popularité et l'ordre du jour passent sur deux lignes | Basse | Forme compacte (valeur seule, détail au survol ou focus) sous 1366 px |
| F7 | La question P4 du mois 5 tombe dans le mois où le tutoriel apprend « Pourquoi ? » | Basse | Acceptable (le tutoriel apprend l'outil, pas la réponse) ; à signaler dans l'analyse de P4 |
| F8 | Conséquence d'un budget non déposé inconnue | Levée (design §12, §17.6 ; revue institutions 4a à 4d) | Loi spéciale au 1er janvier, aucune hypothèse jugée ; dialogue de confirmation au §3.3, point 4 |
| F9 | Études rendues après le bilan (délai de 12 mois) | Levée par A6b | Délai 6 mois (3 avec C1), étude introduite en août, rappel unique, étude rendue à l'indice 12 montrée au bilan |
| F11 | Une étude lancée en décembre est rendue « à l'ouverture du bilan » : le joueur la découvre au milieu du bilan, sans pause | Basse | Ligne en tête de l'écran 2 du bilan (« 1 étude rendue à l'ouverture du bilan ») et date affichée dès le lancement (« résultat à l'ouverture du bilan de mai ») |
| F10 | Le choix « Continuer » peut se lire comme une pénalité (moins d'information) | Basse | Texte qui donne la raison (« une information qu'aucun gouvernement n'a ») ; même forme des deux boutons |

### 7.1 Frictions de J1-GX1 corrigées par la révision J1-UX4

Parcours testés (révision) : écran titre → famille → cap → juin (carte, ministre, brouillon) → juillet (dépôt,
E1) → août (vote) → septembre (brouillon du budget) → octobre (publication, hypothèse, dépôt) → novembre
(demandes) → avril (pari jugé) → bilan → révélation → rejeu ; en lecture des maquettes révisées, au clavier seul,
en comptant les clics jusqu'au premier choix et jusqu'au premier bandeau complet, et en vérifiant que chaque
chiffre de prévision a sa bande. Toujours aucun test avec des joueurs : premier passage du panel le 22 décembre
(§13.6), sur les maquettes.

| GX | Friction (`frictions.md`) | Correction dans ce parcours | Où | Vérification |
| --- | --- | --- | --- | --- |
| GX-F1 | Rien à décider pendant 10 à 13 min | Lancement en deux écrans ; brouillon de juillet en juin ; bulles au lieu du carnet. Clics comptés sur les maquettes : choix 1 au 2e clic, choix 2 au 4e, choix 3 au 7e (« Nouvelle partie », famille, « Continuer », objectif, « Commencer », « Voir les deux textes », un sens) ; premier bandeau complet sans clic de plus | §4.1, §4.1 bis, §5 ; maquettes 01, 02, 34 | Premier `bandeau_affiche` ≤ 3 min, première `action_validee` ≤ 5 min, en médiane (panel, pilotes) |
| GX-F2 | Octobre écrase | Brouillon du budget en septembre ; octobre garde publication, prévision recalculée, hypothèse et dépôt ; avis et comparaison facultatifs ; demandes en novembre ; T2.2 à T2.5 en bulles, sans liste à cocher | §3.2, §4.6, §4.8 ; `j1-tutoriel.md` | P7b ; aucun abandon en octobre chez les pilotes |
| GX-F5 | Le cap reste flou | Pastille « Cap », panneau du cap avec projection des conseillers à mai 2030 (médiane et bande), 4 chiffres de l'année, prochain rendez-vous, « Ce qui est en jeu » | §4.15 ; maquettes 35, 36 | Panel aux mois 3, 7, 10 : « Que cherchez-vous ? Où en êtes-vous ? Qu'est-ce qui vient ? » |
| GX-F8 | Trop d'états et d'étiquettes | Une mention de prudence par écran (§11.4) ; chaque notion expliquée à sa première rencontre, une bulle à la fois ; en juin, les 30 conseillers tombent comme 30 points avant d'être nommés (bulle T2.4 en octobre) | §4.2, §5 ; maquette 34 | Panel : différence entre prévu et publié (P4a) |
| GX-F9 | Pari d'avril et départ de la ministre arbitraires | Hypothèse épinglée dans « Ce qui est en jeu » avec sa chance selon les conseillers et « jugée en avril » ; rappel dans l'agenda de mars ; en avril, seuil provisoire et seuil final côte à côte, avec le canal qui explique l'écart | §4.15 ; maquette 35 | Q-B5 (P6) ; panel : « la démission était-elle juste ? » |

## 8. Questions et besoins

1. `neutralite` : §11.4 point 4 — je lis « vue par décile ou par région » comme les vues de gagnants et
   perdants ; les questions du tutoriel sur la carte (rejet et popularité par région) en sont-elles exclues ?
   Variante prête si non : les questions T1.4 et T3.1 renvoient au rejet **par segment** (tableau) au lieu de
   la carte (`j1-tutoriel.md`).
2. `game-designer-systemes` et `institutions-fr` : ~~budget non déposé ou censuré~~ (réglé : loi spéciale,
   §3.3) ; date du vote du texte de juillet (le parcours suppose le résultat au début d'août,
   `cinq-premieres-minutes.md`) ; décret de novembre ; seuils des objectifs de lancement.
3. `politologue` : calcul de « l'écart de coût de ralliement moyen » du lancement (sur quels textes de
   référence ?) ; marge des sondages du jeu affichée avec la popularité.
4. `econometre` : prévision de référence d'une valeur publiée ; pas propres des indicateurs ; précision des
   effets mécaniques (erreur de tirage de la population) ; valeur `x` de non-significativité entre régions.
5. `architecte` : noms `ecran.nom`, valeurs d'`action` et d'`origine` (§6.1) à figer avec les commandes
   d'A4a ; désignation par le moteur de l'indicateur de P4 ; demande de révélation.
6. `game-designer-equilibrage` : reprendre les valeurs énumérées du §6.1 dans `playtest/criteres.yaml` ;
   exclure la durée de `question_p4` de la durée active ; décider de `tuto_question` ; confirmer les touches
   de l'observateur pour `aide_observateur` ; `tuto_question` devient `guide_bulle` (§5) ; borne basse de P7c au
   rang de signal (§3.2) ; événement facultatif `brouillon_prepare` (§4.1 bis).
7. `directeur-jeu` : réglage « prévision sur demande » (écart au « part seule » du §6.4.2, désactivé par
   défaut) ; emploi du mot « manqué » au bilan (seulement si le seuil ne peut plus être atteint d'ici la fin).
8. `data-scientist` : sensibilité de l'indicateur d'inégalités au biais du sommet (objectif de lancement,
   bilan).
9. `narrative-designer` : fragments des titres du journal, des phrases de cascade (« canal dominant ») et des
   avis ; relecture des textes des bulles du guide.
10. `dev-interface` (B4) : composant unique de chiffre typé par état (`j1-chiffres.md` §1) ; tests de
    l'étiquette mécanique à la hausse et à la baisse ; bandeau au-dessus de chaque bouton d'action.

### 8.1 Besoins ajoutés par la révision J1-UX4 (relais du manager)

Données du moteur. Règle : l'interface ne calcule rien (ADR 0003-A7) ; chaque ligne ci-dessous est un champ qui
manque aujourd'hui, ou un champ d'A7 dont la tâche n'est pas encore faite.

| # | Qui | Besoin | Écran | Repli tant qu'il manque |
| --- | --- | --- | --- | --- |
| D1 | `architecte`, `dev-moteur` | Ligne de lancement de la famille : sièges du groupe, voix manquantes pour la majorité, nombre minimal de groupes à rallier (POL-003), lue sans soustraction de l'écran | Lancement, écran 1 | Sièges seuls, sans la ligne |
| D2 | `architecte` | `prix` d'un dépôt évalué en juin pour la session de juillet (le prix qui serait payé au prochain créneau, `complet` après la prévision), ou un état « possible à partir de ⟨mois⟩ » sur le `Prix` | Juin, brouillon | Termes séparés (session, texte, rejet prévu), sans total |
| D3 | `architecte` | Où vit un brouillon (sauvegarde de l'hôte ou état du moteur) ; l'hôte garde l'ancien objet `Prevision` pour l'affichage en gris | Juin, juillet, septembre, octobre | Brouillon perdu au rechargement |
| D4 | `dev-moteur` (C1-4) | `textes_prepares` et les quatre lots préparés dès l'écran titre (A7, point 7) | Juin | Prévision lancée au clic sur un sens (2 s) |
| D5 | `architecte`, `dev-moteur` | **Agenda ordonné** dans `VueJoueur` : échéances datées (publications, sessions, décrets, marqueurs, engagements, études, nœuds, hypothèse) triées par le moteur, pour « prochain rendez-vous » et « Ce qui est en jeu » (l'écran ne trie pas) | Barre, tableau de bord | Agenda tiré de `params/jeu/calendrier.yaml` dans son ordre de fichier |
| D6 | `architecte`, `dev-moteur` | Hypothèse de croissance dans `VueJoueur` : niveau, seuil provisoire, chance selon les conseillers, mois de jugement, puis seuil final et valeur publiée en avril ; recommandation de la ministre (sans son trait) | Octobre, « Ce qui est en jeu », avril, bilan | Aucun : l'hypothèse n'existe pas sans ces champs |
| D7 | `dev-moteur` (section 21) | `VueJoueur.objectifs` enrichis et `Prevision.objectifs` (A7, point 3) | Pastille et panneau du cap | Pastille avec le nom et « en cours » seulement |
| D8 | `dev-moteur` (C1-4) | `publications.depuis_lancement` et `pib.croissance_annuelle` (A7, point 1) | 4 chiffres de l'année | Bande masquée |
| D9 | `dev-moteur` (révélation) | `erreurs_de_prevision`, `parametres_determinants` (A7, point 6), **plus** pour chaque paramètre déterminant : les 30 valeurs des conseillers (`membres`), les bornes de leur fourchette (`bas`, `haut`, quantiles de JEU-001) et l'unité ; dans chaque erreur de prévision, la `position` de la publication (repris de `publiees`) | Révélation | Axe sans les 30 points (fourchette et vraie valeur seulement), si `bas` et `haut` existent |
| D10 | `dev-moteur`, `institutions-fr` | Résultat du vote du texte de juillet public au premier écran d'août (fait `texte.issue`, A5), pour l'hémicycle qui ouvre le mois | Août | Résultat lu dans le journal du mois |

Autres agents.

| Qui | Besoin |
| --- | --- |
| `neutralite` | Ordre des familles au lancement (ordre du fichier, ou alphabétique comme le propose J1-GX1) ; relecture des formes de la pastille « Cap » et de la ligne « sans rien changer : environ ⟨n⟩ mondes sur ⟨N⟩ » ; paires de voix (G6) sur l'ensemble du corpus et des unes ; phrase d'exemple de « mêmes chocs » ; décision sur le repli des simplifications (avec `directeur-jeu`) |
| `narrative-designer` | Deux lignes de la ministre en juin (par trait, sans le mot du trait) ; libellés du brouillon (« Préparer pour juillet », « Ne rien préparer », « prix si le texte est déposé en juillet… ») ; dialogue du budget non déposé ; textes des bulles (questions et aides du script, une phrase chacune) ; formes de la pastille et du panneau du cap ; **voix d'événement en une ligne, 100 caractères au plus par voix**, en paires ; résumé d'une ligne de chaque simplification (`evenements.<id>.simplification_courte`) ; ligne repliée « Voix mises en scène, sans effet » ; libellés des marqueurs dans « Ce qui est en jeu » ; phrase d'exemple de « mêmes chocs » (`textes.rejeu.aide.exemple`) ; accueil mobile : `accueil_mobile.deroule` (trois lignes), `.prerequis` réordonné (sauvegarde d'abord), `.envoyer` (« Garder le lien pour plus tard ») et `.envoyer_aide`, avec `marketing` |
| `game-designer-equilibrage` | Valeur de calage « sans rien changer : environ ⟨n⟩ mondes sur ⟨N⟩ » par objectif, dans `params/jeu/` ; borne basse de P7c |
| `directeur-artistique` | Portrait de la ministre (et de sa successeure ou son successeur) ; forme de la bulle du guide et de la pastille « Cap » dans le thème ; pastille d'attribution des voix (une seule teinte pour tous) ; icône de marqueur à échéance (forme, sans couleur d'état) ; chute de la vraie valeur parmi les 30 points (triangle distinct des points, lisible en noir et blanc) |
| `dev-perf` | Mesure du temps jusqu'à la 5e prévision depuis l'écran titre (A7, point 7, condition 4) |

