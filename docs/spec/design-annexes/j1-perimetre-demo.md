# Annexe au design du J1 : périmètre de jeu de la démo « Budget 2028 », famille écologiste, écran de fin

- Auteur : `game-designer-systemes` (version du prompt 1), tâche J1-B2b
- Date : 2026-12-14
- Statut : proposition. À valider par `directeur-jeu` (§10). Textes (§7, `content/demo/textes.yaml`) et
  ordre d'affichage (§6.3) à relire par `neutralite`.
- Base : ADR 0006 (points 1, 4 à 8 et 10), `docs/ROADMAP.md` (J1, contenu de la démo, règles de construction 2 et
  3), `design.md` §7 à §12, §16 et §17, `docs/mecanismes/POL-003.md` et `POL-004.md`, revue de neutralité de la
  phase A (5b, réserve U2), annexe `j1-ressources-et-calendrier.md`.
- Données :
  - `params/jeu/perimetre/demo.yaml` (périmètre : leviers, décrets, crises, nœuds, familles) ;
  - `params/jeu/calendrier.yaml` (`jeu.calendrier.demo_indice_fin`) ;
  - `content/arbres/commun.yaml`, `sociale_democrate.yaml`, `liberale.yaml` (nœuds du J1, sans chiffre) ;
  - `content/demo/textes.yaml` (textes des éléments fermés et de l'écran de fin).

Toutes les valeurs sont des règles de jeu (`hypothese_de_jeu`). Aucune valeur économique n'est écrite ici.

---

## 1. Principes

1. **La démo est un sous-ensemble du jeu, pas un autre jeu.** Le moteur, les règles, les coûts et les délais sont
   ceux du J1. La démo ne fait que fermer des éléments et s'arrêter à l'indice 12. Le moteur continue de simuler
   36 mois pour les robots et la partie interne.
2. **Tout est fermé par défaut.** Un élément s'ouvre par un commit relu quand ses conditions sont remplies
   (ADR 0006, point 6), jamais pour équilibrer une voie.
3. **Fermé pour tous, de la même façon.** Un élément fermé l'est pour toutes les familles, toutes les graines et
   les deux sens, avec le même texte. Aucun état ne dépend du joueur.
4. **Symétrie vérifiée, pas compensée.** On vérifie voie par voie que chacune garde ses instruments. Un écart est
   publié dans les notes de version et le rapport de `neutralite`, jamais compensé par un autre élément (ROADMAP,
   règle 3).
5. **Rien de joué ne doit être inutile sans que le joueur le sache.** Tout bandeau dont l'effet tombe après
   l'indice 12 le dit (texte `demo.noeud.effet_apres_fin`), avant que le joueur ne paie.

## 2. Leviers

### 2.1 États

| État | Sens | Texte |
| --- | --- | --- |
| `ouvert` | Exposé, réglable dans les deux sens, avec l'étiquette de son mode (« effet mécanique ») | — ; `demo.levier.biais_affiche` si un biais est affiché |
| `ferme` | Grisé dans l'atelier, sans prévision ni bandeau | `demo.levier.ferme` |
| `ferme_biais` | Fermé tant qu'un biais connu n'est pas mesuré **et** affiché là où le chiffre se lit (R1, B10, design §11.4). Passe à `ouvert` avec `biais_affiche` renseigné, jamais sans | `demo.levier.ferme_biais` (texte du design §11.4) |
| `hors_demo` | Hors du périmètre, quel que soit l'état de sa validation | `demo.levier.version_complete` |

**Condition d'ouverture**, pour tout levier (ADR 0006, point 6, et critères de passage du J1) :
- toutes ses fiches sont `validee` ;
- ses épisodes sont verts dans le dernier rapport de validation, ou son biais est affiché ;
- les invariants sont verts ;
- son rendement d'un point est dans la fourchette des chiffrages publiés ;
- ses deux sens sont réglables.

**Changement d'état** : `econometre` propose, rapport à l'appui ; `neutralite` relit tout passage depuis
`ferme_biais` ; le manager approuve. Au gel (15 février 2027), la liste des leviers `dans_demo` est figée ; seuls
leurs états peuvent encore passer à `ouvert`.

### 2.2 Liste visée

Aujourd'hui, **tous les états sont `ferme`**, sauf le barème et le régime des impatriés (`ferme_biais`). Aucun
épisode de la démo n'est encore vert.

| Levier (`id`) | Groupe | Épisodes de la condition | Borne légale | État |
| --- | --- | --- | --- | --- |
| CSG (`csg`) | Budget, effet mécanique | CICE, invariants | — | `ferme` |
| TVA, taux normal (`tva_taux_normal`) | idem | CICE, invariants | taux minimum de la directive TVA | `ferme` |
| IS (`impot_societes`) | idem | CICE, invariants | plancher du Pilier 2 | `ferme` |
| Allègements de cotisations patronales (`allegements_cotisations_patronales`) | idem | CICE, invariants | — | `ferme` |
| Emploi public (`emploi_public`) | idem | CICE, invariants | — | `ferme` |
| Investissement public (`investissement_public`) | idem | CICE, invariants | — | `ferme` |
| Minima sociaux (`minima_sociaux`) | idem | CICE, invariants | — | `ferme` |
| Indexation des barèmes et des prestations (`indexation_baremes_prestations`) | idem | CICE, invariants | — | `ferme` |
| Fiscalité de l'énergie, composante carbone (`accises_energie_carbone`) | Carbone et énergie, effet mécanique | invariants ; place de CARBONE-2018 à fixer par `econometre` | minima de la directive 2003/96/CE | `ferme` |
| Barème de l'IR (`bareme_ir`) | Barème, objectif prioritaire | IR-2020, invariants, B10 testé dans les deux sens, rendement d'un point | — | `ferme_biais` |
| Retraites, âge et indexation (`retraites`) | Paire indivisible | RETR-2010 et témoins, invariants | — | `ferme` |
| Impôt sur la fortune, ISF et IFI en un levier (`impot_fortune`) | Paire indivisible | ISF-IFI-2018 et témoin, invariants | — | `ferme` |
| PFU, droits de succession, taxe sur la détention immobilière | Hors démo | — | — | `hors_demo` |

S'y ajoutent les **instruments ouverts par des nœuds** (§5), qui suivent la même règle : `enveloppe_formation`,
`reglementation_services`, `regime_impatries` (`ferme_biais`, R1), `moyens_controle_fiscal`,
`pre_remplissage_prestations` et `regle_affectation`. Les instruments des nœuds hors démo sont `hors_demo`.

**Indexation des barèmes et des prestations.** Ce levier règle l'écart à l'indexation usuelle de la base de
référence (annexe des ressources, §6.1). Il ne touche ni le barème de l'IR ni le PFU, qui restent indexés
selon leur propre levier : sans cette exclusion, il rouvrirait R1 par la bande. Il ne touche pas non plus les
pensions, qui relèvent du levier retraites. La liste exacte des paramètres revient à `eco-fiscalite`.

**Paire retraites et patrimoine.** Les deux leviers portent `paire: retraites_patrimoine`. Ils s'ouvrent ensemble
si et seulement si les deux remplissent leur condition au gel. Sinon, aucun ne s'ouvre. Le contrôle en CI doit
refuser une paire dont un seul membre est `ouvert`.

**Carbone et énergie.** Le levier se règle dans les deux sens, jusqu'aux minima de la directive. L'effet
mécanique demande la consommation d'énergie des ménages par segment, donc la fiche `MAC-` « énergie exogène »
(design §10.3). C'est la même fiche que D6 et K2 : si elle est validée à temps, l'entrée de K2 et de D6 devient
une question à poser (§4).

## 3. Décrets

| Décret | Démo | Quand (mois de la démo) | Remarque |
| --- | --- | --- | --- |
| D1 SMIC | oui | mois 7 (décembre), `jeu.calendrier.decret_smic_mois` | Pas d'option sous la règle légale : asymétrie du droit, écrite sur la carte |
| D2 point d'indice | oui | mois 6 (novembre), `jeu.calendrier.decret_point_indice_mois` | Repli du design (D4) hors démo : voir ci-dessous |
| D3 crédits en cours d'année | oui | Après un mois de résultats (mois 2, 5, 8 ou 11) où la dépense publiée sort de la bande des conseillers, **dans un sens ou dans l'autre** | Aucun seuil chiffré nouveau |
| D8 aide exceptionnelle | oui | Après un mois de résultats où la hausse des prix publiée dépasse le haut de la bande des conseillers, quelle qu'en soit l'origine | Pas d'option de baisse (un transfert est positif ou nul) : asymétrie de l'instrument, écrite sur la carte |
| D6 bouclier tarifaire | seulement si K2 entre | Pendant K2 | Hors démo aujourd'hui |
| D4, D5, D7, D9, D10 | non | — | ADR 0006, conséquences |

**Repli de D2.** Le design prévoit D4 au même mois si la fiche de rémunération par agent n'est pas validée. D4
est hors de la démo : ce repli n'existe plus. Si D2 manque au gel, novembre n'a pas de carte de décret et la
première carte du tutoriel devient D1, en décembre. `ux-designer` déplace alors T6.2 au mois 7. Je ne propose pas
d'autre décret de repli : tous les candidats sont hors démo ou déclenchés par un événement, donc absents à date
fixe.

**Déclencheur de D8.** Sans K2, je reprends la forme du déclencheur de D3 : une publication hors de la bande des
conseillers. Elle n'introduit aucun seuil nouveau et ne dépend pas de l'origine du choc (TVA, carbone, prix
importés). Conséquence à connaître : une hausse des prix que les conseillers avaient prévue (par exemple la
mesure du joueur, bien prévue) ne déclenche pas la carte. C'est voulu : la carte répond à une surprise.

## 4. Crises

| Crise | Démo | Condition |
| --- | --- | --- |
| K1 tension sur la dette | oui | Fiche `FIN-` ; seuils de la défaite dans `params/jeu/` (à écrire avec la fiche). Réponses : texte de loi court avec les leviers ouverts, règle d'affectation si C7 est prêt, attendre. D10 est hors démo |
| K3 mobilisation sociale | conditionnelle | Les sept assiettes et le calibrage A, B, C de POL-004. Sinon K3 est absente : le coût d'une mobilisation est nul pour tous, dans les deux sens. D9 hors démo : pas de réponse « réquisition » |
| K2 choc énergétique | non | Hors du chemin critique (ADR 0006). Voir la remarque sur le carbone au §2.2 |

Une crise K1 à son issue la plus grave arrête la démo avant le mois 12. L'écran de fin est alors le même, avec
le titre de fait `demo.fin.titre.defaite` (§7).

## 5. Arbres

### 5.1 Arbre commun

C1, C2, C3, C4 et C7 sont jouables. C5 et C6 dépendent de fiches `nouvelle` (recouvrement `FIS-` ; recours et
indus `SOC-`) : ils sont jouables si leur fiche est `validee` au gel, sinon visibles et fermés
(`demo.noeud.version_complete`). L'arbre commun sert toutes les voies de la même façon, donc fermer C5 et C6
ne crée pas d'écart entre les voies.

Deux nœuds communs ont un effet qui tombe, au mieux, à la fin de la démo :
- **C3** : sa capacité arrive 12 mois après le déblocage, donc au plus tôt à l'indice 12. Le bandeau l'affiche
  (`demo.noeud.effet_apres_fin`). C3 reste jouable : c'est le choix lent de la paire C3-C4 (design §8), et le
  joueur le paie en le sachant.
- **C7** : il demande une place à l'ordre du jour, donc un déblocage en session, au plus tôt en octobre
  (indice 4). Il est prêt au plus tôt à l'indice 10, et sa règle d'affectation ne peut entrer dans un texte voté
  avant l'indice 12. Il reste jouable : il ouvre la seconde année et prépare les nœuds de la version complète.

### 5.2 Fenêtre de 12 mois

Règle : un nœud n'est jouable dans la démo que si son **indice de disponibilité au plus tôt** est strictement
inférieur à `jeu.calendrier.demo_indice_fin` (12). Le calcul suppose un déblocage à l'indice 0 (mois 1). Chaque
prérequis est pris au plus tôt. Les nœuds qui demandent une place attendent la session. Les délais sont ceux du
rang : 3, 6 et 9 mois.

| Nœud | Chemin le plus court | Prêt au plus tôt (indice) | Démo |
| --- | --- | --- | --- |
| C1, C3, C4, SD1, SD2, L1, L2 | racine | 3 (septembre 2027) | jouable |
| C2 | C1 → C2 | 9 (mars 2028) | jouable |
| C5 | C3 ou C4 → C5 | 9 | conditionnel |
| C6 | C3 → C6 | 9 | conditionnel |
| C7 | C1, session, C7 | 10 (avril 2028) | jouable |
| SD3 | SD2 → SD3 | 9 | jouable |
| L3 | L1 → L3 | 9 | jouable |
| SD4, L5 | C1 → C7 → nœud | 16 | **hors démo** |
| SD5, L4 | racine → intermédiaire → profond | 18 | hors démo |
| SD6, L6 | C1 → C7 → intermédiaire → profond | 25 | hors démo |

Ces indices sont recopiés dans `params/jeu/perimetre/demo.yaml` pour la relecture. Un test doit les recalculer à
partir de `content/arbres/` et de `params/jeu/`. Ce test est demandé à `qa` (§9).

Un intermédiaire prêt à l'indice 9 ouvre un instrument budgétaire. Il peut entrer dans un texte de loi déposé à
l'indice 9 : examen de 2 mois, vote à l'indice 11, en vigueur au mois 12. C'est serré, mais c'est le même
calendrier pour SD3 et pour L3.

### 5.3 Trois nœuds jouables par voie : SD1, SD2, SD3 et L1, L2, L3 (correction de la ROADMAP)

La ROADMAP cite SD1 à SD3, L1, L2 et L5. **L5 n'est jamais prêt dans la démo** : il dépend de C7, lui-même
après C1, et il est prêt au plus tôt à l'indice 16. Avec cette liste, la voie libérale aurait trois nœuds
déblocables mais deux seulement utilisables, contre trois pour la voie sociale-démocrate. Ce serait une
asymétrie par construction.

Le miroir exact de SD3 (intermédiaire qui demande une racine de la même voie) est **L3**. De même, le miroir de
L5 est SD4 (intermédiaire qui demande C7). Je propose donc **SD1, SD2, SD3 et L1, L2, L3** : deux racines et un
intermédiaire de même place, prêts aux mêmes dates, pour 28 points de capital chacun (8 + 8 + 12).

Deux de ces nœuds ont un instrument dont l'ouverture est incertaine au gel :
- **SD3** : son enveloppe de formation n'est pas parmi les leviers sûrs ; elle a sa propre fiche (`prévue`) ;
- **L3** : le régime des impatriés est couvert par R1, comme sa réserve du design (le PFU).

Pour qu'aucune voie ne perde son troisième nœud à cause d'une validation, je propose une **réserve de démo**,
du même type que les réserves du design §9.3 : la forme pluriannuelle d'un levier sûr, réglable dans les deux
sens, sans fiche nouvelle.

| Nœud | Instrument prévu | Réserve du design (§9.3) | Réserve de démo | Pourquoi ce levier |
| --- | --- | --- | --- | --- |
| SD3 | Enveloppe pluriannuelle éducation et formation | — | Trajectoire pluriannuelle de l'emploi public | Dépense de personnel qui porte la formation ; levier sûr non utilisé par SD1 et SD2 |
| L3 | Régime des impatriés | Trajectoire du PFU (R1, fermée) | Trajectoire pluriannuelle de la CSG | Prélèvement qui porte aussi sur les revenus du capital ; levier sûr non utilisé par L1 et L2 |

**Règle d'application**, la même pour les deux voies :
- si l'instrument prévu est `ouvert` au gel, le nœud l'ouvre ;
- sinon, sa réserve du design, si elle est ouverte (L2 → trajectoire des allègements) ;
- sinon, sa réserve de démo, si elle est ouverte ;
- sinon, le nœud est visible et fermé (`demo.noeud.ferme`) et l'écart est publié.

Le bandeau d'un nœud en réserve le dit (`demo.noeud.reserve`). Les réserves de démo ne modifient pas le design
§9.3 pour la version complète. Note pour cette version complète : la trajectoire de l'emploi public est aussi la
réserve de L6. Si les deux réserves servaient à la fois, la règle 6 du design §7 s'appliquerait (même
instrument, deux chemins).

Les autres nœuds des voies (SD4 à SD6, L4 à L6) sont visibles et fermés, avec la mention
`demo.noeud.version_complete`. Leurs prérequis restent affichés, pour que le joueur voie où mène la voie.

### 5.4 Symétrie de la démo (pour la revue de neutralité)

| Critère | Sociale-démocrate | Libérale |
| --- | --- | --- |
| Nœuds jouables par rang (R / I / P) | 2 / 1 / 0 | 2 / 1 / 0 |
| Capital pour les trois nœuds | 28 | 28 |
| Prêt au plus tôt (racines ; intermédiaire) | 3 ; 9 | 3 ; 9 |
| Instruments qui demandent un texte ordinaire | 0 | 1 (L2), 0 si L2 est en réserve |
| Capacité en mise en œuvre (critère 6.2) | 0 | 2 (L2), 0 si L2 est en réserve |
| Nœuds qui peuvent passer en réserve | SD3 (réserve de démo) | L2 (réserve du design), L3 (réserve de démo) |
| Nœuds couverts par R1 | 0 | L3 (instrument prévu) |
| Nœuds visibles et fermés | 3 | 3 |

**Écarts publiés.** L2 demande un texte ordinaire et 2 points de capacité. C'est l'écart déjà publié au design
§9.4, réduit à un nœud. La voie libérale dépend davantage des réserves : deux nœuds contre un, parce qu'elle a
plus de fiches `nouvelle` (design §9.4) et que L3 est couvert par R1. Chaque passage en réserve est publié dans
les notes de version.

## 6. Famille écologiste et familles sans voie propre

### 6.1 Les familles n'ont pas de voie

La condition du brief (« si chaque famille jouable a une voie partielle ») n'est pas remplie, et ne doit pas
l'être. Dans le jeu, une voie est un arbre de doctrines, ouvert à tous (design §7, règle 4 ; spec 10, « tous les
arbres de doctrines lui sont ouverts »). Une famille est le groupe parlementaire qui soutient le joueur : elle
n'agit que par ses sièges, donc par le coût de ralliement (design §6.1). Aucune des sept familles n'a de voie
propre, la sociale-démocrate et le centre libéral compris. La ressemblance des noms est un risque de lecture
(§6.3).

Je ne propose donc pas de « voie écologiste » de trois nœuds :
- la vision prévoit quatre voies (sociale-démocrate, socialiste, libérale, souverainiste et autoritaire) et
  aucune voie écologique ;
- une voie réservée à une famille serait un contenu propre à une famille, contraire à la règle « mêmes règles
  pour toutes les familles » (ADR 0004, point 13 ; ADR 0006, point 8) ;
- une voie écologique ouverte à tous serait une nouvelle voie pour tous. Ses instruments (émissions, énergie,
  transports) demandent des fiches qui n'existent pas, et le levier carbone n'est qu'en effet mécanique : un tel
  arbre n'aurait ni outils riches ni risques réels. Si l'humain le veut, ce sera après le J2, comme voie ouverte
  à tous, avec ses fiches et ses cas comparés (`eco-comparee`).

### 6.2 Comment une famille sans voie propre joue

La règle est la même pour les sept familles, l'écologiste comprise :
- **Ressources** : même capital de départ (60), mêmes gains, mêmes coûts, même capacité.
- **Arbres** : l'arbre commun et les deux voies partielles, au même coût, avec les mêmes nœuds jouables (§5).
  Une famille peut piocher dans les deux voies.
- **Leviers** : la même liste, au même état (§2). Le levier carbone, s'il est ouvert, l'est pour toutes les
  familles et dans les deux sens.
- **Objectifs** : la liste commune (dette, pauvreté, inégalités, revenu médian, plein emploi), avec les mêmes
  seuils. Il n'y a pas d'objectif climatique dans la démo : le moteur n'a pas de variable d'émissions. Ce manque
  vaut pour toutes les familles. Il est à inscrire à la ROADMAP (J2 ou après), pas à compenser.
- **Difficulté affichée** : celle de POL-003, calculée par le moteur pour chaque famille. Pour l'écologiste,
  avec le registre actuel : 39 sièges, 250 voix manquantes, au moins 2 groupes à rallier.

**Point à surveiller sur la difficulté écologiste.** `verificateur-sources` a relevé que ParlGov classe le
Mouvement démocrate parmi les conservateurs (`sources/registre.yaml`). Si `politologue` applique la règle 1 de
POL-003, `centre_liberal` passe à 124 sièges et `droite` à 101. Les deux plus grands groupes, avec 39 sièges
écologistes, font alors 283 voix, moins que 289 : **la famille écologiste devra rallier au moins 3 groupes**,
comme la souverainiste. L'écran le montrera tel quel. On ne modifie pas l'Assemblée pour l'éviter (POL-003).
Le chiffre ne doit donc jamais être écrit dans un texte : il vient du moteur.

### 6.3 Écran de lancement

- **Ordre** : alphabétique du nom de famille affiché (réserve U2) : Centre libéral, Droite, Droite nationale,
  Écologiste, Gauche radicale, Sociale-démocrate, Souverainiste. Aucune présélection, en grille, même gabarit.
  L'ordre est donné par des clés ASCII dans `params/jeu/perimetre/demo.yaml` (`familles.ordre_fr`), pour ne pas
  dépendre d'une collation locale. Il est à recalculer pour chaque langue d'affichage.
  `docs/ux/j1-parcours.md` §4.1 dit encore « dans l'ordre du fichier » : à corriger par `ux-designer`.
- **Phrase commune** (`demo.lancement.arbres`), la même sur l'écran, quelle que soit la famille : « Les arbres de
  doctrines ne dépendent pas de la famille choisie… ».
- **Risque de lecture des noms de voie.** « Sociale-démocrate à la danoise » et « Libérale » ressemblent à deux
  noms de famille (« Sociale-démocrate », « Centre libéral »). Un joueur écologiste peut croire que deux familles
  ont « leur » voie et pas lui. Parade de la démo : sous chaque titre de voie, la ligne `demo.arbre.ouvert_a_toutes`.
  Question pour `neutralite` : faut-il des noms de voie qui ne reprennent aucun nom de famille ? Le même risque
  existe pour la voie « souverainiste et autoritaire » de la version complète.

## 7. Écran de fin

### 7.1 Enchaînement

À l'indice 12 (`jeu.calendrier.demo_indice_fin`), ou plus tôt sur une défaite K1 :
1. **Bilan d'étape** (design §12.1), écrans 1 et 2 sans changement ;
2. **La suite** : « Terminer la première année » seul, avec `demo.bilan.suite` ;
3. **Écart à la France tendancielle** : écart réel, puis projeté (design §12.1, point 4), sous la condition §11.4 ;
4. **Révélation** du monde caché (design §12.1, point 6) ;
5. **Écran de fin**, ci-dessous. La partie est close : la sauvegarde reste lisible, elle n'avance plus.

### 7.2 Contenu, dans l'ordre

1. Titre de fait : `demo.fin.titre.mois_12` ou `demo.fin.titre.defaite`, puis le résumé correspondant.
2. **Rejouer ce monde** et **Autre monde** : deux boutons de même forme, en tête de l'écran. Rejouer est le
   critère prioritaire du J1 (P0b) : rien ne passe avant eux.
3. **Code de partie** : scénario, version du jeu (`/v/N/`) et graine, copiable. Un code d'une autre version
   affiche `demo.fin.code.autre_version` et renvoie vers l'adresse de sa version, plutôt que de rejouer un autre
   monde sans le dire. Le format exact relève de `architecte` et `dev-interface`.
4. **Exporter la sauvegarde** (`.sav`).
5. **Suivre le développement** : un bloc sous les précédents, plus discret, avec le texte
   `demo.fin.steam.texte`, le bouton « Voir la page Steam » et la note « Lien externe. Il ne transmet rien de
   votre partie. »
6. **Mentions** (`demo.fin.mentions`), avec le lien vers la page Méthode : une capture de cet écran circulera,
   elle doit porter la mention.

### 7.3 Règles de neutralité et d'honnêteté de l'écran de fin

- **Même écran pour tous** : aucun texte ne dépend de la famille, de la voie, des objectifs ni du résultat. Les
  deux titres décrivent un fait (mois 12 atteint, crise de financement), sans jugement.
- **L'invitation Steam ne vient qu'à la fin**, jamais en cours de partie, sans fenêtre surgissante, sans compte à
  rebours, sans bouton mis en avant au-dessus de « Rejouer ».
- **Le lien ne transmet rien** : aucune donnée de partie dans l'adresse (ni famille, ni graine, ni résultat). Si
  la télémétrie facultative est active, elle compte le clic sans autre donnée (événement à ajouter par
  `ux-designer`, sans la famille, ADR 0006, point 11).
- **Version de bureau** (Next Fest) : même texte ; le bouton ouvre la page du magasin dans le client Steam.
- **Aucune promesse datée** : le texte dit ce qui est prévu, sans date ni superlatif.
- Textes à relire par `neutralite`, puis par `narrative-designer` pour le ton.

## 8. Données et paramètres ajoutés

| Fichier | Contenu |
| --- | --- |
| `params/jeu/calendrier.yaml` | `jeu.calendrier.demo_indice_fin` = 12 (`entier`, `fixe`, `hypothese_de_jeu`, nature `jeu`) |
| `params/jeu/perimetre/demo.yaml` | Périmètre : états des leviers, formes pluriannuelles, décrets, crises, nœuds jouables, familles. Ce n'est pas un paramètre du registre (sous-dossier non lu par `tools/registres.py` ni `pipeline/build/params.py`) |
| `content/arbres/*.yaml` | Les 19 nœuds du J1 (design §8 et §9), sans chiffre : rang, prérequis, instrument, leviers requis, texte, critère de capacité, réserves |
| `content/demo/textes.yaml` | 31 clés : éléments fermés, bilan de la démo, écran de fin |

## 9. Besoins à relayer (par le manager)

| Agent | Besoin |
| --- | --- |
| `architecte`, `devops` | Schémas de `params/jeu/perimetre/demo.yaml`, `content/arbres/` et `content/demo/textes.yaml` ; contrôle en CI : un levier `ouvert` a toutes ses conditions remplies dans le dernier rapport et ses fiches `validee` ; une paire n'est jamais ouverte à moitié ; un nœud jouable a ses leviers requis ouverts (ou une réserve ouverte) et un indice au plus tôt < 12 |
| `data-engineer` | Constructeur `pipeline/build/` qui porte le périmètre et les textes dans `data/jeu/`. Régénérer `data/jeu/params.json` pour le nouveau paramètre (en cours avec `qa`, J1-Q2) |
| `qa` | Test qui recalcule `indice_pret_au_plus_tot` à partir de `content/arbres/` et de `params/jeu/` (§5.2) ; test « mêmes textes pour toutes les familles » sur l'écran de fin |
| `econometre` | Épisodes de la condition de chaque levier, dont la place de CARBONE-2018 pour le levier carbone ; propositions de changement d'état |
| `eco-fiscalite` | Périmètre du levier d'indexation (§2.2), hors barème de l'IR, PFU et pensions |
| `institutions-ue` | Bornes : minima de la directive 2003/96/CE pour le levier carbone (`rules/ue/`) |
| `politologue` | Recalcul de POL-003 après le classement du Mouvement démocrate ; conséquence pour l'écologiste (§6.2) |
| `ux-designer` | Ordre alphabétique des familles (§6.3) ; ligne sous chaque voie ; T6.2 si D2 manque (§3) ; écran de fin (§7) ; événement de télémétrie du lien |
| `neutralite` | Relecture de `content/demo/textes.yaml` ; noms de voie (§6.3) ; réserves de démo (§5.3) |
| `narrative-designer` | Ton des textes de l'écran de fin |
| `manager` | ROADMAP : remplacer L5 par L3 dans « 3 nœuds jouables par voie » (§5.3) ; inscrire l'objectif climatique et une éventuelle voie écologique ouverte à tous après le J2 (§6.1) |

## 10. Points à valider par le directeur de jeu

1. **L3 à la place de L5** dans les nœuds jouables (§5.3), avec la règle de la fenêtre de 12 mois (§5.2).
2. **Réserves de démo** de SD3 (trajectoire de l'emploi public) et de L3 (trajectoire de la CSG) (§5.3).
3. **C3 et C7 jouables** malgré un effet qui tombe à la fin de la démo, avec la ligne du bandeau (§5.1).
4. **Pas de voie écologiste** ; les familles n'ont pas de voie propre (§6.1).
5. **D2 sans repli** dans la démo ; première carte en décembre si D2 manque (§3).
6. **Déclencheur de D8** par une publication hors de la bande (§3).
7. **Écran de fin** : ordre des éléments et place de l'invitation Steam (§7.2).
