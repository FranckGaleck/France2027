# Revue de neutralité de la note « Paradox moderne » (design.md §17) et de la mini-version du J1

- Agent : neutralite (version du prompt 1), revue en lecture seule, tâche J1-N-PDX
- Date : 2026-12-15, branche `j1-budget-2028`
- Relu :
  - `docs/spec/design.md` §17.1 à §17.7 (note du directeur de jeu, commit en cours) ;
  - ADR 0004, partie 3, points 11, 13 et 14.
- Références :
  - `docs/neutralite/revue-b2-j1.md` (N1, N4) ;
  - `docs/mecanismes/revues/POL-j1-neutralite.md` (P1, S1, S3) ;
  - `docs/neutralite/revue-fin-j0.md` (R3).
- **Verdict global : RÉSERVES, dont une BLOQUANTE (MV2).** La règle du §17.6 fige le seuil au dépôt. Le joueur
  peut donc encore agir sur la croissance jugée en avril, ce qui récompense par construction les mesures qui
  la soutiennent à court terme. La réserve bloque la fiche `JEU-` de la phase C, pas la tranche B : la
  ministre comme simple voix du budget (ADR 0004, point 14 a) est conforme. Le reste de la note respecte les
  règles de conception. Les autres réserves portent sur des asymétries de bornage, de saillance et de liste.
  Aucune ne demande de changer un résultat du moteur.

## Verdict par élément

| # | Élément | Verdict |
| --- | --- | --- |
| 1a | Traits : liste commune, tirage indépendant du camp, effets ±1 sur les ressources seulement | conforme ; **réserve non bloquante (PE1)** sur le bornage |
| 1b | Ligne et loyauté (49.3, démission) | conforme ; **réserve non bloquante (PE2)** |
| 1c | Ministre d'ouverture, remaniement | conforme |
| 1d | Scandales : probabilité commune, effet par une fiche POL | conforme ; **réserve non bloquante (PE3)** sur les sujets |
| 2a | Référendum, ordonnances, dissolution | conforme ; une précision (GO1) |
| 2b | Révision constitutionnelle | **réserve non bloquante (GO2)** : exemples orientés |
| 2c | Bras de fer avec l'UE | **réserve non bloquante (GO3)** : bornes d'un seul côté |
| 2d | Sortie de l'Union | conforme sous conditions (**GO4**) |
| 2e | Coûts des grandes options selon la famille | conforme ; condition d'échelle commune (GO5) |
| 3 | Scénarios « Majorité relative fictive » et « Cohabitation » | compatibles avec POL-003 sous conditions (**SC1, SC2**) ; liste des scénarios : **réserve non bloquante (SC3)** |
| 4a | Traits « prudente » et « volontariste », noms des hypothèses | **réserve non bloquante (MV1)** |
| 4b | Règle de jugement en avril (+1/−3, +2/−2, +3/−1) | gain moyen nul exact ; **RÉSERVE BLOQUANTE (MV2)** sur le seuil figé ; condition de test (MV3) |
| 4c | Démission de la ministre | conforme ; **réserve non bloquante (MV4)** sur la lettre |
| 4d | Tranche B : la ministre comme voix du budget, sans règle | conforme |
| 5 | Carte : « ce qui a bougé », marqueurs, flux animés | **réserves non bloquantes (CA1 à CA3)** |

---

## 1. Personnages (§17.1)

Ce qui est conforme :

- **Liste et tirage.** Les traits viennent d'une liste commune, tirés au lancement par un flux. La réserve de
  ministres est la même pour toutes les familles. Les lignes des ministres sont équilibrées levier par levier,
  avec autant de positions en hausse qu'en baisse.
- **Effets des traits.** Ils ne touchent que les ressources, jamais l'opinion, l'économie ni la conversion du
  rejet prévu.
- **Scandales.** La probabilité est la même pour tous, indépendante du camp, du trait et du domaine. L'effet
  sur la popularité passe par une fiche `POL-` commune, comme l'exige la règle 3 du §17.

Aucun trait ni aucun scandale n'est lié à un camp.

**PE1 (non bloquante) : le bornage rend les traits asymétriques.**

- *Gestionnaire ou brouillon.* La plupart des instruments ont une occupation de 0 (« réglage »). Si le −1
  s'arrête à 0 et que le +1 s'applique toujours, « brouillon » pèse plus que « gestionnaire ».
- *Effet sur les voies.* Une voie faite de réglages subit le défaut sans pouvoir profiter de l'atout. Une voie
  faite de dispositifs nouveaux profite des deux. Ce n'est pas un choix sourcé, c'est un effet de bornage.
- *Négociateur ou rigide.* Même risque pour le ralliement, aux bornes 3 et 8.
- **Correction** (`game-designer-systemes`) :
  - n'appliquer les traits de capacité qu'aux instruments dont l'occupation est positive, dans les deux sens ;
  - appliquer le ±1 de ralliement après les bornes, sans les rétablir ensuite ;
  - ajouter un test : le gain d'un atout est égal à la perte du défaut qui lui fait pendant, sur tout instrument
    où le trait s'applique.

**PE2 (non bloquante) : la loyauté baisse avec chaque 49.3.**

- La règle est la même pour tous. Mais une famille qui a peu de sièges (`droite` : 47 ; `souverainistes` :
  0) recourt plus souvent au 49.3. Elle perd donc plus de loyauté, subit plus de démissions, et paie davantage
  en capital et en instabilité.
- Le handicap de l'Assemblée de départ, qui est sourcé, se double ainsi d'une pénalité qui, elle, est une règle
  de jeu non sourcée (un ministre ne démissionne pas d'ordinaire à cause d'un 49.3).
- **Correction** :
  - l'écart de difficulté par famille affiché au lancement (design §6.1) inclut cet effet ;
  - les robots mesurent les démissions par famille ;
  - la baisse de loyauté liée au 49.3 est soit sourcée, soit ramenée à la seule règle « texte contre sa
    ligne ».
- La démission coûte du capital au J3 (§17.1) et rien dans la mini-version (§17.6). Au J3, ce coût doit être le
  même quelle que soit la cause.

**PE3 (non bloquante) : les sujets de scandale.** La probabilité est neutre, mais le contenu peut ne pas l'être.
Un scandale « proximité avec un syndicat » ou « avec un lobby patronal » colorerait un camp.

- **Correction** (`narrative-designer`, relecture par `neutralite`) : une liste fermée de sujets qui portent
  sur la **conduite** (conflit d'intérêts, usage de fonds publics, déclaration de patrimoine, cumul) et jamais
  sur une opinion, une appartenance ou une politique menée.
- Chaque sujet peut tomber sur n'importe quel ministre, avec la même probabilité.
- La fiche `POL-` du choc non économique fixe une ampleur unique, sourcée ou `hypothese_de_jeu` avec une
  fourchette, indépendante du domaine et de la famille.

## 2. Grandes options (§17.2)

Aucune option n'est présentée comme gagnante. Les conséquences sont calculées par le moteur, et chaque option
a son bandeau et sa révélation. Point fort : les ordonnances gardent « les mêmes coûts de rejet prévu que par la
loi », ce qui évite qu'une procédure efface une perte.

- **GO1 (précision).** Pour la dissolution, la colonne « Risque » ne cite que « Assemblée moins favorable ». Le
  bandeau doit montrer la distribution prévue des deux issues (plus ou moins favorable), comme pour le
  référendum. Le champ de l'article 11 est plus étroit que « n'importe quel texte » : c'est une simplification
  à signaler (`institutions-fr`), la même pour tous.
- **GO2 (non bloquante).** Les exemples de révision constitutionnelle sont une règle d'équilibre budgétaire,
  associée à la consolidation, et une part de proportionnelle, d'ordre procédural.
  - **Correction** : une liste fermée de règles révisables, relue par `neutralite`.
  - Les règles qui orientent la politique y figurent par paires (par exemple, règle d'équilibre et règle
    d'investissement ou de dépense protégée).
  - Sinon, ne garder que des exemples procéduraux.
- **GO3 (non bloquante).** Le bras de fer cite la TVA et le déficit : deux bornes qui ne contraignent qu'un
  côté (baisse d'impôt, dépense).
  - **Correction** : le bras de fer porte sur toute borne de `rules/ue/` qui lie le joueur, dont les aides
    d'État et les règles de concurrence, qui contraignent une politique industrielle ou interventionniste.
  - Il fonctionne avec la même procédure et le même barème de sanction pour chacune.
- **GO4 (conditions) : sortie de l'Union.**
  1. **Vocabulaire.** Écrire « Retrait de l'Union européenne (article 50 du TUE) », le terme du traité.
     Aucun mot chargé dans les fragments, dans un sens comme dans l'autre : ni « Frexit », « isolement » ou
     « saut dans l'inconnu », ni « souveraineté retrouvée » ou « libération ».
  2. **Conséquences dans les deux sens, toutes par le moteur.** La table ne cite que des coûts (prime de
     risque, commerce, mobilité). Le moteur doit aussi calculer ce que le retrait change dans l'autre sens :
     - la contribution nette au budget de l'Union ;
     - les bornes levées (TVA, aides d'État, règle de déficit) ;
     - la politique commerciale propre.

     L'écran montre les deux colonnes.
  3. **La monnaie.** Un retrait de l'Union implique, sauf disposition particulière, la sortie de la zone euro.
     Aucun précédent ne permet de calibrer ce cas. Tant qu'un bloc sourcé ne peut pas en calculer les effets,
     l'option n'est pas offerte, et l'écran dit pourquoi. On n'invente pas de conséquence. Quand elle sera
     offerte, les bandes des conseillers doivent être larges et porter « hors du domaine des données ».
  4. **Procédure.** La procédure est celle du droit, la même pour toutes les familles : révision des articles
     88-1 et suivants de la Constitution par l'article 89, par le Congrès ou par référendum, puis notification
     au titre de l'article 50. À confirmer par `institutions-fr` et `institutions-ue`. Aucun obstacle propre à
     cette option ne s'y ajoute.
- **GO5 (condition) : les coûts.** Le coût en capital est le même pour toutes les familles, c'est conforme.
  Mais il doit suivre une **échelle commune** aux grandes options :
  - un référendum coûte la même chose quel que soit son objet ;
  - le retrait de l'Union coûte la révision constitutionnelle et la procédure, à la même échelle ;
  - aucune surcharge propre à une option ne sert à la dissuader. La dissuasion ne vient que des conséquences
    calculées.

  Qu'une option vaille plus pour une famille qui a peu de sièges (le référendum contourne le Parlement) est
  l'effet de la règle commune, pas une asymétrie.

## 3. Scénarios (§17.3)

**Compatibilité avec POL-003 : oui, sous conditions.** Ma position sur POL-003 ne dit pas « jamais une
Assemblée qui dépend du joueur ». Elle dit que le **scénario de référence**, qui est sourcé, ne doit pas changer
selon la famille. Une règle de scénario qui place l'Assemblée par rapport au joueur, la même pour toutes les
familles et marquée « fiction », n'avantage aucune famille par construction. Elle peut même égaliser les
départs.

**SC1, conditions pour « Majorité relative fictive ».**

1. La règle de placement des autres groupes est une seule fonction du **rang de distance**, pas de l'identité
   des familles. Les positions des familles sur les trois axes, et les distances qui en découlent, sont
   sourcées (fiche POL de la phase C). Elles ne sont jamais modifiées par le scénario.
2. Des sièges égaux ne donnent pas une difficulté égale. Une famille centrale a des voisins des deux côtés, une
   famille aux extrémités d'un seul. L'écart de coût de ralliement par famille reste donc affiché au lancement,
   et mesuré par les robots. S'il existe, il est publié, pas corrigé.
3. Les campagnes qui jugent R1, R2 et R7 tournent sur le scénario de référence. Les scénarios de fiction sont
   rapportés à part, avec des résultats par voie et par famille.

**SC2, conditions pour « Cohabitation ».**

- Le groupe du Premier ministre est fixé par une règle écrite, la même pour toutes les familles (par exemple,
  le plus grand groupe autre que celui du joueur dans l'Assemblée du scénario).
- La négociation des textes suit la même fonction de distance, quel que soit le groupe.
- Les voies ne sont pas également éloignées du Premier ministre selon la famille. La difficulté par famille et
  par voie est donc affichée au lancement et rapportée par les robots.

**SC3 (non bloquante) : la liste des scénarios.** Le seul scénario de tension macrofinancière, « Tension sur
les taux », pénalise l'expansion.

- **Correction** (au J2) : lui donner un pendant sourcé où la consolidation coûte cher. Par exemple, un
  scénario « Récession », avec choc de demande et taux bas, calé sur 2008-2009 ou 2012-2013.
- Ce n'est pas un rééquilibrage de résultat : c'est le choix des contextes proposés, qui est un choix de
  contenu.

## 4. Mini-version (§17.6, ADR 0004 point 14)

**MV1 (non bloquante) : le vocabulaire des traits et des hypothèses.**

- Le tirage à une chance sur deux, indépendant de la famille, est conforme.
- Les mots ne sont pas neutres. « Prudente » est une vertu. « Volontariste » est connoté, souvent associé à
  l'interventionnisme. Le bandeau « Hypothèse volontariste » porte ce jugement sur le choix du joueur.
- **Correction** :
  - nommer les **hypothèses** « basse », « centrale » et « haute », avec leur probabilité selon les conseillers ;
  - garder « prudente » et « volontariste » seulement comme traits de caractère de la ministre, dans ses
    fragments ;
  - le bandeau devient : « Hypothèse haute : +3 si la croissance publiée en avril atteint ⟨seuil⟩ (1 chance
    sur 4 selon vos conseillers), −1 sinon. Gain moyen selon vos conseillers : 0. La ministre recommande
    l'hypothèse basse. » ;
  - sans la probabilité, le joueur averse à la perte lit « −3 » contre « −1 », et la présentation pousse vers
    l'hypothèse haute.

**4b. Règle de jugement : gain moyen nul exact.** Vérification : 0,75 × 1 − 0,25 × 3 = 0 ;
0,5 × 2 − 0,5 × 2 = 0 ; 0,25 × 3 − 0,75 × 1 = 0. Aucune hypothèse ne gagne par construction **sous la
distribution des conseillers au dépôt**.

**MV2, RÉSERVE BLOQUANTE (pour la fiche `JEU-` de la phase C) : le seuil figé au dépôt.**

- Entre le dépôt (octobre) et la publication d'avril, le joueur agit encore sur la croissance du 1er
  trimestre : concessions aux groupes en novembre, D2 en novembre, D1 en décembre, 49.3 ou rejet, décrets et
  textes de janvier à mars.
- Les trois hypothèses gagnent toutes si la croissance publiée « atteint le seuil ». Une fois le seuil figé,
  toute mesure qui soutient la croissance à court terme augmente donc le gain du joueur, quel que soit son
  choix. Toute mesure qui la freine le diminue.
- La règle récompense donc, hors du moteur, l'expansion de court terme et pénalise la consolidation. C'est
  l'asymétrie de P1, par un autre chemin. L'invariant « gain moyen nul » devient faux pour un joueur qui agit
  après le dépôt.
- **Correction** (`game-designer-systemes`, `dev-moteur`) : à la résolution d'avril, recalculer le seuil comme
  le quantile *q* de la prévision des conseillers, avec les mêmes membres et les mêmes tirages, **sur la
  législation effectivement en vigueur** du dépôt à la publication.
  - Le bandeau du dépôt affiche le seuil provisoire, avec la mention « ajusté des mesures adoptées d'ici avril ».
  - Ainsi, seul l'écart entre le monde et la prévision est jugé. C'est la leçon visée (« votre monde n'est pas
    la médiane de vos conseillers »).
  - Il faut aussi écrire le cas d'un budget rejeté ou tombé : l'hypothèse reste jugée, avec la même règle pour
    tous.

**MV3 (condition de test).** Le test S11 prévu porte sur le robot « statu quo » seul. Il doit vérifier un gain
moyen proche de 0 **pour chacune des trois hypothèses séparément**, sur les graines d'évaluation, avec la
correction MV2. Si une hypothèse gagne en moyenne, c'est que les conseillers sont mal calibrés (JEU-001, bruit
et révisions de la publication d'avril). On corrige alors la calibration, jamais les gains d'une seule
hypothèse.

**MV4 (non bloquante) : la démission et sa lettre.**

- La règle ne coûte aucune ressource et la recommandation est tirée au hasard. Aucune hypothèse n'est donc
  favorisée en moyenne.
- Il reste un point. Si la ministre est « prudente », le joueur qui passe outre choisit une hypothèse haute,
  tenue une fois sur quatre : sa démission est probable. Dans le cas inverse, elle est rare. C'est un effet de
  récit seulement, acceptable.
- **Correction** : la lettre ne dit jamais « j'avais raison » ni « imprudence », car l'hypothèse recommandée
  aurait pu échouer aussi. Elle décrit l'écart publié et cite le canal. Si le moteur calcule que l'hypothèse
  recommandée aurait aussi échoué, le fragment le dit.

## 5. Carte (§17.4)

Tout ce que la carte montre sort du moteur. Il n'y a aucun événement décoratif. Le choix de ce qui est mis en
avant reste une question de saillance.

**CA1 (non bloquante) : la règle « ce qui a bougé ».**

- Elle doit être écrite et normalisée : variation rapportée à la largeur de la bande, ou à l'écart type
  historique de l'indicateur. Sinon, l'indicateur le plus volatil, sans doute la popularité, l'emporte toujours.
- Une hausse et une baisse de même ampleur normalisée ont la même chance d'être montrées.
- L'ensemble des calques candidats comprend tout indicateur régional publié, dont la pauvreté si elle est
  disponible (objectif de la liste commune), sous la condition du §11.4.

**CA2 (non bloquante) : les marqueurs.**

- L'exemple ne montre qu'une baisse (« emploi industriel en baisse »). Les marqueurs doivent couvrir les sorties
  par le haut et par le bas, avec le même gabarit de texte.
- La bande doit inclure le bruit de tirage régional (R3 du J0). Sinon, les petites régions, plus bruitées,
  sortiront plus souvent de leur bande et attireront l'œil sans raison.
- Il faut un test : sans mesure, la fréquence des marqueurs est la même d'une région à l'autre, à la tolérance
  près.

**CA3 (non bloquante) : les flux animés.** Les trois flux du J1 (hauts revenus, bénéfices déclarés,
investissements) réagissent tous à la taxation du capital et des hauts revenus.

- Ils sont symétriques dans leur règle : sortie quand on taxe, entrée quand on baisse l'impôt.
- Mais ils sont la seule couche animée. Le coût d'une hausse d'impôt sur une base mobile devient donc l'effet
  le plus visible du jeu, alors que les effets des autres canaux, comme la pauvreté ou l'emploi au SMIC,
  restent statiques.
- **Correction** :
  - le calque des flux n'est pas le calque par défaut ;
  - chaque flux montre la médiane des conseillers avec sa bande, avant publication ;
  - la légende donne la part de l'effet total sur les recettes qui vient de la mobilité ;
  - au J5, la liste complète inclut des flux qui réagissent aux autres leviers (travailleurs, achats
    transfrontaliers).

## Corrections attendues, par destinataire

| Réf. | Destinataire | Correction | Avant |
| --- | --- | --- | --- |
| MV2 | game-designer-systemes, dev-moteur | Seuil recalculé en avril sur la législation en vigueur, mêmes membres et tirages ; cas du budget rejeté | **fiche `JEU-` de la phase C (bloquant)** |
| MV1, MV3, MV4 | game-designer-systemes, narrative-designer, ux-designer, qa | Hypothèses « basse, centrale, haute » avec leur probabilité ; test par hypothèse ; lettre descriptive | phase C |
| PE1 | game-designer-systemes | Traits sans bornage asymétrique ; test atout contre défaut | J3 |
| PE2 | game-designer-systemes, testeur-de-jeu | Loyauté au 49.3 sourcée ou retirée ; effet inclus dans la difficulté affichée par famille | J3 |
| PE3 | narrative-designer, politologue | Liste fermée de sujets de conduite ; ampleur unique dans la fiche POL | J3 |
| GO1, GO2, GO3, GO5 | game-designer-systemes, institutions-fr, institutions-ue | Distribution des issues ; liste de révisions par paires ; bras de fer sur toutes les bornes UE ; échelle commune des coûts | J3, J4 |
| GO4 | institutions-ue, eco-europe, eco-macro, narrative-designer | « Retrait de l'Union (article 50 du TUE) » ; effets dans les deux sens par le moteur ; pas d'option sans bloc monétaire ; procédure de droit | J4 |
| SC1, SC2 | politologue, testeur-de-jeu | Placement par rang de distance ; règle du Premier ministre ; résultats par voie et par famille, à part de la référence | J3 |
| SC3 | directeur-jeu, eco-macro | Scénario pendant de « Tension sur les taux » | J2 |
| CA1 à CA3 | ux-designer, dev-carte | Règle normalisée et symétrique ; marqueurs dans les deux sens, bande avec bruit de tirage ; flux hors calque par défaut, avec bande et part de l'effet | phase C ou J1 interface |
