# Script du tutoriel « Budget 2028 » (mois 1 à 7, juin à décembre 2027)

- Auteur : `ux-designer` (version du prompt 1), tâche J1-A5 ; révision J1-UX4 du 2026-12-15 (bulles de première
  rencontre, juin raccourci, T2.2 à T2.5 en octobre, brouillon du budget en septembre)
- Date : 2026-12-14, révisé le 2026-12-15
- Statut : proposition ; textes à externaliser (proposition : `content/tutoriel/budget-2028.yaml`), relus par
  `narrative-designer` et `neutralite`
- Sources internes : `docs/spec/design.md` révision 3 avec l'amendement A6b (§2, §4, §6.4, §8, §11, §12.1,
  §13), `docs/adr/0004-consignes-j1.md`
- Documents liés : `j1-parcours.md` (écrans et télémétrie ; §0 et §5 pour la révision), `j1-chiffres.md`,
  `maquettes/` ; décisions du directeur de jeu sur J1-GX1 (`j1-perimetre-demo.md` §13.7 bis)

## 1. Principes

1. **Le vrai jeu, la vraie graine** : aucune règle n'est assouplie, aucun chiffre n'est arrangé (design.md
   §11.2). Le tutoriel ne produit aucun effet dans le moteur.
2. **Des questions, pas des consignes, dans des bulles de première rencontre** (révision J1-UX4). Chaque étape
   pose une question ouverte, dans une bulle ancrée à l'élément qu'elle concerne, **la première fois que le joueur
   le rencontre**, une seule fois. Une ligne d'aide facultative dit où chercher, jamais quoi décider. « Où
   regarder ? » (dans la liste du guide) met en évidence l'élément visé, à la demande seulement.
3. **Aucune réponse suggérée.** Aucune question ne recommande un levier, un sens de réglage, un nœud, une
   option de décret ou un vote. Les choix du joueur ne sont jamais commentés (« bon choix », « attention »).
4. **Jamais bloquant.** Toute action reste possible ; une bulle se ferme par « Compris », « Plus tard » ou Échap,
   ou d'elle-même quand l'événement de sa colonne « Fermeture » arrive. Le guide se coupe dans les options et le
   menu.
5. **Indépendant de R1** (design.md §11.4, point 4) : aucune question, aucune aide, aucun exemple et aucune
   pause ne cite le barème de l'impôt sur le revenu, le prélèvement forfaitaire unique, le régime des
   impatriés, ni une vue de gagnants et perdants par décile ou par région. Le script fonctionne à l'identique
   que ces éléments soient grisés ou ouverts (B10 livré). Contrôle au §5.
6. **Indépendant de la paire de juillet** : aucune bulle ne nomme l'un des deux textes ni l'un des deux sens.
   T2.5, désormais posée en octobre sur le budget, prend la forme générique « Comment ce budget est-il financé, et
   où le verrez-vous ? ».
7. **Temps** : 41 à 56 minutes visées pour les sept mois, lancement non compris (révision J1-UX4 ; P7c : médiane
   entre 55 et 85, borne basse proposée au rang de signal, `j1-parcours.md` §3.2).
8. **Les cinq premières minutes ne sont jamais interrompues par plus d'une bulle à la fois** ; en juin, deux
   bulles au plus (T1.3 et T1.5).

## 2. Règles du guide : bulles de première rencontre (révision J1-UX4, remplace le carnet)

Forme commune : `j1-parcours.md` §5 (une bulle à la fois, ancrée à l'élément, « Compris » ou « Plus tard », liste
du guide consultable, jamais bloquante, jamais pendant un moment spectaculaire ni pendant un calcul).

**Table maîtresse.** Chaque étape du script (§3) devient une bulle. Le texte de l'étape (question, aide) est celui
de la bulle ; « Appris » reste l'intention ; la colonne « Condition » du script devient la **fermeture
automatique** de la bulle. Une bulle s'affiche à la première rencontre de son ancre **dans sa fenêtre de mois**,
jamais avant ; si l'ancre n'est pas rencontrée dans la fenêtre, la bulle reste « à venir » dans la liste du guide,
sans être reposée.

| Bulle | Ancre (élément visé) | Première rencontre qui la déclenche | Fenêtre |
| --- | --- | --- | --- |
| T1.3 | Terme « capital politique » du bandeau | Premier bandeau complet (brouillon de juin) | Mois 1 à 2 |
| T1.5 | Ligne épinglée de l'agenda | Premier épinglage (« Juillet : déposer ⟨texte⟩ ») | Mois 1 à 2 |
| T1.2 | Libellé d'état de la tuile | Première tuile publiée (juillet) ; à défaut, premier libellé « provisoire » ou « prévu » ouvert | Mois 2 à 3 |
| T1.1 | Bloc « Ce qui a changé » | Premier « Ce qui a changé » non vide (juillet) | Mois 2 à 3 |
| T2.6 | Bandeau complet du texte de juillet, au-dessus de « Déposer » | Pause « Session extraordinaire ouverte » | Mois 2 |
| T2.7 | Décompte prévu de l'hémicycle | Premier décompte prévu affiché (après le dépôt, ou à l'ouverture du Parlement) | Mois 2 à 3 |
| T1.4 | Sélecteur de calque de la carte | Premier calque ouvert en août (variante V7 : tableau du rejet par segment) | Mois 3 |
| T3.1 | Curseur temporel du calque « ce qui a bougé » | Première ouverture du calque « ce qui a bougé » | Mois 3 |
| T3.2 | Bouton « Études » | Premier affichage des arbres ou du niveau 2 de « Pourquoi ? » ; à défaut, E1 option « étude » | Mois 2 à 3 |
| T3.3 | « Jusqu'au prochain événement » | Premier mois sans décision attendue (août) | Mois 3 |
| T4.1 | Étape « Composer » du texte budgétaire | Première ouverture du brouillon du budget (septembre, ou E1 option « brouillon ») | Mois 2 à 4 |
| T4.2 | Capacité dans la barre | Premier bandeau qui occupe de la capacité, ou ouverture du détail | Mois 4 |
| T4.3 | Nœud sélectionné dans les arbres | Premier nœud sélectionné | Mois 4 |
| R-É | Bouton « Études » | Septembre (ou novembre), si aucune étude n'est lancée | Mois 4 ou 6 |
| T5.1 | « Pourquoi ? » d'une tuile hors bande | Pause de publication d'octobre | Mois 5 |
| T2.2 | Étape 1 « Base » du budget | Première ouverture de la base en octobre (recalculée après la publication) | Mois 5 |
| T2.3 | Étiquette « effet mécanique, avant comportements » | Premier affichage en octobre de l'effet mécanique du brouillon | Mois 5 |
| T2.4 | Les 30 points, puis la bande | Prévision du brouillon recalculée en octobre (les 30 points tombent) | Mois 5 |
| T2.5 | Lignes solde et dette de la prévision | Première prévision complète du budget en octobre | Mois 5 |
| T5.3 | Terme « rejet prévu » du bandeau | Premier bandeau complet du budget en octobre | Mois 5 |
| T5.H | Choix de l'hypothèse de croissance | Étape « Déposer » du budget | Mois 5 |
| T5.7 | Bouton « Déposer le budget » et son bandeau | Étape « Déposer » après le choix de l'hypothèse | Mois 5 |
| T5.4 | Tableau « Gagnants et perdants » | Première ouverture (facultative : aucune bulle n'y pousse) | Mois 5 à 7 |
| T5.8 | Décompte prévu du budget | Première ouverture du Parlement après le dépôt | Mois 5 à 6 |
| T6.1 | Première demande d'un groupe | Pause E6 ou demande affichée | Mois 6 |
| T6.2 | Carte de décret | Pause `decret` | Mois 6 |
| T6.3 | Détail de la popularité ou calque | Premier « Ce qui a changé » de novembre | Mois 6 |
| T7.1 à T7.5 | Inchangées (vote ou 49.3, Conseil constitutionnel, D1, nœud prêt, « À vous ») | Leur écran | Mois 7 |

**Retirées de la liste** : T2.1 (le choix du texte se fait en juin, sans question : la ministre et les deux cartes
suffisent) et T5.2 (sa première moitié passe en T4.1, sa seconde est T2.3). T5.5 et T5.6 restent dans la liste du
guide comme notions consultables, sans bulle automatique (octobre allégé, GX-F2).

**Règles qui disparaissent** : « Passer cette question » (remplacé par « Plus tard »), les reports d'un mois à
l'autre (une bulle attend sa première rencontre dans sa fenêtre), la ligne « Vous avez avancé jusqu'à ⟨mois⟩ »
(le guide ne tient plus de liste du mois). **Règle qui reste** : le rappel R-É une fois au plus ; aucune bulle
après « À vous ».

## 3. Le script

Format de chaque étape : **Question** (texte affiché) · *Aide* (ligne facultative) · Action attendue ·
Ce qui est appris · Condition de passage · Si le joueur fait autre chose.

### Mois 1 — juin 2027 (court, 2 à 4 min ; révision J1-UX4)

> **Révision J1-UX4.** Juin n'a plus de liste de questions : la carte s'allume, la ministre ouvre le premier
> dossier, le joueur prépare le brouillon du texte de juillet (`j1-parcours.md` §4.1 bis). Seules T1.3 et T1.5
> peuvent s'afficher en juin ; T1.1 et T1.2 passent en juillet, T1.4 en août (table du §2). Le texte des étapes
> ci-dessous est celui des bulles.

**T1.1** — **Question** : « Où en est le pays le jour de votre arrivée ? »
*Aide* : « Chaque tuile du tableau de bord s'ouvre. »
- Action attendue : lire le tableau de bord, ouvrir le détail d'une tuile.
- Appris : les six indicateurs, leur période, le résumé en une ligne.
- Condition : ouverture du détail ou du « Pourquoi ? » d'une tuile (`pourquoi_ouvert`, origine `tuile`), ou
  20 s de focus sur le tableau de bord suivies d'un changement d'écran.
- Autre chose : s'il ouvre d'abord la carte ou l'agenda, T1.4 ou T1.5 se résolvent ; T1.1 reste dans la liste.

**T1.2** — **Question** : « Ce chiffre est-il connu ou estimé ? »
*Aide* : « Regardez la mention sous chaque valeur. »
- Action : ouvrir l'explication d'un libellé d'état (publié, estimation provisoire, prévu) ou le glossaire.
- Appris : un chiffre publié porte sa date ; un chiffre estimé ou prévu porte sa bande ; les conseillers ne
  connaissent pas le monde.
- Condition : ouverture de l'infobulle d'un état ou de l'entrée « bande » du glossaire.
- Autre chose : passée sans conséquence ; la même notion revient en T2.4 et T5.1.

**T1.3** — **Question** : « Combien de crédit politique avez-vous, et qu'est-ce qui le fera bouger ? »
*Aide* : « Les ressources sont dans la barre du haut. »
- Action : ouvrir le détail du capital politique.
- Appris : stock, plafond, gain mensuel lié à la popularité, ce qui le dépense.
- Condition : ouverture du détail du capital politique.
- Autre chose : passée ; la question reviendra par le bandeau en juillet.

**T1.4** — **Question** : « Où le gouvernement est-il le plus rejeté aujourd'hui ? »
*Aide* : « La carte a plusieurs calques. »
- Action : ouvrir la carte, choisir le calque « rejet du gouvernement », lire la légende ou le tableau de
  lecture.
- Appris : la carte se lit et ne se pilote pas ; légende, source, domaine fixe, précision ; motifs.
- Condition : `ecran` (`carte`) puis changement de calque ou ouverture du tableau de lecture.
- Autre chose : passée. **Variante** si `neutralite` exclut les vues régionales du tutoriel (`j1-parcours.md`
  §8, question 1) : « Quels groupes de Français rejettent le plus le gouvernement aujourd'hui ? », vers le
  tableau du rejet par segment.

**T1.5** — **Question** : « Qu'est-ce qui vous attend en juillet ? »
*Aide* : « L'agenda montre ce mois et les deux suivants. »
- Action : lire l'agenda.
- Appris : agenda sur trois mois ; session extraordinaire possible en juillet ; publications trimestrielles.
- Condition : `ecran` (`agenda`) ou focus dans le bloc agenda du tableau de bord.
- Autre chose : passée.

Sortie : « Mois suivant » ou « Jusqu'au prochain événement » (les deux mènent à juillet).

### Mois 2 — juillet 2027 (résultats et dépôt, 3 à 5 min ; révision J1-UX4)

> **Révision J1-UX4.** Juillet garde le dépôt du brouillon (T2.6), le décompte (T2.7) et E1 après le dépôt. T2.1
> est retirée ; **T2.2 à T2.5 passent en octobre**, sur le budget (variante V1, devenue la règle). Leur texte
> ci-dessous reste valable, avec « ce budget » à la place de « ce texte » ; T2.5 prend la forme générique
> « Comment ce budget est-il financé, et où le verrez-vous ? ».

La publication du 2e trimestre s'affiche sans pause (trimestre presque entièrement antérieur à l'arrivée du
joueur, design.md §11.1). Pause `etape_parlementaire` : ouverture possible de la session extraordinaire.

**T2.1** — **Question** : « Deux textes courts sont prêts. Lequel correspond à ce que vous voulez changer
d'abord ? »
*Aide* : « Ouvrir un texte ne vous engage à rien. »
- Action : ouvrir un texte (ou les deux) dans l'atelier.
- Appris : un texte coûte une place à l'ordre du jour ; la session extraordinaire se paie en capital politique.
- Condition : `ecran` (`atelier.base` ou `atelier.composer`) sur l'un des deux textes.
- Autre chose : s'il choisit « Ne rien déposer cette session », le tutoriel passe à T2.7 et marque T2.2 à
  T2.6 **Report : octobre** (les mêmes notions sont reprises par T5.2 et T5.3, voir variantes §4).

> **Emplacement réservé : paire de juillet (§11.5).** Intitulés, leviers, enveloppe et ordre d'affichage des
> deux textes à fixer par `game-designer-systemes` et `neutralite`. Le script n'en cite aucun ; si la paire
> retenue n'est pas financée par la dette, T2.5 est remplacée par « Comment ce texte est-il financé, et où
> le verrez-vous ? ».

**T2.2** — **Question** : « Sans rien changer, où en seraient le solde public et la dette dans un an ? »
*Aide* : « C'est la première étape de l'atelier. »
- Action : lire l'étape 1 (base).
- Appris : la France « à règles inchangées » ; médiane et bande ; horizons 1, 3 et 10 ans.
- Condition : `ecran` (`atelier.base`) pendant au moins 5 s, ou passage à l'étape 2.
- Autre chose : s'il va directement à « Composer », la question est cochée à la première ouverture ultérieure de
  l'étape 1, ou passée en fin de mois.

**T2.3** — **Question** : « Que change ce texte, le jour où il s'applique ? »
*Aide* : « Chaque chiffre porte une étiquette qui dit comment il est calculé. »
- Action : à l'étape 2, lire la règle avant et après et l'effet mécanique ; ouvrir l'infobulle de l'étiquette.
- Appris : l'**effet mécanique, avant comportements** (R2) : immédiat, sans bande, parce qu'il ne dépend pas du
  monde ; le bandeau partiel (« rejet prévu : après la prévision »).
- Condition : ouverture de l'infobulle de l'étiquette mécanique, ou modification d'un réglage du texte.
- Autre chose : **Report : octobre** (reposée en T5.2 sous la forme « Que dit, et que ne dit pas encore, le
  chiffre affiché à côté ? »).

**T2.4** — **Question** : « Et une fois que les ménages et les entreprises auront réagi ? »
*Aide* : « La prévision part seule quand vous cessez de modifier le texte. »
- Action : attendre ou lancer la prévision ; voir les points des tirages puis la médiane et la bande.
- Appris : 30 conseillers, un point par tirage, rien d'affiché avant le 30e ; bande ; effet par canal.
- Condition : affichage d'une prévision complète (`bandeau_affiche` pour le texte).
- Autre chose : **Report : octobre** (T5.3).

**T2.5** — **Question** : « Ce texte est financé par la dette : où le verrez-vous ? »
*Aide* : « Chaque ligne de la prévision a son « Pourquoi ? ». »
- Action : ouvrir la ligne « dette » ou « prime de risque » de la prévision, ou son « Pourquoi ? ».
- Appris : le financement apparaît dans la dette et peut-être la prime de risque, avec leur bande (design.md
  §11.5).
- Condition : `pourquoi_ouvert` (origine `atelier`) sur la dette ou la prime de risque, ou affichage de la ligne
  à 3 ans.
- Autre chose : passée.

**T2.6** — **Question** : « Que vous coûte ce texte, et que vous restera-t-il pour la suite ? »
*Aide* : « Le bandeau, au-dessus du bouton, est ce que vous payez. »
- Action : lire le bandeau complet ; déposer ou non.
- Appris : coût affiché = coût payé ; capital politique restant ; place à l'ordre du jour.
- Condition : `action_validee` (`deposer_texte`) **ou** sortie de l'étape 5 après au moins 5 s sur le
  bandeau complet (ne pas déposer est un choix).
- Autre chose : rien ; si le capital manque (impossible en juillet avec les valeurs prévues), le bandeau le dit.

**T2.7** — **Question** : « Qu'est-ce qui décide si le texte passe ? »
*Aide* : « Le Parlement montre le décompte prévu. »
- Action : ouvrir le Parlement ; lire le décompte et sa bande.
- Appris : décompte prévu, majorité, étapes de la procédure ; temps parlementaire comme ressource.
- Condition : `ecran` (`parlement`).
- Autre chose : passée ; reposée en T5.8.

Sortie : « Mois suivant ».

### Mois 3 — août 2027 (creux, 3 à 5 min)

**T3.1** — **Question** : « Qu'est-ce qui a changé dans le pays depuis votre arrivée ? »
*Aide* : « Le calque « ce qui a bougé » et son curseur remontent jusqu'en juin. »
- Action : ouvrir la carte, calque « ce qui a bougé ce mois-ci », curseur temporel ; survoler une région.
- Appris : la carte comme lecture des réactions ; phrase du moteur avec bande ; échelle divergente sans
  jugement (violet baisse, ambre hausse).
- Condition : `ecran` (`carte`) avec le calque « ce qui a bougé », ou ouverture d'une infobulle de région.
- Autre chose : passée. **Variante** (comme T1.4) : « Quels groupes ont le plus changé d'avis depuis juin ? »,
  vers le rejet par segment.

**T3.2** — **Question** (texte de design.md §11.2, A6b) : « Quel chiffre de vos conseillers vous semble le plus
incertain ? Une étude peut resserrer sa fourchette. »
*Aide* : « Les études se commandent depuis l'écran des arbres, ou depuis le détail d'un « Pourquoi ? ». »
- Action attendue : ouvrir le panneau des études ; lire les questions possibles, le délai (6 mois, 3 avec C1),
  le coût (aucun capital politique, une dépense passée par le moteur) ; lancer une étude **ou non**.
- Appris : les conseillers ne connaissent pas le monde ; une étude resserre et déplace leur fourchette, sans
  révéler la valeur du monde ; lancée en août, elle rend son résultat en février 2028 (mois 9), avec la pause
  automatique « étude rendue ».
- Condition : ouverture du panneau des études (`ecran` `etudes`, depuis les arbres ou depuis le niveau 2 de
  « Pourquoi ce chiffre ? »). Lancer l’étude n’est **pas** exigé.
- Autre chose : **le tutoriel ne lance jamais l'étude à la place du joueur et ne choisit pas la question** ;
  aucune question n'est présélectionnée dans le panneau. S'il ne lance pas d'étude en août, voir le rappel R-É
  (mois 4 ou 6).

**T3.3** — **Question** : « Rien n'est prévu ce mois-ci : jusqu'où pouvez-vous avancer sans rien manquer ? »
*Aide* : « Deux boutons font avancer le temps. »
- Action : « Jusqu'au prochain événement ».
- Appris : les pauses automatiques ; les réglables ; un mois creux peut durer moins d'une minute.
- Condition : `mois_quitte` (mode `prochain_evenement` ou `mois_suivant`).
- Autre chose : s'il choisit « Mois suivant », une bulle s'ancre au second bouton en septembre : « L'autre bouton avance
  jusqu'à la prochaine pause automatique ; elles se règlent dans le menu. »

### Mois 4 — septembre 2027 (budget, cadrage et brouillon, 8 à 10 min)

> **Révision J1-UX4 (GX-F2).** La ministre présente la base ; le joueur compose le **brouillon du budget** (atelier
> gratuit), avec la mention « prévision à refaire après la publication d'octobre ». T4.1 devient : « Le budget 2028
> part de la France « à règles inchangées ». Que voulez-vous y changer ? » ; aide : « Le brouillon ne coûte rien et
> ne vous engage à rien ; il sera déposé en octobre. » Condition (fermeture) : une modification de levier dans le
> brouillon, ou sortie de l'atelier.

**T4.1** — **Question** : « Le budget 2028 part de la France « à règles inchangées ». Qu'est-ce qui vous y
paraît prioritaire ? »
*Aide* : « Vous pouvez noter deux ou trois priorités pour octobre. »
- Action : ouvrir l'atelier du texte budgétaire (étape 1), noter des priorités.
- Appris : saison budgétaire (septembre à décembre) ; base tendancielle de l'année ; brouillon conservé.
- Condition : `ecran` (`atelier.base`) sur le texte budgétaire.
- Autre chose : passée ; reprise par T5.2.

**T4.2** — **Question** : « Qu'est-ce que l'administration peut mettre en place en même temps ? »
*Aide* : « La capacité administrative est dans la barre du haut. »
- Action : ouvrir le détail de la capacité.
- Appris : la capacité s'occupe et se libère ; un dispositif nouveau occupe plus qu'un changement de taux ;
  file d'attente.
- Condition : ouverture du détail de la capacité.
- Autre chose : passée.

**T4.3** — **Question** : « Quel nœud d'un arbre vous servirait d'ici un an, et combien de temps met-il à être
prêt ? »
*Aide* : « Tous les arbres sont ouverts, quelle que soit votre famille. »
- Action : ouvrir les arbres, lire un nœud, le débloquer ou non.
- Appris : coût selon le rang, capacité occupée pendant la préparation, délai, effet qui passe par un
  instrument et le moteur ; aucun arbre fermé.
- Condition : `bandeau_affiche` (`debloquer_noeud`) pour un nœud, suivi de `action_validee` ou de « Pas
  maintenant ».
- Autre chose : rien n'est reposé (P10 se mesure sur l'année, le tutoriel ne pousse pas à débloquer).

**R-É** (rappel d'étude, **une fois au plus**) — affiché seulement si aucune étude n'a été lancée depuis le
mois 3. Il apparaît **en septembre** (mois 4, après T4.3) ; si septembre a été sauté ou le guide coupé tout le
mois, **en novembre** (mois 6, après T6.3) ; jamais en octobre (mois le plus dense) ni après novembre (au-delà,
sans C1, le résultat tomberait après les mois 8 à 12, design.md §11.2).
**Question** : « Une étude lancée ce mois-ci rendrait son résultat en ⟨mois calculé : mars 2028 en septembre,
mai 2028 en novembre⟩. Une question de vos conseillers mérite-t-elle une étude ? »
- Action : ouvrir le panneau des études ; lancer ou non.
- Condition : ouverture du panneau, ou « Passer cette question ». Le rappel n'est jamais reposé, quel que soit
  le choix.
- Autre chose : même règle qu'en T3.2 : ni lancement automatique, ni question choisie à la place du joueur.

### Mois 5 — octobre 2027 (budget et résultats, 10 à 13 min ; révision J1-UX4)

> **Révision J1-UX4 (GX-F2).** Octobre garde la publication (T5.1), la prévision du brouillon recalculée (bulles
> T2.2 à T2.5, puis T5.3), l'**hypothèse de croissance** (nouvelle bulle T5.H ci-dessous) et le dépôt (T5.7).
> T5.2 est retirée (voir §2) ; T5.4 n'a plus de bulle automatique ; T5.5 et T5.6 restent consultables ; T5.8 se
> lit quand le joueur ouvre le Parlement, les demandes venant en novembre.
>
> **T5.H** — **Question** : « Quelle croissance défendez-vous devant le Parlement ? »
> *Aide* : « Vos conseillers donnent la chance de chaque hypothèse ; elle sera jugée en avril. »
> - Action : choisir basse, centrale ou haute à l'étape « Déposer » (aucune présélection).
> - Appris : l'hypothèse se lit sur la bande des conseillers du mois ; gain moyen nul ; jugée en avril sur un seuil
>   recalculé avec la législation en vigueur (design §17.6).
> - Fermeture : choix d'une hypothèse, ou sortie de l'étape.
> - Neutralité : la bulle ne cite aucune hypothèse ; la recommandation de la ministre est un texte du jeu, pas du
>   guide.

Arrivée : pause `publication` du 3e trimestre 2027 en tête du tableau de bord.

**T5.1** — **Question** : « Le trimestre publié s'écarte-t-il de ce que prévoyaient vos conseillers ?
Pourquoi ? »
*Aide* : « Chaque chiffre a un bouton « Pourquoi ? ». »
- Action : ouvrir « Pourquoi ? » sur une tuile publiée, lire la cascade, ouvrir un canal.
- Appris : écart entre prévision et publié ; cascade par canal ; trois niveaux (« Pourquoi ce chiffre ? » en
  trois clics au plus).
- Condition : `pourquoi_ouvert` niveau 1 depuis une tuile.
- Autre chose : **Report : novembre**. Le tutoriel ne désigne pas l'indicateur de la question P4 et ne donne
  aucune réponse.

**T5.2** — **Question** : « Quels leviers voulez-vous changer pour 2028 ? Que dit, et que ne dit pas encore, le
chiffre affiché à côté ? »
*Aide* : « Chaque chiffre porte une étiquette qui dit comment il est calculé. »
- Action : étape 2, modifier un ou plusieurs leviers ; lire l'effet mécanique étiqueté ; rencontrer
  éventuellement un refus structuré.
- Appris : leviers et bornes ; effet mécanique ; refus structuré ; leviers grisés et leur mention (si §11.4
  s'applique, sans que la question les cite).
- Condition : une modification de levier dans le texte budgétaire.
- Autre chose : s'il veut déposer la base sans modification, la question est cochée au dépôt.

**T5.3** — **Question** : « Combien ce budget vous coûtera-t-il en crédit politique ? D'où vient ce coût ? »
*Aide* : « Chaque terme du bandeau s'ouvre sur son « Pourquoi ? ». »
- Action : laisser la prévision se terminer ; ouvrir « Pourquoi ? » sur le terme « rejet prévu ».
- Appris : le rejet prévu se calcule sur toute la population, à partir de la prévision ; coût affiché = coût
  payé ; péremption si le texte change.
- Condition : `bandeau_affiche` pour le texte budgétaire, puis `pourquoi_ouvert` (origine `bandeau`) ; ou 10 s
  sur le bandeau complet.
- Autre chose : passée.

**T5.4** — **Question** : « Qui paie cette mesure ? »
*Aide* : « Ouvrez « Gagnants et perdants », triez par perte à 1 an, puis ouvrez une ligne. »
- Action : étape 4 ; tableau par segment ; cascade d'un segment.
- Appris : segments ; jour d'après contre 1 et 3 ans ; canaux ; le rejet prévu vient de ces pertes.
- Condition : `ecran` (`gagnants_perdants`) puis ouverture de la cascade d'un segment.
- Autre chose : passée. Fonctionne à l'identique que les vues restreintes du §11.4 soient grisées ou ouvertes (point 3).

**T5.5** (facultative) — **Question** : « Les centres d'études lisent-ils ces chiffres de la même façon ? »
*Aide* : « Les avis sont à côté de « Gagnants et perdants ». »
- Action : lire les avis.
- Appris : mêmes chiffres, trois grilles de lecture ; aucun avis n'est « le bon ».
- Condition : `ecran` (`avis`).
- Autre chose : passée.

**T5.6** (facultative) — **Question** : « Si vous changez une ligne pour un segment, qu'est-ce qui bouge
ailleurs ? »
*Aide* : « « Comparer » met côte à côte vos deux dernières versions prévues. »
- Action : modifier le texte ; voir la péremption ; comparer deux versions.
- Appris : prévision périmée ; version déjà prévue sans attente ; comparaison.
- Condition : affichage de la comparaison, ou deux versions prévues dans le mois.
- Autre chose : passée.

**T5.7** — **Question** : « Êtes-vous prêt à payer ce que dit le bandeau ? Que vous restera-t-il pour la suite
de l'année ? »
*Aide* : « Ne pas déposer ce mois-ci est aussi un choix : l'agenda dit ce qui se passe alors. »
- Action : déposer (étape 5) ou non.
- Appris : dépôt ; paiement ; calendrier novembre et décembre.
- Condition : `action_validee` (`deposer_texte`) pour le texte budgétaire, ou fin du mois.
- Autre chose : voir variante V2 (§4).

**T5.8** — **Question** : « Combien de voix ce texte a-t-il aujourd'hui, et qui pourrait le rejoindre ? »
*Aide* : « Le Parlement montre le décompte prévu et les demandes des groupes. »
- Action : ouvrir le Parlement après le dépôt ; lire le décompte et sa bande ; voir les demandes (les traiter
  est l'objet de novembre).
- Appris : décompte prévu ; demandes = modifications de leviers avec leur coût ; voie du 49.3 affichée si le
  décompte reste sous la majorité.
- Condition : `ecran` (`parlement`) après le dépôt.
- Autre chose : passée.

Sortie : version de test, question P4 (dialogue hors du guide) puis `mois_quitte`(5).

### Mois 6 — novembre 2027 (budget, 6 à 8 min)

Révision J1-UX4 : T5.8 (décompte du budget) s'affiche ici si le joueur n'a pas ouvert le Parlement en octobre ; T6.1 porte les demandes des groupes (E6).

**T6.1** — **Question** : « Les groupes ont des demandes : lesquelles acceptez-vous, et à quel prix ? »
*Aide* : « Une concession coûte dans le budget ; un ralliement sans concession coûte du capital politique. »
- Action : examiner une demande (bandeau au focus), accepter, refuser ou rallier.
- Appris : accepter modifie le texte et relance la prévision ; rallier coûte du capital politique ; le décompte
  se met à jour.
- Condition : `bandeau_affiche` pour une demande ou un ralliement (accepter n'est pas exigé).
- Autre chose : passée.

**T6.2** — **Question** : « Trois options, trois bandeaux : que coûte chacune, et à qui ? »
*Aide* : « Garder la règle actuelle est une option comme les autres. »
- Action : lire la carte de décret du mois (choisie par `game-designer-systemes`), décider.
- Appris : un décret a un effet immédiat calculé par le moteur ; chaque option a son bandeau.
- Condition : `action_validee` (`decret`), quelle que soit l'option.
- Autre chose : la carte de décret suspend l'avance tant qu'elle n'est pas tranchée (règle du jeu, pas du
  tutoriel) ; s'il ferme la carte, la bulle reste dans la liste du guide.

**T6.3** — **Question** : « Comment l'opinion a-t-elle réagi à l'annonce du budget ? »
*Aide* : « La popularité, le rejet par segment et le calque « ce qui a bougé » répondent chacun à leur façon. »
- Action : ouvrir le détail de la popularité, le rejet par segment, ou la carte.
- Appris : l'opinion bouge à l'annonce ; rejet par segment ; projection du modèle avec sa marge.
- Condition : ouverture du détail de la popularité, du rejet par segment, ou `ecran` (`carte`).
- Autre chose : passée.

Si R-É n'a pas encore été affiché (septembre sauté) et qu'aucune étude n'est en cours : R-É ici.

### Mois 7 — décembre 2027 (budget, 8 à 10 min)

**T7.1** — **Question** : « Avez-vous de quoi faire adopter le texte ? Et si ce n'est pas le cas ? »
*Aide* : « Le Parlement montre le vote, le 49.3 et le risque de censure estimé. »
- Action : vote ou 49.3.
- Appris : décompte et bande ; 49.3 et son coût ; risque de censure estimé avec bande ; conséquence d'une
  censure.
- Condition : `action_validee` du vote ou de `recourir_49_3`, ou étape de vote passée.
- Autre chose : voir variante V3 (censure).

**T7.2** — **Question** : « Le texte peut-il encore changer après le vote ? »
*Aide* : « Regardez l'étape suivante de la procédure. »
- Action : lire la décision du Conseil constitutionnel (deux règles du J1).
- Appris : contrôle de constitutionnalité ; disposition censurée éventuelle ; promulgation.
- Condition : affichage de l'étape « Conseil constitutionnel ».
- Autre chose : passée.

**T7.3** — **Question** : « Le SMIC sera revalorisé au 1er janvier : jusqu'où aller ? »
*Aide* : « Chaque option a son bandeau ; la carte dit pourquoi il n'y a pas d'option en dessous de la règle. »
- Action : décret D1.
- Appris : une asymétrie qui vient du droit, écrite et sourcée ; mêmes règles de bandeau.
- Condition : `action_validee` (`decret`) sur D1.
- Autre chose : comme T6.2.

**T7.4** (si un nœud débloqué en septembre est prêt) — **Question** : « Votre nœud de septembre est prêt :
qu'ouvre-t-il ? »
*Aide* : « Une pause vous l'a signalé ; l'arbre montre ce qu'il débloque. »
- Action : ouvrir le nœud ou l'instrument ouvert.
- Appris : pause `noeud_pret` ; un nœud ouvre un instrument, qui passe par un texte.
- Condition : `ecran` (`arbres`) ou ouverture de l'instrument dans l'atelier.
- Autre chose : passée.

**T7.5** — Écran « À vous » (après la promulgation, ou après la censure) : **Question** : « Que voulez-vous
avoir changé d'ici mai ? »
- Action : lire l'écran ; écrire une note facultative ; « Passer en janvier 2028 ».
- Appris : ce qui attend le joueur, sans ordre suggéré.
- Condition : `mois_quitte`(7). Fin du tutoriel (P7c).
- Autre chose : aucun autre chemin ; l'écran est le seul passage vers janvier.

## 4. Variantes d'état

| Variante | Déclencheur | Adaptation |
| --- | --- | --- |
| V1 | Aucun texte en juillet | Révision J1-UX4 : c'est désormais le cas général pour T2.2 à T2.5 (octobre) ; sans dépôt, T2.6 ne s'affiche pas et T2.7 attend le premier décompte prévu |
| V2 | Texte budgétaire non déposé en octobre | Le dialogue de confirmation du jeu s'affiche (loi spéciale au 1er janvier, aucune hypothèse jugée : `j1-parcours.md` §3.3, point 4) ; T5.H, T5.7, T5.8 et T6.1 ne s'affichent pas ; T6.2 et T6.3 restent |
| V3 | Censure adoptée en décembre | T7.2 tombe ; « À vous » garde sa structure et ajoute les conséquences (règle de design.md §12.2 : capital politique au plancher, pas de texte le mois suivant) ; même dernière question |
| V4 | Condition §11.4 levée (B10 livré) | Aucun changement : aucune étape ne cite les éléments concernés |
| V5 | Capital politique insuffisant pour une action visée par une question | La question reste ; le bandeau dit ce qui manque et la prochaine date ; la condition de passage accepte l'affichage du bandeau |
| V6 | Crise pendant le tutoriel (K2 tirée de la graine) | Pas de question propre ; la crise suit les règles du jeu (pause `crise`, présentée après l'étape budgétaire du mois) ; une bulle s'ancre à la crise : « Une crise est en cours ; elle a son propre compte à rebours. » |
| V7 | Variante « sans vue régionale » demandée par `neutralite` | T1.4 et T3.1 prennent leur variante (rejet par segment) |
| V8 | Étude lancée en août | R-É n'apparaît jamais ; la pause « étude rendue » de février 2028 appartient à la part non guidée (aucune question) |
| V9 | Étude lancée en décembre (indice 6) | Rendue à l'indice 12 : pas de pause ; affichée au bilan, écran 2, « rendue à l'ouverture du bilan » (design.md §11.3) |

## 5. Contrôles du script

### 5.1 Indépendance de R1 (§11.4, point 4)

Termes absents de toutes les questions, aides et bulles du guide ci-dessus (contrôle à refaire sur
`content/tutoriel/` par une recherche automatique, proposée comme test pour B4 ou la phase D) :
« barème », « impôt sur le revenu », « prélèvement forfaitaire », « PFU », « impatriés », « décile »,
« gagnants et perdants par région ». Les seules mentions de leviers dans ce script sont génériques
(« leviers », « texte ») ; les exemples des maquettes prennent des leviers du bloc 3 (TVA) et de la paire de
juillet (allègements de cotisations, investissement public).

### 5.2 Neutralité du texte

- Aucune question ne contient de levier nommé, de sens de réglage, de nœud recommandé ni d'option préférée.
- Mots évités : liste de `j1-chiffres.md` §7.
- Aucune personne réelle ni aucun parti réel ; « les groupes », « les centres d'études » restent génériques.
- La question finale n'a pas de réponse proposée (design.md §11.3).
- Les études : introduites par une question en août, rappelées une fois au plus, au plus tard en novembre ;
  jamais lancées ni choisies à la place du joueur (design.md §11.2, A6b).

### 5.3 Couverture des notions

| Notion | Étape où elle apparaît |
| --- | --- |
| Trois ressources | T1.3 (capital politique), T2.1 et T2.7 (temps parlementaire), T4.2 (capacité) |
| États d'un chiffre, bande | T1.2, T2.4, T5.1 |
| Effet mécanique (R2) | T2.3 (octobre) ; vu sans bulle dès juin |
| Atelier par étapes et bandeau | T1.3 (juin), T2.6 (juillet), T4.1 (septembre), T2.2 à T2.5, T5.3, T5.H, T5.7 (octobre) |
| Pourquoi ce chiffre ? | T2.5, T5.1, T5.3 |
| Gagnants et perdants par segment | T5.4 |
| Carte et calque « ce qui a bougé » | T1.4, T3.1, T6.3 |
| Avancer et pauses | T3.3 |
| Arbres | T4.3, T7.4 |
| Études d'évaluation | T3.2 (introduction), R-É (rappel unique, mois 4 ou 6) |
| Parlement, 49.3, Conseil constitutionnel | T2.7, T5.8, T6.1, T7.1, T7.2 |
| Décrets | T6.2, T7.3 |

### 5.4 Durées visées par mois

| Mois | Questions (obligatoires + facultatives) | Durée visée |
| --- | --- | --- |
| 1 juin | 2 bulles au plus (T1.3, T1.5) | 2 à 4 min |
| 2 juillet | T1.2, T1.1, T2.6, T2.7 (+ T3.2 si E1 « étude ») | 3 à 5 min |
| 3 août | 3 | 3 à 5 min |
| 4 septembre | 3 (+ R-É) ; brouillon du budget | 8 à 10 min |
| 5 octobre | T5.1, T2.2 à T2.5, T5.3, T5.H, T5.7 (+ T5.4, T5.8 si rencontrées) | 10 à 13 min |
| 6 novembre | 3 (+ T5.8, + R-É si septembre sauté) | 7 à 9 min |
| 7 décembre | 4 (+ T7.4 si nœud prêt) | 8 à 10 min |
| **Total** | | **41 à 56 min** (révision J1-UX4 ; borne basse de P7c au rang de signal, à décider) |

Si les pilotes dépassent encore P7b en octobre, déplacer T2.2 et T2.5 en novembre (lecture de la prévision du
texte déposé), puis T5.3.
