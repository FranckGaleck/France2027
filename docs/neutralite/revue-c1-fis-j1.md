# Revue de neutralité J1-N9 : cœur macro (MAC-001, TRA-001, FIN-001) et leviers fiscaux (FIS-002 à FIS-005)

- Auteur : `neutralite` (version du prompt 1). Date : 2026-12-15.
- Branche relue : `j1-budget-2028` à `e4dc457`. Les fiches et les registres sont identiques à ceux de `41aebd9`.
- Objet : relecture avant le passage des fiches en `validee`, nécessaire pour que `dev-moteur` code C1-4.

Pièces relues :
- fiches `docs/mecanismes/MAC-001.md`, `TRA-001.md`, `FIN-001.md`, `FIS-002.md` à `FIS-005.md` ;
- registres `params/registre/macro.yaml`, `finances_publiques.yaml`, `fiscalite_csg.yaml`, `fiscalite_tva.yaml`,
  `fiscalite_is.yaml` et `fiscalite_energie.yaml` ;
- `fiscalite_ir.yaml` pour B10 seulement : FIS-001 est hors du champ de cette revue ;
- `params/jeu/perimetre/leviers.yaml`.

Pièces de contexte : `params/jeu/perimetre/demo.yaml` et `content/arbres/*.yaml`, pour savoir quelle voie utilise
quel levier dans la démo. Les revues `revue-phase-a-j1.md` (D1, D2) et `revue-perimetre-demo-j1.md` (N1).

Rappel de la règle appliquée. Neutralité ne veut pas dire symétrie des résultats. Je vérifie quatre choses :
- les mêmes équations pour une hausse et une baisse ;
- une source pour chaque asymétrie ;
- un vocabulaire descriptif ;
- les mêmes règles d'exposition et d'affichage pour tous les leviers.

Je ne demande jamais de corriger un écart entre voies quand les données le soutiennent.

## Verdict d'ensemble

**Aucune réserve bloquante sur le passage en `validee`.** Les sept fiches peuvent être validées et codées en C1-4
dès que les trois autres revues (verificateur-sources, econometre, architecte) sont favorables. Les réserves
ci-dessous se corrigent dans les fiches et les fichiers de jeu. Deux d'entre elles conditionnent l'**exposition**
d'un levier, pas son code :
- FIS-004 : le biais « bénéfices fixes » de l'IS (R-F4) ;
- FIS-002 : la règle 4 de D2 pour la CSG (R-F2a), déjà portée par `demo.yaml`.

| Élément | Verdict | Réserves |
| --- | --- | --- |
| MAC-001 | RÉSERVE | R-M1 préréglages d'école ; R-M2 classement de « l'école du monde » ; R-M3 vocabulaire |
| FIN-001 | RÉSERVE | R-P1 domaine du solde ; R-P2 valeur `I_0` ; R-P3 base de référence de la rémunération publique ; R-P4 lecture de K1 ; R-P5 borne de l'IS |
| Prime de risque (forme) | OK | aucune voie dominante par construction (section 3) |

(Suite de la table : TRA-001, FIS-002 à FIS-005, registres et `leviers.yaml` dans la section 5.)

---

## 1. MAC-001 — RÉSERVE

### 1.1 Mêmes équations dans les deux sens : OK

- Aucune branche de code selon le signe. Les propriétés « Symétrie » et « Effet comptable de l'emploi public »
  (`−1 000` et `+1 000` emplois par la même équation) en font des tests.
- Les seules non-linéarités sont les logarithmes. Elles sont déclarées et bornées : effets opposés à 5 % près
  pour δ ≤ 0,5 point de PIB.
- La redistribution déplace la cible de consommation dans les deux sens par la même équation.
- Trois hypothèses de départ sont neutres : l'écart de production nul au départ, `U_0` comme référence du chômage
  et des chocs gaussiens symétriques. Elles sont les mêmes pour toutes les voies et étiquetées.

### 1.2 Répercussion φ = 1 : OK

La répercussion intégrale et immédiate est sourcée : Mésange, p. 113. Elle s'applique de la même façon à la
hausse et à la baisse, et à la TVA comme aux accises. Le registre l'écrit dans `domaine_validite`.

L'asymétrie documentée par la littérature n'est pas introduite sans source, et c'est conforme. Elle est
renvoyée à la fiche TVA (voir FIS-003, R-F3). Une répercussion inférieure à 1 demanderait aussi de faire porter
le reste sur `P^ht`, faute de quoi les comptes ne boucleraient plus. C'est une raison de plus de ne pas
l'introduire au J1.

### 1.3 Écoles et absences : OK sur le fond

Les écoles ne déplacent que des paramètres (`ecoles:` du registre). Aucune n'est retenue, et `C = I` tant que
`params/ecoles/correlations.yaml` est vide.

Les signes de corrélation proposés ne déplacent pas la moyenne d'un paramètre. Ils rendent seulement plus
probables les mondes « cohérents » des deux écoles, dans les deux sens. Ils sont donc acceptables, à deux
conditions :
- ils restent `hypothese_de_jeu` avec |ρ| ≤ 0,3 ;
- la neutralité relit le fichier avant qu'il soit rempli.

**Les trois absences ne sont pas un choix d'école caché.** Chacune est une limite écrite :
- le canal ricardien (et l'effet de richesse) : Mésange l'a testé sans le trouver robuste (p. 29) ;
- l'hystérèse ;
- l'effet productif du capital public : élasticité de 0,01 à 0,5 dans la littérature citée, fiche future.

Effet de chaque absence sur les voies de la démo (arbres `liberale.yaml` et `sociale_democrate.yaml`) :

| Absence | Ce qu'elle change | Voie avantagée |
| --- | --- | --- |
| Canal ricardien | Relève l'effet de court terme de toute mesure financée par la dette, qu'elle augmente le déficit ou le réduise. Une hausse de dépense et une baisse d'impôt sur les ménages en profitent de la même façon. | Aucune entre SD et libérale. La consolidation paraît un peu plus coûteuse à court terme, et l'expansion un peu plus favorable, quelle que soit la voie. Le classement des multiplicateurs (investissement public > dépense composite > CSG ou IR) est celui de Mésange : il est sourcé et ne se corrige pas. |
| Hystérèse | Une récession ou une expansion n'a pas d'effet permanent sur le potentiel. | Aucune dans la démo : l'effet apparaît au-delà de 3 ans. À 10 ans, il ferait paraître la consolidation moins coûteuse et l'expansion moins durable, quelle que soit la voie. |
| Effet productif du capital public | L'investissement public n'a qu'un effet de demande. | Il sous-estime à 10 ans l'investissement public (nœuds communs, réserve SD5 hors démo). Mais le canal symétrique du privé manque aussi : le coût du capital n'entre pas dans l'investissement (MAC-001, section 5), et un IS plus bas n'a donc pas d'effet d'offre (L1). Il en va de même du capital humain (SD3). |

Les canaux d'offre de long terme des **deux** voies sont donc absents ensemble. Le seul canal d'offre présent au
J1 est le coût du travail (TRA-001), calibré sur le CICE. Il sert aux deux voies : SD1 par la bascule
TVA-cotisations, et L2 par sa réserve sur les allègements. Je ne vois donc pas d'avantage par construction
pour la voie libérale ou pour la voie sociale-démocrate.

Une condition s'ajoute pour la projection à 10 ans. L'étiquette « demande et prix seulement » de MAC-001 doit
figurer de la même façon sur tous les leviers concernés :
- IS ;
- investissement public ;
- emploi public ;
- formation.

Aucun écran de bilan ni de révélation ne classe des voies sur la projection à 10 ans sans cette étiquette.

### R-M1 — RÉSERVE : les préréglages d'école ne suivent pas une règle commune

**Passage en cause.** MAC-001, « Lecture selon les écoles », et les champs `ecoles:` de `macro.yaml`.
- Le préréglage keynésien déplace `λ_C`, `χ_C`, `χ_W`, `λ_W`, `λ_M` et `σ_M` (selon la fiche), plus `ε_bas` et
  `ε_haut` de TRA-001.
- Le préréglage « offre » déplace `χ_W`, `λ_W`, `λ_P` et `σ_X`, plus `ε_bas` et `ε_haut`.
- Aucun des deux n'a de règle écrite qui dise pourquoi il ne touche pas aux paramètres de l'autre :
  - « offre » laisse `λ_C`, `χ_C`, `λ_M` et `σ_M` au centre ;
  - « keynésienne » laisse `λ_P` et `σ_X` au centre.
- Incohérence entre la fiche et le registre : la fiche range `σ_M` bas dans la lecture keynésienne, mais
  `macro.importations.elasticite_prix` n'a pas de champ `ecoles:`.

**Problème.** En mode « monde choisi », un préréglage qui déplace plus de paramètres donne un monde plus marqué.
Ce n'est pas un résultat des données : c'est une différence de règle entre écoles.

**Correction (eco-macro, econometre).**
1. Écrire la règle dans l'en-tête de `macro.yaml` et dans la fiche : « une école déplace un paramètre si, et
   seulement si, sa thèse publiée porte sur lui ; sinon, il reste à la centrale ». Pour chaque paramètre laissé
   au centre par une école, donner la raison en une ligne. Par exemple, `σ_X` dans la lecture keynésienne :
   aucune thèse keynésienne publiée sur l'élasticité-prix des exportations.
2. Ou bien compléter le miroir là où une thèse existe (`λ_P` bas pour la lecture keynésienne, `λ_M` haut pour
   « offre »), chacun avec sa source.
3. Aligner `σ_M` : ajouter `ecoles: {keynesienne: basse, nouvelle_synthese: centrale}` au registre, ou le retirer
   de la fiche.

### R-M2 — RÉSERVE : le classement de « l'école du monde » à la révélation

**Passage en cause.** `docs/spec/design.md` §12.1, point 6 : la révélation affiche « l'école du monde ».
MAC-001 tire chaque paramètre dans sa fourchette, sans école.

**Problème.** Si le libellé « école du monde » est calculé comme la distance aux préréglages, un préréglage qui
déplace plus de paramètres est plus souvent la plus proche, ou plus rarement. Le libellé dépend alors de la
règle des préréglages (R-M1), pas du monde tiré.

**Correction (eco-macro, avec game-designer-systemes pour l'écran).** Écrire dans MAC-001 la règle de classement :
1. mêmes paramètres pour chaque école, et même métrique ;
2. un seuil commun au-dessous duquel le monde est dit « proche du consensus » ;
3. le libellé affiche toujours les deux ou trois paramètres qui l'expliquent.

La révélation lit cette règle et n'en invente pas d'autre.

### R-M3 — RÉSERVE (forme) : vocabulaire

Les fiches s'ouvrent depuis « Pourquoi ce chiffre ? » : leur texte est lu par le joueur.

| Passage | Problème | Correction |
| --- | --- | --- |
| MAC-001, « Interface avec FIN-001 », point 3 : « dérapage du déficit de 2024 » | « Dérapage » suppose une perte de contrôle | « écart du déficit de 2024 à sa prévision » |
| MAC-001, « Limites » : « le littérature l'estime » | Coquille | « la littérature l'estime » |

Le reste du vocabulaire est descriptif : « pèse sur les salaires », « effet comptable », « fuite par les
importations » (terme technique). C'est OK.

---

## 2. FIN-001 — RÉSERVE

### 2.1 Mêmes équations dans les deux sens : OK

- Recettes en « base × taux », dépense typée, stabilisateur du chômage, part `μ_apu` de la TVA, recettes affectées
  des APUL : une seule formule chacun, sans branche de signe. La propriété `ΔCF(+x) = −ΔCF(−x)` en fait un test.
- Le résidu `R^res` suit sa base et ne dépend pas des taux des leviers. Il ne favorise donc aucun sens.

### 2.2 Plancher à zéro des émissions nouvelles : OK, l'asymétrie est justifiée

`w_t = max(0, …)` : un État ne peut pas émettre une dette négative. C'est une identité de définition. Elle n'a
pas besoin de source empirique, et c'est la bonne justification. De part et d'autre du plancher, la pente est la
même : un excédent qui reste sous les tombées baisse `w_t` comme un déficit le monte.

Le plancher ne mord que si l'excédent trimestriel dépasse les tombées. Elles valent `D/(4M)`, soit environ 100 Md€
par trimestre aux comptes de 2025 (3 460 / 34). Cela représente plus de 13 points de PIB par an, ce qui n'est pas
atteignable avec des facteurs de dépense bornés à ± 20 %. Le plancher n'a donc aucun effet de jeu au J1.

Une précision de forme : le résumé dit « le seul effet non linéaire est le plancher ». Écrire plutôt « le seul
effet non linéaire de la charge d'intérêts ». Le rapport `w_t` et l'indicatrice du chômage ne sont pas des
non-linéarités de signe, mais la phrase est trop large.

### 2.3 Prime de risque : voir section 3 (OK sur la forme)

### R-P1 — RÉSERVE : le domaine de validité du solde exclut les excédents

**Passage en cause.** FIN-001, « Prime de risque », Domaine de validité : « déficit de 0 à 10 % ».

**Problème.** Un joueur qui atteint un excédent reçoit la mention « hors du domaine des données ». Un déficit de
9 % ne la reçoit pas. La mention tombe donc d'un seul côté. Or l'échantillon de la source (31 pays, 1980-2008)
contient des excédents. La borne n'est pas justifiée par la source.

**Correction (eco-fiscalite).** Écrire le domaine selon l'échantillon de `imf-wp-10-184-baldacci-kumar` : un solde
de −10 % à +x %, avec x relevé dans les statistiques descriptives de la source. À défaut, une borne symétrique
étiquetée `hypothese_de_jeu`. Même chose pour la dette (60 à 150 %), si la source la justifie autrement.

### R-P2 — RÉSERVE : `I_0` doit être la valeur mesurée au départ, et pas 0

**Passage en cause.** FIN-001 : « `I_0` : valeur au départ, 0 tant que `POL-` n'est pas implémentée ».

**Problème.** Avant `POL-`, la valeur 0 est correcte : le terme est nul. Mais si, une fois `POL-` branchée, `I_0`
restait à 0 alors que l'indice de départ est positif, deux choses se produiraient :
- le terme `κ_I (Ī − I_0)` serait positif dès le premier mois, sans action du joueur ;
- il ne pourrait plus descendre sous zéro, alors que la fiche promet « même effet pour la montée et la décrue ».

La prime de départ (147 à 152 points de base en octobre et novembre 2026) contient déjà l'instabilité de 2024 à
2026. Elle serait alors comptée deux fois.

**Correction (eco-fiscalite, politologue).** Écrire : « `I_0` = valeur de l'indice `POL-` au mois de départ,
calculée sur l'état de départ ; le terme est nul au départ et peut devenir négatif quand l'instabilité recule ».
Ajouter la propriété en test : à législation constante et indice constant, la prime reste à `prime_0`.

### R-P3 — RÉSERVE : la base de référence de la rémunération publique est une convention qui cadre D2

**Passage en cause.** FIN-001, « Base de référence » : « Pour le point d'indice de la fonction publique, que la
loi n'indexe pas, c'est une convention de jeu » (volume constant, donc nominal indexé sur les prix).

**Problème.** La convention choisit le sens dans lequel le décret D2 (point d'indice) est lu :
- avec la référence indexée, un gel affiche une économie d'environ l'inflation × 370 Md€, et une revalorisation
  au rythme des prix ne coûte rien ;
- avec la référence légale, sans indexation, le gel ne rapporte rien et la revalorisation coûte.

Les deux conventions sont défendables. Aucune n'est neutre en soi. Ce qui compte, c'est qu'elle soit dite.

**Correction (eco-fiscalite, narrative-designer).**
1. Inscrire la convention comme `hypothese_de_jeu` dans le registre (champ `indexation` des facteurs, ou note du
   facteur `remunerations`).
2. Le bandeau de coût de D2 et « Pourquoi ce chiffre ? » nomment la référence avec la même phrase dans les deux
   sens : « par rapport à une référence où le point d'indice suit les prix (convention du jeu ; la loi ne
   l'indexe pas) ».

### R-P4 — RÉSERVE : la lecture de K1

Voir la section 3.3.

### R-P5 — RÉSERVE (forme) : la borne basse de l'IS se présente comme une interdiction européenne

**Passage en cause.** FIN-001, « Bornes légales proposées » ; FIS-004, « Domaine de validité » : `fiscal.is.taux.normal`
min 0,15 avec `id_contrainte: ue.pilier2.taux_minimum`.

**Problème.** La fiche le dit elle-même : le Pilier 2 n'interdit pas un taux national inférieur à 15 %, il fait
payer l'écart ailleurs. Un refus `HORS_BORNE` signé `ue.pilier2…` dirait au joueur que l'Union lui interdit cette
baisse. C'est faux, et cela ne vise que la voie qui baisse l'IS. Les autres bornes de jeu sont étiquetées
`jeu.*` : `jeu.tva.taux_normal_max`, `jeu.csg.bornes`, `jeu.carbone.max`.

**Correction (eco-fiscalite, eco-europe).** Renommer l'identifiant en `jeu.is.plancher_pilier2`, avec ce
`detail` : « au-dessous de 15 %, l'impôt complémentaire minimum (Pilier 2) reprendrait l'écart pour les grands
groupes ; le jeu ne le modélise pas ». Ce traitement est le même que celui des autres bornes de jeu.

---

## 3. Prime de risque : forme, voie dominante et crise K1

### 3.1 Forme : OK

`prime_t = prime_0 + β_d (d − d_0) + β_s (s_0 − s) + κ_I (Ī − I_0)`

- La forme est linéaire et sans seuil. Une baisse de dette baisse la prime avec la même pente, et un recul du
  déficit aussi.
- `β_d` est sourcé : Baldacci et Kumar, de 1 à 6 points de base par point de dette. Le facteur de transposition
  du niveau des taux à l'écart avec le Bund est écrit, avec une raison de le croire haut et une raison de le
  croire bas.
- `β_s` et `κ_I` sont des `hypothese_de_jeu`, étudiables et tirés. Leur borne basse est 0, ce qui donne la
  lecture « la dette seule compte » ou « l'instabilité ne compte pas ».
- Les trois lectures d'école ne déplacent que ces paramètres. Aucune n'est retenue.

### 3.2 Pas de voie dominante par construction : OK, avec une condition sur la lecture

Ordres de grandeur au monde central, aux comptes de 2025 :

- **« Ne rien faire. »** Avec 5,1 % de déficit et environ 3 % de croissance nominale, la dette monte d'environ
  1,6 point par an. La prime monte alors d'environ 5 points de base par an, de 2 à 10 selon le monde. Le statu quo
  se dégrade donc lentement, par la même pente que celle qui récompenserait une baisse de la dette. Il ne domine
  pas.
- **« Réduire à tout prix. »** Un point de PIB de déficit en moins :
  - le terme de solde baisse la prime de 5 points de base (de 0 à 17) ;
  - la charge d'intérêts baisse de quelques centaines de millions d'euros la première année ;
  - le coût de demande est de l'ordre de −0,8 point de PIB et de −33 000 emplois marchands à 1 an pour une
    dépense composite (Mésange, p. 105).

  Par la prime, la récompense est faible devant le coût de demande, la première année. La consolidation ne
  domine donc pas, et elle n'est pas pénalisée au-delà de ce que disent les sources.
- **« Dépenser sans compter. »** C'est le pendant :
  - la prime monte de 5 à 17 points de base par point de PIB de déficit ;
  - la charge d'intérêts monte peu la première année, car seuls `1/(4M)` de la dette et la dette nouvelle sont
    refinancés ;
  - au J1, la prime n'entre pas dans la demande (MAC-001, Limites).

  Sur 12 mois, le moteur n'oppose donc à une expansion financée par la dette qu'un coût d'intérêts faible et le
  seuil de K1. Ce n'est pas un biais de construction : c'est la conséquence déclarée des variantes de Mésange à
  taux réels constants. Les deux voies y ont accès, par la dépense ou par la baisse d'impôt.

  En revanche, `game-designer-equilibrage` doit le vérifier avec les robots, et non par un réglage des équations.
  Si la stratégie « déficit » domine les deux voies dans les robots de fumée, la réponse passe par :
  - l'information (bande des conseillers sur la prime) ;
  - les objectifs déclarés ;
  - le seuil de K1, sourcé ou `hypothese_de_jeu` ;

  et jamais par une hausse ad hoc de `β`.

**Asymétrie entre leviers, distincte de la prime.** Une baisse d'IS financée par la dette n'a, au J1, aucun effet
de demande ni d'offre : bénéfices fixes, pas de coût du capital. Une hausse de dépense en a un. Sur 12 mois, la
même hausse du déficit rapporte donc plus de croissance par la dépense que par l'IS.
- Pour la dépense, l'IR et la CSG, l'écart suit Mésange : il est soutenu par les données et ne se corrige pas.
- Pour l'IS, il tient à des canaux absents. Il doit donc être affiché comme biais (FIS-004, R-F4).

FIN-001 doit aussi dire si les revenus distribués `AUT` (MAC-001) se calculent sur l'excédent avant ou après IS.
Dans le second cas, une baisse d'IS passe aux ménages du cinquième 5. Dans le premier, elle n'a aucun effet sur
eux. Les deux sont défendables, mais la fiche doit trancher et l'écrire (correction à eco-macro et eco-fiscalite,
rattachée à R-F4).

### 3.3 R-P4 — RÉSERVE : la lecture de K1 doit être symétrique

La crise K1 est une règle de jeu sur `taux.prime_de_risque`, dans `params/jeu/`, hors de la fiche. Elle est
neutre si quatre conditions sont tenues. Elles sont à reporter dans la fiche `FIN-` de K1 et dans les textes :

1. **Déclenchement sur la seule prime.** Le seuil porte sur `taux.prime_de_risque`, plus le besoin de financement
   si le design le garde. Il ne porte jamais sur la composition de la mesure qui a fait monter la prime (dépense
   ou baisse d'impôt). Le seuil est sourcé (TAUX-2022, OAT-2024) ou `hypothese_de_jeu`, publié avec sa valeur.
2. **Texte sans attribution par type de mesure.** Les fragments de K1 citent les variables du moteur : dette,
   déficit, instabilité, et la contribution de chaque terme de la prime. Ils ne désignent jamais « la dépense »
   ou « les baisses d'impôt » en général. Si le terme dominant est l'instabilité, le texte le dit aussi.
3. **Décrue rapportée comme la montée.** Une baisse de la prime due à une baisse de la dette ou du déficit fait
   l'objet d'un fragment de même rang que la montée, à seuil de variation égal. C'est la même règle que N14 de
   `revue-noms-ministre-j1.md` : une information donnée dans un seul sens n'est pas neutre.
4. **Dette en excédent** : voir R-P1.

---

## 4. TRA-001 — RÉSERVE (forme)

### 4.1 Mêmes équations : OK

- Les élasticités `ε` sont positives, et le signe est porté par l'équation : `c^TRA = − Σ n_k ε_k z_k`.
- Les propriétés « Symétrie » (à 1 % près pour δ ≤ 2 points) et « Neutralité de législation constante » en font
  des tests.
- Le domaine (10 points sur une tranche) vaut dans les deux sens.
- Les seuils 1,6 et 2,5 SMIC sont des `hypothese_de_jeu` déclarées, sans effet de sens.

### 4.2 Écoles : OK

Trois lectures se partagent la fourchette d'`ε` :
- l'offre au bord haut ;
- la lecture keynésienne au bord bas ;
- les évaluations micro-économétriques au centre.

Aucune n'est retenue. La trappe à bas salaires est absente, et c'est écrit comme une limite. Elle concerne les
allègements, que les deux voies utilisent (SD1 et la réserve de L2). Son absence n'avantage donc aucune voie.

### R-T1 — RÉSERVE (forme) : un jugement sans source, et un contrôle de calage tourné d'un seul côté

| Passage | Problème | Correction |
| --- | --- | --- |
| « Domaine de validité » : « les évaluations des exonérations sur les hauts salaires sont rares et jugées peu efficaces ; aucune n'est ouverte ici » | Jugement de valeur sans source. La fiche reconnaît n'en avoir ouvert aucune. | « les évaluations des exonérations sur les hauts salaires sont rares ; aucune n'est ouverte ici, et `ε_haut` au-delà de 3,5 SMIC n'a pas de donnée propre » |
| « Calage sur l'épisode CICE » : « Un résultat au-dessus de 281 000 avec un taux de marge en baisse signale une surestimation » | Le diagnostic ne regarde que le côté haut. Rien n'est dit d'un résultat trop bas. | Ajouter : « un résultat au-dessous de 111 000 avec un taux de marge au-dessus du témoin signale une sous-estimation ; les deux cas vont à econometre par la même règle de `60-validation.md` » |
| Même section : « doit donner au monde central un effet de l'ordre de la moitié basse de la fourchette publiée » | Une attente écrite avant le calcul peut orienter un recalage. La fiche dit que ce n'est pas une cible, et c'est bien. | Garder la phrase, en ajoutant : « attente de cohérence, sans effet sur le verdict de l'épisode » |

---

## 5. Leviers fiscaux

### 5.1 FIS-002 (CSG) — RÉSERVE

**Mêmes équations : OK.**
- `ΔR = δ_a B_a + δ_r B_r + δ_p B_p`, linéaire et exacte dans les deux sens. L'aller-retour est neutre.
- Les bornes sont contrôlées avec le même `detail` dans les deux sens. `δ_r ≥ −0,038` est une borne de définition
  (taux réduit positif).
- La déductibilité est une `hypothese_de_jeu` : la variation porte sur la part non déductible, et la règle est la
  même dans les deux sens. Elle surestime un peu le gain net d'une hausse et le coût net d'une baisse, de façon
  symétrique.
- Les trois lectures d'école sont attribuées et reposent sur les mêmes sorties.

**R-F2a — RÉSERVE (exposition) : la règle 4 de D2 et la réserve N1 n'apparaissent ni dans la fiche ni dans
`leviers.yaml`.**
- Passage en cause :
  - FIS-002, « Limites » et « Domaine de validité » ;
  - `leviers.yaml`, entrée `csg`, où `biais: null` est sans condition.
- Problème : `demo.yaml` applique N1 :
  - mesure de la part de l'effet mécanique sur le dernier décile de RFR par part ;
  - réglage séparé de la CSG sur le patrimoine (`δ_p`) placé sous R1.

  Mais la fiche, qui sera lue par `dev-moteur` et par econometre pour cette mesure, n'en dit rien. Il y a de
  plus un défaut propre à la fiche. Les assiettes nationales sont réparties par des `κ` uniformes sur la
  population du jeu, et cette population compte 39 % et 55 % de foyers en moins dans les tranches à 41 % et 45 %
  (revue de la phase A, D1). La part de `δ_p` attribuée au sommet est donc **sous-estimée**, et celle des autres
  segments surestimée, d'environ ces proportions. Une hausse de la CSG sur le patrimoine paraît alors plus lourde
  pour les classes moyennes qu'elle ne l'est. Une baisse paraît leur profiter davantage. Le biais est symétrique
  en signe, mais il fausse la vue « Gagnants et perdants ». C'est exactement le cas que R1 couvre.
- Correction :
  - eco-fiscalite (fiche) :
    1. ajouter à « Limites » : « répartition de `δ_p` par segment faussée au sommet tant que B10 n'est pas fait
       (population sous-représentée dans les tranches hautes) : vue par segment de `δ_p` sous R1 (revue de la
       phase A, D2 ; revue du périmètre, N1) » ;
    2. ajouter à « Propriétés » le calcul de la part de `ΔR` sur le dernier décile pour `δ_a`, `δ_r` et `δ_p`
       pris séparément, que econometre publie.
  - Manager (`leviers.yaml`) :
    1. reporter dans l'entrée `csg` les deux `conditions_supplementaires` de `demo.yaml` ;
    2. pour `biais`, mettre `levier.biais.sommet_ir` (clé commune avec le barème, voir R-L1) si la mesure place
       `δ_p` sous R1.

**R-F2b — RÉSERVE (forme) : vocabulaire.**
- Passage : « c'est un levier lourd ».
- Problème : « lourd » évoque une charge.
- Correction : « c'est un levier à fort rendement et à assiette large ».

### 5.2 FIS-003 (TVA) — RÉSERVE (forme)

**Mêmes équations : OK.** `ΔR = δ_n B_n`, avec la même répartition par payeur dans les deux sens. Les bornes de
15 % (directive, art. 97) et de 25 % (`hypothese_de_jeu`) ont le même `detail`.

**φ = 1 : OK au J1.** Voir 1.2. L'asymétrie de la littérature n'entre pas au J1, et c'est conforme : elle n'est pas
encore vérifiée. Mais la fiche doit en dire l'effet de sens. Si l'asymétrie se confirme, la répercussion
intégrale **surestime la baisse des prix d'une baisse de TVA**, donc le gain de pouvoir d'achat qu'on en attend.
Pour une hausse, l'écart est faible.

**R-F3 — RÉSERVE (forme).**
1. « Limites » : ajouter « Répercussion intégrale et immédiate dans les deux sens (Mésange, p. 113). Des études
   trouvent une répercussion plus faible des baisses que des hausses (à vérifier, section Comportements) : si elle
   se confirme, le jeu surestime l'effet sur les prix d'une baisse de TVA. » La même phrase va dans « Pourquoi ce
   chiffre ? » pour les deux sens.
2. « Comportements » : la ligne « 0,3 en baisse, 0,9 en hausse » mêle deux choses :
   - une baisse ciblée d'un taux réduit sur un secteur (restauration, 2009) ;
   - une asymétrie générale.

   Écrire que la valeur de la baisse vient d'un cas sectoriel. Elle ne se transpose pas telle quelle au taux
   normal : un facteur de transposition explicite est à fixer. Toute asymétrie future passera par un paramètre
   sourcé, relu par la neutralité.
3. « Lecture selon les écoles » : OK. « Impôt efficace » est attribué à une lecture, et l'autre lecture est donnée
   en regard.

### 5.3 FIS-004 (IS) — RÉSERVE

**Mêmes équations : OK.** `ΔR = δ_n B_25`, linéaire, avec aller-retour neutre. Le domaine (3 points, hypothèse) vaut
dans les deux sens. Les bornes : voir R-P5 pour l'identifiant du plancher.

**R-F4 — RÉSERVE (exposition) : le levier n'a pas de biais affiché, alors que son comportement omis est du même
ordre que celui du carbone, ou plus grand.**
- Passage en cause :
  - FIS-004, « Limites » : « Bénéfices fixes : aucune réponse des bénéfices déclarés ni de l'investissement
    au J1 » ;
  - `leviers.yaml`, `impot_societes`, `biais: null`.
- Problème :
  - Le carbone porte un biais affiché, « les émissions ne réagissent pas au prix », parce que son comportement
    est omis.
  - L'IS omet deux comportements :
    - la réponse des bénéfices déclarés, que le registre chiffre par une semi-élasticité de 0,8 à 1,4
      (`mobilite.benefices.semi_elasticite`, à transposer) ;
    - l'effet du coût du capital sur l'investissement : −0,44 à long terme dans Mésange, p. 44, la source même
      de MAC-001.
  - Au bord du domaine, 3 points, une semi-élasticité de 0,8 sans transposition ferait varier la base d'environ
    2,4 %, soit environ 1,3 Md€ sur un effet mécanique de 7,6 Md€ (environ 17 %). Le chiffre réel dépend du
    facteur de transposition, mais il n'est pas du second ordre, contrairement à ce que dit la fiche en deçà de
    3 points.
  - Le levier est l'instrument racine de L1. Sans biais affiché, le coût d'une baisse est surestimé et le
    rendement d'une hausse aussi, mais seul ce levier ne le dit pas.
- Correction : une règle commune à tous les leviers, écrite une fois dans l'en-tête de `leviers.yaml` et dans le
  gabarit des fiches. Elle ne demande pas de modifier un résultat. Elle demande d'appliquer à l'IS la règle déjà
  appliquée au carbone.
  > « Chaque fiche de levier chiffre, au bord de son domaine de validité, l'écart entre l'effet mécanique et
  > l'effet avec le comportement omis, pris aux deux bornes de sa fourchette du registre, avec le facteur de
  > transposition écrit. Si l'écart dépasse 5 % de l'effet mécanique (seuil de neutralité, `hypothese_de_jeu`),
  > le levier porte un biais affiché, dans les deux sens, que son épisode de rendement soit vert ou non. »
  1. eco-fiscalite :
     - chiffrer l'écart pour FIS-002 (revenu déclaré, ERI 0,02 : au-dessous du seuil ; revenus du capital : à
       sourcer), FIS-003 (répercussion), FIS-004 (bénéfices) et FIS-005 (émissions) ;
     - écrire dans FIS-004 la phrase « au-delà de 3 points » en cohérence avec ce chiffre.
  2. Manager : `impot_societes.biais: levier.biais.benefices_fixes` si l'écart dépasse le seuil. Texte proposé à
     narrative-designer, même forme que le carbone : « Les bénéfices déclarés et l'investissement ne réagissent
     pas au taux dans cette version : le coût d'une baisse et le rendement d'une hausse sont surestimés. »
  3. eco-macro et eco-fiscalite : trancher `AUT` avant ou après IS (section 3.2) et l'écrire dans MAC-001,
     FIN-001 et FIS-004.

  Le seuil de 5 % est une proposition. Le manager peut en fixer un autre, à condition qu'il soit le même pour tous
  les leviers.

**Lecture selon les écoles : OK.** L'incidence et la mobilité sont renvoyées aux fiches de comportement, avec les
mêmes équations dans les deux sens.

### 5.4 FIS-005 (carbone) — OK

- **Mêmes équations : OK.**
  - `ΔR = (c − c_0) E`, avec `ΔR(c_0 + x) = −ΔR(c_0 − x)` exactement.
  - La TVA induite n'est comptée qu'une fois (couche mécanique et couche totale séparées, invariant I5).
  - La répercussion `φ` est la même que pour la TVA.
- **Validité pour |Δc| ≤ 15 €/t : OK, l'asymétrie est justifiée.** Le domaine est symétrique autour de 44,6 €/t et
  sourcé par la plus grande variation observée (+14,1 €/t en 2018). Les bornes du levier ne sont pas symétriques
  (0 et 100). Elles sont de définition et de jeu, et la fiche les sourcent (`c ≥ 0` ; cible de 2030 de la loi
  de 2015). Au-delà de 15 €/t dans un sens ou dans l'autre, la même mention s'affiche.
- **Biais « émissions fixes » affiché même avec l'épisode vert : j'approuve la décision du manager.**
  CARBONE-2018-RENDEMENT ne valide que le rendement à assiette donnée, pas l'absence de réaction des émissions.
  Le biais est aussi le seul endroit où le joueur apprend que le **bénéfice** attendu de la mesure, la baisse des
  émissions, n'est pas calculé. Sans lui, la vue ne montrerait que la charge par segment. Avec la règle de R-F4,
  ce traitement devient le cas général et non une exception.
- **Remarques de forme** (non bloquantes, pour narrative-designer et eco-fiscalite) :
  1. « Limites » : « une baisse la sous-estime » est juste au sens de la recette, mais se lit mal. Écrire : « une
     hausse surestime le gain de recette, une baisse surestime la perte de recette ».
  2. Le texte du biais `levier.biais.emissions_fixes` dit les deux faces : « Les émissions ne réagissent pas au
     prix dans cette version : l'effet sur la recette est surestimé dans les deux sens, et l'effet sur les
     émissions n'est pas calculé. »
  3. Ces règles valent pour toutes les familles. La famille écologiste n'a aucun traitement propre de ce levier.

---

## 6. Registres et `leviers.yaml`

| Fichier | Verdict | Remarque |
| --- | --- | --- |
| `params/registre/macro.yaml` | RÉSERVE | R-M1, point 3 (`σ_M` sans `ecoles:`). L'en-tête « aucun paramètre n'est propre à un sens de variation » est conforme. La note de `macro.prix.repercussion_taxes_produits` est conforme. |
| `params/registre/finances_publiques.yaml` | OK | Statuts cohérents avec la fiche (`β_s` et `κ_I` `hypothese_de_jeu`). Ajouter la convention de R-P3. |
| `params/registre/fiscalite_csg.yaml`, `fiscalite_tva.yaml`, `fiscalite_is.yaml` | OK | Paramètres légaux, `fixe`, sans note orientée. |
| `params/registre/fiscalite_energie.yaml` | OK | Entrée en commentaire tant que l'unité manque. Pas d'effet de neutralité. |
| `params/registre/fiscalite_ir.yaml` | hors relecture | FIS-001 n'est pas dans ce lot. Voir R-L1 pour B10. |
| `params/jeu/perimetre/leviers.yaml` | RÉSERVE | R-L1 ci-dessous. Tous les leviers sont à `expose: false` : aucun n'est exposé à tort aujourd'hui. |

**R-L1 — RÉSERVE : `leviers.yaml` ne porte pas encore les conditions de neutralité qui gouvernent l'exposition.**
1. **Barème de l'IR (B10).** L'entrée a `biais: null`, avec en commentaire « condition R1 : exposé seulement avec
   IR-REC vert ou biais affiché ». C'est conforme à l'ADR 0004, point 6, et au §11.4 corrigé (D1). Mais le
   champ doit nommer la clé dès maintenant : `biais: levier.biais.sommet_ir`, avec le texte chiffré tiré de
   `data/jeu/B10-biais-sommet-ir.json` quand il existe. Ajouter la condition : « exposé seulement si IR-REC
   (reconstruction C-B10-b, ADR 0006 point 32) est vert, ou si B10 est affiché et testé dans les deux sens ».
   Le passage de `expose` à `true` est relu par la neutralité, comme tout passage depuis `ferme_biais`.
2. **CSG** : R-F2a.
3. **IS** : R-F4.
4. **En-tête** : y écrire la règle commune de R-F4, et rappeler la règle 4 de D2 pour tout levier, présent ou à
   venir. `impot_fortune`, à ajouter avec sa fiche, entre directement sous R1 (`demo.yaml`, N1, point 3).

---

## 7. Vocabulaire des fiches et des notes

Le vocabulaire est descriptif dans l'ensemble :
- « allègements de cotisations » est le terme légal ;
- « effet comptable », « fuite par les importations » et « éviction par les prix » sont des termes techniques ;
- les jugements (« impôt efficace », « moins distordant ») sont attribués à des lectures, avec la lecture opposée
  en regard.

J'ai cherché dans les sept fiches, les registres et `leviers.yaml` : fardeau, cadeau, assistanat, charges
sociales, pression fiscale, dérapage, laxisme, rigueur, austérité, relance, gaspillage, vertueux, assainissement,
soutenable, exil, confiscatoire. Les seuls passages à corriger sont ceux de R-M3, R-T1 et R-F2b.

---

## 8. Table complète des verdicts

| Élément | Verdict | Réserves | Bloque `validee` ? | Bloque l'exposition ? |
| --- | --- | --- | --- | --- |
| MAC-001 | RÉSERVE | R-M1, R-M2, R-M3 | non | non (R-M1 et R-M2 bloquent le mode « monde choisi » et la révélation de l'école, hors démo publique sans eux) |
| TRA-001 | RÉSERVE (forme) | R-T1 | non | non |
| FIN-001 | RÉSERVE | R-P1, R-P2, R-P3, R-P5 | non | R-P3 avant l'exposition de D2 ; R-P2 avant le branchement de `POL-` |
| Prime de risque et K1 | OK (forme) ; RÉSERVE (lecture de K1) | R-P4 | non | avant l'exposition de K1 |
| FIS-002 (CSG) | RÉSERVE | R-F2a, R-F2b | non | oui, pour `csg` : mesure de la règle 4 de D2 (déjà dans `demo.yaml`) |
| FIS-003 (TVA) | RÉSERVE (forme) | R-F3 | non | non |
| FIS-004 (IS) | RÉSERVE | R-F4 (avec R-P5) | non | oui, pour `impot_societes` : écart chiffré et biais affiché si au-delà du seuil |
| FIS-005 (carbone) | OK | remarques de forme | non | biais affiché (décision du manager, approuvée) |
| `macro.yaml` | RÉSERVE | R-M1, point 3 | non | non |
| `finances_publiques.yaml` | OK | (R-P3 à inscrire) | non | non |
| `fiscalite_csg.yaml`, `_tva`, `_is`, `_energie` | OK | — | non | non |
| `leviers.yaml` | RÉSERVE | R-L1 | non | oui, pour `bareme_ir` (B10), `csg` et `impot_societes` |

**Aucune RÉSERVE BLOQUANTE.** Les fiches peuvent passer en `validee` du point de vue de la neutralité. Il faut
mettre `neutralite: favorable_avec_reserves` dans leurs `revues`, avec un renvoi à ce fichier.
