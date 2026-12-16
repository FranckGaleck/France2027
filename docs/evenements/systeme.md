# Système d'événements : spécification du socle

- Auteur : `designer-evenements` (version du prompt 1), tâche J1-EV1, 2026-12-14. Statut : **proposition**.
- Lecteurs : `dev-moteur` (implémentation), `architecte` (contrats, amendement d'A4a), `devops` (schéma et
  contrôle), `dev-interface` (carte d'événement, marqueurs, bandeau), `narrative-designer` (textes), `neutralite`
  (relecture), `qa` (tests), `game-designer-systemes` et `game-designer-equilibrage` (paramètres).
- Cadrage : `docs/spec/design-annexes/j1-perimetre-demo.md`, §11 (directeur de jeu, J1-DJ3) et §10.1.
- Références : ADR 0003 (A4a, points 4, 5, 8, 10, 13, 15), ADR 0008 (points 3 et 6), design §6.4 et §17,
  POL-001, POL-003, POL-004, JEU-001.
- Contenu de la démo : `content/evenements/demo/` (structure des dix événements) et `docs/evenements/demo.md`
  (graphes, fréquences, symétrie, textes demandés).
- Schéma proposé : `docs/evenements/evenement.schema.json`, à placer dans `schemas/` par `devops`.
- Paramètres proposés : `params/jeu/propositions/evenements.yaml` (voir §15.3 pour l'emplacement).
- **Mise à jour J1-EV2 (2026-12-14)** : corrections de la revue de neutralité J1-N8
  (`docs/neutralite/revue-evenements-demo-j1.md` : EV1, EV3, EV4, EV5, EV8, §8) et alignement sur le contrat du
  socle, **ADR 0003, amendement A5**, et `docs/DATA_CONTRACTS.md`, section « Socle des cartes ». A5 fait foi en
  cas d'écart : une seule machine sert les événements et les décrets (les « cartes », section 19 `cartes`), la
  commande est `ChoisirOption { carte, occurrence, option }`, chaque carte porte `categorie` et `statu_quo`, les
  capacités sont déclarées dans `regles.yaml`.
- **Mise à jour J1-EV3 (2026-12-15)** : arbitrages du directeur de jeu (J1-DJ5, annexe `j1-perimetre-demo.md` §13) et
  demandes de `narrative-designer` (J1-N10). Ajouts : fait `levier.expose` (§4.2) ; **faits datés** relus au mois de
  leur déclenchement pour une carte reportée (§6.1) ; option `exige_perimetre` et jusqu'à 6 options dans le fichier
  (§3) ; capacités `regle.revision_hypothese`, `publication.solde_annuel` et champ `capacites_demo_interne` (§4.3) ;
  sources nouvelles (§5) ; catégorie `crise` et occasion `crise.<id>.corps` (§11.4) ; **un catalogue par carte**
  (§11.4) ; **voix G6** à l'entrée en vigueur d'une mesure, sans choix ni effet (§17) ; besoins B16 à B23 (§13).

## 1. Objet et règles

Le socle sert tout événement à choix : ceux de la démo, ceux du J2 (80 à 120), et les cartes de décret, qui ont
la même forme (déclencheur, options, prix, choix journalisé) et peuvent le réutiliser (§16, question 1).

Six règles, qui viennent du cadrage (§11.1) et deviennent des contraintes du format :

1. **Aucun effet hors du moteur.** Une option agit par une commande existante, par une ressource de jeu
   (`params/jeu/`) ou par un mécanisme couvert par une fiche validée. Une option sans effet calculable porte
   `recit: true` et l'écran la présente comme un choix de récit. Le vocabulaire des effets est fermé (§7.4).
2. **Déclencheur public.** Une condition ne lit que la vue publique, par un vocabulaire fermé de faits (§4).
   Un tirage vient du flux `evenements`, par tirage indexé (§10). Chaque événement répétable a un délai minimal.
3. **Symétrie.** Chaque événement déclare `miroir`, `deux_sens_dans_l_evenement` ou `independance`, avec sa
   justification. Le vocabulaire ne contient **aucun** fait sur la famille, la voie, l'arbre ou le sens d'une
   mesure ; un fait de publication n'accepte que `sens: les_deux`. Ces lectures sont donc impossibles par
   construction, et le schéma le vérifie.
4. **Rythme.** Au plus `jeu.evenements.max_par_mois` événements à choix par mois, décrets, crises et pauses de
   calendrier exclus, avec un ordre de priorité et une règle de report (§6).
5. **Coût visible.** Chaque option a son bandeau, calculé par `Partie::prix`, la seule fonction de coût. Aucune
   option n'est présélectionnée. Chaque événement a une option sans coût, ou une option de repli (§7.3).
6. **Aucun nombre dans un événement.** Toute valeur (probabilité, délai, coût, seuil, fenêtre) est un
   identifiant de `params/jeu/`. Le contrôle du §14 refuse un nombre dans un fichier d'événement.

## 2. Cycle d'un événement

```
           pas k → k+1 (étape 12 bis)                         indice k+1 (le joueur joue)
 ┌──────────────────────────────────────────────┐   ┌────────────────────────────────────────────┐
 │ VueEvenements ← vue publique de l'état        │   │ pause « evenement »                         │
 │ candidats ← reportés + suites échues          │   │ carte : titre, corps, options, bandeaux     │
 │            + déclencheurs vrais (et tirés)    │──▶│ commande ChoisirOption{e, occurrence, o}    │
 │ tri : reportés, priorité, id, objet           │   │   → prix contrôlé, journalisé, refus éventuel│
 │ affiché ← premier ; autres → reportés ou tombés│   │ avancer_mois refusé tant qu'aucun choix     │
 └──────────────────────────────────────────────┘   └────────────────────────────────────────────┘
                                                                     │
           pas k+1 → k+2 (étape 2, commandes validées)               ▼
           débit du prix ; effets dans l'ordre déclaré ; suites programmées ; marqueurs ouverts
```

## 3. Format d'un fichier d'événement

Un fichier par événement, `content/evenements/<ensemble>/<id>_<nom>.yaml`, validé par la définition
`evenement` du schéma. Un fichier `regles.yaml` par ensemble porte le plafond, les priorités et le coupe-circuit
(définition `regles`).

| Champ | Contenu | Règle |
| --- | --- | --- |
| `format`, `version_format` | `france2027.evenement`, 1 | — |
| `id` | `e2`, `e2b`, `e4_k3`… | ASCII minuscule : segment de clé de traduction (ADR 0008, 1.2) et id de `Cle::Evenement` |
| `etiquette` | `E2`… | Nom de travail du cadrage, jamais affiché |
| `statut`, `valide_par` | `proposition`, `relu_neutralite`, `valide` | `valide` seulement après la relecture de `neutralite` |
| `chaine` | `ministre`, `mobilisation`… | Regroupe les nœuds d'une chaîne (graphes, télémétrie) |
| `intention` | Phrase | Ce que l'événement apporte au jeu |
| `entree` | `exige`, `facultatif` | Capacités du périmètre lues **une fois à la création** (§4.3) : un événement dont une exigence manque n'existe pas dans la partie |
| `declencheur` | `type`, `condition`, `probabilite`, `cle_tirage`, `occurrences`, `objet`, `delai_min_mois`, `report` | §4, §6 et §10 |
| `issues` | `cle_tirage`, `liste` d'issues avec leur probabilité (paramètre ou `complement`) | Issue tirée au déclenchement ; les options filtrent par `si_issue` (§8.2) |
| `contexte` | Liste `{nom, type, source, genre_entite?, valeurs?, cle_tirage?}` | Grandeurs copiées dans l'instance au déclenchement (§5) ; servent aux textes et aux options |
| `textes` | `titre`, `corps.occasion`, `corps.variables`, `emplacements`, `simplification_de_jeu?` | Clés et occasions seulement (§11.4) |
| `options` | 1 à 4 options disponibles à la fois ; jusqu'à 6 dans le fichier quand des variantes s'excluent par `disponible_si` (E10, variantes b et a) | §7 |
| `ordre_options` | `fixe` ou `parite_graine` | §7.5 |
| `symetrie` | `type`, `miroir?`, `justification` | Règle 3 |
| `emprunt_au_genre` | Phrase | Référence Paradox, Democracy 4 ou Suzerain |
| `lecture_publique` | Liste | Ce que l'événement lit, pour la relecture de `neutralite` |
| `limites`, `questions` | Listes | Simplifications et points ouverts |

Une option :

| Champ | Contenu |
| --- | --- |
| `id`, `texte` | Identifiant ASCII ; clé `evenements.<e>.options.<o>` |
| `cle_ordre` | Clé ASCII pour `parite_graine` |
| `si_issue` | Issues pour lesquelles l'option existe |
| `disponible_si` | Condition (§4) : l'option est **absente**, pas grisée, si elle est fausse (pas de faux choix) |
| `exige_perimetre` | Capacité, déclarée `facultatif` par la carte, sans laquelle l'option est absente de la partie (J1-EV3 : révision de l'hypothèse en E12) |
| `cout` | `{}`, `{capital_politique: <param>}`, `{capital_politique: {fonction, plafond}}`, `{ordinaire: true}` |
| `repli` | Option de repli (§7.3) |
| `effets` | Liste ordonnée d'effets du vocabulaire fermé (§7.4) |
| `suites` | Suites programmées (§8) |
| `recit` | `true` pour un choix de récit, présenté comme tel |

Le nombre d'options va de 2 à 4, sauf un événement dont aucun choix ne change rien : il garde une seule option
(« Nommer » en E3, « Prendre acte » d'une enquête sans suite en E2c). C'est la règle « aucun faux choix » du
cadrage.

## 4. Déclencheurs : la vue publique, par un vocabulaire fermé

### 4.1 Types de déclencheur

| `type` | Évaluation à l'étape 12 bis |
| --- | --- |
| `calendrier`, `etat` | La condition est vraie |
| `tirage_mensuel` | La condition est vraie, puis `u(cle_tirage, mois) < probabilite` |
| `tirage_par_objet` | Pour chaque objet qui rend la condition vraie : `u(cle_tirage avec l'id de l'objet, mois) < probabilite` |
| `suite` | Jamais seul : l'événement n'arrive que par la suite d'un autre (§8), et sa condition éventuelle est relue à l'échéance |

`occurrences` : `une_par_partie`, `une_par_objet` (une par mesure, texte, décret ou occurrence amont, avec
`objet`) ou `repetable` (avec `delai_min_mois`, compté entre deux **affichages**). Un `delai_min_mois` peut aussi
borner `une_par_objet` (E4 : une par mesure, et au moins trois mois entre deux mobilisations).

### 4.2 Faits publics

Chaque fait est une fonction du moteur de signature `fn(&VueEvenements, &Args) -> Vec<Objet>` (vide si faux ;
un objet par mesure, texte, publication ou décret qui le rend vrai). Les combinateurs sont `tous`, `un_de`,
`non`. Pour `non`, le résultat est vrai sans objet.

| Fait | Arguments | Ce qu'il lit | Origine |
| --- | --- | --- | --- |
| `calendrier.indice` | `min`, `max` (paramètres) | Indice du mois qui va s'afficher | `Etat.mois` |
| `calendrier.mois_resultats` | — | Mois de publication trimestrielle | Calendrier (A4a) |
| `calendrier.premiere_publication` | — | Premier mois de publication de la partie | Calendrier, `publications` |
| `calendrier.mois_vote_budgetaire` | — | Mois de `jeu.calendrier.texte_budgetaire_mois_vote` | `reglages` |
| `calendrier.avant_decret` | `decret`, `mois_avant` | Le décret tombe dans `mois_avant` mois | `reglages`, section `decrets` |
| `publication.hors_bande` | `indicateur`, `sens: les_deux`, `territoire?` | La valeur publiée ce mois sort de la bande **affichée juste avant la publication** (§10.1, décision 6 : signal `indicateur_hors_bande`) | `publications` (y⁽¹⁾ et ê du 3e mois, JEU-001) |
| `texte.depose_ce_mois` | `nature` | Un texte de cette nature a été déposé au pas qui s'achève | `parlement` |
| `texte.en_examen` | `nature` | Un texte de cette nature est dans la file, non adopté | `parlement` |
| `texte.premier_mois_examen` | `nature`, `avec_groupe_rallie` | Premier mois d'examen d'un texte ; objet : le texte | `parlement`, ralliements (POL-003) |
| `mesure.entree_en_vigueur` | `nature`, `rejet_prevu_min` | Une mesure entre en vigueur ce mois, et sa dernière composante R (§4.4) atteint le seuil ; objet : la mesure | `historique`, prix journalisés |
| `hypothese.deposee`, `hypothese.niveau`, `hypothese.resolue` | `niveau`, `tenue`, `recommandation_ecartee` | État de l'hypothèse de croissance (design §17.6) | Section de la règle §17.6 |
| `ministre.en_poste`, `ministre.a_recommande` | — | Ministre en poste ; la ministre en poste est celle qui a recommandé l'hypothèse au dépôt | Section de la règle §17.6 |
| `marqueur.actif` | `marqueur` | Un marqueur est ouvert (§9) | Section `evenements` |
| `crise.k3.appel` | — | Une base a appelé à mobiliser ce mois (observation rangée par POL-004) ; objet : l'appel | Section `crises` |
| `evenement.survenu`, `evenement.option_choisie` | `evenement`, `option` | Historique des événements de la partie | Section `evenements` |
| `decret.ouvert` | `decret` | Le décret existe dans le périmètre de la partie | `reglages` (périmètre) |
| `noeud.debloque` | `noeud` | Nœud débloqué | `arbres` |
| `levier.expose` | `levier` | Le levier est exposé dans le périmètre de la partie (champ `expose` de `params/jeu/perimetre/leviers.yaml`). Statique, lu à la création, comme une capacité ; sert aux variantes d'options (E10) | périmètre (J1-EV3) |

**Faits datés** (J1-EV3). `calendrier.mois_resultats`, `calendrier.premiere_publication` et `publication.hors_bande` sont
vrais au mois d'une publication seulement. Pour une carte **reportée** (§6.1, point 3a), ils sont relus **au mois de
son déclenchement** : la publication qui l'a déclenchée reste la sienne. Les autres faits (état de la ministre,
textes, marqueurs, calendrier par indice) sont relus au mois courant. Sans cette règle, une carte de conjoncture
reportée tomberait toujours, puisque le mois suivant n'est pas un mois de résultats : E7, E8 et E10 ne pourraient
jamais glisser vers février, mars ou mai, les mois creux de la friction 3.

**Ce que le vocabulaire ne contient pas, et ne contiendra pas sans revue de `neutralite`** : la famille du
joueur, la voie, l'arbre d'origine d'un instrument, le sens d'une mesure ou d'un levier, le monde caché, toute
variable réelle non publiée (popularité réelle, rejet réel `J_s`, seuil `σ*`). Un fait nouveau demande une ligne
de ce tableau, sa fonction dans le moteur, et la relecture de `neutralite`.

### 4.3 Capacités du périmètre (`entree`)

Déclarées par le champ `capacites` de `regles.yaml`, recopié dans `evenements.json` (A5, point 9). Lues une fois,
à la création de la partie ; le moteur refuse une capacité qu'il ne sert pas, et `crise.k3` avec
`crise.k3_absente`. Elles ne changent pas en cours de partie : elles ne dépendent ni de la graine, ni de la
famille. Une carte dont une exigence n'est pas déclarée n'existe pas dans la partie. Liste fermée dans le schéma (`capacite_perimetre`) : `socle.evenements`,
`personnage.ministre_comptes_publics`, `regle.hypothese_croissance`, `regle.engagement`,
`regle.contrepartie_engagement`, `crise.k3`, `crise.k3_absente`, `fiche.jeu_mobilisation_scenarisee`,
`affichage.rejet_prevu` (R montrable : réserve P1-d de POL-001 levée ; exigée par e4, revue J1-N8, EV1),
`ralliement.positions_groupes`, `parlement.amendement`, `decret.d1`, `decret.d2`, `noeud.c7`,
`carte.emploi_par_territoire`, `publication.recettes_publiques`, `publication.prime_de_risque`,
`prevision.risque_k1`, `atelier.retrait`, et depuis J1-EV3 `regle.revision_hypothese` (révision de l'hypothèse en
mars au prix du mois, si la fiche `JEU-` de l'hypothèse la définit) et `publication.solde_annuel` (solde public de
l'année close et sa bande, E11).

**Démo interne** (J1-DJ5, §13.2, point 2). `regles.yaml` porte aussi `capacites_demo_interne` : capacités **ajoutées**
pour le seul paquet de la démo interne (aujourd'hui `affichage.rejet_prevu` et `fiche.jeu_mobilisation_scenarisee`,
pour E4 scénarisée avec la mention « réserve P1 »). Le constructeur (`data-engineer`) produit deux paquets ; le
paquet public n'en contient jamais aucune tant que ni K3 ni la levée de P1-d ne sont acquises au 15 février 2027.

Une capacité `facultatif` absente retire seulement les options, contextes ou branches qui en dépendent.

### 4.4 La composante R d'une mesure

E4 lit la composante de rejet prévu R (POL-001 : médiane sur les 30 membres de la perte perçue moyenne, avant
conversion). Le moteur la garde **avec la mesure**, au dépôt, et la remplace à chaque recalcul du texte
(concession acceptée, amendement). `Prix` porte aujourd'hui le rejet prévu converti en points : il faut garder
aussi R avant conversion (besoin B4, §13). Un texte budgétaire non déposé est une mesure comme une autre (design
§6.1) : il a son R, et il entre en vigueur au 1er janvier.

## 5. Contexte d'une instance

Au déclenchement, le moteur copie dans l'instance les grandeurs déclarées par `contexte`. L'instance est figée :
une sauvegarde rechargée affiche les mêmes chiffres. Les sources sont une liste fermée (`source_contexte` du
schéma) ; chacune est une lecture publique. Les principales :

| Source | Valeur |
| --- | --- |
| `prevision.solde_public.mediane`, `.bande_basse`, `.bande_haute` | Solde public prévu de l'année, base de référence (conseillers) ; bornes en deux valeurs (J1-EV3, demande de `narrative-designer`) |
| `scenario.trajectoire_solde`, `ecart.trajectoire_solde` | Trajectoire de référence du scénario, et l'écart |
| `publication.valeur`, `.bande_basse`, `.bande_haute`, `.ecart`, `.sens`, `.indicateur`, `.territoire`, `.composante_principale` | Publication hors bande, bande affichée avant, écart au bord, sens, territoire le plus écarté (écart normalisé en valeur absolue, design §17.4), composante de la cascade qui pèse le plus en valeur absolue |
| `mesure.leviers`, `.rejet_prevu_points`, `.segments_au_dessus_de_la_moyenne`, `.mois_entree_en_vigueur` | La mesure en cause ; R converti comme dans le bandeau ; segments dont la perte perçue moyenne dépasse R (règle sans paramètre : « ceux qui perdent plus que la moyenne ») |
| `mesure.leviers_biais_affiche` | Leviers de la mesure exposés avec un biais affiché (`demo.levier.biais_affiche`, condition R1) : la carte d'E4 montre la ligne du biais, comme le bandeau du dépôt (revue J1-N8, EV4) |
| `seuil.mobilisation_points` | `jeu.evenements.mobilisation.seuil_rejet_prevu` converti dans l'échelle de la mesure (texte ou décret) |
| `k3.base`, `k3.forme`, `k3.mesure_principale` | Base qui appelle, forme liée à la base, mesure en vigueur dont l'impulsion publique sur la base est la plus forte |
| `ministre.*`, `hypothese.*` | État public de la règle §17.6 ; successeur tiré dans la réserve commune |
| `groupe.famille` | Famille du groupe tiré par `groupe.le_plus_distant` (attribut fixe du groupe, `content/partis.yaml` et bloc `divers`) ; jamais la famille du joueur ; sert aux seuls fragments (E6, J1-EV3) |
| `groupe.le_plus_distant`, `concession.*` | Groupe rallié le plus distant du texte ; égalité : tirage indexé uniforme parmi les groupes à égalité, triés par id ASCII (clé `e6/groupe`, revue J1-N8, EV8) ; levier et valeurs (POL-003) |
| `origine.<nom>` | Valeur `<nom>` du contexte de l'instance d'origine d'une suite, copiée sans nouveau tirage (A5, point 6) : `e2b` et `e2c` reprennent `origine.sujet` |
| `decret.id`, `decret.mois`, `decret.levier` | Décret visé, son mois, le levier qu'il règle |
| `negociation.partie_a`, `.partie_b`, `.demande_a`, `.demande_b` | Parties déclarées avec le décret, dans l'ordre de déclaration (pas un camp), et leurs demandes (énumération fermée, sourcée) ; une entrée par partie (J1-EV3, demande de `narrative-designer`) |
| `annee.solde_public.valeur`, `.bande_basse`, `.bande_haute`, `.position`, `.composante_principale`, `.trajectoire`, `.ecart_trajectoire` | Solde public de l'année close, à partir des quatre trimestres publiés ; bande des conseillers pour l'année, affichée avant la publication du 4e trimestre ; position (au-dessus, dans, au-dessous) ; composante principale de la cascade publique ; trajectoire de référence et écart (E11) |
| `hypothese.chance_depot`, `.recommandation`, `.mois_resolution` | Chance de réussite selon les conseillers au dépôt (1 − q) ; recommandation `suivie`, `ecartee` ou `sans_objet` (personne en poste qui n'a pas recommandé) ; mois de résolution (E12) |
| `publication.croissance.derniere_position` | Position de la dernière croissance trimestrielle publiée par rapport à la bande affichée avant sa publication (E12) |
| `perimetre.prevision_risque_k1` | `presentes` si la capacité `prevision.risque_k1` est déclarée, `absentes` sinon ; immédiate (E8) |
| `tirage.enumeration`, `tirage.issue` | Valeur tirée uniformément dans `valeurs`, ou issue tirée (§10) |
| `prevision.k1_conseillers` | Nombre de membres qui prévoient une tension sur la dette (fiche `FIN-` de K1) |

Les types sont ceux d'ADR 0008, point 3.3, plus `variable` (énumération qui ne sert qu'aux conditions des
fragments et aux `select`). Le moteur ne fournit jamais de texte ni de nombre formaté. Un genre d'entité `base`
(les sept bases de POL-004) est à ajouter à ADR 0008 (besoin A3).

## 6. Rythme, priorités et ordre de résolution

### 6.1 Étape 12 bis du pas mensuel

Nouvelle étape de `pas_mensuel` (A4a, point 8), après l'opinion et les ressources (étape 12), avant
`mois ← k+1`. Elle évalue les déclencheurs **pour l'indice k+1**, celui que le joueur va jouer.

1. Si k+1 est l'indice du bilan ou de fin (`jeu.calendrier.indice_bilan`, `jeu.calendrier.indice_fin`), ou si
   une défaite est déclarée au pas : aucune carte ; les candidates à `report: si_condition_tient` passent dans les
   reportées, les autres tombent (`fin: aucune_carte_aux_indices_de_bilan_et_de_fin`, A5, point 5). Aucune carte
   à l'indice 0. Les cartes de catégorie `decret` passent avant les événements et hors plafond (A5, point 5).
2. `vue ← vue_evenements(&Etat)` : seule fonction qui construit la vue des déclencheurs, dans `api::vue`, à côté
   de `contexte_prevision`. Elle ne lit jamais les sections 7 (`monde_cache`) et 10 (`economie`). Point de revue
   unique, comme A4a, point 4.
3. **Candidats**, dans cet ordre de constitution (l'ordre d'affichage vient au point 4) :
   - a. les **reportés** du mois précédent dont la condition tient encore (relue sur `vue`, les **faits datés** au
     mois du déclenchement, §4.2 ; **pas de nouveau tirage**) ; les autres tombent ;
   - b. les **suites échues** : délai atteint, ou tirage du mois réussi dans une fenêtre ouverte, et condition de
     la suite vraie ;
   - c. les **déclenchements** : chaque événement présent dans la partie, non bloqué par `occurrences` ni par
     `delai_min_mois`, dont la condition est vraie et, s'il y a lieu, dont le tirage réussit.
4. **Tri** : reportés d'abord, puis par rang dans `regles.priorites`, puis par `id` ASCII, puis par
   identifiant d'objet ASCII.
5. Les `max_par_mois` premiers sont **affichés** : instance créée, contexte copié, issue tirée, options
   disponibles calculées, pause `evenement` à l'indice k+1.
6. Les autres : `report: si_condition_tient` → liste des reportés ; `report: jamais` → tombés. Un reporté garde
   son tirage réussi et son objet.
7. Fermeture des marqueurs échus (§9) et application de leur effet à échéance.

Un reporté passe devant les déclenchements nouveaux : un événement attend au plus le temps qu'il faut pour
écouler les reportés plus prioritaires, ce qui borne l'attente sans paramètre.

### 6.2 Priorités de la démo

`e4, e4_k3, e2, e2b, e2c, e3, e1, e6, e7, e5, e10, e8, e9, e11, e12` (`content/evenements/demo/regles.yaml`). C'est
l'ordre du cadrage, avec E10 en priorité 2 (J1-DJ5, §13.2) et les rendez-vous de repli E11 et E12 en dernier ; les
nœuds d'une chaîne prennent le rang de leur racine. Les décrets, crises et pauses de calendrier
ne comptent pas dans le plafond.

### 6.3 Un choix par événement, avant d'avancer

Tant qu'une instance affichée n'a pas de choix journalisé, `avancer_mois` est refusé : nouveau motif de refus
`EVENEMENT_EN_ATTENTE` (ajout en fin de la liste d'A4a, point 10), avec l'id de l'événement. Aucune option par
défaut : c'est la règle « aucun choix présélectionné ». « Jusqu'au prochain événement » s'arrête sur la pause.

## 7. Les options : commande, prix, refus, effets

### 7.1 La commande

`Commande::ChoisirOption { carte: String, occurrence: u32, option: String }` (A5, point 4 : le champ s'appelle
`carte`, car il sert aussi aux décrets). `occurrence` est le numéro d'affichage de la carte dans la partie.
JSON : `{"type": "ChoisirOption", "carte": "e2", "occurrence": 4, "option": "soutenir"}`. L'ordre des refus et
les champs ajoutés à `Prix` (`option`, `engagement`, `repli`) sont ceux d'A5, point 4, qui fait foi.

Refus (motifs ajoutés en fin) : `EVENEMENT_INCONNU` (pas d'instance affichée avec cet id et cette occurrence),
`OPTION_INDISPONIBLE` (absente, ou exclue par `si_issue` ou `disponible_si`), `CHOIX_DEJA_FAIT`,
`RESSOURCE_INSUFFISANTE` (avec `date_possible: null` : un événement n'attend pas), `PARTIE_TERMINEE`. Une
option qui porte une commande ordinaire (dépôt d'un retrait) peut aussi rendre les refus de cette commande
(`HORS_CALENDRIER`, place manquante…).

### 7.2 Le prix

`Partie::prix(&ChoisirOption)` est la seule fonction de coût, comme pour toute commande. Le prix d'une option est
la somme :
- du coût propre de l'option (`cout.capital_politique`) : un paramètre, ou la fonction
  `conversion_rejet_prevu_mesure`, c'est-à-dire `entier_le_plus_proche(plafond × min(1, R / R_sat))`, la
  conversion de POL-001 avec un autre plafond ;
- du prix ordinaire de la commande que l'option porte (`cout.ordinaire`), calculé par `Partie::prix` sur cette
  commande. Exemple : le lot de nature `Retrait` de la mesure en cause.

Les options qui portent un lot sont prévues pendant l'avance du mois qui fait apparaître l'événement :
`previsions_a_preparer` les ajoute après les options de décret (A4a, point 9). À l'affichage, toutes les options
ont leur bandeau complet, comme une carte de décret.

Le bandeau d'une option qui ouvre un outil (atelier, études) dit « coûts ordinaires de l'atelier au dépôt » : le
choix est gratuit, et la commande ordinaire qui suivra aura son propre bandeau. Le bandeau d'un effet à échéance
(§9) montre le coût conditionnel et sa date (« si aucun texte n'est déposé avant ⟨mois⟩ : ⟨n⟩ »).

`appliquer` contrôle le prix contre les ressources projetées, range `CommandeValidee { commande, prix }` au
journal ; `pas_mensuel` débite exactement ce prix à l'étape 2. **Coût affiché = coût payé**, testé pour chaque
option de chaque événement de la démo.

### 7.3 Option sans coût et option de repli

Le joueur ne doit jamais rester bloqué devant un événement. Le schéma exige, pour chaque événement, une option à
`cout: {}` ou une option `repli: true` ; le chargeur le contrôle **par issue** (E2c). Si aucune option
disponible n'est payable, l'option de repli est proposée avec un coût ramené au capital disponible (débit
jusqu'au plancher), et le bandeau l'écrit. La règle est la même pour tout événement.

### 7.4 Vocabulaire des effets

| Effet | Ce que fait le moteur | Commande ou ressource | Couvert par |
| --- | --- | --- | --- |
| `aucun` | Rien (récit ou acte pris) | — | — |
| `interface.ouvrir_atelier` | Rien dans l'état. L'hôte ouvre l'atelier : `prerempli: mesure_en_cause` (valeurs de la mesure), `levier` ou `instrument` sélectionné **sans valeur préréglée**, `nature_suggeree` | Puis `Deposer` ordinaire | design §6.4 |
| `interface.ouvrir_etudes` | Rien dans l'état. L'hôte ouvre les études filtrées par `domaine_etude` | Puis `LancerEtude` ordinaire | JEU-001 |
| `commande.deposer_retrait` | Construit le lot `Retrait` de la mesure en cause (chaque paramètre revient à sa valeur d'avant la mesure ; un paramètre modifié depuis par une autre mesure est exclu, et l'écran le dit) et le dépose | `Deposer { lot: Retrait }` | design §6.1 (un retrait est une mesure) |
| `commande.accepter_concession`, `commande.refuser_concession`, `commande.contre_proposer` | Amende le texte en examen vers la position du groupe ; recalcule le soutien ; ou tire la réponse à une demi-concession | Commandes de ralliement de J1-C3 | POL-003 (phase C) |
| `commande.changer_hypothese` | Change l'hypothèse déposée vers la centrale et recalcule l'enjeu | Commande de la règle §17.6 | fiche `JEU-` de l'hypothèse |
| `etat.ministre.annoncer_depart`, `etat.ministre.nommer` | Départ annoncé ; nomination du successeur tiré, avec l'autre trait | État de la règle §17.6 | fiche `JEU-` de l'hypothèse ; §17.1 |
| `etat.marqueur.ouvrir`, `etat.marqueur.fermer` | Ouvre ou ferme un marqueur à échéance (§9) | Section `evenements` | ce document |
| `etat.engagement.creer` | Crée un engagement sur l'option d'un décret (§9.2) | Section `evenements` ; prix du décret | règle d'engagement (E9) |

Les effets d'une option s'appliquent à l'étape 2 du pas suivant, dans l'ordre déclaré, après le débit du prix.
Les effets `interface.*` sont rendus par l'hôte dès le choix journalisé ; ils ne changent pas l'état.

### 7.5 Ordre d'affichage des options

`fixe` : ordre du fichier. `parite_graine` : options à `cle_ordre` par ordre croissant de `cle_ordre` si la
graine est paire, décroissant sinon (règle de `juillet_2027.yaml`, clés ASCII, sans collation locale), puis les
options sans `cle_ordre` dans l'ordre du fichier. Sert quand deux options ont des directions opposées au même
rang (E9).

## 8. Suites, chaînes et issues

### 8.1 Suites

Une suite est programmée à l'application de l'option (étape 2) et rangée dans la section `evenements` :

| Forme | Échéance |
| --- | --- |
| `delai_mois: <param>` | L'événement est candidat (§6.1, 3b) à l'indice `mois du choix + délai`, si sa `condition` tient |
| `fenetre_mois`, `probabilite_mensuelle`, `cle_tirage` | Chaque mois de la fenêtre, tirage `u(cle, mois) < p` ; au premier succès, l'événement est candidat ; la fenêtre se ferme au succès ou à son terme |

Une suite ne relance jamais l'événement d'origine (pas de boucle) ; le chargeur refuse un cycle dans le graphe
des suites. Une suite candidate suit les règles de priorité et de report comme tout candidat.

### 8.2 Issues tirées

Un événement à `issues` tire son issue au moment de l'affichage (clé `cle_tirage`, mois d'affichage). Les
probabilités sont des paramètres ; la dernière peut être `complement`. Le chargeur vérifie que leur somme ne
dépasse pas 1 et qu'elle vaut 1 avec le complément. L'issue est copiée dans le contexte (variable `issue`).

## 9. Marqueurs à échéance et mémoire d'une promesse

### 9.1 Marqueurs

C'est la forme, sans bonus écrit, des « modificateurs temporaires visibles avec leur durée » de Paradox. Un
marqueur est un état du moteur : `{id, origine: (evenement, occurrence), debut, fin, objet?, a_echeance?}`. Il
n'a **aucun effet propre** : il ne fait que conditionner des suites (`marqueur.actif`) et, s'il a un
`a_echeance`, appliquer un coût commun à sa fin.

Marqueurs de la démo :

| Marqueur | Ouvert par | Durée | À l'échéance |
| --- | --- | --- | --- |
| `affaire_ouverte` | e2 `soutenir` | `jeu.evenements.ministre.fenetre_nouveaux_elements_mois` | Fermé ; « affaire close » dans « ce qui a changé » |
| `enquete_en_cours` | e2 ou e2b `enquete` | `jeu.evenements.ministre.delai_enquete_mois` | Fermé par e2c |
| `depart_annonce` | `remplacer` (e2, e2b, e2c) | `jeu.evenements.ministre.delai_depart_mois` | Fermé par e3 |
| `engagement_amendement` | e4 ou e4_k3 `amender` | `jeu.evenements.mobilisation.delai_amendement_mois` | Si aucun texte déposé ne **ramène la mesure sous le seuil** : coût de « tenir », débité dans la limite du plancher |
| `engagement` (§9.2) | e9 | Jusqu'au décret | Si l'option du décret diffère : coût de rupture, si une contrepartie est validée |

« Reculer sur la mesure » (règle corrigée après la revue J1-N8, EV3 ; JEU-002, équation 4) : un texte recule
sur la mesure s'il ramène des paramètres de la mesure vers leur valeur d'avant, sans la dépasser, **et** si le
rejet prévu R de la mesure ainsi amendée, recalculé par POL-001, passe **sous le seuil commun s**
(`jeu.evenements.mobilisation.seuil_rejet_prevu`, porté par le champ `seuil` de l'effet à échéance). Le texte doit
être **déposé** avant l'échéance ; son adoption n'est pas exigée. La règle ne lit ni le sens ni le levier : elle
vaut pour une hausse comme pour une baisse, et donne la même exigence à une mesure à un taux et à un barème. Un
pas minimal sur un seul paramètre ne suffit plus. Le bandeau d'un texte en préparation qui touche la mesure montre
« R de la mesure après ce texte : ⟨n⟩, seuil ⟨s⟩ » (besoin B13).

Affichage (`dev-interface`) : un panneau « Affaires et engagements en cours », sous le tableau de bord. Chaque
marqueur y figure avec son libellé, sa date de fin et, s'il y a lieu, ce qui se passe à l'échéance avec son coût.
Le marqueur `affaire_ouverte` (« Mise en cause en cours ») affiche aussi la probabilité mensuelle d'une nouvelle mise en cause : le risque est
lisible, comme le reste.

### 9.2 Engagements

Un engagement est un marqueur lié à un décret : `{decret, option_engagee, echeance: mois du décret, partie}`.
Au décret, le prix de chaque option de la carte inclut, pour toute option **différente** de l'option engagée, le
coût de rupture (`jeu.evenements.engagement.cout_rupture`), si la capacité `regle.contrepartie_engagement` est
présente. Le bandeau du décret le montre : « Rompre l'engagement pris en ⟨mois⟩ : ⟨n⟩ ». Tenir l'engagement ne
rapporte rien de plus que l'option elle-même, sinon la contrepartie. **J1-EV3 (J1-DJ5, §13.1)** : E9 exige désormais
`regle.contrepartie_engagement` ; sans contrepartie validée avant le 18 janvier 2027, E9 n'existe pas dans la partie
(pas de version « choix de récit »). Le coût de rupture s'applique donc toujours quand un engagement existe.

## 10. Tirages

### 10.1 Flux et clé

Tous les tirages du socle utilisent `tirage_indexe(graine, "evenements", &Cle::Evenement { id, mois })`
(A4a, point 5). La variante existe déjà dans `Cle` : la disposition de la clé ne change pas. `mois` est l'indice
d'affichage visé (k+1).

| Usage | `id` de la clé | Valeur consommée |
| --- | --- | --- |
| Déclenchement mensuel | `cle_tirage` de l'événement (`e2`, `e10`) | 1re uniforme |
| Déclenchement par objet | `e6` ; le moteur forme `e6/<id du texte>` (A5, point 6) | 1re uniforme |
| Départage des groupes à égalité (E6) | `e6/groupe`, suffixé par le moteur | Entier borné sur les groupes à égalité, triés par id ; consommé seulement en cas d'égalité |
| Suite dans une fenêtre | `cle_tirage` de la suite (`e2b`) | 1re uniforme |
| Issue | `e2c/issue` | 1re uniforme, comparée aux probabilités cumulées dans l'ordre de `liste` |
| Énumération (sujet) | `e2/sujet` | Entier borné `(x × n) >> 64` sur le 1er mot |
| Énumération (secteur, J1-EV3) | `e2/secteur` | Idem ; tiré à chaque occurrence d'E2, cité seulement pour le sujet `conflit_interets` |
| Successeur | `e3/successeur` | Entier borné sur la réserve commune triée par id |
| Réponse à une contre-proposition | `e6/reponse`, suffixé par le moteur | 1re uniforme |

Une clé appartient à une seule carte (A5, point 6). Un nœud de chaîne qui reprend une valeur de son origine la
copie par `origine.<nom>`, sans second tirage : le sujet de e2b et de e2c est celui de e2.

Uniformes : `uniforme_ouverte` d'A4a ; succès si `u < p`. Les identifiants d'objet (textes, mesures) sont des
chaînes stables attribuées par le moteur au dépôt (par exemple `t<indice de dépôt>_<rang>`), jamais des indices
de liste.

### 10.2 Propriétés

- **Indépendance des commandes.** Un tirage ne dépend que de la graine, de l'id et du mois. Le même monde,
  rejoué avec d'autres choix, donne la même mise en cause au même mois, si elle est éligible. Les parties se
  comparent, et le robot « statu quo » voit les mêmes tirages que le joueur.
- **Évaluer n'est pas consommer.** Évaluer ou non un tirage ne décale aucun autre tirage. Ajouter un événement ne
  change aucun tirage existant.
- **Un report ne retire pas.** Un événement reporté garde son tirage réussi : le report ne donne pas une seconde
  chance, ni une seconde malchance.
- **Une issue est tirée une fois**, à l'affichage. Recharger une sauvegarde ne la change pas.

## 11. État, données, sauvegarde, rejeu, textes

### 11.1 État

Une section `evenements` (structure postcard, vecteurs triés, sans `HashMap`), avec :
- `affiches` : instances affichées ce mois `{id, occurrence, objet?, contexte: Vec<(nom, Valeur)>, issue?,
  options_disponibles, choix?}` ;
- `reportes` : `{id, objet?, mois_premier_affichage_vise}` ;
- `suites` : `{evenement, origine, echeance? | (fenetre_debut, fenetre_fin, cle)}` ;
- `marqueurs` (§9) ;
- `historique` : `{id, occurrence, objet?, option}`, qui sert à `occurrences`, à `delai_min_mois`, au bilan et à
  la télémétrie ;
- l'état de la ministre et de l'hypothèse vivent dans la section que fixera la tâche §17.6 ; le socle les lit.

**Place dans `Etat`** (tranchée par A5, points 2 et 3) : la section 19, renommée `cartes`, porte les événements et
les décrets ; pas de section 22. La disposition reste la v2 sur la branche du J1. Les noms de champs ci-dessus
sont indicatifs : ceux d'A5, point 2, font foi (`affichees`, `reportees`, `suites`, `marqueurs`, `engagements`,
`historique`). Le contexte d'une instance est immédiat ou différé (A5, point 2) : une source `prevision.*` ou
`ecart.trajectoire_solde` se calcule à la lecture, et aucune condition ne la lit.

### 11.2 Données

`content/evenements/<ensemble>/*.yaml` est compilé par un constructeur de `pipeline/build/` en
`data/jeu/evenements.json`, qui entre dans `Donnees` et dans `empreinte_donnees`. Contrairement aux fragments
(ADR 0008, point 3.2), un événement change le jeu : une sauvegarde faite avec d'autres événements doit être
refusée (`PAQUET_DIFFERENT`). Les textes restent hors de l'empreinte (ADR 0008).

### 11.3 Sauvegarde et rejeu

L'affichage d'un événement est une fonction pure de l'état (étape 12 bis) ; le choix est une commande du
journal. `rejouer(journal)` reproduit donc la partie au bit près. Une sauvegarde faite pendant qu'un événement
attend son choix se recharge sur la même carte, avec les mêmes chiffres et la même issue.

### 11.4 Textes (ADR 0008, point 6)

Le fichier d'événement ne porte aucun texte. Les clés :

| Clé | Contenu | Où |
| --- | --- | --- |
| `evenements.<e>.titre` | Titre | `content/i18n/<langue>/evenements/<e>.yaml`, clé `titre` |
| `evenements.<e>.options.<o>` | Libellé de l'option | idem, clé `options.<o>` |
| `evenements.<e>.simplification` | Phrase « simplification de jeu » de « Pourquoi ce chiffre ? » | idem, clé `simplification` |
| `evenements.marqueurs.<m>.libelle`, `.echeance` | Panneau des affaires et engagements | `content/i18n/<langue>/evenements/marqueurs.yaml` |
| `evenements.commun.*` | Mentions communes : « choix de récit », « coûts ordinaires de l'atelier », coût de repli, option absente faute de nœud, rappel d'engagement | `content/i18n/<langue>/evenements/commun.yaml` |
| occasion `evenement.<e>.corps` | Corps : fragments à conditions sur les `variables` du contexte, tirés par `choisir_fragments` | définitions dans `content/textes/evenements.yaml`, textes dans `content/i18n/<langue>/textes/evenements.yaml` |
| occasion `crise.<k>.corps` | Corps d'une crise (K1) : même règle, produite par `occasions_texte` depuis la section 20, ou par une carte de catégorie `crise` | `content/textes/crises.yaml`, `content/i18n/<langue>/textes/crises.yaml` |
| occasion `voix.<regle>` | Les deux voix G6 d'une entrée en vigueur (§17) | `content/textes/` (fichier de `narrative-designer`, J1-N11) |

**Nommage des catalogues : un fichier par carte (tranché en J1-EV3).** La clé `evenements.<e>.titre` vit dans
`content/i18n/<langue>/evenements/<e>.yaml`, sous la clé `titre` : le chemin du fichier donne les deux premiers
segments de la clé. C'est la forme qu'a retenue `narrative-designer` (J1-N10), et c'est exactement le point 1.1
d'ADR 0008 (`evenements/<domaine>.yaml`), le domaine étant l'id de la carte. Les mentions partagées vivent dans
`commun.yaml` et `marqueurs.yaml` ; une carte de décret ou de crise suit la même règle (`d2.yaml`, `k1.yaml`).
Raisons : une carte se relit seule (revue de `neutralite` par carte, parité `fr`/`en` par carte), un ajout ne
touche qu'un fichier, et aucun id de carte ne peut valoir `commun` ni `marqueurs` (motif `^[ek][0-9]`). L'ancienne
mention « `evenements/demo.yaml` » de ce document et de `demo.md` est remplacée.

Les emplacements d'un message sont ceux de `textes.emplacements`, avec le type déclaré dans `contexte`. Le corps
passe par les fragments (ADR 0008, point 3.2), donc par `occasions_texte`, qui ne lit que la vue publique : une
instance affichée produit l'occasion `evenement.<e>.corps` avec ses variables.

**Occasion `crise.k1.corps` (demande de `narrative-designer`).** Le motif du schéma n'acceptait que
`evenement.<id>.corps`. Tranché : K1 n'est pas un événement à choix de la démo (A5, point 1 : les crises gardent leur
section 20), et son corps est produit par `occasions_texte` depuis la section des crises, sous le préfixe `crise.`.
Le schéma accepte désormais `crise.<id>.corps` pour une carte de catégorie `crise` (ajoutée en fin, sans amendement,
A5 point 1), id en `k`, si la décision de K1 (texte rectificatif, règle d'affectation, attendre) devient une carte
au J1b. Son contexte (besoin B23) est calculé par le moteur, sur la cascade publique.

## 12. Aveuglement, neutralité et tests

Neutralité **par construction** :
- le vocabulaire des faits ne contient aucun prédicat sur la famille, la voie, l'arbre ou le sens (schéma) ;
- `publication.hors_bande` n'accepte que `sens: les_deux` (schéma) ;
- aucun nombre dans un événement : probabilités, coûts et seuils sont des paramètres communs (contrôle) ;
- `vue_evenements` ne reçoit pas `Etat` mais une vue publique (type), comme `contexte_prevision`.

Tests à écrire (`dev-moteur` pour le moteur, `qa` pour le banc) :

| Test | Propriété |
| --- | --- |
| Aveuglement | `vue_evenements` ne change pas quand le monde caché est remplacé (`acces_test`), à publications égales ; les fonctions de faits ne prennent que `&VueEvenements` (vérifié par le compilateur) |
| Symétrie des publications | Pour E7, E8, E10 : un écart publié +x et −x au bord de la bande donnent le même déclenchement, les mêmes options et les mêmes coûts |
| Symétrie des mesures | E4 : une mesure et la mesure opposée de même R déclenchent pareil ; un retrait de même R aussi (tests T3 et T4 de JEU-002, écrits avant toute partie : revue J1-N8, EV1, condition 7) |
| Mobilisation scénarisée | Tests T1 à T10 de JEU-002 : capacité `affichage.rejet_prevu` exigée, exclusivité de K3, règle « reculer » sur R |
| Biais R1 sur la carte d'E4 | Critère A1 de JEU-002 (`dev-interface`, contrôlé par `qa`) : **bloquant** à l'implémentation de la carte d'E4 (revue J1-N8, EV4) |
| Statu quo | Pour chaque carte et chaque issue, `statu_quo` désigne une option disponible ; `ecart_reel_statu_quo` termine (A5, points 7 et 11) |
| Indépendance | E2, E6, E10 : même suite de tirages pour les sept familles, sur 100 graines (les déclenchements ne diffèrent que par les conditions d'état) |
| Rythme | Jamais plus de `max_par_mois` instances affichées ; un reporté passe en tête ; rien à l'indice de fin |
| Coût affiché = coût payé | Pour chaque option de chaque événement : `prix` à l'affichage = débit du pas |
| Option toujours possible | Pour chaque événement et chaque issue : une option gratuite ou de repli est disponible, même à capital nul |
| Rejeu | `rejouer(journal)` = partie ; sauvegarde pendant une carte en attente, rechargement identique |
| Faits datés (J1-EV3) | Une carte de conjoncture déclenchée en janvier et reportée garde sa publication : elle s'affiche en février si la file le permet, avec le même contexte ; une carte reportée dont un fait d'état est devenu faux tombe |
| Variantes d'options (J1-EV3) | E10 : avec les deux leviers exposés, les options `investissement_public` et `allegements_cotisations` sont présentes et `preparer_mesure_nationale` absente ; avec un seul, l'inverse ; ordre des deux leviers échangé entre une graine paire et une graine impaire |
| Tirages | Vecteurs figés pour `Cle::Evenement` ; ajouter un événement ne change aucun tirage existant |
| Couverture | Chaque événement de la démo peut apparaître (état scripté), chaque option peut être choisie, chaque clé de texte existe en `fr` |

Mesures de campagne, sans seuil (critères v4, `game-designer-equilibrage`) : événements reçus par partie, par
robot et par famille ; options choisies par robot ; mois de chaque événement. Ajouts de la revue J1-N8 (§8, EV1
condition 6, EV2 point 4) : événements reçus, options choisies et capital payé, **par voie**, robot du statu quo
compris ; pour E4, nombre de mobilisations, capital payé pour tenir et engagements d'amender non tenus ; option de
D2 choisie par chaque robot. Les rapports écrivent « K3 absent, mobilisation scénarisée JEU-002 active » ou « K3
absent, sans JEU-002 » (EV1, condition 3). On publie l'écart, sans rééquilibrer.

## 13. Ce que le moteur doit exposer

| # | Besoin | Pour | Taille |
| --- | --- | --- | --- |
| B1 | Section `evenements` (§11.1), `Commande::ChoisirOption`, motifs de refus `EVENEMENT_INCONNU`, `OPTION_INDISPONIBLE`, `CHOIX_DEJA_FAIT`, `EVENEMENT_EN_ATTENTE` | Socle | M |
| B2 | Étape 12 bis, `vue_evenements`, évaluateur de conditions, file des reportés, plafond, priorités | Socle | M |
| B3 | Suites, issues, énumérations, marqueurs et effets à échéance, engagements | Socle | S |
| B4 | R avant conversion gardé avec chaque mesure (dépôt, décret, retrait, concession) ; identifiants stables des textes et des mesures ; « mesure entrée en vigueur ce mois » | E4 | S |
| B5 | Signal `indicateur_hors_bande` par indicateur et territoire : valeur publiée, bande affichée avant, écart, sens ; composante principale de la cascade | E7, E8, E10 (et D3, D8) | S |
| B6 | Lot `Retrait` d'une mesure, avec ses refus ; prix ordinaire | E4 | S |
| B7 | Décomposition publique de R par segment (POL-001), segments au-dessus de la moyenne | E4 | S |
| B8 | État de la ministre et de l'hypothèse (tâche §17.6) : en poste, trait, recommandation au dépôt, résolution d'avril, successeur ; commande de changement d'hypothèse | E2, E3, E5 | dans la tâche §17.6 |
| B9 | Ralliement : groupes ralliés par texte, distance, concession, commandes accepter, refuser, contre-proposer | E6 | dans J1-C3 |
| B10 | Appel K3 rangé comme observation (POL-004), base, forme, mesure principale | E4 K3 | dans la phase D de POL-004 |
| B11 | **Remplacé par A5, point 8** (`VueJoueur.cartes`, `contexteCarte`). Texte d'origine : lectures WASM et Python : `evenementsAffiches()`, `marqueurs()`, `historiqueEvenements()` (JSON), `prix` et `prixImmediat` sur `ChoisirOption`, `previsions_a_preparer` étendu | Interface, robots | S |
| B12 | Constructeur `pipeline/build/evenements.py` : schéma, contrôles du §14, `data/jeu/evenements.json` dans `Donnees` | Données | S (`data-engineer`) |
| B13 | R de la mesure **amendée** par un texte en préparation ou déposé, recalculé par POL-001 (médiane des conseillers, état du dépôt), pour la règle « reculer » et son bandeau (revue J1-N8, EV3) | E4, E4 K3 | S, avec B4 |
| B14 | Source `mesure.leviers_biais_affiche` : leviers de la mesure exposés avec un biais affiché, lus dans le périmètre (revue J1-N8, EV4) | E4, E4 K3 | XS |
| B15 | Source `origine.<nom>` (A5, point 6) et départage indexé `e6/groupe` (revue J1-N8, EV8) | E2b, E2c, E6 | XS |
| B16 | **Solde de l'année close** (capacité `publication.solde_annuel`) : solde public de l'année à partir des quatre trimestres publiés ; bande des conseillers pour l'année, rangée au moment de la publication du 4e trimestre (comme le signal `indicateur_hors_bande` de B5) ; position ; composante principale de la cascade publique ; trajectoire de référence de l'année et écart | E11 | S, avec B5 |
| B17 | Sources de l'hypothèse pour E12 : `hypothese.chance_depot` (1 − q, déjà au bandeau), `.recommandation` (`suivie`, `ecartee`, `sans_objet`), `.mois_resolution` ; `publication.croissance.derniere_position` (signal de B5) | E12 | XS, dans la tâche §17.6 |
| B18 | **Fait public daté n° 10 `mesure.entree_en_vigueur`** dans `VueJoueur.faits` (ajout en fin de la liste d'A5, point 8, relu par `neutralite`) : `objet` = id stable de la mesure ; valeurs `nature`, `leviers`. Un fait par mesure qui entre en vigueur ce mois (texte, décret signé, retrait) | Voix G6 (§17), carte de fin | XS (`architecte` pour la liste, `dev-moteur`) |
| B19 | Garder avec chaque mesure, comme R (B4), l'**effet mécanique tel qu'affiché** au dépôt ou sur la carte du décret : sens de l'effet sur le solde (`ameliore`, `degrade`, `inchange`), segment au plus fort gain et segment à la plus forte perte mécaniques (ou aucun) ; jamais un montant dans les voix | Voix G6 | S, avec B4 |
| B20 | **Occasions des voix** : `occasions_texte` produit `voix.entree_en_vigueur` pour chaque fait B18 du mois, avec le contexte du §17 ; sélection par variation de distance (POL-003, ou demandes déclarées d'un décret) ; égalité par tirage du flux des textes (ADR 0008, point 3.2) ; `occasionsVoix(mois)` (WASM) et `occasions_voix(mois)` (Python) pour reconstruire le fil d'un mois passé après rechargement | Voix G6, fil des voix | S ; cas « mesure » après J1-C3 (positions) |
| B21 | Petites lectures : fait `levier.expose` dans `vue_evenements` (statique) ; sources `groupe.famille`, `perimetre.prevision_risque_k1`, `decret.levier`, `negociation.partie_a`, `.partie_b`, `.demande_a`, `.demande_b`, bornes séparées `*.bande_basse` et `*.bande_haute` | E1, E6, E7, E8, E9, E10 | XS |
| B22 | **Faits datés** relus au mois du déclenchement pour une carte reportée (§4.2, §6.1 point 3a) ; chargeur : `exige_perimetre` d'une option (capacité absente → option absente), au plus 4 options disponibles à la fois (contrôlé pour chaque combinaison de capacités et de faits statiques) ; deux paquets, public et interne (`capacites_demo_interne`) | Socle, E10, E12 ; démo interne | XS, dans EV-M1 et EV-D |
| B23 | **Contexte de `crise.k1.corps`** : `sens` (`hausse` à l'ouverture, `baisse` à la clôture), `prime`, `seuil`, `variation` (prime publiée moins la précédente publiée), `part_dette`, `part_deficit`, `part_instabilite` (contributions des trois termes de la prime de FIN-001 à la variation, par la **cascade publique**, jamais avec les sensibilités du monde caché), `terme_dominant` (plus grande contribution en valeur absolue ; égalité : tirage du flux des textes) | K1 | S, phase D |

## 14. Schéma et contrôles (`devops`)

Le schéma proposé (`docs/evenements/evenement.schema.json`) valide les trois formes de fichier : carte, règles d'un
ensemble, règle de voix G6 (J1-EV3). Il est vérifié sur les seize fichiers de `content/evenements/demo/` et sur
`content/evenements/voix/g6_entree_en_vigueur.yaml`. Ce qu'il impose : vocabulaire fermé des faits, des sources, des effets et des
capacités ; `sens: les_deux` ; valeurs par identifiants `jeu.*` ; option gratuite ou de repli ; délai minimal
pour un événement répétable ; probabilité et clé pour un tirage ; clés de texte au format d'ADR 0008.

Contrôles à ajouter dans `make check` (`tools/check_evenements.py`), au-delà du schéma (A5, point 9, ajoute :
clés de tirage uniques entre cartes, aucune source différée dans une condition, `statu_quo` valide pour chaque
issue, capacités déclarées) :
1. aucun nombre dans un fichier d'événement, sauf `version_format` ;
2. chaque `jeu.*` cité existe dans `params/jeu/` avec la nature `jeu` ;
3. chaque suite vise un événement existant, sans cycle ;
4. chaque événement est dans `regles.priorites`, et réciproquement ;
5. clés de texte : `evenements.<id>.titre`, `evenements.<id>.options.<option>` ; occasion `evenement.<id>.corps` ;
6. chaque emplacement et chaque variable du corps sont déclarés dans `contexte` ;
7. par issue, au moins une option gratuite ou de repli ;
8. les probabilités d'issues somment à 1 avec le complément ;
9. quand les catalogues existent : chaque clé a son texte `fr` (ADR 0008, 7.1), dans le fichier de la carte
   (`content/i18n/fr/evenements/<id>.yaml`, §11.4) ;
10. (J1-EV3) le préfixe de l'occasion suit la catégorie : `evenement.<id>.corps` pour `evenement` et `decret`,
    `crise.<id>.corps` pour `crise` ;
11. (J1-EV3) `exige_perimetre` d'une option figure dans `entree.facultatif` de la carte ;
12. (J1-EV3) au plus 4 options disponibles à la fois, pour chaque combinaison des capacités déclarées et des faits
    statiques (`levier.expose`) ;
13. (J1-EV3) `capacites_demo_interne` et `capacites` sont disjointes ; l'union passe les contrôles d'A5 ;
14. (J1-EV3) fichiers de voix (`content/evenements/voix/`) : aucun emplacement numérique (le schéma le refuse),
    sources de la liste fermée du §17, occasion `voix.<regle>` déclarée dans `content/textes/`.

`devops` (EV-S) : le schéma n'est pas encore dans `schemas/` au 2026-12-15. La version à placer est celle de ce
dossier, avec les ajouts de J1-EV3 (troisième forme `voix`, catégorie `crise`, `exige_perimetre`, `levier.expose`,
`capacites_demo_interne`, sources nouvelles). Le constructeur ne lit comme ensemble qu'un dossier qui contient un
`regles.yaml` : `content/evenements/voix/` n'est pas un ensemble et n'entre pas dans `evenements.json`.

Un script de vérification équivalent a servi à valider cette livraison et celles de J1-EV2 et J1-EV3, avec les
contrôles d'A5 (`statu_quo`, clés uniques, `origine.<nom>` seulement dans une suite, capacités) et ceux de J1-EV3
(10, 11, 13 ; aucun nombre ; paramètres existants) : 0 erreur.

## 15. Coût et découpage en tâches

### 15.1 Estimation

Socle : **M à L, une fois** (cadrage, §11.2), soit 6 à 8 jours-agent pour `dev-moteur`, plus 2 à 3 jours pour
`dev-interface`, 1 jour pour `devops` et `data-engineer`, 1 jour pour `qa`.

| Tâche | Agent | Contenu | Taille | Dépend de |
| --- | --- | --- | --- | --- |
| EV-A | `architecte` | **Fait** : ADR 0003-A5 (f9922ab). Son point 12 remplace ce tableau pour EV-C, EV-S, EV-D, EV-M1 à EV-M3 et EV-I | S | — |
| EV-C | `designer-evenements` | **Fait** (J1-EV2) : `statu_quo`, `categorie`, `origine.sujet`, `capacites` et `fin` dans `regles.yaml`, `cle_tirage: e6` | XS | EV-A |
| EV-S | `devops` | Schéma dans `schemas/`, `tools/check_evenements.py` (§14) et ses tests dans `tests/tools` | S | EV-A |
| EV-D | `data-engineer` | Constructeur `evenements.json` dans `Donnees` ; passage des paramètres dans `params/jeu/evenements.yaml` et paquet reconstruit | S | EV-S |
| EV-M1 | `dev-moteur` | B1, B2 : état, commande, refus, étape 12 bis, `vue_evenements`, faits du calendrier et de l'historique, plafond, priorités, report, pause `evenement` ; tests de rythme, rejeu, aveuglement | M | EV-A, EV-D |
| EV-M2 | `dev-moteur` | B3 : suites, fenêtres, issues, énumérations, marqueurs, effets à échéance, repli ; tests de tirages | S | EV-M1 |
| EV-M3 | `dev-moteur` | Prix de `ChoisirOption`, `previsions_a_preparer` ; test « coût affiché = coût payé » | S | EV-M1 |
| EV-M4 | `dev-moteur` | B4, B5, B6, B7 : faits et sources de E1, E4, E7 (priorité 1 et 2) | S | EV-M1, POL-001 en B |
| EV-M5 | `dev-moteur` | E2, E2b, E2c, E3 sur l'état de la ministre (B8) | S | tâche §17.6 |
| EV-M6 | `dev-moteur` | E5 (B8), E6 (B9) | S | §17.6, J1-C3 |
| EV-M7 | `dev-moteur` | E8, E9, E10 (priorité 3) ; engagements au prix des décrets | S | EV-M2, D1, D2 |
| EV-I | `dev-interface` | Carte d'événement (titre, corps, options, bandeaux, mention de récit), pause `evenement`, panneau des marqueurs, B11 | M | EV-M1, EV-M3 |
| EV-Q | `qa` | Banc : symétrie, indépendance par famille, couverture des événements et des options | S | EV-M4 |
| EV-N | `narrative-designer` | Textes des clés et fragments des occasions (`docs/evenements/demo.md`, §7) | M | ADR 0008, tâche 1 |

**Ajouts de J1-EV3, rattachés aux tâches existantes** (aucune tâche nouvelle sur le chemin critique) :
- EV-M1 (4 au 8 janvier) : B22 (faits datés, `exige_perimetre`, au plus 4 options disponibles, deux paquets) et le
  fait statique `levier.expose` de B21 ;
- EV-M3 : rien de nouveau (toutes les options ajoutées sont gratuites) ; si la contrepartie d'E9 est validée, le
  coût de rupture entre dans le prix du décret comme prévu ;
- EV-M4 : B16 et `publication.croissance.derniere_position` (avec B5), B19 (avec B4), sources de B21 ;
- tâche §17.6 : B17 ; EV-M6 : `groupe.famille` ; EV-M7 : sources de négociation d'E9 et `decret.levier` ;
- J1-I18N-3 et EV-M1 : B18 (fait n° 10) ; B20 (voix) après J1-C3 pour le cas « mesure » ;
- phase D (K1) : B23 ;
- EV-D (`data-engineer`) : paquet public et paquet interne ; `content/evenements/voix/` hors de `evenements.json`.

### 15.2 Ordre et coupe-circuit

Le chemin critique : EV-A → EV-D → EV-M1 → EV-M3 → EV-I. Pour tenir le **18 janvier 2027**, EV-A et EV-S doivent
être faites avant la fin décembre, et EV-M1 doit commencer la première semaine de janvier (condition du
cadrage). Sans le socle à cette date : E3 reste servi par la règle §17.6 (pause `engagement`), et E4 seulement
sous sa forme K3, si POL-004 est prête (`regles.yaml`, `coupe_circuit`).

### 15.3 Paramètres

Les 23 paramètres proposés sont dans `params/jeu/propositions/evenements.yaml`, au format du registre. Ils ne sont
pas dans `params/jeu/` : `pipeline/build/params.py` lit tout `params/jeu/*.yaml`, et un fichier de plus y
périmerait `data/jeu/params.json`, donc l'empreinte des données et les références de déterminisme. Le passage se
fait avec EV-D, après la décision de `game-designer-equilibrage` sur les valeurs.

## 16. Questions ouvertes

1. **Décrets et événements, une seule machine ?** Tranché par A5, point 1 : une machine de cartes, section 19,
   `categorie: decret` pour les décrets (`content/decrets/`, `game-designer-systemes`).
2. **Fiche de traçabilité.** Tranché par A5, point 10 : le socle n'a pas de fiche `JEU-` ; les règles qu'il sert
   (JEU-002, POL-004, règle §17.6, décrets) gardent la leur.
3. **Choix bloquant.** Tranché par A5 (décision du manager) : une carte en attente bloque l'avance
   (`EVENEMENT_EN_ATTENTE`) ; aucun report d'un choix, aucun choix par défaut.
4. **Suspendre par décret ?** Le retrait passe par un texte (place, calendrier). `institutions-fr` dit si une
   suspension d'application peut passer par décret ou par un texte court.
5. **Voix G6 : servies avec les fragments ou avec le paquet ?** Proposition (§17) : avec les fragments, hors
   empreinte, puisqu'elles ne changent aucun état. À confirmer par `architecte` (ADR 0008, point 3.2).
6. **Type `points_signe`** demandé par `narrative-designer` pour K1 (`variation`, `part_*`). Une valeur `points`
   porte déjà son signe ; seul l'affichage d'un « + » explicite manque. À trancher par `architecte` (ADR 0008,
   point 3.3) ; à défaut, `narrative-designer` écrit la valeur absolue avec un `select` sur `sens`.

## 17. Voix G6 à l'entrée en vigueur d'une mesure (J1-EV3)

**Décision du directeur de jeu** (J1-DJ5, §13.2, point 5) : à l'entrée en vigueur d'une mesure, deux réactions de
personnages partisans, une qui grince et une qui s'en félicite, choisies par la même règle pour tous ; elles lisent
seulement ce qui est déjà affiché, jamais le rejet prévu, ne portent aucun nombre et vont dans « Ce qui a changé »
et au journal, pas dans le plafond d'un événement à choix par mois. Structure :
`content/evenements/voix/g6_entree_en_vigueur.yaml` (définition `voix` du schéma).

### 17.1 Ce que ce n'est pas

Une voix n'est pas une carte : ni pause, ni choix, ni prix, ni effet, ni place dans le plafond. Elle ne change aucun
état. Elle n'entre donc pas dans `evenements.json` ni dans l'empreinte du paquet ; elle est servie avec les fragments
(ADR 0008, point 3.2 : un texte corrigé n'invalide aucune sauvegarde), par `occasions_texte`, lecture publique.

### 17.2 Déclencheur

Le fait public daté `mesure.entree_en_vigueur` (besoin B18) : un par mesure qui entre en vigueur ce mois, qu'il
s'agisse d'un texte de loi (budgétaire, de juillet, ordinaire, rectificatif), d'un décret signé ou d'un retrait. Une
paire de voix par mesure ; jamais de pause.

### 17.3 Qui parle : la règle de répartie

| Cas | Condition | Candidats | Position d'un candidat |
| --- | --- | --- | --- |
| `decret_negocie` | Décret dont les parties et leurs demandes sont déclarées et sourcées (`content/decrets/`) : D1 (organisations de salariés et d'employeurs), D2 seulement quand `politologue` aura sourcé ses parties | Les parties du décret (mêmes qu'E9) | Sa demande déclarée |
| `mesure` | Tout le reste | Tous les groupes de l'Assemblée, groupe du joueur et bloc `divers` compris | Sa position POL-003 (phase C) |

Pour chaque candidat *c*, sur les seuls leviers de la mesure : **δ(c) = d(c, après) − d(c, avant)**, où *d* est la
distance de POL-003 entre la position et les valeurs des leviers (celle du ralliement), ou l'écart entre la demande
déclarée et la valeur retenue. La **voix qui s'en félicite** est le candidat de δ minimal ; la **voix qui grince**,
celui de δ maximal. Égalité : tirage indexé uniforme parmi les candidats à égalité, triés par id (même règle qu'E6,
revue J1-N8, EV8), sur le flux des textes d'ADR 0008 (clé `(textes, mois, « voix.entree_en_vigueur/<objet> », rang)`,
rang 0 pour la voix qui s'en félicite, 1 pour l'autre), hors des quatre flux de l'état. **Contraste** : `net` si
δ minimal < 0 < δ maximal, `faible` sinon (les deux voix parlent alors en registre réservé). Un seul candidat : pas de
paire.

Symétrie : une hausse et une baisse de même ampleur échangent les rôles entre candidats selon leurs positions, jamais
selon le sens ; aucun camp n'a un rôle par construction ; aucune table « mesure → camp ».

### 17.4 Ce que les voix lisent, et ce qu'elles ne lisent jamais

| Variable ou emplacement | Source | Type |
| --- | --- | --- |
| `cas`, `contraste` | règle du §17.3 | variable |
| `voix_pour`, `voix_contre` | règle du §17.3 | entité (`parti` ou `institution`) |
| `leviers`, `nature` | la mesure | entités `levier` ; variable |
| `sens_solde` | effet mécanique sur le solde **tel qu'affiché** au dépôt (B19) | variable `ameliore`, `degrade`, `inchange` |
| `gagnants`, `perdants`, `segment_gagnant`, `segment_perdant` | effet mécanique par segment tel qu'affiché (B19) | variable ; entité `segment` |

Jamais : le rejet prévu ou un substitut (part de perdants comme seuil, coût en capital) ; la famille du joueur, la
voie ; le sens comme condition de qui parle ; le monde caché ; un nombre. Le schéma refuse tout emplacement de type
`montant`, `taux`, `points`, `entier` ou `duree` dans une voix.

### 17.5 Fil des voix (avec `ux-designer`, J1-UX4)

- Une entrée par fait `mesure.entree_en_vigueur`, dans « Ce qui a changé » du mois où le fait devient public, puis au
  journal ; ordre des entrées d'un mois : celui de `VueJoueur.faits`.
- L'entrée cite la mesure (leviers), puis les deux voix, dans l'ordre fixe « s'en félicite », « grince », au même
  rang visuel ; bulle non modale de 4 s près du nom ou du portrait (G6) ; aucune couleur selon la voix ou le sens (G2) ;
  texte dans le DOM dès t = 0 (G3).
- Le fil se recalcule depuis `VueJoueur.faits`, les positions publiques et la graine (`occasionsVoix(mois)`, B20) :
  une sauvegarde rechargée montre les mêmes voix.

### 17.6 Écriture (`narrative-designer`, J1-N11)

Deux fragments par occasion (rang 1 : la voix qui s'en félicite ; rang 2 : celle qui grince), une ligne chacun, entre
guillemets et attribués (registre partisan, J1-DJ5 §13.4). « Grève » et « manifestation » seulement comme **appel**
d'une organisation fictive (« ⟨organisation⟩ appelle à manifester »), jamais comme un fait constaté. Un fragment par
candidat possible et par rôle, de même longueur ; chaque mot chargé d'un camp a son pendant dans le corpus
(équilibre global, `neutralite`). Aucun nombre.

### 17.7 Tests (`dev-moteur`, `qa`)

| Test | Propriété |
| --- | --- |
| Symétrie | Une mesure et son opposée de même ampleur : mêmes candidats, rôles échangés selon les positions, même contraste |
| Aveuglement | Les voix ne changent pas quand le monde caché est remplacé, à publications égales ; elles ne lisent pas le rejet prévu (test textuel) |
| Neutralité de jeu | Aucune voix ne change l'état : empreinte d'état identique avec et sans fragments de voix |
| Rejeu | Même graine, mêmes faits : mêmes voix, après rechargement compris |
| Couverture | Chaque candidat peut tenir chaque rôle (état scripté) ; chaque clé a son texte `fr` |
