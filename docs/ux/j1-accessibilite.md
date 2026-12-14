# Accessibilité du J1 : règles communes et listes de contrôle par écran

- Auteur : `ux-designer` (version du prompt 1), tâche J1-A5
- Date : 2026-12-14
- Statut : exigences pour B4 et la phase D (`dev-interface`), vérifiables par `qa`
- Cible : WCAG 2.2 niveau AA, en français ; desktop d'abord (1280 px et plus), utilisable à 200 % de zoom
- Sources internes : `docs/ux/palette.md` (contrastes, motifs), `web/src/theme/jetons.ts`, `j1-parcours.md`,
  `j1-chiffres.md`

## 1. Règles communes (s'appliquent à tous les écrans)

### Clavier

- **C1** Tout ce qui se fait à la souris se fait au clavier : navigation, onglets de l'atelier, curseurs de
  leviers (flèches : un cran ; Page haut ou bas : dix crans ; saisie directe d'une valeur), tri des tableaux,
  cascades, carte (tabulation sur les régions dans l'ordre du tableau de lecture), arbres (vue liste).
- **C2** Ordre de tabulation = ordre de lecture : barre, navigation, résumé, contenu, carnet. Un lien
  d'évitement « Aller au contenu » en tête.
- **C3** Focus toujours visible : anneau de 3 px en `focus` (`#4c276e`, contraste 10,8:1 sur le fond), décalé
  de 2 px ; jamais supprimé.
- **C4** Raccourcis d'une seule touche interdits par défaut (WCAG 2.1.4) ; raccourcis avec modificateur
  documentés dans le glossaire et désactivables : « Mois suivant », « Jusqu'au prochain événement », ouvrir
  « Pourquoi ? » sur l'élément focalisé. Les touches de l'observateur (`aide_observateur`) ne sont actives
  qu'en configuration de test et n'entrent pas en conflit avec les lecteurs d'écran (Insert, Verr. Maj).
- **C5** Dialogues (carte de décret, question P4, questionnaires) : focus sur le titre à l'ouverture, piégé
  dans le dialogue, Échap ferme (la carte de décret reste alors dans l'agenda), focus rendu à l'élément
  d'origine. Panneaux non modaux (« Pourquoi ? », carnet) : Échap ferme, le focus revient.
- **C6** Cibles de pointeur d'au moins 24 × 24 px (WCAG 2.5.8), boutons d'action de 32 px de haut.

### Lecteur d'écran

- **L1** Repères : `banner` (barre), `navigation`, `main`, `complementary` (carnet) ; un `h1` par écran.
- **L2** Tout graphique a un équivalent texte ou tableau : bande (« médiane … ; bande de … à … »), cascade
  (tableau des contributions), carte (tableau de lecture), hémicycle (tableau des voix), arbre (vue liste),
  points de la prévision (« 12 tirages terminés, de … à … »).
- **L3** Nom accessible de chaque chiffre = valeur + unité + état + bande ou étiquette, en toutes lettres :
  « moins 0,2 point de PIB, prévu ; bande de moins 0,4 à 0 ». Le signe moins est lu « moins » (U+2212 avec
  nom accessible explicite).
- **L4** Régions vivantes, polies, **avec parcimonie** : début et fin de l'avance d'un mois ; début et fin
  d'une prévision (pas chaque tirage) ; nouvelle question du carnet ; pause automatique (le focus y est
  porté). Rien d'autre n'est annoncé automatiquement.
- **L5** États (immédiat, en cours, prévu, périmé, publié, provisoire, mécanique) dans le nom accessible, pas
  seulement dans une icône.
- **L6** Boutons inactifs : `aria-disabled` + raison lisible à côté (« Déposer : après une prévision complète
  de ce texte »), jamais un bouton inactif muet.

### Couleur, contraste, motifs

- **K1** Seuls les jetons de `web/src/theme/` (palette.md §4) : texte 16,6:1, texte secondaire 8,0:1, bordure
  5,5:1, accent 10,8:1, attention 7,5:1 ; le gris `desactive` (2,9:1) n'est employé que pour les contrôles
  inactifs, **jamais** pour un texte à lire (une prévision périmée se lit en texte secondaire italique).
- **K2** Aucune information par la seule couleur : hors bande = contour + ◇ + libellé ; signe d'une
  contribution = hachure (\ baisse, / hausse) + signe écrit ; état d'un nœud = trait plein ou tirets + texte ;
  avertissement = icône ⚠ + libellé.
- **K3** Pas de rouge ni de vert, pas de paire rouge/bleu (palette.md §1) ; violet = baisse, ambre = hausse,
  sens fixe et rappelé dans chaque légende.
- **K4** Interrupteur « Motifs » dans Réglages › Accessibilité (palette.md §7), mémorisé ; il s'applique à la
  carte et aux cascades.
- **K5** Remplissage des bandes décoratif ; l'information est portée par les butées en couleur de bordure
  (contraste non-texte ≥ 3:1).

### Mouvement, temps, zoom

- **T1** Aucun clignotement (design.md §3) ; animations (flux, curseur temporel, points de prévision)
  désactivées si `prefers-reduced-motion` ou si le réglage « moins d'animations » est coché.
- **T2** Aucune limite de temps réel : les comptes à rebours sont en mois de jeu ; le temps n'avance que sur
  commande du joueur.
- **T3** Prévision automatique après une seconde sans modification : réglage « Prévision : automatique / sur
  demande » (`j1-parcours.md` §4.6), pour qui saisit lentement ou au lecteur d'écran.
- **T4** Zoom 200 % sans perte d'information ni défilement horizontal du contenu principal ; à 1280 px, la
  barre passe en forme compacte (valeurs seules, détail au focus).

### Langue et texte

- **X1** `lang="fr"` ; termes du glossaire (bande, effet mécanique, rejet prévu, capacité administrative) à
  une touche ou un clic de leur première occurrence.
- **X2** Phrases courtes, vocabulaire descriptif (`j1-chiffres.md` §7) ; chiffres formatés selon
  `j1-chiffres.md` §5.

## 2. Listes de contrôle par écran

Chaque case est vérifiable sur la maquette puis sur l'écran implémenté. Les règles communes s'ajoutent.

### Barre permanente et navigation (toutes les maquettes)

- [ ] Chaque ressource est un bouton qui ouvre son détail ; nom accessible avec valeur et plafond.
- [ ] Capacité : nom accessible « 1 point occupé, 1 en préparation, 8 libres sur 10 », pas seulement les blocs.
- [ ] Popularité lue avec sa marge et « projection du modèle ».
- [ ] « Mois suivant » et « Jusqu'au prochain événement » : boutons distincts, même taille ; pendant
      l'avance, `aria-busy` sur le contenu et annonce de début et de fin.
- [ ] Onglet actif signalé par `aria-current="page"` et par la forme (trait), pas seulement la couleur.

### 01 Lancement

- [ ] Familles en groupe de boutons radio (`radiogroup`), flèches pour se déplacer, espace pour choisir.
- [ ] Chaque carte lit : famille, parti fictif, sièges, coût moyen de ralliement, écart, « hypothèse de
      scénario ».
- [ ] Objectifs en cases à cocher avec mesure et seuil dans le nom accessible.
- [ ] Graine : copiable au clavier, confirmation « graine copiée » annoncée.
- [ ] Message « choisissez une famille et au moins un objectif » associé au bouton inactif.

### 02 et 03 Tableau de bord, pause automatique

- [ ] Résumé en une ligne = premier contenu après la barre ; focus initial sur le résumé, ou sur le titre de
      la pause s'il y en a une.
- [ ] Bandeau de pause en `role="status"`, focalisable, avec ses deux boutons.
- [ ] Chaque tuile : nom accessible complet (L3), repère hors bande en texte, bouton « Pourquoi ? » nommé
      « Pourquoi : croissance du PIB, 3e trimestre 2027 ».
- [ ] Flèches de tendance avec texte (« en hausse »), même couleur dans les deux sens.
- [ ] Agenda en tableau avec en-têtes de ligne ; journal en liste ordonnée.

### 04 Pourquoi ce chiffre ?

- [ ] Panneau non modal, titre `h1`, fil d'Ariane navigable, Échap ferme et rend le focus à la tuile.
- [ ] Cascade disponible en tableau (bouton « Voir en tableau » ou tableau caché accessible).
- [ ] Hachures et signes écrits pour chaque contribution ; total en gras et en texte.
- [ ] Niveau 2 et lien de la fiche atteignables en trois activations au plus depuis le tableau de bord.
- [ ] « Commander une étude sur ce paramètre » nommé avec le paramètre.

### 05 Carte, calque « ce qui a bougé »

- [ ] Image de carte avec nom accessible qui renvoie au tableau de lecture ; régions focalisables dans l'ordre
      du tableau.
- [ ] Infobulle au focus comme au survol, fermée par Échap, persistante au survol (WCAG 1.4.13).
- [ ] Légende numérotée, bornes chiffrées, sens des teintes en texte, précision de comparaison.
- [ ] Interrupteur « Motifs » et « Valeurs sur la carte » au clavier ; contour sombre autour de chaque aplat.
- [ ] Curseur temporel : curseur natif ou `role="slider"` avec valeur texte (« août 2027 »).
- [ ] Calque grisé (§11.4) lisible en texte secondaire, avec sa mention, non activable.

### 21 Juillet, session extraordinaire

- [ ] Deux cartes en liste, même structure de titres ; bandeau de chaque carte lisible au focus.
- [ ] « Ne rien déposer cette session » de même rang visuel et dans l'ordre de tabulation.

### 06 à 11 Atelier de loi

- [ ] Étapes en `tablist` ; flèches entre onglets ; étape vue signalée par ✓ **et** dans le nom (« vue »).
- [ ] Leviers : liste avec sélection au clavier ; leviers grisés (§11.4) lisibles en texte secondaire avec leur
      mention, `aria-disabled`.
- [ ] Curseurs de levier : valeur actuelle et proposée dans le nom ; saisie directe ; refus structuré annoncé
      (`role="alert"` une fois) et associé au champ (`aria-describedby`).
- [ ] Étiquette « effet mécanique, avant comportements » dans le nom accessible de chaque chiffre mécanique,
      à la hausse comme à la baisse.
- [ ] Bandeau de coût en région nommée (« Bandeau de coût, partiel / en cours / complet ») ; chaque terme
      ouvre « Pourquoi ? ».
- [ ] Prévision en cours : barre de progression (`role="progressbar"`, valeur n sur 30), annonce au début et à
      la fin seulement ; aucun chiffre de synthèse lu avant la fin.
- [ ] Prévision périmée : mention dans le nom de chaque chiffre concerné ; texte secondaire, pas `desactive`.
- [ ] « Déposer » : raison de l'inactivité à côté et dans `aria-describedby`.
- [ ] Gagnants et perdants : tableau triable (`aria-sort`), ligne activable par Entrée pour la cascade.
- [ ] Avis : liste, même niveau de titre pour chacun.

### 12 Parlement

- [ ] Hémicycle doublé du tableau des voix (le tableau d'abord dans l'ordre de lecture).
- [ ] Procédure en liste ordonnée, étape courante signalée (`aria-current="step"`).
- [ ] Chaque demande : boutons « Accepter » et « Refuser » nommés avec le groupe et la demande.
- [ ] Risque de censure lu avec sa bande et « prévu ».

### 13 Carte de décret

- [ ] Dialogue (C5), titre et description associés.
- [ ] Options en groupe de même structure ; aucune présélectionnée ; bouton de chaque option nommé avec l'option.
- [ ] Asymétrie de droit éventuelle (D1) écrite dans le dialogue, pas seulement dans une infobulle.

### 14 Arbres et 22 études

- [ ] Vue liste équivalente au graphe ; prérequis manquants en texte.
- [ ] Bandeau du nœud lisible ; « Débloquer » et « Pas maintenant » de même rang.
- [ ] Panneau des études : questions en liste, aucune présélectionnée ; date de résultat dans le nom du bouton
      de lancement.
- [ ] Pause « étude rendue » : focus sur le titre ; résultat (avant, après) lisible en tableau.

### 15 Question P4 (test)

- [ ] Dialogue modal, champ libellé, « Je ne sais pas » au même niveau qu'« Envoyer ».
- [ ] Aucune limite de longueur ni de temps ; correcteur orthographique du navigateur permis.

### 16 « À vous »

- [ ] Trois blocs avec titres `h2` ; note facultative avec libellé ; focus initial sur le titre.
- [ ] « Passer en janvier 2028 » en dernier dans l'ordre de tabulation.

### 17 à 20 Bilan et révélation

- [ ] Fil des écrans du bilan navigable ; retour arrière possible entre les écrans 1 à 3.
- [ ] États des objectifs en texte (« en cours · seuil non atteint »), pas en couleur.
- [ ] « Terminer » et « Continuer » de même forme ; ce que chacun ferme est lu avant le bouton.
- [ ] Ligne de la limite connue (sauvegarder puis recharger) en texte courant, lue avant les boutons sur
      l'écran 3 et dans le premier bloc de la révélation.
- [ ] Écart : tableau avec en-têtes de groupe (économie, répartition, politique) ; bandes lues.
- [ ] Révélation : position de chaque paramètre en mots (« quart haut de la fourchette ») en plus du dessin.

### Carnet du tutoriel

- [ ] `complementary` nommé « Carnet du tutoriel » ; nouvelle question annoncée une fois (région polie).
- [ ] « Où regarder ? » déplace le focus vers l'élément visé et l'annonce ; la mise en évidence est un contour en
      tirets, sans animation.
- [ ] Masquer et rouvrir au clavier ; l'état est mémorisé.

## 3. Vérifications à prévoir

| Vérification | Qui | Quand |
| --- | --- | --- |
| Analyse automatique (axe-core) dans les tests Playwright de chaque écran, zéro violation de niveau A ou AA | `dev-interface`, `qa` | B4, puis à chaque PR |
| Parcours complet du tutoriel au clavier seul | `qa` | Fin de B, fin de D |
| Parcours d'un mois de résultats et de l'atelier avec NVDA (Windows) et Orca (Linux) | `ux-designer` | Avant les pilotes |
| Simulation de daltonisme des captures (mêmes matrices que palette.md §6) | `directeur-artistique` | Avant les pilotes |
| Zoom 200 % et largeur 1280 px | `qa` | B4 |
| Test des contrastes sur les écrans réels (pas seulement les jetons) | `qa` | B4 |

Limite connue : aucune session avec des joueurs aveugles ou daltoniens n'est prévue au J1 ; à demander pour la
bêta (palette.md §8).
