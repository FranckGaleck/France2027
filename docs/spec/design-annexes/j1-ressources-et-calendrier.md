# Annexe au design du J1 : ressources, calendrier, paire de juillet, règles du budget

- Auteur : `game-designer-systemes` (version du prompt 1), tâche J1-B2
- Date : 2026-12-15
- Statut : proposition. À valider : la paire de juillet par `neutralite`, les règles de procédure (§3, §6) par
  `institutions-fr`, la répartition du gain des objectifs (§5.4) par `directeur-jeu`
- Base : `design.md` révision A6b (§6, §10, §11.5, §12.2, §16), ADR 0003 amendement A4a (points 1, 10 et 14),
  `docs/ux/j1-parcours.md` §8, `docs/ux/j1-tutoriel.md`, `docs/neutralite/revue-phase-a-j1.md` (U3)
- Paramètres : `params/jeu/ressources.yaml`, `params/jeu/calendrier.yaml`, `params/jeu/arbres.yaml`. Contenu :
  `content/textes_prepares/juillet_2027.yaml`

Toutes les valeurs citées sont des règles de jeu de nature `jeu` et de statut `hypothese_de_jeu`. Elles ne
décrivent pas la réalité. Aucune valeur économique ne figure ici : l'enveloppe de juillet est « à sourcer ».

---

## 1. Règles générales des ressources

1. **Entiers.** Les trois ressources sont entières (A4a, point 14). Une composante calculée à partir d'un réel
   (rejet prévu, gain lié à la popularité, distance de ralliement, voix manquantes) est arrondie **une seule
   fois**, par `entier_le_plus_proche`, après la conversion, jamais avant.
2. **Symétrie.** Aucun coût ne dépend du sens d'une mesure, de la voie, de l'arbre d'origine d'un instrument ni
   de la famille du joueur. Un retrait est une mesure : il paie la même chose qu'une adoption.
3. **Ordre dans le pas** (proposition, à confirmer par `architecte` avec l'ordre du point 8 d'A4a) :
   1. débit des prix des commandes validées à l'indice *k* (déjà contrôlés contre les ressources projetées) ;
   2. libération et occupation de la capacité selon les dates ;
   3. gains ponctuels du pas (texte adopté par un vote, objectif atteint sur une publication) ;
   4. gain mensuel, lu sur la popularité du mois simulé, après la mise à jour de l'opinion du pas ;
   5. bornage du capital politique entre plancher et plafond : les gains au-delà du plafond sont perdus.
4. **Aucune boucle qui fabrique du capital (R4).** Le gain d'un texte adopté (2) est inférieur au coût de base
   d'un texte non obligatoire (4). Une censure ne remonte jamais le capital (§6.2). Le gain d'un objectif est
   versé une seule fois par objectif et par partie.

## 2. Capital politique

### 2.1 Valeurs fixes

| Élément | Valeur | Paramètre |
| --- | --- | --- |
| Départ, plafond, plancher | 60, 100, 0 | `jeu.capital_politique.depart`, `.plafond`, `.plancher` |
| Gain mensuel, bornes | −1 à +4 | `.gain_mensuel_min`, `.gain_mensuel_max` |
| Texte adopté par un vote | +2 | `.gain_texte_adopte` |
| Objectifs atteints | 10 répartis (§5.4) | `.gain_objectifs_total` |
| Base : texte ordinaire, rectificatif, budgétaire | 4, 4, 0 | `.cout_texte_ordinaire_base`, `.cout_texte_rectificatif_base`, `.cout_texte_budgetaire_base` |
| Plafond du rejet prévu : texte, décret | 20, 8 | `.rejet_prevu_plafond_texte`, `.rejet_prevu_plafond_decret` |
| Ralliement d'un groupe | 3 à 8 | `.ralliement_base`, `.ralliement_plafond` |
| 49.3 | 12 à 20 | `.cout_49_3_base`, `.cout_49_3_plafond` |
| Session extraordinaire | 5 | `.cout_session_extraordinaire` |
| Nœud : racine, intermédiaire, profond | 8, 12, 18 | `.cout_noeud_racine`, `.cout_noeud_intermediaire`, `.cout_noeud_profond` |
| Après une censure adoptée | min(capital, 20) | `.plafond_apres_censure` |
| Étude | 0 | `jeu.etudes.cout_capital_politique` (JEU-001, econometre) |

Le texte rectificatif est nouveau par rapport au design. Il sert au texte de juillet et au texte rectificatif
de la crise K1. Il n'est pas obligatoire, donc il paie le coût de base d'un texte ordinaire.

### 2.2 Composante de rejet prévu (forme ; valeurs par `politologue`)

Pour toute mesure : `rejet = entier_le_plus_proche(P × f(r))`, où :

- *r* est la médiane, sur les 30 membres, de la part de perte pondérée (design §6.1, étapes 1 et 2, `POL-`) ;
- *P* vaut 20 pour un texte et 8 pour une option de décret ;
- *f* est une fonction croissante, commune à toutes les mesures, avec f(0) = 0 et des valeurs dans [0, 1].

La forme retenue est linéaire avec saturation : `f(r) = min(1, r / r_sat)`. C'est aussi celle que propose
POL-001 (en cours, non validée), avec `r_sat` = 0,5. Le paramètre `jeu.capital_politique.rejet_prevu_saturation`
(nature `jeu`, unité `part`) **n'est pas inscrit** : il le sera quand POL-001 sera validée, puis
`game-designer-equilibrage` l'ajustera. Pour un texte de plusieurs leviers, *r* porte sur le texte entier, pas
sur la somme des leviers.

### 2.3 Gain mensuel

`gain = entier_le_plus_proche(g(popularité))`, où *g* est une fonction croissante à valeurs dans [−1, 4]. Forme
de POL-002 (en cours, non validée) : linéaire entre `p_bas` et `p_haut` sur la popularité **publiée**, constante
en dehors. POL-002 propose `p_bas` = 0,20 et `p_haut` = 0,60. Ces deux bornes
(`jeu.capital_politique.gain_popularite_basse`, `.gain_popularite_haute`, unité `part`) ne sont pas inscrites
avant la validation de la fiche. Cible : 15 à 40 points par an (design §6.1), à vérifier par les robots (R5).

### 2.4 Ralliement et 49.3

- **Ralliement** : `3 + entier_le_plus_proche(5 × d)`, où *d* ∈ [0, 1] est la distance normalisée entre le
  texte et les positions du groupe (modèle `POL-`). La même conversion vaut pour tout groupe et tout sens.
- **49.3** : `12 + entier_le_plus_proche(8 × v)`, où *v* ∈ [0, 1] est l'écart normalisé entre la majorité et le
  décompte prévu médian (0 si le décompte atteint la majorité). La normalisation est fixée par `politologue`. Le
  risque de censure est affiché à part : ce n'est pas un coût.

### 2.5 Ce qui n'est pas dans `params/jeu/`

Le design (§12.2) place dans `params/jeu/` la hausse de l'**indice d'instabilité** après une censure. Or cet
indice entre dans le taux souverain (`20-modele-economique.md`, prime de risque). Par la règle de lecture du
design, sa hausse est donc un paramètre du **registre**, de nature `monde`, à inscrire par `politologue` ou
`eco-macro` (`POL-` ou `FIN-`). Je ne l'ai pas inscrite. Il en va de même pour la hausse après une loi spéciale
(§6).

### 2.6 Capacité administrative et délais des nœuds

| Élément | Valeur | Paramètre |
| --- | --- | --- |
| Départ ; plafond | 10 ; 16 (= 10 + 2 × 3, contrôle de cohérence) | `jeu.capacite_administrative.depart`, `.plafond` |
| Gain de C3 ou de C4 | +3 chacun ; arrive 12 mois (C3) ou 6 mois (C4) après le déblocage | `.gain_noeud`, `.delai_gain_c3_mois`, `.delai_gain_c4_mois` |
| Occupation : réglage, règle nouvelle, circuit nouveau | 0, 2, 4 | `.occupation_reglage`, `.occupation_regle_nouvelle`, `.occupation_circuit_nouveau` |
| Occupation d'un nœud pendant sa préparation | 1 | `.occupation_noeud_preparation` |
| Mise en œuvre par rang | 3, 6, 9 mois | `.duree_mise_en_oeuvre_{racine,intermediaire,profond}_mois` |
| Préparation d'un nœud par rang | 3, 6, 9 mois | `jeu.arbres.delai_preparation_{racine,intermediaire,profond}_mois` |

Le gain de C3 et de C4 est un seul paramètre : la même capacité par deux chemins (design §8). Si un levier de
base occupait de la capacité, il suivrait la durée d'un nœud racine. Aucun n'en occupe au J1 : tous relèvent du
réglage d'un dispositif existant. Quand une mise en œuvre dépasse la capacité, la mesure attend dans une file,
avec sa date de début affichée (design §6.2).

## 3. Temps parlementaire

### 3.1 Places

| Place | Nombre | Qui l'occupe |
| --- | --- | --- |
| Session ordinaire (octobre à juin) | 2 | Textes ordinaires ; textes rectificatifs déposés hors session extraordinaire |
| Réservée au budget | 1 | Texte budgétaire annuel (octobre à décembre) ; texte budgétaire de reprise (§6) |
| Session extraordinaire (juillet) | 1 | Un texte, ordinaire ou rectificatif ; en juillet 2027, l'un des textes de la paire (§4) |

Un texte occupe sa place de l'indice de dépôt jusqu'à l'indice où son résultat est visible. Un texte
ordinaire ou rectificatif compte au plus 3 leviers (`jeu.parlement.leviers_max_texte`) ; un retrait compte comme
un levier.

### 3.2 Durées

Convention : un texte déposé à l'indice *k* avec une durée *d* est voté au pas (*k* + *d* − 1) → (*k* + *d*).
Son résultat est visible à l'indice *k* + *d*, avec une pause `etape_parlementaire`. Il entre en vigueur au
premier mois qui suit le vote, c'est-à-dire dans la législation de l'indice *k* + *d*. Seule exception : le
texte budgétaire annuel entre en vigueur au 1er janvier.

| Texte | Durée *d* | Paramètre |
| --- | --- | --- |
| Ordinaire | 2 mois + 1 par levier au-delà du premier : 2, 3 ou 4 mois | `jeu.parlement.duree_texte_ordinaire_base_mois`, `.duree_par_levier_supplementaire_mois` |
| Rectificatif (dont juillet) | 1 mois | `jeu.parlement.duree_texte_rectificatif_mois` |
| Budgétaire annuel | Dépôt en octobre, vote ou 49.3 en décembre | `jeu.calendrier.texte_budgetaire_mois_depot`, `_mois_vote` |
| Budgétaire de reprise (§6) | 2 mois | `jeu.parlement.duree_texte_budgetaire_reprise_mois` |

- Seuls les **mois de séance** comptent dans la durée : la session ordinaire et le mois de juillet, pour le
  seul texte placé dans la session extraordinaire. Une navette en cours en juin est suspendue de juillet à
  septembre, puis reprend en octobre.
- **Pourquoi la durée suit le nombre de leviers.** Le design donne « 2 à 4 mois » sans dire ce qui en décide.
  Un choix libre de la procédure accélérée serait toujours fait : ce serait un choix dominé. La règle
  proposée crée un arbitrage. Un texte large passe plus lentement. Plusieurs petits textes coûtent plusieurs
  coûts de base et plusieurs places, ce qui limite aussi l'abus « découper une mesure impopulaire ».

### 3.3 Session extraordinaire

- Elle s'ouvre seulement en juillet (`jeu.calendrier.mois_session_extraordinaire` = 7) et coûte 5. Le droit
  (article 29) est plus large : c'est une simplification du J1, signalée à `institutions-fr`. Conséquence :
  aucun texte n'est en séance en août et en septembre.
- **Proposition de commande** (à trancher par `architecte`) : la session n'est pas une commande séparée. Son
  coût entre dans le prix du dépôt du premier texte de juillet : `base` = 5 + 4, détaillé dans le bandeau. Le
  joueur ne peut donc pas payer une session sans texte, et le bandeau de la maquette 21 reste unique (coût
  affiché = coût payé). Si deux commandes sont préférées, le refus `HORS_CALENDRIER` s'applique au dépôt hors
  session ouverte.

## 4. Paire de textes de juillet (proposition pour `neutralite`)

### 4.1 Les deux textes

| | A | B |
| --- | --- | --- |
| Intitulé | « Allègements de cotisations patronales près du SMIC : hausse de ⟨E⟩ par an » | « Investissement public : hausse de ⟨E⟩ par an » |
| Levier (design §10.1) | Allègements de cotisations patronales | Investissement public |
| Ce que le texte change | Une recette en moins (prélèvement sur le travail près du SMIC) | Une dépense en plus (capital public) |
| Fiche | `TRA-` (bloc J1-C1) | `MAC-` (bloc J1-C1) |

Propriétés **communes**, aucune propre à un texte :

- même enveloppe *E* (effet mécanique avant comportements, en euros par an, en année pleine) ; *E* est à
  sourcer par `eco-macro` et `eco-travail` ;
- même financement (la dette), même nature (texte rectificatif), même session, un seul levier chacun ;
- même occupation de la capacité (0 : réglage d'un dispositif existant) ;
- même coût de base (5 + 4), même conversion du rejet prévu ;
- aucun des deux ne touche un élément du design §11.4 ;
- intitulés de même forme « ⟨levier⟩ : ⟨sens⟩ ⟨montant⟩ » (U3). Les noms de levier sont ceux de l'atelier
  (§10.1), le mot de sens est le même (« hausse ») et il n'y a aucun verbe de valeur ;
- valeur préréglée = *E*. Dans l'atelier, le joueur peut régler la valeur dans les deux sens, sans ajouter de
  levier. En session extraordinaire, l'ordre du jour est fixé par le décret de convocation : seule la valeur
  change, pas l'objet du texte.

Ce que la paire oppose : une baisse de prélèvement contre une hausse de dépense, de même taille et de même
financement. Le moteur seul dira, selon le monde caché, laquelle porte quoi (emploi, prix, demande, capital
public, dette). Le texte rectificatif suit les règles communes ; aucune ne change pour le tutoriel.

**Contrôle (test à écrire avec les fiches).** Sur l'état de départ, |rejet prévu A − rejet prévu B| ≤ 2 points,
et les deux effets mécaniques égalent *E* au quantum près. En cas d'échec, la paire revient à
`game-designer-systemes` et `neutralite`. On ne corrige jamais le coût d'un seul des deux textes.

**Point à surveiller.** Les deux textes sont financés par la dette et n'ont pas de perdant mécanique. Leur rejet
prévu sera donc proche de 0. C'est l'abus « financer par le déficit » que `testeur-de-jeu` doit tester dans les
deux sens. Le tutoriel montre où ce financement apparaît (T2.5 : dette, prime de risque).

**Variante écartée** : une hausse de dépense financée par un impôt, contre une baisse d'impôt financée par une
économie. Les deux textes auraient des perdants, le rejet prévu serait difficile à égaliser à 2 points près, et
la paire serait trop lourde pour le mois 2.

### 4.2 Ordre d'affichage (U3)

- Graine paire : ordre croissant de `cle_ordre` (A puis B). Graine impaire : ordre décroissant (B puis A).
- `cle_ordre` est une clé ASCII fixe (`allegements_cotisations_patronales`, `investissement_public`), qui
  reproduit l'ordre alphabétique des intitulés. Le moteur ne dépend ainsi d'aucune collation locale
  (déterminisme). Le moteur rend la paire dans cet ordre, et le fichier de session le note.
- Repli, si la parité ne peut pas être livrée en phase B : ordre croissant pour toutes les graines.
- « Ne rien déposer cette session » est un choix de même rang, placé après les deux cartes.

### 4.3 Quand le texte de juillet est-il voté ?

Il est déposé en juillet 2027 (indice 1) et voté au pas juillet → août. Le résultat s'affiche au premier écran
d'**août** (indice 2), avec la pause `etape_parlementaire`. Le texte entre en vigueur en août : il compte pour
deux tiers du 3e trimestre (A4a, point 2).

- En juillet, après le dépôt, le joueur voit le décompte prévu (T2.7). Il peut rallier un groupe ou, comme pour
  tout texte financier, recourir au 49.3, aux conditions communes. Comme le texte dure 1 mois, aucune demande de
  groupe n'apparaît : les demandes arrivent en novembre (T6.1).
- Un texte rejeté libère sa place. Le capital payé au dépôt n'est pas rendu. Un texte adopté par un vote
  rapporte 2.
- **Conséquence pour `ux-designer`** : août gagne une pause `etape_parlementaire` (le résultat du vote). La
  table du §3.2 de `j1-parcours.md` est à compléter. La sortie « Jusqu'au prochain événement » d'août atterrit
  toujours en septembre.

## 5. Objectifs de lancement : forme et seuils

### 5.1 Liste

La liste reprend `playtest/criteres.yaml` (`objectifs_communs`) : dette, pauvreté, inégalités, revenu médian,
plein emploi. « Être réélu » est indisponible au J1. Le joueur en déclare 1 ou 2 (`jeu.objectifs.nombre_max`),
comme les robots.

### 5.2 Forme commune

> **Objectif** *i* : variation de l'indicateur *Xᵢ* entre sa **valeur de référence** et sa **valeur mesurée**,
> dans le sens *sᵢ* de la liste commune, au moins égale au seuil *Sᵢ*.

- **Valeur de référence** : dernière valeur publiée de *Xᵢ* à l'indice 0 (pour un indicateur trimestriel, le
  1er trimestre 2027 du scénario).
- **Valeur mesurée** : dernière valeur publiée de *Xᵢ* à la date de mesure, selon le calendrier de publication
  de l'indicateur (JEU-001). C'est **toujours une valeur publiée**, jamais une valeur du monde caché non
  publiée : l'objectif ne révèle rien.
- **Unités** : variation en points pour une part (dette en points de PIB, taux de pauvreté, indicateur
  d'inégalités, taux d'emploi ou de chômage selon la variable retenue par `criteres.yaml`), variation en
  pourcentage réel pour le revenu médian.
- **Échéance** : fin de partie (indice 36), ou date de la défaite.

### 5.3 Seuils

Ils ne sont pas inscrits. La règle proposée, à appliquer par `game-designer-equilibrage` lors de la campagne de
calibrage, sur des graines disjointes des graines d'évaluation (comme le prévoit `criteres.yaml`) :

> *Sᵢ* est la valeur que le robot « statu quo » atteint au mois 36 dans une part *q* des graines de calibrage.
> *q* est **la même pour tous les objectifs**.

Ainsi, chaque objectif est aussi difficile à atteindre en ne faisant rien, et aucun n'est plus facile par
construction. Il faut une *q* basse (par exemple de l'ordre de 0,2, à fixer) pour que R2 (20 à 70 % de
réussite par robot de voie) reste atteignable sans être garanti. Les seuils sont publiés dans `params/jeu/`
(`jeu.objectifs.<id>.seuil`) et dans `criteres.yaml` avant la campagne d'évaluation, et affichés au lancement.

### 5.4 Gain et états

- **Gain** : la première fois qu'un objectif déclaré est atteint sur une valeur publiée, il rapporte
  `10 / n`, *n* étant le nombre d'objectifs déclarés (10 pour un objectif, 5 chacun pour deux), une seule fois
  par partie. Raison : avec +10 par objectif comme dans le design, déclarer tous les objectifs serait un choix
  dominant. **À valider par `directeur-jeu`.**
- **États au bilan d'étape (indice 12)** : « atteint à ce jour » si la valeur publiée franchit déjà le seuil ;
  sinon, « en cours », avec la projection des conseillers au mois 36 (médiane et bande). **Jamais « manqué »
  au mois 12.** Un jalon intermédiaire, par exemple un tiers du chemin à 12 mois, favoriserait les politiques
  à effet rapide au détriment de celles dont l'effet est tardif (design §9.1, « pari sur la durée ») : ce
  serait une asymétrie par construction. Cela répond à la question 7 de `j1-parcours.md` §8, côté règle.
- **États en fin de partie** : « atteint » ou « manqué », sur la valeur publiée à l'indice 36. Une défaite rend
  « manqué » tout objectif non atteint à sa date.

## 6. Budget non déposé, rejeté ou tombé par une censure

Le précédent réel est celui de décembre 2024 : censure du gouvernement, loi spéciale, puis budget adopté en
février 2025. La règle de procédure est à confirmer par `institutions-fr`.

### 6.1 Budget non déposé en octobre, ou rejeté en décembre

- Le dépôt n'est possible qu'à l'indice d'octobre. Au-delà, il est refusé avec `HORS_CALENDRIER`.
- Sans texte budgétaire adopté en décembre, une **loi spéciale** s'applique au 1er janvier. La législation reste
  celle en vigueur (aucune mesure nouvelle), et c'est le moteur qui calcule la base « à règles inchangées ».
  Aucune pénalité de capital politique ne s'y ajoute : la loi spéciale n'impose de perte à personne. Ses effets
  passent par le moteur : l'indice d'instabilité (paramètre du registre, §2.5) et l'opinion.
- **Texte budgétaire de reprise** : il est possible à partir de janvier. Il suit les mêmes règles que le budget
  annuel (même atelier, coût de base 0, place réservée), dure 2 mois, et ses mesures entrent en vigueur au mois
  qui suit son adoption, sans effet rétroactif. S'il est rejeté, la loi spéciale reste en vigueur et une
  nouvelle reprise reste possible.
- **Dialogue de confirmation** (§3.3, point 4 de `j1-parcours.md`) : « Sans texte budgétaire adopté en
  décembre, une loi spéciale reconduit au 1er janvier la législation en vigueur. Un texte de reprise pourra être
  déposé à partir de janvier. »

### 6.2 Censure adoptée en décembre (après un 49.3)

- Le texte tombe. Un nouveau gouvernement est nommé (le joueur reste l'exécutif ; ce n'est pas une défaite).
- Le capital politique devient min(capital, 20). La censure ne le remonte jamais.
- Aucun dépôt n'est possible le mois suivant : la reprise budgétaire est donc possible à partir de février.
- La loi spéciale s'applique au 1er janvier, comme au §6.1.
- L'indice d'instabilité monte : c'est un paramètre du registre (§2.5).
- La même règle vaut pour une censure à un autre moment (texte de juillet, texte rectificatif). Seule la loi
  spéciale est propre au texte budgétaire.

## 7. Le décret de novembre : D2, point d'indice de la fonction publique

- **Choix** : D2, une fois par an, en novembre (`jeu.calendrier.decret_point_indice_mois` = 11), effet au
  1er janvier suivant.
- **Options** (design §10.2) : gel ; indexation partielle sur les prix ; indexation sur les prix ;
  revalorisation au-delà des prix. Elles s'affichent dans cet ordre, sans option présélectionnée. Juridiquement,
  sans décret, la valeur du point ne change pas : le gel est l'état de droit. Le « maintien » en termes réels
  est l'indexation sur les prix. Cette asymétrie (deux options en dessous, une au-dessus) vient du design, que
  `neutralite` a relu ; elle est à écrire sur la carte comme celle de D1.
- **Pourquoi D2** : c'est une décision de nature réglementaire, propre à un décret. Elle porte sur la dépense de
  l'année que le texte budgétaire en examen finance, ce qui fait le lien avec novembre. Elle n'encombre ni
  octobre (le mois le plus dense) ni décembre (vote et D1). Ses options sont de part et d'autre du maintien. Sa
  fiche est voisine du levier « emploi public » (bloc J1-C2). La date réelle des revalorisations varie selon les
  années : novembre est une simplification de jeu, à signaler à `institutions-fr`.
- **Repli**, si la fiche « rémunération par agent » (`TRA-` ou `FIN-`, `nouvelle`) n'est pas validée à temps :
  D4 (règles de crédit immobilier, `LOG-`, `prévue`), avec trois options (durcir, maintenir, assouplir), au même
  mois.
- **Pour `ux-designer`** : T6.2 dit « Trois options, trois bandeaux ». D2 en a quatre. Écrire plutôt
  « Plusieurs options, un bandeau chacune » : la question ne dépend plus de la carte retenue.
- Le calendrier des autres décrets (semestriels ou annuels, dont des cartes en février, mars ou mai, mois à
  risque pour P8) relève de la phase D.

## 8. Questions à relayer

**`institutions-fr`**

1. Texte de juillet et texte de crise sous forme de « texte rectificatif » (loi de finances rectificative,
   éventuellement unifiée avec celle de la Sécurité sociale comme le texte budgétaire) : est-ce acceptable ? La
   durée d'un mois est-elle un ordre de grandeur défendable ?
2. Session extraordinaire seulement en juillet ; ordre du jour limité à l'objet du texte, valeur modifiable.
3. Dépôt du texte budgétaire en octobre seulement ; vote en décembre ; ce qui doit vivre dans
   `rules/institutions/` plutôt que dans `params/jeu/calendrier.yaml`.
4. Loi spéciale et texte de reprise (§6) : reconduction de la législation en vigueur, absence de
   rétroactivité, durée de 2 mois. Ordonnances après 70 jours : renvoyées au J3 ?
5. Point d'indice : forme (décret) et simplification de la date (novembre, effet au 1er janvier).
6. Censure : nouveau gouvernement, aucun dépôt le mois suivant.

**`politologue`** (fiches `POL-`) : paramètre de forme `r_sat` de la conversion du rejet prévu (§2.2) ; fonction
popularité → gain dans [−1, 4] (§2.3) ; normalisation de la distance de ralliement et des voix manquantes du 49.3
(§2.4) ; hausse de l'indice d'instabilité après une censure ou une loi spéciale, au registre (§2.5, avec
`eco-macro`).

**`eco-macro` et `eco-travail`** : enveloppe *E* sourcée et commune aux deux textes de juillet. **`eco-fiscalite`** :
la base « à règles inchangées » inclut-elle l'indexation du barème et des seuils (décision annuelle de la loi
de finances), et que fait la loi spéciale de ces indexations ?

**`architecte`** : ordre des ressources dans le pas (§1.3) ; session extraordinaire comprise dans le prix du
dépôt (§3.3) ; règle d'ordre U3 et `cle_ordre` (§4.2) ; schéma pour `content/textes_prepares/`.

**`directeur-jeu`** : répartition du gain des objectifs et plafond de 2 objectifs (§5.4) ; « manqué » jamais
au mois 12 ; durée d'un texte ordinaire selon son nombre de leviers (§3.2).

**`game-designer-equilibrage`** : *q* commun pour les seuils des objectifs (§5.3) ; valeur après censure (20).

---

## 9. Revue du directeur de jeu

- Auteur : `directeur-jeu` (version du prompt 1), tâche J1-DJ-B2. Date : 2026-12-15.
- Relu : cette annexe ; `params/jeu/ressources.yaml`, `calendrier.yaml` et `arbres.yaml` (non commités) ;
  `design.md` révision A6b ; `playtest/criteres.yaml` v2 ; `j1-revue-institutions.md` (institutions-fr) ;
  ADR 0004, partie 3, points 11 (le plaisir prime quand il diverge du réalisme) et 12 (le joueur est le
  Président) ; fiches POL-001 et POL-002 (brouillons), pour la popularité et la conversion du rejet.
- Intention : vérifier que les trois ressources créent des choix pendant la première année, sans choix dominant
  et sans impasse, et que les règles de crise budgétaire restent lisibles et justes pour le joueur.

Les trajectoires chiffrées ci-dessous sont des **exemples calculés à la main** avec les valeurs de l'annexe et
les valeurs centrales de POL-001 et POL-002. Ce ne sont pas des cibles : les robots trancheront.

### 9.1 Ce qui est amusant, ce qui est pénible

**Amusant, à garder.**

- La paire de juillet : un vrai choix dès le mois 2, avec un coût connu et un résultat qui tombe en août.
- La durée d'un texte qui dépend de son nombre de leviers (§3.2). Un texte large passe plus lentement ; plusieurs
  petits textes coûtent plusieurs coûts de base. C'est un arbitrage lisible, et il remplace une procédure
  accélérée qu'on aurait toujours choisie.
- L'état de grâce (POL-002), qui s'use : il pousse à agir tôt, et c'est une tension juste.
- Le 49.3 cher, avec son risque de censure affiché, contre le ralliement des groupes. Le +2 n'est versé que pour
  un texte adopté par un vote : construire une majorité est récompensé, forcer la procédure ne l'est pas.
- Le coût de la session extraordinaire compris dans le prix du dépôt (§3.3) : un seul bandeau, coût affiché =
  coût payé.

**Pénible, à corriger.**

- **Un capital qui gèle.** Le joueur qui force son budget par un 49.3 en décembre sort de la saison avec 0 à
  15 points. Avec la conversion de POL-002 (`p_bas` = 0,20, `p_haut` = 0,60), il gagne environ +1 par mois à la
  popularité de long terme centrale (0,35) et 0 en dessous d'environ 0,30. Or 0,25 à 0,35 est la plage la plus
  probable après l'état de grâce. Résultat : aucun texte possible avant le printemps, et des mois 9, 10 et 12
  sans action. C'est le risque principal pour P8 (au plus 1 temps mort sur les mois 8 à 12) et pour P1.
- **Une capacité qui ne contraint rien.** Au départ, elle vaut 10. Les 12 leviers en occupent 0 et un nœud en
  préparation en occupe 1. Pendant la première année, la jauge reste donc presque vide. Sur 3 ans, elle ne
  dépasse 10 que si le joueur cumule les nœuds profonds d'une voie avec C6, au cours de la troisième année.
  Conséquences : le tutoriel présente en septembre une ressource qui ne pèse rien, et C3 ou C4 coûtent 8 points
  pour un gain presque jamais utilisé. C'est un piège pour le joueur et un risque pour R6.
- **Le texte rectificatif domine le texte ordinaire.** Il coûte le même prix de base (4), dure 1 mois au lieu de
  2 à 4 et peut porter 3 leviers. Selon institutions-fr, ligne 1d, le 49.3 y est en outre sans limite, alors
  qu'il est limité à un par session pour un texte ordinaire. Dès lors que les dépôts en session ordinaire sont
  permis (§3.1), le joueur passe tout levier budgétaire par un rectificatif. Cela vide l'arbitrage du §3.2 et
  dilue la saison budgétaire, qui est le temps fort de l'année.

### 9.2 Question 1 : objectifs de lancement (§5.4)

**Accepté** : au plus 2 objectifs, un gain total de 10 réparti (10 pour un objectif, 5 chacun pour deux), versé
une seule fois par objectif.

Raison : le gain maximal est le même quel que soit le nombre d'objectifs. Déclarer un objectif est un pari
concentré ; en déclarer deux est une couverture, qui rapporte moins si un seul est atteint. Pour les robots,
deux objectifs rendent aussi la réussite plus difficile (R2 : tous les objectifs atteints). Aucune option ne
domine. Le gain arrive souvent tard (les seuils sont calés au mois 36) : il reste secondaire, et c'est voulu.
L'objectif sert d'abord à dire ce que le joueur veut faire (P2, Q-B3), puis à lire le bilan.

J'accepte aussi : « manqué » n'est jamais affiché au mois 12 ; le seuil commun *q* est fixé à partir du robot
« statu quo » (§5.3).

Conditions d'affichage, au lancement et au bilan :

1. Au lancement, sans formule : « Un objectif : 10 points de capital politique s'il est atteint. Deux
   objectifs : 5 chacun. » Le seuil de chaque objectif est affiché, avec la part des mondes de calibrage où le
   statu quo l'atteint (« sans rien changer, ce seuil est atteint dans environ 1 monde sur 5 »). C'est une
   information sur la règle, pas sur le monde caché.
2. Un objectif atteint puis perdu est affiché « atteint en ⟨mois⟩, repassé sous le seuil en ⟨mois⟩ ». Le gain
   reste acquis ; l'état de fin de partie se lit à l'indice 36.
3. `design.md` §6.1 (« +10 par objectif ») sera mis à jour par le directeur de jeu dans sa prochaine révision.

### 9.3 Question 2 : ordres de grandeur des ressources

**Exemple de première année** (joueur qui suit le tutoriel ; gain mensuel de 3, puis 2, puis 1 selon POL-002) :

| Mois | Dépense | Capital en fin de mois |
| --- | --- | --- |
| Juin | — | 63 |
| Juillet | Texte de la paire : 5 + 4 + rejet ≈ 0 | 57 |
| Août | Vote : +2 ; étude : 0 | 61 |
| Septembre | Nœud racine : 8 | 55 |
| Octobre | Budget : rejet ≈ 10 | 47 |
| Novembre | Deux ralliements ≈ 10 ; D2 ≈ 3 | 36 |
| Décembre | Vote (+2) **ou** 49.3 ≈ 16 ; D1 ≈ 3 | 36 **ou** 18 |
| Janvier à mai | Texte ≈ 4 + 8 ; second nœud 8 à 12 ; gain ≈ 1 par mois | De 36 : tout est possible. De 18 : un choix entre le texte et le nœud, puis un gel si la popularité est basse |

**Capital politique**

- **Départ 60, plafond 100, coûts des textes, des nœuds et du 49.3 : acceptés.** La rareté arrive là où elle doit
  arriver : à la fin de la saison budgétaire, pour qui a forcé la procédure. Il faut choisir entre le texte et
  le second nœud, ce qui sert P9 et P10. Ni le ralliement ni le 49.3 ne domine : le ralliement est moins cher,
  mais il faut des groupes proches.
- **Orientation 1, la plus importante** (`game-designer-equilibrage`, avec `politologue`) : caler la conversion
  popularité → gain sur la **distribution de popularité simulée**, pas sur des seuils fixés à l'avance.
  - Cibles : environ +2 par mois à `p_∞` centrale ; +1 au bas de la fourchette de `p_∞` ; +4 pendant l'état de
    grâce.
  - Un gain nul ou négatif doit être réservé aux états de popularité les plus bas : par exemple, le dixième le
    plus bas des mois du robot « statu quo ».
  - Sinon, la cible de 15 à 40 points par an n'est pas tenue après la première année : avec les valeurs
    centrales, on obtient environ 12 points par an.
- **Orientation 2 : signal à ajouter aux robots** (nouvelle version de `criteres.yaml`, signal sans seuil) :
  « nombre de mois consécutifs où le capital est inférieur au coût de base d'un texte ». Si sa médiane dépasse
  3 mois, il faut corriger la conversion du gain. On ne touche pas aux coûts, et on n'ajoute aucun bonus.
- **Orientation 3 : vérifier P9a avant les testeurs.** Il faut qu'un joueur bloqué au moins une fois sur les mois
  1 à 12 soit le cas normal. Pour le vérifier, un robot « suiveur du tutoriel » joue sans 49.3. S'il n'est jamais
  bloqué, on baisse le stock de départ (vers 50) plutôt que les coûts : le joueur ne lit le stock qu'une fois,
  alors qu'il lit les coûts chaque mois.

**Capacité administrative**

- **Orientation 4** : prendre **6** comme hypothèse de départ pour la campagne de robots, avec un plafond de 12
  (les gains de C3 et de C4 restent à +3). L'objectif : un joueur engagé dans une voie, quelle qu'elle soit,
  doit rencontrer une file d'attente pendant la deuxième année.
  - Avec 6, l'écart publié du §9.4 du design (8 points de mise en œuvre contre 4) pèse davantage. R1 et R2 par
    voie diront s'il faut changer l'échelle commune (0, 2, 4). On ne change jamais un nœud.
  - Une file d'attente n'est pas un blocage : P9 ne la voit pas. Il faut donc ajouter un signal aux robots :
    nombre de mois avec une file d'attente, par voie.
- Tutoriel (`ux-designer`) : en septembre, ne pas présenter la capacité comme rare. La présenter comme « ce qui
  limitera vos réformes de structure », avec la file d'attente montrée sur un exemple.

**Temps parlementaire**

- **2 places : accepté.** Elles limitent l'empilement de petits textes peu coûteux, ce qui est leur rôle. Le
  bandeau donne la date du vote en tenant compte de la pause d'été.
- **À corriger, voir la correction 1 du §9.6** : la règle du texte rectificatif.
- **À ajouter**, d'après institutions-fr : un seul 49.3 par session pour un texte qui n'est pas financier. Le
  bandeau l'écrit ainsi : « Il reste un 49.3 pour un texte ordinaire cette session. » La règle crée une décision
  sans alourdir le jeu.

### 9.4 Question 3 : loi spéciale et censure (§6)

**Loi spéciale sans pénalité de capital : accepté.** C'est juste : aucune perte n'est imposée, et les effets
passent par le moteur. C'est aussi lisible : la législation est reconduite et une reprise reste possible.

Conditions :

1. **Ne pas déposer** un budget et **déposer un budget sans aucune modification** doivent produire exactement
   la même législation. Selon institutions-fr (ligne 4b), c'est la base sans indexation. Si les deux
   différaient, l'une des deux voies serait une mesure gratuite. Un test doit le vérifier.
2. Le dialogue de confirmation dit toutes les conséquences, sans formule :
   - « budget de l'État » ;
   - la phrase « Simplification de jeu » d'institutions-fr ;
   - la hausse de l'indice d'instabilité et son effet sur la prime de risque. Sans cette mention, la seule
     conséquence chiffrée serait invisible (P5).
3. Le texte de reprise s'ouvre sur le texte tombé, conservé comme brouillon : seule sa prévision est périmée. Le
   joueur ne recompose pas son budget.

**Censure : capital ramené à min(capital, 20), jamais relevé, reprise en février : accepté.** La règle « jamais
relevé » empêche de provoquer une censure pour regagner du capital (R4). Le joueur reste Président (ADR 0004,
point 12) : la censure coûte cher, mais elle ne termine pas la partie.

Conditions :

4. Le bandeau du 49.3 affiche ce qui se passera si la censure est adoptée, avec les chiffres du joueur : « Si la
   censure est adoptée : texte rejeté, nouveau gouvernement, capital ramené à 20 (vous en aurez ⟨N⟩ après le
   49.3), aucun dépôt le mois suivant (formation du Gouvernement), instabilité en hausse. » Sans cette ligne, la
   censure sera vécue comme une surprise injuste (P5, P6). Avec elle, dépenser son capital avant le vote devient
   une anticipation légitime, et elle est lisible.
5. Une censure de juillet bloque août, mois où aucun dépôt n'est possible de toute façon. J'accepte cette
   inégalité : une règle simple vaut mieux qu'une règle juste dans tous les cas. À noter dans l'infobulle.
6. Rythme : après une censure en décembre, janvier apporte des résultats, février le dépôt de la reprise, mars
   les demandes et avril le vote. Ces mois ont donc du contenu, et la règle sert P8 au lieu de lui nuire.

### 9.5 Question 4 : décret de novembre

**D2 (point d'indice) : accepté.** Il ne charge ni octobre ni décembre. Il est relié au budget en examen et au
levier « emploi public ». Il donne à un segment identifiable (les agents publics) un gain ou une perte lisible.
Ses options sont de part et d'autre du maintien en termes réels. Deux cartes de salaires en deux mois (D2 puis
D1) visent deux publics différents : ce n'est pas une répétition.

Conditions :

- la carte indique quelle option correspond à « sans décret » (le gel, état de droit) ;
- la carte porte la phrase « Simplification de jeu » d'institutions-fr (dans la réalité, la revalorisation a
  plutôt lieu en juillet) ;
- T6.2 est rédigé sans dépendre de la carte (§7).

**Repli sur D4 : accepté.** Si D4 est semestriel, sa seconde occurrence devrait tomber en mai, un mois à risque
pour P8. Le calendrier des décrets est à fixer en phase D.

### 9.6 Verdict

**À CORRIGER.** Corrections demandées à `game-designer-systemes` dans cette annexe et dans `params/jeu/` :

1. **Texte rectificatif.** En session ordinaire, il suit la règle de durée du texte ordinaire (2 mois, plus 1
   par levier au-delà du premier). La durée d'un mois ne vaut qu'en session extraordinaire de juillet et pendant
   le compte à rebours d'une crise K1.
   - **Simplification proposée** (ADR 0004, point 11) : un seul atelier, « texte de loi ». S'il ne contient que
     des leviers financiers, c'est une loi de finances rectificative : 49.3 sans limite, d'après institutions-fr.
     S'il contient un instrument qui demande un texte ordinaire, c'est un texte ordinaire : un seul 49.3 par
     session. Le type est calculé et affiché ; le joueur n'a qu'une règle à apprendre.
   - Sans cette correction, le §3.2 et la saison budgétaire perdent leur sens.
   - La correction garde aussi un texte possible de janvier à mai pour les deux voies : avant SD5, la voie
     sociale-démocrate n'a aucun instrument qui demande un texte ordinaire.
2. **49.3.** Ajouter au §2.4 et au §3 la limite d'un 49.3 par session pour un texte non financier, avec la
   phrase du bandeau.
3. **§6.1.** Écrire l'identité « non-dépôt = budget déposé sans modification », et le test qui la vérifie.
   Compléter le dialogue (« budget de l'État », instabilité, phrase « Simplification de jeu »). Préciser que la
   reprise s'ouvre sur le brouillon du texte tombé.
4. **§6.2.** Écrire la ligne conditionnelle du bandeau du 49.3 (condition 4).
5. **§5.4.** Écrire les règles d'affichage des conditions 1 et 2 du §9.2.

Orientations pour `game-designer-equilibrage` (n'empêchent pas la suite de la tranche ; à traiter avant la
campagne de robots) : orientations 1 à 4 du §9.3, avec les signaux à ajouter dans une nouvelle version de
`criteres.yaml`.

Décisions acceptées sans changement :

- objectifs (10 répartis, 2 au plus) ;
- « manqué » jamais au mois 12 ;
- durée d'un texte selon son nombre de leviers ;
- session extraordinaire comprise dans le prix du dépôt ;
- loi spéciale sans pénalité de capital ;
- min(capital, 20) après une censure ;
- D2 en novembre, avec repli sur D4 ;
- les 2 places ;
- les valeurs de `arbres.yaml` et de `calendrier.yaml`.
