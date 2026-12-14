# Revue de neutralité des fiches POL-001 à POL-004 (J1, statut brouillon)

- Agent : neutralite (version du prompt 1), revue en lecture seule, à la demande du manager (suite de J1-N-B2)
- Date : 2026-12-15, branche `j1-budget-2028` (fiches non commitées, lues dans l'arbre de travail)
- Relu : `docs/mecanismes/POL-001.md` à `POL-004.md` ; `params/registre/politique.yaml` (sièges) ;
  `sources/registre.yaml` (`an-effectifs-groupes-17e-legislature`) ; `content/partis.yaml`
- Cadre : ADR 0004, partie 3, point 11 (décision de l'humain du 15 décembre 2026). Le plaisir de jeu prime sur
  le réalisme, mais la neutralité n'entre dans aucun compromis : une simplification ne doit jamais faire entrer
  une asymétrie.
- **Verdict global : RÉSERVE BLOQUANTE**, sur deux passages qui empêchent de valider leur fiche :
  - POL-001, « ce qui n'est pas une perte » (P1) : une simplification qui crée une asymétrie de sens ;
  - POL-003, règle de regroupement 1 (S1) : une règle appliquée à une alliance et pas à l'autre.

  Chacune se corrige en quelques lignes. Le reste est conforme, ou porte des réserves non bloquantes.

| Fiche | Verdict |
| --- | --- |
| POL-001 Perte perçue et rejet prévu | **RÉSERVE BLOQUANTE (P1)** ; réserves non bloquantes P2 à P4 ; λ conforme |
| POL-002 Popularité et gain mensuel | RÉSERVE non bloquante (Q1) |
| POL-003 Assemblée de départ | **RÉSERVE BLOQUANTE (S1)** ; réserves non bloquantes S2 à S4 ; indépendance au joueur conforme |
| POL-004 Mobilisation (K3) | RÉSERVE non bloquante (M1 à M4) ; accord pour retarder K3 |

---

## 1. Rejet prévu (POL-001, POL-002)

### 1a. Une mesure non financée a un rejet prévu nul : est-ce symétrique ?

**Sur l'axe de la composition, oui.** Une baisse d'impôt et une hausse de prestation non financées ne coûtent
rien. Une hausse d'impôt et une baisse de prestation coûtent autant pour la même perte. Le test du miroir
(`L_s(B) = G_s(A)` avec λ = 1) et la règle « aucun paramètre propre à un type de mesure » le garantissent.

**Sur l'axe du solde, non : réserve P1, BLOQUANTE.** La fiche exclut la contrepartie de financement de `Δ_i`,
dans les deux sens. Mais cette contrepartie a un signe opposé selon le sens :

- pour une expansion, elle serait une perte (dette future), et elle est retirée ;
- pour une consolidation, elle serait un gain (dette évitée), et elle est retirée aussi.

Comme le rejet prévu ne compte que les pertes, cette omission « symétrique » rend toute expansion financée par la
dette gratuite en capital politique. Son miroir, la consolidation, paie le rejet prévu. Elle paie ensuite la
popularité (POL-002), puisque l'évaluation du pays, dette comprise, n'arrive qu'en phase C. Le coût de
l'expansion passe bien par le moteur (solde, prime de risque, K1). Mais le capital politique, la ressource qui
limite le joueur, penche par construction vers un sens.

Cette asymétrie ne repose pas sur une source : c'est une hypothèse de jeu (« la perte n'existe pour personne au
moment de la mesure »). La littérature est partagée. D'un côté, l'illusion fiscale (Buchanan et Wagner, 1977,
*Democracy in Deficit*). De l'autre, des travaux montrent qu'une partie des électeurs sanctionne les déficits ou
soutient la consolidation :

- Brender et Drazen, 2008, *American Economic Review* 98(5) ;
- Alesina, Perotti et Tavares, 1998, *Brookings Papers on Economic Activity* ;
- Bansak, Bechtel et Margalit, 2021, *American Political Science Review*.

Toutes ces références sont à vérifier par `verificateur-sources`. Trancher ce débat pour le joueur, c'est faire
entrer une asymétrie par une simplification, ce que le point 11 de l'ADR 0004 exclut. Le design le savait :
§13.3, abus « financer par le déficit », et la paire de juillet, revue B2, N1.

**Correction** (`politologue`, avec `eco-macro`) : ajouter à l'équation 1 un **solde public perçu**, le même
dans les deux sens.

```latex
x_i \leftarrow x_i + \alpha \cdot \frac{\Delta S \cdot c_i}{\max(Y_i, Y_{\min})}
```

- `ΔS` est la variation du solde public induite par la mesure, sur la même fenêtre. Elle est positive pour une
  consolidation et négative pour une expansion.
- `c_i` est la part du foyer dans une clé de répartition unique, sourcée (par exemple la part dans les
  prélèvements, ou une part par adulte), commune à tous les leviers.
- `α` (`politique.opinion.perception_solde`, nature `monde`) a une fourchette qui **contient 0** (illusion
  fiscale) et va jusqu'à une borne haute sourcée. Il est tiré dans le monde caché et dans chaque membre. La
  médiane des conseillers porte alors l'incertitude au lieu de la trancher.

Alternative acceptable : une source qui établit α ≈ 0 pour la France. Le statut devient alors `source`, l'effet
directionnel est écrit dans la fiche et signalé au joueur (« Simplification de jeu »). Dans les deux cas, il
faut un test : une mesure et sa mesure opposée de même `|ΔS|` donnent des termes de solde opposés au bit près.

Tant que P1 n'est pas levée, POL-001 ne passe pas à `validee`. Une implémentation B3 limitée au barème de l'IR
reste possible à titre provisoire, avec α = 0 explicite dans le registre et la mention « asymétrie connue,
réserve P1 ». Aucune campagne de robots ne doit compter pour R1, R2 ou R7 avant la levée.

### 1b. λ ≈ 1,96 favorise-t-il le statu quo, ou les mesures sans perdant ?

**Conforme.** λ avantage le statu quo face à toute mesure qui fait des perdants. Ce n'est pas un effet de
construction : c'est un résultat sourcé, celui de l'aversion à la perte (Brown, Imai, Vieider et Camerer, 2024)
et du biais de négativité dans les réactions politiques (Soroka, 2006). Il s'applique de la même façon à
toutes les voies, puisque chacune contient des mesures qui font des perdants. Il ne faut pas le corriger.

Les mesures « sans perdant » ne sont pas avantagées par λ. Elles le sont par la définition du rejet prévu, qui
ne compte que les pertes (design §6.1), et par l'omission traitée en P1. Une fois P1 corrigée, une mesure sans
perdant direct a encore un terme de solde, et il ne reste que l'effet sourcé de λ. Le gain des gagnants passe
par la popularité (POL-002) : la contrepartie existe.

La fourchette [1,5 ; 2,5] est élargie des deux côtés de l'intervalle de la méta-analyse, ce qui est correct. Le
statut `a_verifier` doit être levé avant la validation.

### 1c. Réserves non bloquantes de POL-001

- **P2, plancher `Y_min` et revenu sans prestations.**
  - Problème : le dénominateur `max(Y_i, 12 000 €)` atténue les variations relatives des foyers les plus
    modestes. En phase B, `Y` ne compte pas les prestations : une baisse de minima sociaux paraîtrait moins
    lourde qu'elle ne l'est, et une hausse moins favorable. L'effet est neutre entre les deux sens, mais pas
    entre les publics visés.
  - Correction : avant que les levers « minima sociaux » ou « CSG » soient offerts, inclure les prestations
    dans `Y` et sourcer `Y_min` (seuil de pauvreté ou montant du RSA). Ajouter un test : une même variation
    relative, appliquée au premier et au dernier décile, donne la même intensité.
- **P3, levier dont la perte ne touche aucun foyer.**
  - Problème : tant que l'incidence d'un levier sur les ménages n'est pas calculée, son rejet prévu est nul par
    omission. C'est le cas de l'impôt sur les sociétés et des allègements de cotisations en phase B : une hausse
    d'IS serait gratuite, comme une expansion.
  - Correction : ajouter un test qui vérifie, pour chacun des 12 leviers et dans les deux sens, que `Δ_i` est
    non nul, ou qu'une raison écrite explique pourquoi. Aucun levier n'est offert au joueur avant que ce test
    passe.
- **P4, saturation `u` et pertes concentrées.**
  - Problème : avec un plafond d'intensité, une perte forte sur un petit groupe coûte moins qu'une perte faible
    sur un grand nombre. Le paramètre `u` n'a pas de source.
  - Correction : juger `u` sur des épisodes de pertes concentrées pris des deux côtés de la distribution. Les
    deux figurent déjà dans POL-004 : les plus-values de 2012 pour les hauts revenus, la baisse de 5 € des aides
    au logement en 2017 pour les bas revenus.

### 1d. POL-002

**Conforme** sur la symétrie, l'indépendance à la famille, le tirage indexé et le gain lu sur la valeur
publiée. **Réserve Q1 (non bloquante)** :

- le tableau des phases dit « coefficients sourcés et faibles ». Écrire « sourcés » seulement : l'ampleur vient
  de la source, pas d'une préférence ;
- l'évaluation du pays (chômage, inflation, croissance, dette) doit précéder toute campagne de robots qui
  compte. Sans elle, la popularité retient les gains d'une expansion et jamais son coût. C'est P1, du côté de
  la popularité.

## 2. K3, épisodes et σ (POL-004)

**Retarder K3 : accord.** Avec `J_b = 0` pour cinq bases sur sept, seuls les salariés et les retraités peuvent
mobiliser. Une réforme des retraites ou une hausse de CSG pourrait ouvrir une crise. Une hausse d'impôt sur les
sociétés, de la fiscalité agricole ou de la taxe foncière ne le pourrait pas, ni le gel du point d'indice. Le
rapport « K3 partiel » ne serait donc pas une simplification neutre (ADR 0004, point 11). Condition : K3
n'entre dans **aucune** partie, aucune session de test ni aucune campagne de robots avant que les sept
assiettes existent et que le calibrage A, B, C soit fait. Les rapports de campagne écrivent « K3 absent ». Le
même coût, nul, vaut alors pour tous.

**Règle qui refuse un σ asymétrique : conforme, avec une précision (M1).** Exiger qu'**un seul** σ rende compte
des épisodes A et B, c'est ajuster le modèle aux données des deux côtés, pas rééquilibrer un résultat. Il est
juste de chercher le défaut dans l'assiette, jamais dans un seuil propre à un type de mesure. Précision : une
assiette ne se corrige qu'avec une source. Si, après corrections sourcées, aucun σ ne rend compte des deux
sections, on retient le σ qui minimise l'écart avec des poids égaux par section. L'écart est publié. On ne
retouche pas les assiettes jusqu'à obtenir la symétrie.

**Liste des épisodes : M2 (non bloquante).**

- **Déséquilibre.** La section A compte 4 épisodes et la section B 6, alors que la règle de la fiche demande
  « autant ». L'histoire n'en offre peut-être pas autant d'un côté. **Correction** : donner un poids de 1/2 à
  chaque section, réparti également entre ses épisodes, et l'écrire au point 3 du calibrage. Ou ajouter des
  épisodes A sourcés, sans en inventer.
- **Libellés politiques.** Définir les sections par ce que la base perd, et non par une direction politique.
  A : « la base perd par un prélèvement ou une contrainte nouvelle ». B : « la base perd une prestation, une
  dépense ou une protection ». Cela remplace « réformes dans l'autre sens ». Les licences de transport (taxis,
  2014-2016) relèvent alors de B, une protection retirée. Les agriculteurs en 2024 relèvent de A, prélèvement
  et normes.
- **Grève des mineurs de 1963.** Ce n'est pas un contre-exemple : il y a eu mobilisation, et elle ne visait
  aucune mesure. La sortir de la section C et la garder comme source du coût en popularité.
- **Sources.** Huit sources sont « à trouver ». La section C compte deux épisodes de chaque côté : conforme.

**M3, forme de la mobilisation.** La forme ne dépend que de la base : conforme. Mais chaque forme a un canal de
coût différent (production, ou opinion et prime de risque). L'ampleur de chaque canal doit donc être sourcée
dans la fiche de la phase D. Sinon, toucher les salariés ou toucher les organisations patronales n'aurait pas le
même coût, sans preuve. Le classement « organisations patronales : blocages et manifestations » est à justifier
par un épisode : leur mode d'action observé est surtout la campagne publique, comme en 2012.

**M4, rejet d'une base égal à la moyenne.** La limite est reconnue dans la fiche. C'est acceptable au J1.

## 3. POL-003, Assemblée de départ

**La table nommant les groupes n'est pas dans la fiche.** La fiche ne donne que des effectifs par famille, et
le fichier de `pipeline/` n'existe pas encore. Ma lecture repose sur les effectifs. Pour `droite_nationale`
(2 groupes, 137 sièges), le second groupe ne peut être que celui de l'UDR.

**S1, BLOQUANTE : la règle 1 n'est pas appliquée de façon uniforme.** La règle 1 a deux critères :
l'orientation déclarée, et « un groupe apparenté par un accord électoral de 2024 à un groupe d'une famille va à
cette famille ».

- Le second critère envoie l'UDR, allié du RN en 2024, dans `droite_nationale`.
- Appliqué à la lettre, il enverrait aussi les groupes socialiste, écologiste et GDR, alliés de LFI dans
  l'accord de 2024 à gauche, dans `gauche_radicale`. La fiche ne le fait pas, et elle a raison : la règle ne dit
  pas quelle famille l'emporte dans une alliance.

Un critère appliqué à une alliance et pas à l'autre est une asymétrie de règle. Elle déplace environ 16 sièges
entre `droite` (47 contre 63 environ) et `droite_nationale`. Elle change donc le coût de ralliement affiché pour
deux familles. **Correction** (`politologue`, `data-engineer`) :

- supprimer le critère de l'accord électoral ;
- classer chaque groupe par **un seul critère pour tous** : la famille du parti qui forme le groupe, d'après une
  classification externe appliquée à tous les groupes (ParlGov ou Chapel Hill Expert Survey, couverture de
  l'UDR à vérifier par `verificateur-sources`) ; à défaut, son orientation déclarée ;
- faute de source contraire, l'UDR va à `droite` ;
- garder l'autre classement dans une variante de sensibilité obligatoire pour les robots (« UDR en droite
  nationale »), avec celle qui existe déjà (voix du premier tour).

Pour la variante « voix », vérifier comment les nuances du ministère de l'Intérieur de 2024 regroupent les
candidats des deux alliances : une étiquette commune à gauche, une étiquette propre aux candidats de l'alliance
à droite, à vérifier. Il faut alors une règle unique pour les séparer, ou pour les garder groupés, des deux
côtés.

**Bloc `divers` : conforme (règles 2 et 3).** Un groupe hétérogène et les non-inscrits n'y sont pas rattachés
individuellement, ce qui est juste. **S2 (non bloquante)** : en phase C, ne pas donner au bloc une position
inventée. La tirer des scrutins publics observés (budget, motions de censure), ou répartir ses voix selon ces
scrutins, avec source. Les 3 sièges vacants versés à `divers` sont une hypothèse sans effet de sens, à signaler
comme simplification.

**L'Assemblée ne dépend pas du joueur : conforme.** C'est le choix neutre : une Assemblée qui dépendrait de la
famille choisie lui donnerait un avantage par construction. L'inégalité de départ entre familles, de 0 à 161
sièges, est un fait sourcé du scénario. L'écran de lancement l'affiche. Deux conditions (**S3**) :

- la variante de sensibilité doit vérifier qu'aucune **voie**, et pas seulement aucune famille, ne gagne grâce à
  la composition retenue. Le rapport de campagne présente les résultats par voie pour chaque variante ;
- `souverainistes` à 0 siège : ne jamais modifier l'Assemblée pour rendre la famille jouable. Le choix entre la
  garder (préférable, avec l'affichage) et la retirer au J1 revient à `directeur-jeu`. Si elle est retirée,
  l'écran dit pourquoi (« aucun siège dans le scénario de départ »).

**S4 (non bloquante)** : la source `an-effectifs-groupes-17e-legislature` est une page vivante, `a_verifier`.
Il faut l'archiver avec sa date et son empreinte avant la validation (déjà demandé à `data-engineer`).

## 4. Vocabulaire

Pour ce qui sera montré au joueur, le vocabulaire est conforme :

- « projection du modèle », jamais « sondage » seul ;
- « satisfaits », « rejet », « rejet prévu » ;
- « grève », « blocages et manifestations » ;
- noms des bases ;
- « Non-inscrits et divers » ;
- « Assemblée de départ : rapport de force de l'Assemblée élue en 2024 ».

Corrections non bloquantes, dans les fiches :

| Fiche | Passage | Correction |
| --- | --- | --- |
| POL-001, Limites | « un cadeau fiscal et un cadeau social » | « une baisse d'impôt non financée et une hausse de prestation non financée » : « cadeau » juge, et pourrait passer dans un fragment |
| POL-001, Règles | « le mal est fait » | « la perte perçue demeure » |
| POL-003, Conséquences | « l'effet honnête de l'hypothèse » | « l'effet direct de l'hypothèse » |
| POL-004, section B | « réformes dans l'autre sens » | libellés par la perte de la base (M2) |
| POL-002 | « état de grâce » | accepté dans la fiche ; à l'écran, « période qui suit l'élection » |
| POL-002, phase C | « coefficients sourcés et faibles » | « coefficients sourcés » (Q1) |

## Corrections attendues, par destinataire

| Réf. | Destinataire | Correction | Avant |
| --- | --- | --- | --- |
| P1 | politologue, eco-macro, verificateur-sources | Terme de solde perçu α (fourchette contenant 0) ou source établissant α ≈ 0 ; test du miroir sur le solde | `validee` de POL-001 ; toute campagne comptant pour R1, R2, R7 |
| P2 | politologue, data-scientist | Prestations dans `Y`, `Y_min` sourcé, test premier contre dernier décile | levers minima sociaux et CSG |
| P3 | politologue, dev-moteur | Test « Δ non nul ou raison écrite » pour les 12 leviers, dans les deux sens | phase C |
| P4 | politologue | `u` jugé sur des pertes concentrées des deux côtés | phase C |
| Q1 | politologue | « sourcés » ; évaluation du pays avant les campagnes | phase C |
| M1 à M3 | politologue, verificateur-sources | Poids égaux par section, libellés par la perte, 1963 hors section C, canaux des formes sourcés | calibrage de σ ; phase D |
| S1 | politologue, data-engineer | Un seul critère de classement ; UDR en `droite` faute de source contraire ; variante obligatoire | `validee` de POL-003 |
| S2 à S4 | politologue, directeur-jeu, data-engineer | Position de `divers` tirée des scrutins ; résultats par voie pour chaque variante ; page archivée | phase C |

---

## Deuxième passage (J1-N-POL2, 2026-12-15, fiches du commit d3ea2d0)

**Verdict global : réserve S1 levée ; réserve P1 levée sur la forme, maintenue sur la valeur de α** (elle bloque
le passage de POL-001 à `validee` et toute campagne qui compte pour R1, R2 ou R7, comme l'encadré de la fiche le
dit déjà ; elle ne bloque ni B3 ni la PR du J1 tant que la fiche reste `brouillon` avec α = 0 déclaré). Aucune
nouvelle réserve bloquante.

| Fiche | Verdict du deuxième passage |
| --- | --- |
| POL-001 | **P1 levée sur la forme** ; maintenue sur la valeur (bloquante pour `validee`) ; réserves non bloquantes P1-a à P1-c ; P2 à P4 acceptées comme limites connues |
| POL-002 | **OK** (Q1 traitée) |
| POL-003 | **OK, S1 levée** ; réserves non bloquantes S1-a à S1-c (vérifications de la table) |
| POL-004 | **OK** (appel déterministe neutre ; M1 à M3 traitées) ; deux précisions (M5, M6) |

### POL-001 : équation 1 bis

**Forme : conforme, P1 levée sur la forme.** Le terme `α · ΔS · c_i` est le même pour une hausse et une baisse du
déficit ; le test « miroir du solde » le vérifie au bit près pour tout α ; α est un paramètre `monde`, tiré dans
le monde caché et dans chaque membre, donc la médiane des conseillers portera l'incertitude au lieu de la
trancher. L'encadré, les limites et le tableau B3 / phase C disent exactement ce qui reste. La valeur α = 0 de la
phase B reste une asymétrie connue, non sourcée : c'est ce qui maintient la réserve sur la valeur.

**Faut-il permettre α < 0 ? Non par défaut ; la rédaction actuelle convient.** α mesure la perception du solde
**en lui-même**, comme une charge ou un allègement futur. Les gains d'une expansion (emploi, revenus) et les pertes
d'une consolidation (effet récessif) passent déjà par `Δ_i` dans la fenêtre `[d, d + h]` de la phase C. Une
borne basse négative compterait deux fois ces effets de revenu, dans un seul sens. La borne α_bas = 0, « sauf
source qui établit une perception inverse » du solde lui-même, net des effets de revenu, est donc neutre.

**P1-a (non bloquante), la clé par adulte n'est pas neutre entre publics.** Avec `c_i = a_i / Σ w a`, chaque adulte
porte la même part de `ΔS` en euros, rapportée à son revenu : la perception relative du solde est la plus forte
pour les bas revenus (jusqu'au plancher `Y_min`) et la plus faible pour les hauts revenus. C'est une hypothèse
d'incidence (une dette remboursée par une capitation), et elle change le coût relatif des voies : une baisse
d'impôt non financée concentrée sur les hauts revenus fait percevoir une perte surtout aux ménages modestes ; une
consolidation par une hausse d'impôt sur les hauts revenus fait percevoir un gain surtout aux ménages modestes.
« Dette par habitant » est un cadrage courant du débat public, mais ce n'est pas une source sur la perception.
**Correction** : clé par défaut **proportionnelle au revenu** (`c_i = a_i max(Y_i, Y_min) / Σ_k w_k a_k max(Y_k, Y_min)`,
à écrire exactement par politologue), qui donne à chaque foyer le même terme relatif et n'ajoute aucune hypothèse
de répartition ; la clé par adulte devient une variante de sensibilité des robots (résultats par voie), ou la
clé par défaut si une source sur la perception la soutient.

**P1-b (non bloquante, condition d'activation).** α > 0 ne doit entrer **que dans le même lot** que la fenêtre
`[d, d + h]` avec comportements, prix et emploi (`J1-C3`). Activé plus tôt, avec un `Δ_i` encore mécanique, il
ferait payer à une expansion la charge perçue de la dette sans lui créditer ses effets de revenu, et
n'imputerait pas à une consolidation ses effets récessifs : une asymétrie dans l'autre sens. Ajouter cette
condition au tableau B3 / phase C.

**P1-c (non bloquante), forme de la distribution.** La fiche annonce une triangulaire sur `[0 ; α_haut]` sans dire
où est le mode. C'est le mode qui fixe la médiane des conseillers, donc le coût affiché : mode en 0, il rejoue
l'illusion fiscale ; mode en α_haut, la sanction des déficits. Le mode doit être justifié par une source ; à
défaut, une triangulaire symétrique (mode au milieu), écrite comme choix d'ignorance. Les sources citées pour
α_haut mesurent des effets électoraux, pas un coefficient de perception dans cette unité : la conversion doit être
écrite (méthode et calcul) ou α_haut reste `hypothese_de_jeu` avec sa fourchette.

**P2 à P4 : acceptées comme limites connues.** P2 a sa barrière (aucun levier de prestations ou de CSG avant `Y`
complet, `Y_min` sourcé et le test des déciles) ; P3 a son test de couverture, qui interdit d'offrir un levier à
rejet nul par omission ; P4 est traité en partie par la suppression du plafond par foyer (une seule saturation, dans
la conversion), le jugement de `u` sur des pertes concentrées des deux côtés restant en phase C. Le cas type
chiffré, les nouvelles propriétés (proportionnalité, miroir du solde, couverture) et les trois faits affichés au
joueur sont conformes.

### POL-002

**OK.** « Coefficients sourcés » ; l'évaluation du pays (dont la dette) précède toute campagne qui compte pour R1,
R2 ou R7 ; la décomposition « usure du mandat / vos mesures » est descriptive. « État de grâce » reste dans la
fiche ; à l'écran, « usure du mandat » et « période qui suit l'élection » conviennent.

### POL-003 : critère unique et table

**S1 levée.** Le critère de l'accord électoral est supprimé ; un seul critère, dans un ordre fixe pour tous
(ParlGov, sinon CHES, sinon orientation déclarée publiée au Journal officiel) ; l'UDR va à `droite` par la règle 2
faute de classification ; la variante V1 (UDR en `droite_nationale`) et la variante V2 (voix du premier tour, une
règle unique pour les deux alliances de 2024) sont obligatoires, avec des résultats par voie. La table de l'annexe
somme bien à 577 (161, 120, 87, 67, 64, 39, 0, et 39 pour `divers`).

Vérifications à faire avant `validee` (non bloquantes, `verificateur-sources` et `politologue`) :

- **S1-a, codes ParlGov de chaque parti.** La colonne est « à vérifier ». Point sensible : ParlGov distingue
  « démocratie chrétienne » et « conservateurs », que la correspondance fusionne vers `droite`. Si le Mouvement
  démocrate y est codé démocrate-chrétien (héritage de l'UDF), la règle l'enverrait en `droite`, pas en
  `centre_liberal` (écart de 37 sièges). La règle s'applique alors **sans exception** : si le résultat paraît
  faux, on change la correspondance des familles pour tous les partis, jamais le classement d'un seul groupe.
  Même contrôle pour Horizons (parti récent) et pour la France insoumise.
- **S1-b, correspondance complète.** ParlGov a d'autres familles (agrarien, enjeu unique, sans famille), et
  aucune n'est l'équivalent de `souverainistes`. Écrire ce que deviennent ces familles (passage à CHES, puis à la
  règle 2), et écrire dans la fiche que `souverainistes` ne peut recevoir de sièges que par la règle 2 : un parti
  souverainiste classé par ParlGov ou CHES irait ailleurs. Sans effet sur la répartition de 2024 (aucun groupe
  concerné), mais avec un effet possible sur V2 (nuance « droite souverainiste » du ministère, à vérifier) et sur
  le modèle de vote du J3.
- **S1-c, règle 3 appliquée à chaque groupe.** La règle « sans parti majoritaire → `divers` » est appliquée à
  LIOT ; elle doit l'être de la même façon, chiffres à l'appui, à GDR (part des membres du PCF), à Horizons &
  Indépendants et à LFI-NFP. Ajouter à l'annexe le nombre de membres du parti principal de chaque groupe.

L'écran de lancement (sièges, voix manquantes, groupes à rallier au minimum pour chaque famille, phrase
« Simplification de jeu » sur la dissolution) est descriptif et conforme.

### POL-004 : appel déterministe

**OK, le choix est neutre.** Le seuil `σ*` est unique, caché, le même pour toutes les bases, toutes les mesures et
les deux sens ; l'appel ne dépend que de `J_b` ; il n'y a plus de tirage propre à un mois ; le risque affiché `k_b`
sur 30 vient des conseillers, sans monde caché (test d'aveuglement). La perte d'imprévu est écrite comme
simplification, avec la règle réelle remplacée. Retarder K3 jusqu'aux sept assiettes est acté.

- **M5 (précision), réarmement.** Un appel par franchissement : une base déjà au-dessus de `σ*` ne rappelle pas
  quand on lui ajoute des pertes. La règle est la même pour toutes les bases, mais elle ouvre un abus symétrique,
  « concentrer les pertes sur une base déjà mobilisée ». L'ajouter à la liste de `testeur-de-jeu` (design §13.3).
- **M6 (vocabulaire du bandeau).** Avec `k_b = 1`, « près du seuil de mobilisation » surestime le risque. Écrire
  simplement : « ⟨k_b⟩ conseillers sur 30 prévoient un appel à mobiliser des ⟨base⟩ après ce texte. »
- **M1 à M3 : traitées.** Poids de 1/2 par section, sections nommées par ce que la base perd, 1963 sorti des
  contre-exemples et gardé comme donnée, assiettes corrigées seulement avec une source et écart restant publié,
  canaux des formes à sourcer. La forme « blocages et manifestations (au sens de la campagne publique) » des
  organisations patronales est acceptable tant que son canal de coût est sourcé (M3).

### Vocabulaire

Les corrections du premier passage sont faites (« cadeau », « le mal est fait », « effet honnête », « réformes
dans l'autre sens », « faibles »). Rien de nouveau à signaler.

### Corrections attendues (deuxième passage)

| Réf. | Destinataire | Correction | Avant |
| --- | --- | --- | --- |
| P1 (valeur) | politologue, eco-macro, verificateur-sources | Fourchette sourcée de α | `validee` de POL-001 ; campagnes R1, R2, R7 |
| P1-a | politologue | Clé proportionnelle au revenu par défaut ; clé par adulte en variante, ou sourcée | phase C |
| P1-b | politologue, architecte | α > 0 seulement avec la fenêtre à comportements (`J1-C3`) | phase C |
| P1-c | politologue | Mode de la triangulaire justifié ; conversion d'α_haut écrite | phase C |
| S1-a à S1-c | verificateur-sources, politologue | Codes ParlGov vérifiés, règle appliquée sans exception ; familles non correspondantes et `souverainistes` ; règle 3 chiffrée pour chaque groupe | `validee` de POL-003 |
| M5, M6 | testeur-de-jeu, ux-designer | Abus « base déjà mobilisée » ; texte du bandeau | phase D |
