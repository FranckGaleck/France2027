# Afficher un chiffre au J1 : états, étiquettes, bandes et précision

- Auteur : `ux-designer` (version du prompt 1), tâche J1-A5
- Date : 2026-12-14
- Statut : proposition pour B4 (`dev-interface`), à relire par `neutralite` (R2, R3) et `econometre`
- Sources internes : `docs/spec/design.md` révision 3 (§2, §6.4, §11.4, §12), `docs/mecanismes/JEU-001.md`
  (ensemble des conseillers, bande à 80 %), `docs/neutralite/revue-fin-j0.md` (R1 à R3),
  `docs/ux/palette.md`, `web/src/theme/jetons.ts`
- Documents liés : `j1-parcours.md` (écrans), `j1-tutoriel.md` (script), `j1-accessibilite.md` (contrôles)

Ce document ne contient **aucune valeur économique**. Les nombres des exemples sont des valeurs fictives
d'affichage, comme dans les maquettes (`maquettes/`).

## 1. Règle d'or

**Jamais un chiffre de prévision sans sa bande d'incertitude.** Tout chiffre affiché appartient à un des
états du §2 ; l'état se lit à côté du chiffre (icône, libellé), jamais par la seule couleur. Un chiffre qui
n'a pas d'état connu ne s'affiche pas.

Recommandation de mise en œuvre pour B4 : un seul composant d'affichage de chiffre, dont le type rend la
règle impossible à contourner (un chiffre `prevu` ou `provisoire` ne se construit pas sans sa bande ; un
chiffre `mecanique` ne se construit pas sans son étiquette).

## 2. Les états d'un chiffre

| État | D'où vient le chiffre | Libellé exact (visible) | Repère de forme | Bande | Exemple fictif |
| --- | --- | --- | --- | --- | --- |
| `publie` | Trimestre publié (JEU-001 : `y^(1)`, `y^(2)`) | « publié (1re estimation) » ou « publié (révisé, 2e estimation) » + la période | ● | Non : valeur observée, avec sa date et son millésime | « +0,0 % · 3e trimestre 2027 · publié (1re estimation) » |
| `provisoire` | Estimation provisoire des conseillers, entre deux publications (JEU-001) | « estimation provisoire des conseillers » | ◌ | **Oui** | « 7,5 % (bande 7,3 à 7,8) » |
| `prevu` | Prévision de l'ensemble des 30 conseillers, complète | « prévu » ; en tête de tableau : « médiane des 30 conseillers ; 8 prévisions sur 10 dans la bande » | ◆ | **Oui** | « +1,4 Md€ (−0,2 à +3,0) » |
| `en_cours` | Prévision commencée, moins de 30 tirages | « en cours (12 sur 30) » | ⋯ | Ni médiane ni bande : un point par tirage terminé | — |
| `perime` | Prévision d'une version précédente du texte, ou d'un mois précédent | « prévision d'une version précédente » | ⟲, italique | Celle d'origine, en texte secondaire | — |
| `mecanique` | Effet mécanique, avant comportements (microsimulation, « jour d'après ») | « effet mécanique, avant comportements » | ▭, cadre en tirets | Non (le calcul ne dépend pas du monde) : **l'étiquette remplace la bande** | « +2,6 Md€ en année pleine » |
| `modele` | Sortie du modèle sans ensemble : opinion du mois, sondages du jeu, grandeurs calculées sur la population du jeu | « projection du modèle » (opinion, sondages) ou « sortie du modèle » (calques) | ≈ | Marge du sondage du jeu quand elle existe (« ± 3 ») | « 44 % ± 3 · projection du modèle » |
| `regle` | Valeur de règle de jeu ou de droit : coût de base, capacité, places, délais, bornes | aucun libellé dans le chiffre ; « règle du jeu » ou « règle de droit » dans « Pourquoi ce chiffre ? » | — | Non : connue d'avance | « Capital politique 8 » (nœud de rang racine) |
| `scenario` | Hypothèse de scénario (Assemblée de départ, écart de coût de ralliement au lancement) | « hypothèse de scénario » | — | Non ; la source de l'hypothèse est à un clic | — |

Transitions dans l'atelier de loi (design.md §6.4) : `mecanique` et `regle` sont immédiats ; la prévision
passe de `en_cours` à `prevu` au 30e tirage, en une fois (aucune médiane, bande ni coût en capital politique
avant) ; toute modification fait passer `prevu` à `perime`.

## 3. R2 : l'étiquette « effet mécanique, avant comportements »

**Texte exact** : « effet mécanique, avant comportements ».

**Infobulle et texte du glossaire** (ouverts au survol, au focus ou par « ? ») :

> Calcul sur les ménages et les entreprises du jeu, à comportements inchangés, le jour où la règle
> s'applique, en année pleine. Il ne tient pas compte des réactions (travail, prix, demande, mobilité) :
> elles viennent avec la prévision des conseillers, à l'étape « Prévoir ».

Règles de placement :

1. L'étiquette est **collée au chiffre** qu'elle qualifie (même ligne, ou immédiatement dessous), sur chaque
   chiffre mécanique : ligne d'un levier à l'étape « Composer », terme « Solde public » du bandeau partiel,
   ligne « Effet mécanique » des cascades, colonne « Jour d'après » de « Gagnants et perdants », dépense
   d'un nœud dans son bandeau.
2. **Forme courte** « mécanique » permise seulement dans une cellule étroite d'un tableau dont l'en-tête de
   colonne ou de ligne porte la forme longue ; le nom accessible de la cellule porte toujours la forme
   longue.
3. **Même étiquette dans tous les sens** : hausse ou baisse d'un prélèvement, hausse ou baisse d'une dépense,
   gain ou perte d'un segment. Aucun adjectif, aucune couleur selon le sens.
4. **Test exigé (B4)** : pour chaque levier exposé, rendre l'étape « Composer » avec +δ et −δ et vérifier que
   chaque chiffre mécanique porte l'étiquette, au même endroit, avec le même texte ; même test pour le
   bandeau partiel et pour la colonne « Jour d'après ».
5. Jamais d'étiquette mécanique sur un chiffre prévu (`prevu`) : un chiffre a un seul état.

## 4. R3 : bandes et précision

### 4.1 Ce que dit la bande

- Bande à 80 % : quantiles 10 % et 90 % des 30 membres de l'ensemble (JEU-001, `q_b`, `q_h`).
- Formulation pour le joueur (en-tête de tableau, glossaire) : « médiane des 30 conseillers ; 8 prévisions
  sur 10 tombent dans la bande ». On ne dit pas « 80 % de chances » : la bande décrit le désaccord des
  conseillers, pas une probabilité sur le monde.
- Formulation pour le lecteur d'écran : « plus 1,4 milliard d'euros, médiane des conseillers ; bande de
  moins 0,2 à plus 3,0 ».

### 4.2 Forme écrite et graphique

- Écrite : `médiane (borne basse à borne haute)`. Au premier chiffre d'un écran ou d'un bandeau :
  `médiane (bande borne basse à borne haute)`.
- Graphique : bande en remplissage clair décoratif (`selection`) avec **butées** en couleur de bordure
  (`#5b6673`, contraste 5,8:1 sur surface, seuil non-texte 3:1), médiane en trait d'accent, valeur publiée
  en triangle de couleur de texte. La bande n'est jamais lue par la seule couleur du remplissage.
- Variations : signe toujours écrit (`+`, `−` U+2212), même pour zéro arrondi (`+0,0`, `−0,0` gardent le signe
  de la médiane non arrondie).

### 4.3 Règle de précision (proposition)

Le pas d'arrondi suit la largeur de la bande, pour ne pas afficher une précision que les conseillers n'ont
pas :

> pas = le plus grand nombre de la suite 1, 2, 5 × 10^k qui ne dépasse pas le dixième de la largeur de la
> bande, sans descendre sous le pas propre de l'indicateur (0,1 pour un pourcentage ou un point ; 0,1 Md€ ;
> 10 € pour un revenu annuel ; 1 000 personnes pour l'emploi).

La médiane et les deux bornes partagent le même pas. Conséquence voulue : les colonnes à 10 ans s'affichent
moins précisément que celles à 1 an (maquette 06). La règle est une règle d'affichage (`web/`), sans valeur
économique ; les pas propres des indicateurs sont des choix d'interface à valider par `econometre`.

Chiffres mécaniques (pas de bande) : deux chiffres significatifs, plus le pas propre de l'indicateur.
**Question à `econometre` et `data-scientist`** : l'erreur de tirage de la population synthétique (30
populations au J0) justifie-t-elle un pas plus grossier pour les effectifs de ménages et les montants par
segment ?

### 4.4 Phrases descriptives attachées à une bande

| Situation | Phrase (texte exact) | Où |
| --- | --- | --- |
| La bande d'une variation contient zéro | « La bande contient zéro : une hausse comme une baisse sont possibles selon le monde. » | Sous le tableau de prévision, bilan |
| Valeur publiée hors de la bande prévue | « hors de la bande prévue, au-dessus » / « hors de la bande prévue, au-dessous » | Tuile du tableau de bord |
| Valeur publiée dans la bande | « dans la bande prévue » | Tuile |
| Comparaison de territoires (carte) | « Un écart de moins d'environ ⟨x⟩ entre deux régions n'est pas significatif. » (`x` tiré de l'ensemble, comme la correction R1 du J0) | Légende de chaque calque |
| Ensemble dégénéré (phase B : bandes de largeur nulle) | Pas de bande affichée ; seul l'effet mécanique est montré, avec son étiquette ; la colonne prévue affiche « prévision disponible avec le modèle complet » | Atelier, tranche verticale |

**Prévision de référence d'une valeur publiée** (proposition, à confirmer dans JEU-001) : la dernière
prévision des conseillers faite **avant le début du trimestre publié** (pour le 3e trimestre 2027 : celle du
mois de résultats de juillet). La tuile l'écrit : « prévu en juillet : +0,3 (bande +0,1 à +0,5) ».

### 4.5 Le repère « hors bande » est symétrique

Contour d'accent de 2 px, losange vide ◇ et libellé « hors de la bande prévue, au-dessus / au-dessous ». Même
forme, même couleur, même texte au-dessus et au-dessous, quel que soit l'indicateur. Pas de clignotement
(design.md §3), pas de rouge ni de vert (palette.md §4). Télémétrie : `indicateur_hors_bande`.

## 5. Écriture des nombres

- Français : virgule décimale, espace fine insécable pour les milliers (`1 250`), signe moins U+2212.
- Unité toujours écrite : `%`, `point(s)`, `points de PIB`, `Md€`, `€/an`, `milliers`. « Point » pour une
  différence de taux, « % » pour une variation relative.
- **Solde public : une unité par grandeur** (révision J1-UX4, passage 0 du panel, qui a relevé % du PIB, Md€ et
  « pts de PIB » pour « le solde ») : le **niveau** du solde ou de la dette s'écrit en « % du PIB » ; sa
  **variation** en « point(s) de PIB » ; l'**effet** d'une mesure ou d'un texte en « Md€ », sous le libellé
  « effet … sur le solde ». L'unité est écrite à la valeur et à chaque borne de la bande. Quand un effet mécanique et
  une prévision sont dans le même bloc, une phrase les relie (« Effet mécanique : ce que la mesure rapporte si
  personne ne change de comportement. La prévision ajoute les réactions des ménages et des entreprises. »).
- Dates en clair : « 3e trimestre 2027 », « juillet 2027 » ; jamais « T3 » seul dans le jeu (permis dans les
  notes de maquette).
- Chiffres en police à chasse fixe et chiffres tabulaires (`TYPOGRAPHIE.familleChiffres`) dans les tableaux.
- Flèches ▲ ▼ = sens de variation seulement, en couleur de texte.

## 6. Table par écran

`B` = bande obligatoire ; `É` = étiquette mécanique obligatoire ; `D` = date et millésime.

| Écran (maquette) | Chiffre | État | Exigence |
| --- | --- | --- | --- |
| Lancement (01) | Sièges du groupe de soutien, écart de coût de ralliement | `scenario` | Libellé « hypothèse de scénario » dans l'explication ; « Pourquoi ce chiffre ? » |
| Barre permanente (toutes) | Capital politique, capacité, places | `regle` (stock) | Détail : gain prévu du mois = règle × popularité, montré comme règle |
| Barre permanente | Popularité | `modele` | « ± marge », « projection du modèle » |
| Tableau de bord (02, 03) | 6 indicateurs nationaux | `publie`, `provisoire` ou `prevu` | `D` pour publié ; `B` sinon ; repère hors bande symétrique |
| Pourquoi ce chiffre ? (04) | Écart et contributions par canal | `publie` − `prevu` | Contributions prévues avec `B` quand elles viennent de l'ensemble ; fourchettes des paramètres = fourchettes des conseillers |
| Carte (05) | Variation par région | `modele` | Domaine fixe, précision de comparaison, `B` dans l'infobulle et le tableau de lecture |
| Atelier, base (06) | Solde, dette, prime de risque à 1, 3, 10 ans | `prevu` | `B`, précision §4.3 |
| Atelier, composer (07) | Recettes ou dépenses en année pleine, ménages gagnants et perdants | `mecanique` | `É` |
| Atelier, composer (07) | Bandeau partiel | `regle` + `mecanique` | « après la prévision » pour le rejet prévu ; `É` sur le solde |
| Atelier, prévoir (08) | Tirages terminés | `en_cours` | Aucun chiffre de synthèse avant 30 |
| Atelier, prévoir (09) | Effets par canal et horizon, bandeau complet | `prevu` | `B` partout ; phrase « bande contient zéro » ; 10 ans « en calcul » |
| Atelier, peser (10) | Gain ou perte par segment, part des perdants | `mecanique` (jour d'après) et `prevu` (1 et 3 ans) | `É` et `B` ; condition §11.4 sur les vues par décile et par région |
| Atelier, déposer (11) | Bandeau complet | `prevu` + `regle` | Coût affiché = coût payé ; variante `perime` |
| Parlement (12) | Décompte des voix, voix d'une demande, coût d'une demande, risque de censure | `prevu` | `B` sur chacun ; coût du 49.3 `regle` |
| Carte de décret (13) | Bandeau par option, effets par segment | `prevu` + `regle` | `B` ; même gabarit pour chaque option |
| Arbres (14) | Coût, capacité, délai | `regle` | Dépense du nœud `É` si elle est chiffrée |
| À vous (16) | Ressources, dates | `regle` | — |
| Bilan, objectifs (17) | Valeur de l'indicateur d'objectif | `publie` ou `prevu` | `D` ou `B` |
| Bilan, écart (19) | Écart observé ; écart projeté à 3 et 10 ans | `publie`/`modele` ; `prevu` | `D` ; `B` ; après « Continuer » : écart estimé, `B`, libellé « estimé par les conseillers » |
| Révélation (20) | Valeur du monde dans la fourchette des conseillers | valeur révélée | Position décrite en mots (« quart haut ») |

## 7. Vocabulaire

Le texte décrit ; il ne qualifie pas. Liste de contrôle pour tout libellé, infobulle ou question du tutoriel :

| À employer | À ne pas employer (et pourquoi) |
| --- | --- |
| hausse, baisse ; au-dessus, au-dessous | dérapage, embellie, amélioration, dégradation (jugement) |
| gagnants, perdants (d'un revenu), en euros par an | cadeau, matraquage, sacrifice, effort (connotation) |
| dépense, recette, solde, dette | « trou », « gouffre », « assainissement » |
| hors de la bande prévue | alerte, alarme, danger (sauf crise du moteur, nommée par son libellé) |
| atteint, en cours, manqué (objectif du joueur) | réussite, échec, bon ou mauvais résultat |
| rejet prévu, coût en capital politique | impopulaire, courageux, réforme nécessaire |
| centres d'études A, B, C (noms fictifs) | tout nom réel d'institut, de parti ou de personne |

Les noms d'organismes publics réels qui ne sont pas des personnes (par exemple l'institut de statistique)
n'apparaissent pas dans les écrans du J1 : on dit « publié ». Les familles politiques sont celles de
`content/partis.yaml`, toutes avec la même pastille de parti fictif.
