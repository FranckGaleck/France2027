# Annexe au design du J1 : ressources, calendrier, paire de juillet, règles du budget

- Auteur : `game-designer-systemes` (version du prompt 1), tâche J1-B2
- Date : 2026-12-15 ; essai 2 le même jour, après la revue du directeur de jeu (§9), la revue de neutralité
  (`docs/neutralite/revue-b2-j1.md`, N1 à N6) et la revue institutionnelle
  (`docs/spec/design-annexes/j1-revue-institutions.md` et son addendum)
- Statut : proposition corrigée. À relire : la paire de juillet par `neutralite` (N1 appliquée) ; les points 1 à
  5 du §9.6 par `directeur-jeu`
- Base : `design.md` révision A6b (§6, §10, §11.5, §12.2, §16), ADR 0003 amendement A4a (points 1, 10 et 14),
  ADR 0004, partie 3, points 11 à 13 (le plaisir prime sur le réalisme quand ils divergent ; le joueur est le
  Président ; critère du J1 : finir sa partie et vouloir rejouer), `docs/ux/j1-parcours.md` §8,
  `docs/ux/j1-tutoriel.md`
- Paramètres : `params/jeu/ressources.yaml`, `params/jeu/calendrier.yaml`, `params/jeu/arbres.yaml`. Contenu :
  `content/textes_prepares/juillet_2027.yaml`

Toutes les valeurs citées sont des règles de jeu de nature `jeu` et de statut `hypothese_de_jeu`. Elles ne
décrivent pas la réalité. Aucune valeur économique ne figure ici : l'enveloppe de juillet est « à sourcer ».
Chaque simplification d'une institution porte une infobulle « Simplification de jeu » (ADR 0004, point 11) ; les
phrases sont rassemblées au §7.

---

## 1. Règles générales des ressources

1. **Entiers.** Les trois ressources sont entières (A4a, point 14). Une composante calculée à partir d'un réel
   (rejet prévu, gain lié à la popularité, distance de ralliement, voix manquantes) est arrondie **une seule
   fois**, par `entier_le_plus_proche`, après la conversion, jamais avant.
2. **Symétrie.** Aucun coût ne dépend du sens d'une mesure, de la voie, de l'arbre d'origine d'un instrument ni
   de la famille du joueur. Un retrait est une mesure : il paie la même chose qu'une adoption.
3. **Ordre dans le pas** (proposition, à confirmer par `architecte` avec l'ordre du point 8 d'A4a) :
   1. débit des prix des commandes validées à l'indice *k* (déjà contrôlés contre les ressources projetées) ;
   2. conséquences automatiques du pas (censure, loi spéciale : §6), bornées au plancher, jamais refusées ;
   3. libération et occupation de la capacité selon les dates ;
   4. gains ponctuels du pas (texte adopté par un vote, objectif atteint sur une publication) ;
   5. gain mensuel, lu sur la popularité publiée du mois simulé, après la mise à jour de l'opinion du pas ;
   6. bornage du capital politique entre plancher et plafond : les gains au-delà du plafond sont perdus.
4. **Aucune boucle qui fabrique du capital (R4).** Le gain d'un texte adopté (2) est inférieur au coût de base
   d'un texte de loi (4). Une censure ne remonte jamais le capital (§6.3). Le gain d'un objectif est versé une
   seule fois par objectif et par partie.

## 2. Capital politique et capacité

### 2.1 Valeurs fixes

| Élément | Valeur | Paramètre |
| --- | --- | --- |
| Départ, plafond, plancher | 60, 100, 0 | `jeu.capital_politique.depart`, `.plafond`, `.plancher` |
| Gain mensuel, bornes | −1 à +4 | `.gain_mensuel_min`, `.gain_mensuel_max` |
| Conversion popularité → gain | linéaire de 0,05 à 0,55 de popularité publiée | `.gain_popularite_basse`, `.gain_popularite_haute` |
| Texte adopté par un vote | +2 | `.gain_texte_adopte` |
| Objectifs atteints | 10 répartis (§5.4) | `.gain_objectifs_total` |
| Base : texte de loi (rectificatif ou ordinaire), budget annuel ou de reprise | 4, 0 | `.cout_texte_loi_base`, `.cout_texte_budgetaire_base` |
| Plafond du rejet prévu : texte, décret | 20, 8 | `.rejet_prevu_plafond_texte`, `.rejet_prevu_plafond_decret` |
| Ralliement d'un groupe | 3 à 8 | `.ralliement_base`, `.ralliement_plafond` |
| 49.3 | 12 à 20 ; un par texte ; un par session pour les textes ordinaires (§3.2) | `.cout_49_3_base`, `.cout_49_3_plafond`, `jeu.parlement.recours_49_3_*` |
| Session extraordinaire | 5 | `.cout_session_extraordinaire` |
| Nœud : racine, intermédiaire, profond | 8, 12, 18 | `.cout_noeud_racine`, `.cout_noeud_intermediaire`, `.cout_noeud_profond` |
| Après une censure adoptée | min(capital, 20) | `.plafond_apres_censure` |
| Étude | 0 | `jeu.etudes.cout_capital_politique` (JEU-001, econometre) |

### 2.2 Composante de rejet prévu (forme ; paramètre de forme par `politologue`)

Pour toute mesure : `rejet = entier_le_plus_proche(P × f(r))`, où :

- *r* est la médiane, sur les 30 membres, de la part de perte pondérée (design §6.1, étapes 1 et 2, `POL-`),
  calculée sur l'écart entre la législation que produit la mesure et sa **référence** : la législation en
  vigueur, sauf pour le texte budgétaire annuel et la loi spéciale, dont la référence est la base de référence
  du budget (§6.1) ;
- *P* vaut 20 pour un texte et 8 pour une option de décret ;
- *f* est une fonction croissante, commune à toutes les mesures, avec f(0) = 0 et des valeurs dans [0, 1].

La forme retenue est linéaire avec saturation : `f(r) = min(1, r / r_sat)`. C'est aussi celle que propose
POL-001 (en cours, non validée), avec `r_sat` = 0,5. Le paramètre `jeu.capital_politique.rejet_prevu_saturation`
(nature `jeu`, unité `part`) **n'est pas inscrit** : il le sera quand POL-001 sera validée, puis
`game-designer-equilibrage` l'ajustera. Pour un texte de plusieurs leviers, *r* porte sur le texte entier, pas
sur la somme des leviers.

### 2.3 Gain mensuel

`gain = entier_le_plus_proche(−1 + 5 × min(1, max(0, (p̂ − 0,05) / (0,55 − 0,05))))`, où *p̂* est la popularité
publiée (forme de POL-002). Les bornes 0,05 et 0,55 appliquent l'orientation 1 du directeur de jeu (§9.3) :

| Popularité publiée | 0,05 et moins | 0,15 | 0,25 | 0,35 (long terme central de POL-002) | 0,55 et plus (état de grâce) |
| --- | --- | --- | --- | --- | --- |
| Gain mensuel | −1 | 0 | +1 | +2 | +4 |

Un gain nul ou négatif est réservé aux popularités les plus basses. POL-002 proposait 0,20 et 0,60, ce qui donnait
environ 12 points par an après l'état de grâce, sous la cible de 15 à 40. `game-designer-equilibrage` recalera
les deux bornes sur la distribution de popularité simulée du robot « statu quo » (par exemple : gain négatif ou
nul pour son dixième de mois le plus bas), avec le signal « mois consécutifs sous le coût de base d'un texte »
(§9.3, orientation 2).

### 2.4 Ralliement et 49.3

- **Ralliement** : `3 + entier_le_plus_proche(5 × d)`, où *d* ∈ [0, 1] est la distance normalisée entre le
  texte et les positions du groupe (modèle `POL-`). La même conversion vaut pour tout groupe et tout sens.
- **49.3** : `12 + entier_le_plus_proche(8 × v)`, où *v* ∈ [0, 1] est l'écart normalisé entre la majorité et le
  décompte prévu médian (0 si le décompte atteint la majorité). La normalisation est fixée par `politologue`. Le
  risque de censure est affiché à part : ce n'est pas un coût. Limites de recours : §3.2. Ligne conditionnelle
  du bandeau : §6.3.

### 2.5 Ce qui n'est pas dans `params/jeu/`

La hausse de l'**indice d'instabilité** après une censure ou une loi spéciale entre dans le taux souverain
(`20-modele-economique.md`, prime de risque). Par la règle de lecture du design, c'est un paramètre du
**registre**, de nature `monde`, à inscrire par `politologue` ou `eco-macro` (`POL-` ou `FIN-`), et non dans
`params/jeu/` comme le disait le design §12.2. Il n'est pas inscrit ici.

### 2.6 Capacité administrative et délais des nœuds

| Élément | Valeur | Paramètre |
| --- | --- | --- |
| Départ ; plafond | **6 ; 12** (= 6 + 2 × 3, contrôle de cohérence) | `jeu.capacite_administrative.depart`, `.plafond` |
| Gain de C3 ou de C4 | +3 chacun ; arrive 12 mois (C3) ou 6 mois (C4) après le déblocage | `.gain_noeud`, `.delai_gain_c3_mois`, `.delai_gain_c4_mois` |
| Occupation : réglage, règle nouvelle, circuit nouveau | 0, 2, 4 | `.occupation_reglage`, `.occupation_regle_nouvelle`, `.occupation_circuit_nouveau` |
| Occupation d'un nœud pendant sa préparation | 1 | `.occupation_noeud_preparation` |
| Mise en œuvre par rang | 3, 6, 9 mois | `.duree_mise_en_oeuvre_{racine,intermediaire,profond}_mois` |
| Préparation d'un nœud par rang | 3, 6, 9 mois | `jeu.arbres.delai_preparation_{racine,intermediaire,profond}_mois` |

Départ 6 et plafond 12 appliquent l'orientation 4 du directeur de jeu (§9.3) : avec 10, la jauge restait
presque vide. Avec 6, un joueur engagé dans une voie, quelle qu'elle soit, rencontre une file d'attente pendant
la deuxième année. Une file d'attente n'est pas un blocage : la mesure attend, avec sa date de début affichée
(design §6.2). L'écart publié du design §9.4 (8 points de mise en œuvre contre 4) pèse davantage avec 6 ; R1 et
R2 par voie diront s'il faut changer l'échelle commune (0, 2, 4), jamais un nœud. Le gain de C3 et de C4 est un
seul paramètre : la même capacité par deux chemins (design §8).

## 3. Temps parlementaire

### 3.1 Un seul atelier « texte de loi » (correction 1 du directeur de jeu)

Hors du texte budgétaire annuel et de sa reprise, le joueur ne compose qu'**une sorte de texte**, le « texte de
loi », dans le même atelier. Son **type est calculé** d'après les leviers et affiché dans l'atelier ; le joueur
ne le choisit pas :

| Contenu du texte | Type affiché | Différence de règle |
| --- | --- | --- |
| Seulement des leviers financiers (ceux qui peuvent figurer dans le budget) | « Loi de finances rectificative » | 49.3 sans quota de session |
| Au moins un instrument marqué « relève d'un texte ordinaire » | « Texte ordinaire » | Un seul 49.3 par session pour tous les textes ordinaires |

Tout le reste est commun aux deux types : coût de base 4, rejet prévu, durée (§3.3), place, plafond de 3 leviers
(`jeu.parlement.leviers_max_texte`), un retrait comptant comme un levier. Le texte rectificatif ne domine donc
plus le texte ordinaire : il dure autant et coûte autant. Un texte reste possible de janvier à mai pour les deux
voies, y compris avant que la voie sociale-démocrate dispose d'un instrument qui demande un texte ordinaire.

| Place | Nombre | Qui l'occupe |
| --- | --- | --- |
| Session ordinaire (octobre à juin) | 2 | Tout texte de loi déposé en session ordinaire |
| Réservée au budget | 1 | Texte budgétaire annuel (octobre à décembre) ; texte budgétaire de reprise (§6.2) |
| Session extraordinaire (juillet) | 1 | Un texte de loi ; en juillet 2027, l'un des textes de la paire (§4) |

Un texte occupe sa place de l'indice de dépôt jusqu'à l'indice où son résultat est visible.

### 3.2 Le 49.3 (correction 2)

- **Un seul 49.3 par texte**, texte budgétaire compris (`jeu.parlement.recours_49_3_par_texte` = 1).
  Simplification signalée par institutions-fr (ligne 3c).
- **Lois de finances** (texte budgétaire, reprise, loi de finances rectificative) : pas de quota de session.
- **Textes ordinaires** : un seul 49.3 par session pour l'ensemble des textes ordinaires
  (`jeu.parlement.recours_49_3_texte_ordinaire_par_session` = 1 ; article 49, alinéa 3). Ligne du bandeau, sur
  tout texte ordinaire : « Il reste un 49.3 pour un texte ordinaire cette session. » Une fois le recours fait :
  « Le 49.3 pour un texte ordinaire a déjà servi cette session ; il sera de nouveau possible en ⟨mois⟩. »
- **La session extraordinaire de juillet compte comme une session** et a son propre quota d'un recours, distinct
  de celui de la session ordinaire qui suit. C'est la règle la plus simple à lire (un quota par session affichée
  dans l'agenda). Simplification à relever par institutions-fr (point 7 de sa liste) ; si le droit dit
  l'inverse, la règle reste un choix de jeu signalé par l'infobulle.

### 3.3 Durées

Convention : un texte déposé à l'indice *k* avec une durée *d* est voté au pas (*k* + *d* − 1) → (*k* + *d*).
Son résultat est visible à l'indice *k* + *d*, avec une pause `etape_parlementaire`. Il entre en vigueur au
premier mois qui suit le vote, c'est-à-dire dans la législation de l'indice *k* + *d*. Seule exception : le
texte budgétaire annuel entre en vigueur au 1er janvier.

| Texte | Durée *d* | Paramètre |
| --- | --- | --- |
| Texte de loi, cas général | 2 mois + 1 par levier au-delà du premier : 2, 3 ou 4 mois | `jeu.parlement.duree_texte_loi_base_mois`, `.duree_par_levier_supplementaire_mois` |
| Texte de loi en session extraordinaire de juillet, ou pendant le compte à rebours d'une crise K1 | 1 mois | `jeu.parlement.duree_texte_court_mois` |
| Budgétaire annuel | Dépôt en octobre, vote ou 49.3 en décembre | `jeu.calendrier.texte_budgetaire_mois_depot`, `_mois_vote` |
| Budgétaire de reprise (§6.2) | 2 mois | `jeu.parlement.duree_texte_budgetaire_reprise_mois` |

- Seuls les **mois de séance** comptent dans la durée : la session ordinaire et le mois de juillet, pour le seul
  texte placé dans la session extraordinaire. Un texte en cours en juin reprend en octobre. Le bandeau donne la
  date du vote en tenant compte de l'été.
- **Pourquoi la durée suit le nombre de leviers** : un texte large passe plus lentement ; plusieurs petits
  textes coûtent plusieurs coûts de base et plusieurs places, ce qui limite aussi l'abus « découper une mesure
  impopulaire ». La durée courte est réservée à deux moments où la vitesse est le sujet : la session d'été et la
  réponse à une tension sur la dette.

### 3.4 Session extraordinaire

- Elle s'ouvre seulement en juillet (`jeu.calendrier.mois_session_extraordinaire` = 7) et coûte 5. Aucun texte
  n'est en séance en août ni en septembre.
- Son coût entre dans le prix du dépôt du premier texte de juillet : `base` = 5 + 4, détaillé dans le bandeau
  (accepté par le directeur de jeu ; forme de commande à confirmer par `architecte`). Le joueur ne peut pas
  payer une session sans texte, et le bandeau reste unique (coût affiché = coût payé).

## 4. Paire de textes de juillet (proposition corrigée selon N1 à N3)

### 4.1 Les deux textes

| | A | B |
| --- | --- | --- |
| Intitulé (sens calculé d'après le signe) | « Allègements de cotisations patronales près du SMIC : ⟨hausse ou baisse⟩ de ⟨E⟩ par an » | « Investissement public : ⟨hausse ou baisse⟩ de ⟨E⟩ par an » |
| Levier (design §10.1) | Allègements de cotisations patronales | Investissement public |
| Ce que le levier change | Une recette (prélèvement sur le travail près du SMIC) | Une dépense (capital public) |
| Fiche | `TRA-` (bloc J1-C1) | `MAC-` (bloc J1-C1) |

Règles **communes**, aucune propre à un texte ni à un sens :

- **deux sens de même rang sur chaque carte**, « hausse de ⟨E⟩ » et « baisse de ⟨E⟩ », sans sens présélectionné
  (`sens_preregle: aucun`). Le joueur choisit un levier, puis un sens. Dans l'atelier, la valeur préréglée est
  0, c'est-à-dire la législation en vigueur ;
- **réglage borné entre −E et +E**, de façon symétrique autour de la législation en vigueur, pour les deux
  leviers ;
- **la variation passe par le solde public, sans autre mesure.** La ligne de solde se calcule d'après le signe :
  « hausse du déficit de ⟨E⟩ » ou « baisse du déficit de ⟨E⟩ ». Pour les deux leviers, une hausse creuse le
  déficit et une baisse le réduit ;
- même enveloppe *E* (effet mécanique avant comportements, en euros par an, en année pleine), à sourcer par
  `eco-macro` et `eco-travail`, affichée dans la même unité et avec le même arrondi sur les deux cartes ;
- même type (loi de finances rectificative : un seul levier, financier), même session, même durée (1 mois) ;
- même occupation de la capacité (0 : réglage d'un dispositif existant) ;
- même coût de base (5 + 4) et même conversion du rejet prévu, dans les deux sens. Le rejet prévu d'une baisse
  est celui que calcule le moteur, affiché dans le bandeau, jamais corrigé ;
- aucun des deux ne touche un élément du design §11.4 ;
- en session extraordinaire, l'ordre du jour est fixé par le décret de convocation : seule la valeur change, pas
  l'objet du texte.

Chaque levier a un prolongement dans une voie du J1, et aucune voie n'est servie deux fois (revue de neutralité,
1a). Le moteur seul dira, selon le monde caché, ce que chaque choix produit (emploi, prix, demande, capital
public, dette).

**Garde-fou, pas preuve (N3).** Sur l'état de départ et dans le sens « hausse », un test vérifiera
|rejet prévu A − rejet prévu B| ≤ 2 points (design §11.5) et l'égalité des effets mécaniques à *E* près du
quantum. En phase B, une mesure qui passe par le solde n'a pas de perdant : le test passe par construction et ne
prouve rien sur le coût politique comparé des deux leviers. Il sert de garde-fou en phase C, quand prix et emploi
entreront dans la fenêtre du rejet. En sens « baisse », un écart éventuel vient du moteur : il est affiché, pas
corrigé. En cas d'échec du test, la paire revient à `game-designer-systemes` et `neutralite` ; le coût d'un seul
texte n'est jamais ajusté.

**Point à surveiller.** Dans le sens « hausse », les deux textes n'ont pas de perdant mécanique et leur rejet
prévu sera proche de 0 : c'est l'abus « financer par le déficit », que `testeur-de-jeu` mesure sur la session de
juillet, dans les deux sens.

**Variante écartée** : une hausse de dépense financée par un impôt, contre une baisse d'impôt financée par une
économie. Les deux textes auraient des perdants, le rejet prévu serait difficile à égaliser, et la paire serait
trop lourde pour le mois 2.

### 4.2 Ordre d'affichage (U3 et N2)

- **Cartes** : graine paire, ordre croissant de `cle_ordre` (A puis B) ; graine impaire, ordre décroissant.
- **Sens sur une carte** : même parité. Graine paire, « baisse » puis « hausse » (ordre croissant de la clé du
  sens) ; graine impaire, « hausse » puis « baisse ».
- Les clés sont des chaînes ASCII fixes (`allegements_cotisations_patronales`, `investissement_public` ; `baisse`,
  `hausse`) qui reproduisent l'ordre alphabétique sans dépendre d'une collation locale (déterminisme). Le moteur
  rend la paire et les sens dans cet ordre ; le fichier de session le note.
- Repli, si la parité ne peut pas être livrée en phase B : ordre croissant pour toutes les graines.
- « Ne rien déposer cette session » : choix de même rang, après les deux cartes.
- Protocole de session (`testeur-de-jeu`) : graines des deux parités parmi les 5 testeurs (3 et 2).

### 4.3 Quand le texte de juillet est-il voté ?

Il est déposé en juillet 2027 (indice 1) et voté au pas juillet → août. Le résultat s'affiche au premier écran
d'**août** (indice 2), avec la pause `etape_parlementaire`. Le texte entre en vigueur en août : il compte pour
deux tiers du 3e trimestre (A4a, point 2).

- En juillet, après le dépôt, le joueur voit le décompte prévu (T2.7). Il peut rallier un groupe, ou recourir au
  49.3 aux conditions communes (loi de finances rectificative : un recours sur ce texte, sans quota de session).
  Le texte dure 1 mois : aucune demande de groupe n'apparaît ; les demandes arrivent en novembre (T6.1).
- Un texte rejeté libère sa place. Le capital payé au dépôt n'est pas rendu. Un texte adopté par un vote
  rapporte 2.

## 5. Objectifs de lancement : forme, seuils, affichage

### 5.1 Liste

La liste reprend `playtest/criteres.yaml` (`objectifs_communs`) : dette, pauvreté, inégalités, revenu médian,
plein emploi. « Être réélu » est indisponible au J1. Le joueur en déclare 1 ou 2 (`jeu.objectifs.nombre_max` = 2),
comme les robots.

### 5.2 Forme commune

> **Objectif** *i* : variation de l'indicateur *Xᵢ* entre sa **valeur de référence** et sa **valeur mesurée**,
> dans le sens *sᵢ* de la liste commune, au moins égale au seuil *Sᵢ*.

- **Valeur de référence** : dernière valeur publiée de *Xᵢ* à l'indice 0 (pour un indicateur trimestriel, le
  1er trimestre 2027 du scénario).
- **Valeur mesurée** : dernière valeur publiée de *Xᵢ* à la date de mesure, selon le calendrier de publication
  de l'indicateur (JEU-001). C'est **toujours une valeur publiée** : l'objectif ne révèle rien du monde caché.
- **Unités** : variation en points pour une part (dette en points de PIB, taux de pauvreté, indicateur
  d'inégalités, taux d'emploi ou de chômage selon la variable retenue par `criteres.yaml`), variation en
  pourcentage réel pour le revenu médian.
- **Échéance** : fin de partie (indice 36), ou date de la défaite.

### 5.3 Seuils

Règle, appliquée par `game-designer-equilibrage` lors de la campagne de calibrage, sur des graines disjointes des
graines d'évaluation :

> *Sᵢ* est la valeur que le robot « statu quo » (§6.4) atteint au mois 36 dans une part *q* des graines de
> calibrage. *q* est **la même pour tous les objectifs**.

Conditions de neutralité (N5) :

1. *q* est fixé et publié avant tout résultat d'un robot de voie ;
2. après la campagne, aucun seuil n'est ajusté objectif par objectif ; seul *q*, commun, peut bouger, avec la
   clause d'audit (design §13.3) ;
3. le robot « statu quo » est celui du §6.4 ;
4. l'objectif « inégalités » garde la condition C1 de la revue de la phase A.

Il faut une *q* basse (de l'ordre de 0,2, à fixer) pour que R2 reste atteignable sans être garanti. Les seuils
sont publiés dans `params/jeu/` (`jeu.objectifs.<id>.seuil`) et dans `criteres.yaml` avant la campagne
d'évaluation.

### 5.4 Gain, états et affichage (correction 5)

- **Gain** : 10 points répartis entre les objectifs déclarés (`jeu.capital_politique.gain_objectifs_total` = 10) :
  10 pour un objectif, 5 chacun pour deux. Versé la première fois que l'objectif est atteint sur une valeur
  publiée, une seule fois par objectif et par partie. Le gain reste acquis si l'indicateur repasse ensuite sous
  le seuil.
- **Au lancement**, sans formule :
  - « Un objectif : 10 points de capital politique s'il est atteint. Deux objectifs : 5 chacun. » ;
  - pour chaque objectif, son seuil et la part des mondes de calibrage où le statu quo l'atteint : « Sans rien
    changer, ce seuil est atteint dans environ ⟨1 monde sur 5⟩. » C'est une information sur la règle, pas sur le
    monde caché ;
  - objectifs dans l'ordre alphabétique, aucun présélectionné.
- **En cours de partie et au bilan d'étape (indice 12)** :
  - « atteint à ce jour » si la dernière valeur publiée franchit le seuil ;
  - « atteint en ⟨mois⟩, repassé sous le seuil en ⟨mois⟩ » si l'objectif a été atteint puis perdu ; le gain reste
    acquis ;
  - sinon « en cours », avec la projection des conseillers au mois 36 (médiane et bande) ;
  - **jamais « manqué » au mois 12** : un jalon intermédiaire favoriserait les politiques à effet rapide au
    détriment de celles dont l'effet est tardif (design §9.1), ce qui serait une asymétrie par construction.
- **En fin de partie** : « atteint » ou « manqué », sur la valeur publiée à l'indice 36. Une défaite rend
  « manqué » tout objectif non atteint à sa date.

## 6. Budget de l'État non adopté, censure, robot « statu quo »

### 6.1 Base de référence du budget et loi spéciale sur le budget de l'État (corrections 3, N4, N6)

Dans cette annexe, « loi spéciale » désigne toujours la loi spéciale sur le **budget de l'État** : la
Sécurité sociale n'en a pas et continue sous la législation en vigueur (institutions-fr, ligne 4d). Tout texte
affiché au joueur dit « budget de l'État ».

**Deux législations à ne pas confondre.**

- La **législation en vigueur** : ce qui s'applique si rien n'est voté. Sans budget adopté, la loi spéciale sur le
  budget de l'État autorise la perception des impôts existants **sans indexation** des barèmes ni des seuils
  (institutions-fr, ligne 4b).
- La **base de référence du budget** : la législation en vigueur, plus l'indexation usuelle d'une loi de finances
  (barèmes et seuils indexés sur la prévision d'inflation des conseillers, médiane, jamais le monde caché). C'est
  la « reconduction tendancielle » du design §1. L'atelier du texte budgétaire s'ouvre sur cette base (étape 1),
  et le rejet prévu du texte budgétaire se calcule sur l'écart à cette base. La liste des paramètres indexés et
  l'indice sont à fixer par `eco-fiscalite`.

**Identité à tenir (condition 1 du directeur de jeu).**

> Ne pas déposer de budget ≡ déposer un texte budgétaire qui ne modifie aucun paramètre de la législation en
> vigueur.

Les deux donnent la même législation au 1er janvier (non indexée) et le **même rejet prévu**, calculé par la règle
commune sur l'écart à la base de référence. Ne pas déposer est donc une mesure comme une autre. Consolider en
laissant jouer l'absence d'indexation se paie comme toute mesure qui crée des pertes, que le joueur dépose ou non.
Les seules différences entre les deux voies sont de procédure : le vote, le +2 d'une adoption par un vote, la
hausse de l'indice d'instabilité de la loi spéciale.

Le brouillon de l'atelier s'ouvre sur la base de référence. « Déposer le brouillon sans y toucher » indexe donc,
avec un rejet prévu nul : c'est la lecture retenue de « budget sans modification ». Elle garde le tutoriel
indépendant du barème (§11.4 du design : barème et PFU grisés, laissés à leur valeur de base de référence).

**Test à prévoir** (`dev-moteur` et `qa`, phase C) : pour un même état à l'indice d'octobre, comparer (i) aucun dépôt
et (ii) le dépôt d'un lot qui fixe chaque paramètre à sa valeur en vigueur. Vérifier, à la hausse et à la baisse
de l'inflation prévue :

- même législation à l'indice de janvier, paramètre par paramètre ;
- même composante de rejet prévu, en entiers égaux ;
- même prix affiché et débité (coût affiché = coût payé) ;
- et, en contrôle, un rejet prévu nul pour le dépôt du brouillon de base de référence sans modification.

**Paiement.** Le rejet prévu de la loi spéciale est calculé par une prévision d'ensemble, comme pour un texte :

- en cas de non-dépôt, il est affiché dans le dialogue de confirmation d'octobre et débité au pas qui clôt
  octobre ;
- en cas de rejet ou de censure en décembre, il est affiché dans le bandeau du vote ou du 49.3 (ligne
  conditionnelle, §6.3) et débité au pas de décembre.

C'est une conséquence automatique, bornée au plancher, jamais refusée. `testeur-de-jeu` cherchera l'abus
« vider son capital avant décembre pour ne pas payer la loi spéciale ».

**Ce que la loi spéciale n'ajoute pas** : aucune pénalité fixe. Ses effets, dont l'absence d'indexation, passent
par le moteur (législation, indice d'instabilité au registre, §2.5) et par l'opinion. Ils sont visibles avant la
décision.

- **Calendrier** : le dépôt n'est possible qu'à l'indice d'octobre ; au-delà, refus `HORS_CALENDRIER`. Sans texte
  budgétaire adopté en décembre, la loi spéciale s'applique au 1er janvier.
- **Dialogue de confirmation** (non-dépôt en octobre, point 4 du §3.3 de `j1-parcours.md`) :

  > « Sans texte budgétaire adopté en décembre, une loi spéciale reconduit au 1er janvier les impôts et les
  > dépenses du budget de l'État, sans indexation des barèmes ni des seuils. La Sécurité sociale continue sous la
  > législation en vigueur. Un texte de reprise pourra être déposé à partir de janvier. Le moteur en calcule les
  > effets, dont ceux sur l'indice d'instabilité. »

  Il est suivi du bandeau complet (rejet prévu de la loi spéciale, détail par segment) et de l'infobulle
  « Simplification de jeu » : « Dans la réalité, la loi spéciale est votée par le Parlement ; le jeu l'applique
  d'office. » Aucun adjectif (« blocage », « crise », « paralysie »).

### 6.2 Texte budgétaire de reprise

- Possible à partir de janvier, ou à partir de février après une censure (§6.3). Mêmes règles que le budget
  annuel : même atelier, coût de base 0, place réservée, un 49.3 sur le texte. Durée : 2 mois.
- **Il s'ouvre sur le texte tombé, conservé comme brouillon** (correction 3) : seule sa prévision est périmée,
  car l'état du pays a changé. Après un non-dépôt, il s'ouvre sur la base de référence de l'année.
- Son rejet prévu se calcule sur l'écart à la législation en vigueur (la loi spéciale, déjà payée) : rétablir
  l'indexation n'est pas une perte, et l'absence d'indexation n'est pas payée deux fois.
- Ses mesures entrent en vigueur au mois qui suit son adoption, sans effet rétroactif. Infobulle : « Dans la
  réalité, un budget tardif peut s'appliquer à partir du 1er janvier ; le jeu l'applique au mois suivant. »
- S'il est rejeté, la loi spéciale reste en vigueur et une nouvelle reprise reste possible.

### 6.3 Censure (corrections 4 ; ADR 0004, point 12)

- Le texte engagé par le 49.3 est rejeté. Le Gouvernement démissionne ; le joueur, Président, reste en place et
  nomme un nouveau Premier ministre (événement automatique, sans carte). Ce n'est pas une défaite.
- Le capital politique devient min(capital, 20). La censure ne le remonte jamais (R4).
- Aucun dépôt n'est possible le mois suivant (formation du Gouvernement) : après une censure en décembre, la
  reprise budgétaire est possible à partir de février. Une censure en juillet bloque août, où aucun dépôt n'est
  possible de toute façon : inégalité acceptée par le directeur de jeu (une règle simple vaut mieux qu'une règle
  juste dans tous les cas), à noter dans l'infobulle.
- Si le texte tombé est le budget annuel, la loi spéciale s'applique au 1er janvier (§6.1).
- L'indice d'instabilité monte (paramètre du registre, §2.5).
- Phrase d'explication (addendum d'institutions-fr) : « Une censure fait tomber le texte et le Gouvernement, pas
  le Président : un nouveau gouvernement est formé, ce qui coûte du capital et un mois. »

**Ligne conditionnelle du bandeau de tout 49.3** (condition 4 du directeur de jeu), avec les chiffres du
joueur ; *N* est le capital après paiement du 49.3 et des prix déjà en attente :

> « Si la censure est adoptée : texte rejeté, nouveau gouvernement, capital ramené à 20 (vous en aurez ⟨N⟩ après
> le 49.3), aucun dépôt le mois suivant (formation du Gouvernement), instabilité en hausse. »

- Si *N* ≤ 20 : « capital inchangé (⟨N⟩ après le 49.3) » à la place de « ramené à 20 ».
- Pour le texte budgétaire annuel, la ligne ajoute : « budget de l'État reconduit au 1er janvier par une loi
  spéciale, rejet prévu ⟨R⟩ ; capital après la censure : ⟨max(0, min(N, 20) − R)⟩ ». La loi spéciale est
  débitée après le plafond de la censure. Le risque de censure estimé, avec sa bande, est affiché à côté.

### 6.4 Robot « statu quo » (N4-b)

Proposition de définition, à reporter par `game-designer-equilibrage` (avec `testeur-de-jeu` et `eco-fiscalite`)
dans `criteres.yaml` avant la campagne de calibrage :

- **Budget** : chaque année, il dépose en octobre le brouillon de la base de référence sans modification (rejet
  prévu nul) et le fait adopter : il rallie au moindre coût les groupes nécessaires à la majorité prévue, sinon
  il recourt au 49.3. Les années où son budget tombe quand même sont comptées et rapportées. Il ne subit pas de
  loi spéciale par construction.
- **Aucun autre texte**, aucun nœud, aucune étude ; il ne recourt pas à la session extraordinaire.
- **Décrets** : l'option qui correspond à la même base de référence. D1 : revalorisation selon la règle légale.
  D3 : aucune mesure. D4, D5, D7, D10 : maintien (indexation pour D5). D6, D8 : aucune aide. D9 : pas de
  réquisition.
- **D2, à trancher une fois pour toutes** : je propose **l'indexation sur les prix**. Raison : la base de
  référence indexe les barèmes ; un statu quo qui indexerait les impôts mais gèlerait le point d'indice ferait
  une baisse réelle d'un côté seulement, ce qui mélangerait deux définitions de « ne rien changer ».
  L'alternative est le gel, état de droit sans décret (institutions-fr, ligne 5a). Elle est cohérente avec la
  législation en vigueur, mais pas avec la base de référence. Le bilan affiche la règle retenue : « Le statu
  quo de référence indexe le point d'indice sur les prix. »
- **Crises** : réponse « attendre » ou « tenir ».

## 7. Phrases « Simplification de jeu » (institutions-fr, addendum)

| Règle | Où | Phrase de l'infobulle |
| --- | --- | --- |
| Loi de finances rectificative et rectificative de la Sécurité sociale fondues | Atelier, type « loi de finances rectificative » | « Dans la réalité, ce sont deux textes distincts ; le jeu les vote ensemble. » |
| Durées d'examen (1 mois, 2 à 4 mois, reprise en 2 mois) | Bandeau, ordre du jour | « La durée est un ordre de grandeur de jeu. » |
| Session extraordinaire en juillet seulement | Agenda, carte de juillet | « Dans la réalité, elle peut être convoquée à d'autres dates ; le jeu l'ouvre en juillet. » |
| Dépôt du budget en octobre | Atelier du budget, agenda | « Dans la réalité, le budget est déposé au plus tard le premier mardi d'octobre, souvent fin septembre. » |
| Vote du budget en décembre | Parlement | « Les lectures successives des deux assemblées sont résumées en un seul vote. » |
| Un seul 49.3 sur le budget | Bandeau du 49.3 | « Dans la réalité, le 49.3 peut être utilisé plusieurs fois sur les différentes parties du budget. » |
| Budget de l'État et de la Sécurité sociale fondus | Atelier du budget | « Budget de l'État et budget de la Sécurité sociale sont deux textes ; le jeu les réunit. » |
| Loi spéciale d'office | Dialogue de non-dépôt, bandeau du vote et du 49.3 | « Dans la réalité, la loi spéciale est votée par le Parlement ; le jeu l'applique d'office. » Complément : « La loi spéciale reconduit les impôts et les dépenses de l'État ; la Sécurité sociale continue sous la législation en vigueur. » |
| Reprise sans rétroactivité | Atelier de reprise | « Dans la réalité, un budget tardif peut s'appliquer à partir du 1er janvier ; le jeu l'applique au mois suivant. » |
| Point d'indice en novembre | Carte D2 | « Dans la réalité, il est revalorisé le plus souvent en juillet, après une négociation salariale. » |
| Mois sans dépôt après une censure | Agenda, bandeau | « Ce délai représente la formation du nouveau Gouvernement. » |

S'y ajoute la règle « la session extraordinaire compte comme une session pour le 49.3 » (§3.2), dont la phrase
est à écrire par institutions-fr après relevé de l'article.

## 8. Décret de novembre : D2, point d'indice de la fonction publique

- **Choix accepté** : D2, une fois par an, en novembre (`jeu.calendrier.decret_point_indice_mois` = 11), effet au
  1er janvier suivant.
- **Options** (design §10.2) : gel ; indexation partielle sur les prix ; indexation sur les prix ;
  revalorisation au-delà des prix, dans cet ordre, sans option présélectionnée.
- **La carte indique l'option « sans décret »** : le gel est l'état de droit (institutions-fr, ligne 5a). Le
  maintien en termes réels est l'indexation sur les prix. L'asymétrie (deux options en dessous, une au-dessus)
  vient du design et s'écrit sur la carte comme celle de D1. La carte porte l'infobulle du §7.
- **Repli** si la fiche « rémunération par agent » (`TRA-` ou `FIN-`, `nouvelle`) n'est pas validée à temps : D4
  (règles de crédit immobilier, `LOG-`, `prévue`), au même mois.
- Le calendrier des autres décrets (dont des cartes en février, mars ou mai, mois à risque pour P8, et la seconde
  occurrence de D4 en mai s'il est semestriel) relève de la phase D.

## Questions à relayer (essai 2)

**`ux-designer`** :

- carte de juillet à deux sens de même rang, préréglage à 0, intitulé et ligne de solde selon le signe ; ordre
  des sens par la parité (§4) ;
- T2.5 (« Ce texte est financé par la dette ») dépend désormais du sens : reprendre la variante prévue
  (« Comment ce texte passe-t-il par le solde public, et où le verrez-vous ? ») ;
- pause `etape_parlementaire` en août (résultat du vote de juillet) ;
- T6.2 à rédiger sans dépendre du nombre d'options (« Plusieurs options, un bandeau chacune ») ;
- type calculé affiché dans l'atelier « texte de loi » (§3.1) ; lignes de 49.3 (§3.2, §6.3) ;
- dialogue de non-dépôt et ses infobulles (§6.1, §7) ;
- règles d'affichage des objectifs (§5.4) ;
- capacité présentée en septembre comme « ce qui limitera vos réformes de structure ».

**`architecte`** :

- ordre des ressources dans le pas, conséquences automatiques bornées au plancher (§1.3) ;
- prix de la loi spéciale (non-dépôt et chute du budget) par prévision d'ensemble, affiché avant la décision
  (§6.1) ;
- base de référence du budget comme référence du rejet prévu (§2.2) ;
- quotas de 49.3 dans l'état du moteur (§3.2) ;
- quatre options à prévoir pendant l'avance de juillet (deux leviers, deux sens), à mesurer avec `dev-perf` ;
- schéma de `content/textes_prepares/`.

**`eco-fiscalite`** : liste des paramètres indexés par la base de référence et indice retenu (§6.1).
**`eco-macro` et `eco-travail`** : enveloppe *E*.

**`politologue`** :

- paramètre de forme `r_sat` (§2.2) ;
- normalisation de la distance de ralliement et des voix manquantes (§2.4) ;
- bornes de la conversion du gain, à reprendre dans POL-002 (§2.3) ;
- hausse de l'indice d'instabilité au registre (§2.5) ;
- la perte perçue d'une absence d'indexation est-elle bien vue par POL-001, si la référence est la base de
  référence (§6.1) ?

**`institutions-fr`** : la session extraordinaire compte-t-elle comme une session pour le 49.3 (§3.2) ? Phrase de
l'infobulle correspondante.

**`testeur-de-jeu`** :

- abus « ne pas déposer pour geler le barème » (désormais payé, à vérifier) ;
- abus « vider son capital avant décembre » ;
- abus « financer par le déficit » mesuré sur juillet, dans les deux sens ;
- graines des deux parités pour les testeurs.

**`game-designer-equilibrage`** :

- définition du robot « statu quo » (§6.4) et choix de D2 dans `criteres.yaml` ;
- *q* publié avant les robots de voie (§5.3) ;
- recalage des bornes du gain (§2.3) et de la capacité (§2.6) ;
- signaux du §9.3 (mois sous le coût d'un texte, mois avec file d'attente par voie).

**`directeur-jeu`** : `design.md` §6.1 (+10 par objectif), §6.2 (capacité 10 et 16) et §12.2 (instabilité au
registre) sont à mettre à jour dans sa prochaine révision.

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

---

## 10. Démo publique (tâche J1-B2b, 2026-12-14)

La démo « Budget 2028 » (ADR 0006) s'arrête à l'indice 12 (`jeu.calendrier.demo_indice_fin`). Son périmètre
(leviers, décrets, crises, nœuds jouables, familles) et son écran de fin sont dans l'annexe
`j1-perimetre-demo.md` et dans `params/jeu/perimetre/demo.yaml`. Conséquences pour cette annexe :

- **Ressources** : aucune valeur ne change ; la démo applique les règles des §1 à §6 telles quelles, pour toutes
  les familles.
- **Décret de novembre (§8)** : le repli sur D4 n'existe pas dans la démo (D4 en est sorti). Si D2 manque au
  gel, la première carte de décret de la démo est D1, en décembre (annexe démo, §3).
- **Capacité (§2.6)** : la capacité de C3 arrive au plus tôt à l'indice 12, donc à la fin de la démo. Le bandeau
  le dit avant le déblocage (annexe démo, §5.1).
- **Objectifs (§5)** : « manqué » n'apparaît jamais au mois 12 ; dans la démo, les objectifs restent donc « atteint
  à ce jour » ou « en cours », avec la projection des conseillers au mois 36.
