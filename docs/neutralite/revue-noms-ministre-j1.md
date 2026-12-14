# Revue de neutralité : noms de partis (jeux A, B, C) et voix de la ministre (J1-N3)

- Agent : neutralite (version du prompt 1), revue en lecture seule, tâche J1-N3
- Date : 2026-12-14, branche `j1-budget-2028` (commit 9f6be73)
- Relu : `docs/narration/j1-noms-de-partis.md`, `docs/narration/j1-voix-ministre.md`
- Références : `docs/spec/30-politique-institutions-partis.md` (partis fictifs) ; `revue-paradox-j1.md` (MV1, MV4) ;
  ADR 0006, points 9 et 12
- **Verdict global.**
  - **Jeu B** : choisissable après trois corrections de forme (N1 à N3).
  - **Jeu A** : choisissable seulement après les corrections N4 à N8. En l'état, il porte deux réserves bloquantes.
  - **Jeu C** : non choisissable en l'état. Il porte quatre réserves bloquantes, et sa forme même pose problème.
  - **Phrases communes** : réserves non bloquantes (N9 à N12).
  - **Voix de la ministre** : conforme sur la symétrie, MV1 et MV4. Trois réserves non bloquantes (N13 à N15).

Rappel : la neutralité demande les mêmes règles pour tous, pas des noms « équilibrés » à l'œil. Le critère appliqué
ici est simple : un nom ou une phrase ne doit pas dire qu'une famille est plus raisonnable, plus compétente ou plus
ridicule qu'une autre.

## 1. Phrases de présentation communes

| id | Verdict | Passage en cause |
| --- | --- | --- |
| gauche_radicale | RAS | Elle nomme la mesure la plus forte de la famille (« propriété publique »), avec la même intensité que `souverainistes`. |
| sociale_democratie | réserve (N9) | « ajuster l'impôt et la dépense par étapes » : la phrase ne donne aucun sens, seulement une méthode. C'est la seule famille décrite comme modérée par construction. |
| ecologistes | RAS | |
| centre_liberal | réserve (N10) | « alléger les prélèvements » et « simplifier les règles » : ces verbes valorisent la mesure (la charge pèse, la règle complique). |
| droite | réserve (N10) | « maîtriser la dépense » suppose une dépense hors de contrôle ; « alléger » pose le même problème. |
| droite_nationale | réserve (N11) | « Préférence nationale » est le terme d'usage en science politique : son intensité égale celle de « propriété publique » et de « quitter certains engagements européens ». Deux passages posent problème : « maîtrise des frontières » (même valorisation que « maîtriser ») et « conditionner certaines prestations, réorienter l'effort public », plus vague que les autres familles, alors que la mesure est connue. |
| souverainistes | RAS | « renégocier ou quitter certains engagements européens » : même intensité que les autres familles, exact. |
| divers | RAS | |
| Anglais | réserve (N12) | « lighter levies », « lightening levies » : registre rare, et le même biais que « alléger ». |

## 2. Jeu A (« Parti de + thème »)

| id | Nom, sigle | Verdict | Passage en cause |
| --- | --- | --- | --- |
| gauche_radicale | Redistribution, PRED | RAS | C'est un instrument, nommé sans jugement. |
| sociale_democratie | Concertation Sociale, PCSO | réserve (N6) | « Concertation » désigne une méthode jugée vertueuse : la famille paraît la plus raisonnable. En anglais, « concertation » est un faux ami. |
| ecologistes | Transition Écologique, PTEC | RAS | C'est l'intitulé d'un ministère : l'homonymie relève de `conformite`. |
| centre_liberal | Initiative Économique, PINE | **RÉSERVE BLOQUANTE (N5)** | Sigle « PINE » : argot sexuel en français. Il ridiculise une seule famille. Le nom pose aussi problème : « initiative » est une qualité, pas un thème. |
| droite | Équilibre Budgétaire, PEBU | **RÉSERVE BLOQUANTE (N4)** | Le nom désigne un résultat, pas un thème. Le J1 est un jeu sur le budget, où le solde se lit comme le score : une famille porte le nom de la cible. Le joueur en déduit que cette famille est la voie raisonnable, sans que le moteur l'ait montré. |
| droite_nationale | Communauté Nationale, PCNA | réserve (N7) | « Communauté » est un mot chaleureux, plus doux que le programme de la famille. Face à une gauche nommée par son instrument (« Redistribution »), le traitement est inégal. |
| souverainistes | Souveraineté, PSOV | RAS | C'est la revendication centrale de la famille. Le mot est valorisé dans le débat, mais tous les camps le revendiquent. |
| divers | Listes Non Affiliées, LNA | RAS | |

Réponse à la question du brief : **oui**, les noms de A ne sont pas au même niveau.
- Certains nomment un instrument : Redistribution.
- D'autres une méthode : Concertation.
- D'autres une qualité : Initiative.
- D'autres un résultat : Équilibre budgétaire.
- D'autres une valeur : Communauté.

À la lecture des noms, la droite, le centre libéral et la sociale-démocratie paraissent raisonnables. La gauche
radicale paraît réduite à un instrument. Pour corriger A, il faut placer tous les noms sur un seul niveau : N8.

## 3. Jeu B (« Mouvement + instrument de navigation »)

| id | Nom, sigle | Verdict | Passage en cause |
| --- | --- | --- | --- |
| centre_liberal | Astrolabe, MAST | RAS | |
| droite | Balise, MBAL | RAS | « Baliser » veut dire « avoir peur » en langage familier : l'effet est marginal. « Beacon », en anglais, est valorisé (« beacon of hope ») : voir N2. |
| droite_nationale | Cadran, MCAD | RAS | |
| ecologistes | Compas, MCOM | réserve (N2) | En anglais, « Compass » traduit aussi « Boussole », le nom écarté parce qu'un parti réel en fait son image. « Compass » est aussi le nom d'un groupe politique britannique réel, à faire vérifier par `conformite`. Dans les deux langues, le mot porte une idée de juste orientation (« moral compass », « avoir le compas dans l'œil »). |
| gauche_radicale | Gouvernail, MGOU | RAS | « Tenir le gouvernail » évoque le fait de gouverner : c'est une connotation de sérieux, légère, qui n'a pas d'effet de camp. |
| sociale_democratie | Méridien, MMER | RAS (neutralité) | « Le Méridien » est une marque hôtelière : à faire vérifier par `conformite`. |
| souverainistes | Sextant, MSEX | **RÉSERVE BLOQUANTE (N1)** | Le sigle « MSEX » prête à rire, et une seule famille le porte. La correction est triviale. |
| divers | Autres Mouvements, AMV | RAS | |
| Affectation alphabétique | | réserve (N3) | Le fichier affirme « Affectation sans choix éditorial ». Ce n'est pas exact : l'auteur a choisi la liste en connaissant l'ordre des identifiants. Les initiales coïncident d'ailleurs deux fois : Gouvernail pour `gauche_radicale`, Sextant pour `souverainistes`. La règle n'est pas biaisée, mais elle ne prouve pas l'absence de choix. Ce qui établit la neutralité, c'est la relecture des connotations, faite ci-dessus. |

## 4. Jeu C (« Fédération + adjectif de famille »)

| id | Nom, sigle | Verdict | Passage en cause |
| --- | --- | --- | --- |
| gauche_radicale | Collectiviste, FCOL | **RÉSERVE BLOQUANTE** | La famille ne se désigne pas elle-même ainsi : c'est le mot de ses adversaires, qui renvoie à la collectivisation soviétique. Pendant ce temps, la droite et la droite nationale reçoivent les mots qu'elles emploient pour elles-mêmes, ou plus doux. |
| sociale_democratie | Sociale-Démocrate, FSDE | RAS (neutralité) | Pour l'homonymie britannique, voir `conformite`. |
| ecologistes | Écologiste, FECO | réserve | Ressemblance avec « Les Écologistes ». Le nom officiel des Verts en 1984 comportait aussi « Confédération écologiste » (à confirmer par `conformite`). |
| centre_liberal | Libérale-Centriste, FLIC | **RÉSERVE BLOQUANTE** | « Flic » est un mot d'argot. Le nom anglais (« Centrist Market-Liberal Federation ») est deux fois plus long que les autres. |
| droite | Conservatrice, FCON | **RÉSERVE BLOQUANTE** | Le sigle contient « CON ». En anglais, « Conservative » est le nom d'un parti réel. En français, « conservateur » est rarement revendiqué et souvent péjoratif. |
| droite_nationale | Nationale, FNAT | **RÉSERVE BLOQUANTE** | « FN » plus « National » : c'est un décalque d'un parti réel. Le registre est aussi inégal : « Nationale » n'est pas un adjectif de doctrine, au contraire de « Collectiviste ». |
| souverainistes | Souverainiste, FSOU | RAS | |
| divers | Sans-Étiquette, FSE | réserve | FSE est aussi le sigle du Fonds social européen, un nom connu dans un jeu sur le budget. |

**Verdict sur C** : non choisissable. Les sigles peuvent se corriger, mais la forme elle-même pose problème. Avec
un adjectif de doctrine, chaque famille reçoit soit son propre mot, soit celui de ses adversaires, et le choix ne
peut pas être le même pour toutes. Je recommande d'écarter C plutôt que de le corriger.

## 5. Voix de la ministre

| Élément | Verdict | Passage en cause |
| --- | --- | --- |
| `depot.prudente` et `depot.volontariste` | OK | Les deux textes sont identiques, sauf « basse » et « haute ». La longueur est la même, et la probabilité est affichée. |
| `depot.reco_prudente` et `depot.reco_volontariste` | OK | Les deux textes sont identiques. |
| MV1 | OK | Les hypothèses s'appellent « basse », « centrale » et « haute », avec leur probabilité. Les mots « prudente » et « volontariste » n'apparaissent dans aucun texte affiché. Il reste à vérifier que la condition `trait` n'est jamais rendue (écran de débogage, libellé d'accessibilité). |
| Emplacement signé (`atelier.mesure`, `vote.adopte`, `loi_speciale.effet`) | OK | Le texte est le même pour +X et −X. |
| `atelier.mesure` : « le segment le plus touché » | réserve (N13) | « Touché » veut dire perdant. Si la mesure améliore le revenu du segment, la phrase présente quand même un gain comme une perte. |
| Bilan d'avril, `tenue` et `non_tenue` | OK | Les deux textes sont identiques, sauf la négation. Le bilan ne dit ni « j'avais raison », ni « imprudence ». |
| `bilan.reco_aussi_echouee` | réserve (N14) | La ministre dit quand sa recommandation aurait échoué, et se tait quand elle aurait tenu. L'information n'est donc donnée que dans un sens. Comme une hypothèse basse non tenue implique une haute non tenue, ce fragment console surtout le joueur qui a choisi « basse ». De plus, `{hypothese}` y désigne l'hypothèse recommandée, alors que, dans `non_tenue`, la même clé désigne celle du joueur. |
| MV4 | OK | La lettre de démission est reportée à J1-C1, avec la règle rappelée. |
| `vote.article_49_3` | hors neutralité (N15) | C'est le Premier ministre qui engage la responsabilité du Gouvernement, pas la ministre des Comptes publics : à faire vérifier par `institutions-fr`. |
| Noms de la ministre | RAS (neutralité) | L'homonymie relève de `conformite`. |

## 6. Recommandation

**Jeu B**, après N1 à N3. C'est le seul jeu où le nom ne dit rien du camp. Ses défauts sont de forme : un sigle et
une traduction. Le coût de lisibilité est connu : le libellé de famille et la phrase de présentation doivent
toujours accompagner le nom à l'écran. L'ux-designer peut tenir cette condition.

Le jeu A n'est acceptable qu'avec N4 à N8. Même corrigé, chaque nom reste un choix éditorial par famille, que
`politologue` doit valider. Le jeu C est à écarter.

## 7. Corrections

1. **N1 (bloquante, B).** Remplacer le sigle `MSEX` par un sigle sans syllabe argotique ni sexuelle, par exemple
   « MSXT ».
2. **N2 (B).** Ne pas traduire les noms de B en anglais (« Astrolabe Movement », « Balise Movement »...). Seul
   « Mouvement » se traduit, ce qui règle « Compass » et « Beacon ». Sinon, remplacer « Compas » par un instrument
   sans sens moral (« Octant », sous réserve de `conformite`).
3. **N3 (B).** Remplacer « Affectation sans choix éditorial » par : « Affectation dans l'ordre alphabétique ; la
   liste a été choisie par l'auteur, et ses connotations ont été relues par `neutralite` ». Publier cette phrase
   telle quelle.
4. **N4 (bloquante, A).** Retirer « Équilibre Budgétaire ». Un nom de parti ne doit désigner ni un résultat ni une
   cible de jeu. Suggestion : « Parti de la Réduction des Dépenses » (PRDE, « Spending Cuts Party »).
5. **N5 (bloquante, A).** Retirer le sigle `PINE` et le nom « Initiative Économique ». Suggestion : « Parti de la
   Concurrence », avec un sigle qui évite « PCON », par exemple « PCRC » (« Competition Party »).
6. **N6 (A).** Remplacer « Concertation Sociale » par « Négociation Sociale » (PNSO, « Social Bargaining
   Party »).
7. **N7 (A).** Remplacer « Communauté Nationale » par « Contrôle des Frontières » (PCFR, « Border Control
   Party »). Ce nom désigne un instrument, comme « Redistribution » et « Réduction des Dépenses ».
8. **N8 (A).** Écrire en tête du jeu A une règle unique : chaque nom désigne l'instrument principal de la famille,
   avec son sens. Il ne désigne ni une qualité, ni une méthode vertueuse, ni un résultat. `politologue` confirme
   ensuite que chaque instrument est bien celui que la famille met en avant. `conformite` contrôle les sigles,
   avec une liste d'argot à éviter : CON, FLIC, PINE, SEX...
9. **N9 (phrases).** Donner un sens à `sociale_democratie`. Suggestion à faire valider par `politologue` :
   « propose de financer la protection sociale par les cotisations et l'impôt et d'étendre la négociation
   collective ».
10. **N10 (phrases).**
    - Remplacer « alléger » par « baisser », pour `centre_liberal` et `droite`.
    - Remplacer « simplifier les règles » par « réduire la réglementation ».
    - Remplacer « maîtriser la dépense » par « réduire la dépense publique ».
11. **N11 (phrases).** Pour `droite_nationale` :
    - remplacer « maîtrise des frontières » par « contrôle de l'immigration » ;
    - remplacer « de conditionner certaines prestations et de réorienter l'effort public » par « de réserver
      certaines prestations aux nationaux et de réduire l'immigration ».

    Garder « préférence nationale ». Ainsi, la mesure est nommée avec la même précision que « propriété publique ».
12. **N12 (anglais).** Mettre les phrases anglaises à jour après N9 à N11 :
    - « lower taxes on firms », « cutting public spending » ;
    - « priority for nationals in some benefits ».
13. **N13 (ministre).** Remplacer « Le segment le plus touché est {segment}. » par « Le revenu de {segment} est
    celui qui change le plus ({delta_segment_signe}). ». L'emplacement est signé : la même phrase sert pour un gain
    et pour une perte.
14. **N14 (ministre).**
    - Ajouter `ministre.bilan.reco_aussi_tenue` (« L'hypothèse {hypothese_reco} que je recommandais aurait été
      tenue. »), qui s'affiche dans les mêmes conditions que `reco_aussi_echouee` (le joueur n'a pas suivi la
      recommandation), avec la même longueur et sans « j'avais raison ».
    - Dans les deux fragments, renommer l'emplacement en `hypothese_reco`.
15. **N15 (relais, hors neutralité).** `institutions-fr` vérifie qui prononce l'engagement de responsabilité dans
    `ministre.vote.article_49_3`.
