# J1-N10 : équilibre global des répliques partisanes (démo « Budget 2028 »)

Date : 2026-12-15. Auteur : narrative-designer (version du prompt 2). Statut : **proposition**, à relire par `neutralite` par lot.
Textes : `content/i18n/fr/textes/evenements.yaml` ; définitions : `content/textes/evenements.yaml` (champs `camp`, `nuance`, `registre`
de chaque fragment). Les tableaux ci-dessous se recomptent à partir de ces champs.

## 1. Règle appliquée

Décision de l'humain du 2026-12-15 : les syndicats, le patronat, les centres d'études, les journaux, les ministres et les
partis parodiques peuvent avoir un point de vue tranché, de la mauvaise foi et de l'humour. La règle est l'**équilibre global**,
pas l'équilibre texte par texte.

- **Outrance** : réplique de mauvaise foi, d'exagération ou d'humour qui moque une posture du camp (le rapport qui « donne
  raison » quoi qu'il dise, l'arbitre qui siffle toujours du côté prévu, la une qui promet plus que l'article).
- **Bonne foi** : réplique qui reconnaît un fait ou une limite et dit une demande défendable du camp.
- **Factuel** : paragraphe sans voix de camp (constat par emplacements, règle du jeu, état de la ministre).
- Chaque camp a le **même nombre d'outrances et de répliques de bonne foi, à une près**, et chaque voix (un parti, un syndicat, une
  organisation patronale, une rédaction) qui a deux répliques ou plus en a une de chaque ; les quatre centres d'études ont une
  réplique chacun, deux d'outrance et deux de bonne foi.
- **Le déclenchement ne lit ni le sens ni la famille d'une mesure** : une réplique est tirée au poids égal dans le lot de
  l'événement, et E6 ne lit que l'identité du groupe dont la demande vient d'être formulée. Quand une réplique lit un sens (E7),
  la même phrase sert la hausse et la baisse, et chaque camp réagit aux deux.
- Aucun texte n'annonce un effet que le moteur ne calcule pas : chaque simplification d'un événement qui porte des répliques
  dit qu'elles sont une mise en scène sans effet sur un chiffre. Aucune réplique ne présente une mesure comme « le programme »
  d'un parti. Aucune personne réelle ; partis de `content/i18n/fr/entites.yaml` seulement ; organisations fictives
  (section `institutions`), à contrôler par `conformite` (homonymie) avant la démo.

## 2. Tableau d'équilibre

| Camp | Outrance | Bonne foi | Total | Événements où il parle |
| --- | --- | --- | --- | --- |
| Gauche (La France Indignée, Parti Sociétaire) | 3 | 2 | 5 | E1, E5, E6, E10 |
| Centre (Le Renouvellement) | 2 | 2 | 4 | E4, E5, E6, E8 |
| Droite (Les Constitutionnels, Rassemblement Hexagonal, Debout le Pays) | 3 | 3 | 6 | E1, E6, E7, E10 |
| Écologistes (Les Écologiques) | 2 | 2 | 4 | E5, E6, E8, E4 K3 |
| Syndicats | 2 | 2 | 4 | E4, E7, E10, E4 K3 |
| Patronat | 2 | 2 | 4 | E4, E8, E10, E4 K3 |
| Think tanks | 2 | 2 | 4 | E1, E5, E7, E4 K3 |
| Journaux | 3 | 3 | 6 | E1, E2, E4, E7, E8 |
| Listes Variées (hors équilibre des camps) | 0 | 1 | 1 | E6 |
| **Ensemble** | **19** | **19** | **38** | |

Lecture :
- les camps « gauche », « centre », « droite » et « écologistes » regroupent les huit partis de `content/partis.yaml` ; « Listes
  Variées » n'a qu'une réplique (E6) et n'entre pas dans l'équilibre ;
- chaque camp parle dans 4 événements au moins ; chaque autre événement qui porte des répliques en donne quatre, de quatre camps
  (E2 en donne deux, de deux journaux ; E6 en donne une, celle du groupe qui demande, parmi huit) ;
- E4 penche vers la bonne foi (trois répliques sur quatre), E5 vers l'outrance : l'équilibre se lit sur l'ensemble, pas dans un lot.

### 2.1 Équilibre à l'intérieur des camps

| Camp | Voix | Outrance | Bonne foi |
| --- | --- | --- | --- |
| Gauche | France Indignée, Sociétaires | Sociétaires, France Indignée, Sociétaires | France Indignée, Sociétaires |
| Centre | Renouvellement | Renouvellement, Renouvellement | Renouvellement, Renouvellement |
| Droite | Constitutionnels, Debout le Pays, Rassemblement Hexagonal | Constitutionnels, Rassemblement Hexagonal, Debout le Pays | Constitutionnels, Debout le Pays, Rassemblement Hexagonal |
| Écologistes | Écologiques | Écologiques, Écologiques | Écologiques, Écologiques |
| Syndicats | syndicat combatif, syndicat réformiste | syndicat combatif, syndicat réformiste | syndicat réformiste, syndicat combatif |
| Patronat | grandes entreprises, petites entreprises | petites entreprises, grandes entreprises | grandes entreprises, petites entreprises |
| Think tanks | demande, offre, transition, équilibres budgétaires | demande, offre | équilibres budgétaires, transition |
| Journaux | presse de gauche, presse du soir, presse nationale-populaire, presse économique | presse économique, presse de gauche, presse du soir | presse du soir, presse nationale-populaire, presse de gauche |
| Listes Variées | Listes Variées | — | Listes Variées |

## 3. Les répliques, une par une

Colonnes : fragment, événement, voix, registre, texte. Les emplacements `{…}` sont remplis par le moteur ; le nom des
organisations et des partis vient de `entites.yaml`, jamais du fragment (fragment : `constantes`).

### Gauche

| Fragment | Événement | Voix | Registre | Texte |
| --- | --- | --- | --- | --- |
| `e1.reaction.gauche` | E1 | France Indignée | bonne foi | Chez {parti, forme, defini}, on reconnaît à la Cour de la rigueur dans les chiffres et on lui reproche, poliment, de ne jamais chiffrer ce qu'une dépense évite. |
| `e5.reaction.gauche` | E5 | Sociétaires | outrance | Chez {parti, forme, defini}, on salue l'avis comme un arbitre qui siffle toujours du côté que l'on avait prévu, et on réclame déjà un deuxième arbitre. |
| `e6.voix.gauche_radicale` | E6 | France Indignée | outrance | Le porte-parole parle d'un « moment de vérité » et d'un gouvernement qui « négocie avec sa propre ombre » ; la concession demandée, dit-il, est un minimum, dont il ne dit pas le maximum. |
| `e6.voix.sociale_democratie` | E6 | Sociétaires | bonne foi | Le porte-parole explique que son groupe préfère un texte amendé à un texte rejeté, et que cette concession est la condition d'un accord qui tienne. |
| `e10.reaction.gauche` | E10 | Sociétaires | outrance | Chez {parti, forme, defini}, on exige que l'État « ne laisse aucun territoire seul » et on dépose une demande de mission d'information, qui s'ajoutera à toutes celles de la session. |

### Centre

| Fragment | Événement | Voix | Registre | Texte |
| --- | --- | --- | --- | --- |
| `e4.reaction.centre` | E4 | Renouvellement | bonne foi | Chez {parti, forme, defini}, on reconnaît que la colère est réelle et on propose de rouvrir la discussion sur le texte plutôt que de s'affronter sur le principe. |
| `e5.reaction.centre` | E5 | Renouvellement | outrance | Chez {parti, forme, defini}, on rappelle qu'une hypothèse se juge à la publication et non à l'avis, et on prépare déjà plusieurs communiqués, selon le résultat d'avril. |
| `e6.voix.centre_liberal` | E6 | Renouvellement | bonne foi | Le porte-parole dit qu'il faut un compromis et présente la demande comme telle : un point de départ pour discuter, qui ne fera pas plaisir à tout le monde. |
| `e8.reaction.centre` | E8 | Renouvellement | outrance | Chez {parti, forme, defini}, on rappelle que la perspective est un avis sur la trajectoire et non une sanction, avant de la citer dans chaque communiqué de la semaine. |

### Droite

| Fragment | Événement | Voix | Registre | Texte |
| --- | --- | --- | --- | --- |
| `e1.reaction.droite` | E1 | Constitutionnels | outrance | Chez {parti, forme, defini}, on dit l'avoir écrit avant la Cour, on le redira après elle, et on trouve le rapport un peu court sur les conclusions. |
| `e6.voix.droite` | E6 | Constitutionnels | bonne foi | Le porte-parole juge la demande de bon sens et précise qu'il ne la présente pas comme un ultimatum, mais comme la base d'une discussion sérieuse. |
| `e6.voix.droite_nationale` | E6 | Rassemblement Hexagonal | outrance | Le porte-parole dit que son groupe n'est pas dans la combine, que c'est pour cela qu'on l'écoute enfin, et que la demande tient en une ligne, ce qui est déjà plus que les autres. |
| `e6.voix.souverainistes` | E6 | Debout le Pays | bonne foi | Le porte-parole indique que la décision se prend ici et se défend ici, et que la demande vise à ce que le texte puisse être expliqué devant les électeurs. |
| `e7.reaction.droite` | E7 | Debout le Pays | outrance | Chez {parti, forme, defini}, on lit {sens, select, hausse {un excédent qui revient au pays réel} baisse {la preuve que l'argent du pays est mal employé} other {un écart}} ; dans les deux cas, la conclusion était rédigée avant la publication. |
| `e10.reaction.droite` | E10 | Rassemblement Hexagonal | bonne foi | Chez {parti, forme, defini}, on demande que l'État dise, site par site, quels emplois sont en jeu avant toute annonce nationale, et que les élus locaux soient associés dès le départ. |

### Écologistes

| Fragment | Événement | Voix | Registre | Texte |
| --- | --- | --- | --- | --- |
| `e4_k3.reaction.ecologistes` | E4 K3 | Écologiques | outrance | Chez {parti, forme, defini}, on se réjouit de voir autant de monde dans la rue et on rappelle qu'on y était déjà pour le climat, avec un cortège plus petit mais mieux trié. |
| `e5.reaction.ecologistes` | E5 | Écologiques | bonne foi | Chez {parti, forme, defini}, on lit l'avis avec attention et on demande qu'il soit complété, la prochaine fois, par une vue plus longue que l'année budgétaire. |
| `e6.voix.ecologistes` | E6 | Écologiques | bonne foi | Le porte-parole dit que son groupe vote ce qui tient compte des conséquences à long terme, que cette demande en fait partie, et il admet qu'elle fera moins de bruit qu'un cortège. |
| `e8.reaction.ecologistes` | E8 | Écologiques | outrance | Chez {parti, forme, defini}, on fait remarquer que l'agence note la dette financière avec une précision que personne n'applique à l'autre dette, celle que l'on laisse aux générations suivantes. |

### Syndicats

| Fragment | Événement | Voix | Registre | Texte |
| --- | --- | --- | --- | --- |
| `e4.reaction.syndicat` | E4 | syndicat combatif | outrance | Pour {acteur, forme, defini}, la rue est le seul guichet qui répond encore, et le cortège porte une pancarte disant que la concertation s'est tenue dans un tableur. |
| `e4_k3.reaction.syndicat` | E4 K3 | syndicat réformiste | bonne foi | Pour {acteur, forme, defini}, l'appel est un dernier recours : les délégués disent avoir demandé un rendez-vous avant le texte et attendre encore une réponse. |
| `e7.reaction.syndicat` | E7 | syndicat réformiste | outrance | Pour {acteur, forme, defini}, {sens, select, hausse {si les recettes montent, c'est que quelqu'un a payé : la question est de savoir qui} baisse {si les recettes baissent, c'est que quelqu'un n'a pas payé : la question est de savoir qui} other {l'écart pose la question de savoir qui a payé}} ; dans les deux cas, la réponse tient en un cycle de négociation. |
| `e10.reaction.syndicat` | E10 | syndicat combatif | bonne foi | Pour {acteur, forme, defini}, quel que soit le sens de l'annonce, les salariés du site attendent d'abord un calendrier et un interlocuteur. |

### Patronat

| Fragment | Événement | Voix | Registre | Texte |
| --- | --- | --- | --- | --- |
| `e4.reaction.patronat` | E4 | grandes entreprises | bonne foi | Pour {acteur, forme, defini}, la mesure se discute, mais pas dans l'urgence : les entreprises demandent de la visibilité sur le calendrier et une concertation avant le texte, pas après. |
| `e4_k3.reaction.patronat` | E4 K3 | petites entreprises | outrance | Pour {acteur, forme, defini}, tout arrêt de travail pèse d'abord sur les petites entreprises, et le communiqué en chiffre déjà le coût sans dire d'où viennent ses chiffres. |
| `e8.reaction.patronat` | E8 | grandes entreprises | outrance | Pour {acteur, forme, defini}, la perspective montre qu'il faut rassurer les marchés, et il se trouve que les marchés rassurés ressemblent beaucoup à ses propres recommandations. |
| `e10.reaction.patronat` | E10 | petites entreprises | bonne foi | Pour {acteur, forme, defini}, les petites entreprises voisines vivent de ce site dans les deux cas, et demandent à être informées avant la presse, pas après. |

### Think tanks

| Fragment | Événement | Voix | Registre | Texte |
| --- | --- | --- | --- | --- |
| `e1.reaction.think` | E1 | équilibres budgétaires | bonne foi | Pour {acteur, forme, defini}, le rapport a le mérite de séparer ce qui est mesuré de ce qui est supposé ; la note rappelle qu'une prévision de solde se lit avec sa bande, jamais sans elle. |
| `e4_k3.reaction.think` | E4 K3 | demande | outrance | Pour {acteur, forme, defini}, la mobilisation se mesure en tracts, en cortèges et en notes de synthèse dont la dernière demande de relire les précédentes. |
| `e5.reaction.think` | E5 | offre | outrance | Pour {acteur, forme, defini}, l'avis confirme ce que ses notes écrivent depuis longtemps, quelle que soit la position de l'hypothèse ; la note de réponse était rédigée avant la parution. |
| `e7.reaction.think` | E7 | transition | bonne foi | Pour {acteur, forme, defini}, un écart de recettes {sens, select, hausse {au-dessus} baisse {au-dessous} other {en dehors}} de la bande ne fait pas une tendance : la note invite à attendre les publications suivantes avant de réviser une prévision. |

### Journaux

| Fragment | Événement | Voix | Registre | Texte |
| --- | --- | --- | --- | --- |
| `e1.reaction.journal` | E1 | presse économique | outrance | À la une de {acteur, forme, defini} : « La Cour a parlé, le Parlement fera semblant d'écouter ». L'éditorial vante la rigueur et déplore sa rareté. |
| `e2.presse.soir` | E2 | presse du soir | bonne foi | Dans {acteur, forme, defini}, l'éditorial rappelle la présomption d'innocence et demande que l'enquête aille vite, quel que soit le résultat. |
| `e2.presse.echo` | E2 | presse de gauche | outrance | Dans {acteur, forme, defini}, la une parle d'un gouvernement qui « protège les siens » avant même d'avoir lu le dossier ; le dossier, précise l'article, n'est pas public. |
| `e4.reaction.journal` | E4 | presse nationale-populaire | bonne foi | Dans {acteur, forme, defini}, la une montre un cortège et l'éditorial demande que le gouvernement reçoive toutes les parties avant de décider, y compris celles qui ne défilent pas. |
| `e7.reaction.journal` | E7 | presse du soir | outrance | Dans {acteur, forme, defini}, la une parle {sens, select, hausse {d'une « cagnotte »} baisse {d'un « trou »} other {d'un écart}} ; l'article précise, dans sa dernière phrase, qu'il s'agit d'un seul mois. |
| `e8.reaction.journal` | E8 | presse de gauche | bonne foi | Dans {acteur, forme, defini}, l'éditorial rappelle que la perspective d'une agence est un avis parmi d'autres, et qu'il se lit à côté de ceux des conseillers et de la Cour des comptes. |

### Listes Variées

| Fragment | Événement | Voix | Registre | Texte |
| --- | --- | --- | --- | --- |
| `e6.voix.divers` | E6 | Listes Variées | bonne foi | Le porte-parole d'une liste sans étiquette nationale commune dit que son groupe vote texte par texte, et que cette demande est celle de ses élus sur ce levier. |

## 4. Paires miroir à relire côte à côte

| Paire | Fragments | Ce qui est identique |
| --- | --- | --- |
| Prime de risque, montée et décrue | `k1.constat.a`, `k1.constat.b`, `k1.contributions`, `k1.regle` | Un seul message par rang : le sens n'est qu'un `select` sur trois mots (au-dessus, au-dessous, s'ouvre, se termine). Les trois termes (dette, déficit, instabilité politique) sont cités à égalité ; aucun texte ne désigne un type de mesure. Titres `evenements.k1.titre.hausse` et `.baisse` : même forme. |
| Fermeture et ouverture d'un site | `e10.scene.fermeture`, `e10.scene.ouverture` | Même phrase, mêmes verbes, mêmes élus qui demandent à être reçus. |
| Recommandation tenue ou non | `e3.reco.echouee`, `e3.reco.tenue` | Même phrase, à la négation près, sans « non plus » ni « j'avais raison ». |
| Successeur et partant | `e3.succession.prudente`, `e3.succession.volontariste` | Même structure ; la fourchette présentée d'abord est la seule différence. |
| Trait de la ministre | `e2.trait.*`, `e2b.trait.*` | Même longueur à 10 % près ; aucun mot « prudente » ni « volontariste ». |
| Recettes hors bande | `e7.constat.*`, `e7.reaction.*` | Un `select` sur le sens dans une seule phrase par camp ; la conclusion (« dans les deux cas, … ») est la même mot pour mot. |
| Bandeau de D2 | `evenements.d2.bandeau.ecart` | Un seul message, un `select` : « Économie de » ou « Coût de », même phrase ensuite. |
| Biais affichés | `levier.biais.*` | Chaque phrase dit la hausse et la baisse ; `emissions_fixes` dit que l'effet sur les émissions n'est pas calculé. |

## 5. Couverture des cas

Chaque occasion couvre toutes les combinaisons de ses variables : à chaque rang obligatoire, au moins un fragment est compatible.
Les rangs facultatifs sont volontairement vides pour certaines combinaisons (le paragraphe n'est alors pas affiché).

| Occasion | Variables | Combinaisons | Rangs | Rangs facultatifs |
| --- | --- | --- | --- | --- |
| E1 | comparaison (2) × sens de l'écart (3) | 6 | constat, outils, réactions | aucun |
| E2 | sujet (4) × trait (2) | 8 | introduction, conduite, trait, presse | aucun |
| E2b | sujet (4) × trait (2) | 8 | éléments, rappel, trait | aucun |
| E2c | issue (2) × sujet (4) × trait (2) | 16 | issue (deux variantes par issue) | aucun |
| E3 | cause (2) × trait (2) × hypothèse (3) × recommandation (2) | 24 | lettre, recommandation, succession | recommandation : seulement quand la cause est l'hypothèse |
| E4 | aucune | 1 | appel, règle, réactions | aucun |
| E4 K3 | forme (2) | 2 | appel, règle, réactions | aucun |
| E5 | position (3) | 3 | avis, suite, centrale, réactions | aucun |
| E6 | famille du groupe (8) | 8 | demande, voix du groupe, suite | aucun |
| E7 | sens (2) | 2 | constat, cause, réactions | aucun |
| E8 | sens (2) × prévisions K1 (2) | 4 | perspective, réactions | conseillers : seulement si la prévision K1 existe |
| E9 | décret (D1 seul) | 1 | demandes, engagement | aucun |
| E10 | sens (2) | 2 | constat, scène, réactions | aucun |
| K1 | sens (2) × terme dominant (3) | 6 | constat, contributions, règle | aucun |

Pas de fragment pour `decret: d2` dans E9 (revue J1-N8, EV6). Aucun fragment ne contient « grève » en dehors de `e4_k3.appel.greve`
(forme K3, base des salariés ou de la fonction publique) ; aucune clé d'E4 non plus (critère A4 de JEU-002).


## 6. Lot J1-N11 : répartie G6, ministre, rejeu, objectif, journaux (2026-12-15)

Auteur : narrative-designer (version du prompt 2). Statut : **proposition**, à relire par `neutralite` par lot.
Définitions : `content/textes/repartie.yaml`, `voix_ministre.yaml`, `presse_une.yaml`, `rejeu.yaml`, `content/presse/journaux.yaml` ; textes :
`content/i18n/fr/textes/` ; libellés de l'objectif, de la position et des moments : `content/i18n/fr/interface.yaml` (sections `objectif`,
`publication`, `moment`). Les tableaux se recomptent à partir des champs `camp`, `registre` et `bloc` des définitions.

### 6.1 Nombre de fragments par lot

| Lot | Fragments | Détail |
| --- | --- | --- |
| Répartie G6 | 68 | 4 types de fait (texte adopté, décret, publication, crise) × 8 familles × 2 tons (contente, grince) = 64 ; décret salarial : 2 organisations × 2 tons = 4 |
| Voix de la ministre | 39 | accueil (juin), base et scène de la fourchette (septembre), dépôt et recommandation (octobre), bandeau de coût, vote (décembre), publications d'octobre et d'avril, phrase de la lettre, clôture ; 2 traits chacun, sauf la recommandation (un seul texte) |
| Crochet de rejeu | 4 | 2 pour une partie menée à terme, 2 pour une partie arrêtée par la crise ; plus 2 aides de boutons et 4 libellés de quart (hors fragments) |
| Journaux | 72 fragments de « une » (216 champs : titre, titre court, chapo) | 9 types de fait × 6 journaux, une variante ; deuxième variante pour `mise_en_cause`, `mobilisation` et `budget_49_3` ; 6 devises |
| Libellés | environ 70 messages | objectif (états, formes de seuil, panneau, rendez-vous, « Ce qui est en jeu », lancement), position du publié, `mois_repasse`, scrutins, issues, écarts, mentions M7 |

### 6.2 Règle de répartie : ce que le texte lit et ne lit pas

- Le **moteur choisit le groupe** (POL-003 : le plus proche pour la voix contente, le plus éloigné pour la voix qui grince ; un décret salarial
  appelle l'organisation syndicale et l'organisation patronale). Le fragment est indexé par `voix` (famille) et `ton`. **Aucun fragment ne
  lit le sens de la mesure, la famille du joueur ni la voie** : le ton vient du rôle (proche ou éloigné).
- Le **registre** de chaque ligne (outrance ou bonne foi) est fixé pour que **chaque famille ait quatre outrances et quatre répliques de
  bonne foi** sur ses huit lignes : pour une famille de rang pair, la voix contente est en outrance sur le texte adopté et la publication, en
  bonne foi sur le décret et la crise ; l'inverse pour une famille de rang impair. Quelle que soit la mesure, la voix tirée n'est donc pas plus
  souvent l'outrance d'un camp que celle de l'autre.
- Aucune ligne ne présente une mesure comme le programme d'un parti ; aucune n'annonce un effet que le moteur ne calcule pas ; chaque
  ligne tient en 110 caractères au plus, emplacements remplis, pour la bulle de 4 secondes.

### 6.3 Tableau d'équilibre mis à jour (J1-N10 et J1-N11 ensemble)

| Camp | N10 outrance | N10 bonne foi | N11 outrance | N11 bonne foi | Total outrance | Total bonne foi |
| --- | --- | --- | --- | --- | --- | --- |
| Gauche (France Indignée, Parti Sociétaire) | 3 | 2 | 8 | 8 | 11 | 10 |
| Centre (Le Renouvellement) | 2 | 2 | 4 | 4 | 6 | 6 |
| Droite (Constitutionnels, Rassemblement Hexagonal, Debout le Pays) | 3 | 3 | 12 | 12 | 15 | 15 |
| Écologistes (Les Écologiques) | 2 | 2 | 4 | 4 | 6 | 6 |
| Syndicats | 2 | 2 | 1 | 1 | 3 | 3 |
| Patronat | 2 | 2 | 1 | 1 | 3 | 3 |
| Think tanks | 2 | 2 | 0 | 0 | 2 | 2 |
| Journaux, tous bords | 3 | 3 | 36 | 36 | 39 | 39 |
| Listes Variées (hors équilibre des camps) | 0 | 1 | 4 | 4 | 4 | 5 |
| **Ensemble** | **19** | **19** | **70** | **70** | **89** | **89** |

Les 39 fragments de la ministre n'entrent pas au tableau : voix du jeu à ton factuel, sans camp, dont le trait ne se lit qu'à l'ordre des
fourchettes (paires de même longueur à 10 % près, vérifiée sur les emplacements au plus long).

### 6.4 Journaux : bords et équilibre

| Journal (ordre de rotation) | Bord | Bloc | Outrance | Bonne foi |
| --- | --- | --- | --- | --- |
| Écho du Peuple | gauche | gauche et écologie | 7 | 5 |
| Courrier Économique | droite libérale | droite | 5 | 7 |
| Quotidien du Soir | centre | centre et territoires | 5 | 7 |
| Sillon Vert | écologie | gauche et écologie | 5 | 7 |
| Rempart | droite conservatrice | droite | 7 | 5 |
| Gazette des Régions | territoires | centre et territoires | 7 | 5 |

Par bloc : gauche et écologie 12 / 12, droite 12 / 12, centre et territoires 12 / 12. Chaque journal a au moins cinq outrances et cinq
répliques de bonne foi. L'ordre de rotation alterne les blocs (gauche, droite, centre, gauche, droite, centre) : deux « unes » consécutives
ne viennent jamais du même bloc, et la dernière enchaîne sur la première. Chaque journal a ses obsessions (le peuple, les comptes, la
nuance, le long terme, l'autorité, les communes) et réagit au **fait**, pas au camp du gouvernement. Aucun titre ne prête au gouvernement une
mesure, un sens ni un chiffre ; les titres n'emploient « grève » dans aucun cas (seul le chapô le dit, quand la forme du fait est la grève).

### 6.5 Couverture des cas

| Occasion | Variables | Combinaisons | Couvertes |
| --- | --- | --- | --- |
| Répartie, quatre types | voix (8) × ton (2) | 16 par type | oui (64) |
| Répartie, décret salarial | voix (2) × ton (2) | 4 | oui |
| Journaux | type (9) × journal (6) | 54 | oui, au moins une variante |
| Ministre, par moment | trait (2) ; issue du vote (4 + autre) ; position (3 + autre) ; tenue (oui, non) ; fin (terme, crise) | selon le moment | oui, un texte par trait à chaque rendez-vous |
| Rejeu | fin (2) × quart (4) | 8 | oui, le quart est un `select` à `other` |
| Objectif, seuil | sens (2) × signe du seuil (2) | 4 | oui, une forme chacune, sans adjectif |
