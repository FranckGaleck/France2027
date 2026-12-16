# Moments spectaculaires (A4) : hémicycle, carte qui s'allume, « une » de journal

- Auteur : `ux-designer` (version du prompt 1), tâche J1-UX3
- Date : 2026-12-15
- Statut : **proposition**, pour `dev-ux` (réalisation), `game-designer-experience` (rythme, en parallèle dans
  `docs/experience/`), `dev-interface` (données de `VueJoueur`), `dev-moteur` (données à ajouter), `directeur-jeu`
  (validation). Synchronisation avec `game-designer-experience` à l'intégration, par le manager.
- Cadre : `j1-diffusion-perimetre.md` §1 (règles communes) et §3 (A4), qui renvoie ici pour le détail ;
  `j1-carte-de-fin.md` §5 (faits, priorités, libellés) et §7.1 (zones sûres) ; `palette.md` ; `j1-chiffres.md` ;
  `j1-accessibilite.md` (T1, T2) ; `j1-mobile.md` §3 ; ADR 0003-A5, point 8 (`VueJoueur.faits`) ; ROADMAP,
  « Diffusion 4 ».
- Maquettes : `maquettes/31-moment-hemicycle.html`, `32-moment-carte.html`, `33-moment-une.html`. Images clés :
  `maquettes/captures/31-*.svg`, `32-*.svg`, `33-*.svg`, produites par `maquettes/moments.mjs`, qui contrôle aussi
  la règle R-C9 sur chaque image à l'échelle 1 (`node docs/ux/maquettes/moments.mjs` : « 0 défaut »).

Ce document ne contient aucune valeur économique. Les chiffres des maquettes sont des exemples d'affichage fictifs ;
les phrases citées sont des formes à écrire par `narrative-designer`.

---

## 1. Ce que les moments doivent produire

Trois instants de 3 secondes où le joueur **sent** le résultat de ses décisions, et qui donnent la matière des
vidéos courtes : une capture d'écran de 3 secondes doit suffire à faire un clip publiable, sans montage.

| Moment | Déclencheur (fait du moteur) | Sensation | Avant le gel |
| --- | --- | --- | --- |
| Hémicycle animé | Vote d'un texte, vote d'une motion de censure | « Ça passe » ou « ça casse », groupe par groupe | oui, si l'écran Parlement et le scrutin par groupe sont prêts fin janvier (§3.7) |
| Carte qui s'allume | Publication d'un trimestre | « Le pays a bougé, et pas partout pareil » | non : J1b, avec `dev-carte` |
| « Une » de journal | Fait marquant de priorité ≥ 70 | « Tout le monde en parle, et chacun à sa façon » | oui |

## 2. Règles communes

| # | Règle | Conséquence |
| --- | --- | --- |
| M1 | **Le moteur décide, l'interface montre** | Déclencheur = un fait publié (`VueJoueur.faits`) ou une publication. Toutes les valeurs (sièges, voix, majorité requise, issue, valeurs régionales, bandes) viennent de `VueJoueur`. L'interface ne calcule que la mise en page : positions des sièges, longueurs de barre, classe de couleur par les fonctions du thème (`classeDivergente`). Aucun résultat, aucun écart, aucun total n'est recalculé |
| M2 | **3 secondes, capturables** | Chaque moment se joue dans une **scène** de format fixe : 16:9 (1 920 × 1 080 unités) sur ordinateur et en paysage, 9:16 (1 080 × 1 920) en portrait. La scène est autonome : nom du jeu, date du jeu, mention de fiction (M7). Filmer la scène donne un clip de 3 s prêt à publier, en 16:9 ou en vertical, sans recadrage |
| M3 | **Toujours passable, jamais imposé** | Un clic ou un toucher n'importe où, Entrée ou Échap terminent l'animation et affichent l'arrivée ; une seconde action ferme. Bouton « Passer » visible dès le départ. Jamais pendant une saisie : un moment attend la fin de l'avance du mois. Aucune fermeture automatique (T2) : la scène reste jusqu'à « Continuer » |
| M4 | **Moins d'animations** | Avec `prefers-reduced-motion: reduce` ou le réglage « moins d'animations », l'état d'arrivée s'affiche d'emblée, sans fondu, rotation ni mise à l'échelle. Aucune information n'est retardée par une animation |
| M5 | **Aucun clignotement, aucun son** | Chaque élément change une fois (un siège, une région) ; aucune variation de luminance répétée (T1). Pas de son au J1 |
| M6 | **Neutralité** | Aucune couleur de parti ; le groupe du joueur n'est pas marqué dans la scène, qui circule hors du jeu (même logique que R-C2 de la carte de fin) ; même style pour « adopté » et « rejeté », pour une hausse et une baisse. L'ordre d'animation (sièges, régions) suit une donnée fixe (ordre de l'hémicycle, géographie), jamais le résultat |
| M7 | **Fiction lisible hors contexte** | Mention dans la scène : « Jeu de simulation · partis fictifs · monde tiré au hasard » (hémicycle, carte), « Journal fictif · ⟨Nom du jeu⟩, jeu de simulation » (une). Clé `moment.mention.<type>`, texte exact à fixer avec `neutralite` |
| M8 | **Jamais un chiffre de prévision sans sa bande** | Les moments montrent des faits et des valeurs publiées. Une valeur de calque qui est une projection du modèle ou une estimation provisoire porte sa bande, dans la scène (§4). Aucun chiffre prévu dans une « une » |
| M9 | **Aucun chevauchement (R-C9)** | Les blocs de chaque scène (`data-bloc`) ont des boîtes deux à deux disjointes, dans la zone permise, avec les contenus les plus longs permis (§3.5, §4.5, §5.5). Mise en page en flux, le pied suit le contenu |
| M10 | **Revoir** | Chaque moment se revoit depuis le Journal, au mois du fait (« Revoir »). Même fait, même scène : tout est une fonction pure de `VueJoueur` et des fragments |
| M11 | **Rythme** | Au plus **deux moments par avance du mois**, dans l'ordre hémicycle, « une », carte ; les autres restent à revoir dans le Journal. Le bouton « Passer » d'un premier moment propose « Passer les deux ». Fréquences et réglage : à fixer avec `game-designer-experience` (§8) |

### 2.1 Zones de la scène

| Format | Zone des blocs | En-tête |
| --- | --- | --- |
| 16:9 | x de 72 à 1 848, y de 96 à 1 040 (« une » : y dès 54, elle n'a pas d'en-tête) | Bandeau `accent` de 96 de haut : nom du jeu à gauche, date du jeu à droite |
| 9:16 | Zones sûres de `j1-carte-de-fin.md` §7.1 : x de 72 à 940, y de 250 à 1 500 | Bandeau de 250 de haut, texte en bas du bandeau ; rien d'essentiel |

Texte minimal dans la scène : 26 unités (la mention) ; tout le reste au moins 28, les titres de 46 à 88.

### 2.2 La scène dans le jeu

- **Ordinateur** : voile sur l'écran du jeu (texte à 55 % d'opacité), scène au plus grand 16:9 qui tient dans la
  fenêtre moins 24 px de marge et 64 px pour les commandes, sans dépasser 1 280 × 720 ; en dessous : « Continuer »
  (focus), « Revoir », et une ligne de **résumé** en texte réel (« Texte budgétaire 2028 : adopté, 287 pour,
  268 contre, 19 abstentions ; majorité requise 278 »). Ce résumé est la description accessible du dialogue et
  reste lisible au zoom de 200 %, quand la scène rapetisse.
- **Téléphone, portrait** : scène 9:16 à la largeur de l'écran ; barre de 52 px en haut (« Passer ») et de 114 px
  en bas (« Continuer », aide), dans `env(safe-area-inset-*)`, cibles de 44 px. Une capture vidéo de l'écran du
  téléphone donne le clip vertical. **Paysage** : scène 16:9 à la largeur.
- **Accessibilité** : `role="dialog"`, `aria-modal="true"`, nommé par le titre de la scène, décrit par le résumé ;
  la scène est `aria-hidden` ; le résumé est annoncé une fois ; focus rendu à l'élément d'origine à la fermeture.

## 3. Hémicycle animé (maquette 31)

### 3.1 Déclencheur

- Fait `texte.issue` avec `issue` égal à `adopte` ou `rejete` (vote en séance), et fait `censure.vote`.
- **Pas d'hémicycle** pour `adopte_sans_vote` (49.3) ni `loi_speciale` : il n'y a pas de vote ; c'est la « une »
  qui prend le relais (`budget_49_3`, `loi_speciale`, priorités 70 et 90).
- Une motion de censure adoptée enchaîne l'hémicycle puis la « une » (`censure_adoptee`, 95) : les deux moments de
  l'avance (M11).

### 3.2 Départ et arrivée

| | Départ (0 s) | Arrivée (3 s) |
| --- | --- | --- |
| Sièges | 577 sièges vides, gris clair `bordureLegere` | Chaque siège dans sa forme : ● pour (`accent`), ○ contre (anneau `texte`), ⊙ abstention, gris clair : ne prend pas part ou vacant. Motion de censure : ● pour la motion, gris clair pour les autres (seuls les votes pour sont comptés) |
| Groupes | Sigles autour de l'arc (4 caractères au plus) | Idem |
| Décompte | absent | Pour, contre, abstention (texte) ou « Pour la motion » (censure), en chiffres ; barre pour / exprimés (texte) ou pour / sièges (censure), repère fixe de la majorité requise ; ligne « Majorité requise : ⟨n⟩ (moitié des exprimés, plus un / majorité des membres) » ; exprimés et non-participants |
| Issue | absente | Cadre : « Texte adopté » ou « Texte rejeté », « Motion adoptée : gouvernement renversé » ou « Motion rejetée », et l'écart (« 19 voix d'écart », « il a manqué 12 voix ») |

**Placement des sièges** (fonction pure, sans hasard ; implémentation de référence : `places()` de
`maquettes/moments.mjs`) : 12 rangées concentriques en 16:9 (11 en vertical), places par rangée proportionnelles au
rayon, tri de toutes les places par angle, de gauche à droite vu du perchoir ; attribution aux groupes dans
**l'ordre de l'hémicycle** (donnée de contenu, §3.6) ; dans un groupe, de gauche à droite : pour, abstention,
contre, ne prend pas part. Chaque groupe forme un secteur ; sa répartition se lit dans le secteur.

### 3.3 Étapes et durées (3,0 s)

| Temps | Étape |
| --- | --- |
| 0 → 0,25 s | Voile (0 → 55 %), fondu de la scène ; titre du scrutin, date, sièges vides, légende des formes |
| 0,25 → 2,10 s | Le groupe *g* (rang dans l'ordre de l'hémicycle, à partir de 0) commence à 0,25 + 0,25 *g* s ; ses sièges se posent en 0,35 s, de gauche à droite, chacun directement dans sa forme finale. Pour 7 groupes non vides, le dernier finit à 2,10 s |
| 2,10 → 2,40 s | Décompte en valeurs finales d'un coup (**aucun compteur qui défile**, aucun suspense faux) ; barre de 0 à sa longueur ; repère de majorité fixe |
| 2,40 → 2,65 s | Issue : opacité 0 → 1, échelle 1,06 → 1 |
| 2,65 → 3,0 s | Tenue. La scène reste jusqu'à « Continuer » |

Un groupe vide (0 siège) est sauté et ne prend pas de créneau. Avec plus de 7 groupes, le pas se réduit pour que la
pose finisse à 2,10 s.

### 3.4 Moins d'animations

État d'arrivée complet d'emblée ; résumé annoncé. Rien d'autre ne change.

### 3.5 Mobile et contenus les plus longs

- Vertical : titre (2 lignes à 46), hémicycle de rayon 330 (sigles à 362), légende sur 2 lignes, décompte en 3
  colonnes (chiffres à 64), barre, issue (2 lignes à 56), mention à 1 466. Bas du dernier bloc : 1 497 sur 1 500.
- À la taille d'un téléphone, un siège mesure environ 6 px : les formes restent distinctes, mais le texte porte
  l'information (décompte, majorité, issue).
- Bornes contrôlées : titre du scrutin 48 caractères, sigle 4, écart 30 ; issue : liste fermée de textes (le plus long,
  « Motion adoptée : gouvernement renversé », fait 38 caractères ; borne 40). Image de contrôle :
  `31-hemicycle-916-limites.svg` et `31-hemicycle-169-limites.svg`.

### 3.6 Données consommées

| Donnée | Champ | État | À confirmer par |
| --- | --- | --- | --- |
| Déclencheur, issue, écart | `VueJoueur.faits[]` de type `texte.issue` (`nature`, `issue`, `ecart_voix`) ou `censure.vote` (`issue`, `ecart_voix`), `mois`, `objet` | `texte.issue` : livré pour ce que la procédure date déjà (EV-M1) ; `censure.vote` : avec la tâche de la censure | `dev-interface` |
| Titre du scrutin | `nature` du fait → clé `moment.hemicycle.titre.<nature>` ; `censure.vote` → `moment.hemicycle.titre.censure` | contenu à écrire | `narrative-designer` |
| Composition | **À ajouter** : `VueJoueur.parlement.composition : [{groupe, sieges}]`, groupes = familles de `content/partis.yaml` + `divers`, vacants compris, somme 577 (sortie `sieges_par_groupe` de POL-003) | absent | `dev-moteur`, `architecte` |
| Scrutin par groupe | **À ajouter** : `VueJoueur.parlement.scrutins : [{objet, mois, base: "exprimes" \| "membres", majorite_requise, totaux: {pour, contre, abstention, ne_prend_pas_part}, par_groupe: [{groupe, pour, contre, abstention, ne_prend_pas_part}]}]`, clé `objet` = `objet` du fait. Le scrutin **réalisé**, pas la prévision | absent ; POL-003 annonce la répartition des voix par sorte de vote en phase C | `dev-moteur`, `architecte`, `institutions-fr` |
| Ordre de l'hémicycle, sigles | **À ajouter** au contenu : `rang_hemicycle` et `sigle` (4 caractères au plus) par parti dans `content/partis.yaml`, plus une entrée pour `divers` | absent | `narrative-designer`, `neutralite` (§8) |
| Date | `mois` du fait → mois du jeu (« Décembre 2027 ») | existe | — |

Invariants que le moteur garantit (et que les tests de `dev-ux` vérifient sans les recalculer) : pour chaque groupe,
pour + contre + abstention + ne prend pas part = sièges ; les totaux sont les sommes ; `issue` et `ecart_voix` du fait
sont ceux du scrutin.

### 3.7 Version dégradée

Si, au gel, le moteur ne publie que les totaux (pas de scrutin par groupe), l'hémicycle **ne répartit pas** les
votes sur les sièges : une répartition inventée laisserait croire qu'un camp a voté d'une façon. Le moment devient
« décompte » : titre, barre, majorité requise, issue, même chronologie à partir de 2,10 s. Le reste du document
s'applique.

## 4. Carte qui s'allume (maquette 32)

### 4.1 Déclencheur

Mois de résultats (`mois_de_resultats`) où le moteur publie le trimestre du calque retenu. Le calque est le premier
disponible d'une **liste fixe** en données (`moment.carte.calques`), jamais choisi d'après les valeurs : par
exemple chômage par région, puis popularité de l'exécutif par région (projection). Liste à fixer par
`game-designer-experience` et `directeur-jeu` (§8). La fin d'une mobilisation (calque mobilisation) attend le J3.

### 4.2 Départ et arrivée

| | Départ (0 s) | Arrivée (3 s) |
| --- | --- | --- |
| Régions | Toutes dans la classe centrale de l'échelle divergente (gris `#eeeeee`), contour `bordure` | Chaque région dans la classe de sa **variation** depuis la publication précédente, échelle divergente de `palette.md` §3, domaine fixe ±*m* du calque |
| Texte | Titre du calque, état et dates (« ● publié au 3e trim. 2027 · variation depuis le 2e trim. 2027 », ou « projection du modèle, pas un sondage »), légende complète | Idem, plus les repères 1 à 3 sur la carte et la liste « Plus fortes variations » (valeur écrite, et sa bande si projection), plus la valeur nationale avec sa date |

- **Plus fortes variations** : rangées en valeur absolue, dans un sens ou dans l'autre ; à égalité, ordre des
  territoires du moteur. Trois au plus ; deux repères qui se recouvriraient : on garde le premier sur la carte,
  l'autre reste dans la liste.
- **Légende**, toujours présente : 7 classes, bornes chiffrées, « Violet : baisse · ambre : hausse · même sens pour
  tous les calques », précision de comparaison (« Un écart de moins de ⟨x⟩ entre deux régions n'est pas
  significatif ») et, pour une projection, ce qu'est la bande.

### 4.3 Étapes et durées (3,0 s)

| Temps | Étape |
| --- | --- |
| 0 → 0,25 s | Voile, fondu de la scène ; carte grise, titre, état, légende |
| 0,25 → 2,05 s | La région *r* commence à 0,25 + 1,5 × (*y*ᵣ − *y*min) / (*y*max − *y*min) s, où *y*ᵣ est l'ordonnée de son point d'étiquette : balayage du **nord au sud**, sens de la lecture. Fondu de 0,3 s du gris vers sa classe. Une région qui change de classe a **une** impulsion de contour de 0,4 s (2 → 6 → 2 px, encre `texte`) |
| 2,05 → 3,0 s | Repères, liste, valeur nationale ; tenue |

Le balayage suit la géographie, jamais l'ampleur ni le sens : il ne suggère ni propagation ni cause.

### 4.4 Moins d'animations

État d'arrivée d'emblée, sans impulsion de contour. Interrupteur « Motifs » respecté (trames de `palette.md` §7).

### 4.5 Mobile et contenus les plus longs

- Vertical : titre (2 lignes à 50), état, carte de 868 × 440, **liste au-dessus de la légende** (dans un clip, on lit
  d'abord les valeurs), mention à 1 466.
- C'est la seule carte dessinée sur téléphone (ailleurs, carte en liste, `j1-mobile.md` §4.5) : une image animée,
  sans interaction.
- Sur la carte, une abréviation de 3 lettres au plus par région (donnée de `dev-carte`) ; le nom complet, 28
  caractères au plus, dans la liste.
- Bornes contrôlées : titre de calque 48 caractères, état 66, ligne de liste avec bande 50 (nom de région 28),
  précision 90. Images :
  `32-carte-169-limites.svg`, `32-carte-916-limites.svg`.

### 4.6 Données consommées

| Donnée | Champ | État | À confirmer par |
| --- | --- | --- | --- |
| Déclencheur | `VueJoueur.mois_de_resultats`, nouvelle entrée de `publications.publiees` pour la variable du calque | existe pour les variables nationales | `dev-interface` |
| Valeurs régionales | **À ajouter** : par publication et par territoire, `{territoire, valeur, variation, bas, haut, nature}` (`nature` : `publie`, `projection`, `provisoire` ; `bas` et `haut` obligatoires hors `publie`). Aujourd'hui, `agregatsTerritoires()` ne porte que le revenu après IR médian | absent | `dev-moteur`, `architecte` |
| Domaine ±*m*, précision de comparaison, titre | Fiche du calque dans `params/jeu/` (`hypothese_de_jeu` ou source), comme pour la carte « ce qui a bougé » (B5) | à créer avec B5 | `dev-carte`, `game-designer-equilibrage` |
| Géométrie | Contours, point d'étiquette et abréviation par région, ordre des territoires | contours et ordre : existent (`territoires.json`) ; point d'étiquette et abréviation : à ajouter | `dev-carte` |
| Valeur nationale | `publications.publiees` (valeur, trimestre, mois de publication) | existe | — |

## 5. « Une » de journal (maquette 33)

### 5.1 Déclencheur

- Faits de priorité ≥ 70 de `j1-carte-de-fin.md` §5.1 : `defaite_k1`, `censure_adoptee`, `loi_speciale`,
  `ministre_demission`, `crise_k1`, `mobilisation`, `budget_non_depose`, `mise_en_cause`, `budget_49_3`, avec la
  même absorption (§5.2, point 2 : `censure_adoptee` absorbe `loi_speciale`, `defaite_k1` absorbe `crise_k1`).
- **Une « une » par mois au plus** : le fait de plus haute priorité du mois, puis l'ordre de la table. Les autres se
  retrouvent dans les brèves des « unes » suivantes et dans le Journal.
- `defaite_k1` : la « une » précède l'écran de fin.

### 5.2 Départ et arrivée

| | Départ | Arrivée (3 s) |
| --- | --- | --- |
| Jeu | Écran du jeu | Voile à 55 % |
| Page | absente | Page posée : bandeau du journal (nom, devise), date du jeu et « Édition fictive », **titre**, **chapô**, encart « Le fait » (libellé de la carte de fin, mois compris), brèves « Plus tôt dans l'année » (2 au plus), mention M7 |

### 5.3 Étapes et durées (3,0 s)

| Temps | Étape |
| --- | --- |
| 0 → 0,2 s | Voile 0 → 55 % |
| 0,2 → 1,0 s | La page arrive **en vrille** (le cliché du journal qui tourne, ici assumé) : rotation de −540° à 0°, échelle 0,15 → 1,03, sortie cubique. Contraste du papier constant : aucun éclair |
| 1,0 → 3,0 s | Retour lent de 1,03 à 1. Le texte est entier et immobile dès 1,0 s : deux secondes pour lire le titre |

### 5.4 Moins d'animations

Page posée d'emblée, échelle 1, sans rotation. C'est aussi l'état des captures fixes.

### 5.5 Mise en page et contenus les plus longs

| Bloc | 16:9 | 9:16 | Borne (caractères) |
| --- | --- | --- | --- |
| Nom du journal | 84, serif gras, centré | 52 | 24 |
| Devise | 28, italique | 28 | 48 |
| Titre | 88, 3 lignes au plus | 76, 4 lignes au plus ; second palier 64 | 60 ; variante courte 40 |
| Chapô | 34, colonne gauche (52 %), 6 lignes au plus | 38, 6 lignes au plus | 160 |
| Le fait | 32 gras, colonne droite, 2 lignes au plus | 32, 2 lignes au plus | « ⟨mois⟩ · ⟨libellé⟩ », libellé de la carte de 45 |
| Brèves | 26, 2 au plus | 26 | « ⟨mois⟩ · ⟨libellé⟩ », libellé long s'il tient sur une ligne, sinon court |

Ordre de repli quand le contenu ne tient pas : libellé court des brèves, une brève, aucune brève, titre au second
palier, variante courte du titre. Jamais de points de suspension dans le titre ni le chapô. Images de contrôle :
`33-une-169-limites.svg`, `33-une-916-limites.svg`.

### 5.6 Journaux parodiques

Décision de l'humain du 2026-12-15 (`docs/equipe.md`, « Personnages partisans ») : les journaux peuvent être
partisans, avec un **équilibre global**.

1. **Liste fermée** de journaux fictifs dans le contenu (proposition : `content/presse/journaux.yaml`, de 4 à 6
   journaux) : identifiant, nom (24 caractères), devise (48), bord (pour l'audit d'équilibre seulement, jamais
   affiché). Noms relus par `neutralite` : aucune ressemblance avec un titre réel.
2. **Ton libre, fait vrai.** Un titre peut être de mauvaise foi, ironique, outré ; il ne prête au gouvernement
   **aucune mesure, aucun sens de mesure ni aucun chiffre** qu'il n'a pas, et ne nomme aucune personne réelle ni
   aucun parti réel. Les trous viennent du fait (personnage, mois, écart de voix, durée).
3. **Le titre ne dépend pas de la famille du joueur** (proposition pour le J1) : chaque journal a ses obsessions et
   réagit au fait, pas au camp du gouvernement. Une version « journal proche / éloigné du gouvernement » doublerait
   les fragments et ferait lire la famille du joueur dans un clip : question à `directeur-jeu` et `neutralite`
   (§9, Q3).
4. **Choix du journal, sans hasard** : journal d'indice `(graine numérique + n) mod N`, où *n* est le rang de cette
   « une » parmi les faits retenus de la partie (fonction pure de `VueJoueur.faits`) et N le nombre de journaux. Les
   journaux sont rangés en **alternance de bords** : deux « unes » consécutives viennent de journaux de bords
   différents, et sur l'ensemble des parties chaque journal paraît aussi souvent.
5. **Choix de la variante** : règle de la carte de fin (`j1-carte-de-fin.md` §6.2), `(graine numérique + nombre de
   commandes au journal) mod nombre de variantes`.
6. **Équilibre** : `neutralite` relit l'ensemble des fragments de presse par bord (chaque bord a ses outrances, au
   même degré), pas texte par texte.

### 5.7 Données consommées

| Donnée | Champ | État | À confirmer par |
| --- | --- | --- | --- |
| Faits et leurs valeurs | `VueJoueur.faits[]` (types 2 à 9 d'A5, point 8), `mois`, `objet`, `valeurs` (`personnage`, `ecart_voix`, `forme`, `base`, `duree`, `crise`) | selon les tâches qui livrent chaque type | `dev-interface` |
| Priorités, absorption, libellés | `content/textes/fin_carte.yaml` (`fin.carte.evenement.<type>`, long et court) | en cours (A1) | `narrative-designer` |
| Journaux | `content/presse/journaux.yaml` (proposé) | à créer | `narrative-designer`, `architecte` (schéma) |
| Titres et chapôs | `presse.une.<type>.<journal>.titre` et `.chapo`, 1 à 4 variantes chacun ; `content/textes/presse_une.yaml` (proposé) | à créer | `narrative-designer` |
| Choix déterministes | `VueJoueur.graine` (graine numérique), longueur du journal des commandes | existent | — |

Aucune donnée nouvelle du moteur n'est nécessaire pour la « une ».

## 6. Données requises du moteur (pour `dev-moteur`, par le manager)

Dans l'ordre d'utilité pour la démo :

1. **`VueJoueur.parlement.scrutins`** : le scrutin **réalisé** de chaque vote (texte et motion), par groupe
   (pour, contre, abstention, ne prend pas part), avec `base` (`exprimes` ou `membres`), `majorite_requise` et les
   totaux, rattaché au fait par `objet`. Lecture publique (un vote est public). Sans lui, l'hémicycle passe en
   version dégradée (§3.7).
2. **`VueJoueur.parlement.composition`** : sièges par groupe (familles, `divers`, vacants), somme 577, au mois
   courant (sortie `sieges_par_groupe` de POL-003).
3. **Faits `texte.issue` complets et `censure.vote`** : déjà au contrat (ADR 0003-A5, point 8) ; il faut que la
   procédure et la tâche de la censure les livrent avant le gel.
4. **Valeurs régionales par publication** (J1b) : par territoire, valeur, variation depuis la publication
   précédente, nature, et bande hors valeur publiée, pour au moins un calque de la liste du §4.1. Lecture publique.

Chacun de ces ajouts passe par l'`architecte` (contrat de `VueJoueur`, test d'aveuglement) et entre dans
`DATA_CONTRACTS.md`.

## 7. Points d'accroche pour `dev-ux`

| Accroche | Proposition |
| --- | --- |
| Module | `web/src/spectacle/` : `declencheurs.ts`, `hemicycle.ts`, `carte-allumee.ts`, `une.ts`, `chronologie.ts`, `Scene.tsx` |
| Déclencheurs | `momentsDeLAvance(vueAvant, vueApres): Moment[]` : faits et publications nouveaux de l'avance, triés (M11), deux au plus ; fonction pure, testée sur des `VueJoueur` de fixture |
| Modèles purs | `modeleHemicycle(scrutin, composition, ordre, format)` → sièges (position, groupe, état, instant de pose), sigles, décompte, issue ; `modeleCarteAllumee(publication, calque, geometrie, format)` ; `modeleUne(fait, vue, fragments, journaux)`. Même principe que `modeleCarte` de la carte de fin : le rendu ne lit que le modèle, les tests portent sur le modèle |
| Chronologie | Un seul objet de durées en millisecondes (`chronologie.ts`), valeurs de ce document ; ce sont des réglages d'affichage, pas des valeurs économiques |
| Rendu | Animer `transform` et `opacity` seulement ; 60 images par seconde sur le téléphone de référence. Hémicycle : 577 éléments, un SVG avec des instants de pose précalculés, ou un canvas ; carte : le moteur de rendu de `dev-carte` avec une progression par région dans [0, 1] |
| Moins d'animations | `matchMedia("(prefers-reduced-motion: reduce)")` ou le réglage : le modèle est rendu à l'instant final |
| Tests | `data-moment="hemicycle\|carte\|une"`, `data-etat="depart\|en-cours\|arrivee"`, `data-bloc` sur chaque bloc (noms de `moments.mjs`) ; Playwright avec `emulateMedia({ reducedMotion: "reduce" })` pour l'état d'arrivée, puis contrôle R-C9 (boîtes disjointes, zones du §2.1) en 16:9 et 9:16 avec les contenus les plus longs ; une partie rejouée produit les mêmes modèles |
| Revoir | Le Journal appelle `jouerMoment(fait)` : même modèle, même scène |
| Textes | Clés `moment.*` et `presse.*` par `t()` ; aucun texte en dur |
| Télémétrie (si l'ADR 0007 l'accepte) | `moment_affiche` : `type`, `passe` (booléen), sans contenu |

## 8. Besoins envers d'autres agents

| Agent | Besoin |
| --- | --- |
| `game-designer-experience` | Rythme : plafond de deux moments par avance (M11), ordre, fréquence acceptable sur une partie (≈ 4 votes, 4 publications, 2 à 4 « unes ») ; réglage « Moments spectaculaires : oui / non », distinct de « moins d'animations » ; place des moments dans les 5 premières minutes (le vote de juillet est souvent le premier) ; liste des calques du moment carte (§4.1). Lien avec ses retours par décision : un moment est un retour de **fait**, pas de clic |
| `narrative-designer` | Journaux (4 à 6 : nom, devise, bord, ton) ; titres et chapôs par type de fait et par journal (9 types × N journaux × 1 à 2 variantes, avec variante courte de titre) ; titres de scrutin (`moment.hemicycle.titre.<nature>`, `censure`) ; textes d'issue (« Texte adopté », « Motion rejetée »…) et d'écart ; mentions M7 ; sigles des partis fictifs (4 caractères) |
| `directeur-artistique` | Habillage dans les jetons : typographie de presse (serif embarqué, licence libre), papier et bandeau du journal ; formes des sièges ; style du cadre d'issue ; teinte du voile ; vérification des formes ● ○ ⊙ en daltonisme et à 6 px |
| `dev-interface` | Confirmer les champs du §3.6, §4.6, §5.7 dans `VueJoueur` et le point d'appel après l'avance du mois ; « Revoir » dans le Journal |
| `dev-carte` | Point d'étiquette et abréviation par région ; progression par région dans le rendu ; fiche des calques (domaine, précision) |
| `neutralite` (par lot) | Ordre de l'hémicycle et place de `divers` ; noms des journaux ; équilibre des fragments de presse ; mentions M7 |
| `architecte` | Ajouts au contrat (§6) ; schémas de `journaux.yaml` et `presse_une.yaml` ; événement de télémétrie |
| `qa` | Test R-C9 des scènes au rendu (3 navigateurs, 2 formats, contenus maximaux), test « moins d'animations », déterminisme des modèles |
| `marketing` (quand il existera) | Vérifier les zones sûres des formats et la lisibilité d'un clip de 3 s sur les applications du moment |

## 9. Questions

- **Q1** (`neutralite`, `politologue`) : ordre de l'hémicycle. Proposition : l'ordre conventionnel des familles de
  gauche à droite vu du perchoir, `divers` à une extrémité fixe. Les maquettes emploient des groupes A à G sans
  correspondance avec les familles.
- **Q2** (`directeur-jeu`) : la version dégradée « décompte » (§3.7) suffit-elle pour le gel si le scrutin par
  groupe manque ?
- **Q3** (`directeur-jeu`, `neutralite`) : titres de « une » indépendants de la famille du gouvernement (proposé au
  J1) ou variantes « proche / éloigné » (J1b au plus tôt) ?
- **Q4** (`game-designer-experience`) : faut-il un export vidéo dans le jeu (enregistrement de la scène) ? Proposé :
  non au J1, la capture d'écran suffit ; à revoir au J1b avec `dev-ux` et `marketing`.

## 10. Coût et calendrier

Inchangés par rapport à `j1-diffusion-perimetre.md` §2 : « une » S, hémicycle S-M (plus le scrutin par groupe côté
moteur), carte S-M au J1b. Ordre de coupe si le gel approche : carte (déjà au J1b), puis hémicycle en version
dégradée, puis l'hémicycle entier ; la « une » reste.
