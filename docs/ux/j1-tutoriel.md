# Script du tutoriel « Budget 2028 » (mois 1 à 7, juin à décembre 2027)

- Auteur : `ux-designer` (version du prompt 1), tâche J1-A5
- Date : 2026-12-14
- Statut : proposition ; textes à externaliser (proposition : `content/tutoriel/budget-2028.yaml`), relus par
  `narrative-designer` et `neutralite`
- Sources internes : `docs/spec/design.md` révision 3 avec l'amendement A6b (§2, §4, §6.4, §8, §11, §12.1,
  §13), `docs/adr/0004-consignes-j1.md`
- Documents liés : `j1-parcours.md` (écrans et télémétrie), `j1-chiffres.md`, `maquettes/`

## 1. Principes

1. **Le vrai jeu, la vraie graine** : aucune règle n'est assouplie, aucun chiffre n'est arrangé (design.md
   §11.2). Le tutoriel ne produit aucun effet dans le moteur.
2. **Des questions, pas des consignes.** Chaque étape pose une question ouverte. Une ligne d'aide facultative
   dit où chercher, jamais quoi décider. « Où regarder ? » met en évidence l'élément visé, à la demande
   seulement.
3. **Aucune réponse suggérée.** Aucune question ne recommande un levier, un sens de réglage, un nœud, une
   option de décret ou un vote. Les choix du joueur ne sont jamais commentés (« bon choix », « attention »).
4. **Jamais bloquant.** Toute action reste possible ; une question se résout par un événement observé ou par
   « Passer cette question ». Le carnet se masque.
5. **Indépendant de R1** (design.md §11.4, point 4) : aucune question, aucune aide, aucun exemple et aucune
   pause ne cite le barème de l'impôt sur le revenu, le prélèvement forfaitaire unique, le régime des
   impatriés, ni une vue de gagnants et perdants par décile ou par région. Le script fonctionne à l'identique
   que ces éléments soient grisés ou ouverts (B10 livré). Contrôle au §5.
6. **Indépendant de la paire de juillet** (§11.5, non choisie) : les questions de juillet ne nomment aucun des
   deux textes ; seule la question T2.5 (financement par la dette) dépend d'une propriété commune aux deux par
   construction.
7. **Temps** : 59 à 74 minutes visées pour les sept mois (P7c : médiane entre 55 et 85).

## 2. Règles du carnet

| Situation | Comportement |
| --- | --- |
| Début de mois | Le carnet affiche la première question non résolue du mois et la liste du mois |
| Question résolue | Par l'événement de la colonne « Condition de passage » ; la suivante s'affiche, annoncée une fois au lecteur d'écran |
| « Passer cette question » | Marquée passée ; jamais reposée, sauf report explicite |
| Le joueur fait une autre question du mois d'abord | Elle est cochée quand son événement arrive ; l'ordre est une suggestion |
| Rappel R-É (études) | Une seule fois dans tout le tutoriel, au mois 4 ou au mois 6 (§3) |
| Le joueur quitte le mois avec des questions ouvertes | Elles tombent, sauf celles marquées **Report** (reposées au mois indiqué, une seule fois) |
| « Jusqu'au prochain événement » saute des mois du tutoriel | Les questions des mois sautés tombent, sauf reports ; le carnet du mois d'arrivée commence par une ligne : « Vous avez avancé jusqu'à ⟨mois⟩. » |
| Carnet masqué | Les questions continuent de se résoudre en arrière-plan ; une pastille sur le bouton du carnet signale une nouvelle question, sans son |
| Fin du tutoriel | Écran « À vous » (T7.5), puis le carnet disparaît définitivement |

Télémétrie : le carnet n'émet aucun événement du §13.1 ; proposition facultative `tuto_question`
(`j1-parcours.md` §6.1).

## 3. Le script

Format de chaque étape : **Question** (texte affiché) · *Aide* (ligne facultative) · Action attendue ·
Ce qui est appris · Condition de passage · Si le joueur fait autre chose.

### Mois 1 — juin 2027 (creux, 6 à 8 min)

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

### Mois 2 — juillet 2027 (résultats et texte, 12 à 15 min)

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
- Autre chose : s'il choisit « Mois suivant », le carnet de septembre commence par « L'autre bouton avance
  jusqu'à la prochaine pause automatique ; elles se règlent dans le menu. »

### Mois 4 — septembre 2027 (budget, cadrage, 6 à 8 min)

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
mois 3. Il apparaît **en septembre** (mois 4, après T4.3) ; si septembre a été sauté ou le carnet masqué tout le
mois, **en novembre** (mois 6, après T6.3) ; jamais en octobre (mois le plus dense) ni après novembre (au-delà,
sans C1, le résultat tomberait après les mois 8 à 12, design.md §11.2).
**Question** : « Une étude lancée ce mois-ci rendrait son résultat en ⟨mois calculé : mars 2028 en septembre,
mai 2028 en novembre⟩. Une question de vos conseillers mérite-t-elle une étude ? »
- Action : ouvrir le panneau des études ; lancer ou non.
- Condition : ouverture du panneau, ou « Passer cette question ». Le rappel n'est jamais reposé, quel que soit
  le choix.
- Autre chose : même règle qu'en T3.2 : ni lancement automatique, ni question choisie à la place du joueur.

### Mois 5 — octobre 2027 (budget et résultats, 18 à 20 min)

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

Sortie : version de test, question P4 (dialogue hors carnet) puis `mois_quitte`(5).

### Mois 6 — novembre 2027 (budget, 6 à 8 min)

Reports possibles en tête : T5.1.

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
  tutoriel) ; s'il ferme la carte, le carnet garde la question.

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
| V1 | Aucun texte en juillet | T2.2 à T2.6 marquées « Report : octobre » ; T5.2 et T5.3 portent les notions (effet mécanique, prévision) ; T2.5 tombe ; T2.7 reste |
| V2 | Texte budgétaire non déposé en octobre | Le dialogue de confirmation du jeu (règle à fixer, `j1-parcours.md` §8, question 2) s'affiche ; le carnet de novembre ne pose pas T6.1 et commence par « Le texte budgétaire n'est pas déposé : ⟨conséquence selon la règle⟩ » ; T6.2 et T6.3 restent |
| V3 | Censure adoptée en décembre | T7.2 tombe ; « À vous » garde sa structure et ajoute les conséquences (règle de design.md §12.2 : capital politique au plancher, pas de texte le mois suivant) ; même dernière question |
| V4 | Condition §11.4 levée (B10 livré) | Aucun changement : aucune étape ne cite les éléments concernés |
| V5 | Capital politique insuffisant pour une action visée par une question | La question reste ; le bandeau dit ce qui manque et la prochaine date ; la condition de passage accepte l'affichage du bandeau |
| V6 | Crise pendant le tutoriel (K2 tirée de la graine) | Pas de question propre ; la crise suit les règles du jeu (pause `crise`, présentée après l'étape budgétaire du mois) ; le carnet ajoute une ligne : « Une crise est en cours ; elle a son propre compte à rebours. » |
| V7 | Variante « sans vue régionale » demandée par `neutralite` | T1.4 et T3.1 prennent leur variante (rejet par segment) |
| V8 | Étude lancée en août | R-É n'apparaît jamais ; la pause « étude rendue » de février 2028 appartient à la part non guidée (aucune question) |
| V9 | Étude lancée en décembre (indice 6) | Rendue à l'indice 12 : pas de pause ; affichée au bilan, écran 2, « rendue à l'ouverture du bilan » (design.md §11.3) |

## 5. Contrôles du script

### 5.1 Indépendance de R1 (§11.4, point 4)

Termes absents de toutes les questions, aides et lignes du carnet ci-dessus (contrôle à refaire sur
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
| Effet mécanique (R2) | T2.3, T5.2 |
| Atelier par étapes et bandeau | T2.2 à T2.6, T5.2 à T5.7 |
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
| 1 juin | 5 | 6 à 8 min |
| 2 juillet | 7 | 12 à 15 min |
| 3 août | 3 | 3 à 5 min |
| 4 septembre | 3 (+ R-É) | 6 à 8 min |
| 5 octobre | 6 + 2 | 18 à 20 min |
| 6 novembre | 3 (+ R-É si septembre sauté) | 6 à 8 min |
| 7 décembre | 4 (+ T7.4 si nœud prêt) | 8 à 10 min |
| **Total** | | **59 à 74 min** |

Si les pilotes dépassent P7b en octobre, retirer d'abord T5.5 et T5.6 (facultatives), puis déplacer T5.8 en
novembre.
