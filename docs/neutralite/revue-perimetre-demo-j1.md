# Revue de neutralité du périmètre de la démo « Budget 2028 » et de ses textes (J1-N5)

- Agent : neutralite (version du prompt 1). Revue en lecture seule des fichiers relus.
- Date : 2026-12-14. Branche `j1-budget-2028`, jusqu'au commit a468f13. Les fichiers relus viennent du commit
  1058780 (game-designer-systemes, J1-B2b).
- Fichiers relus :
  - `content/demo/textes.yaml` (31 clés) ;
  - `params/jeu/perimetre/demo.yaml` ;
  - `docs/spec/design-annexes/j1-perimetre-demo.md` ;
  - `content/arbres/commun.yaml`, `sociale_democrate.yaml` et `liberale.yaml`.
- Références :
  - design.md §7, §9 et §11.4 ;
  - `docs/mecanismes/POL-003.md` ;
  - `params/registre/politique.yaml` (sièges de départ) ;
  - ADR 0006 ;
  - `docs/neutralite/revue-phase-a-j1.md` (D2, D4, U2).
- Verdict global : **RÉSERVE BLOQUANTE**. Elle porte sur un seul passage : la règle d'exposition des leviers
  omet la règle 4 de D2. Cette règle étend R1 aux leviers dont l'effet tombe surtout sur le dernier décile. La
  correction tient en trois lignes de `demo.yaml` et une phrase de l'annexe. Les cinq points du brief sont
  conformes ou n'appellent que des réserves non bloquantes. Le point 6 a été ajouté en cours de tâche
  (décision de l'humain sur les étiquettes de prudence) : la forme est validée, sous conditions (N7).

Méthode : la neutralité exige les mêmes règles pour tous et une preuve pour chaque effet. Elle n'exige pas des
résultats symétriques. Aucune réserve ci-dessous ne demande de compenser un écart que les règles ou les données
produisent.

## Verdict par élément

| # | Élément | Verdict |
| --- | --- | --- |
| 1a | Symétrie des nœuds jouables : SD1-3 et L1-3, rang, coût de 28, indices 3 et 9 | OK |
| 1b | Réserves de démo de SD3 (trajectoire de l'emploi public) et de L3 (trajectoire de la CSG) | RÉSERVE (N2) |
| 1c | Règle d'exposition des leviers (`demo.yaml`, en-tête ; annexe §2.1), dont la CSG, réserve de L3, et l'impôt sur la fortune | **RÉSERVE BLOQUANTE (N1)** |
| 1d | Même porte pour les instruments de tous les nœuds (SD1, SD2, L1) | RÉSERVE (N2, point c) |
| 2 | Noms des voies et ligne `demo.arbre.ouvert_a_toutes` | RÉSERVE (N3) |
| 3a | Absence de voie écologique ; écologistes sur les mêmes arbres | OK, avec une ligne commune à ajouter (N4) |
| 3b | Condition d'ouverture du levier carbone (invariants seuls) | RÉSERVE (N4) |
| 4 | Famille écologiste : 3 familles à rallier | OK ; correction de forme de l'annexe §6.2 (N5) |
| 5a | Textes des éléments fermés (10 clés) | OK |
| 5b | Bilan et écran de fin (16 clés, hors bloc Steam et mentions) | OK |
| 5c | Bloc Steam (4 clés), mentions (1 clé) et emplacement | OK ; réserve de mise en œuvre sur le lien (N6) |
| 6 | Décision de l'humain : une seule mention de prudence par écran, détail dans « Pourquoi ce chiffre ? » | OK sur la forme, sous huit conditions (N7) ; le biais R1 affiché en est exclu |
| 7 | Décrets D1, D2, D3, D8 ; crises K1, K3 ; leviers hors démo | OK |
| 8 | Ordre d'affichage : arbres (commun puis alphabétique), familles (alphabétique, sans présélection) | OK ; U2 levée pour ce fichier |

---

## N1 — RÉSERVE BLOQUANTE : la règle d'exposition omet la règle 4 de D2

**Passage en cause.**
- `params/jeu/perimetre/demo.yaml`, en-tête « RÈGLE D'EXPOSITION » et « CHANGEMENT D'ÉTAT » ;
- annexe §2.1, « Condition d'ouverture » et « Changement d'état » ;
- `demo.yaml` : `impot_fortune` en `etat: ferme` et `csg` en `etat: ferme`, sans lien avec R1.

**Constat.** La revue de la phase A (D2, règle 4) a fixé une règle :

> si plus de la moitié de l'effet mécanique d'un levier tombe sur le dernier décile, le levier suit le §11.4
> jusqu'à B10.

Elle nommait la CSG sur les revenus du patrimoine comme candidate probable. Cette règle n'a été reportée ni dans
le design, ni dans la ROADMAP, ni dans le périmètre. Le circuit écrit fait donc passer `csg` et `impot_fortune` de
`ferme` à `ouvert` sans contrôle de neutralité : seul un passage depuis `ferme_biais` est relu par `neutralite`.

Deux cas concrets :
- **L'impôt sur la fortune (ISF et IFI).** Son effet mécanique tombe presque entièrement sur le sommet. S'il
  s'ouvrait au gel avec la paire, il afficherait des chiffres du sommet sans biais affiché. R1 a déjà été jugée
  bloquante pour un passage du même ordre (phase A, D1).
- **La CSG**, réserve de démo de L3. Le motif du choix est : « porte aussi sur les revenus du capital ». La
  réserve se rapproche donc de la zone R1, qui a fermé l'instrument prévu de L3 et sa réserve du design (le PFU).

Ce n'est pas un écart entre les voies. C'est une règle de neutralité absente de la règle d'exposition commune.

**Correction exacte.**
1. `demo.yaml`, en-tête, RÈGLE D'EXPOSITION. Après « ses deux sens sont réglables », ajouter :
   « ; si plus de la moitié de son effet mécanique, mesuré par econometre sur la population du jeu, tombe sur le
   dernier décile de RFR par part, il est `ferme_biais` jusqu'à B10 (neutralité, revue de la phase A, D2,
   règle 4) ».
   Même ajout à l'annexe §2.1, sixième tiret de la condition d'ouverture.
2. `demo.yaml`, CHANGEMENT D'ÉTAT. Remplacer « neutralite relit tout passage depuis ferme_biais » par :
   « neutralite relit tout passage depuis ferme_biais et la mesure de la règle 4 de D2 jointe à tout passage à
   ouvert ».
3. `impot_fortune` :
   - passer `etat: ferme` à `etat: ferme_biais` ;
   - ajouter `conditions_supplementaires: [contrôle du sommet (B10) testé dans les deux sens (R1)]` ;
   - ajouter `impot_fortune` à `bareme_ir.lies_a_r1`.
   Conséquence : la paire `retraites_patrimoine` ne s'ouvre qu'avec B10. Cette conséquence de la règle est
   publiée, jamais contournée, en n'ouvrant par exemple que les retraites.
4. `csg` : ajouter `conditions_supplementaires: [part de l'effet mécanique sur le dernier décile mesurée (D2,
   règle 4) ; si le levier règle à part la CSG sur les revenus du patrimoine, ce réglage suit R1]`.
   Si la CSG tombe sous R1, `trajectoire_csg` hérite de son état (`formes_pluriannuelles`). L3 est alors fermé
   et l'écart est publié (`ecart_publie_si`), sans chercher une autre réserve pour le compenser.

## N2 — RÉSERVE : réserves de démo de SD3 et L3

**Ce qui est équivalent (OK).** Les deux réserves sont du même type que celles du design §9.3 : la forme
pluriannuelle d'un levier de base, réglable dans les deux sens, sans fiche nouvelle. Elles ont :
- le même rang, la même place et les mêmes prérequis : SD3 dépend de SD2, L3 de L1 ;
- le même indice au plus tôt (9) ;
- le même type de texte (budgétaire) et le même critère de capacité (`reglage`, 0) ;
- la même règle d'application, écrite une seule fois (annexe §5.3).

Le choix de L3 plutôt que L5 corrige une asymétrie par construction : L5 n'est jamais prêt avant l'indice 16.
C'est conforme, et ce n'est pas un rééquilibrage, parce que le critère (« intermédiaire qui demande une racine
de la voie ») est le même des deux côtés.

**Ce qui n'est pas équivalent (à publier, pas à compenser).**
- Leur probabilité d'ouverture diffère :
  - `emploi_public` dépend de trois fiches (TRA, FIN, MAC) ;
  - `csg` dépend d'une seule fiche, mais elle est exposée à N1.
- SD1 demande deux leviers (TVA et allègements) et n'a aucune réserve. L2 a une réserve du design. SD1, SD2 et
  L1 n'ont aucun repli possible.
Ces écarts viennent de la maturité des fiches, pas d'un choix de doctrine. La règle « publié, jamais compensé »
s'applique.

**Corrections.**
- (a) **Condition D4 de la phase A, reportée aux deux réserves.** Le texte `demo.noeud.reserve` figure dans la
  description du nœud dans l'arbre et dans la vue liste, pas seulement dans le bandeau de déblocage. Il y figure
  de la même façon pour SD3 et pour L3. Annexe §5.3 : remplacer « Le bandeau d'un nœud en réserve le dit » par
  « Le bandeau, la description du nœud dans l'arbre et sa vue liste le disent ».
- (b) **Note de version de L3.** Elle dit que la réserve du design (PFU) est hors démo et que la réserve de démo
  est la trajectoire de la CSG. Elle ajoute la mention R1 si N1 ferme la CSG.
- (c) **Même porte pour tous les nœuds.** Les instruments de SD1 (`bascule_tva_cotisations`) et de SD2
  (`bareme_prime_activite`) n'ont pas d'entrée dans `demo.yaml`. Ils ont pourtant des fiches propres : SD1 cite
  FIS, TRA et FIN, pour l'option « neutre ex ante » et l'affectation à la Sécurité sociale. SD1 et SD2 seraient
  donc jouables dès que leurs leviers de base sont ouverts, sans que leurs fiches soient validées. SD3, L2 et L3
  passent au contraire par la fiche de leur instrument. L1 est dans le même cas par sa forme pluriannuelle, qui
  demande la gestion des lois par date.
  Correction :
  - ajouter `bascule_tva_cotisations` (noeud SD1) et `bareme_prime_activite` (noeud SD2) à la liste « Instruments
    ouverts par des nœuds », avec leurs fiches et `etat: ferme` ;
  - ajouter à `formes_pluriannuelles` une condition commune : « et la gestion des lois en vigueur par date est
    livrée et testée » ;
  - écrire dans l'en-tête des arbres : « un nœud est jouable si son instrument et tous ses leviers requis sont
    ouverts ».
- (d) **Annexe §5.4, tableau de symétrie.** Ajouter une ligne « Leviers de base dont dépendent les nœuds
  jouables » :
  - SD : TVA, allègements, minima sociaux, enveloppe de formation ou emploi public ;
  - L : IS, réglementation des services ou allègements, régime des impatriés ou CSG.
  Ajouter une ligne « Nœuds jouables sans repli » : SD1, SD2 et L1. Le lecteur des notes de version voit ainsi
  d'avance quel levier fermé coûte un nœud à quelle voie.

## N3 — RÉSERVE : noms des voies

**Passage.**
- `content/arbres/sociale_democrate.yaml` : `nom_affiche: Sociale-démocrate à la danoise` ;
- `content/arbres/liberale.yaml` : `nom_affiche: Libérale` ;
- annexe §6.3, « Risque de lecture ».

**Constat.** La ligne `demo.arbre.ouvert_a_toutes` et la phrase `demo.lancement.arbres` disent la règle. Elles
sont nécessaires, mais elles ne suffisent pas pour deux raisons.
1. **Les deux titres sont dissymétriques.** L'un porte un modèle étranger (« à la danoise »), l'autre aucun. Ce
   qualificatif donne à une seule voie une référence comparée, d'image plutôt favorable, que l'autre n'a pas.
2. **Les titres reprennent les libellés de deux familles.** « Sociale-démocrate » est le libellé exact d'une
   carte de famille de l'écran de lancement (annexe §6.3), et « Libérale » est proche de « Centre libéral ». Sur
   une capture, deux familles sur sept semblent avoir « leur » voie.
Le nom d'une doctrine reste légitime (spec 10 nomme les voies ainsi). Il doit seulement se lire comme une
doctrine, pas comme une famille.

**Correction exacte.**
- `nom_affiche: Voie sociale-démocrate` et `nom_affiche: Voie libérale` : même forme, sans qualificatif.
  « À la danoise » passe dans le texte d'intention de la voie, comme cas comparé documenté par `eco-comparee`.
  La voie libérale reçoit une phrase de même forme si `eco-comparee` documente un cas, sinon aucune des deux
  n'en porte. L'ordre alphabétique des arbres reste le même.
- La ligne `demo.arbre.ouvert_a_toutes` se place sous le titre de **chacun des trois arbres**, commun compris,
  dans le même bloc que le titre. Elle se place partout où le nom d'une voie paraît : arbre, vue liste, bandeau
  de déblocage, bilan.
- Aucune carte de famille de l'écran de lancement ne cite une voie. Test demandé à `qa` : les textes des sept
  cartes ne contiennent aucun `nom_affiche` d'arbre.
- Mesure : l'audit P11 (Q-B6) note si un testeur croit qu'une famille a sa voie. Au-delà d'un testeur sur cinq,
  `narrative-designer` propose des noms descriptifs du contenu des deux voies, de même forme, sans nom de
  famille.
- La même règle vaudra pour la voie « souverainiste et autoritaire » de la version complète.

## N4 — Absence de voie écologique dans la démo : OK, avec une ligne commune ; réserve sur le levier carbone

**Constat (OK).** Les règles sont les mêmes pour les sept familles : arbres, coûts, leviers, états, objectifs.
L'absence de voie écologique ne touche pas que la famille écologiste : la gauche radicale, la droite, la droite
nationale et les souverainistes n'ont pas non plus de voie à leur nom. L'absence d'objectif climatique vaut pour
tous, parce que le moteur n'a pas de variable d'émissions. Le levier carbone, s'il s'ouvre, s'ouvre pour tous et
dans les deux sens. Une voie réservée à une famille serait, elle, contraire à la règle. La ROADMAP (a468f13)
inscrit la voie écologique au J3, ouverte à tous.

**Biais de lecture visible.** Une démo publique qui ne montre que deux doctrines, proches de deux familles du
centre, laisse croire que le jeu réduit le débat à ces deux options. C'est un biais de présentation, pas de règle.
Il se corrige par un texte commun, pas par une voie ajoutée en hâte.

**Corrections.**
- Ajouter une clé à `content/demo/textes.yaml`, affichée sous les arbres, la même pour toutes les familles :
  `demo.arbres.autres_voies: "Cette démo contient deux voies partielles. La version complète en prévoit d'autres,
  ouvertes à toutes les familles."`
  Elle ne nomme aucune voie à venir : pas de promesse par camp.
- Annexe §6.1. Remplacer « Si l'humain le veut, ce sera après le J2 » par : « Inscrite à la ROADMAP au J3, comme
  voie ouverte à toutes les familles, avec ses fiches et ses cas comparés ». La liste des voies de spec 10 est à
  mettre à jour par le manager.
- **Levier carbone (réserve).** `accises_energie_carbone` n'a que `episodes: [invariants]` : il pourrait
  s'ouvrir sans aucun épisode. Les huit autres leviers du budget demandent CICE en plus. Ajouter à `demo.yaml` :
  `conditions_supplementaires: [place de CARBONE-2018 fixée par econometre et remplie, ou mention affichée
  « effet non comparé à un épisode passé », la même dans les deux sens]`.
  Une preuve pour chaque effet, la même exigence que pour les autres leviers.

## N5 — Famille écologiste : 3 familles à rallier. OK

**Constat.** Le calcul est le même pour tous : une seule fonction (POL-003, « Propriétés attendues »). Elle
compte le plus petit nombre de familles dont les sièges, ajoutés à ceux du joueur, atteignent 289, sans le bloc
`divers`. Le reclassement du Mouvement démocrate applique la règle 1 (ParlGov d'abord) à tous les partis. Il
est déjà dans le registre : `centre_liberal` 124 et `droite` 101. Le calcul donne 39 + 124 + 120 = 283 < 289,
donc trois familles, comme pour `souverainistes`. La variante V3 (CHES d'abord, 161 pour `centre_liberal`) est
obligatoire pour les robots. Avec elle, l'écologiste en rallie deux : la sensibilité est mesurée, pas
neutralisée. Personne n'a modifié l'Assemblée. C'est conforme.

**Correction de forme (annexe §6.2).** L'annexe indique encore « avec le registre actuel : 39 sièges,
250 voix manquantes, au moins 2 groupes à rallier ». Elle présente aussi le reclassement au conditionnel. Or le
registre porte déjà 124 et 101. Remplacer le paragraphe par : « Valeurs calculées par le moteur (POL-003),
jamais écrites dans un texte ; avec la répartition retenue, l'écologiste doit rallier au moins trois familles,
comme la souverainiste ; variante V3 : deux. » Les robots rendent leurs résultats par famille de départ pour la
répartition retenue et pour V3 (POL-003, S3).

## N6 — Textes de l'écran de fin et bloc Steam : OK, réserve de mise en œuvre sur le lien

**Textes (OK).** J'ai relu les 31 clés.
- Aucune ne dépend de la famille, de la voie, des objectifs ou du sens d'une mesure.
- Les deux titres de fin décrivent un fait.
- Aucun mot de jugement, aucun point d'exclamation, aucune date ni superlatif.
- « Rejouer ce monde » et « Autre monde » ont la même forme et précèdent le bloc Steam.
- « La famille ne change que les sièges de votre groupe à l'Assemblée » est exact pour le J1 (design §6.1).
- `demo.fin.mentions` porte « ni chiffrage de programme, ni sondage ». C'est utile, parce qu'une capture de
  l'écran circulera.
- Le bloc Steam a un ton discret :
  - « Suivre le développement » ;
  - aucun appel à agir de plus que « Voir la page Steam » ;
  - aucune incitation liée à un camp ;
  - le même texte après le mois 12 et après une défaite.
- La promesse « mandat de cinq ans, élections » est inscrite à la ROADMAP. Elle n'est pas datée.
- La clé `demo.levier.biais_affiche` contient un trou réservé à une phrase validée par `neutralite`. Chaque
  phrase de biais me sera soumise avant son ouverture : rien à corriger ici.

**Réserve de mise en œuvre (non bloquante, pour `dev-interface` et `qa`).** La note « Il ne transmet rien de
votre partie » doit être vraie par construction, pas seulement par intention :
- l'adresse de la page Steam est une constante de configuration, la même pour toutes les parties, sans
  paramètre qui varie avec la partie (ni famille, ni graine, ni résultat, ni voie) ;
- le lien porte `rel="noopener noreferrer"` et `referrerpolicy="no-referrer"`. Sans cela, l'en-tête `Referer`
  transmet l'adresse de la page du jeu, qui peut contenir la version et le code de partie ;
- un test vérifie l'adresse et les attributs du lien pour deux parties de familles et de résultats différents ;
- l'événement de télémétrie du clic ne porte aucun identifiant partagé avec les événements de jeu de la même
  session (ADR 0006, point 11 : la famille n'est pas collectée).

## N7 — Point 6, décision de l'humain : une seule mention de prudence par écran. OK sur la forme, sous conditions

**Décision.** Les étiquettes de prudence ne paraissent plus qu'une fois par écran, sous la forme d'une mention
discrète. Ces étiquettes sont « calibré, non validé », « effet mécanique », « simplification de jeu ». Leur
détail passe dans « Pourquoi ce chiffre ? ».

**Avis.** La forme est neutre : la mention est la même pour tous et dans les deux sens. Elle allège l'écran sans
toucher au moteur. Elle remplace la règle 1 de `docs/ux/j1-chiffres.md` §3, qui collait l'étiquette R2 au
chiffre. L'information n'est pas retirée si le joueur peut toujours savoir, **pour chaque chiffre**, de quel état
il relève. Une mention unique dit qu'il existe des chiffres mécaniques sur l'écran. Elle ne dit pas lesquels.
Sur l'écran du budget, un effet mécanique, sans réactions, côtoie une prévision qui les compte. Les confondre
fausserait la comparaison entre mesures, et pas de façon symétrique : l'écart entre les deux dépend du levier et
du sens. C'est ce que R2 protège. La mention unique suffit donc aux huit conditions suivantes.

1. **Un repère par chiffre, sans texte.** Chaque chiffre garde son repère de forme : ▭ et cadre en tirets pour
   un effet mécanique, ◆ et bande pour une prévision, ● pour un chiffre publié (`j1-chiffres.md` §2). Un levier
   `calibré, non validé` porte un repère propre sur sa ligne. Un élément simplifié porte ⓘ. La mention unique est
   la légende de ces repères. Sans repère par chiffre, la mention ne suffit pas.
2. **Visible sans clic, en entier, là où les chiffres se lisent.** C'est le cas de l'écran du budget (atelier,
   étapes « Composer » et « Prévoir », bandeau de coût), du tableau de bord, de « Gagnants et perdants » et de
   la légende de chaque calque de la carte. La mention se trouve dans la même zone visible que les chiffres,
   sans défilement à 1280 × 720. Ce n'est ni une infobulle ni une icône seule. Elle respecte le contraste AA :
   discrète veut dire petite et secondaire, pas illisible. Une capture de l'écran du budget doit la contenir.
3. **Elle nomme les états présents à l'écran, et seulement eux.** Exemple : « ▭ effet mécanique, avant
   comportements · ◆ prévu, médiane des 30 conseillers · ⓘ simplification de jeu ». Son texte est généré à
   partir des états affichés. Il ne dépend ni du levier, ni du sens, ni de la famille, ni du résultat.
4. **Même mention dans les deux sens.** Le test R2 de `j1-chiffres.md` §3, point 4, reste exigé sous une
   forme adaptée : pour +δ et −δ sur chaque levier exposé, chaque chiffre mécanique porte son repère au même
   endroit, et la mention de l'écran est identique.
5. **Le détail reste à un geste de chaque chiffre.** « Pourquoi ce chiffre ? » s'ouvre depuis chaque chiffre,
   au clic comme au clavier. Son premier niveau donne en clair l'état du chiffre, avec le texte long de
   l'étiquette (infobulle R2, phrase « Simplification de jeu » d'institutions-fr, motif de « calibré, non
   validé »). Le nom accessible de chaque chiffre garde la forme longue pour le lecteur d'écran : c'est
   invisible, donc sans coût pour l'allègement.
6. **Le biais R1 en est exclu.** Un biais affiché (`demo.levier.biais_affiche`, design §11.4, point 7) n'est
   pas une étiquette de prudence. C'est la condition d'ouverture du barème, des impatriés et, après N1, de
   l'impôt sur la fortune. Il reste écrit là où le chiffre se lit : sur la ligne du levier, dans le bandeau
   quand la mesure touche les déciles concernés, dans la vue par décile, dans la légende du calque. Le regrouper
   dans la mention unique rouvrirait R1. Ce serait alors une RÉSERVE BLOQUANTE.
7. **Les bandes ne sont pas des étiquettes.** La bande des prévisions (R3) reste sur chaque chiffre prévu. Seul
   son en-tête, « médiane des 30 conseillers ; 8 prévisions sur 10 dans la bande », peut passer dans la mention.
8. **Mesure.** Les sessions de test ajoutent une question de compréhension, notée de la même façon pour tous
   les testeurs : « Ce chiffre tient-il compte des réactions des ménages et des entreprises ? », posée sur un
   chiffre mécanique de l'écran du budget. Si plus d'un testeur sur cinq se trompe, l'étiquette revient collée
   au chiffre sur l'écran du budget seulement. Le seuil est le même que pour N3.

**Corrections à reporter** (`ux-designer`) :
- `docs/ux/j1-chiffres.md` §3 :
  - les règles 1 et 2 deviennent « repère par chiffre et mention unique par écran » (conditions 1 à 3) ;
  - la règle 4 prend la forme adaptée (condition 4) ;
- design §11.4, point 7 : ajouter « hors du régime de la mention unique » (condition 6).

## Points vérifiés sans réserve

- **Décrets.** D3 se déclenche dans les deux sens. Les asymétries de D1 (plancher légal) et de D8 (un
  transfert est positif ou nul) sont des asymétries de l'instrument, écrites sur la carte. D2 n'a pas de repli
  dans la démo, et c'est le même cas pour tous.
- **Crises.** Si K3 est absente, son coût est nul pour tous, dans les deux sens. La réponse « réquisition »
  n'est pas proposée (D9 est hors démo).
- **Leviers hors démo.** PFU, droits de succession et taxe sur la détention immobilière sont fermés dans les deux
  sens, avec le même texte. Aucun sens de la fiscalité du patrimoine n'est privilégié.
- **États.** Aucun état ne dépend de la famille, de la voie, du sens ou de la graine (`demo.yaml`, en-tête).
  `voie_propre: aucune famille` et `preselection: aucune`.
- **Ordre d'affichage.** Les arbres sont dans l'ordre : arbre commun, puis ordre alphabétique. Les familles sont
  dans l'ordre alphabétique du libellé, avec des clés ASCII et sans présélection. La réserve U2 est levée pour
  ce fichier ; `docs/ux/j1-parcours.md` §4.1 reste à corriger par `ux-designer`.
