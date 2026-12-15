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
- ses deux sens sont réglables ;
- si plus de la moitié de son effet mécanique, mesuré par `econometre` sur la population du jeu, tombe sur le
  dernier décile de RFR par part, il est `ferme_biais` jusqu'à B10 (neutralité, revue de la phase A, D2,
  règle 4).

**Conséquences de la règle 4 de D2**, les mêmes pour tout levier, dans les deux sens :
- **Impôt sur la fortune** (`impot_fortune`) : son effet mécanique tombe presque entièrement au sommet. Il est
  `ferme_biais` et lié à R1 (`bareme_ir.lies_a_r1`). La paire retraites et patrimoine ne s'ouvre donc qu'avec
  B10. Cette conséquence est publiée dans les notes de version et le rapport de `neutralite`. Elle n'est jamais
  contournée, par exemple en n'ouvrant que les retraites.
- **CSG** (`csg`), réserve de démo de L3 : la part de son effet sur le dernier décile est mesurée avant toute
  ouverture. Un réglage séparé de la CSG sur les revenus du patrimoine, s'il existe, suit R1. Si la CSG tombe
  sous R1, sa trajectoire hérite de son état. L3 est alors fermé et l'écart est publié, sans autre réserve pour
  le compenser.
- **Levier carbone** (`accises_energie_carbone`) : sans place fixée pour CARBONE-2018, il ne s'ouvre qu'avec la
  mention « effet non comparé à un épisode passé » (`demo.levier.non_compare`), la même dans les deux sens. Ce
  n'est pas la règle 4, mais la même exigence de preuve que pour les autres leviers.

**Changement d'état** : `econometre` propose, rapport à l'appui, avec la mesure de la règle 4 de D2 ;
`neutralite` relit tout passage depuis `ferme_biais` et la mesure de la règle 4 jointe à tout passage à
`ouvert` ; le manager approuve. Au gel (15 février 2027), la liste des leviers `dans_demo` est figée ; seuls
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

| Critère | Voie sociale-démocrate | Voie libérale |
| --- | --- | --- |
| Nœuds jouables par rang (R / I / P) | 2 / 1 / 0 | 2 / 1 / 0 |
| Capital pour les trois nœuds | 28 | 28 |
| Prêt au plus tôt (racines ; intermédiaire) | 3 ; 9 | 3 ; 9 |
| Instruments qui demandent un texte ordinaire | 0 | 1 (L2), 0 si L2 est en réserve |
| Capacité en mise en œuvre (critère 6.2) | 0 | 2 (L2), 0 si L2 est en réserve |
| Nœuds qui peuvent passer en réserve | SD3 (réserve de démo) | L2 (réserve du design), L3 (réserve de démo) |
| Nœuds couverts par R1 | 0 | L3 (instrument prévu et réserve du design ; réserve de démo si la mesure de la règle 4 de D2 place la CSG sous R1) |
| Nœuds visibles et fermés | 3 | 3 |
| Leviers de base dont dépendent les nœuds jouables | TVA, allègements (SD1) ; minima sociaux (SD2) ; enveloppe de formation ou emploi public (SD3) | IS (L1) ; réglementation des services ou allègements (L2) ; régime des impatriés ou CSG (L3) |
| Nœuds jouables sans repli | SD1, SD2 | L1 |

Un nœud est jouable si son instrument et tous ses leviers requis sont ouverts. Les instruments de SD1
(`bascule_tva_cotisations`) et de SD2 (`bareme_prime_activite`) ont leur entrée dans `demo.yaml`, avec leurs
fiches, comme ceux de SD3, L2 et L3. Une forme pluriannuelle (L1, réserves) demande en plus la gestion des lois
en vigueur par date, livrée et testée. Un nœud en réserve porte le texte `demo.noeud.reserve` dans le bandeau
de déblocage, dans sa description dans l'arbre et dans la vue liste, de la même façon pour SD3 et pour L3
(neutralité, phase A, D4).

**Écarts publiés.**
- L2 demande un texte ordinaire et 2 points de capacité. C'est l'écart déjà publié au design §9.4, réduit à un
  nœud.
- La voie libérale dépend davantage des réserves : deux nœuds contre un, parce qu'elle a plus de fiches
  `nouvelle` (design §9.4) et que L3 est couvert par R1.
- **Chances d'ouverture des réserves de démo.** Elles ne sont pas les mêmes. La trajectoire de l'emploi public
  (SD3) dépend de trois fiches (`TRA-`, `FIN-`, `MAC-`). La trajectoire de la CSG (L3) dépend d'une seule fiche
  (`FIS-`), mais aussi de la mesure de la règle 4 de D2, qui peut la placer sous R1.
- **Nœuds sans repli.** SD1, SD2 et L1 n'ont aucune réserve : un levier de base fermé les ferme. SD1 demande
  deux leviers de base.

Ces écarts viennent de la maturité des fiches, pas d'un choix de doctrine. Ils sont publiés d'avance
(`demo.yaml`, `arbres.ecarts_publies_d_avance`), puis à chaque passage en réserve dans les notes de version,
jamais compensés.

## 6. Famille écologiste et familles sans voie propre

### 6.1 Les familles n'ont pas de voie

La condition du brief (« si chaque famille jouable a une voie partielle ») n'est pas remplie, et ne doit pas
l'être. Dans le jeu, une voie est un arbre de doctrines, ouvert à tous (design §7, règle 4 ; spec 10, « tous les
arbres de doctrines lui sont ouverts »). Une famille est le groupe parlementaire qui soutient le joueur : elle
n'agit que par ses sièges, donc par le coût de ralliement (design §6.1). Aucune des sept familles n'a de voie
propre, la sociale-démocrate et le centre libéral compris. La ressemblance des noms est un risque de lecture
(§6.3).

Je ne propose donc pas de « voie écologiste » de trois nœuds :
- la vision prévoit quatre voies (sociale-démocrate, socialiste, libérale, souverainiste et autoritaire) ; la
  ROADMAP y ajoute depuis une voie écologique ouverte à toutes les familles, au J3 (liste de spec 10 à mettre à
  jour par le manager) ;
- une voie réservée à une famille serait un contenu propre à une famille, contraire à la règle « mêmes règles
  pour toutes les familles » (ADR 0004, point 13 ; ADR 0006, point 8) ;
- une voie écologique ouverte à tous serait une nouvelle voie pour tous. Ses instruments (émissions, énergie,
  transports) demandent des fiches qui n'existent pas, et le levier carbone n'est qu'en effet mécanique : un tel
  arbre n'aurait ni outils riches ni risques réels. Elle est inscrite à la ROADMAP au J3, comme voie ouverte à
  toutes les familles, avec ses fiches et ses cas comparés (`eco-comparee`).

Pour qu'une démo de deux voies ne laisse pas croire que le jeu réduit le débat à deux options, une ligne
commune s'affiche sous les arbres, la même pour toutes les familles : `demo.arbres.autres_voies` (« Cette démo
contient deux voies partielles. La version complète en prévoit d'autres, ouvertes à toutes les familles. »).
Elle ne nomme aucune voie à venir, pour ne rien promettre à un camp.

### 6.2 Comment une famille sans voie propre joue

La règle est la même pour les sept familles, l'écologiste comprise :
- **Ressources** : même capital de départ (60), mêmes gains, mêmes coûts, même capacité.
- **Arbres** : l'arbre commun et les deux voies partielles, au même coût, avec les mêmes nœuds jouables (§5).
  Une famille peut piocher dans les deux voies.
- **Leviers** : la même liste, au même état (§2). Le levier carbone, s'il est ouvert, l'est pour toutes les
  familles et dans les deux sens.
- **Objectifs** : la liste commune (dette, pauvreté, inégalités, revenu médian, plein emploi), avec les mêmes
  seuils. Il n'y a pas d'objectif climatique dans la démo : le moteur n'a pas de variable d'émissions. Ce manque
  vaut pour toutes les familles. L'objectif climatique est inscrit à la ROADMAP au J3, avec la voie écologique ;
  il n'est pas compensé dans la démo.
- **Difficulté affichée** : celle de POL-003, calculée par le moteur pour chaque famille.

**Difficulté de la famille écologiste.** Les valeurs sont calculées par le moteur (POL-003), jamais écrites
dans un texte. Avec la répartition retenue (Mouvement démocrate reclassé par la règle 1 de POL-003, déjà dans le
registre), l'écologiste doit rallier au moins trois familles, comme la souverainiste ; avec la variante V3,
deux. L'écran le montre tel quel : on ne modifie pas l'Assemblée pour l'éviter (POL-003). Les robots rendent
leurs résultats par famille de départ, pour la répartition retenue et pour V3 (POL-003, S3).

### 6.3 Écran de lancement

- **Ordre** : alphabétique du nom de famille affiché (réserve U2) : Centre libéral, Droite, Droite nationale,
  Écologiste, Gauche radicale, Sociale-démocrate, Souverainiste. Aucune présélection, en grille, même gabarit.
  L'ordre est donné par des clés ASCII dans `params/jeu/perimetre/demo.yaml` (`familles.ordre_fr`), pour ne pas
  dépendre d'une collation locale. Il est à recalculer pour chaque langue d'affichage.
  `docs/ux/j1-parcours.md` §4.1 dit encore « dans l'ordre du fichier » : à corriger par `ux-designer`.
- **Phrase commune** (`demo.lancement.arbres`), la même sur l'écran, quelle que soit la famille : « Les arbres de
  doctrines ne dépendent pas de la famille choisie… ».
- **Noms de voie** (neutralité, N3). Les titres sont « Voie sociale-démocrate » et « Voie libérale » : même
  forme, sans qualificatif, pour se lire comme des doctrines et pas comme des familles. « À la danoise » passe
  dans le texte d'intention de la voie, comme cas comparé. La voie libérale reçoit une phrase de même forme
  quand `eco-comparee` aura documenté un cas ; d'ici là, aucune des deux n'en affiche.
- **Ligne sous chaque nom.** `demo.arbre.ouvert_a_toutes` se place sous le nom de chacun des trois arbres,
  arbre commun compris, dans le même bloc que le nom. Elle suit le nom d'une voie partout où il paraît : arbre,
  vue liste, bandeau de déblocage, bilan.
- **Cartes de famille.** Aucune carte de l'écran de lancement ne cite une voie. Test demandé à `qa` : les textes
  des sept cartes ne contiennent aucun `nom_affiche` d'arbre.
- **Mesure.** L'audit P11 (Q-B6) note si un testeur croit qu'une famille a sa voie. Au-delà d'un testeur sur
  cinq, `narrative-designer` propose des noms descriptifs du contenu des deux voies, de même forme, sans nom de
  famille. La même règle vaudra pour la voie « souverainiste et autoritaire » de la version complète.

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

### 10.1 Validation du directeur de jeu (tâche J1-DJ2, 2026-12-14)

- Auteur : `directeur-jeu` (version du prompt 1). Base : B2b (commit 1058780), POL-003 après le reclassement du
  Mouvement démocrate (commit 068def1), ADR 0006, `docs/ROADMAP.md` du 2026-12-14.
- Question posée : la démo donne-t-elle envie de rejouer ? Les règles du jeu ne changent pas : une décision
  validée ici ne touche aucun paramètre économique et ne crée aucune règle propre à une voie ou à une famille.

**Intention.** La démo vend une promesse : « je comprends ce que mes choix ont fait, et je veux voir ce qu'un
autre choix aurait fait ». Tout ce qui est payé pendant les 12 mois doit donc être visible : soit son effet,
soit, avant le paiement, la date à laquelle il arrivera. Un nœud payé sans effet visible est acceptable. Un
nœud payé sans que le joueur sache que son effet tombe après la fin est un piège.

| # | Décision | Verdict | Conditions (à la charge de) |
| --- | --- | --- | --- |
| 1 | L3 à la place de L5 ; fenêtre de 12 mois (§5.2, §5.3) | **OK** | (a) L3 est le miroir exact de SD3 : même rang, même place, même date. L5, prêt à l'indice 16, aurait laissé la voie libérale avec un nœud payable mais inutilisable. (b) L'indice au plus tôt est recalculé par un test, jamais à la main (`qa`, §9). (c) Le texte `demo.noeud.effet_apres_fin` découle d'une règle générale, et non d'une note par nœud. Le moteur compare la date du premier effet d'un nœud ou d'une mesure à `jeu.calendrier.demo_indice_fin`, de la même façon pour tous. Les nœuds prêts à l'indice 9 (C2, C5, C6, SD3, L3) entrent dans un texte voté à l'indice 11 au plus tôt. Aucun résultat publié ne les montre pendant la démo (`dev-interface`, `qa`) |
| 2 | Réserves de démo : SD3 → trajectoire de l'emploi public, L3 → trajectoire de la CSG (§5.3) | **OK** | (a) Les deux réserves sont du même type que celles du design (§9.3) : forme pluriannuelle d'un levier sûr, réglable dans les deux sens, sans fiche nouvelle. Elles suivent la même règle de repli pour les deux voies. (b) Lisibilité : quand un nœud passe en réserve, sa carte affiche l'instrument réellement ouvert **avant** le déblocage, en première ligne, avec `demo.noeud.reserve`. Le nom du nœud ne suffit plus à dire ce qu'on achète (« Formation tout au long de la vie » qui ouvre l'emploi public) (`ux-designer`). (c) Chaque passage en réserve est publié dans les notes de version (déjà prévu) ; relecture par `neutralite` |
| 3 | C3 et C7 jouables malgré un effet en fin de démo (§5.1) | **OK** | (a) Le texte `effet_apres_fin` apparaît sur la carte du nœud avant le paiement, pas seulement dans le bandeau qui suit (`ux-designer`). (b) L'écran 2 du bilan d'étape (« Ce que l'année a fait ») range à part les nœuds et les mesures dont l'effet tombe après la fin, avec leur date et la projection des conseillers. Le joueur voit alors ce qu'il a préparé, pas un achat perdu (`ux-designer`, sans règle nouvelle). (c) Écart à mesurer, sans le corriger : dans la démo, C4 rend sa capacité dans l'année et C3 non. Le choix C3-C4 y penche vers C4 pour toutes les voies de la même façon. C'est le choix lent du design, rendu visible par (a) |
| 4 | Pas de voie écologiste ; les familles n'ont pas de voie propre (§6.1) | **OK** | (a) Conforme à l'ADR 0006, point 8, et à la décision de l'humain rappelée par le brief : arbres ouverts à toutes les familles, mêmes règles. (b) Risque d'expérience, pas de neutralité : un joueur qui choisit la famille écologiste peut ne rien trouver de climatique dans la démo. Le levier carbone est fermé aujourd'hui, et le moteur n'a pas de variable d'émissions. La parade est d'ouvrir le levier carbone pour tous et dans les deux sens. Le manager l'inscrit comme priorité du gel, au même rang que le barème, sans bonus ni contenu propre (`manager`, `econometre`). (c) L'écran des objectifs dit, sans adjectif, ce que la démo ne mesure pas (les émissions). Texte à écrire par `narrative-designer`, relu par `neutralite`. (d) Noms des voies : la ligne `demo.arbre.ouvert_a_toutes` suffit pour la démo. Je garde des noms de doctrine, qui disent au joueur ce qu'il achète, sauf avis contraire de `neutralite` |
| 5 | D2 sans repli ; D1 première carte du tutoriel si D2 manque (§3) | **OK** | (a) Novembre reste un mois de budget, donc sans temps mort, même sans carte de décret. (b) D1 n'a pas d'option sous la règle légale. Si D1 devient la première carte, le tutoriel présente cette asymétrie du droit comme une leçon : le droit borne les options. Elle ne doit pas passer pour un défaut (`ux-designer`). (c) T6.2 déplacé au mois 7 allonge le dernier mois guidé, donc P7c est à surveiller (55 à 85 min). (d) D2 est la meilleure première carte (deux sens, coût visible) : sa fiche est à faire passer avant le gel (`manager`) |
| 6 | Déclencheur de D8 : publication hors de la bande (§3) | **OK, avec une précision de règle** | (a) Le déclencheur répond à une surprise, sans seuil nouveau ; c'est juste. Une hausse prévue (TVA, carbone) ne déclenche pas la carte, et l'aide passe alors par un texte. (b) **Précision** (vaut aussi pour D3) : la bande de référence est celle que le tableau de bord affichait pour cette publication juste avant qu'elle ne sorte. Le signal du moteur est le même que celui de l'indicateur signalé hors bande (événement `indicateur_hors_bande`). La carte cite cet écart, pour que le joueur voie pourquoi elle arrive (`game-designer-systemes`, `dev-moteur`). (c) À rapporter dans la campagne de fumée, sans seuil : la fréquence de D3 et de D8 par robot, avec et sans C2. Une bande resserrée par C2 ne doit pas multiplier les cartes (`testeur-de-jeu`) |
| 7 | Écran de fin : « Rejouer ce monde » et « Autre monde » en tête, bloc Steam discret en dernier (§7.2) | **OK** | (a) L'ordre sert P0b : rien ne passe avant les deux boutons. Steam n'apparaît qu'à la fin, sans fenêtre surgissante, et son lien ne transmet rien. (b) Les deux boutons suivent l'ordre de Q-C1 (« rejouer ce monde », puis « un autre monde »). (c) Les mentions restent visibles sans défilement, à la résolution de référence, sur une ligne courte en pied d'écran. Une capture de l'écran doit les porter, même si le bloc complet reste en dernier (`ux-designer`). (d) Dans la version de test, Q-C1 et Q-C2 sont posées entre la révélation et l'écran de fin, avant tout clic sur ses boutons (correction K3 des critères, §10.2) |

**Reclassement du Mouvement démocrate : effet sur la famille écologiste.**

- **Verdict : difficulté acceptable, sans parade propre.**
  - Elle découle d'une règle unique, appliquée sans exception (POL-003, règle 1).
  - Le moteur la calcule par la même fonction pour les sept familles.
  - L'écran de lancement l'affiche : sièges, voix manquantes, nombre minimal de groupes à rallier.
  - Elle reste dans l'éventail déjà accepté : la famille souverainiste part de 0 siège et doit aussi rallier
    3 groupes.
- **Le chiffre « 3 contre 2 » est un indicateur de taille, pas de difficulté réelle.**
  - Il ne compte que les sièges. Par proximité, la famille sociale-démocrate (67 sièges) a aussi besoin de trois
    familles pour une majorité vraisemblable.
  - La difficulté réelle est le coût de ralliement. L'écran de lancement doit donc afficher, dès la phase C,
    l'écart de coût de ralliement moyen par famille (design §6.1, déjà demandé).
  - Une famille minoritaire passera plus souvent par le 49.3. C'est le jeu d'un gouvernement minoritaire, une
    expérience à part entière, pas un défaut.
- **Un accord de non-censure ne change pas le compte.**
  - Pour éviter une censure (289 voix pour), il faut que des groupes totalisant 289 sièges moins ceux du joueur
    ne la votent pas. C'est le même nombre de voix que pour une majorité. Le minimum de groupes ne change donc
    pas, tant que le bloc `divers` compte.
  - Un tel accord changerait seulement le prix : s'abstenir coûte moins que soutenir.
  - Il n'est pas demandé pour la démo. Si on l'envisage, c'est un mécanisme pour toutes les familles, dans J1-C3
    (Parlement simplifié), justifié par les institutions (`institutions-fr`, `politologue`,
    `game-designer-systemes`), jamais dimensionné pour compenser une famille.
- **Parade d'information (recommandée, la même pour toutes les familles).** Quand la règle de vote du bloc
  `divers` sera écrite (POL-003, S2), l'écran de lancement affiche deux nombres calculés par le moteur :
  - les groupes à rallier pour une majorité ;
  - les groupes dont il faut éviter le vote d'une censure.

  Les deux peuvent différer si `divers` s'abstient. C'est une information, pas une règle.

**Critères de plaisir vérifiés sur ce périmètre.**
- P0b : ordre de l'écran de fin (décision 7).
- P5 : aucun coût caché, grâce au texte `effet_apres_fin` affiché avant le paiement (décisions 1 et 3) et à la
  réserve affichée avant le déblocage (décision 2).
- P8 : D3 et D8 nourrissent les mois 8 à 12 sans seuil nouveau (décision 6).
- P10a : 11 à 13 nœuds jouables (C5 et C6 sous condition), donc 2 nœuds par testeur restent atteignables.
- P11 : aucune voie et aucun texte propres à une famille.

**Verdict sur B2b : PLAN VALIDÉ**, sous les conditions du tableau. Aucune ne change une règle de l'annexe, sauf
la précision de la bande de référence de D3 et D8 (décision 6). Ces conditions vont à `ux-designer`, `qa`,
`dev-interface`, `neutralite` et `manager`. Le statut de `params/jeu/perimetre/demo.yaml` et de cette annexe
(`proposition`) passe à `validee` par le manager, après la relecture des textes par `neutralite`.

### 10.2 Critères de plaisir v3 (`playtest/criteres.yaml`, commit 1484e50) : à corriger

La v3 date d'avant l'ADR 0006. Ses critères prioritaires (P0a, P0b, P0c) et la règle des seuils (q = 0,2) sont
justes, et je ne demande aucun changement de seuil. Elle ne suit pas encore la démo et l'Assemblée de POL-003.
Corrections à porter dans une v4 par `game-designer-equilibrage`, avant toute session de pilote et toute campagne
de calibrage. Aucun résultat n'existe encore, donc la règle de publication le permet.

| # | Correction | Raison |
| --- | --- | --- |
| K1 | **Conséquences et jalons.** `bloquant_fin_j1` est devenu ambigu : le J1 est maintenant la démo, et la clôture passe au J1b. Les critères R1 à R7 (200 graines, 36 mois) vont au J1b, avec la campagne (ADR 0006, conséquences). R4a reste couvert pour la démo par « invariants verts ». Il faut aussi trancher par écrit, à la ROADMAP, le cas de P1 à P4 : la ROADMAP ne cite que P0a et P0b comme critères de passage des testeurs, alors que la v3 rend P1 à P4 bloquants. **Ma recommandation** : P3 (autonomie) et P4 (lisibilité) restent bloquants pour la démo. Une démo publique n'a pas d'observateur, donc l'autonomie conditionne P0a, et la lisibilité est la promesse du jeu. P1 (chaque testeur à 7 ou plus) et P2 (avant la révélation) passent en `correction` : P0b mesure l'envie de rejouer après la révélation, et un minimum par testeur sur 5 testeurs est trop bruité pour bloquer seul. Le schéma doit distinguer les deux jalons (`architecte`, `devops`) | Contrat de passage du J1 sans contradiction avec la ROADMAP |
| K2 | **Famille des robots.** Aucune règle ne fixe la famille jouée par le robot statu quo ni par les robots de voie (« même règle que les robots de voie » renvoie à une règle absente). Or, depuis POL-003, le ralliement et le 49.3 dépendent de la famille, donc les seuils des objectifs aussi. Règle à écrire avant la campagne de calibrage : les sept familles tournent sur les graines, selon une liste fixée et versionnée. La rotation est la même pour tous les robots, pour garder l'appariement. Chaque objectif a **un seul seuil**, calculé sur l'ensemble des familles, et les résultats sont rapportés par famille. Le statu quo du bilan d'étape (« France tendancielle ») joue la famille du joueur sur la même graine | Sans cette règle, les seuils dépendent d'un choix de famille non écrit (risque N5) |
| K3 | **Ordre du protocole.** Q-C1 et Q-C2 sont posées entre la révélation et l'écran de fin (§7), avant tout clic. L'événement `rejouer` de l'écran de fin ne compte que pour P0c. Seconde séance : la partie est close après la révélation, donc on remplace « il reprend sa sauvegarde » par « il rejoue ce monde (code de partie) ou commence une autre partie ». Pour l'événement `rejouer`, on remplace « nouvelle partie » par « autre monde », comme à l'écran de fin et dans Q-C1 | Le bloc Steam et les boutons ne doivent pas influencer P0b ; vocabulaire unique |
| K4 | **Famille des testeurs.** Choix libre, sans présélection, comme pour le public. La famille est lue dans le journal et écrite dans le rapport des testeurs (données de test locales, avec consentement ; l'ADR 0006, point 11, vise la télémétrie publique : `conformite` et `neutralite` le confirment). Aucun critère par famille, car l'effectif est trop petit | Lire un échec de P0a ou de P11 en connaissant la famille jouée |
| K5 | **Calibrage du statu quo, chemin critique de la démo.** L'écran des objectifs affiche les seuils et « environ 1 monde sur 5 ». La campagne de calibrage (200 graines, 36 mois) reste donc dans le J1, même si les campagnes d'évaluation passent au J1b. La démo publique n'affiche que des seuils calculés dans les conditions de validité. Un seuil provisoire, calculé avant la levée de P1, n'est jamais montré au public | Aucun chiffre provisoire présenté comme une règle |
| K6 | **Signal de fumée, sans seuil.** Fréquence des cartes D3 et D8 par robot, avec et sans C2 (§10.1, décision 6) | C2 ne doit pas multiplier les cartes |

**Verdict sur les critères v3 : À CORRIGER** (K1 à K6). Le champ `validation.directeur_jeu` passe à
`a_corriger`. Je validerai la v4 si K1 à K5 y sont repris. K6 peut rester dans le plan de la campagne de fumée.

---

## 11. Périmètre « drame » de la démo (tâche J1-DJ3)

- Auteur : `directeur-jeu` (version du prompt 2, références du genre), 2026-12-14.
- Statut : décisions de l'humain, mises en forme et bornées ici. Structure à écrire par `designer-evenements`
  (`content/evenements/`), textes par `narrative-designer`, relecture par `neutralite` et `conformite`.
- **Décisions de l'humain** :
  - une dizaine d'événements à choix passent du J2 à la démo ;
  - une grève ;
  - un scandale ou une démission possible pour la ministre des Comptes publics, Aurélie Vantrenne (ADR 0006,
    point 18) ;
  - des étiquettes de prudence regroupées : une mention discrète par écran, le détail dans « Pourquoi ce
    chiffre ? ».
- Le gel du 15 février 2027 ne bouge pas.

### 11.1 Intention et règles communes

**Intention.** La démo raconte aujourd'hui une année de budget. Elle doit raconter **une histoire différente
à chaque partie** (Paradox) :
- des imprévus déclenchés par l'état du pays ;
- une ministre qui a un caractère ;
- des promesses qui engagent (Suzerain).

Chaque histoire reste explicable par la cascade des causes (Democracy 4). Le test : après sa partie, le joueur
raconte « ma ministre a sauté en avril » ou « la grève de janvier m'a fait reculer », pas seulement « j'ai
monté la CSG ».

**Règles communes**, pour tous les événements :

1. **Aucun effet hors du moteur.** Un choix agit de l'une de ces façons :
   - par une commande qui existe déjà : étude, brouillon de l'atelier, texte de loi, retrait d'une mesure,
     option de décret ;
   - par une ressource de jeu (`params/jeu/`) ;
   - par un mécanisme couvert par une fiche validée.

   Un choix sans effet calculable reste un choix de récit, présenté comme tel. Il n'apporte ni bonus ni malus
   écrit.
2. **Déclencheur public.** Le déclencheur ne lit que la vue publique : calendrier, publications, bandes des
   conseillers, rejet prévu, état des textes et des ressources. Un tirage éventuel vient du flux
   `evenements` du moteur (tirages indexés, A4a). Chaque événement a un délai minimal entre deux occurrences.
3. **Symétrie.** Chaque événement a :
   - soit un miroir (même probabilité, même ampleur, même coût dans la situation inverse) ;
   - soit une règle de déclenchement qui ne dépend ni du sens d'une mesure, ni de la voie, ni de la famille.
4. **Rythme.** Au plus **un événement à choix par mois**, en plus des décrets. Si deux déclencheurs tombent le
   même mois :
   - l'ordre de priorité du §11.3 s'applique ;
   - l'autre événement attend le mois suivant si sa condition tient encore, sinon il tombe.

   Visée : 4 à 6 événements par partie sur les 10 possibles, pour que deux parties diffèrent. Chaque événement
   fait une pause (motif `evenement`) et se lit en moins d'une minute, ce que P7a doit tenir.
5. **Coût visible.** Le bandeau de coût s'affiche pour chaque choix, comme pour toute action (P5). Aucun choix
   n'est présélectionné.
6. **Personnages.** Le seul personnage nommé est la ministre (ADR 0006, point 18). Les groupes, les syndicats et
   les institutions (Cour des comptes, Haut Conseil des finances publiques, agences) sont nommés par leur
   fonction, jamais par une personne réelle.

### 11.2 Le socle : le système d'événements

Ce socle n'est pas un événement, mais tout en dépend. **Coût : M à L, une fois.**

Ce que le moteur expose (besoins de `dev-moteur`, schéma par `architecte`, ADR 0008 : YAML sans texte) :
- l'état des événements : actif, en attente, délais minimaux, engagements en cours avec leur échéance ;
- l'évaluation des déclencheurs sur la vue publique, à chaque avance de mois ;
- le flux de tirages `evenements` ;
- la commande « choisir l'option *k* de l'événement *e* », journalisée et rejouable ;
- le motif de pause `evenement` ;
- la lecture des conséquences d'un choix dans le bandeau, par le même calcul que l'atelier.

**Coupe-circuit** : si le socle n'est pas fusionné le **18 janvier 2027** (4 semaines avant le gel, comme la
règle de la ministre, ADR 0006, point 9), le drame se réduit à E3 (démission d'avril, §17.6 du design, déjà
prévue) et à E4 sous sa forme de crise K3, si POL-004 est prête.

### 11.3 Les dix événements

Ordre de priorité de production. Le même ordre tranche les conflits d'un même mois.

| # | Événement | Mois de la démo | Coût | Priorité |
| --- | --- | --- | --- | --- |
| E4 | Mobilisation contre la mesure (titre fixé au §13.1) | 8 à 12 en général, dès le mois 4 si un texte est adopté en juillet | M | 1 |
| E2 | Mise en cause de la ministre | 3 à 11 | S à M | 1 |
| E3 | Démission de la ministre (suite d'E2, ou §17.6 en avril) | 11, ou un mois après E2 | S (règle déjà au §17.6) | 1 |
| E1 | Rapport de la Cour des comptes sur les finances publiques | 2 | S | 1 |
| E6 | Un groupe rallié demande une concession | 5 ou 6, pendant l'examen du budget ; ou pendant tout texte | M | 2 |
| E7 | Recettes plus fortes ou plus faibles que prévu | 2, 5, 8, 11 (mois de résultats) | S à M | 2 |
| E5 | Avis du Haut Conseil des finances publiques sur l'hypothèse | 5, après le dépôt | S | 2 |
| E8 | Une agence de notation change sa perspective | 2, 5, 8, 11 | S | 3 |
| E9 | Engagement public avant un décret salarial | 6, avant D1 seulement (§13.1) | L | 3 |
| E10 | Fermeture d'un site industriel | 8 à 12 | M | 3 (2 si E4 est absente, §13.2) |

**Ce qu'on coupe si le temps manque**, dans cet ordre :
1. E10 ;
2. E9 ;
3. E8 ;
4. E5.

**Plancher** : le socle, plus E1, E2, E3, E4, E6 et E7, soit six événements. Sous ce plancher, la décision de
couper revient à l'humain.

**Ce qui tient avant le gel.** Les priorités 1 et 2 réutilisent des commandes et des publications qui existent
ou sont déjà prévues au J1 : atelier, études, retrait, décrets, publications, ralliement de J1-C3, règle de la
ministre du §17.6. Seuls E4 (sous sa forme simplifiée) et E9 demandent une règle nouvelle.
- Estimation : environ 15 à 20 jours-agent pour les priorités 1 et 2, socle compris, répartis entre
  `designer-evenements`, `narrative-designer`, `dev-moteur`, `dev-interface` et `qa`.
- Condition : le socle commence la première semaine de janvier.

#### E1 — Rapport de la Cour des comptes (mois 2, juillet 2027)

- **Intention.** Premier imprévu de la partie, dans le tutoriel. Il apprend les études et le brouillon
  d'octobre. Un constat extérieur sur les finances publiques ouvre l'année.
- **Déclencheur.** Calendrier (mois 2). Le contenu se remplit à partir de la vue publique : déficit prévu par les
  conseillers, comparé à la trajectoire de la base de référence, avec sa bande.
- **Choix.**
  1. Commander une étude sur une question de finances publiques (commande d'étude, sans capital, une place
     d'étude).
  2. Ouvrir le brouillon d'octobre maintenant (atelier, sans coût).
  3. Prendre acte (aucun effet).
- **Le moteur expose** :
  - le déficit prévu et sa bande ;
  - l'écart à la trajectoire de référence ;
  - les commandes d'étude et de brouillon.
- **Miroir.** Le constat se lit dans les deux sens (au-dessus ou au-dessous de la trajectoire), avec le même
  texte à trous.
- **Emprunt au genre.** Democracy 4 : un rapport rattaché à un chiffre lisible. Paradox : un événement de calendrier
  qui annonce la saison du budget.

#### E2 — Mise en cause de la ministre (mois 3 à 11)

- **Intention.** Donner un visage et une fragilité au gouvernement. Le joueur choisit entre loyauté et sécurité.
- **Déclencheur.**
  - Tirage mensuel du flux `evenements`, avec une probabilité commune (`params/jeu/`, `hypothese_de_jeu`).
  - La probabilité ne dépend ni de la famille, ni de la voie, ni du trait de la ministre, ni de sa politique.
  - Au plus une fois par partie, et jamais le mois d'un vote budgétaire.
- **Sujet.** Il est tiré dans la liste fermée du design (§17.1) : conflit d'intérêts, usage de fonds publics,
  déclaration de patrimoine incomplète, cumul de fonctions. La mise en cause porte sur la **conduite** seulement,
  jamais sur une opinion ou sur la politique menée.
- **Choix.**
  1. **La soutenir** : coût en capital politique (`params/jeu/`). Le risque reste ouvert : une suite E2b
     (« Nouvelle mise en cause », §13.1) peut tomber dans les 3 mois, avec la même probabilité commune. Elle propose
     les mêmes choix, à un coût plus élevé.
  2. **La remplacer** : remaniement. Il coûte du capital (coût commun du remaniement, §17.1). La successeure ou
     le successeur arrive avec l'autre trait (prudent ou volontariste, §17.6) et en prend la recommandation.
  3. **Demander une enquête interne** : la décision est reportée d'un mois, sans coût. Le mois suivant, l'issue
     est tirée par le même flux : sans suite, ou retour aux choix 1 et 2.
- **Le moteur expose** :
  - l'état de la ministre (en poste, trait, mise en cause ouverte) ;
  - le coût de chaque choix ;
  - le tirage de l'issue.

  Un effet sur la popularité demande la fiche `POL-` de choc d'opinion non économique (§17.1). Sans elle,
  validée au gel, l'effet porte **seulement sur le capital**. Ce sera écrit en « simplification de jeu »,
  dans « Pourquoi ce chiffre ? ».
- **Miroir.** Il n'y a pas d'événement inverse. La symétrie tient par l'indépendance : même probabilité et mêmes
  choix pour toutes les familles et toutes les politiques. `conformite` contrôle le nom (aucun homonyme public).
- **Emprunt au genre.** Crusader Kings : l'événement de personnage, avec l'enquête qui laisse planer le risque.
  Suzerain : défendre quelqu'un engage pour la suite (E2b).

#### E3 — Démission de la ministre (mois 11, ou suite d'E2)

- **Intention.** Payer en avril un choix fait en octobre, ou la suite d'une affaire. C'est la scène que le
  joueur racontera.
- **Déclencheur.**
  - Règle du §17.6 : le joueur a écarté la recommandation de la ministre, et son hypothèse n'est pas tenue à la
    publication d'avril.
  - Ou E2b : une nouvelle mise en cause, si le joueur a choisi de la soutenir. La démission tombe alors un mois
    après.
- **Choix.** Une démission ne se refuse pas. Le joueur choisit le profil du successeur parmi deux noms de la
  réserve commune, avec le trait que fixe la règle. Si aucun choix ne change rien, l'écran ne présente qu'un
  bouton « Nommer ». Il n'y a pas de faux choix.
- **Le moteur expose** :
  - la règle du §17.6 ;
  - le calcul « l'hypothèse recommandée aurait-elle échoué ? » ;
  - l'arrivée du successeur.

  Aucun coût de ressource supplémentaire pour la démission du §17.6 (pas de double peine). Après E2b, le coût
  est celui du remaniement.
- **Miroir.** Même règle pour toutes les hypothèses et toutes les familles (§17.6, gain moyen nul).
- **Emprunt au genre.** Suzerain : le personnage se souvient de ce qu'il avait recommandé. Paradox : une chaîne
  sur plusieurs mois (octobre → avril).

#### E4 — Mobilisation contre la mesure (mois 8 à 12 en général)

- **Intention.** La réforme a un prix dans la rue, pas seulement au Parlement. Le joueur choisit entre tenir,
  amender et reculer.
- **Deux formes, selon l'état de POL-004 au gel :**
  - **K3 simplifiée**, si les sept assiettes et le calibrage A, B, C de POL-004 sont prêts. Le seuil est unique et
    commun à toutes les bases. La forme de la mobilisation dépend de la base (grève, ou blocages et
    manifestations), jamais de la mesure. Le reste suit la fiche.
  - **Mobilisation scénarisée** (JEU-002), sinon. Elle demande une fiche `JEU-` courte, relue par `neutralite`, qui remplace la
    mention « K3 absent ».
    - **Déclencheur** : l'entrée en vigueur d'une mesure dont la composante de rejet prévu dépasse un seuil
      commun (`params/jeu/`, `hypothese_de_jeu`, fixé par `game-designer-equilibrage` avant toute partie). Ce
      seuil est le même pour toutes les mesures et les deux sens. C'est le chiffre que le joueur a vu dans le
      bandeau au dépôt.
    - **Qui se mobilise** : les segments qui portent la plus grande part du rejet, lus dans la décomposition
      publique du rejet prévu.
    - **Forme** : des appels à manifester, qui citent les segments qui perdent le plus, la même pour tous les
      segments, puisque les bases ne sont pas construites. Le mot « grève » est réservé à la forme K3 dont la base
      est les salariés ou la fonction publique (revue J1-N8, EV2 ; §12.4 ; §13.1).
    - Le bandeau du dépôt l'annonce déjà : « Au-delà de ⟨seuil⟩ points, une mobilisation suivra l'entrée en
      vigueur ; tenir coûtera alors ⟨n⟩ » (EV1, condition 5).
    - Elle n'entre dans aucune partie publique tant que la réserve P1-d de POL-001 n'est pas levée (EV1,
      condition 1). Sans K3 ni levée de P1-d au gel : §13.2.
- **Choix**, les mêmes dans les deux formes.
  1. **Tenir** : coût en capital politique, par une fonction commune du rejet prévu (`params/jeu/`).
  2. **Amender** : l'atelier s'ouvre avec la mesure préremplie ; un texte court s'applique, aux coûts
     ordinaires.
  3. **Suspendre** : retrait de la mesure. Un retrait coûte comme une adoption (design §6.1) : le moteur calcule le
     rejet de ceux qui perdent au retrait.
- **Le moteur expose** :
  - la décomposition du rejet prévu par segment ;
  - le seuil commun et l'état de la mesure ;
  - les commandes « amender » et « retirer ».
- **Limite.** Dans la forme scénarisée, la grève n'a **aucun effet sur la production**, car aucune fiche ne le
  porte. C'est une « simplification de jeu », écrite dans « Pourquoi ce chiffre ? ». Avec K3, l'effet suit
  POL-004.
- **Miroir.** Le déclencheur ne lit que l'ampleur du rejet, quel que soit le sens de la mesure. Une baisse de
  dépense qui fait des perdants mobilise comme une hausse d'impôt qui en fait autant.
- **Emprunt au genre.** Democracy 4 : les groupes réagissent de façon prévisible une fois compris, et le seuil se
  lit au dépôt. Suzerain : céder ou tenir engage les mois suivants.

#### E5 — Avis du Haut Conseil des finances publiques (mois 5, après le dépôt)

- **Condition.** La règle de l'hypothèse (§17.6) est livrée. Sinon, E5 sort de la démo.
- **Intention.** Donner un second regard public sur le pari d'octobre, avant qu'il ne soit jugé.
- **Déclencheur.** Dépôt du texte budgétaire, avec une hypothèse choisie. L'avis situe l'hypothèse par rapport à
  la médiane des conseillers, sans adjectif : « au-dessus », « au niveau » ou « au-dessous ».
- **Choix.**
  1. Maintenir.
  2. Revenir à l'hypothèse centrale. L'enjeu est recalculé par la règle du §17.6, le gain moyen reste nul, et ce
     choix n'apporte aucune information nouvelle.
  3. Commander une étude sur la croissance (place d'étude).
- **Le moteur expose** : la position de l'hypothèse dans la distribution des conseillers (déjà au bandeau), et le
  recalcul de l'enjeu.
- **Miroir.** Même avis dans les deux sens.
- **Emprunt au genre.** Suzerain : l'engagement public, mis à l'épreuve avant son échéance.

#### E6 — Un groupe rallié demande une concession (mois 5 ou 6, et tout texte)

- **Condition.** Le ralliement et les positions des groupes (J1-C3) sont livrés.
- **Intention.** Négocier, pas seulement payer. C'est le cœur d'une Assemblée sans majorité.
- **Déclencheur.** Un texte en examen pour lequel le joueur a rallié un groupe. La concession demandée est le
  déplacement d'un levier du texte vers la position du groupe (POL-003, phase C). L'ampleur est fixée par la
  même règle pour tous les groupes.
- **Choix.**
  1. **Accepter** : le texte est modifié par la commande d'amendement, et le rejet prévu est recalculé.
  2. **Refuser** : le soutien du groupe est recalculé, et le décompte des voix prévu change.
  3. **Contre-proposer la moitié** : coût en capital (`params/jeu/`) ; le groupe accepte ou non, par un tirage du
     flux dont la probabilité dépend de la distance.
- **Le moteur expose** :
  - positions et distances ;
  - la commande d'amendement ;
  - le décompte des voix prévu avec sa bande.
- **Miroir.** N'importe quel groupe, dans le sens de sa position. Une même distance donne la même demande.
- **Emprunt au genre.** Suzerain : la négociation et la promesse. Democracy 4 : le groupe dit ce qu'il veut, et
  pourquoi.

#### E7 — Recettes plus fortes ou plus faibles que prévu (mois de résultats)

- **Intention.** La bonne surprise est aussi un choix. C'est le pendant, côté recettes, de D3 (dépense) et de D8
  (prix).
- **Déclencheur.** Recettes publiées hors de la bande affichée juste avant la publication, dans un sens ou dans
  l'autre (même règle que D3 et D8, §10.1, décision 6).
- **Choix.**
  1. Laisser jouer : aucun effet.
  2. Préparer un texte rectificatif : atelier, coûts ordinaires.
  3. Affecter l'écart, si la règle de C7 est prête : règle d'affectation.
- **Le moteur expose** : les recettes publiées et leur bande, et la décomposition de l'écart par impôt dans la
  cascade.
- **Miroir.** Plus-values et moins-values, même seuil, mêmes choix.
- **Emprunt au genre.** Democracy 4 : un chiffre qui bouge et sa cause en un clic. Paradox : un événement de
  conjoncture.

#### E8 — Une agence change sa perspective (mois de résultats)

- **Intention.** Avertir avant K1, ou récompenser une trajectoire par un signal public, sans effet propre.
- **Déclencheur.** Taux de l'OAT publié hors de sa bande, dans un sens ou dans l'autre.
- **Choix.**
  1. Présenter une trajectoire : brouillon d'un texte de programmation, ou C7 s'il est prêt.
  2. Commander une étude sur la dette.
  3. Ne rien dire.
- **Le moteur expose** :
  - le taux publié et sa bande ;
  - le risque de tension prévu par les conseillers (fiche `FIN-` de K1).

  L'agence elle-même **n'a aucun effet** : aucune fiche ne modélise la notation. C'est écrit dans « Pourquoi
  ce chiffre ? ».
- **Miroir.** Perspective abaissée ou relevée, même seuil.
- **Emprunt au genre.** Hearts of Iron : l'alerte qui précède la crise et laisse le temps de se préparer.

#### E9 — Engagement public avant un décret salarial (mois 5 et 6)

- **Condition.** Une règle d'engagement est écrite et validée avant le 18 janvier. Sinon, E9 sort.
- **Intention.** Une promesse qu'on paie plus tard.
- **Déclencheur.** Calendrier : un mois avant D1 (avant D2 seulement quand `politologue` aura sourcé la référence et
  les deux parties, revue J1-N8, EV6 ; §13.1). Les deux parties d'une négociation
  présentent leur demande dans le même événement, l'une à la hausse, l'autre au maintien.
- **Choix.**
  1. S'engager sur l'option de l'une.
  2. S'engager sur l'option de l'autre.
  3. Ne pas s'engager.
- **Engagement.** Un engagement est un état du moteur, avec son échéance. Ne pas le tenir au décret coûte du
  capital, selon une règle commune à tous les engagements (`params/jeu/`). Le tenir ne rapporte rien de plus que
  l'option elle-même : sans contrepartie, s'engager n'est jamais dominant. La contrepartie reste à définir avec
  `game-designer-systemes`. Sans elle, E9 n'est qu'un choix de récit.
- **Miroir.** Les deux demandes sont dans le même événement.
- **Emprunt au genre.** Suzerain : la promesse dont on se souvient.

#### E10 — Fermeture d'un site industriel (mois 8 à 12)

- **Condition.** La carte « ce qui a bougé » montre l'emploi par département.
- **Intention.** Ramener la carte au centre, avec un visage local.
- **Déclencheur.** Emploi publié en baisse hors de la bande dans un département.
- **Choix.** Ils sont nationaux, puisque le J1 n'a pas de production régionale :
  1. Médiation : capital seul, effet de récit.
  2. Préparer une mesure nationale, sous la variante b du §13.1 : deux options au même rang, un levier de dépense
     (investissement public) et un levier de prélèvement sur la production (allègements de cotisations
     patronales), ordre selon la parité de la graine, sans valeur préréglée ; si l'un des deux est fermé au gel,
     une seule option « Préparer une mesure nationale », sans levier présélectionné (variante a).
  3. Ne rien faire.
- **Miroir.** Ouverture d'un site, sur une hausse hors de la bande.
- **Emprunt au genre.** Victoria : l'événement local qui donne chair à une statistique.
- **Coupé en premier**, parce que ses choix n'ont pas d'effet local, **sauf si E4 est absente** de la démo : il
  sort alors de la liste de coupe (§13.2).

### 11.4 Étiquettes de prudence (règle pour `ux-designer`)

Les étiquettes « effet mécanique », « calibré, non validé », « simplification de jeu » et « biais connu » ne
s'empilent plus sur les chiffres. La règle :

1. **Une seule mention par écran.**
   - Elle est discrète : une ligne de texte, pas d'icône seule, contraste AA, toujours visible, jamais au
     survol.
   - Elle a toujours la même place, par exemple en pied de la zone des chiffres.
   - Elle ne paraît que si l'écran montre au moins un chiffre qui porte une réserve.
   - Elle nomme la réserve dominante de l'écran, puis renvoie au détail. Gabarit :
     « ⟨Effets mécaniques seulement⟩ : précautions de lecture dans « Pourquoi ce chiffre ? » ».
   - Elle s'ouvre au clic ou au clavier sur la liste des chiffres de l'écran, avec la réserve de chacun.
2. **Le détail est au premier niveau de « Pourquoi ce chiffre ? »**, en tête, avant la cascade :
   - le statut du chiffre ;
   - la phrase de la réserve ;
   - le lien vers la fiche.

   Il est donc toujours à un clic du chiffre, ce qui tient P4b (au plus 3 clics du tableau de bord).
3. **Ce que la règle ne déplace pas :**
   - **un biais affiché au titre de R1** (design §11.4). C'est une condition d'exposition de la neutralité, pas
     une étiquette. Sa forme courte reste **là où le chiffre se lit**, et son détail va dans « Pourquoi ce
     chiffre ? » ;
   - l'état d'un levier ou d'un nœud fermé (`demo.levier.*`, `demo.noeud.*`), qui explique une commande
     désactivée ;
   - les phrases « Simplification de jeu » qu'`institutions-fr` a placées sur une procédure (49.3, loi
     spéciale), qui décrivent une règle et pas un chiffre ;
   - les mentions de l'écran de fin et de la page Méthode.
4. **Neutralité.**
   - La mention et ses phrases sont les mêmes quels que soient le levier, le sens, la voie et la famille.
   - Une réserve ne disparaît jamais d'un chiffre parce qu'elle gênerait sa lecture.
   - `neutralite` valide la forme. Elle peut demander de remonter une réserve au niveau du chiffre, jamais
     d'en retirer une.
5. **Contrôle** (`qa`) :
   - au plus une mention par écran ;
   - tout chiffre qui porte une réserve l'a au premier niveau de « Pourquoi ce chiffre ? » ;
   - les biais au titre de R1 restent affichés au chiffre.

### 11.5 Ce que ce périmètre emprunte au genre, et ce qui lui manque encore

| Référence | Emprunté | Manque encore (après la démo) |
| --- | --- | --- |
| Paradox | Événements déclenchés par l'état du pays (E1, E4, E7, E8, E10) ; chaînes sur plusieurs mois (E2 → E2b → E3 ; octobre → avril) ; histoire différente d'une partie à l'autre, avec 4 à 6 événements sur 10 | Modificateurs temporaires affichés avec leur durée (un engagement d'E9 en serait le premier) ; plusieurs personnages avec traits et loyauté (J3) |
| Democracy 4 | Chaque déclencheur est un chiffre public, et sa cause est à un clic ; groupes aux réactions prévisibles (seuil de mobilisation lu au dépôt) | Graphe des causes visible d'un coup d'œil, au-delà de la cascade d'un chiffre |
| Suzerain | Défendre ou lâcher la ministre ; le pari d'octobre jugé en avril ; la concession au groupe rallié (E6) | Des personnages qui se souviennent d'une promesse au-delà d'un événement : c'est la règle d'engagement d'E9, à écrire |

### 11.6 Effet sur les critères de plaisir

- **P0b et S2.** La question Q-C2 (« Qu'est-ce qui vous donnerait envie d'y revenir ? ») dira si les événements
  comptent. `panel-joueurs` le lit avant les testeurs : pour chaque profil, quel événement il raconte après sa
  partie.
- **P7a et P8.** Un événement au plus par mois, lisible en moins d'une minute. Les mois 8 à 12 gagnent E4, E7 et
  E8, ce qui réduit le risque de temps mort.
- **P5.** Chaque choix a son bandeau, et E4 est annoncé au dépôt.
- **P11.** Aucun déclencheur ne lit le sens d'une mesure ni la famille. `neutralite` relit chaque événement avant
  qu'il soit `valide`.
- À ajouter à la v4 des critères : les événements reçus par partie, par robot et par famille, rapportés sans seuil
  dans la campagne de fumée.

### 11.7 Besoins à relayer (par le manager)

| Agent | Besoin |
| --- | --- |
| `designer-evenements` | Structure des 10 événements dans `content/evenements/`, dans l'ordre de priorité : déclencheurs, délais, choix, suites, fiche de symétrie |
| `narrative-designer` | Textes, dont la ministre (E2, E3), avec les mots descriptifs du §11.1 |
| `dev-moteur`, `architecte` | Socle du §11.2 avant le 18 janvier 2027 ; commandes amender et retirer ; flux `evenements` |
| `game-designer-systemes`, `game-designer-equilibrage` | Fiche `JEU-` de la grève scénarisée ; seuil commun ; coûts de soutien, de remaniement et de contre-proposition (`params/jeu/`) ; règle d'engagement d'E9 |
| `politologue` | Fiche `POL-` du choc d'opinion non économique (E2), si elle tient avant le gel ; positions des groupes pour E6 (J1-C3) |
| `ux-designer` | Règle du §11.4 ; motif de pause `evenement` ; place des événements dans le tutoriel (E1 au mois 2) |
| `neutralite`, `conformite` | Relecture de chaque événement ; contrôle du nom de la ministre et des successeurs ; forme des étiquettes (§11.4) |
| `panel-joueurs` | Chaque démo interne lue sous les 4 profils, avec la question « quel événement racontez-vous ? » |
| `manager` | ROADMAP : 10 événements, la grève et la ministre passent du J2 au J1 ; coupe-circuit du 18 janvier ; ordre de coupe du §11.3 |

**Verdict sur ce périmètre : PLAN VALIDÉ**, sous trois conditions :
- le socle est fusionné avant le 18 janvier 2027 ;
- l'ordre de coupe est respecté ;
- aucun événement n'entre sans la relecture de `neutralite`.

## 12. Diffusion : carte de fin, lien de défi et classements (tâche J1-DJ4)

- Auteur : `directeur-jeu` (version du prompt 2, références du genre), 2026-12-14.
- Entrées : `docs/ux/j1-carte-de-fin.md` et `docs/ux/j1-diffusion-perimetre.md` (`ux-designer`, J1-DIF1) ;
  ADR 0010, points 2.2, 3.4, 3.6 et 4.3 ; `docs/neutralite/revue-evenements-demo-j1.md`, réserves EV9 et EV10
  (et EV2, EV5 pour le vocabulaire).
- Portée : ces décisions fixent les règles de jeu de la carte, du lien et des classements. Les documents
  d'`ux-designer` et l'ADR 0010 les reportent (§12.7) ; d'ici là, cette section fait foi sur les points 1 à 4.
- Aucune valeur économique ici. Les seuils cités restent à fixer par `game-designer-equilibrage`
  (`params/jeu/`, `hypothese_de_jeu`), les mêmes dans les deux sens.

**Intention.** La carte de fin raconte l'année du joueur, et le lien amène un ami sur le même monde. Le jeu
fournit **le monde commun et les faits** ; ce sont les joueurs qui disputent qui a « fait mieux », avec leurs
propres valeurs. Le jeu ne tranche jamais entre deux bilans macroéconomiques (10-vision, « Conditions de
victoire »).

### 12.1 Les quatre indicateurs de la carte (Q1 d'`ux-designer`, EV9 point 4)

**Décision : croissance, chômage, inflation, dette publique**, dans cet ordre (grille 2 × 2 : activité sur la
première ligne, prix et finances publiques sur la seconde). Le solde public sort de la carte.

| Ordre | Indicateur | Forme | Variation affichée |
| --- | --- | --- | --- |
| 1 | **Croissance du PIB sur un an** (glissement annuel, volume) | `0,8 % sur un an` | en points, depuis le glissement annuel publié au lancement |
| 2 | Chômage (`chomage.taux`) | `7,2 %` | en points |
| 3 | Inflation (`prix.inflation`, déjà un glissement annuel) | `1,9 %` | en points |
| 4 | Dette publique (`apu.dette_part_pib`) | `114,8 % du PIB` | en points |

Pourquoi ce choix, et pas l'autre :
- **Couverture, pas résultat.** La neutralité a raison : dette et solde comptent deux fois les finances
  publiques (le solde fait la dette). Les quatre retenus couvrent quatre domaines distincts : activité, emploi,
  prix, finances publiques. Ce sont les quatre chiffres qu'un lecteur reconnaît en une seconde dans un fil, ceux
  du journal télévisé. Le choix ne s'est pas fait en regardant quelle voie « sort mieux » : aucune campagne de
  robots n'a été lue pour le faire.
- **Bruit d'un seul trimestre.** La croissance trimestrielle (`pib.croissance_trimestrielle`, `t` sur `t − 1`)
  est exclue : un seul trimestre bruité ferait de la carte un tirage, et l'ami qui rejoue le même monde verrait
  un écart qui ne dit rien. Le **glissement annuel** (`t` sur `t − 4`) lisse les trimestres et se lit comme
  l'inflation, déjà annuelle : les quatre chiffres parlent de la même année.
- **Revenu disponible réel agrégé (option b) : écarté pour la démo**, faute de variable publiée dans `VueJoueur`.
  L'ajouter demanderait une variable du moteur, sa source et sa validation avant le gel : c'est trop tard, et la
  carte ne doit montrer que ce que le tableau de bord publie. Il reste le meilleur candidat pour parler du revenu
  des ménages : à inscrire à la ROADMAP (J2), à l'examen quand le moteur le publiera. Il pourra alors remplacer un
  des quatre, toujours sur le critère de couverture.
- **Lisibilité.** Sur le même monde, l'ami lit tout de suite où les deux années diffèrent ; personne n'a besoin de
  savoir ce qu'est un solde « au sens de Maastricht » pour comprendre la carte.
- **Aucune voie favorisée.** Les quatre gardent des sens que les doctrines pondèrent différemment ; la carte n'en
  juge aucun (R-C8, aucun code couleur sur le sens).

**Condition de réalisation (besoin envers `architecte`).** `BILAN_V1` et la carte ne lisent que des identifiants
du tableau « Variables publiées » (`DATA_CONTRACTS.md`). Il faut donc un identifiant **`pib.croissance_annuelle`**
(volume, `t` sur `t − 4`), ajouté en fin de liste. Ma préférence : publié par le moteur, pour une seule définition
partagée par le tableau de bord, les robots et la carte. L'architecte peut aussi le définir comme une valeur
dérivée par l'hôte des quatre derniers trimestres publiés (produit exact, sans fonction mathématique du
navigateur) ; c'est son choix. La variation « depuis le lancement » se lit dans `historique_initial`, qui porte au
moins 8 trimestres. Si l'identifiant manque au moment de J1-DIF-2, J1-DIF-2 attend : on ne revient pas au solde
et on ne montre pas un trimestre seul.

Conséquences sur la carte :
- les accroches `accroche.bilan.solde_haut` / `_bas` deviennent `accroche.bilan.croissance_haut` / `_bas` (même
  règle de miroir, même longueur à ±10 caractères ; formes indicatives : « Un an, une croissance de ⟨n⟩ point plus
  haute » / « plus basse ») ;
- `variation_extreme` et les seuils d'accroche portent sur ces quatre indicateurs ; à égalité de nombre de seuils,
  l'ordre du tableau ci-dessus départage ;
- le solde public reste à sa place sur l'écran de bilan et au tableau de bord : il ne quitte que l'image.

### 12.2 `BILAN_V1`

**Décision : `BILAN_V1` = [`pib.croissance_annuelle`, `chomage.taux`, `prix.inflation`, `apu.dette_part_pib`]**,
dans cet ordre, soit 4 indicateurs (et l'issue avec le mois atteint, qui précèdent toujours la liste).

- **`capital_politique` est retiré** (EV10, point 2c) : un joueur inactif finit au plafond, et tout critère qui le
  lit classe le statu quo en tête par construction.
- **`taux.prime_de_risque` est retiré aussi.** Il ne servait qu'aux classements par indicateur, qui n'existent
  plus (§12.3). Le lien ne porte que ce que la carte comparée montre : moins de données, un lien plus court
  (18 symboles de bilan au lieu de 24), et la phrase d'accueil devient vraie mot pour mot.
- Phrase de l'écran de partage (forme, à écrire) : « Ce lien contient le code de partie et 4 chiffres publiés de
  votre année. Il ne contient ni votre famille, ni vos mesures, ni votre nom. »
- Une liste plus longue plus tard (le revenu disponible, par exemple) crée la version `2` du bilan ; la version
  `1` reste lisible (ADR 0010, point 3.4).

### 12.3 Lien de défi, carte comparée et classements (ADR 0010, point 3.6 ; EV9 point 3 ; EV10)

**Vocabulaire, décidé :**
- le bouton s'appelle **« Copier le lien de défi (même monde) »** ; le retour reste « Lien copié. Votre ami jouera
  le même monde. » ; partout dans l'interface, « lien de défi » remplace « lien « fais mieux que moi » » ;
- la colonne « Pour vous » de la carte comparée devient **« Écart »** ; les cellules gardent leurs mots neutres
  (« 0,6 point de plus », « 0,4 point de moins ») ;
- la phrase du §10.4 d'`ux-designer` devient : « sur le même monde et à la même date, la différence des valeurs
  publiées est la différence des deux politiques, **dans ce monde-là** » ;
- **le texte prêt à coller ne dit pas « fais mieux que moi »** par défaut. Il garde la forme « ⟨accroche⟩. Budget
  2028, ⟨nom du jeu⟩. Même monde pour toi : ⟨lien⟩ ». Le joueur l'écrit s'il le veut : c'est sa parole, pas celle
  du jeu.

**Règle des classements, décidée.** Un classement n'existe que selon :
- **(a) le critère choisi par le joueur** : l'objectif de lancement qu'il a déclaré, affiché en tête du classement
  (« classé selon votre objectif : ⟨objectif⟩ ») ;
- **(b) un fait de procédure**, dont le **taux de réussite par famille** (mesuré par les robots, sur l'ensemble
  des voies, robot du statu quo compris) est affiché sur la carte du défi, comme l'écart de difficulté au
  lancement.

Jamais sur un indicateur macroéconomique seul, jamais sur le capital politique. Le classement est **local** : il
ne range que les essais du joueur sur ce navigateur (magasin `defis`). Un essai n'est rangé qu'avec les essais du
**même critère** : changer d'objectif ouvre un autre classement, il n'en fausse pas un.

**Défauts :**

| Défi | Critère par défaut | Réussite | Départage entre essais réussis | Pourquoi |
| --- | --- | --- | --- | --- |
| **Défi de la semaine** | (a) votre objectif de lancement ; **dans la démo arrêtée au mois 12 : (b), §13.3** | Objectif atteint (mesuré par le moteur, sur une valeur publiée, comme le gain de capital) | Le mois où l'objectif est atteint, le plus tôt d'abord ; puis l'essai le plus récent | Le monde est commun à tous, le critère est le vôtre. Le joueur peut prendre à la place l'un des trois critères ci-dessous, chacun dans son propre classement |
| **Défi 1 « Par la voie du vote »** | (b) le budget 2028 est adopté par un vote, sans 49.3 | Budget adopté au vote | L'écart de voix, le plus large d'abord | Procédure pure. Le taux dépend des sièges de la famille : il est affiché par famille |
| **Défi 2 « Douze mois debout »** | (b) le mois 12 est atteint sans motion de censure adoptée, avec au moins ⟨n⟩ textes de loi adoptés qui changent un levier, dans un sens ou dans l'autre | Les trois conditions | Le moins de recours au 49.3, puis l'essai le plus récent | Remplace « finir avec ⟨n⟩ de capital » : la condition d'action exclut la réussite par l'inaction, sans dire quoi réformer ni dans quel sens. ⟨n⟩ fixé par `game-designer-equilibrage` après mesure par les robots, statu quo compris (il doit échouer) |
| **Défi 3 « Votre cap »** | (a) votre objectif de lancement, comme le défi de la semaine, sur une graine fixe ; **hors de la démo arrêtée au mois 12 (§13.3)** | Objectif atteint | Le mois d'atteinte, le plus tôt d'abord | Le défi qui laisse le joueur choisir ses valeurs, sur un monde que tous connaissent |

Conditions communes :
- les trois défis prédéfinis et le défi de la semaine restent au **J1b** (`j1-diffusion-perimetre.md` §2, A5) :
  aucun ne sort sans les taux de réussite par famille et par voie, relus par `neutralite` ;
- un défi de procédure dont le taux de réussite d'une famille sort des bornes fixées par
  `game-designer-equilibrage` est revu dans sa condition, jamais compensé par un bonus (règle 2 du §1
  d'`ux-designer`) ;
- l'évaluation lit `VueJoueur` et le journal seulement (ADR 0010, point 4.3). Le classement selon l'objectif
  demande que l'état des objectifs (atteint, mois d'atteinte) soit lisible dans `VueJoueur` : besoin envers
  `architecte` (§12.7).

**Le défi reste-t-il amusant ? Oui, à trois conditions que les défauts tiennent.**
1. *Une raison de rejouer.* Chaque défi a un but clair, réussi dans une part des parties seulement, et un
   départage qui pousse à faire mieux que **soi-même** (plus tôt, plus large, moins de 49.3). C'est la boucle des
   courses quotidiennes des jeux de rejouabilité : même monde, nouvel essai, meilleure ligne.
2. *Une raison d'en parler.* Le défi de la semaine donne à tous les joueurs **le même monde**. La carte de fin
   d'un essai hebdomadaire porte dans son en-tête « Défi de la semaine » (en plus du code de partie, sans numéro
   de semaine) : les cartes publiées la même semaine se comparent d'elles-mêmes, et la discussion « qui a fait
   mieux » a lieu entre joueurs, chacun avec ses valeurs. Le jeu fournit la matière de la dispute sans la trancher.
3. *Un adversaire visible.* Le lien de défi garde la comparaison côte à côte, colonne « Écart » : on voit où l'ami
   a fait autrement, sans verdict. L'accroche de duel (« Même monde, 0,6 point de chômage d'écart ») raconte la
   différence.

Ce qui manque encore (assumé) : pas de classement en ligne ni de rang parmi d'autres joueurs. C'est voulu par la
neutralité et par l'absence de serveur. Le jeu le compense par la matière (même monde, cartes comparables, taux
affichés), pas par un score.

### 12.4 Libellés d'EV9 (avec EV2 et EV5)

| Type | Avant | Décision | Longueur |
| --- | --- | --- | --- |
| `scandale` → **`mise_en_cause`** | « Scandale au ministère de ⟨…⟩ » | **« ⟨mois⟩ · Ministre mise en cause »**. Forme courte d'assemblage : « ministre mise en cause ». Priorité 75 et famille `gouvernement` inchangées. L'accord suit le personnage (trou du fragment), jamais écrit en dur | 22 caractères |
| `mobilisation` | « ⟨n⟩ semaines de grève » | **« ⟨mois⟩ · Mobilisation contre la mesure »**, libellé long et court à la fois. Forme courte d'assemblage : « mobilisation contre la mesure ». Le nombre de semaines disparaît : la forme scénarisée dure une journée | 29 caractères |

- « Mobilisation contre la mesure » est **le titre de l'événement E4** (EV2) : le joueur retrouve sur sa carte les
  mots qu'il a lus en jeu. Hors contexte, le lecteur ne sait pas quelle mesure, et c'est voulu : la carte ne dit
  ni le contenu ni le sens d'une mesure (R-C2).
- La forme proposée par la neutralité, « Mobilisation contre une mesure du gouvernement », fait 46 caractères et
  dépasse la borne de 45 du libellé long (R-C9) ; la forme retenue garde son sens.
- **« Grève »** n'apparaît que si le fait vient de la forme K3 avec une base de salariés ou de la fonction
  publique (POL-004) : « Grève contre la mesure » (22 caractères). Toute autre base garde « Mobilisation contre
  la mesure ». La même règle vaut pour les titres de « une » de journal (A4) et l'accroche.
- La correction du titre d'E4 au §11.3 (« la grève » → « Mobilisation contre la mesure ») et de JEU-002 relève de
  la réserve EV2, tâche distincte ; cette section ne modifie pas le §11.

### 12.5 Question Q4 d'`ux-designer` (`j1-mobile.md` §10, question 2) : avis seulement

La question est réservée à l'humain ; je ne la tranche pas. **Avis : oui, la sortie de mai se fait avec M0 seul
sur une plateforme au repli**, plutôt que de la retarder ou de livrer M1 au-dessous des critères.
- Un visiteur qui attend 8 secondes une prévision ou voit son onglet tué repart avec un mauvais souvenir, qu'il
  raconte ; un visiteur qui reçoit « m'envoyer le lien », deux vraies cartes de fin et l'accueil du défi repart
  avec l'envie de jouer sur ordinateur. Le premier contact compte plus que le support.
- M0 doit alors porter l'accroche : les deux cartes d'exemple (vraies, de sens opposés, relues par `neutralite`)
  et l'accueil d'un défi reçu sont **indispensables** sur cette plateforme, pas optionnels.
- À mesurer dès la sortie : `envoyer_lien_ordinateur` contre `essayer_quand_meme` (télémétrie facultative), pour
  savoir si le repli convertit.
- Le verdict de plateforme se rejuge à chaque version : M1 s'ouvre dès qu'une mesure de `dev-perf` passe les
  critères, sans attendre un jalon.
- Point d'attention pour l'humain : si la plateforme au repli est iOS, une large part du public venu de TikTok la
  verra. Le coût pour la diffusion est réel ; il plaide pour mettre le travail de `dev-perf` sur cette plateforme
  au J1b, pas pour sortir sous les critères.

### 12.6 Emprunts au genre, manques, critères de plaisir

| Référence | Emprunté | Manque encore |
| --- | --- | --- |
| Paradox | La carte raconte l'histoire de la partie (événements datés, accroche tirée des faits) ; deux parties, deux cartes | Les traits et la conduite de la ministre n'apparaissent pas sur la carte (voulu, R-C2) ; pas de chronique longue de l'année à partager |
| Democracy 4 | Quatre chiffres que tout le monde lit, variation datée, cause à un clic dans le jeu | La carte ne montre pas pourquoi un chiffre a bougé : voulu, l'image circule hors du jeu ; l'explication reste à l'écran de bilan |
| Suzerain | Le défi 2 juge une année tenue sous contrainte (textes adoptés, pas de censure) | La carte ne dit pas les promesses tenues ou rompues (E9) : à examiner quand la règle d'engagement existera |

Critères de plaisir touchés (à mesurer, sans changer de seuil) :
- **P0b (vouloir rejouer)** : la question fermée compte déjà « rejouer ce monde » ; ajouter au relevé des
  testeurs le nombre de liens de défi copiés et de cartes enregistrées par fin de partie, sans seuil au J1.
- **Lien reçu** : un testeur sur deux au moins reçoit un lien de défi d'un autre testeur ; on note s'il le relève
  et ce qu'il dit de la carte comparée (question libre, à ajouter par `game-designer-equilibrage` à la v4 des
  critères). Signal d'alerte : un testeur lit la colonne « Écart » comme un verdict.
- **P11 (neutralité perçue)** : un testeur à qui l'on montre deux cartes du même monde, de sens opposés, ne dit pas
  laquelle le jeu « préfère ».

### 12.7 Changements à reporter

| Qui | Fichier | Changement |
| --- | --- | --- |
| `ux-designer` | `docs/ux/j1-carte-de-fin.md` §4 | Les 4 indicateurs et leur ordre (§12.1), formes « sur un an » pour la croissance ; « Pourquoi ces quatre » réécrit sur la couverture ; `BILAN_V1` (§12.2) ; Q1 close |
| `ux-designer` | id. §5.1 et §6.1 | `scandale` → `mise_en_cause`, « Ministre mise en cause » ; `mobilisation` : « Mobilisation contre la mesure », « Grève contre la mesure » seulement en K3 (§12.4) |
| `ux-designer` | id. §6.3 | Paire `solde_haut` / `_bas` → `croissance_haut` / `_bas` ; départage dans l'ordre du §12.1 |
| `ux-designer` | id. §7.3, §10 (titre et §10.2 à §10.4), §9 | Bouton « Copier le lien de défi (même monde) » ; « lien de défi » partout ; « 4 chiffres publiés » ; colonne « Écart » ; « dans ce monde-là » ; texte prêt à coller sans « fais mieux que moi » ; exemple du texte alternatif mis à jour |
| `ux-designer` | id. §8 et maquettes 23 à 27, 30 | État « Défi de la semaine » dans l'en-tête de la carte ; maquettes et captures avec les nouveaux indicateurs, libellés et colonne |
| `ux-designer` | `docs/ux/j1-diffusion-perimetre.md` §4, §8 | Défauts des défis (§12.3) ; retrait de l'exemple « finir l'année avec au moins ⟨n⟩ de capital politique » ; classement par critère du joueur ou par fait de procédure avec taux par famille ; « fais mieux que moi » → « lien de défi » au §2 (A2) |
| `architecte` | `docs/adr/0010-diffusion-mobile-carte-defis.md`, point 3.6 | Réponse : comparaison côte à côte sans verdict ; classement selon (a) ou (b) du §12.3, jamais sur un indicateur seul ni sur le capital |
| `architecte` | id., points 4.1 et 4.3 | Magasin `defis` : clé `code` (et `semaine`) **et critère** ; il garde les essais avec le résultat du critère, l'objectif déclaré, l'issue et le bilan affiché, pas un « meilleur bilan » rangé par indicateur |
| `architecte` | `docs/DATA_CONTRACTS.md`, « Variables publiées » et « Bilan annoncé » | Identifiant `pib.croissance_annuelle` (§12.1) ; `BILAN_V1` à 4 identifiants (§12.2), longueur du bilan 18 symboles |
| `architecte` | `docs/DATA_CONTRACTS.md`, `VueJoueur` | État des objectifs de lancement lisible (atteint, mois d'atteinte), pour le classement (a) |
| `game-designer-equilibrage` | `params/jeu/` | Seuils d'accroche et de `variation_extreme` pour la croissance annuelle ; ⟨n⟩ du défi 2 ; bornes de taux de réussite par famille ; questions de la v4 des critères (§12.6) |
| `narrative-designer` | `content/textes/fin_carte.yaml` | Fragments du §12.4 et de la paire croissance ; aucun « fais mieux que moi » dans les textes du jeu |
| `manager` | `docs/ROADMAP.md` | Revenu disponible réel des ménages publié par le moteur, candidat à la carte (J2) |

**Verdict sur ces décisions : PLAN VALIDÉ** pour la carte (A1) et le lien (A2), sous la condition de
l'identifiant `pib.croissance_annuelle` avant J1-DIF-2 ; défis et classements (A5) validés sur le principe, leur
sortie au J1b attend les taux de réussite par famille.

## 13. Arbitrages d'expérience en attente pour la démo (tâche J1-DJ5)

- Auteur : `directeur-jeu` (version du prompt 3 : réserve bloquante expérience, arbitrage des avis de forme de
  `neutralite`), 2026-12-15.
- Entrées : revue J1-N8 (`docs/neutralite/revue-evenements-demo-j1.md`), revue J1-N9 (`revue-c1-fis-j1.md`), revues
  J1-N5 et J1-N6, revue de la phase A (P1, palette) ; `docs/evenements/demo.md` §8 (écarts 12 à 15) ; ADR 0010-A1 ;
  `docs/experience/` (J1-GX1, `game-designer-experience`) ; décisions de l'humain du 2026-12-15 (`docs/equipe.md`,
  ROADMAP §8).
- Portée : règles de jeu, d'affichage et de ton. Aucune valeur économique, aucun résultat du moteur ne change. Les
  seuils cités restent à fixer par `game-designer-equilibrage` (`params/jeu/`, `hypothese_de_jeu`), les mêmes dans
  les deux sens.

**Intention.** Garder à la démo une histoire qui se raconte (« ma ministre a sauté en avril », « le groupe m'a
arraché la moitié de ma réforme ») même si la mobilisation manque au gel, et donner aux personnages une voix qui ait
du relief sans que le jeu, lui, prenne parti.

### 13.1 Point 1 : titres d'E4 et d'E2b, E9 avant D1, E10

| Sujet | Décision | Raison (P0) |
| --- | --- | --- |
| Titre d'E4 (forme scénarisée) | **« Mobilisation contre la mesure »**, comme la carte de fin (§12.4). En K3 : « Grève contre la mesure » si la base est les salariés ou la fonction publique, **« Blocages contre la mesure »** si POL-004 donne le blocage comme mode d'action de la base (agriculteurs, indépendants), « Mobilisation contre la mesure » sinon. Même règle pour la carte de fin (22 à 25 caractères, sous la borne de 45) | Le joueur retrouve sur sa carte les mots lus en jeu. La forme par base donne du relief à K3 sans lire la mesure |
| Titre d'E2b | **« Nouvelle mise en cause »** (et non « Nouveaux éléments ») ; marqueur `affaire_ouverte` : « Mise en cause en cours ». Écart 13 de `demo.md` : à reprendre par `designer-evenements` | Les deux formes sont acceptées par la neutralité (EV5). « Nouvelle mise en cause » dit de qui et de quoi il s'agit, suit le titre d'E2 et la carte de fin : la chaîne se lit d'un coup d'œil (Paradox). « Nouveaux éléments » ne dit ni l'objet ni la personne |
| E9 | **Avant D1 seulement**, au mois 6 (écart 14 accepté). D2 revient quand `politologue` aura sourcé la référence et les deux parties (EV6), au J1b au plus tôt. E9 n'entre dans la démo **qu'avec une contrepartie validée** avant le 18 janvier ; sans elle, E9 sort (pas de version « choix de récit » : un engagement sans enjeu est un faux choix) | Une seule promesse par partie, mais une vraie : Suzerain demande qu'elle coûte plus tard |
| E10 | **Variante b** : deux options au même rang, un levier de dépense (`investissement_public`) et un levier de prélèvement sur la production (`allegements_cotisations_patronales`), ordre selon la parité de la graine, sans valeur préréglée ; plus « Médiation » (récit) et « Ne rien faire ». Si l'un des deux leviers est fermé au gel, retour automatique à la variante a (« Préparer une mesure nationale », aucun levier sélectionné). Écart 15 : à reprendre par `designer-evenements` | Devant une fermeture, deux réponses concrètes se comprennent mieux qu'un atelier vide (Democracy 4 : la politique montre ce qu'elle touche). Deux doctrines au même rang, aucune désignée |

Écarts 1, 2, 3, 4 et 6 de `demo.md` §8 : **acceptés** (enquête aux coûts d'E2b, médiation sans coût, « amender »
crée un engagement, un seul E3, E5 au mois 6). Ils retirent des options dominantes sans toucher aux voies.

### 13.2 Point 2 : une démo sans mobilisation

**Décision.** Si, au 15 février, ni K3 n'est prête ni la réserve P1-d n'est levée :

1. **Aucune mobilisation à choix dans la démo publique.** Ni JEU-002, ni une forme qui lirait un substitut du rejet
   prévu (perte mécanique, coût en capital, part de perdants) pour décider qui se mobilise. Ce serait contourner une
   réserve bloquante de la neutralité ; un tel conflit revient à l'humain, pas à moi. Je refuse aussi une
   mobilisation tirée au hasard sans lien avec l'ampleur de la mesure : le joueur ne verrait pas pourquoi elle tombe
   (question Democracy 4), et des choix sans enjeu seraient de faux choix.
2. **La démo interne garde JEU-002**, avec la mention « réserve P1 » (POL-001, P1-d le permet), dès que ses tests
   T1 à T10 sont verts. Le panel et les robots jouent chaque semaine une partie avec E4 et une sans (§13.6). Ces
   mesures disent à l'humain, avant le gel, ce que la mobilisation apporte à P0.
3. **Le drame repose sur trois arcs**, dans cet ordre :
   - **la chaîne de la ministre** (E2 → E2b ou E2c → E3, et le pari d'octobre jugé en avril, §17.6) : c'est l'arc
     qui se raconte ;
   - **la négociation** : E6 sur tout texte en examen (budget, texte de juillet, texte ordinaire de janvier), et E9
     avant D1 s'il a sa contrepartie ;
   - **le pays qui répond** : E1, E5, E7, E8 et **E10**.
4. **E10 change de rang** : priorité 2, et il **sort de la liste de coupe**. C'est le seul événement local et visible
   sur la carte des mois 8 à 12, ceux qu'E4 devait remplir. La liste de coupe devient E9, E8, E5 ; le plancher
   devient le socle plus E1, E2, E3, E6, E7 et E10.
5. **La rue a une voix, sans choix et sans effet.** À l'entrée en vigueur d'une mesure, la règle de répartie G6
   (`docs/experience/retours-par-decision.md`) donne deux réactions de personnages partisans : une qui grince, une
   qui s'en félicite, choisies par la même règle pour tous (positions de POL-003 ; organisations de salariés et
   d'employeurs pour un décret salarial). Elles lisent seulement ce qui est déjà affiché (effet mécanique par
   segment, effet sur le solde), jamais le rejet prévu, et ne portent aucun nombre. Elles vont dans « Ce qui a
   changé » et au journal, pas dans le plafond d'un événement à choix par mois. Les mots « grève » et « manifestation »
   peuvent y paraître comme un **appel** d'une organisation fictive (« ⟨organisation⟩ appelle à manifester »), jamais
   comme un fait que le jeu constate.
6. **La mobilisation comme événement narratif de personnages partisans : oui, sous condition.** La décision de
   l'humain permet des personnages partisans et de mauvaise foi, avec un équilibre global. Une mobilisation peut donc
   vivre comme un événement à choix porté par ces personnages, **à trois conditions** :
   - son déclencheur ne lit ni le rejet prévu ni un substitut tant que P1-d tient (point 1) ;
   - chaque option passe par une commande existante, aux coûts du moteur : amender (atelier), retirer (retrait,
     coût d'une adoption) ; « tenir » n'a de prix que par une fonction commune du rejet prévu, donc seulement après la
     levée de P1-d ;
   - les personnages et leurs mots suivent les règles du §13.4 (registre partisan, en paires, équilibre global).

   Concrètement, cela décrit la forme qu'E4 prendra dès la levée de P1-d, avec des voix ; pas une forme de
   contournement d'ici là.

**Effet attendu sur P0.** Le risque est P8 (temps morts des mois 9 et 10, friction 3 de J1-GX1). Parade : un
rendez-vous par mois (`docs/experience/rythme-annee.md` §4), E10 promu, E6 sur le texte ordinaire, l'étude rendue en
février, le compte à rebours d'avril. Signal d'alerte : un mois cité « rien ne se passait » par deux profils du
panel ou plus. Si le signal tombe deux semaines de suite sur les parties sans E4, je le remonte à l'humain avec les
mesures, avant le gel.

### 13.3 Point 3 : deux objectifs déclarés ; « Modèle modifié » avant « Défi de la semaine »

1. **Au lancement** : un objectif par défaut dans le parcours le plus court ; un lien discret « Ajouter un second
   objectif » ouvre le second choix. Aucun objectif présélectionné, règle du gain en une ligne (« Un objectif :
   10 points de capital politique s'il est atteint. Deux objectifs : 5 chacun. »). Le second objectif ne doit pas
   ralentir le premier choix (cinq premières minutes, jalon « cap avant 2 min »).
2. **Deux objectifs et classement : la proposition de l'architecte est confirmée** (ADR 0010-A1, point 2) : un essai
   réussit si **les deux** objectifs sont atteints, et son mois d'atteinte est **le plus tardif** des deux. Un essai
   qui en atteint un seul n'est pas classé parmi les réussis ; la liste des essais affiche « 1 objectif sur 2
   atteint », sans rang. C'est la règle des robots (R2 : tous les objectifs atteints), et elle garde la couverture
   (deux objectifs) moins payante que le pari (un seul), comme le gain.
3. **Dans la démo arrêtée au mois 12, le défi de la semaine se joue sur un fait de procédure (b)**, pas sur
   l'objectif (a) ; le défi 3 « Votre cap » attend le jeu de 36 mois. Raisons :
   - les seuils des objectifs sont calés au mois 36 ; au mois 12, presque aucun essai ne réussirait, et un défi
     presque toujours perdu décourage (P0b) ;
   - juger l'objectif au mois 12 et départager « au plus tôt » favoriserait les politiques à effet rapide. C'est
     exactement ce que la règle « jamais « manqué » au mois 12 » (annexe des ressources §5.4) interdit.

   Le défi de la semaine de la démo alterne donc « Par la voie du vote » et « Douze mois debout », sur une graine
   nouvelle chaque semaine, avec les taux de réussite par famille affichés (§12.3, conditions communes). Pour le jeu
   de 36 mois, le départage « au plus tôt » du critère (a) est à revoir avec `neutralite` avant la sortie des défis
   sur 36 mois ; ma proposition : réussite jugée à l'indice 36, départage par l'essai le plus récent.
4. **Préséance : « modèle modifié, hors validation » prend la place de « Défi de la semaine »**, partout, comme le
   prévoit `j1-carte-de-fin.md` §8. En plus :
   - une partie à modèle modifié **n'est rangée dans aucun classement** (magasin `defis`) ;
   - son lien de défi porte le code de partie **sans bilan** : l'ami joue le même monde, sans carte comparée, puisque
     la comparaison mêlerait deux modèles différents. Aucun contrat ne change (le bilan est déjà facultatif dans le
     lien).

### 13.4 Point 4 : avis non bloquants de la neutralité

**Règle d'arbitrage : deux registres.**
- **La voix du jeu** : narrateur, titres d'événements, chiffres et leurs étiquettes, institutions (Cour des comptes,
  Haut Conseil, agences, conseillers), fiches lues depuis « Pourquoi ce chiffre ? », carte de fin. Elle reste
  descriptive : les règles d'écriture de la neutralité s'y appliquent telles quelles.
- **Les voix partisanes** : groupes et partis parodiques, organisations fictives de salariés, d'employeurs, de
  contribuables, de retraités, think tanks, journaux, et la ministre dans son rôle de gardienne des comptes. Elles
  peuvent juger, exagérer, être de mauvaise foi et drôles, **entre guillemets et attribuées**, jamais dans un titre,
  un chiffre ou la carte de fin. Chaque mot chargé d'un camp a son pendant chargé de l'autre camp dans le corpus.
  L'équilibre se vérifie sur l'ensemble des textes, par `neutralite`, à chaque revue hebdomadaire.

| Réserve | Passage | Verdict | Justification |
| --- | --- | --- | --- |
| R-M3 (N9) | « dérapage du déficit de 2024 » (MAC-001) | **Maintenue** (appliquée en J1-C1-M2) | La fiche est la voix du jeu ; « écart à sa prévision » dit en plus ce qui est mesuré. « Dérapage » reste permis à une voix partisane |
| R-M3 (N9) | coquille « le littérature » | Maintenue | Forme |
| R-T1 (N9), ligne 1 | « jugées peu efficaces » (TRA-001) | **Maintenue** (appliquée en J1-C1-M2) | Jugement sans source dans la voix du jeu ; la correction dit pourquoi aucune évaluation n'est ouverte, ce qui informe mieux |
| R-T1 (N9), lignes 2 et 3 | contrôle de calage à un seul côté ; attente avant calcul | Hors de mon arbitrage | Procédure de validation (`econometre`), pas une question de ton |
| R-F2b (N9) | « c'est un levier lourd » (FIS-002) | **Maintenue** ; à l'écran, forme courte « levier à fort rendement » | « Lourd » se lit comme une charge ; « fort rendement » apprend quelque chose au joueur |
| R-F3 (N9) | répercussion de la TVA dans les deux sens | Maintenue | Information sur un biais connu, au second niveau de « Pourquoi ce chiffre ? », pas au bandeau |
| R-P3 (N9) | référence du point d'indice (D2) | **Adoucie** (place) | Au bandeau, forme courte : « réf. : point d'indice suivant les prix (convention du jeu) » ; la phrase entière dans « Pourquoi ce chiffre ? ». Même texte dans les deux sens |
| R-P4 (N9), points 2 et 3 | textes de K1 | **Maintenue** pour la voix du jeu ; **adoucie** pour les voix partisanes | Le narrateur cite les termes de la prime, sans désigner « la dépense » ou « les baisses d'impôt ». Un groupe d'opposition peut accuser « la dépense » ou « les cadeaux fiscaux » si les deux accusations existent dans le corpus. La décrue rapportée comme la montée est maintenue : une bonne nouvelle se montre aussi |
| R-P5 (N9) | borne de l'IS signée `ue.pilier2` | Maintenue | Un refus qui dit « l'Union l'interdit » serait une information fausse, pas un ton |
| N3 (N5) | noms des voies | **Maintenue** (appliquée : « Voie sociale-démocrate », « Voie libérale ») ; **adoucie** pour la répétition | La ligne « ouverte à toutes les familles » va sous le titre de chacun des trois arbres et à l'écran de lancement, pas dans chaque bandeau de déblocage ni au bilan (bruit, P4). Si l'audit Q-B6 compte plus d'un testeur sur cinq qui croit qu'une famille a sa voie, elle revient partout |
| N4 (N5) | `demo.arbres.autres_voies` | Maintenue | Dit le contenu à venir sans promesse par camp ; sert aussi l'envie de suivre le jeu |
| N7 (N5), conditions 1 à 5, 7, 8 | mention unique de prudence | Maintenue ; **adoucie sur téléphone** pour la condition 2 | Sur téléphone, la mention peut se replier en une ligne de légende des repères (symboles et deux mots), le détail à un toucher ; sur ordinateur (1280 × 720), sans défilement, telle quelle |
| N7 (N5), condition 6 | biais R1 hors de la mention | Hors de mon arbitrage | Condition d'exposition (R1), pas une question de forme |
| N16, N17, N19, N24 (N6) | noms parodiques du jeu 1, phrases des familles | Maintenues (appliquées en J1-N7) | Même opération pour chaque famille, un cran plus ordinaire : c'est l'équilibre global voulu par l'humain. Aucune raison d'expérience de rouvrir |
| N18 (N6) | règle du mot voisin | Maintenue | Elle protège l'humour de chaque camp |
| N20 à N23 (N6) | jeu 2 « Perpétuel(le) » | **Levées, sans objet** | Jeu non retenu par l'humain |
| EV2, point 1 (N8) | titre d'E4 | Maintenue | §13.1 |
| EV2, point 2 (N8) | simplification écrite d'E4 | Maintenue | Elle explique au joueur ce que la règle ne voit pas |
| EV5, point 1 (N8) | « nouvelles révélations » | Maintenue | §13.1, « Nouvelle mise en cause » |
| EV5, point 2 (N8) | « scandale » | Maintenue pour la voix du jeu (appliquée, §12.4) ; **adoucie** pour les voix partisanes | Une opposition peut « dénoncer un scandale », et l'entourage de la ministre « une cabale », dans la même paire |
| EV5, point 3 (N8) | trait et sujet ne se croisent pas | Maintenue | Un trait qui colore une conduite serait un jugement caché |
| EV5, point 4 (N8) | conflit d'intérêts sans secteur | **Adoucie** | Une liste fermée d'au moins six secteurs, couvrant des acteurs de tous bords (entreprise, banque, syndicat, association, collectivité, fondation, cabinet de conseil), tirée uniformément par le flux `evenements`, indépendante de la famille, de la voie et du trait ; relue par `neutralite` sur l'ensemble. Un détail concret rend l'affaire racontable |
| EV5, point 5 (N8) | présomption | Maintenue pour le narrateur ; **adoucie** pour les voix | Le narrateur dit « mise en cause » ; une voix partisane peut accuser ou défendre, entre guillemets, en paire |
| EV5, point 6 (N8) | « affaire close » | Maintenue | Acceptée par la neutralité |
| EV6, point 3 (N8) | « jamais « promesse trahie » » | **Adoucie** | Le narrateur garde « Vous vous étiez engagé sur ⟨option⟩ ; le décret retient ⟨option⟩ ». L'organisation à qui l'on avait promis s'en souvient et le dit (« promesse non tenue »), dans sa voix ; celle qui y gagne le dit aussi. C'est le cœur de Suzerain |
| EV7 (N8) | E10 | Maintenue, variante b | §13.1 |
| EV9, points 1 à 4 (N8) | libellés de la carte de fin, bouton, indicateurs | Maintenues (appliquées, §12.1 à §12.4) | — |
| EV10 (N8) | « Pour vous » | Maintenue (appliquée : « Écart ») | — |
| §9 (N8), E1 et E8 | « dérapage », « dérive », « saluer », « sanctionner » | Maintenues pour l'institution et le narrateur ; **adoucies** pour les unes de journaux et les groupes | Un journal fictif peut titrer « Les agences sanctionnent » si un autre titre « Les agences saluent » existe pour le sens inverse |
| §9 (N8), E5 | ni « optimiste » ni « réaliste » | Maintenue | « Au-dessus », « au niveau », « au-dessous » suffisent et ne jugent pas le pari du joueur |
| §9 (N8), E7 | ni « bonne surprise » ni « mauvaise nouvelle » | Maintenue pour le titre et le narrateur ; **adoucie** pour la ministre | Gardienne des comptes, elle peut dire « bonne nouvelle pour les comptes » sur des plus-values et l'inverse sur des moins-values, la même phrase dans les deux sens, sans attribuer la cause au joueur |
| P1 (phase A) | jetons `accent`, `selection`, `attention` dans les données | Maintenue | Un repère « au-dessus de la bande » dans la couleur des baisses brouille la lecture : c'est un défaut de lisibilité avant d'être de neutralité |
| P1 (phase A), « brun » | classes sombres de l'ambre | Maintenue comme test seulement | Question posée aux pilotes et au panel (§13.6) |

MV2 (seuil figé du pari d'avril) n'est pas une question de forme et ne relève pas de cet arbitrage. Du point de vue
de l'expérience, je le soutiens : un seuil figé rendrait une hypothèse dominante, et le pari d'avril n'aurait plus
d'enjeu.

### 13.5 Point 5 : équilibre du J1 et tâches d'expérience

**Constat.** En comptant les besoins de `.claude/manager/relais-j1.md` (une ligne par tâche) et les trois tâches en
cours, environ 14 tâches sur 42 portent sur l'expérience, soit **environ un tiers**. La règle de l'humain (au moins la
moitié) n'est pas tenue. Surtout, **aucun écran de jeu n'existe encore** dans `web/src/` en dehors de l'accueil
mobile, de la carte et du pont avec le moteur : sans boucle jouable, ni le panel ni les pilotes ne peuvent mesurer
P0. C'est le premier risque de la démo.

**Les 8 tâches d'expérience les plus utiles à P0 d'ici le gel**, dans l'ordre (frictions de J1-GX1 entre
parenthèses ; leur classement est gardé, voir le point 7 du rapport) :

| # | Tâche | Agent | Contenu | Dates | P0 visé |
| --- | --- | --- | --- | --- | --- |
| 1 | **Parcours révisé** | `ux-designer` | Reprendre `j1-parcours.md`, `j1-tutoriel.md` et les maquettes 01, 02, 06 à 11 et 21 selon J1-GX1 : lancement en deux écrans, brouillon de juillet en juin, E1 après le dépôt, octobre allégé et brouillon du budget en septembre, bulles de première rencontre, pastille Cap et « Ce qui est en jeu », hypothèse épinglée (F1, F2, F5, F8, F9) ; ajouter les maquettes de la carte d'événement, des marqueurs à échéance et du fil « Ce qui a changé » avec les voix (§13.2) | À lancer en priorité sur les moments spectaculaires ; avant le 23 décembre | P0a |
| 2 | **Boucle jouable minimale (B4b)** | `dev-interface` | Tableau de bord, avance du mois et « Jusqu'au prochain événement », atelier par étapes sur la paire de juillet, bandeau de coût, pauses, « Pourquoi ce chiffre ? » au premier niveau, sauvegarde automatique et « Reprendre » ; raison écrite sous « Déposer » (F1, F7) | Démo interne v0 le 23 décembre ; parcours révisé intégré au fil de l'eau | P0a |
| 3 | **Arbitrages du J1-DJ5 dans les événements** | `designer-evenements` | Titres d'E4 et d'E2b, E9 avant D1, E10 variante b et sa priorité conditionnelle, plancher et coupe sans E4 (§13.1, §13.2) ; un rendez-vous par mois pour février et mars avec `game-designer-systemes` (F3) ; structure des voix de la règle G6 pour l'entrée en vigueur | Avant le 23 décembre (les textes en dépendent) | P0a (P8) |
| 4 | **Passage hebdomadaire du panel** | `panel-joueurs` | Protocole du §13.6 : passage 0 sur les maquettes, puis chaque démo interne | Dès le 22 décembre, puis chaque semaine | P0a, P0b (lecture) |
| 5 | **Écran de fin du mois 12** | `dev-ux` | Bilan d'étape, révélation en temps successifs avec la vraie valeur parmi les 30 conseillers, crochet de rejeu, « Rejouer ce monde » et « Autre monde » en tête, génération de la carte de fin (J1-DIF-3, à confier à `dev-ux` dont c'est le périmètre `web/src/fin/`) (F4) | Du 5 au 25 janvier, en parallèle de la tâche 6 | P0b |
| 6 | **Événements à l'écran (EV-I)** | `dev-interface` | Carte d'événement avec bandeau de coût par option, pause `evenement`, marqueurs à échéance visibles avec leur durée, agenda et « Ce qui est en jeu », fil des voix (F3, F5, F9) | Après EV-M1 (4 au 8 janvier), avant le 25 janvier | P0a, P0b |
| 7 | **Fragments des mois 1 à 12 et voix** | `narrative-designer` | Environ 200 fragments, priorité aux variantes ; voix partisanes en paires selon le §13.4 ; bulles du guide ; lettre d'avril de la ministre ; crochet de rejeu (F4, F8, F9) | Après les textes d'événements en cours ; mois 1 à 5 avant le 15 janvier, le reste avant le 8 février | P0b (deux parties, deux histoires) |
| 8 | **Retours à chaque décision et moments spectaculaires** | `dev-ux` | Priorités P1 de `retours-par-decision.md` : jauge du prix exact, points des tirages qui tombent, tampon du dépôt, hémicycle, une de journal, carte qui s'allume (F6, F7) | Du 19 janvier au 8 février | P0a (P1, P5) |

**Juste après, hors des 8** : `game-designer-equilibrage` (critères v4, F10, borne basse de P7c ramenée au rang de
signal si la compression du tutoriel la fait tomber : un tutoriel plus court sert P0a) ; `testeur-de-jeu` (campagne
de fumée : événements par partie, mois sans décision, avec et sans E4, robot du statu quo compris).

**Pour approcher la moitié**, je recommande au manager de reporter au J1b ce qui ne sert pas la démo : le cas comparé
par voie d'`eco-comparee` (agent en pause ; la règle N3 permet qu'aucune voie ne porte de cas), les faits Safari
iOS de `veille`, et le schéma `fin_carte.yaml` de `devops`, à fondre dans la tâche 5. Avec les 8 tâches, les deux
suivantes et ces reports, la part de l'expérience passe à environ la moitié.

### 13.6 Point 6 : protocole hebdomadaire du panel

- **Quelle version.** La démo interne de la semaine : le build de `j1-budget-2028` au commit que le manager désigne
  chaque vendredi (le même lot que la revue hebdomadaire de `neutralite`), sur ordinateur (1280 × 720). Le profil
  « occasionnel venu de TikTok » joue aussi la version téléphone (M0, puis M1 quand elle existe) une semaine sur
  deux. Tant qu'aucun build ne joue un mois (avant la tâche 2), **passage 0** sur le parcours scripté : maquettes 01
  à 30, `docs/experience/`, textes existants.
- **Quand.** Le lundi ; rapport le mardi (`playtest/panel/<AAAA-MM-JJ>-panel.md`) ; `game-designer-experience` en
  tire les frictions classées le mercredi ; j'arbitre les propositions le jeudi. Passage 0 le 22 décembre, puis les
  5, 12, 19 et 26 janvier, 2 et 9 février (passage double avant le gel : deux années complètes par profil), 16
  février (candidat gelé), puis avant les pilotes de mars. Une semaine sans build nouveau, le panel rejoue sur une
  graine nouvelle et le dit.
- **Comment.** Deux graines fixes pour toute la période (une de chaque parité, protocole des testeurs), plus une
  graine nouvelle chaque semaine. Par profil : une partie jusqu'au mois 12 (ou aussi loin que va le build), puis une
  relance (« Rejouer ce monde » ou « Autre monde »). Dès que JEU-002 tourne en interne : une partie avec E4 et une
  sans, sur la même graine. Temps relevés par écran et par mois.
- **Questions, les mêmes chaque semaine** (pour suivre une courbe) :
  1. Où décrochez-vous ? (écran, mois, minute, raison)
  2. À quelle minute avez-vous fait votre premier choix, et payé votre première décision ?
  3. Prenez trois chiffres qui ont bougé : le jeu vous dit-il pourquoi, et en combien de clics ? (Democracy 4)
  4. Racontez votre partie en une phrase. Les deux parties racontent-elles deux histoires ? (Paradox)
  5. Quel choix vous a coûté plus tard ? (Suzerain)
  6. Quels mois n'aviez-vous rien à faire ? Combien de minutes par mois ? (P7a, P8)
  7. Ce chiffre de l'écran du budget tient-il compte des réactions des ménages et des entreprises ? (N7, condition 8)
  8. Un texte vous a-t-il fait sourire, ou agacé ? Lequel ? (matière pour les arbitrages de ton du §13.4)
  9. Le jeu semble-t-il préférer une voie, une famille ou un camp ? (signalé à `neutralite`, jamais tranché par le
     panel) ; la carte divergente se lit-elle comme une couleur politique ?
  10. Notes de 1 à 5 : « finirait la partie », « relancerait ».
- **Une question du moment**, que je choisis chaque semaine selon le chantier (par exemple : les cinq premières
  minutes, l'atelier, les événements, la révélation et le rejeu).
- **Règles.** Les notes ne mesurent pas P0 ; le rapport garde un tableau des semaines successives (minute de
  décrochage, notes, mois vides cités) ; chaque proposition est adressée à un agent ; j'arbitre en 48 heures.

### 13.7 Ce qui est emprunté au genre, et ce qui manque encore

| Référence | Emprunté | Manque encore |
| --- | --- | --- |
| Paradox | Chaîne de la ministre sur plusieurs mois ; détail concret de l'affaire (secteur tiré) ; marqueurs à échéance visibles | Plusieurs personnages à traits et loyauté (J2) ; sans E4, moins d'histoires « de la rue » |
| Democracy 4 | Voix des groupes qui disent pourquoi ils approuvent ou grincent ; E10 avec deux réponses concrètes | Groupes qui réagissent par leur propre mode d'action (K3) |
| Suzerain | Promesse d'E9 dont l'organisation se souvient ; concession d'E6 sur tout texte | Promesses qui vivent au-delà d'un décret (J2) |

**Critères de plaisir touchés** : P0a (tâches 1, 2, 3, 6, 8), P0b (tâches 5 et 7, défi de la semaine jouable au
mois 12), P8 (E10 promu, un rendez-vous par mois), P11 (registres séparés, équilibre global vérifié). Aucun seuil
changé.

### 13.7 bis Décisions sur J1-GX1 (`docs/experience/`, relais du manager)

1. **Brouillon du texte de juillet préparé en juin, E1 présenté après le dépôt de juillet : VALIDÉ.** L'atelier est
   gratuit chaque mois (design §17.5) : aucune règle nouvelle. Le gain est le plus fort de la démo pour P0a (premier
   choix vers 50 s, premier dépôt vers 4 min, contre 15 à 20 min). Conditions :
   - le brouillon n'engage rien : en juillet, le joueur peut le changer, le remplacer par l'autre texte ou ne rien
     déposer, sans coût ; « Ne rien préparer » reste au même rang en juin ;
   - aucun sens ni texte présélectionné, ordre selon la parité de la graine (revue J1-N-B2, N1) ;
   - la prévision de juin, périmée par la publication du 2e trimestre, est recalculée pendant l'avance du mois et
     l'ancienne reste visible en gris ;
   - le trait de la ministre colore son ton mais n'est **jamais affiché** (« prudente », « volontariste » : MV1) ;
   - E1 reste certain au mois 2 ; il passe après l'étape du dépôt, et son option « commander une étude » reste celle
     qui apprend les études.
2. **Brouillon du budget composé en septembre pour alléger octobre (friction 2) : VALIDÉ.** Même règle d'atelier
   gratuit. Conditions : octobre reste le sommet de l'année et garde la publication du 3e trimestre, la prévision
   recalculée, **le choix de l'hypothèse de croissance** (qui doit se faire sur la bande des conseillers du mois du
   dépôt, sinon le pari d'avril perd son sens) et le dépôt ; le brouillon de septembre affiche « prévision à refaire
   après la publication d'octobre » ; les demandes des groupes passent en novembre, ce qu'E6 fait déjà.
3. **Classement des dix frictions : GARDÉ.** Les frictions de P0a passent d'abord, à raison : P0a exige 5 testeurs
   sur 5, le seuil le plus serré. Leurs corrections sont réparties dans les 8 tâches du §13.5. Une précision : la
   friction 3 (février et mars vides) dépend aussi du §13.2 (E10 promu, voix à l'entrée en vigueur).
4. **Borne basse de P7c (55 min).** Avis pour `game-designer-equilibrage` : la passer au rang de signal. Un tutoriel
   plus court sert P0a ; il ne doit pas échouer à un critère pour cette raison.

Aucun de ces points ne dégrade P0 : pas de réserve bloquante expérience.

### 13.8 Changements à reporter

| Qui | Fichier | Changement |
| --- | --- | --- |
| `designer-evenements` | `content/evenements/demo/*.yaml`, `regles.yaml`, `docs/evenements/demo.md` §8 et §6 | Titres d'E4 et d'E2b ; E9 avant D1 ; E10 variante b et retour à a ; priorité d'E10 et coupe sans E4 ; liste fermée des secteurs d'E2 ; structure des voix G6 |
| `narrative-designer` | `content/textes/`, `content/i18n/fr/evenements/` | Registres du §13.4 : voix du jeu descriptive, voix partisanes en paires ; marqueur « Mise en cause en cours » ; forme courte du bandeau de D2 |
| `ux-designer` | `docs/ux/j1-parcours.md`, `j1-tutoriel.md`, `j1-chiffres.md`, `j1-carte-de-fin.md` §8, `j1-diffusion-perimetre.md` §4 | Parcours de J1-GX1 ; mention repliée sur téléphone ; ligne « ouverte à toutes les familles » sous les titres seulement ; défi de la semaine sur un fait de procédure dans la démo ; partie à modèle modifié hors classement, lien sans bilan |
| `architecte` | ADR 0010-A1, point 2 ; table des défauts du point 1 | Deux objectifs : les deux atteints, mois le plus tardif (confirmé) ; défi de la semaine de la démo en (b) ; défi 3 hors démo |
| `game-designer-systemes` | calendrier du texte ordinaire | Un rendez-vous en février et en mars (F3) |
| `neutralite` | revue hebdomadaire | Relire les adoucissements du §13.4 et l'équilibre global des voix ; départage du critère (a) sur 36 mois |
| `manager` | `docs/ROADMAP.md` (risque « démo sans mobilisation »), relais | Décision du §13.2 ; tâches du §13.5 ; reports au J1b |

**Verdict sur ces arbitrages : PLAN VALIDÉ.** Aucune réserve bloquante expérience aujourd'hui. Elle serait rendue sur
toute livraison qui retirerait de la démo la boucle jouable avant le 23 décembre sans repli, ou qui ferait reposer
le mois 12 sur un défi presque toujours perdu.
