# Parcours du J1 : la première année (mois 1 à 12)

- Auteur : `ux-designer` (version du prompt 1), tâche J1-A5
- Date : 2026-12-14
- Statut : proposition, entrée de B4 (`dev-interface`) et de la phase D (écran de lancement, tutoriel, bilan)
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
┌ Barre : date (mois n sur 12, sorte du mois) │ Capital politique │ Capacité │ Ordre du jour │ Popularité │ Menu │ Mois suivant │ Jusqu'au prochain événement ┐
├ Navigation : Tableau de bord · Carte · Atelier de loi · Parlement · Arbres · Journal · Agenda ┤
│ Contenu de l'écran (résumé en une ligne, puis détail)                         │ Carnet du tutoriel (mois 1 à 7) │
└───────────────────────────────────────────────────────────────────────────────┴─────────────────────────────────┘
```

- **Barre** : toujours visible ; chaque ressource s'ouvre sur son détail (stock, plafond, gains et
  dépenses du mois, « Pourquoi ce chiffre ? »). La capacité est un rang de 10 à 16 blocs étiquetés (mesure
  qui occupe, date de libération), plein = occupé, hachuré = en préparation, vide = libre (design.md §6.2).
- **Menu** (non dessiné dans les maquettes) : Pause, Sauvegarder et quitter, Réglages (pauses automatiques,
  accessibilité, prévision automatique ou sur demande), Glossaire, À propos de cette version (liste des
  éléments en cours de validation, §11.4).
- **Navigation** : sept écrans au J1. « Gagnants et perdants » et « Avis » s'ouvrent depuis l'atelier
  (étape 4) et depuis le Parlement ; « Pourquoi ce chiffre ? » s'ouvre depuis n'importe quel chiffre.
- **Carnet du tutoriel** : panneau à droite, mois 1 à 7 seulement, repliable, jamais modal (§5).

### 2.2 Inventaire des écrans et maquettes

| # | Écran | Maquette | Nom de télémétrie `ecran.nom` |
| --- | --- | --- | --- |
| 1 | Lancement (indice 0) | `01-lancement.html` | `lancement` |
| 2 | Tableau de bord, mois creux | `02-tableau-de-bord.html` | `tableau_de_bord` |
| 3 | Tableau de bord, mois de résultats et pause automatique | `03-mois-de-resultats-pause.html` | `tableau_de_bord` (+ `pause_auto`) |
| 4 | Pourquoi ce chiffre ? (3 niveaux) | `04-pourquoi-ce-chiffre.html` | `pourquoi` |
| 5 | Carte, calque « ce qui a bougé ce mois-ci » | `05-carte-ce-qui-a-bouge.html` | `carte` |
| 6 | Juillet : session extraordinaire et paire de textes | `21-juillet-session-extraordinaire.html` | `atelier.choix_texte` |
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
| 21 | Révélation du monde caché | `20-revelation.html` | `revelation` |
| 22 | Pause « étude rendue » et panneau des études | `22-etude-rendue.html` | `tableau_de_bord` (+ `pause_auto`), `etudes` |

Écrans sans maquette propre, décrits ici : Journal et Agenda (listes simples, `journal`, `agenda`),
écran de pause et questionnaires (`pause`, `questionnaire`), réglages (`reglages`).

Captures : `maquettes/captures/NN-nom.png` (1280 px de large), régénérées par
`node docs/ux/maquettes/rendre-captures.mjs`.

## 3. Le parcours mois par mois

### 3.1 Vue d'ensemble

```
session_debut
  └ Lancement (indice 0) ── famille, objectifs, graine, tutoriel ──▶ Commencer
      │
      ├ M1 juin (creux, guidé) ─────────── tableau de bord · carte · agenda
      ├ M2 juillet (résultats + texte) ── publication sans arrêt · choix d'un texte · atelier 1→5 · session extraordinaire
      ├ M3 août (creux) ───────────────── calque « ce qui a bougé » · études (question, lancement libre) · « Jusqu'au prochain événement »
      ├ M4 septembre (budget, cadrage) ── atelier : base · capacité · arbres : 1er nœud · (rappel d’étude)
      ├ M5 octobre (budget + résultats) ─ pause publication · Pourquoi ? · atelier 2→5 · gagnants et perdants · avis · dépôt · Parlement · [P4]
      ├ M6 novembre (budget) ──────────── demandes des groupes · carte de décret · opinion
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
| 0 | Lancement | — | Lancement | « Commencer en juin 2027 » | 3 à 5 min |
| 1 juin | Tableau de bord (situation de départ) | — | Tableau de bord, détail d'une ressource, carte (calque politique), agenda | « Mois suivant » | 6 à 8 min |
| 2 juillet | Tableau de bord : publication du 2e trimestre **sans pause** (design.md §11.1) | `etape_parlementaire` (ouverture de la session extraordinaire) | Choix du texte, atelier 1 à 5, Parlement (vote selon le calendrier de la session) | « Mois suivant » | 12 à 15 min |
| 3 août | Tableau de bord | — | Carte, calque « ce qui a bougé » ; panneau des études (introduites par une question, design.md §11.2) | « Jusqu'au prochain événement » (atterrit en septembre) | 3 à 5 min |
| 4 septembre | Tableau de bord, agenda « saison budgétaire » | `etape_parlementaire` (cadrage budgétaire) | Atelier, base ; détail de la capacité ; arbres ; rappel d’étude (une fois, si aucune n’est lancée) | « Mois suivant » | 6 à 8 min |
| 5 octobre | **Pause** publication du 3e trimestre | `publication` | Pourquoi ce chiffre ?, atelier 2 à 5, gagnants et perdants, avis, Parlement | [P4] puis « Mois suivant » | 18 à 20 min (P7b : médiane ≤ 20) |
| 6 novembre | Tableau de bord | `etape_parlementaire`, `decret` | Parlement (demandes), carte de décret, carte (opinion) | « Mois suivant » | 6 à 8 min |
| 7 décembre | Tableau de bord | `etape_parlementaire` (vote), `decret` (SMIC), `noeud_pret` (si nœud de septembre) | Parlement (vote ou 49.3), Conseil constitutionnel, décret D1, « À vous » | « Passer en janvier 2028 » puis [Q-A] | 8 à 10 min |
| 8 janvier | **Pause** publication du 4e trimestre 2027 | `publication`, `fin_mise_en_oeuvre` éventuelle | Libre : tableau de bord, Pourquoi ?, atelier (texte ordinaire) | [P4] puis avance | 4 à 8 min |
| 9 février | Tableau de bord, ou pause « étude rendue » (étude lancée en août) | `etude_rendue`, selon événements (décret, nœud prêt, étape du texte) | Libre | avance | 1 à 5 min |
| 10 mars | Tableau de bord | idem | Libre | avance | 1 à 5 min |
| 11 avril | **Pause** publication du 1er trimestre 2028 | `publication` | Libre ; premier écart entre la prévision d'octobre et le publié sous le budget du joueur | [P4] puis avance | 4 à 8 min |
| 12 mai | Tableau de bord | selon événements ; `etude_rendue` si étude lancée en novembre | Libre | « Mois suivant » ouvre le bilan | 1 à 5 min |
| Bilan | Bilan, écran 1 | — | Objectifs, année, suite, écart, [Q-B], révélation, [Q-C] | « Rejouer ce monde », « Nouvelle partie » ou fermeture | 11 à 17 min hors questionnaires |

Total visé : tutoriel 59 à 74 min (P7c : médiane entre 55 et 85), mois 8 à 12 entre 20 et 50 min (P7d),
première année 80 à 130 min (P7e).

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
   confirmation dit ce qui se passe alors (règle de jeu à fixer : voir §8, question 2).
5. **Fin de mois** : résumé en une ligne dans la barre (« capital politique +2 (popularité 44 %) »),
   repris en tête du journal.
6. **Quitter le mois 12** ouvre le bilan d'étape : `mois_quitte`(12) puis `bilan_ouvert`.

## 4. Les écrans

Chaque fiche : but et résumé en une ligne ; contenu ; états et interactions ; chiffres (renvoi à
`j1-chiffres.md` §6) ; télémétrie ; accessibilité (renvoi à `j1-accessibilite.md`).

### 4.1 Lancement (maquette 01)

- **But** : choisir sa famille et ses objectifs en sachant ce que le choix change, et rien d'autre.
- **Résumé** : « Nouvelle partie : vous gouvernez à partir de juin 2027. Choisissez votre famille politique et
  vos objectifs ; aucun arbre de doctrines n'est fermé par ces choix. »
- **Famille** : les sept familles de `content/partis.yaml`, dans l'ordre du fichier, même gabarit, même
  pastille de parti fictif (une seule teinte, palette.md §4). Chaque carte : nom de la famille, nom du parti
  fictif, sièges du groupe de soutien, **coût moyen de ralliement d'un groupe et son écart à la moyenne des
  familles** (design.md §6.1), avec une explication commune et « Pourquoi ce chiffre ? » (modèle du
  politologue, Assemblée de départ identique pour toutes les familles). Formulation neutre : ni « facile »
  ni « difficile ».
- **Objectifs** : liste commune (10-vision), ordre alphabétique, seuils de `params/jeu/` affichés, un ou
  plusieurs. « Être réélu » mentionné comme indisponible au J1 (pas de présidentielle). L'indicateur
  d'inégalités suit la règle §11.4 point 6 si `data-scientist` le juge sensible au biais du sommet.
- **Monde** : campagne, graine affichée, copiable, saisissable.
- **Tutoriel** : case cochée par défaut (version de test : imposée).
- **Version de test** : note sur les éléments en cours de validation, avec lien vers la liste.
- **Validation** : « Commencer en juin 2027 » actif dès qu'une famille et un objectif sont choisis ; un
  message dit ce qui manque sinon.
- **Télémétrie** : `session_debut` (ouverture de l'application en configuration de test), `ecran`
  (`lancement`). Le lancement n'est pas une action de jeu : pas de `bandeau_affiche`.

### 4.2 Tableau de bord (maquettes 02 et 03)

- **But** : lire la situation en moins d'une minute un mois creux (design.md §3).
- **Résumé** : une ligne générée à partir des événements du mois : indicateurs hors bande, échéance du mois,
  prochain événement.
- **« Ce qui a changé »** : au plus trois indicateurs, ceux qui sortent de leur bande en priorité, puis les
  révisions ; les autres tuiles restent dessous, repliables.
- **Tuiles** (6 indicateurs de JEU-001 : croissance, chômage, inflation, solde public, dette, prime de
  risque) : nom, période, valeur, état (publié, provisoire, prévu), bande, sens de variation, repère hors
  bande symétrique, bouton « Pourquoi ? ».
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

### 4.5 Juillet : session extraordinaire et choix d'un texte (maquette 21)

- **But** : premier passage par l'atelier, sur un texte court, avec un choix d'orientation libre.
- **Contenu** : deux cartes de même gabarit, **emplacements réservés** (paire non choisie, design.md §11.5 ;
  `game-designer-systemes` et `neutralite`). Chaque carte a son bandeau complet dès l'affichage (les deux
  textes sont prévus pendant l'avance du mois, comme une carte de décret) : session extraordinaire (5),
  coût de base du texte (4), rejet prévu, capacité, place, solde à 1 an avec bande.
- **Ordre des deux cartes** : fixé une fois pour toutes par `neutralite` (par exemple ordre alphabétique de
  l'intitulé).
- **« Ne rien déposer cette session »** : choix de même rang.
- **Télémétrie** : `ecran` (`atelier.choix_texte`), `bandeau_affiche` par texte ouvert, `action_validee`
  (`session_extraordinaire`, puis `deposer_texte`).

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
- **Demandes des groupes** : chaque demande est une modification de levier, avec son effet prévu (solde,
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
- Dernière question : « Que voulez-vous avoir changé d'ici mai ? » ; note facultative, gardée dans le carnet,
  jamais lue par le jeu.
- « Passer en janvier 2028 » = `mois_quitte`(7) ; version de test : Q-A (`questionnaire_debut`,
  `questionnaire_fin`, nom `Q-A`), puis `mois_affiche`(8). Le carnet disparaît ; plus aucune question ni mise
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

### 4.14 Bilan d'étape et révélation (maquettes 17 à 20)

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
6. **Révélation** (après « Terminer » seulement) : école du monde, paramètres qui ont le plus pesé placés dans
   la fourchette des conseillers (dessin et mots), prévisions qui se sont trompées et canal qui l'explique,
   graine, la **même ligne de limite connue** qu'à l'écran 3, Q-C (version de test), « Rejouer ce monde » et
   « Nouvelle partie ». La partie est close.

**Télémétrie** : `bilan_ouvert` (à l'ouverture de l'écran 1), `ecran` à chaque écran, `questionnaire_debut`
et `questionnaire_fin` (Q-B, Q-C), `revelation_ouverte`, `rejouer` (`ce_monde` ou `autre_monde`),
`session_fin`.

## 5. Le carnet du tutoriel (forme)

Le script est dans `j1-tutoriel.md`. Forme commune :

- Panneau à droite, titre « Carnet · Budget 2028 », une **question** en gros, une ligne d'aide facultative,
  la liste des questions du mois (faites ✓, en cours, à venir).
- Boutons : « Où regarder ? » (met en évidence, sur demande seulement, l'élément visé par un contour en
  tirets ; jamais d'animation), « Passer cette question », « Masquer le carnet » (et le rouvrir depuis la
  barre).
- Le carnet n'empêche **aucune** action et n'ajoute aucune règle ; il ne coche une question que sur un
  événement observé (écran ouvert, action validée…) ou sur « Passer ».
- Région `aria-live="polite"` : la nouvelle question est annoncée une fois, au changement.
- Textes : chaînes externalisées. Proposition : `content/tutoriel/budget-2028.yaml` (schéma à créer par
  `architecte`), relu par `narrative-designer` et `neutralite`.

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
| `pause_auto` | Affichage d'une pause automatique | Bandeau de pause, carte de décret | `t`, `indice`, `motif` ∈ {`publication`, `decret`, `etape_parlementaire`, `crise`, `fin_mise_en_oeuvre`, `noeud_pret`, `etude_rendue`} |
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
`debloquer_noeud`, `lancer_etude`. Le retrait d'une mesure est un `deposer_texte` (un retrait est une mesure).

Exigence de conception tirée de P5 et P9 : **toute action qui coûte s'exécute depuis un bouton placé sous son
bandeau complet**, et une action impossible garde son bandeau visible avec ce qui manque (sinon elle ne serait
jamais « tentée »).

### 6.2 Critères et grandeurs dérivées

| Critère ou grandeur (§13) | Événements qui la portent | Point d'accroche dans le parcours |
| --- | --- | --- |
| Durée active | Tous, plafonnés à 180 s ; hors `pause_*` et `questionnaire_*` | Global |
| Durée d'un mois, mois sautés | `mois_affiche`, `mois_quitte` | Barre (§3.3) |
| P1, P2, P6, P11, P12 | `questionnaire_*` (Q-B, Q-C) ; `rejouer` | Bilan (§4.14) |
| P3 autonomie, blocages | `bilan_ouvert` ; `aide_observateur` (`aide` compte, `incident_technique` à part) ; `ecran` + `action_validee` (300 s sur un même écran) ; feuille d'observation | Raccourci de l'observateur ; carnet absent après le mois 7 |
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
| F1 | Octobre concentre neuf questions et tout l'atelier : risque sur P7b (médiane ≤ 20 min) | Haute | Questions « avis » et « comparer » facultatives ; Parlement d'octobre réduit à la lecture du décompte, les demandes en novembre |
| F2 | Trois états proches (publié, provisoire, prévu) sur la même tuile selon le mois | Moyenne | Icône + libellé + glossaire ; question T1.2 du tutoriel ; à vérifier avec les pilotes |
| F3 | Différence entre effet mécanique et prévision mal comprise | Moyenne | Questions T2.3 et T2.4 en juillet, reprises en octobre ; infobulle R2 |
| F4 | Prévision automatique après 1 s : relances répétées pour qui saisit lentement | Moyenne (accessibilité) | Réglage « sur demande » (§4.6) |
| F5 | « Hors bande » d'un chiffre publié : quelle prévision de référence ? | Moyenne | Règle proposée dans `j1-chiffres.md` §4.4, à confirmer dans JEU-001 |
| F6 | Barre chargée à 1280 px : la popularité et l'ordre du jour passent sur deux lignes | Basse | Forme compacte (valeur seule, détail au survol ou focus) sous 1366 px |
| F7 | La question P4 du mois 5 tombe dans le mois où le tutoriel apprend « Pourquoi ? » | Basse | Acceptable (le tutoriel apprend l'outil, pas la réponse) ; à signaler dans l'analyse de P4 |
| F8 | Conséquence d'un budget non déposé inconnue | Haute | Règle de jeu à fixer (§8, question 2) avant le dialogue de confirmation |
| F9 | Études rendues après le bilan (délai de 12 mois) | Levée par A6b | Délai 6 mois (3 avec C1), étude introduite en août, rappel unique, étude rendue à l'indice 12 montrée au bilan |
| F11 | Une étude lancée en décembre est rendue « à l'ouverture du bilan » : le joueur la découvre au milieu du bilan, sans pause | Basse | Ligne en tête de l'écran 2 du bilan (« 1 étude rendue à l'ouverture du bilan ») et date affichée dès le lancement (« résultat à l'ouverture du bilan de mai ») |
| F10 | Le choix « Continuer » peut se lire comme une pénalité (moins d'information) | Basse | Texte qui donne la raison (« une information qu'aucun gouvernement n'a ») ; même forme des deux boutons |

## 8. Questions et besoins

1. `neutralite` : §11.4 point 4 — je lis « vue par décile ou par région » comme les vues de gagnants et
   perdants ; les questions du tutoriel sur la carte (rejet et popularité par région) en sont-elles exclues ?
   Variante prête si non : les questions T1.4 et T3.1 renvoient au rejet **par segment** (tableau) au lieu de
   la carte (`j1-tutoriel.md`).
2. `game-designer-systemes` et `institutions-fr` : que se passe-t-il si le texte budgétaire n'est pas déposé
   en octobre, ou s'il tombe par une censure en décembre (budget 2028 = base tendancielle ?) ; date du vote du
   texte de juillet (dans le mois ou à la rentrée) ; décret de novembre ; seuils des objectifs de lancement.
3. `politologue` : calcul de « l'écart de coût de ralliement moyen » du lancement (sur quels textes de
   référence ?) ; marge des sondages du jeu affichée avec la popularité.
4. `econometre` : prévision de référence d'une valeur publiée ; pas propres des indicateurs ; précision des
   effets mécaniques (erreur de tirage de la population) ; valeur `x` de non-significativité entre régions.
5. `architecte` : noms `ecran.nom`, valeurs d'`action` et d'`origine` (§6.1) à figer avec les commandes
   d'A4a ; désignation par le moteur de l'indicateur de P4 ; demande de révélation.
6. `game-designer-equilibrage` : reprendre les valeurs énumérées du §6.1 dans `playtest/criteres.yaml` ;
   exclure la durée de `question_p4` de la durée active ; décider de `tuto_question` ; confirmer les touches
   de l'observateur pour `aide_observateur`.
7. `directeur-jeu` : réglage « prévision sur demande » (écart au « part seule » du §6.4.2, désactivé par
   défaut) ; emploi du mot « manqué » au bilan (seulement si le seuil ne peut plus être atteint d'ici la fin).
8. `data-scientist` : sensibilité de l'indicateur d'inégalités au biais du sommet (objectif de lancement,
   bilan).
9. `narrative-designer` : fragments des titres du journal, des phrases de cascade (« canal dominant ») et des
   avis ; relecture des textes du carnet.
10. `dev-interface` (B4) : composant unique de chiffre typé par état (`j1-chiffres.md` §1) ; tests de
    l'étiquette mécanique à la hausse et à la baisse ; bandeau au-dessus de chaque bouton d'action.
