# Événements de la démo « Budget 2028 » : chaînes, graphes, symétrie et textes demandés

- Auteur : `designer-evenements` (version du prompt 1), tâche J1-EV1, 2026-12-14. Statut : **proposition**.
- Cadrage : `docs/spec/design-annexes/j1-perimetre-demo.md`, §11 (directeur de jeu, J1-DJ3).
- Socle : `docs/evenements/systeme.md`. Structure : `content/evenements/demo/` (15 fichiers d'événement et
  `regles.yaml`) et `content/evenements/voix/` (règle de voix G6, J1-EV3). Paramètres : `params/jeu/propositions/evenements.yaml`. Mobilisation scénarisée : `docs/mecanismes/JEU-002.md`.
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
- **Mise à jour J1-EV3 (2026-12-15)** : arbitrages du directeur de jeu (J1-DJ5, annexe §13.1, §13.2, §13.4), friction 3
  de `docs/experience/frictions.md` et demandes de `narrative-designer` (J1-N10). Titres d'E4 et d'E2b
  (`e02b_nouveaux_elements.yaml` → `e02b_nouvelle_mise_en_cause.yaml`) ; E9 seulement avec une contrepartie validée ;
  E10 en variante b avec repli sur a ; démo publique sans mobilisation à choix, nouveau plancher et nouvelle coupe
  (§5 bis) ; rendez-vous de février (E11) et de mars (E12) ; faits datés pour les reports ; voix G6
  (`content/evenements/voix/`, §2.7 et `systeme.md` §17) ; contextes demandés par `narrative-designer` (§7) ; un
  catalogue par carte (§7).

## 1. Liste des événements et des chaînes

Les mois sont des mois de jeu (1 = juin 2027) ; l'indice d'affichage vaut mois − 1.

| Id | Étiquette | Chaîne | Déclencheur | Fichier | Priorité |
| --- | --- | --- | --- | --- | --- |
| `e4` | E4 | mobilisation | « Mobilisation contre la mesure » : entrée en vigueur d'une mesure dont R atteint le seuil commun (forme scénarisée ; exige `affichage.rejet_prevu`, EV1). **Démo interne seulement** (J1-DJ5, §13.2) | `e04_mobilisation_scenarisee.yaml` | 1 (hors plancher) |
| `e4_k3` | E4 K3 | mobilisation | Appel à mobiliser d'une base (POL-004) ; titre selon la base : « Grève », « Blocages » ou « Mobilisation contre la mesure » | `e04_k3_mobilisation.yaml` | 1 (si K3 prête) |
| `e2` | E2 | ministre | Tirage mensuel, mois 3 à 11, hors mois du vote budgétaire | `e02_mise_en_cause_ministre.yaml` | 1 |
| `e2b` | E2b | ministre | « Nouvelle mise en cause » : suite de `e2.soutenir`, tirage mensuel dans la fenêtre | `e02b_nouvelle_mise_en_cause.yaml` | 1 |
| `e2c` | E2c | ministre | Suite de « enquête » (e2 ou e2b), un mois après ; issue tirée | `e02c_issue_enquete.yaml` | 1 |
| `e3` | E3 | ministre | Règle du §17.6 en avril, ou suite de « remplacer » un mois après | `e03_depart_ministre.yaml` | 1 |
| `e1` | E1 | saison budgétaire | Premier mois de résultats (mois 2) | `e01_cour_des_comptes.yaml` | 1 |
| `e6` | E6 | parlement | Premier mois d'examen d'un texte avec un groupe rallié ; tirage par texte | `e06_concession_groupe.yaml` | 2 |
| `e7` | E7 | conjoncture | Recettes publiées hors de la bande, dans un sens ou dans l'autre | `e07_recettes_hors_bande.yaml` | 2 |
| `e5` | E5 | hypothèse | Hypothèse déposée, budget en examen (mois 6) | `e05_avis_hcfp.yaml` | 2 |
| `e8` | E8 | conjoncture | Prime de risque publiée hors de la bande | `e08_perspective_agence.yaml` | 3 |
| `e9` | E9 | promesses | Un mois avant D1 (D2 exclu tant que la revue J1-N8, EV6, tient) ; **exige une contrepartie validée avant le 18 janvier 2027**, sinon absent | `e09_engagement_decret.yaml` | 3 |
| `e10` | E10 | territoires | Emploi d'un territoire hors de la bande, mois 8 à 12 ; tirage ; variante b (deux leviers au même rang) ou a | `e10_site_industriel.yaml` | **2**, hors coupe |
| `e11` | E11 | saison budgétaire | Rendez-vous de février : solde public de l'année close, situé dans la bande des conseillers ; repli (rang le plus bas, report jamais) | `e11_solde_de_l_annee.yaml` | 3 (proposition) |
| `e12` | E12 | hypothèse | Rendez-vous de mars : un mois avant le verdict du pari d'octobre ; repli | `e12_avant_le_verdict.yaml` | 3 (proposition) |

Hors cartes : **voix G6** (`content/evenements/voix/g6_entree_en_vigueur.yaml`) : deux voix partisanes à chaque
entrée en vigueur d'une mesure, sans choix, sans effet, hors plafond (§2.7).

`e4` et `e4_k3` sont exclusifs (capacités `crise.k3_absente` et `crise.k3`) : une partie n'a qu'une forme.
Capacités déclarées au 2026-12-15 (`regles.yaml`, `capacites`) : ni `crise.k3`, ni `affichage.rejet_prevu`, ni
`fiche.jeu_mobilisation_scenarisee`, ni `regle.contrepartie_engagement`, ni `regle.revision_hypothese`. Cartes
présentes dans le **paquet public** : e1, e2, e2b, e2c, e3, e5, e6, e7, e8, e10, e11, e12 (E9 attend sa contrepartie).
**Démo sans mobilisation à choix** (J1-DJ5, §13.2) : si, au 15 février 2027, ni K3 n'est prête ni la réserve P1-d
n'est levée, aucune forme d'E4 n'entre dans la démo publique. Aucune forme de contournement n'est admise : ni une
mobilisation qui lirait un substitut du rejet prévu (perte mécanique, coût en capital, part de perdants), ni une
mobilisation tirée au hasard sans lien avec l'ampleur de la mesure. Le **paquet interne** ajoute
`capacites_demo_interne` (`affichage.rejet_prevu`, `fiche.jeu_mobilisation_scenarisee`) dès que les tests T1 à T10
de JEU-002 sont verts : E4 scénarisée y vit avec la mention « réserve P1 », et le panel et les robots jouent chaque
semaine une partie avec E4 et une sans (§13.6 de l'annexe). Les rapports le disent : « K3 absent, mobilisation
scénarisée JEU-002 active » ou « K3 absent, sans JEU-002 » (EV1, condition 3).

Chaque carte déclare aussi sa politique `statu_quo` (A5, point 7) : l'option qui laisse les choses en l'état, pour
le robot de référence et les tests, jamais un choix par défaut du joueur. e1 `prendre_acte` ; e2 et e2b
`enquete` ; e2c `prendre_acte` (sans suite) ou `soutenir` (reprise) ; e3 `nommer` ; e4 et e4_k3 `tenir` ; e5
`maintenir` ; e6 `refuser` ; e7 `laisser_jouer` ; e8 `ne_rien_dire` ; e9 `ne_pas_s_engager` ; e10
`ne_rien_faire` ; e11 `prendre_acte` ; e12 `attendre`. Aucune ne dépend de la famille ni du sens d'une mesure ; à
relire par `neutralite`.

## 2. Graphes des chaînes

Chaque chaîne a au moins une sortie par choix ; aucune ne boucle (le chargeur refuse un cycle de suites).

### 2.1 Chaîne « ministre » (E2 → E2b, E2c → E3) et règle d'avril

```mermaid
flowchart TD
  T[Tirage mensuel e2, mois 3 à 11, hors vote] --> E2{E2 mise en cause}
  E2 -- soutenir : coût c_s --> AO[marqueur affaire_ouverte, fenêtre W]
  AO -- tirage e2b réussi dans W --> E2b{E2b nouvelle mise en cause}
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
  M12[Mars : E12, rappel du pari ; révision au prix du mois si la règle existe] -.-> H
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
  E5 -- maintenir --> M12{E12, mars : un mois avant le verdict}
  E5 -- revenir à la centrale --> M12
  E5 -- étude sur la croissance --> M12
  M12 -- préparer la trajectoire : atelier --> AV[Avril : résolution §17.6]
  M12 -- attendre --> AV
  M12 -- réviser vers la centrale, au prix du mois, si regle.revision_hypothese --> AV
  AV -- non tenue et recommandation écartée --> E3[E3]
  AV -- sinon --> S([Sortie : gain ou perte de l'enjeu, ministre en poste])
```

### 2.4 Chaîne « promesses » (E9)

```mermaid
flowchart LR
  C[Un mois avant D1] --> E9{E9}
  E9 -- s'engager sur la demande A ou B --> M[marqueur engagement jusqu'au décret]
  E9 -- ne pas s'engager --> S0([Sortie])
  M --> DEC[Carte du décret : le bandeau montre le coût de rupture]
  DEC -- option engagée --> S1([Sortie : engagement tenu, contrepartie acquise])
  DEC -- autre option --> S2([Sortie : engagement rompu, coût de rupture])
  S1 --> V[Voix G6 à l'entrée en vigueur : la partie dont la demande est retenue s'en félicite, l'autre grince]
  S2 --> V
```

E9 n'existe que si la capacité `regle.contrepartie_engagement` est déclarée (J1-DJ5, §13.1) : un engagement sans
enjeu serait un faux choix.

### 2.5 Événements sans chaîne

E1, E6, E7, E8, E10 et E11 n'ont pas de suite : chacun a ses sorties dans ses options. E6 a une réponse tirée
(contre-proposition), rendue dans « ce qui a changé », sans nouvel événement.

### 2.6 E10 : variante b et repli sur a

```mermaid
flowchart TD
  P[Publication de l'emploi, janvier ou avril : un territoire hors de sa bande, tirage e10] --> Q{Les deux leviers exposés ?}
  Q -- oui : variante b --> B[Options : levier de dépense, levier de prélèvement sur la production, ordre selon la parité de la graine ; médiation ; ne rien faire]
  Q -- non : variante a --> A[Options : médiation ; préparer une mesure nationale, sans levier ; ne rien faire]
  B --> AT([Atelier ouvert sur le levier choisi, sans valeur, coûts ordinaires au dépôt])
  A --> AT2([Atelier ouvert sans levier])
  B --> R([Récit ou rien])
  A --> R
```

Aujourd'hui `allegements_cotisations_patronales` n'a pas de paramètre légal inscrit (`params/jeu/perimetre/leviers.yaml`) :
la partie sert la variante a, et passera seule en b le jour où les deux leviers seront exposés.

### 2.7 Voix G6 (hors cartes)

```mermaid
flowchart LR
  F[Fait public : une mesure entre en vigueur] --> C{Décret à parties déclarées ?}
  C -- oui --> PD[Candidats : les parties ; position : leur demande]
  C -- non --> PG[Candidats : tous les groupes ; position : POL-003]
  PD --> D[δ = distance après − distance avant, sur les leviers de la mesure]
  PG --> D
  D --> V[Voix qui s'en félicite : δ minimal ; voix qui grince : δ maximal ; égalité : tirage du flux des textes]
  V --> FIL([« Ce qui a changé » et journal : une ligne chacune, sans nombre, sans pause, sans effet])
```

Spécification complète : `systeme.md`, §17.

## 3. Calendrier et fréquences attendues

### 3.1 Mois où chaque événement peut tomber

| Indice (mois) | Calendrier | Candidats possibles |
| --- | --- | --- |
| 1 (juillet) | Résultats ; session extraordinaire | E1 (certain), E7, E8 |
| 2 (août) | — | E2 |
| 3 (septembre) | Cadrage budgétaire | E2, E4 (texte de juillet en vigueur) |
| 4 (octobre) | Résultats ; dépôt du budget | E2, E7, E8, E4 |
| 5 (novembre) | D2 | E5, E9 (avant D1, s'il a sa contrepartie), E6, E2, E4 |
| 6 (décembre) | Vote ; D1 | E5 reporté, E6, E4 (pas E2) |
| 7 (janvier) | Résultats ; entrée en vigueur du budget ; voix G6 | E4, E7, E8, E10, E2, E6 (texte ordinaire) |
| 8 (février) | Étude rendue (pause) | Reportés de janvier (E7, E8, E10), E2, E6, E4 ; **E11** si le mois reste libre |
| 9 (mars) | Étape du texte ordinaire (`game-designer-systemes`) | Reportés, E2, E6, E4 ; **E12** si le mois reste libre |
| 10 (avril) | Résultats ; résolution de l'hypothèse | E3, E4, E7, E8, E10, E2 |
| 11 (mai) | Dernier mois | Reportés d'avril (E7, E8, E10), E4 |
| 12 | Bilan d'étape | Aucun événement |

L'automne (indices 4 à 6), janvier et avril sont les mois chargés : c'est là que le plafond et les priorités
travaillent. **Friction 3** (février, mars et mai vides) : trois parades, sans événement fabriqué.
1. **Les reports gardent leur publication** (faits datés, `systeme.md` §4.2) : une carte de conjoncture déclenchée en
   janvier ou en avril, et poussée par une carte plus prioritaire, glisse en février ou en mai au lieu de tomber.
   Avant J1-EV3, la condition « mois de résultats » relue le mois suivant la faisait toujours tomber.
2. **Deux rendez-vous de calendrier**, E11 en février et E12 en mars, ancrés dans un usage réel (présentation du solde
   de l'année écoulée ; mise à jour de la prévision au printemps). Ils ont le rang le plus bas et ne se reportent
   pas : ils ne paraissent que si le mois est libre, et ne déplacent jamais une autre carte.
3. **Les voix G6** de l'entrée en vigueur (janvier pour le budget et D1, le mois de l'entrée en vigueur pour un texte
   ou un retrait) ; hors plafond, elles n'occupent pas le mois.

Mai n'a pas de rendez-vous propre : il reçoit les reportés d'avril, le vote du texte ordinaire s'il est encore en
navette, et l'annonce « Dernier mois : le bilan suit » (`rythme-annee.md` §4, point 5).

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
| E9 | 0 ou ≤ 1 | 0 sans contrepartie validée ; sinon avant D1 seulement (EV6), tombe s'il est reporté |
| E10 | 0,75 | 1 chance sur 2 sur chacun des 2 mois éligibles ; reportable vers février ou mai |
| E11 | ≈ 0,5 | Certain si février est libre ; février reçoit les reportés de janvier, E2 et E6 |
| E12 | ≈ 0,5 | Certain si mars est libre et un budget déposé |
| **Total** | **≈ 7** | Avant plafond ; sans E4 dans la démo publique, sans E9 tant que sa contrepartie manque |

Le total dépasse la visée de 4 à 6. Le plafond mensuel en retire une partie : les reports de janvier et d'avril
glissent vers février et mai, et E11, E12 n'occupent que des mois restés libres ; ils remplacent un mois vide, pas un
autre événement.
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

Sans contrepartie, s'engager ne fait que créer un risque de coût : l'option serait toujours dominée. **Décision du
directeur de jeu (J1-DJ5, §13.1)** : E9 n'entre dans la démo **qu'avec une contrepartie validée avant le 18 janvier
2027** ; sans elle, E9 sort (pas de version « choix de récit »). Pistes, à juger par `game-designer-systemes` et
`neutralite` :

1. **Payer d'avance, au prix du jour.** S'engager débite tout de suite la composante de rejet prévu de l'option
   engagée, calculée sur l'état du moment ; au décret, cette option ne coûte plus rien, les autres coûtent leur
   prix plus la rupture. Contrepartie : la certitude du prix. Risque : ce n'est pas un gain en espérance.
2. **Allié de négociation** (forme admise par la revue J1-N8, EV6, point 4). S'engager sur une option réduit d'un
   point le coût de ralliement, au texte suivant, du groupe parlementaire dont la **position sur le levier du
   décret** (POL-003) est la plus proche de l'option engagée. La règle lit la distance de POL-003 entre la
   position de chaque groupe sur le levier et l'option engagée, la même pour les deux demandes. **Aucune table
   « organisation → groupe parlementaire »** : elle attribuerait un camp à des organisations sociales.

**Recommandation : la piste 2.** Elle donne une contrepartie réelle et lisible (« vous aurez un allié pour le texte
de janvier »), sans lire le rejet prévu (la piste 1 le lit, donc tombe sous la réserve P1-d tant qu'elle tient). Elle
dépend des positions des groupes (J1-C3) et du coût de ralliement ; sa symétrie tient par la distance de POL-003, la
même pour les deux demandes. Elle demande : la règle et son paramètre (`jeu.evenements.engagement.reduction_ralliement`,
à inscrire par `game-designer-systemes`), la capacité `regle.contrepartie_engagement` déclarée dans `regles.yaml`, et
la relecture de `neutralite`, **avant le 18 janvier 2027**. Le coût de rupture reste
`jeu.evenements.engagement.cout_rupture`.

## 5 bis. Démo sans mobilisation : arcs, priorités, plancher et coupe (J1-DJ5, §13.2)

**Trois arcs**, dans cet ordre :
1. **La chaîne de la ministre** : E2 → E2b ou E2c → E3, avec E12 en mars et le pari d'octobre jugé en avril
   (§17.6). C'est l'arc qui se raconte.
2. **La négociation** : E6 sur tout texte en examen (budget, texte de juillet, texte ordinaire de janvier) ; E9 avant
   D1 s'il a sa contrepartie.
3. **Le pays qui répond** : E1, E5, E7, E8, E10 et E11.

| Rang de production | Événements | Ordre des conflits d'un mois (`regles.yaml`, `priorites`) |
| --- | --- | --- |
| 1 | E4 (si K3, ou démo interne), E2 (et E2b, E2c), E3, E1 | e4, e4_k3, e2, e2b, e2c, e3, e1 |
| 2 | E6, E7, E5, **E10** | e6, e7, e5, e10 |
| 3 | E8, E9, E11, E12 | e8, e9, e11, e12 |

- **Plancher** : le socle, plus **E1, E2, E3, E6, E7 et E10** (E2b et E2c sont des nœuds de la chaîne d'E2). E4 en
  sort. Sous ce plancher, la décision de couper revient à l'humain.
- **Liste de coupe**, dans l'ordre : **E9, E8, E5** (décision J1-DJ5). E10 en sort. E11 et E12, nouveaux, y sont
  insérés à titre de **proposition**, à arbitrer par `directeur-jeu` : `e9, e8, e12, e11, e5`. Raison : E11 et E12
  comblent des mois creux, alors qu'E8 tombe dans des mois de résultats déjà chargés ; E5 sert la chaîne du pari.
- **Voix G6** : hors liste. Elles ne coûtent que des fragments (`narrative-designer`) et B18 à B20 (`dev-moteur`) ;
  sans positions des groupes (J1-C3), seul le cas du décret négocié existe.
- **Coupe-circuit du 18 janvier** inchangé : sans socle, le drame se réduit à E3 (règle §17.6) et à E4 K3 si POL-004
  est prête.

## 6. Fiche de symétrie

| Événement | Touche un camp ? | Type | Miroir ou raison de son absence | Probabilité | Ampleur | Coût |
| --- | --- | --- | --- | --- | --- | --- |
| E1 | Non | Deux sens dans l'événement | Au-dessus ou au-dessous de la trajectoire, même texte à trous | Certain (calendrier) | — | Options gratuites |
| E2 | Non (une personne du gouvernement du joueur, quelle que soit sa famille) | Indépendance | Pas d'inverse : probabilité commune, sujet tiré dans une liste fermée de conduites, secteur (sujet `conflit_interets` seulement) tiré uniformément dans une liste fermée de sept acteurs de tous bords (J1-DJ5, §13.4), aucun fait sur la famille, la voie, le trait ou la politique | Paramètre unique | — | Mêmes coûts pour tous |
| E2b, E2c | Non | Indépendance | Suites de E2, mêmes règles | Même p ; q commun | — | Mêmes coûts |
| E3 | Non | Indépendance | Règle §17.6 identique pour les trois hypothèses (gain moyen nul) ; successeur tiré d'une réserve commune | Règle | — | Aucun coût propre |
| E4 | Oui : la mesure du joueur et ceux qui y perdent | Indépendance du sens | Le déclencheur ne lit que R : une baisse de dépense et une hausse d'impôt de même R mobilisent pareil ; un retrait aussi (tests T3, T4). Asymétrie réelle par groupe non modélisée, dite dans la simplification (neutralité, EV2) | Déterministe sur R public | Seuil commun | Tenir : fonction commune de R ; amender : R de la mesure amendée sous le seuil, pour toute mesure (EV3) ; suspendre : prix ordinaire |
| E4 K3 | Oui | Indépendance | POL-004 : seuil commun à toutes les bases et toutes les mesures, forme liée à la base | Déterministe (seuil caché) | Seuil commun | Comme E4 |
| E5 | Non | Deux sens dans l'événement | Au-dessus ou au-dessous de la médiane ; revenir à la centrale existe pour les deux extrêmes | Certain après dépôt | — | Gratuit, gain moyen nul |
| E6 | Oui : un groupe parlementaire | Deux sens dans l'événement | N'importe quel groupe, dans le sens de sa position ; même distance, même demande et même probabilité d'accepter ; égalité de distance départagée par un tirage indexé, jamais par l'id seul (EV8) | Paramètre commun par texte | Règle commune (POL-003) | Contre-proposition : coût commun |
| E7 | Non | Deux sens dans l'événement | Plus-values et moins-values, même seuil (bord de bande) | Celle de la bande | — | Options gratuites |
| E8 | Non | Deux sens dans l'événement | Perspective abaissée ou relevée, même seuil | Celle de la bande | — | Options gratuites |
| E9 | Oui : deux parties d'une négociation | Deux sens dans l'événement | Les deux demandes dans le même événement, au même rang, ordre selon la parité de la graine. Demandes sourcées ; D2 exclu tant que la référence et les parties ne sont pas sourcées (EV6). Absent sans contrepartie validée | Calendrier | — | Même coût de rupture et même contrepartie pour les deux |
| E10 | Un territoire | Deux sens dans l'événement | Fermeture sur une sortie par le bas, ouverture sur une sortie par le haut ; même règle de choix du territoire (écart normalisé en valeur absolue). Variante b : un levier de dépense et un levier de prélèvement au même rang, ordre selon la parité de la graine, sans valeur ; ils n'existent qu'ensemble (sinon variante a, aucun levier) | Paramètre commun | — | Options gratuites |
| E11 | Non | Deux sens dans l'événement | Solde de l'année au-dessus, dans ou au-dessous de la bande, au-dessus ou au-dessous de la trajectoire : même gabarit (select) | Calendrier (mois libre) | — | Options gratuites |
| E12 | Non | Deux sens dans l'événement | Trois hypothèses, même carte ; dernier trimestre au-dessus, dans ou au-dessous de sa bande ; révision vers la centrale depuis la basse comme depuis la haute, au prix juste du mois | Calendrier (mois libre, budget déposé) | — | Options gratuites ; révision à gain moyen nul |
| Voix G6 | Oui : groupes, ou parties d'un décret | Deux sens dans l'événement | Les deux voix dans chaque entrée en vigueur ; rôles donnés par la variation de distance (POL-003, ou demandes déclarées), la même dans les deux sens ; groupe du joueur candidat comme un autre ; égalité tirée | Certaine (fait public) | — | Aucun effet |

Ce qui garantit la fiche sans relecture au cas par cas : le schéma n'a aucun fait sur la famille du joueur, la voie,
l'arbre ou le sens d'une mesure (la variable `famille` d'E6 est celle du groupe demandeur, pour les seuls fragments) ; `publication.hors_bande` n'accepte que `sens: les_deux` ; aucune valeur n'est
écrite dans un événement. Ce qui reste à relire par `neutralite` : les textes (§7), les sources des demandes d'E9
pour D1, le champ `statu_quo` de chaque carte (A5, point 7), et les quatre sujets de mise en cause d'E2 (déjà
relus au design §17.1).

## 7. Emplacements demandés à `narrative-designer`

**Catalogues : un fichier par carte (tranché en J1-EV3).** Titres, options et simplification d'une carte vivent dans
`content/i18n/<langue>/evenements/<id>.yaml` (clés `titre`, `options.<o>`, `simplification`), ce qui donne les clés
`evenements.<id>.…` ; les mentions partagées dans `commun.yaml` et `marqueurs.yaml`. C'est la forme retenue par
`narrative-designer` en J1-N10, conforme au point 1.1 d'ADR 0008 (`evenements/<domaine>.yaml`, le domaine étant l'id
de la carte). L'ancienne mention `evenements/demo.yaml` est retirée de ce document et de `systeme.md` (§11.4). Corps :
définitions des fragments dans `content/textes/evenements.yaml`, textes dans `content/i18n/<langue>/textes/evenements.yaml`,
une occasion par carte. Types des emplacements : ADR 0008, point 3.3. Le corps d'une carte reçoit tout son contexte,
différé compris (A5, point 8).

**Deux registres** (J1-DJ5, §13.4). La **voix du jeu** (narrateur, titres, chiffres, institutions, carte de fin) reste
descriptive : vocabulaire du §11.1 du cadrage, aucun adjectif de jugement sur un écart, même texte dans les deux sens
(un `select` sur le sens, jamais deux phrases), aucune personne réelle, seule la ministre nommée. Les **voix
partisanes** (groupes, organisations fictives, journaux, think tanks, la ministre gardienne des comptes) peuvent
juger, exagérer, être de mauvaise foi et drôles, **entre guillemets et attribuées**, jamais dans un titre, un chiffre
ou la carte de fin ; chaque mot chargé d'un camp a son pendant chargé de l'autre camp dans le corpus (équilibre
global, vérifié par `neutralite` à chaque revue hebdomadaire).

Règles par carte (revue J1-N8, adoucies ou maintenues par J1-DJ5, §13.4) :
- **Chaîne de la ministre (EV5).** Titre d'E2b : **« Nouvelle mise en cause »** (et non « Nouveaux éléments ») ;
  marqueur `affaire_ouverte` : **« Mise en cause en cours »**. Le narrateur dit « mise en cause », « fait l'objet d'un
  signalement », « l'enquête » ; jamais « révélations », « scandale », « a détourné », « fraude » ni « faute ». Une voix
  partisane peut « dénoncer un scandale » si, dans la même paire, une autre parle d'une « cabale ». Sujet
  `conflit_interets` : le fragment cite le **secteur** tiré (variable `secteur` : `entreprise`, `banque`, `syndicat`,
  `association`, `collectivite`, `fondation`, `cabinet_conseil`), un fragment par secteur, de même registre. La phrase
  qui décrit la conduite est la même pour les deux traits ; le trait ne change qu'une phrase séparée (table de
  couverture sujet × trait). Lettre d'E3 (branche affaire) : la ministre quitte le gouvernement « à la suite de sa mise
  en cause », sans rien dire de sa culpabilité. « Affaire close » est acceptable ; jamais « blanchie » ni « classée
  faute de preuves ». Forme courte de la carte de fin : « Ministre mise en cause ».
- **Mobilisation (EV2).** Titre d'E4 (forme scénarisée, démo interne) : « Mobilisation contre la mesure ». E4 K3 :
  titre par `select` sur `forme` : `greve` « Grève contre la mesure », `blocages` « Blocages contre la mesure »,
  `mobilisation` « Mobilisation contre la mesure ». Le corps d'E4 décrit « des appels à manifester » et cite les
  segments qui perdent le plus. `evenements.e4.simplification` : les cinq points de JEU-002, « Limites ».
- **E9 (EV6, point 3 adouci).** Les deux demandes ont la même longueur et le même registre. Le narrateur dit un
  engagement rompu sans jugement (« Vous vous étiez engagé sur ⟨option⟩ ; le décret retient ⟨option⟩ ») ;
  l'organisation à qui l'on avait promis peut dire « promesse non tenue » dans sa voix, et celle qui y gagne le dit
  aussi (voix G6 du décret). Aucun fragment pour `decret: d2` tant qu'E9 ne s'ouvre pas avant D2.
- **E10 (EV7, variante b).** Deux libellés de même forme et de même longueur pour les deux leviers
  (`options.investissement_public`, `options.allegements_cotisations`), sans remède suggéré ni adjectif ; le libellé
  `options.preparer_mesure_nationale` reste pour la variante a et ne nomme aucun levier.
- **E1, E5, E7, E8, E11, E12** : constat chiffré ; positions « au-dessus », « au niveau » ou « dans », « au-dessous »,
  sans « optimiste » ni « réaliste », ni « bonne surprise » ni « mauvaise nouvelle » pour le narrateur ; la ministre
  peut dire « bonne nouvelle pour les comptes » sur des plus-values et l'inverse sur des moins-values, la même phrase
  dans les deux sens. Un journal fictif peut titrer « Les agences sanctionnent » si un autre titre « Les agences
  saluent » existe pour le sens inverse.

| Carte | Clés (sous `evenements.<id>.`) | Occasion du corps : variables | Emplacements (type) |
| --- | --- | --- | --- |
| e1 | `titre` ; `options.etude`, `.brouillon`, `.prendre_acte` | `comparaison` (presente, absente), `sens_ecart` | `solde_prevu`, `solde_prevu_bas`, `solde_prevu_haut`, `trajectoire` (taux), `ecart` (points), `sens_ecart` (sens) |
| e2 | `titre` ; `options.soutenir`, `.remplacer`, `.enquete` ; `simplification` | `sujet` (4 conduites), `secteur` (7), `trait` | `ministre` (entité personnage) |
| e2b | `titre` (« Nouvelle mise en cause ») ; `options.soutenir`, `.remplacer`, `.enquete` | `sujet`, `secteur` (repris d'e2), `trait` | `ministre` |
| e2c | `titre` ; `options.prendre_acte`, `.soutenir`, `.remplacer` | `issue` (sans_suite, reprise), `sujet`, `secteur`, `trait` | `ministre` |
| e3 | `titre` ; `options.nommer` | `cause` (hypothese, affaire), `trait`, `hypothese`, `recommandee_aurait_echoue` | `ministre`, `successeur` (personnages), `seuil_final`, `valeur_publiee` (taux), `canal_dominant` (entité indicateur) |
| e4 | `titre` ; `options.tenir`, `.amender`, `.suspendre` ; `simplification` | — | `leviers` (entités levier), `rejet_prevu`, `seuil` (entiers), `segments` (entités segment), `mois_effet` (mois), `leviers_biais_affiche` (entités levier) |
| e4_k3 | `titre` (select sur `forme`) ; `options.tenir`, `.amender`, `.suspendre` | `forme` (greve, blocages, mobilisation) | `base` (entité base), `leviers`, `rejet_prevu`, `leviers_biais_affiche` |
| e5 | `titre` ; `options.maintenir`, `.revenir_centrale`, `.etude_croissance` | `position` (au_dessous, au_niveau, au_dessus) | `seuil_provisoire` (taux) |
| e6 | `titre` ; `options.accepter`, `.refuser`, `.contre_proposer` | `famille` (du groupe demandeur, 8 valeurs) | `groupe` (entité parti), `levier`, `valeur_actuelle`, `valeur_demandee` (type de l'unité du levier) |
| e7 | `titre` ; `options.laisser_jouer`, `.texte_rectificatif`, `.affecter` | `sens` | `sens`, `valeur`, `bande_basse`, `bande_haute`, `ecart` (montants), `impot_principal` (entité levier) |
| e8 | `titre` ; `options.trajectoire`, `.etude_dette`, `.ne_rien_dire` ; `simplification` | `sens`, `previsions_k1` (presentes, absentes) | `sens`, `valeur`, `bande_basse`, `bande_haute` (points), `conseillers_k1` (entier) |
| e9 | `titre` ; `options.engager_partie_a`, `.engager_partie_b`, `.ne_pas_s_engager` | `decret` (d1 seulement tant qu'EV6 tient) | `mois_decret` (mois), `partie_a`, `partie_b` (entités institution), `demande_a`, `demande_b` (variables : hausse, maintien), `levier_decret` (entité levier) |
| e10 | `titre` ; `options.se_rendre_sur_place`, `.investissement_public`, `.allegements_cotisations`, `.preparer_mesure_nationale`, `.ne_rien_faire` ; `simplification` | `sens` (baisse = fermeture, hausse = ouverture) | `sens`, `territoire` (entité), `ecart` (points) |
| e11 | `titre` ; `options.texte_rectificatif`, `.brouillon_budget`, `.prendre_acte` | `position` (au_dessus, dans, au_dessous), `sens_ecart`, `trait` | `ministre`, `solde`, `bande_basse`, `bande_haute`, `trajectoire` (taux), `composante_principale` (entité levier, absente si `dans`) |
| e12 | `titre` ; `options.preparer_trajectoire`, `.reviser_hypothese`, `.attendre` | `hypothese`, `recommandation` (suivie, ecartee, sans_objet), `dernier_trimestre` (au_dessus, dans, au_dessous), `trait` | `ministre`, `seuil_provisoire`, `chance_depot` (taux), `mois_verdict` (mois) |
| voix G6 | aucune clé de catalogue | occasion `voix.entree_en_vigueur` : `cas` (decret_negocie, mesure), `contraste` (net, faible), `nature`, `sens_solde` (ameliore, degrade, inchange), `gagnants`, `perdants` (presents, absents) | `voix_pour`, `voix_contre` (entités parti ou institution), `leviers`, `segment_gagnant`, `segment_perdant` (entités) ; **aucun nombre** |

Clés communes :
- `evenements.marqueurs.<m>.libelle` et `.echeance`, pour `affaire_ouverte` (« Mise en cause en cours », avec la
  probabilité mensuelle en taux), `enquete_en_cours`, `depart_annonce`, `engagement_amendement` (avec le coût à
  l'échéance), `engagement` (avec le décret et le coût de rupture, toujours présent puisqu'E9 exige sa contrepartie) ;
  emplacements `fin` (mois), `cout` (entier), `probabilite` (taux) ;
- `evenements.commun.recit`, `.couts_ordinaires`, `.repli`, `.affaire_close`, `.reponse_groupe`, `.engagement_rappel`,
  `.option_absente_noeud` ;
- pour le bandeau du dépôt (avec `ux-designer`) : `atelier.bandeau.seuil_mobilisation` et `atelier.bandeau.recul_mesure`
  (démo interne tant que P1-d tient).

### 7.1 Réponses aux demandes de `narrative-designer` (J1-N10)

| Demande | Réponse | Où |
| --- | --- | --- |
| E6 `famille` | **Ajoutée** : famille du **groupe demandeur** (source `groupe.famille`), 8 valeurs, pour les seuls fragments ; jamais la famille du joueur, qu'aucune source ne lit | `e06_concession_groupe.yaml` |
| E8 `previsions_k1` | **Ajoutée** : `presentes` si la capacité `prevision.risque_k1` est déclarée, `absentes` sinon ; source immédiate | `e08_perspective_agence.yaml` |
| E9 `partie_a`, `partie_b`, `demande_a`, `demande_b`, `levier_decret` | **Ajoutées**, à la place de `parties` et `options_demandees` ; ordre de déclaration, pas un camp | `e09_engagement_decret.yaml` |
| E1 `solde_prevu_bas`, `solde_prevu_haut` | **Ajoutées**, à la place de `solde_prevu_bande` | `e01_cour_des_comptes.yaml` |
| E7, E8 `bande_basse`, `bande_haute` | **Ajoutées**, à la place de `bande` | `e07_…`, `e08_…` |
| K1 `terme_dominant`, `variation` | **Pas dans un fichier de carte** : K1 n'est pas un événement à choix (A5, point 1 : section 20). Le contexte de `crise.k1.corps` est un besoin du moteur (B23 de `systeme.md`) : calculé sur la cascade publique, jamais avec les sensibilités du monde caché | `systeme.md` §11.4, §13 |
| Type `points_signe` | **Pas tranché ici** : ADR 0008, point 3.3, relève d'`architecte`. Une valeur `points` porte déjà son signe ; à défaut d'un nouveau type, écrire la valeur absolue avec un `select` sur `sens` | `systeme.md` §16, question 6 |
| Nommage des catalogues | **Un fichier par carte** : on garde la forme de J1-N10 ; `demo.md` et `systeme.md` alignés | ci-dessus, `systeme.md` §11.4 |
| Occasion `crise.k1.corps` refusée par le motif | **Motif élargi** à `^(evenement\|crise)\.<id>\.corps$`, avec la catégorie `crise` (A5, point 1) ; contrôle : le préfixe suit la catégorie | `evenement.schema.json`, `systeme.md` §11.4 et §14 |

À reprendre par `narrative-designer` (hors de mon périmètre) : titre d'E2b et libellé du marqueur `affaire_ouverte` ;
fragments du secteur ; libellés des deux leviers d'E10 ; titre d'E4 K3 en `select` sur `forme` ; textes d'E11, d'E12 et
des voix G6 ; dans `e2b.yaml` et `e2.yaml`, la variable `ministre_genre` des libellés d'option n'est dans aucun
contexte : utiliser la forme de l'entité `ministre` (ADR 0008, point 4) plutôt qu'une variable de plus.

Volume ajouté par J1-EV3 : 2 titres, 8 libellés d'option, 2 occasions de carte (environ 16 fragments : E11, 3
positions × 2 sens × 2 traits en paragraphes ; E12, 3 hypothèses × 3 recommandations × 3 positions en paragraphes) ;
7 fragments de secteur ; l'occasion des voix (2 rangs × candidats possibles × 2 contrastes).

## 8. Écarts au cadrage

État au 2026-12-15, après les arbitrages J1-DJ5 (annexe §13.1).

| # | Écart | Raison | État |
| --- | --- | --- | --- |
| 1 | Enquête reprise : choix aux coûts d'E2b | Sinon l'enquête gratuite domine le soutien (§4) | **Accepté** (J1-DJ5) |
| 2 | E10 : médiation sans coût, choix de récit | Un coût sans effet calculable serait un malus écrit (règle 1) | **Accepté** (J1-DJ5) |
| 3 | E4 : « amender » crée un engagement à échéance | Sinon « amender », gratuit, domine « tenir » | **Accepté** (J1-DJ5) |
| 4 | Un seul E3 pour les trois causes ; après « remplacer », la nomination vient un mois plus tard | Un seul chemin de code ; « un mois après » du cadrage | **Accepté** (J1-DJ5) |
| 5 | E9 : coût de rupture seulement avec une contrepartie validée | Sans elle, s'engager serait toujours dominé (§5) | **Remplacé** : sans contrepartie validée avant le 18 janvier, E9 sort (J1-DJ5) |
| 6 | E5 paraît au mois 6 (novembre), pas au mois 5 | Le dépôt est traité au pas qui suit le mois du dépôt | **Accepté** (J1-DJ5) |
| 7 | E8 lit la prime de risque, pas le taux de l'OAT | Seule la prime de risque est publiée par JEU-001 | À trancher par `eco-macro` (en pause : reste ouvert) |
| 8 | E10 : tirage commun et fenêtre en paramètres | Une sortie de bande dans un des territoires est presque certaine à chaque publication | À trancher par `game-designer-equilibrage` |
| 9 | E6 : tirage une fois par texte | Le cadrage ne fixe pas de fréquence | À trancher par `game-designer-equilibrage` |
| 10 | Paramètres dans `params/jeu/propositions/` | Ne pas périmer le paquet ni les références de déterminisme (`systeme.md`, §15.3) | `manager` (passage avec EV-D) |
| 11 | Fiche de la mobilisation scénarisée : `JEU-002` (pas `JEU-GREVE`) | Convention `[A-Z]+-\d{3}` imposée par `check_tracabilite` | `manager` |
| 12 | E4 s'appelle « Mobilisation contre la mesure » | Revue J1-N8, EV2, point 1 | **Clos** : titre fixé (J1-DJ5) ; K3 par base |
| 13 | Titre d'E2b | Revue J1-N8, EV5, point 1 | **Clos** : « Nouvelle mise en cause » (J1-DJ5) ; fichier renommé |
| 14 | E9 ne s'ouvre qu'avant D1 | Revue J1-N8, EV6 | **Clos** : accepté (J1-DJ5) ; D2 au J1b au plus tôt |
| 15 | E10 sans levier présélectionné | Revue J1-N8, EV7 | **Clos** : variante b, repli automatique sur a (J1-DJ5) |
| 16 | E2 : liste de **sept** secteurs (le cadrage dit « au moins six ») | Les sept exemples cités par le cadrage (entreprise, banque, syndicat, association, collectivité, fondation, cabinet de conseil) | Nouveau, à relire par `neutralite` |
| 17 | Faits datés : une carte reportée garde le mois de sa publication | Sinon un report de conjoncture tombe toujours (§3.1) | Nouveau, `directeur-jeu` (rythme) et `neutralite` (même règle dans les deux sens) |
| 18 | E11 et E12, rendez-vous de repli de février et de mars, et leur place dans la coupe | Friction 3 ; « un rendez-vous par mois » (J1-DJ5, §13.2) | Nouveau, `directeur-jeu` |
| 19 | E12 : révision de l'hypothèse en mars, au prix du mois, derrière la capacité `regle.revision_hypothese` | Une révision au prix du dépôt serait dominante avec l'information de janvier | Nouveau, `game-designer-systemes` (fiche JEU- de l'hypothèse) |
| 20 | Voix G6 : hors paquet, servies avec les fragments | Elles ne changent aucun état | Nouveau, `architecte` |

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
