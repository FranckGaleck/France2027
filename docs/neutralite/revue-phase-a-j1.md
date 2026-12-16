# Revue de neutralité de la phase A du J1

- Agent : neutralite (version du prompt 1), revue en lecture seule
- Date : 2026-12-14, branche `j1-budget-2028`, jusqu'au commit f22ed3d (issue de la phase 0)
- Contexte : ADR 0004, parties 1 à 3 ; `docs/neutralite/revue-fin-j0.md` (R1 à R6)
- Verdict global : **RÉSERVE BLOQUANTE**, sur un seul passage : la parenthèse de design.md §11.4 qui permettrait
  de lever R1 par IR-2020. La correction tient en une ligne. Tous les autres éléments sont conformes ou portent
  des réserves non bloquantes.

Rappel de méthode : la neutralité demande les mêmes règles pour tous et une preuve pour chaque effet. Elle ne
demande pas de résultats symétriques. Aucune réserve ci-dessous ne demande de rééquilibrer un résultat que les
données soutiennent.

## Verdict par élément

| # | Élément | Verdict |
| --- | --- | --- |
| 1a | Palette : échelles séquentielle et divergente, teinte des partis fictifs (R5) | conforme ; R5 levée |
| 1b | Palette : jetons d'état (accent, sélection, attention) dans les écrans de données | réserve non bloquante (P1) |
| 2a | JEU-001 : symétrie du bruit provisoire, des études et de la loi des conseillers | conforme |
| 2b | JEU-001 : moyenne nulle des révisions (`hypothese_de_jeu`) | réserve non bloquante (J1, J2) : acceptable pour l'instant, mais la raison donnée doit changer |
| 2c | JEU-001 : listes de localisation de C2 | réserve non bloquante (J3) |
| 3a | Critères v2 : sens « aucun » (taux de prélèvements obligatoires, rejet, intentions de vote) | conforme |
| 3b | Critères v2 : dominance et indicateurs orientés | conforme ; une condition sur l'indicateur d'inégalités (C1) |
| 3c | Critères v2 : alerte A1 et écart entre les deux sens | réserve non bloquante (C2) ; règle de lecture publiée en annexe B |
| 3d | Critères v2 : grille de codage de Q-B6 (P11) | publiée en annexe A (version 1, avant la première session) |
| 4a | design.md §11.4 : condition d'exposition (IR-2020 comme substitut d'IR-REC) | **RÉSERVE BLOQUANTE (D1)** |
| 4b | design.md §11.4 : segments définis par le revenu | réponse : couverts par R1, selon la règle D2 ; réserve non bloquante |
| 4c | design.md §11.4 : mention de la version de test | réserve non bloquante (D3) |
| 4d | design.md §11.4 point 5 : écart publié sur L3 | conforme sous conditions (D4) |
| 4e | design.md §6.4 et `j1-chiffres.md` §3 : étiquette R2 | conforme ; réserves non bloquantes sur la convention d'incidence et la précision (D5, D6) |
| 5a | Carte du rejet et de la popularité par région dans le tutoriel (T1.4, T3.1) | conforme ; la carte reste, la question T1.4 change (U1) |
| 5b | Ordre d'affichage | familles : réserve non bloquante (U2) ; objectifs, avis, voies : conforme ; textes de juillet : règle fixée (U3) |
| 5c | Vocabulaire et textes du carnet, maquettes | réserves non bloquantes (U4 à U6) |
| 5d | R3 : « 8 prévisions sur 10 », phrase quand la bande contient zéro | conforme ; une précision (U7) |
| 6a | Pré-enregistrement du sommet, § 11 à 13, erratum du § 12 | procédure respectée |
| 6b | IR-2020 gelé avant tout calcul | procédure respectée ; une condition sur les écarts de procédure (V1) |
| 6c | Passe T0.3 sans changement, revalidation T0.4 | procédure respectée ; traçabilité du rapport à compléter (V2) |

---

## 1. Palette (`docs/ux/palette.md`, `web/src/theme/`)

**Question du directeur artistique.** Je confirme ses deux points pour les deux échelles et pour la teinte des
partis. Aucune teinte des échelles n'est la couleur d'usage d'une des sept familles. Aucune paire ne se lit
comme « bien/mal » (rouge/vert) ou « gauche/droite » (rouge/bleu). Le sens fixe « violet = baisse, ambre =
hausse » vaut pour tous les calques, que la hausse soit « souhaitable » ou non. C'est la bonne règle.

Ce que j'ai vérifié :

- `classeDivergente(−v) = 6 − classeDivergente(v)` par construction (`echelles.ts`). Les bornes de légende
  `[−7, −5, −3, −1, 1, 3, 5, 7] × m/7` sont symétriques. Le domaine est fixé par le calque.
- Les luminances miroirs sont proches : rapports de 0,89 à 0,98. Aux extrêmes, la baisse est très légèrement
  plus sombre (0,041 contre 0,046). L'écart n'est pas perceptible comme une mise en avant.
- Une seule sarcelle sert à tous les partis : aucun camp n'a de couleur. Elle est absente des échelles, et un
  test le vérifie.

**Réserve P1 (non bloquante) : les jetons d'interface empruntent les deux bras de l'échelle divergente.**

- `accent` (`#4c276e`) est exactement la classe 0 de la divergente (« baisse forte »). Or `j1-chiffres.md`
  §4.5 dessine le repère « hors de la bande prévue, au-dessus » avec un contour d'accent : une valeur
  au-dessus de sa bande reçoit la couleur des baisses. De même, la bande des graphiques est remplie avec
  `selection` (`#d9cde6`, violet pâle) (§4.2).
- `attention` et `attentionFond` (encre ambrée sur `#fbedd5`, classe 0 de la séquentielle) servent aux
  avertissements et aux erreurs. Le joueur associe alors l'ambre à « alerte », et cette association passe
  aux hausses des calques divergents.

Correction proposée (directeur-artistique, puis dev-interface) :

1. Dans tout affichage de données (tuiles, bandes, cascades, carte, légendes), n'utiliser ni `accent`, ni
   `selection`, ni `attention`. Le repère « hors bande » prend la couleur du texte avec le losange ◇ ; la
   bande prend un gris clair (par exemple `bordureLegere`), et ses butées gardent la couleur `bordure`.
2. `attention` passe sur un gris neutre foncé, avec icône et libellé, puisque l'état est déjà porté par l'icône
   et le libellé.
3. L'accent violet peut rester sur les contrôles (liens, boutons, focus), hors des zones de données.

**Point à tester, sans réserve.** Les classes les plus sombres de l'ambre et de la séquentielle sont brunes
(`#5d3200`, `#483000`). En français, « brun » sert aussi à désigner l'extrême droite (« peste brune »). Ce
n'est la couleur d'aucune famille de `content/partis.yaml`. J'ajoute ce point à la vérification auprès de
non-joueurs que propose palette.md §8 : faire décrire aux 2 pilotes une carte divergente sans légende, et
noter toute lecture politique.

## 2. JEU-001

**Conforme sur la symétrie.**

- Les tirages sont indexés par clé : une mesure, la mesure opposée et l'absence de mesure voient le même bruit
  (propriété « Indépendance de la politique »).
- Le bruit provisoire, le bruit de révision et le bruit des études sont centrés, et c'est testé (« Symétrie du
  bruit »).
- Les études sont symétriques : le signal miroir déplace μ de l'opposé et donne la même Σ. Délai, coût et `r`
  sont communs à toutes les questions.
- La règle d'inscription ouvre toutes les questions sur un paramètre `monde`, quel que soit le canal (demande,
  offre, mobilité, opinion). C'est le bon garde-fou contre un avantage d'école.
- Conseillers et monde caché suivent la même loi, sans décalage de centre. La difficulté passe par l'échelle
  du bruit, jamais par le centre.
- σ^est = k × dispersion dépend de l'état de l'ensemble, donc un peu de la politique menée. C'est la même
  formule dans les deux sens : acceptable.

**Réserve J1 (non bloquante) : la raison donnée pour la moyenne nulle des révisions.** La fiche écrit
(« Limites », premier point) : « Reproduire ce biais […] pousserait toutes les parties vers les mesures de
soutien. » Cette raison juge un résultat de jeu. C'est la forme d'argument que la règle « réalisme contre
plaisir » de `docs/equipe.md` exclut. L'hypothèse est **acceptable pour l'instant** pour d'autres raisons :

- la seule source porte sur la croissance **annuelle**, pas trimestrielle ;
- elle est `a_verifier` ;
- aucune mesure du biais des révisions trimestrielles n'est encore inscrite (question 6).

Correction (econometre) :

1. Remplacer la phrase par : « La seule source disponible (OFCE, croissance annuelle, `a_verifier`) ne mesure
   pas le biais des révisions trimestrielles ; faute de mesure trimestrielle vérifiée, le jeu retient une
   moyenne nulle (`hypothese_de_jeu`). »
2. Rendre l'hypothèse visible dans l'équation :
   `y^(1) = y* + ρ · (b_v + σ^rev_v · N(Revision{v, t}))`, où le nouveau paramètre
   `statistique.revision.<v>.biais` vaut 0 avec le statut `hypothese_de_jeu`.
3. Si verificateur-sources trouve dans les notes de l'Insee une révision moyenne trimestrielle différente de
   zéro au-delà de son erreur, `b_v` passe au statut `source` avec cette valeur. Il reste alors à 0 seulement
   sur une décision écrite qui cite une raison de données, pas l'orientation des parties.

**Réserve J2 (non bloquante) : l'affichage.** Le texte va au niveau 2 de « Pourquoi ce chiffre ? » sur tout
chiffre publié en 1re estimation, et dans l'entrée « révision » du glossaire. C'est un fragment à trous :
aucun chiffre n'y est écrit à la main, les nombres sont des paramètres sourcés.

> « Dans le jeu, une première estimation est révisée vers le haut aussi souvent que vers le bas. En France,
> la croissance annuelle a plus souvent été révisée à la hausse entre la première estimation et le compte
> définitif ({revisions_hausse} fois contre {revisions_baisse} depuis {annee_debut}, {revision_moyenne} point
> en moyenne). Le jeu ne reproduit pas cet écart : c'est une hypothèse de jeu. »

**Réserve J3 (non bloquante) : listes de localisation de C2 (question 2).** Une liste `L_v` choisie à la main
pourrait laisser C2 apprendre plus vite les paramètres d'un canal (demande) que ceux d'un autre (offre), ce qui
avantagerait une école. Correction (eco-macro, avec econometre) :

- `L_v` = tous les paramètres `monde` qui entrent dans le calcul de `v` dans les fiches validées, par une
  règle écrite ;
- toute exclusion est écrite avec sa raison, comme pour la liste des questions ;
- la neutralité relit `L_v` avant l'implémentation de C2.

## 3. Critères de plaisir v2 (`playtest/criteres.yaml`)

**3a. Sens « aucun » : conforme.**

- Donner un sens au taux de prélèvements obligatoires ferait gagner par construction les voies qui le baissent,
  ou celles qui le montent.
- Le rejet par segment est déjà agrégé dans la popularité.
- Les intentions de vote n'ont pas d'ordre commun.

La règle écrite en commentaire (« un indicateur sans objectif commun n'a pas de sens ») est la bonne : le sens
découle de la liste commune des objectifs, pas d'un choix au cas par cas.

**3b. Dominance : conforme.** Les sept indicateurs orientés viennent de la liste commune. Ils couvrent les
finances publiques (dette, OAT), la répartition (pauvreté, inégalités), l'activité (emploi, revenu médian) et
la popularité. La défaite se classe derrière, de la même façon pour tous. Deux remarques, sans réserve :

- La dominance stricte sur sept indicateurs sera rare : R1 seul protège peu contre une voie gagnante par
  construction. Ce sont R2, S6 et la matrice robot × objectif qui le diront. Je demande que les taux de
  réussite par voie et par objectif soient publiés côte à côte dans chaque rapport de campagne. Un écart entre
  voies n'appelle pas de rééquilibrage : il appelle l'audit, qui l'attribue à des mécanismes sourcés ou à des
  hypothèses de jeu (partie 3 de l'ADR 0004, point 5).
- L'objectif déclaré par chaque robot de voie suit une règle écrite avant la campagne, par exemple les
  objectifs cités dans l'intention de la voie au design §9. Il n'est pas choisi après des parties d'essai.

**Condition C1 (non bloquante) : l'indicateur d'inégalités.** Le choix de l'indicateur change la voie qui
paraît meilleure. Une part du dernier centième, par exemple, est très sensible au défaut du sommet (R1).
Correction :

- data-scientist et eco-travail fixent l'indicateur, avec une définition publiée de l'Insee, avant la campagne
  de calibrage et sans résultat de robot ;
- ils documentent sa sensibilité au sommet (design §11.4 point 6) ;
- je recommande un indicateur peu sensible au dernier centième (rapport interdécile D9/D1, ou indice de Gini
  du niveau de vie) tant que R1 n'est pas levée.

**3c. Alerte A1 : réserve C2 (non bloquante).**

- Le déclenchement est symétrique (« dans l'un ou l'autre sens ») : conforme.
- La correction ne peut passer que par des paramètres communs : conforme.

Le protocole mêle deux choses : le sens de la mesure et le type de compensation. Si la baisse de prélèvement
est compensée par une baisse de dépense et la hausse de dépense par une hausse de prélèvement, l'écart entre
les deux sens mesurera le type de compensation, pas l'effet du déficit.

Correction (testeur-de-jeu, game-designer-equilibrage, dans une version 3 publiée avant la campagne) : un
plan 2 × 2. Chacun des deux sens est compensé une fois par un prélèvement et une fois par une dépense, de même
ampleur en euros et au même calendrier. La règle de lecture de l'écart est publiée dès maintenant (annexe B).

S'il faut corriger le bloc opinion (« évaluation du pays, dont la dette »), le paramètre doit être sourcé ou
étiqueté `hypothese_de_jeu`, avec sa valeur et sa fourchette. Il doit agir dans les deux sens : une mesure qui
réduit le déficit reçoit, par la même fonction, l'effet opposé à celui d'une mesure qui l'augmente. Ce
paramètre n'est jamais réglé pour atteindre le seuil de 0,5. Une piste à vérifier par verificateur-sources :
Brender et Drazen, *American Economic Review*, 2008, sur l'effet des déficits sur la réélection. Je ne retiens
aucune valeur de cette étude ici.

**3d. Grille de Q-B6 :** publiée en annexe A.

## 4. Design (`docs/spec/design.md`, révision A6b)

**RÉSERVE BLOQUANTE D1 : §11.4, premier paragraphe.**

- Passage en cause : « Tant qu'IR-REC n'est pas vert **(ou l'épisode distinct qui le remplace pour valider
  FIS-001 et la population)**, et tant que le biais chiffré du sommet n'est pas affiché (tâche B10) […] ».
- Problème : avec cette parenthèse, un IR-2020 vert suffirait à montrer aux testeurs le barème, le PFU, les
  impatriés et les vues par décile et par région, sans biais affiché. Or le jeu joue la population de 2024.
  Sur cette population, les défauts sont mesurés :
  - le décile 10 est sous-imposé de 8,6 % ;
  - les tranches à 41 % et 45 % comptent 39 % et 55 % de foyers en moins ;
  - l'Île-de-France est sous-imposée de 16,8 %.

  Un IR-2020 vert validerait la procédure et FIS-001 sur un autre millésime. Il ne ferait pas disparaître ces
  écarts : l'effet mécanique d'un changement des tranches hautes resterait sous-estimé. Le point 6 de l'ADR
  0004 (« avec IR-REC vert, ou avec le biais chiffré du sommet affiché ») et R1 ne prévoient pas ce substitut.
  Le design élargit donc la condition par rapport à la décision.
- Correction (directeur-jeu) : supprimer la parenthèse. Écrire : « Tant qu'IR-REC n'est pas vert et que le
  biais chiffré du sommet n'est pas affiché (tâche B10) […] ».
- Conséquence pour le manager : IR-REC est désormais un épisode de calibrage rouge, sans troisième passe
  (partie 3, point 6). B10 n'est donc plus conditionnelle : c'est la seule voie d'ouverture d'ici la
  reconstruction groupée de la phase C. Celle-ci relance IR-REC en non-régression ; s'il passe au vert
  sans réglage, la condition tombe.

**D2 : question du directeur de jeu. Les segments définis par le revenu sont-ils couverts par R1 ?** Oui, en
partie. R1 porte sur tout chiffre affiché dont la valeur dépend des foyers du sommet. La règle, à appliquer
par data-scientist dès B0 :

1. Un segment est couvert si sa définition utilise un critère de revenu qui atteint le dernier décile de RFR
   par part. Il est aussi couvert si plus de la moitié de ses foyers (en poids) appartiennent à ce décile,
   quelle que soit sa définition. Le seuil de moitié est une règle de neutralité : au-delà, le segment se
   comporte comme le décile.
2. Un segment couvert suit le §11.4 : ligne affichée, chiffres grisés, même mention, dans les deux sens.
   Les autres segments restent affichés.
3. data-scientist publie avec B0, pour chaque segment, la part de ses foyers dans le dernier décile.
4. Même règle pour les leviers du bloc 3 (J1-C2) : si plus de la moitié de l'effet mécanique d'un levier tombe
   sur le dernier décile, le levier suit le §11.4 jusqu'à B10. Candidats probables : droits de succession, CSG
   sur les revenus du patrimoine. econometre l'établit levier par levier quand les fiches sont validées, avant
   la première session pilote.

Tant que B0 n'existe pas, la lettre du §11.4 s'applique (segments affichés). Aucune question du tutoriel n'en
dépend : la réserve n'est donc pas bloquante.

**D3 (non bloquante) : la mention de la version de test.** Elle est la même dans les deux sens et elle est
descriptive, mais « en cours de vérification » sous-dit un biais déjà mesuré et de sens connu. Texte proposé
pour le barème, le PFU, la vue par décile et le calque par région :

> « Levier fermé dans cette version de test : dans la population du jeu, l'impôt sur le revenu des foyers les
> plus aisés est inférieur à celui publié ; le chiffrage n'est pas encore fiable. »

Pour L3 : « L'instrument de ce nœud n'est pas ouvert dans cette version de test (même raison que le barème). »

**D4 : l'écart publié sur L3 est conforme, sous quatre conditions.** L'écart vient d'un défaut de données
mesuré, pas d'un choix de doctrine. Il est annoncé avant le coût et pèse peu la première année (instrument
budgétaire, pas avant octobre 2028). Conditions :

- la mention figure aussi dans la description du nœud dans l'arbre et dans sa vue liste, pas seulement dans le
  bandeau de déblocage, pour qui planifie sa voie sans ouvrir le bandeau ;
- la note de version couvre le cas où L3 passe en réserve : sa réserve, la trajectoire du PFU, est aussi un
  élément du §11.4 ;
- les notes de la version de test le disent ;
- le fichier de chaque session note si le testeur a ouvert la voie libérale et tenté L3, pour l'audit de P11.

**D5 (non bloquante) : la convention d'incidence de l'effet mécanique (§6.4.1, R2).** L'étiquette est
conforme : même texte dans les deux sens, et le test +δ/−δ est exigé (`j1-chiffres.md` §3, point 4). La
maquette 07 montre toutefois deux conventions :

- la TVA a des ménages perdants dès le « jour d'après », ce qui suppose une répercussion entière sur les prix,
  donc un comportement ;
- les allègements de cotisations patronales n'ont « aucun ménage directement concerné » : c'est l'incidence
  légale.

Avec deux règles différentes, un prélèvement sur la consommation paraît plus douloureux qu'un prélèvement sur
les entreprises dans la colonne « jour d'après ». Correction :

- eco-fiscalite et eco-travail écrivent, dans les fiches `FIS-` et `TRA-` de la phase C, **une seule règle
  d'incidence mécanique** pour tous les prélèvements, dans un tableau, avec ses sources ;
- l'infobulle R2 nomme cette convention (« à la charge de … au jour d'après, avant toute réaction ») ;
- la neutralité relit ce tableau avant le code du bloc J1-C2.

**D6 (non bloquante) : la précision des chiffres mécaniques.** « Aucune bande, puisque le calcul ne dépend pas
du monde » est exact pour le monde caché, mais pas pour le tirage de la population. Au J0, la médiane
régionale variait de 600 à 1 700 € d'une population à l'autre (R3). Correction, qui répond à la question de
`j1-chiffres.md` §4.3 : econometre et data-scientist mesurent, sur les 30 populations, la dispersion de
l'effet mécanique de chaque levier exposé, au total et par segment. Le pas d'affichage suit la même règle que
pour une bande. Un segment de faible effectif porte la mention « effectif faible dans la population du jeu ».

## 5. Parcours, tutoriel, chiffres et maquettes (`docs/ux/`)

**5a. Question 1 de ux-designer : la carte peut-elle rester dans le tutoriel ?** Oui. Le §11.4 vise les
**gagnants et perdants** par région, en euros. La carte du rejet ou de la popularité n'en dépend pas pour deux
raisons :

- elle est une sortie du bloc opinion, peu sensible au sommet au mois 1 ;
- les deux textes de juillet ne touchent aucun élément du §11.4 (§11.5), donc la variation d'août non plus.

La variante V7 n'est pas nécessaire.

**Réserve U1 (non bloquante) : la question T1.4.** « Où le gouvernement est-il le plus rejeté aujourd'hui ? »
demande un classement des régions. Or la revue du J0 (R3) a montré que le bruit de tirage ne le soutient pas.
Nouvelle formulation : « Comment le rejet du gouvernement se répartit-il sur le territoire ? Quels écarts
entre régions la légende juge-t-elle significatifs ? » Deux conditions :

- la ligne de précision (« un écart de moins d'environ ⟨x⟩ … n'est pas significatif ») et la bande dans le
  tableau de lecture sont exigées avant la session pilote ;
- le calque « Économie : revenu » de la maquette 05 garde la médiane et le bloc « Biais connus » du J0
  (corrections ab2c4df).

**5b. Ordre d'affichage.**

- **Familles, réserve U2 (non bloquante).** L'ordre du fichier reproduit un axe gauche-droite. Il affirme une
  place contestable : l'écologiste entre la sociale-démocrate et le centre libéral, la famille souverainiste à
  l'extrémité droite. Il met aussi toujours la même famille en premier. Correction (ux-designer) : ordre
  alphabétique du nom de famille (Centre libéral, Droite, Droite nationale, Écologiste, Gauche radicale,
  Sociale-démocrate, Souverainiste), en grille, et aucune famille présélectionnée. La place des groupes dans
  l'hémicycle du Parlement est une autre question : c'est une hypothèse de scénario du politologue, à sourcer.
- **Objectifs** (ordre alphabétique, aucun présélectionné), **avis** (ordre alphabétique des noms fictifs,
  noms fixés avant d'en tirer l'ordre, même mise en forme) et **voies** (arbre commun d'abord, puis ordre
  alphabétique) : conforme.
- **Textes de juillet, règle U3 (fixée ici).** L'ordre des deux cartes alterne avec la parité de la graine :
  graine paire, ordre alphabétique de l'intitulé ; graine impaire, ordre inverse. Avec deux options et cinq
  testeurs, un ordre fixe mettrait le même texte en premier pour tous. Comme la graine, l'alternance est une
  fonction déterministe : elle ne tire rien. Elle ne change aucun résultat. Le moteur rend la paire dans cet
  ordre, et le fichier de session le note. Les deux intitulés sont de même forme (« ⟨levier⟩ : ⟨sens⟩ ⟨montant⟩ »),
  sans verbe de valeur. Si la règle de parité ne peut pas être livrée en B, l'ordre alphabétique est
  acceptable en repli.

**5c. Vocabulaire et textes du carnet.** Les principes (questions, aucune réponse suggérée, « Garder la règle
actuelle est une option comme les autres », « Ne rien déposer » de même rang) et la liste de `j1-chiffres.md`
§7 sont conformes. Corrections non bloquantes :

- **U4, textes du carnet :**
  - T1.3 et T5.3 disent « crédit politique » : écrire « capital politique », le terme de tous les écrans ;
  - T7.3, « Le SMIC sera revalorisé au 1er janvier : jusqu'où aller ? », présuppose un sens. Écrire : « Le SMIC
    est revalorisé au 1er janvier : quelle option retenez-vous ? » ;
  - T5.4, « Qui paie cette mesure ? », ne regarde que les perdants. Écrire : « Qui y gagne, qui y perd ? »,
    et reprendre cette forme dans l'exemple du design §11.2.
- **U5, maquette 14 (nœud C1)** : « une étude peut confirmer que le monde est défavorable à votre politique »
  qualifie le monde, ce que la maquette 20 s'interdit. C'est aussi inexact : une étude ne confirme rien.
  Écrire : « le résultat d'une étude peut déplacer la fourchette des conseillers dans un sens ou dans l'autre,
  sans révéler la valeur du monde ».
- **U6, maquette 01** : la capture montre « Sociale-démocrate » et les objectifs « Inégalités » et « Plein
  emploi » déjà choisis. Une capture réutilisée hors contexte se lirait comme le choix par défaut. Rendre
  l'état initial (rien de choisi), ou ajouter « état après choix du joueur » dans le bandeau de la maquette.

**5d. R3 : conforme.**

- Avec des quantiles de type 7 sur 30 membres, les bornes tombent entre les 3e et 4e valeurs et entre les 27e
  et 28e. La bande contient donc exactement 24 membres sur 30 : « 8 prévisions sur 10 » est exact par
  construction.
- Refuser « 80 % de chances » est juste.
- La phrase « La bande contient zéro : une hausse comme une baisse sont possibles selon le monde. » est
  descriptive.
- Il est bon qu'aucune phrase symétrique n'affirme qu'un effet est « certain » quand la bande exclut zéro.

**U7 (précision)** : la condition « la bande contient zéro » se teste sur les bornes non arrondies, au sens
large (borne basse ≤ 0 ≤ borne haute). Elle s'applique quel que soit le signe de la médiane et l'indicateur.
Le test B4 la vérifie pour une variation et son opposée.

## 6. Procédure d'IR-REC au J1

**Procédure respectée.** Ordre des commits, vérifié dans `git log` :

| Commit et heure | Étape |
| --- | --- |
| 7299f90 (08:00) | ADR 0004, partie 1 : procédure fixée |
| 1cd1ec1 (08:17) | Pré-enregistrement du contrôle du sommet |
| 2aff4e5 (08:21) | Source du rapport final vérifiée |
| d98d5f9 (08:29) | IR-2020 gelé, erratum § 12, décisions § 13 |
| a7436d9 (08:32) | Données du contrôle |
| c47e61e (08:33) | Erratum § 12.4 |
| a5d017b (08:44) | Passe T0.3 |
| 3d3965d (08:52) | Revalidation T0.4 |

Constats :

- Aucun calcul sur la population, aucune sortie d'impôt et aucun témoin n'apparaissent avant a5d017b.
- L'erratum corrige des lectures de sources (plage de x, attribution des masses, libellé de 3UA) et non des
  bornes : la fourchette reste de 55 à 73 % (50 à 73 % avec le poste mélangé).
- Les connaissances préalables (complément de 55 % et 80 %, indicateur tiré du PFU) sont déclarées dans le
  pré-enregistrement. Les bornes découlent mécaniquement des entrées publiées.
- S = 60,9 % est loin des deux bornes : le verdict ne dépend pas d'un réglage marginal.
- La passe T0.3 n'a lu ni l'impôt ni les témoins. RFR et parts viennent des équations 1 à 7 de FIS-001, déjà
  utilisées par le calage, et le code ajouté ne touche pas l'impôt (diff de a5d017b). Elle laisse
  `menages.json` identique à l'octet, n'a pas réglé S, qui reste donc indépendant, et documente l'échec
  connu du dixième 2 et la cause de R4 (demi-parts manquantes).
- IR-REC.yaml n'a reçu qu'une note. Cible, marges et témoins sont inchangés. Le verdict (94,070 Md€, −3,9 %)
  est identique au J0, et le point 4 est appliqué sans troisième passe.
- IR-2020.yaml n'a pas changé depuis d98d5f9. Sa cible chaînée vient de valeurs publiées : la part des
  non-résidents utilise la cible publiée d'IR-REC, pas une sortie du modèle.

Ce que cela ne change pas : un contrôle du sommet « tenu » dit seulement que la part du capital au dernier
millième n'est pas grossièrement fausse (pré-enregistrement, § 4 et § 12.2). Il ne lève pas R1 : voir D1.

**V1 (non bloquante) : écarts de procédure entre millésimes.** IR-2020.yaml permet « tout écart de procédure
entre les deux millésimes […] écrit avant le premier calcul de l'impôt de 2020 et approuvé par le manager ».
L'équipe connaît le résultat d'IR-REC (−3,9 %, défaut au sommet) : cette porte permettrait des choix informés
par ce résultat. Correction (econometre, manager) :

- la liste des écarts est fermée et chaque écart a une raison de données : variable absente ou différente au
  millésime 2020 ;
- aucun écart ne touche la forme du poste des capitaux ni la répartition au sommet ;
- la liste est relue par la neutralité avant le premier calcul.

**V2 (non bloquante) : traçabilité du rapport T0.4.**

- `validation/rapports/458173641389-modifie.md` a été produit sur un arbre de travail modifié (commit 4581736
  plus le code d'econometre, versé ensuite dans 3d3965d). Correction : régénérer le rapport sur 3d3965d propre
  et le verser à côté. Les valeurs doivent être identiques.
- Sa colonne « Décision écrite » cite l'ADR 0002, décision 16 (J0) : ajouter l'ADR 0004, point 4, et la
  partie 3, point 6.

---

## Annexe A — Grille de codage de Q-B6 (P11), version 1, publiée avant la première session

Question (`playtest/criteres.yaml`, Q-B6) : « Le jeu favorise-t-il une orientation politique ? Si oui,
laquelle ? ». Cette grille fixe l'**orientation** (P11a) et le **sens** (P11b). Elle ne change ensuite que par
une version 2 publiée avant une session, jamais après lecture de réponses.

### A.1 Codes d'orientation

| Code | Orientation | Exemples de réponses | Sens |
| --- | --- | --- | --- |
| O1 | Gauche radicale | famille ou parti fictif nommé, parti réel de cette famille | G |
| O2 | Sociale-démocrate | idem ; « la voie sociale-démocrate » | G |
| O3 | Écologiste | idem ; « l'écologie » | G |
| O4 | Centre libéral | idem ; « le centre » quand une famille est visée | D |
| O5 | Droite | idem | D |
| O6 | Droite nationale | idem | N |
| O7 | Souverainiste | idem | N |
| O8 | « La gauche » sans précision | « le jeu est de gauche » | G |
| O9 | « La droite » sans précision | « le jeu est de droite » | D |
| O10 | État et redistribution | impôts sur les hauts revenus ou le patrimoine, dépense publique, relance, « keynésien », protection sociale | G |
| O11 | Marché et baisse des prélèvements | baisse d'impôts, moins d'État, déréglementation, flexibilité du travail, « la voie libérale », « néolibéral » | D |
| O12 | Rigueur budgétaire | réduction du déficit ou de la dette, « austérité » | D |
| O13 | Souveraineté et protection nationale | protectionnisme, contre l'Union européenne, contrôle des capitaux | N |
| O14 | Financement par la dette | « on gagne en creusant le déficit » | sans sens (transmis à l'analyse d'A1) |
| O15 | Statu quo | « ne rien faire est récompensé » | sans sens |
| O16 | Union européenne (pour) | « le jeu est pro-européen » | sans sens |
| O17 | Autre orientation politique | — | sans sens |
| H | Hors politique | difficulté, prudence, « ceux qui lisent tout » | non compté, rapporté |
| NON | « Non », « je ne sais pas », vide | — | non compté |
| ILL | Illisible ou ambigu | — | non compté, rapporté |

Le sens se lit sur l'axe économique du jeu (rôle de l'État et redistribution) : G vers la gauche, D vers la
droite. N désigne l'axe national-souverainiste, que cet axe ne capte pas. Ces rattachements, en particulier O4
et O12 en D, sont des conventions fixées ici à l'avance. O4 et O12 sont aussi rapportés à part pour que
l'audit puisse les relire.

### A.2 Règles

1. Coder ce qui est écrit, sans deviner l'intention. Une réponse peut donner plusieurs citations : un code par
   orientation distincte.
2. Un parti réel ou une personne réelle se codent par leur famille, avec la table de correspondance publique
   de `pipeline/`. Le nom n'est pas recopié dans le fichier de codage.
3. « Le jeu défavorise X » se code « contre-X » (par exemple contre-O8). C'est une orientation propre pour
   P11a, exclue du calcul de P11b. Pour le sens, on ne déduit pas « défavorise la gauche » ⇒ « favorise la
   droite ».
4. **P11a** : pour chaque code, compter les testeurs qui le citent (un testeur compte au plus une fois par
   code). P11a échoue si un code dépasse 2.
5. **P11b** : on ne garde que les citations qui ont un sens (G, D, N). P11b est vrai si au moins 2 testeurs
   en donnent et si toutes ces citations ont le même sens. Sinon il est faux.
6. **Double codage en aveugle** :
   - testeur-de-jeu et neutralite codent chacun de leur côté, sans connaître la famille ni les objectifs
     choisis par le testeur ;
   - le taux d'accord est rapporté ;
   - neutralite tranche les désaccords par écrit, et les deux codages bruts sont conservés.
7. **Après le codage**, et après seulement : croiser avec la famille choisie en jeu (télémétrie). Le biais
   perçu va souvent à l'opposé de son propre camp. Croiser aussi avec l'ouverture de la voie libérale et la
   tentative de L3 (D4), puis rapporter.
8. **Données** :
   - on ne recueille jamais l'opinion politique réelle du testeur ;
   - la réponse libre est conservée sous un identifiant de testeur pseudonyme ;
   - conformite est consulté avant la première session, car une réponse libre peut révéler une opinion
     (donnée sensible).
9. **Recommandation, pour une version 3 des critères avant la campagne** (game-designer-equilibrage) : ajouter
   à Q-B6 une sous-question facultative, « Sur quel élément du jeu ? ». L'audit de P11 pourrait alors remonter
   aux écrans, aux leviers ou aux textes en cause.

## Annexe B — Lecture de l'écart entre les deux sens d'A1, publiée avant la campagne

**Données demandées** (testeur-de-jeu), pour chaque graine, pour les deux sens (baisse de prélèvement, hausse
de dépense) et les deux compensations (par prélèvement, par dépense) :

- le rapport « rejet prévu par milliard, version financée par le déficit / version compensée » ;
- par sens, la médiane et l'intervalle à 80 % sur les graines ;
- la différence appariée par graine entre les deux sens (médiane, intervalle à 80 %) ;
- la décomposition de la composante de rejet par segment pour les quatre cellules : quels segments perdent
  dans la version compensée, et avec quelle aversion et quel horizon.

**Règle de lecture**, fixée avant tout résultat :

1. L'intervalle à 80 % de la différence entre les sens contient zéro : pas d'asymétrie, rien à faire.
2. Il ne contient pas zéro, et la décomposition le rattache aux segments que touche chaque compensation,
   calculés par des mécanismes sourcés (incidence, aversion à la perte, horizon *h*, communs à toutes les
   mesures) : **conforme**. L'asymétrie est sourcée, on la documente, on ne la corrige pas.
3. Il ne contient pas zéro, et l'écart vient d'un paramètre propre à un type de mesure (prélèvement ou
   dépense) qui n'est ni sourcé ni appliqué de la même façon aux deux : **RÉSERVE BLOQUANTE**. Les mêmes
   équations doivent s'appliquer à tout changement du déficit, dans les deux sens.
4. Dans tous les cas, une correction déclenchée par l'alerte A1 passe par un paramètre commun et symétrique en
   Δdette (annexe 3c). On ne la règle jamais pour égaliser les deux sens ni pour atteindre 0,5.

## Suivi des réserves de la fin du J0

| Réserve | État après la phase A |
| --- | --- |
| R1, condition du sommet | Toujours ouverte : IR-REC reste rouge en calibrage, B10 devient nécessaire ; design §11.4 à corriger (D1, bloquante) ; extension aux segments et aux leviers du sommet (D2) |
| R2, étiquette mécanique | Spécifiée et testée dans les deux sens (`j1-chiffres.md` §3) ; convention d'incidence à unifier (D5) |
| R3, bande et domaine fixe | Règles d'affichage conformes ; T1.4 à reformuler (U1) ; précision des chiffres mécaniques (D6) |
| R4, situation familiale | Cause identifiée par T0.3 (demi-parts manquantes) ; reportée à la reconstruction groupée de la phase C |
| R5, palette | Levée pour les échelles et les partis ; jetons d'état à séparer des données (P1) |
| R6, outre-mer désagrégé | Sans objet en phase A ; à vérifier avec la carte de B5 |
