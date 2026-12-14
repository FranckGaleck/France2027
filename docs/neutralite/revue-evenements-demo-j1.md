# Revue de neutralité des événements de la démo, de JEU-002 et de la carte de fin (J1-N8)

- Agent : neutralite (version du prompt 1). Revue en lecture seule des fichiers relus.
- Date : 2026-12-14. Branche `j1-budget-2028` à 427e43d. Fichiers relus du commit d989436 (designer-evenements,
  J1-EV1) :
  - `content/evenements/demo/*.yaml` : 13 événements et `regles.yaml` ;
  - `docs/evenements/systeme.md` et `docs/evenements/evenement.schema.json` (contraintes de symétrie) ;
  - `docs/evenements/demo.md`, surtout §4, §5, §6 et §8 ;
  - `docs/mecanismes/JEU-002.md` ;
  - `params/jeu/propositions/evenements.yaml`.
- Carte de fin : `docs/ux/j1-carte-de-fin.md` (ux-designer, J1-DIF1), lue dans le worktree de la tâche puis
  retrouvée identique sur la branche (d13c627), avec `docs/ux/j1-diffusion-perimetre.md` §4 et ADR 0010, point 3.6.
- Références :
  - cadrage `docs/spec/design-annexes/j1-perimetre-demo.md` §11 ;
  - design §17.1 et §17.6 ;
  - POL-001 (équations 1 à 6), POL-004 (encadré et limites) ;
  - mes revues antérieures : `revue-paradox-j1.md` (PE3, MV1), `revue-perimetre-demo-j1.md` (N7, point 6, et
    « Crises »), `revue-noms-ministre-j1.md`.
- **Verdict global : RÉSERVES, aucune bloquante aujourd'hui.**
  - Aucun événement ne lit la famille, la voie, l'arbre ou le sens d'une mesure. Le schéma l'interdit par
    construction, et je l'ai vérifié fichier par fichier.
  - Les réserves portent sur trois choses : une représentation (la « grève » de JEU-002), une règle d'option
    trop facile à remplir (« reculer sur la mesure »), et des choix de contenu (les parties d'E9 pour D2, le
    levier d'E10, des mots de la carte de fin).
  - Une condition deviendra **bloquante à l'implémentation** si elle n'est pas tenue : EV4, le biais R1 sur la
    carte d'E4.
  - Aucune réserve ne demande de changer un résultat que les règles communes produisent.

Méthode : la neutralité exige les mêmes règles pour tous et une preuve pour chaque effet. Elle n'exige pas des
résultats symétriques. Les événements n'ont pas encore de texte (`content/i18n/fr/evenements/` est vide). Je relis
donc la structure, les noms, les intentions et les formes indicatives. Les fragments repasseront en revue, par
paires.

## Verdict par élément

| # | Élément | Verdict |
| --- | --- | --- |
| 1 | E1, rapport de la Cour des comptes (`e01_cour_des_comptes.yaml`) | OK, avec les règles d'écriture du §9 |
| 2 | E2, mise en cause de la ministre | RÉSERVE (EV5) sur le vocabulaire ; mécanique OK |
| 3 | E2b, « nouvelles révélations » | RÉSERVE (EV5) sur le titre ; mécanique OK |
| 4 | E2c, issue de l'enquête | OK ; règles d'écriture EV5 |
| 5 | E3, départ et nomination | OK ; règle d'écriture EV5 (lettre de la branche « affaire ») |
| 6 | E4, mobilisation scénarisée, et fiche JEU-002 | RÉSERVE (EV1, EV2, EV3) ; condition EV4, bloquante à l'implémentation si elle manque |
| 7 | E4 K3 (`e04_k3_mobilisation.yaml`) | OK ; même règle « reculer » (EV3) ; question du politologue à trancher |
| 8 | E5, avis du Haut Conseil des finances publiques | OK |
| 9 | E6, concession demandée par un groupe rallié | OK ; RÉSERVE mineure (EV8) sur le départage |
| 10 | E7, recettes hors de la bande | OK, avec les règles d'écriture du §9 |
| 11 | E8, perspective d'une agence | OK, avec les règles d'écriture du §9 |
| 12 | E9, engagement avant un décret salarial | RÉSERVE (EV6) sur les parties de D2 ; D1 OK sous condition de source |
| 13 | E10, site industriel | RÉSERVE (EV7) sur l'option « investissement public » |
| 14 | `regles.yaml` : plafond, priorités, coupe, plancher | OK |
| 15 | `systeme.md` et schéma : vocabulaire fermé, `sens: les_deux`, aucun nombre, tests | OK ; une mesure de campagne à ajouter (§8) |
| 16 | `params/jeu/propositions/evenements.yaml` (23 paramètres) | OK : tous `hypothese_de_jeu`, communs, sans lecture du sens ni du camp |
| 17 | `demo.md` §6, fiche de symétrie | OK ; trois lignes à compléter (§8) |
| 18 | `demo.md` §8, écarts au cadrage (11, et non 8) | OK pour les 11 ; aucun ne crée de voie dominante (§6) |
| 19 | Carte de fin, règles R-C1 à R-C9 | OK ; RÉSERVE (EV9) sur quatre formes et sur les indicateurs |
| 20 | Carte comparée « Le lien / Vous / Pour vous » et classement (ADR 0010, point 3.6) | RÉSERVE (EV10) : comparaison sans verdict OK ; en-tête « Pour vous » et classement par capital à corriger |

---

## 1. Point 1 : JEU-002 met un coût là où POL-004 n'en met pas (EV1, RÉSERVE)

**Passage en cause.**
- JEU-002, « Résumé », dernier paragraphe : « le coût d'une mobilisation n'est plus nul, mais il reste le même
  pour toutes les mesures et dans les deux sens » ;
- POL-004, encadré : « Le coût d'une mobilisation est alors nul pour tous, dans les deux sens » ;
- ma revue `revue-perimetre-demo-j1.md`, « Crises » : « Si K3 est absente, son coût est nul pour tous ».

**Constat.** Ma revue antérieure ne posait pas que le coût **doit** être nul. Elle vérifiait que l'absence de K3
ne crée pas d'écart entre les camps. Un coût non nul est aussi neutre s'il suit une règle commune. Pour JEU-002,
c'est le cas :
- un seuil unique sur R ;
- R vient de POL-001 : une seule équation, en perte relative de revenu, sans lecture du levier ni du sens ;
- le coût de « tenir » est une fonction commune de R ;
- le retrait est une mesure, soumise à la même règle ;
- le déclenchement est déterministe et le seuil est lisible au dépôt.

Trois points demandent toutefois un encadrement.
- **Double prix du rejet prévu.** Une mesure au-dessus du seuil paie la conversion de R deux fois : au dépôt
  (plafond 20 pour un texte, 8 pour un décret), puis à l'entrée en vigueur si le joueur tient (plafond 8). Le
  coût marginal fait donc un saut au seuil. C'est la même marche pour toutes les mesures : ce n'est pas un biais.
  En revanche, c'est un prix nouveau, qui doit se lire au dépôt, et l'abus « fractionner sous le seuil » est déjà
  noté.
- **Statu quo.** Seule une mesure déclenche E4. L'inaction ne coûte rien dans la rue, sauf le texte budgétaire
  non déposé, qui est une mesure (systeme.md §4.4). C'est cohérent avec l'aversion à la perte de POL-001, qui
  est sourcée. Mais cela renchérit l'action pour toutes les voies réformatrices à la fois. À mesurer, sans
  corriger.
- **Confusion de libellé.** Les rapports de campagne écrivent « K3 absent ». Avec JEU-002, ils compareraient sous
  le même libellé des campagnes qui n'ont pas la même règle.

**Correction : JEU-002 est acceptable à sept conditions.**
1. **Exposition de R.** E4 n'entre dans aucune partie tant que la réserve P1-d de POL-001 n'est pas levée.
   JEU-002 l'écrit déjà dans ses limites. Le chargeur doit le contrôler : la capacité
   `fiche.jeu_greve_scenarisee` exige que R soit exposé.
2. **Exclusivité testée.** Il faut un test du chargeur : `crise.k3` et `crise.k3_absente` ne sont jamais vraies
   ensemble, et aucune partie n'a les deux formes.
3. **Libellé des rapports.** Les rapports écrivent « K3 absent, mobilisation scénarisée JEU-002 active » ou
   « K3 absent, sans JEU-002 ». Toute comparaison entre campagnes précise le cas.
4. **POL-004 mis en cohérence** (politologue). L'encadré ajoute après « nul pour tous, dans les deux sens » :
   « sauf la forme scénarisée de la démo (JEU-002), si elle est validée : coût commun, fonction du rejet prévu ».
5. **Le saut au seuil se lit au dépôt.** Le bandeau montre les deux prix : « Au-delà de ⟨seuil⟩ points, une
   mobilisation suivra l'entrée en vigueur ; tenir coûtera alors ⟨n⟩ ». Le coût conditionnel est affiché comme
   tout coût à échéance (systeme.md §7.2).
6. **Mesure par voie, statu quo compris.** La campagne de fumée rapporte, par robot et par famille : le nombre
   de mobilisations, le capital payé pour tenir et les options choisies. Le robot du statu quo est inclus. On
   publie l'écart, sans rééquilibrer.
7. **Tests de JEU-002** (« Propriétés attendues ») écrits avant toute partie. Ils comprennent deux miroirs : une
   hausse de prélèvement et une baisse de dépense de même R, puis une mesure et son retrait de même R.

Dans `revues` de JEU-002 : `neutralite: reserve_EV1_EV2_EV3`.

## 2. Point 2 : E4 ne lit que R, alors que les mobilisations réelles diffèrent selon les groupes (EV2, RÉSERVE)

**Passage en cause.**
- JEU-002, « Résumé » : « une journée de grève et de manifestations, la même pour tous les segments » ;
- JEU-002, « Limites », « Population entière et non base » : « Limite connue, la même dans les deux sens » ;
- `demo.md` §6, ligne E4 : « une baisse de dépense et une hausse d'impôt de même R mobilisent pareil ».

**Constat.**
- *La règle est neutre.* À R égal, le déclenchement et le coût sont égaux. Rien ne lit le levier, le sens ou le
  camp. Une baisse de dépense, une hausse d'impôt et un retrait de même R mobilisent donc bien pareil.
- *Le résultat ne sera pas symétrique par camp, et il ne doit pas l'être par décret.* R mesure une perte
  **relative** au revenu, moyennée sur tous les adultes. À montant égal, une mesure qui touche les revenus
  modestes a un R plus élevé qu'une mesure concentrée sur le sommet. C'est une conséquence de l'équation
  commune, avec λ sourcé. Ce n'est pas un biais. On le mesure, on ne le compense pas.
- *Ce que la règle omet, et qui n'est pas symétrique dans le monde réel : la capacité d'action des groupes.*
  POL-004 la décrit avec des sources. Les salariés et la fonction publique peuvent faire grève (1995, 2010, 2019-2020,
  2023). Les retraités, les agriculteurs et les indépendants bloquent ou manifestent (CSG 2018, gazole non routier
  2024, écotaxe 2013). Les ménages aisés et les entreprises passent par une campagne publique, ou par
  l'expatriation, qui relève d'autres fiches (plus-values de cession 2012). JEU-002 lit la population entière :
  - une forte perte **concentrée sur un groupe organisé** mobilise moins souvent que dans la réalité. Dans la
    démo, le cas typique est le gel du point d'indice (D2), qui touche surtout les agents publics ;
  - une perte concentrée sur le sommet de la distribution ne mobilise pas non plus. Là, l'écart à la réalité est
    faible : la rue n'est pas son canal.

  L'écart au réel va donc surtout dans un sens. Il rend moins chères les mesures qui touchent un groupe organisé
  et restreint. Ce n'est pas un choix par camp : c'est l'absence des bases. Le corriger par camp serait interdit.
  Le corriger par une règle par segment, symétrique, réintroduirait l'erreur inverse : une « mobilisation » du
  dernier décile. La seule correction juste, c'est la donnée sourcée par base, c'est-à-dire K3.
- *La forme affichée.* « Une journée de grève et de manifestations » pour toute mesure est faux pour la plupart
  des groupes : retraités, allocataires, ménages aisés. Ce n'est pas un biais de règle, mais ce texte attribue un
  comportement à des groupes qui ne l'ont pas. Il le fait de façon inégale, puisque la grève est le mode d'action
  de certains groupes et pas des autres.

**Réponse : il faut le dire, et ne pas le corriger dans JEU-002.** La correction des résultats viendra de K3,
avec ses données sourcées. Corrections :
1. **Forme générique.** Dans la forme scénarisée, l'événement s'appelle « Mobilisation contre la mesure ». Le
   corps décrit « des appels à manifester » et cite les segments qui perdent le plus. Le mot « grève » est
   réservé à la forme K3 quand la base est les salariés ou la fonction publique, comme le veut POL-004. À
   corriger dans JEU-002 (titre et résumé) et dans le cadrage §11.3, E4 (« Forme »), par le directeur de jeu.
2. **Simplification écrite** (clé `evenements.e4.simplification`, dans « Pourquoi ce chiffre ? »), à écrire par
   narrative-designer et relire par neutralite. Le texte doit dire, avec des exemples dans les deux directions :
   - que la forme scénarisée lit la perte moyenne de toute la population, et non la capacité de chaque groupe
     à se mobiliser ;
   - qu'un groupe organisé qui perd beaucoup peut se mobiliser dans la réalité sous ce seuil, par exemple les
     agents publics face à un gel de leur rémunération ;
   - qu'un groupe qui perd beaucoup peut aussi réagir hors de la rue (campagne publique, départ), ce que cette
     forme ne montre pas ;
   - que la version complète, par groupe, attend ses données.
3. **JEU-002, « Limites »** : remplacer « Limite connue, la même dans les deux sens » par : « Limite connue. La
   règle est la même dans les deux sens. Son écart au réel ne l'est pas : elle sous-estime surtout les
   mobilisations des groupes organisés et restreints (agents publics, professions à statut), car les bases de
   POL-004 manquent. Sans correction dans la démo ; mesuré (EV1, condition 6) ; corrigé par K3. »
4. **Mesure ciblée.** La campagne rapporte le choix de l'option de D2 par robot, avec JEU-002. C'est le cas où
   l'écart au réel est le plus net. Rien n'est ajusté, mais le chiffre figure aux notes de version si l'écart
   entre voies est visible.

## 3. Point 3a : la règle « reculer sur la mesure » (EV3, RÉSERVE)

**Passage en cause.** JEU-002, équation 4 ; systeme.md §9.1 : « le texte ramène au moins un paramètre de la
mesure vers sa valeur d'avant la mesure, sans la dépasser ».

**Constat.**
- *Le sens est bien ignoré.* L'intervalle `[x_avant, x_apres)` « ou l'intervalle inverse » ne lit que la
  position relative à la mesure. La règle vaut pour une hausse comme pour une baisse. C'est conforme.
- *Elle est remplie par un pas infinitésimal.* Un texte qui déplace un seul paramètre de la plus petite quantité
  permise suffit. « Amender » coûte alors le prix d'un petit texte, souvent moins que « tenir ». L'engagement
  devient une formalité.
- *Elle avantage les mesures à plusieurs paramètres.* Un barème a plusieurs tranches : on peut reculer sur la
  moins importante. Une mesure à un seul taux n'offre pas cette facilité. L'écart ne suit pas un camp, puisque
  les deux voies ont des barèmes. Mais il suit la granularité de l'instrument, sans fondement.
- *Dépôt et non adoption.* La règle demande un texte **déposé**. C'est la bonne lecture pour la neutralité :
  exiger l'adoption pénaliserait les familles qui ont peu de sièges.

**Correction (JEU-002 et systeme.md §9.1).** Remplacer la condition par une règle sur R :
> Un texte « recule sur la mesure » s'il ramène des paramètres de la mesure vers leur valeur d'avant, sans la
> dépasser, et si le rejet prévu R de la mesure ainsi amendée, recalculé par POL-001, passe **sous le seuil
> commun s**. Le texte doit être déposé avant l'échéance ; son adoption n'est pas exigée.

Cette règle ne lit ni le sens ni le levier. Elle donne la même exigence à une mesure à un paramètre et à un
barème. Le bandeau du texte peut montrer « R de la mesure après ce texte : ⟨n⟩, seuil ⟨s⟩ ». Si l'équilibrage
préfère une fraction commune, par exemple « R amendé ≤ R initial − (R initial − s) / 2 », la condition reste
neutre, pourvu qu'elle soit la même pour toutes les mesures.

## 4. EV4 : le biais R1 sur la carte d'E4 (condition, BLOQUANTE à l'implémentation si elle manque)

**Passage en cause.** `e04_greve_scenarisee.yaml`, contexte `segments` et `rejet_prevu` ; systeme.md §5,
`mesure.segments_au_dessus_de_la_moyenne`.

**Constat.** La carte d'E4 montre la décomposition du rejet prévu par segment. Pour un levier exposé avec biais
affiché (`demo.levier.biais_affiche`, condition R1), elle montrerait une ventilation du sommet de la
distribution sans son biais. Ma revue J1-N5 (N7, point 6) l'a écrit : regrouper ou omettre ce biais rouvrirait
R1, et ce serait une RÉSERVE BLOQUANTE.

**Correction.** Ajouter à E4 et à E4 K3, sous `limites` : « La carte suit les règles d'affichage du bandeau du
dépôt, biais R1 compris : si la mesure porte sur un levier à biais affiché, la ligne du biais figure sur la carte,
à côté des segments ». Ajouter aussi un test de dev-interface. Si la carte d'E4 est livrée sans ce test, la
réserve devient bloquante.

## 5. Point 3b : E9, le choix des parties pour D2 (EV6, RÉSERVE)

**Passage en cause.** `e09_engagement_decret.yaml`, contexte `parties` : « pour D2, organisations syndicales de la
fonction publique et employeurs publics territoriaux et hospitaliers (à confirmer par politologue). L'une demande
une option au-dessus de la règle, l'autre le maintien de la règle. »

**Constat.**
- *Pour D1 (SMIC), la structure tient.* La règle est légale et fixe un plancher (design §10.2). Les organisations
  de salariés demandent une revalorisation au-delà, les organisations d'employeurs le maintien de la règle.
  L'absence d'option en dessous est l'asymétrie du droit, déjà citée sur la carte. Il reste à **sourcer chaque
  demande**. Source candidate : les rapports annuels du groupe d'experts sur le SMIC, qui reproduisent les
  positions des organisations. Elle est à vérifier par verificateur-sources.
- *Pour D2 (point d'indice), elle ne tient pas.*
  1. **Il n'y a pas de règle.** Aucune indexation légale du point d'indice n'existe. « Le maintien de la règle »
     n'a pas de référence. Si la référence est « indexation sur les prix », les options « gel » et « indexation
     partielle » ne sont demandées par personne : l'événement range un côté du choix hors du débat. Si c'est le
     gel, la « hausse » couvre trois options sur quatre.
  2. **La contrepartie n'est pas la bonne.** L'employeur qui décide, c'est l'État, donc le joueur. Les employeurs
     territoriaux et hospitaliers supportent une partie du coût. D'après leurs prises de position publiques, ils
     demandent d'ordinaire une **compensation** de ce coût, pas le gel. C'est à vérifier par politologue, mais en
     l'état, leur prêter la demande du « maintien » serait une affirmation non sourcée sur des institutions
     réelles.
- *La règle « deux demandes au même rang, ordre selon la parité de la graine »* est neutre, comme le coût de
  rupture commun.

**Correction.**
1. **E9 ne s'ouvre qu'avant D1**, tant que politologue n'a pas sourcé, pour D2 :
   - une référence (l'option « au niveau de la règle ») ;
   - deux parties qui la contestent publiquement, de part et d'autre ;
   - leurs demandes, chacune avec une source.

   Cela retire aussi un événement par partie, ce que `demo.md` §3.2 cherche (« une seule occurrence d'E9 »).
2. **Pour D1**, `content/decrets/` porte, avec chaque partie, la source de sa demande (registre, page).
3. **Fragments.** Les deux demandes ont la même longueur et le même registre. Un engagement rompu se dit sans
   jugement (« Vous vous étiez engagé sur ⟨option⟩ ; le décret retient ⟨option⟩ »), jamais « promesse trahie ».
4. **Pistes de contrepartie** (`demo.md` §5). La piste 1 (« payer d'avance ») est neutre. La piste 2 (« allié de
   négociation ») n'est acceptable que sous une forme : le groupe dont la **position sur le levier du décret**
   (POL-003) est la plus proche de l'option engagée. Aucune table « organisation → groupe parlementaire » : elle
   attribuerait un camp à des organisations sociales. Écrire « demande une correspondance sourcée entre parties
   et groupes » ouvre cette porte : à remplacer par « lit la distance de POL-003 entre la position de chaque
   groupe sur le levier et l'option engagée ».

## 6. Point 4 : la chaîne de la ministre (EV5, RÉSERVE sur le vocabulaire)

**Ce qui est conforme.**
- **Sujets.** La probabilité est commune et le sujet est tiré uniformément dans la liste fermée du design §17.1 :
  conflit d'intérêts, usage de fonds publics, déclaration de patrimoine incomplète, cumul de fonctions. Le tirage
  a une clé propre (`e2/sujet`). Il est indépendant du trait, de la famille et de la politique menée. C'est ce que
  demandait PE3.
- **Ministre et famille.** La ministre appartient au gouvernement du joueur, quelle que soit sa famille. Aucune
  famille n'a une ministre plus exposée.
- **Coûts.** Ils sont communs. L'option d'enquête est gratuite, le remplacement sert de repli. Le capital de
  départ est le même pour tous (60).
- **Traits.** Le trait ne sert qu'aux conditions des fragments, et MV1 tient : « prudente » et « volontariste »
  ne sont jamais affichés.
- **E3.** Il n'a aucun coût propre. La règle est la même pour les trois hypothèses. Le successeur vient d'une
  réserve commune.

**Réserves de vocabulaire (structure et formes indicatives).**
1. **« Nouvelles révélations »** (titre d'E2b, cadrage, systeme.md §9.1 : « probabilité mensuelle de nouvelles
   révélations ») présume que les faits sont établis. Or l'issue « sans suite » existe. Remplacer par
   « Nouveaux éléments » ou « Nouvelle mise en cause », partout, y compris dans le libellé du marqueur.
2. **« Scandale »** (carte de fin, type `scandale`, forme « Scandale au ministère de ⟨…⟩ ») qualifie l'affaire.
   Il serait faux pour une affaire close sans suite. Remplacer par « Ministre mise en cause » (voir EV9).
3. **Trait et sujet ne se croisent pas.** E2, E2b et E2c ont `variables: [sujet, trait]`. La phrase qui décrit
   la conduite doit être **identique pour les deux traits**. Le trait ne change qu'une phrase séparée : sa
   réaction ou son ton. Sinon, un fragment pourrait associer « volontariste » à « usage de fonds publics », et
   colorer une conduite par un trait. À écrire dans les règles de narrative-designer (`demo.md` §7) et à tester
   par une table de couverture : sujet × trait, même phrase de conduite.
4. **Conflit d'intérêts sans secteur.** Le fragment ne nomme ni un secteur ni un type d'organisation (« une
   banque », « un syndicat », « une association »). Sinon on rouvre PE3 : la proximité avec un camp.
5. **Présomption.** Les corps disent « mise en cause », « fait l'objet d'un signalement », « l'enquête ». Ils ne
   disent jamais « a détourné », « fraude », « faute ». La branche « affaire » d'E3 dit que la ministre quitte
   le gouvernement « à la suite de sa mise en cause ». Elle ne dit rien de sa culpabilité, ni dans un sens ni
   dans l'autre.
6. **« Affaire close »** (mention commune) : acceptable. « Affaire » est le terme courant pour un dossier en
   cours. La ligne ne dit pas « blanchie » ni « classée faute de preuves ».

## 7. EV7 : E10, l'option « investissement public » (RÉSERVE)

**Passage en cause.** `e10_site_industriel.yaml`, option `investissement_public`, qui ouvre l'atelier avec ce seul
levier sélectionné ; cadrage §11.3, E10, choix 2.

**Constat.** Face à la fermeture d'un site, la seule réponse active proposée est une dépense publique. D'autres
réponses nationales existent et sont défendues par d'autres doctrines : allègements de cotisations, fiscalité de
production. La démo prévoit au moins une de ces réponses, au même état que l'investissement public :
`allegements_cotisations_patronales` est `dans_demo: true` (réserve de L2), comme `investissement_public`. L'option n'a pas d'effet
propre, mais elle désigne un remède. C'est une incitation hors du moteur, et elle désigne le remède d'une seule
famille de doctrines. Dans le cas « ouverture », la même option est sans objet.

**Correction (au choix du directeur de jeu).**
- **a. Préférée.** L'option devient « Préparer une mesure nationale », avec `interface.ouvrir_atelier`,
  `prerempli: aucun` et **aucun levier sélectionné**, comme le texte rectificatif d'E7.
- **b.** Proposer deux options au même rang, avec `ordre_options: parite_graine` : un levier de dépense et un
  levier de prélèvement sur la production (`allegements_cotisations_patronales`), tous deux dans la démo et au même
  état d'exposition, sans valeur préréglée. Si l'un des deux reste fermé au gel, l'autre ne s'affiche pas seul :
  on revient à la correction a.

## 8. EV8 et points mineurs

- **EV8 (E6, RÉSERVE mineure).** Si deux groupes ralliés sont à la même distance, le départage se fait par
  l'identifiant ASCII. Avec des positions discrètes sur trois axes, les égalités ne sont pas rares, et ce
  départage favorise toujours le même groupe. Correction : départager par un tirage indexé (`e6/groupe/<texte>`)
  ou par la parité de la graine, comme pour l'ordre des options d'E9.
- **systeme.md §12, mesures de campagne.** Ajouter une ligne : « événements reçus, options choisies et capital
  payé, par **voie**, robot du statu quo compris ». La famille ne suffit pas pour E4.
- **`demo.md` §6, fiche de symétrie.** Trois compléments :
  - ligne E4 : « asymétrie réelle par groupe non modélisée, dite dans la simplification (neutralité, EV2) » ;
  - ligne E9 : « demandes sourcées ; D2 exclu tant que la référence et les parties ne sont pas sourcées (EV6) » ;
  - ligne E10 : « aucun levier présélectionné (EV7) ».

## 9. Règles d'écriture pour E1, E5, E7 et E8 (OK)

Ce sont des événements à deux sens dans l'événement, avec un seuil commun et des options identiques. Aucune
réserve, mais quatre règles pour les fragments :
- **E1.** La Cour des comptes ne fait qu'un **constat chiffré**. Le jeu ne lui prête aucune recommandation : elle
  ne dit pas « il faut réduire le déficit ». Le texte compare au « solde prévu par la trajectoire de référence
  (⟨source⟩) », en disant « déficit plus élevé » ou « moins élevé ». Il évite « au-dessus » ou « au-dessous »
  pour un solde négatif, qui serait ambigu. Il ne dit ni « dérapage », ni « dérive », ni « bonne trajectoire ».
- **E5.** « Au-dessus », « au niveau », « au-dessous » de la médiane, comme prévu. Aucun « optimiste » ni
  « réaliste », alors que le vrai Haut Conseil emploie ces mots.
- **E7.** Ni « bonne surprise » ni « mauvaise nouvelle » dans le texte (l'intention dit « la bonne surprise est
  aussi un choix »). La cause est l'impôt de la cascade, sans l'attribuer au joueur.
- **E8.** La perspective de l'agence n'est pas attribuée à la politique du joueur : la sortie de bande peut venir
  du monde. Le texte ne présente pas la notation comme un jugement d'autorité. Il ne dit pas « saluer »,
  « sanctionner » ou « récompenser ».

## 10. Point 5 : les écarts au cadrage de `demo.md` §8

Le brief parle de huit écarts. Le document en compte **onze**. Je les relis tous.

| # | Écart | Verdict | Voie dominante ? |
| --- | --- | --- | --- |
| 1 | Enquête reprise aux coûts d'E2b | OK | Non. Il évite une **option** dominante (l'enquête gratuite). Le choix n'est pas lié à une voie |
| 2 | E10 : médiation sans coût, choix de récit | OK | Non. Un coût sans effet serait un malus écrit (règle 1). Voir EV7 pour l'autre option |
| 3 | E4 : « amender » crée un engagement à échéance | OK sur le principe | Non. Mais la condition « recule » est trop facile à remplir (EV3) ; corrigée, elle reste commune |
| 4 | Un seul E3 ; nomination un mois après « remplacer » | OK | Non. Le cadrage prévoyait le choix entre deux successeurs ; un seul bouton ne change aucune règle |
| 5 | E9 : coût de rupture seulement avec une contrepartie | OK | Non. Sans contrepartie, s'engager serait dominé pour tous ; le récit seul ne donne rien |
| 6 | E5 au mois 6 et non au mois 5 | OK | Non. Calendrier commun |
| 7 | E8 lit la prime de risque et non le taux de l'OAT | OK | Non. Le taux de l'OAT mêle la politique monétaire ; la prime suit la seule perception du risque souverain. Les deux sens restent couverts |
| 8 | E10 : tirage commun et fenêtre en paramètres | OK | Non. Il évite que les petits territoires sortent plus souvent |
| 9 | E6 : un tirage par texte | OK | Non par construction. Une famille qui a peu de sièges rallie plus souvent, donc reçoit plus d'E6 : c'est l'effet des sièges (donnée), à mesurer par famille. Départage : EV8 |
| 10 | Paramètres dans `params/jeu/propositions/` | OK | Sans objet |
| 11 | Fiche `JEU-002` et non `JEU-GREVE` | OK | Sans objet. Le nom de fichier ne doit pas reprendre « grève » dans les textes (EV2) |

Aucun écart ne crée de voie dominante. Deux d'entre eux (1 et 3) corrigent une **option** dominante, ce qui est
le bon usage de l'équilibrage.

## 11. Point 6 : carte de fin et lien de défi (EV9 et EV10)

### 11.1 Règles R-C1 à R-C9

| Règle | Verdict |
| --- | --- |
| R-C1 Mêmes règles pour tous, conditions miroirs | OK |
| R-C2 Ni famille, ni nœuds, ni sens des mesures | OK. **Q2 : je confirme que la famille reste hors de la carte** ; avec elle, l'image deviendrait un marqueur partisan |
| R-C3 Valeurs publiées seulement, datées | OK |
| R-C4 Aucune donnée personnelle | OK (conformité pour le détail) |
| R-C5 Rien du monde caché, ni écart à la France tendancielle | OK |
| R-C6 Aucune personne réelle | OK |
| R-C7 Mention dans l'image | OK. Texte validé tel quel : « Jeu de simulation · monde tiré au hasard · ni chiffrage de programme ni sondage » |
| R-C8 Aucun jugement | OK. Le ton parodique visant la situation est permis, au même degré dans chaque paire |
| R-C9 Aucun chevauchement de blocs | Hors de mon champ ; OK |

### 11.2 EV9 (RÉSERVE) : quatre formes et les indicateurs

1. **`scandale`** : remplacer par `mise_en_cause`, forme « ⟨mois⟩ · Ministre mise en cause » (EV5, point 2).
2. **`mobilisation`**, forme « ⟨n⟩ semaines de grève ». Elle est fausse pour la forme scénarisée, qui dure une
   journée et n'est pas une grève (EV2). Correction : « ⟨mois⟩ · Mobilisation contre une mesure du
   gouvernement » ; « grève » seulement si la forme K3 l'est.
3. **Bouton « Copier le lien « fais mieux que moi » »** (§7.3). Le jeu y prend à son compte un ordre entre deux
   bilans. Correction : « Copier le lien de défi (même monde) ». L'invitation « fais mieux que moi » peut rester
   dans le texte prêt à coller, que le joueur modifie : c'est sa parole, pas celle du jeu. Le §10.4 le prévoit
   déjà pour la carte comparée.
4. **Les quatre indicateurs (Q1).** Dette et solde mesurent presque la même chose : le solde fait la dette. Les
   finances publiques comptent donc deux fois, et l'activité une fois (le chômage). Aucun indicateur ne parle du
   revenu des ménages. La carte ne juge rien, mais elle désigne ce qui compte. Correction, au choix du directeur
   de jeu :
   - **a.** Dette, chômage, inflation, et croissance du PIB **en glissement annuel** (moins bruitée qu'un
     trimestre) ;
   - **b.** Dette, chômage, inflation, et revenu disponible réel des ménages, agrégé, s'il est publié dans
     `VueJoueur` (aucune ventilation par décile, §11.4).

   Le choix ne doit pas se faire en regardant quelle voie « sort mieux » : seulement sur la couverture
   (finances publiques, emploi, prix, revenu ou activité).

**Table des priorités (§5.1).** OK. `budget_49_3` passe avant `budget_vote`, donc les familles qui ont peu de
sièges verront plus souvent « 49.3 » sur leur carte. C'est un fait de procédure, décrit sans jugement, et il
découle des sièges (donnée).

### 11.3 EV10 : comparaison « Le lien / Vous / Pour vous » et question de l'architecte

**La comparaison sans verdict est conforme.** Les deux bilans sont côte à côte, sur le même monde et à la même
date. Les écarts sont écrits en mots neutres (« 0,6 point de plus »). Il n'y a ni couleur, ni score, ni
vainqueur, et la mention « non vérifié » figure. Une seule correction : l'en-tête **« Pour vous »** se lit
aussi comme « en votre faveur ». Le remplacer par **« Écart »**, ou « Vous par rapport au lien ».

Une précision de forme au §10.4 : « la différence des valeurs publiées est exactement la différence des deux
politiques ». Ajouter « dans ce monde-là ». La différence ne vaut pas en général, et la carte ne doit jamais le
suggérer.

**Réponse à l'architecte (ADR 0010, point 3.6).** « Mieux » suppose un ordre entre deux bilans. **Un ordre sur
des indicateurs macroéconomiques n'est pas neutre.** Ranger « moins de dette » avant « moins de chômage », ou
l'inverse, revient à choisir des poids, et chaque doctrine choisit les siens. Le jeu n'a pas de score unique
(10-vision, « Conditions de victoire »). Recommandations :
1. **Lien de défi** : comparaison côte à côte, sans verdict, comme le §10.4. C'est la première option de
   l'architecte. Je l'approuve.
2. **Classement hebdomadaire et défis prédéfinis** : un ordre est neutre seulement dans trois cas.
   - **a. Le critère est celui du joueur.** C'est le second choix de l'architecte : l'objectif fixé au lancement,
     avec son sens. Le classement est local et ne compare que les essais du même joueur. L'ordre est donc le sien,
     et il est affiché : « classé selon votre objectif : ⟨objectif⟩ ». Je le recommande comme critère par défaut
     du défi de la semaine.
   - **b. Le critère est un fait de procédure** (« budget adopté par un vote, sans 49.3 »). La règle est
     commune, mais le taux de réussite dépend des sièges de la famille. Avant la sortie, il est mesuré par les
     robots, par famille et par voie, et affiché sur la carte du défi, comme l'écart de difficulté au lancement.
   - **c. Jamais le capital restant.** `j1-diffusion-perimetre.md` §4 propose « finir l'année avec au moins ⟨n⟩
     de capital ». `j1-carte-de-fin.md` §4 propose `capital_politique` dans `BILAN_V1` pour les classements. Or
     toute réforme coûte du capital, et un joueur inactif finit au plafond. Ce critère classe en tête le statu
     quo par construction : c'est une voie favorisée hors du moteur. Correction : retirer `capital_politique` des
     critères de classement. Un défi sur le capital n'est admis que combiné à une action, par exemple « faire
     adopter le budget par un vote et finir avec au moins ⟨n⟩ », et après mesure par les robots, robot du statu
     quo compris.
3. **Aucun classement en ligne** sur un indicateur macroéconomique, ni dans la démo ni après, sans un critère
   choisi par le joueur. Toute liste de défis est relue par neutralite avec les taux de réussite par famille et
   par voie.

## 12. Corrections à reporter

| Réserve | Qui | Fichier | Quand |
| --- | --- | --- | --- |
| EV1 (1, 2) | dev-moteur, qa | chargeur des événements, tests | Avant toute partie avec E4 |
| EV1 (3) | testeur-de-jeu, game-designer-equilibrage | rapports de campagne | Campagne de fumée |
| EV1 (4) | politologue | `docs/mecanismes/POL-004.md`, encadré | Avant validation de JEU-002 |
| EV1 (5) | ux-designer, dev-interface | bandeau du dépôt | Avec le bandeau du seuil |
| EV1 (6), EV2 (4), §8 | game-designer-equilibrage | `docs/evenements/systeme.md` §12, critères de campagne | Campagne de fumée |
| EV1 (7), EV3 | designer-evenements | `docs/mecanismes/JEU-002.md`, `docs/evenements/systeme.md` §9.1 | Avant validation de JEU-002 |
| EV2 (1, 3) | designer-evenements, directeur-jeu | JEU-002 ; cadrage §11.3, E4 | Avant validation de JEU-002 |
| EV2 (2), EV5, §9 | narrative-designer | fragments d'E1 à E10 | À l'écriture ; relecture par neutralite, par paires |
| EV4 | designer-evenements, dev-interface | `e04_*.yaml` (`limites`), test de la carte | Avant la carte d'E4 ; **bloquante** si absente |
| EV5 (1) | designer-evenements | titre d'E2b, systeme.md §9.1, cadrage | Avant les textes |
| EV6 | politologue, game-designer-systemes, designer-evenements | `e09_engagement_decret.yaml`, `content/decrets/`, `demo.md` §5 | Avant la règle d'engagement (18 janvier) |
| EV7 | directeur-jeu, designer-evenements | `e10_site_industriel.yaml`, cadrage §11.3, E10 | Avant les textes |
| EV8 | designer-evenements | `e06_concession_groupe.yaml`, systeme.md §5 | Avec J1-C3 |
| EV9, EV10 | ux-designer, directeur-jeu | `docs/ux/j1-carte-de-fin.md` §4, §5.1, §7.3, §10.4 ; `j1-diffusion-perimetre.md` §4 ; ADR 0010, point 3.6 (architecte) | Avant J1-DIF-3 ; classement avant le J1b |

## 13. Points vérifiés sans réserve

- **Schéma.** Aucun fait sur la famille, la voie, l'arbre ou le sens. `publication.hors_bande` n'accepte que
  `sens: les_deux` (`const`). Aucun nombre dans un événement. `vue_evenements` ne lit pas le monde caché.
- **Tirages.** Ils sont indexés par clé et par mois, sur le flux `evenements`. Il existe un test d'indépendance
  sur les sept familles. Ajouter un événement ne change aucun tirage existant.
- **Priorités et coupe** (`regles.yaml`). L'ordre ne dépend que du type d'événement. L'ordre de coupe (E10, E9,
  E8, E5) et le plancher ne retirent aucun côté d'un choix.
- **Options.** Aucune n'est présélectionnée. Chaque événement a une option gratuite ou de repli, contrôlée par
  issue. Le coût affiché est le coût payé, testé.
- **Paramètres.** Les 23 sont `hypothese_de_jeu`, avec un domaine « le même pour toutes les familles et les deux
  sens ». Les valeurs dérivées ont leur formule écrite (q = 1/4, p = 0,083).
- **E5.** « Revenir à l'hypothèse centrale » existe pour les deux extrêmes, et le gain moyen reste nul.
- **E6.** Le groupe est choisi par la distance seule. Une même distance donne la même demande et la même
  probabilité d'accepter.
- **E4 K3.** Elle lit le fait « appel », jamais le seuil caché. La forme dépend de la base, jamais de la mesure.
