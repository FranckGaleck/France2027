# Événements de la démo « Budget 2028 » : chaînes, graphes, symétrie et textes demandés

- Auteur : `designer-evenements` (version du prompt 1), tâche J1-EV1, 2026-12-14. Statut : **proposition**.
- Cadrage : `docs/spec/design-annexes/j1-perimetre-demo.md`, §11 (directeur de jeu, J1-DJ3).
- Socle : `docs/evenements/systeme.md`. Structure : `content/evenements/demo/` (13 fichiers d'événement et
  `regles.yaml`). Paramètres : `params/jeu/propositions/evenements.yaml`. Mobilisation scénarisée : `docs/mecanismes/JEU-002.md`.
- Relecture : chaque événement reste `proposition` tant que `neutralite` ne l'a pas relu (§6 ci-dessous).
- **Mise à jour J1-EV2 (2026-12-14)** : corrections de la revue de neutralité J1-N8
  (`docs/neutralite/revue-evenements-demo-j1.md`, tableau du §12 : EV1 à EV8, §8) et ajustements EV-C du contrat
  du socle (ADR 0003, amendement A5 : `statu_quo`, `categorie`, `origine.sujet`, `capacites`, `cle_tirage: e6`).
  Renommages : `e02b_nouvelles_revelations.yaml` → `e02b_nouveaux_elements.yaml`,
  `e04_greve_scenarisee.yaml` → `e04_mobilisation_scenarisee.yaml`, `jeu.evenements.greve.*` →
  `jeu.evenements.mobilisation.*`, `fiche.jeu_greve_scenarisee` → `fiche.jeu_mobilisation_scenarisee`,
  `seuil.greve_points` → `seuil.mobilisation_points`, `jeu.evenements.ministre.fenetre_revelations_mois` →
  `jeu.evenements.ministre.fenetre_nouveaux_elements_mois`, option `e10.investissement_public` →
  `e10.preparer_mesure_nationale`.

## 1. Liste des événements et des chaînes

Les mois sont des mois de jeu (1 = juin 2027) ; l'indice d'affichage vaut mois − 1.

| Id | Étiquette | Chaîne | Déclencheur | Fichier | Priorité |
| --- | --- | --- | --- | --- | --- |
| `e4` | E4 | mobilisation | « Mobilisation contre la mesure » : entrée en vigueur d'une mesure dont R atteint le seuil commun (forme scénarisée ; exige `affichage.rejet_prevu`, EV1) | `e04_mobilisation_scenarisee.yaml` | 1 |
| `e4_k3` | E4 K3 | mobilisation | Appel à mobiliser d'une base (POL-004) | `e04_k3_mobilisation.yaml` | 1 |
| `e2` | E2 | ministre | Tirage mensuel, mois 3 à 11, hors mois du vote budgétaire | `e02_mise_en_cause_ministre.yaml` | 1 |
| `e2b` | E2b | ministre | Suite de `e2.soutenir` : tirage mensuel dans la fenêtre | `e02b_nouveaux_elements.yaml` | 1 |
| `e2c` | E2c | ministre | Suite de « enquête » (e2 ou e2b), un mois après ; issue tirée | `e02c_issue_enquete.yaml` | 1 |
| `e3` | E3 | ministre | Règle du §17.6 en avril, ou suite de « remplacer » un mois après | `e03_depart_ministre.yaml` | 1 |
| `e1` | E1 | saison budgétaire | Premier mois de résultats (mois 2) | `e01_cour_des_comptes.yaml` | 1 |
| `e6` | E6 | parlement | Premier mois d'examen d'un texte avec un groupe rallié ; tirage par texte | `e06_concession_groupe.yaml` | 2 |
| `e7` | E7 | conjoncture | Recettes publiées hors de la bande, dans un sens ou dans l'autre | `e07_recettes_hors_bande.yaml` | 2 |
| `e5` | E5 | hypothèse | Hypothèse déposée, budget en examen (mois 6) | `e05_avis_hcfp.yaml` | 2 |
| `e8` | E8 | conjoncture | Prime de risque publiée hors de la bande | `e08_perspective_agence.yaml` | 3 |
| `e9` | E9 | promesses | Un mois avant D1 (D2 exclu tant que la revue J1-N8, EV6, tient) | `e09_engagement_decret.yaml` | 3 |
| `e10` | E10 | territoires | Emploi d'un territoire hors de la bande, mois 8 à 12 ; tirage | `e10_site_industriel.yaml` | 3 |

`e4` et `e4_k3` sont exclusifs (capacités `crise.k3_absente` et `crise.k3`) : une partie n'a qu'une forme.
Capacités déclarées au 2026-12-14 (`regles.yaml`, `capacites`) : ni `crise.k3`, ni `affichage.rejet_prevu`, ni
`fiche.jeu_mobilisation_scenarisee`. **Aucune des deux formes d'E4 n'est donc dans la partie** tant que POL-004
n'est pas prête ou que la réserve P1-d de POL-001 et la fiche JEU-002 ne sont pas levées. Les rapports le disent :
« K3 absent, sans JEU-002 » (EV1, condition 3).

Chaque carte déclare aussi sa politique `statu_quo` (A5, point 7) : l'option qui laisse les choses en l'état, pour
le robot de référence et les tests, jamais un choix par défaut du joueur. e1 `prendre_acte` ; e2 et e2b
`enquete` ; e2c `prendre_acte` (sans suite) ou `soutenir` (reprise) ; e3 `nommer` ; e4 et e4_k3 `tenir` ; e5
`maintenir` ; e6 `refuser` ; e7 `laisser_jouer` ; e8 `ne_rien_dire` ; e9 `ne_pas_s_engager` ; e10
`ne_rien_faire`. Aucune ne dépend de la famille ni du sens d'une mesure ; à relire par `neutralite`.

## 2. Graphes des chaînes

Chaque chaîne a au moins une sortie par choix ; aucune ne boucle (le chargeur refuse un cycle de suites).

### 2.1 Chaîne « ministre » (E2 → E2b, E2c → E3) et règle d'avril

```mermaid
flowchart TD
  T[Tirage mensuel e2, mois 3 à 11, hors vote] --> E2{E2 mise en cause}
  E2 -- soutenir : coût c_s --> AO[marqueur affaire_ouverte, fenêtre W]
  AO -- tirage e2b réussi dans W --> E2b{E2b nouveaux éléments}
  AO -- fin de W sans tirage --> S1([Sortie : affaire close, ministre en poste])
  E2 -- enquête : gratuit --> EQ[marqueur enquete_en_cours, 1 mois]
  E2 -- remplacer : coût R --> DA[marqueur depart_annonce, 1 mois]
  E2b -- soutenir : coût c_s2 --> S2([Sortie : affaire close, ministre en poste])
  E2b -- enquête : gratuit --> EQ
  E2b -- remplacer : coût R, repli --> DA
  EQ --> E2c{E2c issue tirée}
  E2c -- sans_suite : prendre acte --> S3([Sortie : affaire close, ministre en poste])
  E2c -- reprise : soutenir, coût c_s2 --> S2
  E2c -- reprise : remplacer, coût R, repli --> DA
  DA --> E3{E3 départ et nomination}
  H[Avril : hypothèse non tenue et recommandation écartée, ministre qui a recommandé] --> E3
  E3 -- nommer : gratuit --> S4([Sortie : successeur avec l'autre trait])
```

Sorties par voie de jeu : loyauté (S1, S2), pari (S3, ou S2 après reprise), sécurité (S4). Le successeur
recommande selon son propre trait aux dépôts suivants ; s'il arrive entre le dépôt et avril, la branche
« hypothèse » d'E3 ne s'applique plus (personne n'a recommandé l'hypothèse en cours).

### 2.2 Chaîne « mobilisation » (E4)

```mermaid
flowchart TD
  D[Dépôt : bandeau R et seuil] --> V[Entrée en vigueur de la mesure]
  V -- R au moins égal au seuil, délai minimal écoulé --> E4{E4 mobilisation}
  V -- R sous le seuil --> X([Aucune mobilisation])
  E4 -- tenir : coût f de R --> S1([Sortie : la mesure reste])
  E4 -- amender : gratuit --> EA[marqueur engagement_amendement, délai]
  EA -- texte déposé à temps, R de la mesure amendée sous le seuil, coûts ordinaires --> S2([Sortie : mesure amendée])
  EA -- aucun texte à l'échéance --> P[coût de tenir débité, dans la limite du plancher] --> S1
  E4 -- suspendre : prix ordinaire du retrait --> R[Retrait : une mesure]
  R -- R du retrait au moins égal au seuil --> V
  R -- sinon --> S3([Sortie : mesure retirée])
```

Le retrait est une mesure : s'il fait assez de perdants, il peut lui-même ouvrir une mobilisation, après le délai
minimal. C'est la même règle dans les deux sens. Le texte d'amendement aussi.

« Reculer » (revue J1-N8, EV3) : le texte ramène des paramètres de la mesure vers leur valeur d'avant, sans la
dépasser, et le rejet prévu R de la mesure amendée, recalculé par POL-001, passe sous le seuil commun. Le dépôt
suffit ; l'adoption n'est pas exigée (JEU-002, équation 4).

### 2.3 Chaîne « hypothèse » (E5, puis avril)

```mermaid
flowchart LR
  DEP[Dépôt du budget avec une hypothèse] --> E5{E5 avis, mois suivant}
  E5 -- maintenir --> AV[Avril : résolution §17.6]
  E5 -- revenir à la centrale --> AV
  E5 -- étude sur la croissance --> AV
  AV -- non tenue et recommandation écartée --> E3[E3]
  AV -- sinon --> S([Sortie : gain ou perte de l'enjeu, ministre en poste])
```

### 2.4 Chaîne « promesses » (E9)

```mermaid
flowchart LR
  C[Un mois avant D1] --> E9{E9}
  E9 -- s'engager sur la demande A ou B --> M[marqueur engagement jusqu'au décret]
  E9 -- ne pas s'engager --> S0([Sortie])
  M --> DEC[Carte du décret : le bandeau montre le coût de rupture, si contrepartie]
  DEC -- option engagée --> S1([Sortie : engagement tenu])
  DEC -- autre option --> S2([Sortie : engagement rompu, coût de rupture])
```

### 2.5 Événements sans chaîne

E1, E6, E7, E8, E10 n'ont pas de suite : chacun a ses sorties dans ses options. E6 a une réponse tirée
(contre-proposition), rendue dans « ce qui a changé », sans nouvel événement.

## 3. Calendrier et fréquences attendues

### 3.1 Mois où chaque événement peut tomber

| Indice (mois) | Calendrier | Candidats possibles |
| --- | --- | --- |
| 1 (juillet) | Résultats ; session extraordinaire | E1 (certain), E7, E8 |
| 2 (août) | — | E2 |
| 3 (septembre) | Cadrage budgétaire | E2, E4 (texte de juillet en vigueur) |
| 4 (octobre) | Résultats ; dépôt du budget | E2, E7, E8, E4 |
| 5 (novembre) | D2 | E5, E9 (avant D1), E6, E2, E4 |
| 6 (décembre) | Vote ; D1 | E5 reporté, E6, E4 (pas E2) |
| 7 (janvier) | Résultats ; entrée en vigueur du budget | E4, E7, E8, E10, E2 |
| 8 (février) | — | E2, E4, E10 |
| 9 (mars) | — | E2, E4, E10 |
| 10 (avril) | Résultats ; résolution de l'hypothèse | E3, E4, E7, E8, E10, E2 |
| 11 (mai) | — | Reportés, E10, E4 |
| 12 | Bilan d'étape | Aucun événement |

L'automne (indices 4 à 6) et avril sont les mois chargés : c'est là que le plafond et les priorités travaillent.

### 3.2 Estimation, à mesurer par les robots

Estimation de designer, avant toute campagne, pour un joueur qui dépose un budget et un texte ordinaire. Elle
sert à dire si la visée de 4 à 6 événements par partie est atteignable, pas à fixer un seuil.

| Événement | Fréquence sans plafond (par partie) | Raisonnement |
| --- | --- | --- |
| E1 | 1 | Calendrier |
| E2 | 0,50 | p = 0,083 sur 8 mois éligibles |
| E2b | ≈ 0,1 | 0,5 × part des soutiens × 0,23 |
| E2c | ≈ 0,15 | 0,5 × part des enquêtes |
| E3 | 0,3 à 0,5 | Avril : un joueur qui choisit au hasard écarte la recommandation 2 fois sur 3, et l'hypothèse échoue alors 3 fois sur 8 à 5 fois sur 8 selon le trait ; plus les remplacements |
| E4 | à mesurer | Dépend de la distribution de R des textes joués |
| E5 | 1 | Si la règle §17.6 est livrée et le budget déposé |
| E6 | 0,5 à 1 | 1 chance sur 2 par texte avec un groupe rallié |
| E7, E8 | 0,6 chacun environ | Une publication sort de la bande à 80 % environ une fois sur 5 ; 4 publications ; délai minimal de 6 mois |
| E9 | ≤ 1 | Avant D1 seulement (EV6) ; tombe s'il est reporté |
| E10 | 0,75 | 1 chance sur 2 sur chacun des 2 mois éligibles |
| **Total** | **≈ 6 à 7** | Avant plafond et reports ; sans E4 tant qu'aucune de ses formes n'est dans la partie |

Le total dépasse la visée de 4 à 6. Le plafond mensuel en retire une partie (reports qui tombent, E9 surtout).
Si les robots mesurent plus de 6 événements affichés par partie, les leviers, dans l'ordre : le délai minimal
de la conjoncture (E7, E8), puis la probabilité d'E10 (la seule occurrence d'E9, avant D1, est acquise depuis
EV6). Ce sont des paramètres communs, sans effet sur la symétrie.

## 4. Coûts de la chaîne « ministre » : aucune option dominée en espérance

Notations : `p` probabilité mensuelle (0,083), `W` fenêtre (3 mois), `P_W = 1 − (1 − p)^W = 0,229`, `c_s` soutien
(4), `c_s2` soutien renouvelé (8), `R` remaniement (8), `q` enquête sans suite (1/4).

| Option en E2 | Coût attendu | Variance | Ce que le joueur achète |
| --- | --- | --- | --- |
| Soutenir | `c_s + P_W × min(c_s2, R)` = 4 + 0,229 × 8 = **5,8** | Moyenne | Garder la ministre et son trait (loyauté) |
| Enquête | `(1 − q) × min(c_s2, R)` = 0,75 × 8 = **6,0** | Forte (0 ou 8) | Un mois, et une chance de tout clore sans coût (pari) |
| Remplacer | `R` = **8,0** | Nulle | La certitude, et l'autre trait (sécurité) |

Le remplacement coûte plus en espérance : c'est le prix de la certitude, dans une ressource dont le manque bloque
les actions. Il apporte aussi l'autre trait, donc l'autre recommandation au dépôt. Le gain moyen de l'hypothèse
étant nul (§17.6), le trait n'a pas de valeur moyenne : seulement une valeur d'information.

**Écart au cadrage (à trancher par `directeur-jeu`).** Le cadrage dit : après une enquête qui ne clôt pas
l'affaire, « retour aux choix 1 et 2 ». Aux coûts d'E2, l'enquête gratuite coûterait en espérance
`(1 − q) × E[soutien]` = 4,4 < 5,8 : elle dominerait le soutien. D'où la proposition : après reprise, les choix
reviennent aux coûts d'E2b (soutien renouvelé). `q` est dérivé pour égaliser à peu près enquête et soutien
(q = 0,27, arrondi à 1/4). Si un coût change, `q` se recalcule par la même formule.

**E4.** Tenir coûte `entier(8 × min(1, R / R_sat))` : 4 au seuil, 8 au-delà de R_sat. Amender ne coûte rien tout
de suite, mais engage à déposer un texte qui ramène la mesure sous le seuil (EV3), aux coûts ordinaires ; sans ce
texte, le coût de tenir tombe à l'échéance. Un pas minimal sur un seul paramètre ne suffit plus : amender n'est
plus une formalité, et une mesure à un taux et un barème ont la même exigence. Suspendre coûte le prix d'un retrait, dont le rejet de ceux qui perdent au retrait. Aucune option
n'est gratuite sans contrepartie.

## 5. E9 : pistes de contrepartie pour `game-designer-systemes`

Sans contrepartie, s'engager ne fait que créer un risque de coût : l'option serait toujours dominée. E9 reste
donc un choix de récit, sans coût de rupture, tant qu'une règle n'est pas validée. Pistes, à juger par
`game-designer-systemes` et `neutralite` :

1. **Payer d'avance, au prix du jour.** S'engager débite tout de suite la composante de rejet prévu de l'option
   engagée, calculée sur l'état du moment ; au décret, cette option ne coûte plus rien, les autres coûtent leur
   prix plus la rupture. Contrepartie : la certitude du prix. Risque : ce n'est pas un gain en espérance.
2. **Allié de négociation** (forme admise par la revue J1-N8, EV6, point 4). S'engager sur une option réduit d'un
   point le coût de ralliement, au texte suivant, du groupe parlementaire dont la **position sur le levier du
   décret** (POL-003) est la plus proche de l'option engagée. La règle lit la distance de POL-003 entre la
   position de chaque groupe sur le levier et l'option engagée, la même pour les deux demandes. **Aucune table
   « organisation → groupe parlementaire »** : elle attribuerait un camp à des organisations sociales.

## 6. Fiche de symétrie

| Événement | Touche un camp ? | Type | Miroir ou raison de son absence | Probabilité | Ampleur | Coût |
| --- | --- | --- | --- | --- | --- | --- |
| E1 | Non | Deux sens dans l'événement | Au-dessus ou au-dessous de la trajectoire, même texte à trous | Certain (calendrier) | — | Options gratuites |
| E2 | Non (une personne du gouvernement du joueur, quelle que soit sa famille) | Indépendance | Pas d'inverse : probabilité commune, sujet tiré dans une liste fermée de conduites, aucun fait sur la famille, la voie, le trait ou la politique | Paramètre unique | — | Mêmes coûts pour tous |
| E2b, E2c | Non | Indépendance | Suites de E2, mêmes règles | Même p ; q commun | — | Mêmes coûts |
| E3 | Non | Indépendance | Règle §17.6 identique pour les trois hypothèses (gain moyen nul) ; successeur tiré d'une réserve commune | Règle | — | Aucun coût propre |
| E4 | Oui : la mesure du joueur et ceux qui y perdent | Indépendance du sens | Le déclencheur ne lit que R : une baisse de dépense et une hausse d'impôt de même R mobilisent pareil ; un retrait aussi (tests T3, T4). Asymétrie réelle par groupe non modélisée, dite dans la simplification (neutralité, EV2) | Déterministe sur R public | Seuil commun | Tenir : fonction commune de R ; amender : R de la mesure amendée sous le seuil, pour toute mesure (EV3) ; suspendre : prix ordinaire |
| E4 K3 | Oui | Indépendance | POL-004 : seuil commun à toutes les bases et toutes les mesures, forme liée à la base | Déterministe (seuil caché) | Seuil commun | Comme E4 |
| E5 | Non | Deux sens dans l'événement | Au-dessus ou au-dessous de la médiane ; revenir à la centrale existe pour les deux extrêmes | Certain après dépôt | — | Gratuit, gain moyen nul |
| E6 | Oui : un groupe parlementaire | Deux sens dans l'événement | N'importe quel groupe, dans le sens de sa position ; même distance, même demande et même probabilité d'accepter ; égalité de distance départagée par un tirage indexé, jamais par l'id seul (EV8) | Paramètre commun par texte | Règle commune (POL-003) | Contre-proposition : coût commun |
| E7 | Non | Deux sens dans l'événement | Plus-values et moins-values, même seuil (bord de bande) | Celle de la bande | — | Options gratuites |
| E8 | Non | Deux sens dans l'événement | Perspective abaissée ou relevée, même seuil | Celle de la bande | — | Options gratuites |
| E9 | Oui : deux parties d'une négociation | Deux sens dans l'événement | Les deux demandes dans le même événement, au même rang, ordre selon la parité de la graine. Demandes sourcées ; D2 exclu tant que la référence et les parties ne sont pas sourcées (EV6) | Calendrier | — | Même coût de rupture pour les deux |
| E10 | Un territoire | Deux sens dans l'événement | Fermeture sur une sortie par le bas, ouverture sur une sortie par le haut ; même règle de choix du territoire (écart normalisé en valeur absolue). Aucun levier présélectionné (EV7) | Paramètre commun | — | Options gratuites |

Ce qui garantit la fiche sans relecture au cas par cas : le schéma n'a aucun fait sur la famille, la voie,
l'arbre ou le sens d'une mesure ; `publication.hors_bande` n'accepte que `sens: les_deux` ; aucune valeur n'est
écrite dans un événement. Ce qui reste à relire par `neutralite` : les textes (§7), les sources des demandes d'E9
pour D1, le champ `statu_quo` de chaque carte (A5, point 7), et les quatre sujets de mise en cause d'E2 (déjà
relus au design §17.1).

## 7. Emplacements demandés à `narrative-designer`

Catalogue : `content/i18n/fr/evenements/demo.yaml` (titres, options, simplifications, marqueurs, mentions
communes). Corps : définitions des fragments dans `content/textes/evenements.yaml`, textes dans
`content/i18n/fr/textes/evenements.yaml`, une occasion par événement. Types des emplacements : ADR 0008, point
3.3. Règles : vocabulaire descriptif (§11.1 du cadrage), aucun adjectif de jugement sur un écart, même texte
dans les deux sens (un `select` sur le sens, jamais deux phrases), aucune personne réelle ; seule la ministre est
nommée. Le corps d'une carte reçoit tout son contexte, différé compris (A5, point 8).

Règles de la revue J1-N8, à tenir dans les fragments (relus ensuite par `neutralite`, par paires) :
- **Chaîne de la ministre (EV5).** Titre d'E2b : « Nouveaux éléments ». Les corps disent « mise en cause »,
  « fait l'objet d'un signalement », « l'enquête » ; jamais « révélations », « scandale », « a détourné »,
  « fraude » ni « faute ». Le sujet `conflit_interets` ne nomme ni un secteur ni un type d'organisation. La phrase
  qui décrit la conduite est la même pour les deux traits ; le trait ne change qu'une phrase séparée (réaction,
  ton) : table de couverture sujet × trait. La lettre de la branche « affaire » d'E3 dit que la ministre quitte le
  gouvernement « à la suite de sa mise en cause », sans rien dire de sa culpabilité. « Affaire close » est
  acceptable ; jamais « blanchie » ni « classée faute de preuves ». Forme courte de la carte de fin : « Ministre
  mise en cause ».
- **Mobilisation (EV2).** Titre d'E4 : « Mobilisation contre la mesure ». Le corps décrit « des appels à
  manifester » et cite les segments qui perdent le plus ; le mot « grève » n'apparaît que dans la forme K3, quand
  la base est celle des salariés ou de la fonction publique. `evenements.e4.simplification` dit les cinq points de
  JEU-002, « Limites » (perte moyenne et non capacité des groupes ; agents publics face à un gel de leur
  rémunération ; réactions hors de la rue ; version par groupe qui attend ses données ; aucun effet sur la
  production, l'opinion ni la prime de risque), avec des exemples dans les deux directions.
- **E9 (EV6).** Les deux demandes ont la même longueur et le même registre. Un engagement rompu se dit sans
  jugement (« Vous vous étiez engagé sur ⟨option⟩ ; le décret retient ⟨option⟩ »), jamais « promesse trahie ».
  Aucun fragment pour `decret: d2` tant qu'E9 ne s'ouvre pas avant D2.
- **E10 (EV7).** L'option « Préparer une mesure nationale » ne nomme aucun levier ni aucun remède.
- **E1, E5, E7, E8** : règles d'écriture du §9 de la revue (constat chiffré, positions sans « optimiste » ni
  « réaliste », ni « bonne surprise » ni « mauvaise nouvelle », notation sans jugement d'autorité).

| Événement | Clés (sous `evenements.<id>.`) | Occasion du corps : variables | Emplacements (type) |
| --- | --- | --- | --- |
| e1 | `titre` ; `options.etude`, `.brouillon`, `.prendre_acte` | `comparaison` (presente, absente), `sens_ecart` | `solde_prevu` (taux), `solde_prevu_bande` (taux, deux bornes), `trajectoire` (taux), `ecart` (points), `sens_ecart` (sens) |
| e2 | `titre` ; `options.soutenir`, `.remplacer`, `.enquete` ; `simplification` | `sujet` (4 conduites), `trait` | `ministre` (entité personnage) |
| e2b | `titre` (« Nouveaux éléments ») ; `options.soutenir`, `.remplacer`, `.enquete` | `sujet` (repris d'e2), `trait` | `ministre` |
| e2c | `titre` ; `options.prendre_acte`, `.soutenir`, `.remplacer` | `issue` (sans_suite, reprise), `sujet`, `trait` | `ministre` |
| e3 | `titre` ; `options.nommer` | `cause` (hypothese, affaire), `trait`, `hypothese`, `recommandee_aurait_echoue` | `ministre`, `successeur` (personnages), `seuil_final`, `valeur_publiee` (taux), `canal_dominant` (entité indicateur) |
| e4 | `titre` (« Mobilisation contre la mesure ») ; `options.tenir`, `.amender`, `.suspendre` ; `simplification` | — | `leviers` (entités levier), `rejet_prevu`, `seuil` (entiers), `segments` (entités segment), `mois_effet` (mois), `leviers_biais_affiche` (entités levier : une ligne `demo.levier.biais_affiche` par levier, EV4) |
| e4_k3 | `titre` ; `options.tenir`, `.amender`, `.suspendre` | `forme` (greve, blocages_manifestations) | `base` (entité base), `leviers`, `rejet_prevu`, `leviers_biais_affiche` (EV4) |
| e5 | `titre` ; `options.maintenir`, `.revenir_centrale`, `.etude_croissance` | `position` (au_dessous, au_niveau, au_dessus) | `seuil_provisoire` (taux) |
| e6 | `titre` ; `options.accepter`, `.refuser`, `.contre_proposer` | — | `groupe` (entité parti), `levier`, `valeur_actuelle`, `valeur_demandee` (type de l'unité du levier) |
| e7 | `titre` ; `options.laisser_jouer`, `.texte_rectificatif`, `.affecter` | `sens` | `sens`, `valeur`, `bande`, `ecart` (montants), `impot_principal` (entité levier) |
| e8 | `titre` ; `options.trajectoire`, `.etude_dette`, `.ne_rien_dire` ; `simplification` | `sens` | `sens`, `valeur`, `bande` (points), `conseillers_k1` (entier) |
| e9 | `titre` ; `options.engager_partie_a`, `.engager_partie_b`, `.ne_pas_s_engager` | `decret` (d1 seulement tant qu'EV6 tient) | `mois_decret` (mois), `parties` (entités institution) |
| e10 | `titre` ; `options.se_rendre_sur_place`, `.preparer_mesure_nationale`, `.ne_rien_faire` ; `simplification` | `sens` (baisse = fermeture, hausse = ouverture) | `sens`, `territoire` (entité), `ecart` (points) |

Clés communes :
- `evenements.marqueurs.<m>.libelle` et `.echeance`, pour `affaire_ouverte` (avec la probabilité mensuelle en
  taux), `enquete_en_cours`, `depart_annonce`, `engagement_amendement` (avec le coût à l'échéance), `engagement`
  (avec le décret et le coût de rupture) ; emplacements `fin` (mois), `cout` (entier), `probabilite` (taux) ;
- `evenements.commun.recit` (« choix de récit », sur toute option `recit: true`) ;
- `evenements.commun.couts_ordinaires` (option qui ouvre l'atelier ou les études) ;
- `evenements.commun.repli` (coût ramené au capital disponible ; emplacement `cout`) ;
- `evenements.commun.affaire_close` (ligne de « ce qui a changé ») ; `evenements.commun.reponse_groupe` (réponse
  à une contre-proposition, `select` sur acceptée ou refusée) ;
- pour le bandeau du dépôt (avec `ux-designer`) : `atelier.bandeau.seuil_mobilisation`, emplacements `seuil`,
  `rejet_prevu` et `cout_tenir` (entiers). Dans la forme scénarisée, la mobilisation est **certaine** au-delà du
  seuil (sauf délai minimal) : le texte dit « Au-delà de ⟨seuil⟩ points, une mobilisation suivra l'entrée en
  vigueur ; tenir coûtera alors ⟨cout_tenir⟩ », pas « est probable » (EV1, condition 5) ;
- `atelier.bandeau.recul_mesure` (bandeau d'un texte en préparation, tant qu'un engagement d'amender est ouvert) :
  « R de la mesure après ce texte : ⟨rejet_prevu_apres⟩, seuil ⟨seuil⟩ » (EV3).

Volume : 13 titres, 37 libellés d'option, 4 simplifications, 10 libellés de marqueur, 6 mentions communes, 2 clés de bandeau, et
les fragments des 13 occasions (au moins une variante par valeur de chaque variable, soit environ 45 fragments).

## 8. Écarts au cadrage

| # | Écart | Raison | À trancher par |
| --- | --- | --- | --- |
| 1 | Enquête reprise : choix aux coûts d'E2b | Sinon l'enquête gratuite domine le soutien (§4) | `directeur-jeu` |
| 2 | E10 : médiation sans coût, choix de récit | Un coût sans effet calculable serait un malus écrit (règle 1) | `directeur-jeu` |
| 3 | E4 : « amender » crée un engagement à échéance | Sinon « amender », gratuit, domine « tenir » | `directeur-jeu`, `game-designer-systemes` |
| 4 | Un seul E3 pour les trois causes ; après « remplacer », la nomination vient un mois plus tard | Un seul chemin de code ; « un mois après » du cadrage | `directeur-jeu` |
| 5 | E9 : coût de rupture seulement avec une contrepartie validée | Sans elle, s'engager serait toujours dominé (§5) | `game-designer-systemes` |
| 6 | E5 paraît au mois 6 (novembre), pas au mois 5 | Le dépôt est traité au pas qui suit le mois du dépôt | `directeur-jeu` |
| 7 | E8 lit la prime de risque, pas le taux de l'OAT | Seule la prime de risque est publiée par JEU-001 | `eco-macro` |
| 8 | E10 : tirage commun et fenêtre en paramètres | Une sortie de bande dans un des territoires est presque certaine à chaque publication | `game-designer-equilibrage` |
| 9 | E6 : tirage une fois par texte | Le cadrage ne fixe pas de fréquence | `game-designer-equilibrage` |
| 10 | Paramètres dans `params/jeu/propositions/` | Ne pas périmer le paquet ni les références de déterminisme (systeme.md, §15.3) | `manager` |
| 11 | Fiche de la mobilisation scénarisée : `JEU-002` (pas `JEU-GREVE`) | Convention `[A-Z]+-\d{3}` imposée par `check_tracabilite` ; numéro à confirmer si la fiche de l'hypothèse le prend avant | `manager` |
| 12 | E4 s'appelle « Mobilisation contre la mesure », sans « grève » (cadrage §11.3, E4, « Forme ») | Revue J1-N8, EV2, point 1 | `directeur-jeu` (cadrage) |
| 13 | E2b s'appelle « Nouveaux éléments » (cadrage : « nouvelles révélations ») | Revue J1-N8, EV5, point 1 | `directeur-jeu` (cadrage) |
| 14 | E9 ne s'ouvre qu'avant D1 (cadrage : avant D2, puis avant D1) | Revue J1-N8, EV6 : D2 sans référence ni parties sourcées | `politologue` (sources de D2), `directeur-jeu` |
| 15 | E10 : « Préparer une mesure nationale », sans levier présélectionné (cadrage : investissement public) | Revue J1-N8, EV7, correction a ; la variante b reste au choix du directeur de jeu | `directeur-jeu` |

## 9. Conditions de neutralité de la mobilisation scénarisée (revue J1-N8, EV1 et EV4)

JEU-002 n'est acceptable qu'avec sept conditions. La fiche les détaille, avec la spécification des tests T1 à T10
et les critères d'acceptation A1 à A4 (`docs/mecanismes/JEU-002.md`).

| # | Condition | Où elle est tenue |
| --- | --- | --- |
| 1 | R exposé : e4 exige `affichage.rejet_prevu` ; le chargeur refuse `fiche.jeu_mobilisation_scenarisee` sans elle | `e04_mobilisation_scenarisee.yaml`, schéma, test T1 |
| 2 | Exclusivité de `crise.k3` et `crise.k3_absente`, et des instances `e4` et `e4_k3` | Schéma de `regles.yaml` (`capacites`), chargeur (A5, point 9), test T2 |
| 3 | Libellé des rapports : « K3 absent, mobilisation scénarisée JEU-002 active » ou « K3 absent, sans JEU-002 » | Rapports de campagne (`testeur-de-jeu`, `game-designer-equilibrage`) ; systeme.md §12 |
| 4 | Encadré de POL-004 mis en cohérence (coût commun, fonction du rejet prévu, dans la forme scénarisée) | `politologue`, avant la validation de JEU-002 |
| 5 | Le saut au seuil se lit au dépôt : deux prix dans le bandeau | Clé `atelier.bandeau.seuil_mobilisation` (§7) ; critère A2 ; `ux-designer`, `dev-interface` |
| 6 | Mesure par voie, robot du statu quo compris (mobilisations, capital payé, options) ; option de D2 par robot (EV2, point 4) | systeme.md §12, mesures de campagne |
| 7 | Tests écrits avant toute partie, dont les miroirs « hausse et baisse » et « mesure et retrait » | JEU-002, T3 et T4 |
| EV4 | **Biais R1 sur la carte d'E4** : la ligne `demo.levier.biais_affiche` figure sur la carte pour un levier à biais affiché. Critère d'acceptation A1 pour `dev-interface` et `qa`. **Bloquant** : une carte d'E4 livrée sans ce test fait de la réserve une RÉSERVE BLOQUANTE | Contexte `leviers_biais_affiche` de e4 et e4_k3 ; JEU-002, A1 |
