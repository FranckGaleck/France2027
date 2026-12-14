# Carte de fin partageable (A1) et lien « fais mieux que moi » (A2)

- Auteur : `ux-designer` (version du prompt 1), tâche J1-DIF1
- Date : 2026-12-14
- Statut : proposition. Le directeur de jeu valide le périmètre (`j1-diffusion-perimetre.md`) et fixe la liste
  `BILAN_V1` ; `neutralite` relit les règles de choix ; `narrative-designer` écrit les fragments ; `dev-interface`
  réalise (tâches J1-DIF-2 et J1-DIF-3 de l'ADR 0010).
- Décisions de l'humain : ADR 0006, points 27 et 28 (1 et 2).
- **Cadre technique : ADR 0010** (architecte, accepté le 2026-12-14), points 2 et 3, et `DATA_CONTRACTS.md`, section
  « Hôte ». Ce document en reprend les contraintes ; en cas d'écart, l'ADR fait foi.
- Sources internes :
  - `docs/spec/design.md` §12.1 et §12.2 (bilan et révélation) ;
  - `docs/spec/design-annexes/j1-perimetre-demo.md` §7 (écran de fin) ;
  - `docs/ux/j1-parcours.md` §4.14 et `j1-chiffres.md` (états, bandes) ;
  - `docs/ux/palette.md` §4 ; ADR 0007 §6 et §7 (télémétrie, réseau).
- Maquettes : `maquettes/23-fin-partager.html`, `24-carte-de-fin-carre.html`, `25-carte-de-fin-verticale.html`,
  `26-carte-de-fin-comparee.html`, `27-carte-de-fin-etats.html`, `30-carte-de-fin-limites.html` (contenus les plus
  longs), avec leurs captures dans `maquettes/captures/` ; contrôle des boîtes : `maquettes/verifier-boites.mjs`.

Ce document ne contient aucune valeur économique. Les chiffres des maquettes sont des exemples d'affichage
fictifs. Les phrases citées sont des **formes à écrire** par `narrative-designer` dans `content/textes/` : elles
ne sont pas des textes définitifs.

---

## 1. Ce que la carte doit produire

Au mois 12 (ou à la défaite), le joueur obtient une image qui raconte **son** année, prête à publier, et un
lien qui met un ami au défi sur le **même monde**. L'image est lue dans un fil, souvent sur téléphone, en moins
d'une seconde. Elle doit donc :

1. **arrêter le pouce** : une phrase d'accroche en très gros, tirée de ce qui s'est passé ;
2. **donner envie d'essayer** : le bilan en 4 chiffres et 2 ou 3 événements datés ;
3. **dire comment rejouer** : le code de partie et l'adresse du jeu ;
4. **ne pas tromper hors contexte** : la mention « jeu de simulation » est dans l'image, pas seulement autour.

## 2. Règles non négociables

| # | Règle | Conséquence sur la carte |
| --- | --- | --- |
| R-C1 | **Mêmes règles pour tous les camps** | La carte ne dépend ni de la famille, ni de la voie, ni des objectifs. Le choix des événements et de l'accroche suit une seule table. Pour chaque condition sur le sens d'une variation, il existe une condition miroir de même registre (§6.3) |
| R-C2 | **La carte décrit ce qui est arrivé au gouvernement, pas qui est le joueur** | Elle ne montre **ni la famille, ni les nœuds de doctrine, ni le contenu ou le sens des mesures** (« TVA +1 point »). Une image « mesure → bilan » qui circule se lirait comme un chiffrage de programme (ROADMAP, risque 3), et un monde tiré au hasard ne chiffre rien. La famille et la voie ne sont pas dans les entrées de la carte (ADR 0010, point 2.2) |
| R-C3 | **Jamais un chiffre de prévision sans sa bande** | La carte ne montre que des valeurs **publiées**, avec leur date. Aucune prévision, aucune projection : il n'y a donc pas de bande à montrer. Si une projection est ajoutée un jour, sa bande est dans l'image |
| R-C4 | **Aucune donnée personnelle, rien n'est envoyé** | L'image est dessinée sur l'appareil. Aucun nom, aucun pseudonyme, aucune date réelle (seulement les mois du jeu), aucune métadonnée dans le PNG. Le jeu n'envoie rien : c'est le joueur qui partage (ADR 0010, point 2.6) |
| R-C5 | **Rien du monde caché** | Ni la révélation, ni **l'écart réel à la France tendancielle** (`ecartReelStatuQuo`), qui donne presque directement l'effet des mesures, donc une bonne part du monde (design.md §12.1). Un ami qui rejoue la graine découvrirait la réponse. Imposé par l'ADR 0010, point 2.2 (règle eslint et test) |
| R-C6 | **Aucune personne réelle** | Seulement les personnages et les partis fictifs de `content/` |
| R-C7 | **Mention obligatoire dans l'image** | « Jeu de simulation · monde tiré au hasard · ni chiffrage de programme ni sondage » (clé `fin.carte.mention`, texte exact à fixer avec `neutralite`) |
| R-C8 | **Aucun jugement** | Ni « bravo », ni « échec », ni « réussi », ni adjectif de valeur (« courageux », « laxiste », « rigueur »…), ni point d'exclamation. Le vocabulaire de `j1-chiffres.md` §7 s'applique. Le ton parodique est permis s'il vise la situation (la procédure, le hasard, le gouvernement fictif), jamais un camp ni le sens d'une mesure |
| R-C9 | **Aucun bloc ne recouvre un autre** | Dans les deux formats et avec les contenus les plus longs permis (accroche de 60 caractères, libellés d'événement de 45, ou leur libellé court de 30 quand le long ne tient pas sur une ligne, code de partie à version sur deux chiffres, valeurs à 5 signes, titre d'en-tête de 40), les blocs de la carte (en-tête, accroche, bilan, événements, rejouer, mention, signature) ont des boîtes englobantes **deux à deux disjointes**, toutes dans la carte, à l'intérieur des marges (72 px sur les côtés, 34 px en bas) et, en vertical, hors des zones masquées du §7.1. Aucun texte ne déborde de son bloc ; chaque événement tient sur une ligne. La mise en page est **en flux** : le pied suit le contenu, il n'est jamais posé en position absolue. **Test de `qa`** au rendu (J1-DIF-3) : boîtes englobantes disjointes sur le modèle de la carte, pour chaque état du §8 et pour une carte aux contenus maximaux, sur Chromium, Firefox et WebKit. Contrôle des maquettes : `maquettes/verifier-boites.mjs` et `maquettes/30-carte-de-fin-limites.html` |

## 3. Hiérarchie de l'information

Lecture en trois temps : une seconde dans un fil, cinq secondes si l'image arrête le pouce, trente secondes pour
qui veut rejouer.

| Niveau | Élément | Temps de lecture | Taille (sur 1 080 px) | Contenu |
| --- | --- | --- | --- | --- |
| N1 | **Phrase d'accroche** | 1 s | 64 px en carré, 76 px en vertical ; second palier 48 px et 62 px | 60 caractères au plus, tirée des fragments (§6) |
| N2 | **Contexte**, dans le bandeau d'en-tête | 1 s | 30 à 34 px, sur une ligne | « ⟨Nom du jeu⟩ » à gauche ; « Budget 2028 · juin 2027 → mai 2028 » à droite ; sur une défaite : « Fin de partie : ⟨mois⟩ » ; 40 caractères au plus (« Modèle modifié · fin en septembre 2027 » est le plus long) |
| N3 | **Bilan chiffré** | 5 s | valeurs 52 px, libellés 30 px | 4 indicateurs publiés et leur variation en un an (§4) |
| N4 | **Événements marquants** | 5 s | 31 px | 2 ou 3 lignes « ⟨mois⟩ ⟨événement⟩ », une ligne chacune, dans l'ordre chronologique (§5) |
| N5 | **Rejouer** | 30 s | 30 px, code en chasse fixe | « Rejouez ce monde : ⟨domaine⟩ · code ⟨code de partie⟩ » |
| N6 | **Mention et signature** | 30 s | 26 px, texte secondaire | Mention R-C7, nom du studio (jamais le nom de l'humain, ADR 0006, point 31) |

Règles de mise en page communes aux deux formats :

- Fond `surface` (`#ffffff`), bandeau d'en-tête `accent` (`#4c276e`) avec texte blanc (11,5:1). Textes `texte` et
  `texteSecondaire` uniquement (17,8:1 et 8,6:1 sur blanc). Aucune autre teinte que les jetons de `palette.md` §4.
  `directeur-artistique` habille la carte dans ces jetons.
- **Aucun code couleur sur le sens d'une variation** : le signe est écrit (`+`, `−` U+2212), avec la flèche ▲ ou ▼
  en couleur de texte. Pas de vert pour « dette en baisse », pas d'ambre pour « chômage en hausse ».
- Taille minimale d'un texte dans l'image : 26 px sur 1 080 px de large, soit environ 9 px CSS sur un téléphone de
  360 px. Réservée à la mention ; tout le reste fait au moins 28 px.
- Marges de 72 px ; en vertical, zones sûres du §7.1.
- **Polices embarquées** (ADR 0010, point 2.3) : boîtes de texte fixes, longueur maximale de chaque fragment
  contrôlée par le schéma du contenu dans `make check`. L'accroche tient sur 2 lignes en carré et 3 en vertical au
  premier palier (64 et 76 px) ; si elle ne tient pas, l'interface prend le **second palier** (48 et 62 px), qui
  permet une ligne de plus, puis, en dernier recours, la variante courte (§6.4). Le palier se choisit par mesure avec
  la police embarquée, jamais d'après le navigateur. Un
  événement tient sur une ligne, sinon l'interface prend son **libellé court** (« Démission de la ministre » au lieu
  de « Démission de la ministre des Comptes publics »). La coupure par points de suspension n'est qu'un dernier
  recours, que les longueurs contrôlées doivent rendre inutile.

## 4. Bilan chiffré : quels chiffres, sous quelle forme

Les entrées de la carte sont une liste fermée (ADR 0010, point 2.2) : `VueJoueur` du dernier mois (publications
publiées, ressources, mois, issue), le journal, les fragments, le code de partie et le bilan annoncé d'un défi.
Le bilan de la carte se lit donc dans les **publications publiées**, et dans elles seulement.

**Quatre indicateurs fixes**, les mêmes pour tous les joueurs, dans cet ordre (proposition au directeur de jeu,
question Q1) :

| Indicateur (identifiant de `DATA_CONTRACTS.md`) | Forme | Variation en un an |
| --- | --- | --- |
| Dette publique (`apu.dette_part_pib`) | `114,8 % du PIB` | `+1,6 point` |
| Solde public (`apu.solde_part_pib`) | `−5,1 % du PIB` | `+0,3 point` |
| Chômage (`chomage.taux`) | `7,2 %` | `−0,3 point` |
| Inflation (`prix.inflation`) | `1,9 %` | `+0,2 point` |

- **Valeur publiée au dernier trimestre publié** (1er trimestre 2028 pour une partie complète), et **variation
  depuis le dernier trimestre publié au lancement** (1er trimestre 2027), lue dans `publications.historique_initial`.
  Les deux sont publiques : rien du monde caché.
- **Ligne d'en-tête du bloc**, toujours présente : « ● publié au ⟨1er trim. 2028⟩ · variation depuis le
  ⟨1er trim. 2027⟩ » (abrégé dans l'image pour tenir en une ligne ; en toutes lettres dans le texte alternatif). Elle porte l'état « publié » et les dates pour toutes les valeurs du bloc, comme l'en-tête
  d'un tableau (`j1-chiffres.md` §2).
- **Ce que la variation ne dit pas** : elle mêle l'effet des mesures et celui du monde. La carte ne l'attribue pas
  au joueur ; aucune accroche ne dit « grâce à » ou « à cause de ». Seul l'écran de bilan, qui ne circule pas,
  montre l'écart à la France tendancielle.
- **Pourquoi ces quatre** : deux grandeurs de finances publiques, deux d'activité et de prix. Aucun camp ne
  « gagne » sur les quatre par construction ; la sélection ne dépend pas du joueur (pas de chiffre choisi pour se
  mettre en valeur). La popularité n'est pas dans `VueJoueur` aujourd'hui : si l'opinion y entre, elle pourra
  remplacer un indicateur, avec sa marge.
- **Précision** : celle du tableau de bord (`j1-chiffres.md` §4.3, pas propre de l'indicateur : 0,1 point).
- **Indicateur non publié** : « non publié à cette date », en texte secondaire, à sa place. On ne le remplace pas.
- **Aucune ventilation par décile ni par région** sur la carte, tant que la condition §11.4 s'applique.

**`BILAN_V1`**, bilan annoncé dans le lien de défi (ADR 0010, point 3.4 ; 6 identifiants au plus, fixés par le
directeur de jeu). Proposition : les 4 indicateurs de la carte, puis `taux.prime_de_risque` et la ressource
`capital_politique`. Les deux derniers ne sont pas sur la carte ; ils servent aux classements locaux des défis
qui portent sur la procédure ou les ressources (`j1-diffusion-perimetre.md` §4).

## 5. Événements marquants : règles de choix

### 5.1 Ce qui peut figurer sur la carte

Seuls des **faits publics de la partie**, lus dans `VueJoueur` ou le journal, jamais déduits du monde caché.
Plusieurs faits ci-dessous (censure, démission, grève, crise) ne sont pas des commandes du journal : il faut que
`VueJoueur` expose une liste de faits publics datés (besoin envers `architecte`, §13).

| Type (`fin.carte.evenement.<type>`) | Fait | Priorité | Famille | Forme indicative (à écrire) |
| --- | --- | --- | --- | --- |
| `defaite_k1` | Crise de financement, fin de partie | 100 (toujours retenu) | dette | « Février · Crise de financement : fin de la partie » |
| `censure_adoptee` | Motion de censure adoptée | 95 | parlement | « Décembre · Gouvernement renversé par une motion de censure » |
| `loi_speciale` | Budget tombé, loi spéciale | 90 | budget | « Décembre · Pas de budget : loi spéciale » |
| `ministre_demission` | Démission d'un ministre (n dans l'année) | 85 | gouvernement | « Avril · Démission de la ministre des Comptes publics » ; pluriel si n ≥ 2 |
| `crise_k1` | Tension sur la dette déclenchée (sans défaite) | 85 | dette | « Février · Tension sur la dette, ⟨n⟩ mois de crise » |
| `mobilisation` | Grève ou blocages (K3 ou grève scénarisée) | 80 | rue | « Novembre · ⟨n⟩ semaines de grève » |
| `budget_non_depose` | Aucun texte budgétaire déposé | 80 | budget | « Octobre · Aucun budget déposé » |
| `scandale` | Scandale d'un ministre | 75 | gouvernement | « Mars · Scandale au ministère de ⟨…⟩ » |
| `budget_49_3` | Budget adopté par le 49.3 | 70 | budget | « Décembre · Budget adopté par le 49.3 » |
| `cc_censure` | Censure, totale ou partielle, du Conseil constitutionnel | 65 | budget | « Décembre · ⟨n⟩ articles censurés par le Conseil constitutionnel » |
| `censure_rejetee` | Motion de censure rejetée | 60 | parlement | « Décembre · Motion de censure rejetée à ⟨n⟩ voix près » |
| `evenement_choix` | Un événement à choix de la démo (ADR 0006, point 20) | celle de sa fiche, entre 30 et 70 | celle de sa fiche | Le **titre** de l'événement, jamais l'option choisie (§5.3) |
| `budget_vote` | Budget adopté par un vote | 50 | budget | « Décembre · Budget adopté à ⟨n⟩ voix d'écart » |
| `texte_juillet` | Texte de la session extraordinaire adopté ou rejeté | 45 | parlement | « Juillet · Texte de la session extraordinaire ⟨adopté / rejeté⟩ » |
| `variation_extreme` | Une variation en un an d'un des 4 indicateurs dépasse ⟨seuil⟩, dans un sens ou dans l'autre | 35 | chiffres | « En un an · Chômage ⟨en hausse / en baisse⟩ de ⟨n⟩ point » (une forme par sens, même registre) |

Candidats écartés pour l'instant, faute d'entrée permise : `publication_hors_bande` (publication hors de la bande
prévue) et `toutes_dans_la_bande`. Ils sont neutres et parlants, mais demandent les prévisions, absentes de la
liste fermée de l'ADR 0010, point 2.2. Les ajouter demande un amendement.

Les priorités sont des **règles d'affichage**, sans valeur économique. Elles vivent avec les fragments dans le
fichier de contenu (§6.5), sont fixées par `directeur-jeu` (l'ADR 0010, point 2.2, lui confie la règle) et
relues par `neutralite`. Le seuil de `variation_extreme` est une valeur de jeu de `params/jeu/`
(`hypothese_de_jeu`, à fixer par `game-designer-equilibrage`), le même dans les deux sens.

### 5.2 Algorithme de choix (déterministe)

1. Lister les faits publics qui ont un type du §5.1.
2. **Absorption** : un fait absorbe ses conséquences directes. `censure_adoptee` sur le budget absorbe
   `loi_speciale` ; `defaite_k1` absorbe `crise_k1`. Le fait absorbé ne compte plus.
3. **Regroupement** : plusieurs faits du même type deviennent un seul fait au pluriel (« deux ministres
   démissionnaires »), daté du premier.
4. Trier par priorité décroissante, puis par date (le plus tardif d'abord), puis par l'ordre de la table.
5. Retenir au plus **3 faits**, au plus **un par famille** (colonne « Famille ») ; si moins de 3 familles sont
   représentées, compléter par le fait suivant d'une famille déjà prise, sans jamais dépasser 3.
6. Afficher les faits retenus **dans l'ordre chronologique** (l'image raconte l'année).
7. La carte a toujours au moins un événement : le sort du budget (`budget_vote`, `budget_49_3`, `loi_speciale`,
   `budget_non_depose` ou `censure_adoptee`), ou la défaite (`defaite_k1`) si la partie s'arrête avant (§8).

Aucun tirage au hasard. La même partie donne la même carte, sur tous les navigateurs (`modeleCarte` pur, ADR 0010,
point 2.1).

### 5.3 Ce qui n'y figure jamais

- Le **contenu ou le sens d'une mesure** (levier, montant, taux), d'un décret ou de l'option choisie dans un
  événement à choix : le titre de l'événement suffit (« Mars · Fermeture d'une usine à ⟨ville fictive⟩ »).
  Exception possible : un fragment d'issue marqué `carte: oui` par `neutralite`, écrit dans les deux sens.
- Les nœuds de doctrine, la voie, la famille.
- Les avis des centres d'études, les phrases de la ministre (elles reflètent la mesure).
- La révélation et l'écart à la France tendancielle (R-C5).

## 6. Phrase d'accroche : règles de choix et table de fragments

### 6.1 Ordre de recherche

1. **Défaite** : `defaite_k1` présent → fragment de la famille `accroche.defaite`.
2. **Combinaison** : si les deux faits de plus haute priorité ont un fragment combiné (`accroche.combi.<a>+<b>`),
   on le prend. Exemple de forme : « Censuré en décembre, deux ministres démissionnaires ».
3. **Assemblage** : sinon, la **forme courte** du premier fait, puis, si l'ensemble tient en 60 caractères, celle
   du second, séparées par une virgule : « Budget au 49.3, ministre démissionnaire ». Chaque type du §5.1 a une
   forme courte (`accroche.court.<type>`), écrite pour s'assembler (participe ou groupe nominal, sans majuscule
   après la virgule).
4. **Bilan** : si aucun fait n'a une priorité d'au moins 60, une accroche tirée des variations (§6.3).
5. **Année calme** : sinon, une accroche de la famille `accroche.calme` (§8).

### 6.2 Choix entre plusieurs variantes

Chaque entrée a de 1 à 4 variantes de même registre. L'interface prend la variante d'indice
`(graine numérique + nombre de commandes au journal) modulo nombre de variantes` : deux entrées de la liste fermée,
aucun `Math.random`. Une partie rejouée retrouve la même phrase.

### 6.3 Accroches tirées des variations : conditions en miroir

Chaque condition sur le **sens** d'une variation a sa condition miroir, avec un fragment de même registre, même
longueur et même ton. `neutralite` relit les deux fragments **ensemble**. Une condition sans miroir n'est permise
que si elle ne porte sur aucun sens.

| Clé | Condition (variations en un an du §4) | Miroir | Forme indicative (à écrire) |
| --- | --- | --- | --- |
| `accroche.bilan.immobile` | Les 4 variations restent sous leur seuil | aucun (pas de sens) | « Un an au pouvoir, des courbes qui n'ont pas bougé » |
| `accroche.bilan.chomage_haut` / `_bas` | Variation du chômage ≥ / ≤ ±⟨seuil⟩ | l'autre | « Un an, ⟨n⟩ point de chômage en plus / en moins » |
| `accroche.bilan.dette_haut` / `_bas` | Variation de la dette ≥ / ≤ ±⟨seuil⟩ | l'autre | « Un an, ⟨n⟩ points de dette en plus / en moins » |
| `accroche.bilan.solde_haut` / `_bas` | Variation du solde ≥ / ≤ ±⟨seuil⟩ | l'autre | « Un an, un solde public de ⟨n⟩ point plus haut / plus bas » |
| `accroche.bilan.inflation_haut` / `_bas` | Variation de l'inflation ≥ / ≤ ±⟨seuil⟩ | l'autre | « Un an, une inflation de ⟨n⟩ point plus haute / plus basse » |
| — | Plusieurs conditions vraies : on prend la variation la plus grande **en nombre de seuils** (\|variation\| / seuil), à égalité l'ordre du §4 | — | — |

Les seuils sont des valeurs de jeu (`params/jeu/`, `hypothese_de_jeu`), fixés par `game-designer-equilibrage`,
**les mêmes dans les deux sens**. Test exigé : pour chaque paire, une variation de +x et une de −x choisissent deux
fragments miroirs de même longueur à ±10 caractères.

### 6.4 Contraintes d'écriture (pour `narrative-designer`)

- 60 caractères au plus, espaces compris ; forme courte d'assemblage : 30 caractères au plus ; libellé d'événement :
  45 caractères au plus, libellé court 30. Ces bornes entrent dans le schéma du contenu (ADR 0010, point 2.3).
- Une variante courte de 40 caractères au plus pour chaque accroche (repli de mise en page).
- Trous ⟨…⟩ remplis par l'interface à partir des entrées, jamais une valeur écrite dans le texte.
- Aucun mot de jugement (R-C8). Humour : sur la procédure, le calendrier, le hasard, le gouvernement fictif. Le
  même degré d'humour dans les deux fragments d'une paire (ADR 0006, point 15).
- Pas de date réelle, de nom réel, de parti réel. Les partis cités le sont par leur nom fictif.
- Clés de traduction (ADR 0008) ; longueurs à revoir à la traduction anglaise.

### 6.5 Table à fournir

Fichier proposé : `content/textes/fin_carte.yaml` (schéma à créer par `architecte`). Une entrée par ligne :

| Champ | Contenu |
| --- | --- |
| `cle` | `fin.carte.accroche.<famille>.<id>` ou `fin.carte.evenement.<type>` |
| `condition` | Le type de fait (§5.1) ou la condition de variation (§6.3), dans un vocabulaire fermé |
| `priorite` | Entier, pour les événements |
| `famille` | Pour la règle « un par famille » |
| `miroir` | Clé du fragment miroir, obligatoire pour une condition orientée |
| `variantes` | 1 à 4 textes, plus `court` et, pour les événements, `assemblage` |
| `trous` | Liste des trous et de leur source (fait public, publication) |
| `relu_neutralite` | Date et verdict |

Volume estimé : 15 types d'événements × (ligne, libellé court, forme d'assemblage), une dizaine de combinaisons,
9 accroches de variation, 3 accroches calmes, 2 de défaite, 6 de duel (§10.4), plus les titres des événements à
choix : environ 80 fragments.

## 7. Formats et actions

### 7.1 Deux formats

| Format | Taille | Usage | Particularités |
| --- | --- | --- | --- |
| **Carré** | 1 080 × 1 080 px | X, Instagram (fil), Bluesky, Mastodon, messageries | Maquette 24. Bilan en grille 2 × 2, 3 événements |
| **Vertical** | 1 080 × 1 920 px (9:16) | TikTok, Reels, Stories | Maquette 25. **Zones sûres** : rien d'essentiel dans les 250 px du haut, les 420 px du bas ni les 140 px de droite, où les applications posent leurs boutons et leur légende. Ces marges sont prudentes ; `marketing` les vérifie sur les applications du moment avant la sortie |

Le PNG est dessiné dans un `<canvas>` du fil principal, à partir du modèle `modeleCarte` (ADR 0010, point 2.1),
puis encodé par `toBlob`. Il ne contient aucune métadonnée textuelle ajoutée.

Nom du fichier : `budget-2028-⟨code de partie⟩-carre.png` ou `-vertical.png`. Pas de date réelle, pas de nom.

### 7.2 Où et quand

Sur l'**écran de fin**, juste après les boutons « Rejouer ce monde » et « Autre monde », qui restent en tête
(P0b, `j1-perimetre-demo.md` §7.2) : bloc « Votre carte de fin » (maquette 23). Le bloc reprend le code de partie,
qui n'a plus de ligne à part. Ordre proposé de l'écran de fin, à valider par `directeur-jeu` :

1. titre de fait et résumé ;
2. Rejouer ce monde · Autre monde ;
3. **Votre carte de fin** : aperçu, choix du format, actions, lien « fais mieux que moi », code de partie ;
4. exporter la sauvegarde ;
5. suivre le développement (Steam, A8) ;
6. mentions.

Les deux PNG sont **générés dès l'ouverture de l'écran de fin** et gardés en mémoire, parce que Safari n'accepte
le partage et la copie que pendant le geste du joueur (ADR 0010, point 2.4). L'aperçu s'affiche quand ils sont
prêts ; avant, une boîte grise de même taille (« Carte en préparation »), sans animation. La carte reste
disponible ensuite dans le menu de la partie close (« Relire le bilan » › « Carte de fin »).

### 7.3 Actions, en un clic chacune

| Action | Ordinateur | Téléphone | Retour visible |
| --- | --- | --- | --- |
| **Télécharger l'image** | `Blob` et `download` | Idem (sur iOS, le fichier va dans Fichiers) | « Image enregistrée : ⟨nom du fichier⟩ » |
| **Copier l'image** | Presse-papiers (`image/png`), si la capacité existe | Idem | « Image copiée. Collez-la dans votre publication. » |
| **Partager…** | Si `navigator.share` accepte un fichier | **Action principale** : feuille de partage du système, avec l'image et le texte | Rien (le système prend la main) |
| **Copier le texte** | Texte prêt à coller : accroche, lien « fais mieux que moi » | Idem | « Texte copié » |
| **Copier la description de l'image** | Texte alternatif (§9), pour le champ « texte alternatif » de X, Bluesky, Mastodon ou Instagram | Idem | « Description copiée » |
| **Copier le lien « fais mieux que moi »** | Lien du §10 | Idem | « Lien copié. Votre ami jouera le même monde. » |

- Un bouton dont la capacité manque **n'est pas affiché** (ADR 0010, point 2.5) : pas de bouton qui échoue.
- **Rien n'est envoyé par le jeu.** Phrase sous les actions, en texte secondaire : « Rien n'est envoyé : l'image
  est créée sur votre appareil. »
- Les retours sont annoncés au lecteur d'écran (région polie) et restent visibles 5 s au moins.
- Le choix « Carré / Vertical » est un groupe de deux boutons radio ; l'aperçu change, les actions portent sur le
  format choisi.
- Texte prêt à coller (forme, à écrire) : « ⟨accroche⟩. Budget 2028, ⟨nom du jeu⟩. Même monde pour toi : ⟨lien⟩ ».
  280 caractères au plus, lien compris.

## 8. États

| État | Ce que montre la carte | Maquette |
| --- | --- | --- |
| Partie normale, mois 12 | Accroche, bilan, 3 événements, code | 24, 25 |
| **Année calme** : un seul fait (le budget adopté), aucune accroche d'événement ni de variation | Accroche `accroche.calme` (« Douze mois sans motion de censure » : un fait, sans jugement) ; une ligne d'événement, plus la ligne fixe « Aucun autre événement marquant cette année » | 27 |
| **Défaite K1** | En-tête « Fin de partie : ⟨mois⟩ », accroche de défaite, bilan au dernier trimestre publié avant la défaite (date écrite) | 27 |
| **Défaite avant le vote du budget** (cas limite) | Un seul événement, la défaite, puis la ligne fixe « Partie arrêtée avant le vote du budget » | 27 |
| Indicateur non publié à la date | « non publié à cette date » à sa place (§4) | 27 |
| Aucune variation au-dessus de son seuil | Accroche `bilan.immobile` | — |
| Partie avec modèle modifié (`banc: true` dans `VueJoueur`) | Bandeau d'en-tête « modèle modifié, hors validation », en texte, au même niveau que le titre | — |
| Partie issue d'un lien « fais mieux que moi » | Carte comparée (§10.4) ; la carte seule reste disponible par le choix « Ma carte seule » | 26 |
| Police non chargée | La carte n'est pas générée ; le bloc dit « La carte n'a pas pu être préparée » et propose « Copier le texte » (ADR 0010, point 2.3 : jamais de police du système en repli) | — |
| Rendu impossible (canvas refusé, mémoire) | Même repli : contenu de la carte en texte HTML et « Copier le texte » ; aucun message technique | — |

## 9. Accessibilité

- **Texte alternatif de l'image**, construit à partir du même modèle que l'image (jamais écrit à la main) :
  - forme longue, pour l'attribut `alt` de l'aperçu et l'action « Copier la description » (900 caractères au plus,
    sous la limite de 1 000 de X) :
    « Carte de fin de partie, ⟨nom du jeu⟩, démo Budget 2028, de juin 2027 à mai 2028. Accroche : ⟨accroche⟩.
    Chiffres publiés au 1er trimestre 2028, et variation depuis le 1er trimestre 2027 : dette publique 114,8 % du
    PIB, plus 1,6 point ; solde public moins 5,1 % du PIB, plus 0,3 point ; chômage 7,2 %, moins 0,3 point ;
    inflation 1,9 %, plus 0,2 point. Événements : novembre, six semaines de grève ; décembre, budget adopté par le
    49.3 ; avril, démission de la ministre. Code de partie B28-7-0000-01ZB. Jeu de simulation, monde tiré au
    hasard, ni chiffrage de programme ni sondage. » ;
  - forme courte (250 caractères au plus) pour les applications qui la limitent : accroche, 4 valeurs, code.
- Les signes sont écrits en toutes lettres (« moins », « plus ») dans le texte alternatif (`j1-accessibilite.md`,
  L3).
- **Contrastes dans l'image** : seulement les jetons de `palette.md` §4. Aucune information par la seule couleur :
  signe écrit, flèches en couleur de texte.
- **Aperçu à l'écran** : image avec `alt` long ; le groupe de formats et les actions sont au clavier (C1), avec
  focus visible (C3) ; les boutons ont 32 px de haut sur ordinateur, 44 px sur téléphone.
- **Mouvement** : aucune animation de l'aperçu.
- **Lecteur d'écran** : à l'ouverture de l'écran de fin, rien n'est annoncé automatiquement de la carte (L4) ; le
  titre du bloc « Votre carte de fin » est un `h2`.

## 10. A2 : lien « fais mieux que moi » et carte comparée

### 10.1 Principe

Le lien porte le **code de partie** (scénario, version, graine) et, si le joueur le veut, son **bilan annoncé**
(issue, mois atteint, indicateurs de `BILAN_V1`). L'ami joue le même monde ; à son écran de fin, sa carte compare
les deux bilans. Il n'y a pas de serveur : tout le défi tient dans le fragment de l'adresse.

### 10.2 Forme du lien (ADR 0010, point 3 ; `DATA_CONTRACTS.md`, « Hôte »)

```
⟨site⟩/v/7/#/defi/B28-7-0000-01ZB/1⟨bilan en base 32 de Crockford⟩
```

- **Tout est dans le fragment** : le navigateur ne l'envoie ni au serveur ni dans l'en-tête `Referer`.
- Le lien vise `/v/N/`, immuable : l'ami joue le même jeu par construction. La compatibilité entre versions suit
  le tableau de l'ADR 0010, point 3.3.
- **Ce que le joueur voit avant de partager** : le lien codé n'est pas lisible ; l'écran affiche donc, sous le
  lien, ce qu'il contient, **décodé par notre code** : « Ce lien contient le code de partie et 6 chiffres publiés de
  votre année. Il ne contient ni votre famille, ni vos mesures, ni votre nom. » Une case « Joindre mon bilan »,
  cochée par défaut, permet de partager le code seul.
- **N'y figurent jamais** : la famille, la voie, les objectifs, les mesures, le journal, un nom, les événements,
  l'accroche, rien du monde caché.

### 10.3 Ouvrir un lien reçu

1. **Accueil du défi** (ordinateur ou téléphone) : « Un défi sur ce monde ». Il dit ce qui va se passer (« Vous
   jouez le même monde. À la fin, votre carte compare vos deux bilans. ») **sans montrer le bilan annoncé** : il
   n'est montré qu'à l'écran de fin de l'ami, jamais avant (ADR 0010, point 3.4). Puis « Relever le défi »
   (lancement normal, graine imposée) et « Jouer une autre partie ».
2. **Lancement** : la graine est verrouillée et affichée ; famille, objectifs et tutoriel restent au choix.
3. **Pendant la partie** : aucun rappel du défi, aucun compteur.
4. **Écran de fin** : la carte comparée est proposée en premier, la carte seule en second.
5. Lien rejeté (malformé, contrôle faux, version inconnue) : message fixe, **sans reprendre le contenu de l'URL**
   (ADR 0010, point 3.5), puis « Nouvelle partie ».
6. Sur téléphone, si le jeu ne tient pas sur la plateforme : l'accueil mobile propose « M'envoyer ce défi pour jouer
   sur ordinateur », qui partage **la même adresse**, fragment compris (`j1-mobile.md` §6.3).

### 10.4 Carte comparée (maquette 26)

- Même hiérarchie que la carte simple. L'accroche est une accroche de duel (`accroche.duel.*`).
- Le bilan devient un tableau à trois colonnes sur les mêmes 4 indicateurs, **même monde, même date** : « Le
  lien » (bilan annoncé), « Vous », et « Pour vous », qui écrit la différence en mots neutres : « 0,6 point de
  plus », « 0,4 point de moins ». Ni vainqueur, ni score, ni couleur : le jeu n'a pas de score unique et ne décide
  pas qu'une dette plus basse vaut mieux qu'un chômage plus bas (10-vision, « Conditions de victoire » ; ADR 0010,
  point 3.6, première option).
- Sur le même monde et à la même date, la différence des valeurs publiées est exactement la différence des deux
  politiques : la comparaison est honnête sans rien lire du monde caché.
- Ligne « Le lien » de l'issue : « mois 12 atteint » ou « fin de partie en ⟨mois⟩ » (le lien ne porte pas
  d'événement). Les événements de la carte sont ceux de l'ami.
- Accroches de duel, même règle de miroir, sur l'issue ou sur l'écart le plus grand en nombre de seuils. Exemples
  de forme : « Même monde, 0,6 point de chômage d'écart » ; « Même monde : l'un au mois 12, l'autre en février ».
- Mention « bilan annoncé par le lien, non vérifié par le jeu » sous le tableau.
- L'en-tête dit « Même monde, deux bilans ». L'invitation « fais mieux que moi » vit dans le texte prêt à coller,
  que le joueur modifie à son gré.
- Le lien que l'ami partage à son tour porte **son** bilan seulement (pas de chaîne de défis).

## 11. Télémétrie (ADR 0010, point 5)

L'ADR 0010 propose `carte_partagee` (`format`, `moyen` ∈ {`telecharger`, `copier`, `partager`}) et `defi_ouvert`
(`compatible`, `nature`). Proposition d'ajout à l'énumération `moyen` : `copier_texte`, `copier_description` et
`copier_lien`, pour savoir quelle action sert, sans aucun contenu. Le nom d'écran `fin` s'ajoute à l'énumération
d'`ecran`. Revue par `neutralite` et `conformite` (ADR 0007, point 6.4).

## 12. Coût et calendrier

| Élément | Coût | Avant le gel du 15 février |
| --- | --- | --- |
| `modeleCarte`, rendu des deux formats, aperçu, génération anticipée (J1-DIF-3) | M (3 à 4 jours de `dev-interface`) | oui |
| Choix des événements et de l'accroche (§5, §6), tests de symétrie et de déterminisme | S (2 jours) | oui |
| Actions, retours, repli texte, texte alternatif | S (1,5 jour) | oui |
| Fragments (environ 80), relecture de la neutralité | M (`narrative-designer` 2 jours, `neutralite` 1 jour) | oui, s'ils sont commandés avant le 10 janvier |
| A2 : code, lien, bilan annoncé, accueil du défi, carte comparée (J1-DIF-2 et la variante comparée de J1-DIF-3) | M (3 à 4 jours) | oui |
| A2 vérifiée (journal de l'auteur rejoué) | L | non : J2 au plus tôt (ADR 0010, point 3.4) |

Dépendances : faits publics dans `VueJoueur` (§13), `BILAN_V1` (directeur de jeu), polices (`directeur-artistique`,
`conformite`), écran de fin (phase D).

## 13. Besoins envers d'autres agents

| Agent | Besoin |
| --- | --- |
| `directeur-jeu` | Valider les 4 indicateurs de la carte et `BILAN_V1` (§4), la table des priorités (§5.1), l'ordre de l'écran de fin (§7.2) |
| `narrative-designer` | Écrire `content/textes/fin_carte.yaml` selon §5.1, §6 et §10.4 (environ 80 fragments, paires de même registre) |
| `neutralite` | Relire R-C1 à R-C9, les 4 indicateurs, la table des priorités et chaque paire de fragments, **ensemble** ; confirmer que la famille reste hors de la carte (Q2) |
| `architecte` | Liste de **faits publics datés** dans `VueJoueur` (censure, démission, grève, crise, sort du budget, événements à choix), sans quoi le §5.1 n'a pas d'entrée permise ; schéma de `fin_carte.yaml` avec ses longueurs maximales ; ajouts à `moyen` (§11) ; dire si les prévisions peuvent entrer dans la liste fermée pour `publication_hors_bande` (recommandation : plus tard) |
| `dev-interface` | Réalisation (§12) ; tests : même modèle de carte pour un même journal sur Chromium, Firefox et WebKit, paires miroirs, aucune clé de famille ou de levier lue par `partage/` |
| `game-designer-equilibrage` | Seuils de `variation_extreme` et des accroches de variation, mêmes dans les deux sens |
| `designer-evenements` | Champs `priorite_carte` et `famille_carte` dans chaque événement à choix de la démo |
| `directeur-artistique` | Habillage dans les jetons, polices embarquées (ADR 0010, point 2.3) |
| `qa` | Test R-C9 (boîtes englobantes disjointes, dans les marges et les zones sûres, pour chaque état et pour les contenus maximaux) ; une partie rejouée produit le même modèle de carte ; le lien de défi ouvre la bonne version ; aucun contenu d'URL à l'écran |

## 14. Questions

1. **Q1 (`directeur-jeu`, `neutralite`)** : les 4 indicateurs (dette, solde, chômage, inflation) conviennent-ils ?
   Variante : la croissance à la place de l'inflation. La croissance trimestrielle d'un seul trimestre est bruitée ;
   c'est pourquoi je ne la propose pas.
2. **Q2 (`neutralite`, puis l'humain)** : la famille jouée reste hors de la carte (recommandation : elle ferait de
   l'image un marqueur partisan). L'ADR 0010, point 2.2, laisse la décision au directeur de jeu avec l'avis de
   `neutralite`.
3. **Q3 (`directeur-jeu`)** : faut-il montrer les objectifs de lancement atteints (« 2 objectifs sur 3 ») ?
   Recommandation : non dans la démo, ils ne sont pas comparables d'un joueur à l'autre.
4. **Q4 (`marketing`, quand il existera)** : vérifier les zones sûres du format vertical et le texte prêt à coller.
