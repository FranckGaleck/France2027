# Revue de neutralité : symétrie de l'humour des deux jeux de noms parodiques (J1-N6)

- Agent : neutralite (version du prompt 1), revue en lecture seule, tâche J1-N6
- Date : 2026-12-14, branche `j1-budget-2028` (commit 043304f)
- Relu : `docs/narration/j1-noms-de-partis.md` (J1-B6b), `docs/narration/j1-voix-ministre.md` (N13 à N15),
  `docs/modding/noms.md`
- Références : ADR 0006, points 15 à 19 ; revue précédente `revue-noms-ministre-j1.md` (N1 à N15)
- **Verdict global.**
  - **Jeu 1 (« le mot voisin »)** : choisissable après deux corrections de nom (N16, N17). En l'état, il porte deux
    réserves bloquantes.
  - **Jeu 2 (« Perpétuel(le) »)** : non choisissable en l'état. Il porte trois réserves bloquantes. Le défaut est
    dans le procédé lui-même : le même mot ajouté ne produit pas le même effet selon le mot de marque.
  - **N9 à N15** : appliquées. N14 est confirmée. Il reste trois réserves de forme (N24 à N26).
  - **Recommandation** : jeu 1, avec N16 à N19.

Critère appliqué. L'ADR 0006 (point 15) demande un degré d'humour **exactement le même** pour chaque camp. Dans un jeu
de noms parodiques, un nom flatteur n'est pas « plus neutre » : il **exempte une famille de la parodie**, et c'est
l'asymétrie la plus visible. Pour chaque nom, trois questions :
- **Cible** : le ressort vise-t-il le nom ou la marque, jamais les électeurs ni une valeur ?
- **Effet** : est-il comparable à celui des autres familles ?
- **Sens** : le nom sonne-t-il comme un éloge, ou comme une moquerie plus forte ?

## 1. Test de lecture à l'aveugle

J'ai relu les huit noms de chaque jeu sans la colonne « parti réel évoqué », en ne gardant que le sens courant du
mot.

- **Jeu 1.** Six noms se lisent comme un **dégonflement** : le mot de marque est remplacé par un voisin plus ordinaire.
  - Une action devient un sentiment : « Indignée ».
  - Une doctrine devient une carte d'adhérent : « Sociétaire ».
  - Une renaissance devient un renouvellement d'abonnement : « Renouvellement ».
  - La nation devient une forme géométrique : « Hexagonal ».
  - Un nom propre devient un nom commun : « Pays », « Variées ».

  Deux noms se lisent à l'inverse, comme un **éloge** : « Civiques » (le sens civique, une vertu) et « Écologues »
  (des scientifiques, donc une compétence).
- **Jeu 2.** Les noms se partagent selon la nature du mot de marque.
  - Si le mot désigne **une action ou une transition**, « perpétuel » veut dire « jamais achevé ». L'effet est une
    pique : « Insoumission », « Renaissance », « Rassemblement ».
  - Si le mot désigne **un état ou une valeur**, « perpétuel » veut dire « durable ». L'effet est un éloge :
    « Écologie », « République », « Souveraineté ».

  « Socialisme Perpétuel » se lit dans les deux sens, selon le camp du lecteur. Le procédé est le même pour tous,
  mais l'effet ne l'est pas. La limite reconnue par l'auteur (section 4 du document) est donc réelle, et
  structurelle.

## 2. Jeu 1 : « le mot voisin »

Règle que je propose d'écrire en tête du jeu (N18) : **le mot voisin est un cran plus ordinaire que le mot de
marque, sans mot péjoratif et sans mot de vertu ni de compétence.** Six noms sur huit la respectent déjà.

| Famille | Nom | Ressort | Effet | Verdict | Correction |
| --- | --- | --- | --- | --- | --- |
| gauche_radicale | La France Indignée | La marque « insoumise » devient « indignée » : une action devient un sentiment. | Dégonflement léger de l'image de marque. Il ne touche ni les électeurs ni un programme. C'est le niveau de référence (exemple de l'humain). | RAS | — |
| sociale_democratie | Parti Sociétaire | « Socialiste » devient « sociétaire » : une doctrine devient le statut d'adhérent d'une mutuelle. | Dégonflement comparable. Une seconde lecture existe, plus rare : les sociétaires de la Comédie-Française. Elle reste légère. | RAS | — |
| ecologistes | Les Écologues | « Écologistes » devient « écologues » : un militant devient un scientifique. | **Éloge de compétence** : le nom dit que la famille est celle des savants. Dans un jeu où l'on arbitre entre des hypothèses, c'est le défaut de « Équilibre Budgétaire » (N4). La famille échappe à la parodie. | **RÉSERVE BLOQUANTE (N16)** | Un voisin plus ordinaire. Suggestion : « Les Écologiques », où la marque devient une étiquette de produit. Sigle à choisir, sous réserve de `conformite`. |
| centre_liberal | Le Renouvellement | « Renaissance » devient « renouvellement » : une naissance devient une formalité. | Dégonflement comparable. | RAS | — |
| droite | Les Civiques | « Républicains » devient « civiques ». | **Éloge de vertu** : le sens civique, le devoir civique. Le nom dit que la famille est la plus responsable. La famille échappe à la parodie. | **RÉSERVE BLOQUANTE (N17)** | Un voisin du même champ, un cran plus ordinaire ou plus raide, sans vertu. Suggestion : « Les Constitutionnels » (le régime devient un texte juridique). Choix final : `narrative-designer` et `politologue`, selon N18. |
| droite_nationale | Rassemblement Hexagonal | « National » devient « hexagonal » : la nation devient une forme géométrique. | Dégonflement léger. **Contrairement au document**, « hexagonal » a un sens figuré légèrement péjoratif (« un débat très hexagonal », c'est-à-dire franco-français). C'est le même poids que « indignée » à l'autre bout de l'échiquier : la paire est symétrique. | RAS (humour), réserve de forme (N19) | Corriger la justification : « léger sens figuré (franco-français), du même poids qu'« indignée » ». Voir aussi la section 4 sur la proximité avec le nom réel. |
| souverainistes | Debout le Pays | « France » devient « Pays » : un nom propre devient un nom commun. | Dégonflement comparable, un peu plus faible que « Indignée ». L'écart reste dans le niveau 2. | RAS | — |
| divers | Listes Variées | « Diverses » devient « variées ». | Neutre. Ce n'est pas un camp. | RAS | — |

Après N16 et N17, les huit noms suivent la même opération (un mot remplacé), avec le même sens d'effet (un cran
plus ordinaire). Les deux extrêmes portent un dégonflement de poids égal (« Indignée », « Hexagonal »). Aucune
famille n'est flattée.

## 3. Jeu 2 : « Perpétuel(le) »

| Famille | Nom | Ressort | Effet | Verdict | Correction |
| --- | --- | --- | --- | --- | --- |
| gauche_radicale | Insoumission Perpétuelle | Une action rendue sans fin. | Pique sur l'image : une opposition éternelle. Ce n'est pas une contradiction logique. Le niveau 3 est tenu, et il vise la marque. | RAS | Garder. C'est le niveau de référence des autres noms. |
| sociale_democratie | Socialisme Perpétuel | Une doctrine rendue durable. | **Effet ambigu** : un slogan pour un partisan, un épouvantail pour un adversaire. L'effet dépend du camp du lecteur, pas du procédé. | réserve (N20) | Un mot d'action tiré de l'image de marque. Suggestion : « Refondation Perpétuelle » (la refondation toujours recommencée). À faire confirmer par `politologue`. |
| ecologistes | Écologie Perpétuelle | Une valeur rendue durable. | **Éloge** : c'est presque la définition du développement durable, donc la valeur de la famille, validée. Aucune pique. | **RÉSERVE BLOQUANTE (N21)** | Un mot d'action ou de transition. Suggestion : « Transition Perpétuelle » (la transition jamais achevée), qui est le mot de marque d'usage. |
| centre_liberal | Renaissance Perpétuelle | Une naissance qui ne s'arrête pas. | Pique comparable à « Insoumission ». C'est toutefois le seul nom du jeu qui **reprend en entier le nom réel**, ce qui le rend plus reconnaissable que les autres (avis de `conformite`). | réserve (N22) | Revenir à l'exemple de l'humain, « Renouveau Perpétuel » : l'effet est le même, et la reprise n'est plus intégrale. Le risque d'homonymie avec « Renouveau français » relève de `conformite`. |
| droite | République Perpétuelle | Le régime rendu perpétuel. | **Éloge, et appropriation d'un bien commun** : on lit une devise constitutionnelle. La famille reçoit le nom du régime lui-même, sans pique. | **RÉSERVE BLOQUANTE (N21)** | Un mot d'action tiré de l'image de marque. Suggestion : « Redressement Perpétuel ». `politologue` vérifie qu'aucune autre famille ne porte ce mot dans l'usage, et `conformite` vérifie les homonymies historiques. |
| droite_nationale | Rassemblement Perpétuel | Un rassemblement qui ne finit pas. | Pique légère, comparable. | RAS | Garder. Le point « Perpetual Rally » relève de `conformite`. |
| souverainistes | Souveraineté Perpétuelle | **Exception** : le mot n'est pas tiré du nom réel, c'est la valeur de la famille. | **Éloge doctrinal** : « la souveraineté est la puissance absolue et perpétuelle » est une définition classique de la souveraineté. Le nom valide la valeur au lieu de viser la marque. L'exception est aussi incohérente : « Debout » est écarté ici à cause de « Debout ! », mais il est gardé au jeu 1 (« Debout le Pays »). | **RÉSERVE BLOQUANTE (N21)** | Supprimer l'exception et reprendre le mot de marque du nom réel. Suggestion : « Station Debout Perpétuelle ». Repli : « Sortie Perpétuelle ». Le contrôle de « Debout ! » s'applique alors aux deux jeux de la même façon. |
| divers | Divers Perpétuels | Un libellé rendu durable. | Neutre, sans camp. | RAS | — |

Le jeu 2 ne devient symétrique qu'en changeant sa règle (N23) : **le mot porteur est un mot d'action ou de
transition, que le parti emploie pour lui-même (dans son nom ou dans son vocabulaire récurrent) ; « Perpétuel » en
fait un chantier sans fin.** Avec cette règle, quatre noms sur sept familles changent. C'est presque un nouveau jeu,
qu'il faudrait relire de nouveau.

## 4. Points de `conformite` qui touchent la symétrie

- **Proximité avec le nom réel, au jeu 1.** « Rassemblement Hexagonal » n'est pas plus proche de son modèle que les
  autres noms. « La France Indignée » garde deux mots sur trois et la structure exacte, et ses initiales redonnent le
  sigle réel. « Debout le Pays » garde aussi deux mots sur trois. La proximité est donc **uniforme**, et c'est le
  procédé du jeu. **Si `conformite` exige plus de distance, la règle doit s'appliquer aux huit noms à la fois.**
  Éloigner seulement la droite nationale la rendrait moins identifiable que les autres familles. Ce serait un
  traitement différent pour un seul camp (réserve N19, partie 2).
- **Proximité avec le nom réel, au jeu 2.** « Renaissance Perpétuelle » est bien un cas à part : c'est le seul nom
  qui reprend le nom réel en entier. N22 corrige ce point sans toucher à l'effet.
- **Colonne « parti réel évoqué ».** Elle reste hors de tout fichier livré, comme le document le prévoit déjà
  (section 1). La table de correspondance du calibrage, dans `pipeline/`, est une autre chose : elle est publique,
  sourcée, et ne se déduit jamais du nom affiché. Aucune réserve.
- **Hors neutralité, relais à `conformite`.** Dans les crédits (ADR 0006, point 19), la mention « toute ressemblance
  est fortuite » contredit des noms faits pour être identifiables.

## 5. Vérification des corrections N9 à N15

| Correction | Où | Verdict | Remarque |
| --- | --- | --- | --- |
| N9 | Phrase `sociale_democratie` | OK | La phrase nomme une mesure (« étendre la négociation collective »). Formulation à faire valider par `politologue`, comme prévu. |
| N10 | `centre_liberal`, `droite` | OK | « Baisser », « réduire la réglementation », « réduire la dépense publique » : aucun verbe de valeur. |
| N11 | `droite_nationale` | OK | La mesure est nommée avec la même précision que celle des autres familles. |
| N12 | Anglais | OK | La traduction « reserving some benefits for nationals » suit mieux le français que ma suggestion. Seule réserve, de forme : les constructions anglaises varient (« proposes to… », « proposes funding… », « proposes lower taxes… »). Voir N24. |
| Phrases, en-tête | Section 2 du document | réserve de forme (N24) | Le document dit que « les verbes de mesure sont les mêmes pour toutes les familles ». C'est inexact : on trouve aussi « orienter » (`ecologistes`) et « renégocier ou quitter » (`souverainistes`). Les verbes sont descriptifs, mais l'affirmation est à corriger. |
| N13 | `ministre.atelier.mesure` | OK, avec une condition (N25) | La même phrase sert pour un gain et pour une perte, avec un emplacement signé. Condition : le segment « qui change le plus » doit être choisi sur la **valeur absolue** de la variation. Sinon, la sélection favorise un sens. |
| N14 | `reco_aussi_echouee`, `reco_aussi_tenue` | **OK, choix confirmé** | Les conditions sont maintenant `{reco_suivie: faux, reco_tenue: faux}` et `{reco_suivie: faux, reco_tenue: vrai}`. Les quatre cas où le joueur n'a pas suivi la recommandation (sa propre hypothèse tenue ou non, la recommandation tenue ou non) sont tous couverts, par l'un ou l'autre fragment. Les deux textes sont identiques, sauf la négation. Retirer `hypothese_tenue: faux` était nécessaire : avec cette condition, l'information n'était donnée qu'au joueur qui avait échoué. Le renommage en `hypothese_reco` lève l'ambiguïté. Condition (N25) : `reco_tenue` doit être calculé **par la même règle** que `hypothese_tenue` (croissance publiée comparée au seuil de l'hypothèse), sans simulation séparée. |
| N15 | `ministre.vote.article_49_3` | OK (neutralité) | Le Premier ministre engage la responsabilité, et la ministre décrit. J'accepte la référence d'article dans le texte : c'est une référence de droit, pas une valeur de jeu. Relais à `institutions-fr` (N26) : « le texte est adopté si elle ne l'est pas » se rattache grammaticalement à « déposée ». Or le texte est aussi adopté si une motion est déposée puis rejetée. Formulation suggérée : « le texte est considéré comme adopté si aucune motion de censure n'est adoptée ». |
| `docs/modding/noms.md` | Conseils de la section 5 | RAS | La règle « même registre pour toutes les familles » est conforme. Un mod reste signalé « non officiel ». |

## 6. Recommandation

**Le jeu 1 est le plus symétrique.** Son procédé produit le même sens d'effet (un cran plus ordinaire) pour six
familles sur huit. Les deux écarts sont des mots flatteurs, qui se remplacent un par un (N16, N17) sans changer la
règle. Les deux extrêmes y reçoivent des dégonflements de poids égal.

**Le jeu 2 n'est pas symétrique par construction.** « Perpétuel » flatte un mot de valeur et pique un mot d'action.
Il faut une nouvelle règle (N23) et quatre noms nouveaux, puis une nouvelle relecture. En l'état, trois familles
(écologistes, droite, souverainistes) échappent à la parodie et deux (gauche radicale, centre libéral) la portent
pleinement.

Je ne demande pas de baisser ni de monter l'humour d'un camp en particulier. Je demande la même opération, avec le
même sens d'effet, pour tous.

## 7. Corrections

1. **N16 (bloquante, jeu 1).** Remplacer « Les Écologues » par un voisin plus ordinaire, sans idée de compétence.
   Suggestion : « Les Écologiques ».
2. **N17 (bloquante, jeu 1).** Remplacer « Les Civiques » par un voisin sans idée de vertu. Suggestion : « Les
   Constitutionnels ».
3. **N18 (jeu 1).** Écrire la règle en tête du jeu : « le mot voisin est un cran plus ordinaire que le mot de marque,
   sans mot péjoratif et sans mot de vertu ni de compétence ». Relire les noms de remplacement avec elle.
4. **N19 (jeu 1).**
   - Corriger la justification de « hexagonal » : ce mot a un léger sens figuré, du même poids que « indignée ».
   - Toute mise à distance demandée par `conformite` s'applique aux huit noms ensemble, jamais à un seul.
5. **N20 (jeu 2).** Remplacer « Socialisme Perpétuel », dont l'effet est ambigu. Suggestion : « Refondation
   Perpétuelle ».
6. **N21 (bloquantes, jeu 2).** Remplacer les trois éloges :
   - « Écologie Perpétuelle » par « Transition Perpétuelle » ;
   - « République Perpétuelle » par « Redressement Perpétuel » ;
   - « Souveraineté Perpétuelle » par « Station Debout Perpétuelle » (repli : « Sortie Perpétuelle »).

   Supprimer l'exception des souverainistes.
7. **N22 (jeu 2).** Remplacer « Renaissance Perpétuelle » par « Renouveau Perpétuel », l'exemple de l'humain.
8. **N23 (jeu 2).** Récrire la règle : le mot porteur est un mot d'action ou de transition que le parti emploie pour
   lui-même. Faire confirmer chaque mot par `politologue`, puis relire de nouveau le jeu 2.
9. **N24 (phrases, forme).**
   - Corriger la phrase « les verbes de mesure sont les mêmes pour toutes les familles ». Proposition : « les verbes
     sont descriptifs et sans valeur ».
   - Harmoniser les constructions anglaises : « proposes + -ing » partout.
10. **N25 (ministre, implémentation).**
    - Choisir le segment d'`atelier.mesure` sur la valeur absolue de la variation.
    - Calculer `reco_tenue` avec la même fonction que `hypothese_tenue`.
    - Ajouter ces deux points aux tests de `qa`.
11. **N26 (relais, hors neutralité).** `institutions-fr` reformule la fin de `ministre.vote.article_49_3`.

Les suggestions de nom sont des exemples qui respectent la règle. Le choix final revient à `narrative-designer`,
avec le contrôle d'usage de `politologue` et le contrôle d'homonymie et de sigle de `conformite`.
