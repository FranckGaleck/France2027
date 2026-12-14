# Revue du directeur de jeu : fiches POL-001 à POL-004 (brouillons)

- Auteur : `directeur-jeu` (version du prompt 1), à la demande du manager, après la tâche J1-DJ-B2.
- Date : 2026-12-15.
- Relu : `docs/mecanismes/POL-001.md` à `POL-004.md` (brouillons de `politologue`) ;
  `docs/spec/design-annexes/j1-ressources-et-calendrier.md` (dont ma revue, §9) ; `design.md` révision A6b
  (§6.1, §10.3, §13) ; ADR 0004, partie 3, points 11 et 12.
- Intention : le joueur doit comprendre ce que coûte une mesure et pourquoi, sentir que sa popularité dépend de
  lui, pouvoir jouer quelle que soit sa famille, et vivre une mobilisation comme une conséquence qu'il aurait pu
  prévoir, pas comme un coup de dés.

Cette revue ne touche ni aux sources ni aux valeurs du registre : ces décisions appartiennent à `politologue` et
à `econometre`. Elle dit ce qui sert le jeu, ce qui le gêne, et ce qu'on peut simplifier sans rien perdre (ADR
0004, point 11). Aucune de ses propositions ne touche à la neutralité : chacune s'applique de la même façon dans
les deux sens.

## 1. Le joueur comprend-il pourquoi un texte coûte cher ?

**Oui, à condition de ne jamais lui montrer la mécanique.** Le rejet prévu dépend de λ, *h*, *u*, d'une fenêtre,
de 30 segments et d'une médiane sur 30 membres. Le joueur n'a besoin que de trois faits : **combien de personnes
perdent**, **combien elles perdent** (un peu ou beaucoup), **qui elles sont**. La décomposition exacte par
segment de POL-001 (membres d'ordre 15 et 16) les donne tous les trois.

Forme proposée pour « Pourquoi ce chiffre ? » (le texte définitif revient à `ux-designer` et
`narrative-designer`) :

> **Rejet prévu : 12.** 3 adultes sur 10 perdent à ce texte, dont 2 fortement. Ce sont surtout : ⟨segment⟩,
> ⟨segment⟩, ⟨segment⟩. Une perte pèse environ deux fois plus qu'un gain de même taille. Médiane de vos
> conseillers.

λ, *h*, *u*, la fenêtre et la médiane restent dans la fiche, à un clic. Trois règles doivent en revanche être
dites au joueur, parce qu'elles changent ses choix :

1. **Un texte se juge en bloc** : une compensation dans le même texte réduit le rejet. C'est une vraie décision
   de composition (faire un paquet ou non) ; elle s'oppose à la règle de durée du §3.2 de l'annexe (un texte
   large passe plus lentement). Il faut la garder au J1.
2. **Annoncer une perte pour plus tard ne coûte pas moins** (date d'impulsion à l'adoption). Le dire évite que
   le joueur cherche une ruse qui ne marche pas.
3. **Le coût d'un même brouillon change d'un mois à l'autre**, parce que la prévision et l'état du pays changent.
   « Pourquoi ce chiffre a-t-il changé ? » doit répondre par ce qui a bougé (segments, revenus prévus), sinon P5
   est en danger.

**Point bloquant : deux saturations en série.** *u* = 2 % du revenu, avec λ ≈ 2, sature la perte d'un foyer dès
environ 1 % de revenu perdu. La conversion sature ensuite à `R_sat` = 0,5. Avec ces deux plafonds, le coût
devient presque insensible à l'ampleur : une fois qu'un groupe est touché, le toucher deux fois plus fort ne
coûte presque rien de plus. Pour le joueur, cela contredit l'intuition (« j'ai doublé la hausse, le coût n'a pas
bougé »), et cela pousse à faire des mesures fortes et concentrées, dans les deux sens. Je demande que les robots
vérifient le critère de lisibilité suivant : **dans la plage usuelle d'un levier, doubler une mesure augmente son
coût en rejet prévu d'au moins la moitié.** S'il échoue, on garde **une seule** saturation forte : soit on relève
*u*, soit on supprime `R_sat`, après calage de `c_max`. Le choix revient à `politologue` et
`game-designer-equilibrage`.

## 2. Le gain sur la popularité publiée crée-t-il une boucle intéressante ?

**Le principe est bon. Avec les valeurs actuelles, la boucle est trop faible.**

- **Gain calculé sur la valeur publiée : accepté** (question ouverte 1 de POL-002). Le joueur voit le chiffre qui
  fixe son gain, et l'écart entre un sondage et la réalité devient une leçon, pas une injustice.
- **Ce qui marche** : l'état de grâce qui s'use. Il pousse à agir tôt, et le joueur le sent.
- **Ce qui ne marche pas encore** :
  - **la popularité ressemble surtout à une horloge.** Avec β = 0,15, une mesure nettement impopulaire retire
    quelques points de popularité nationale. Cela fait environ −0,5 de gain par mois, souvent effacé par
    l'arrondi à l'entier. Le joueur ne verra presque jamais l'effet de ses choix sur son revenu de capital. La
    seule boucle visible est l'usure du mandat ;
  - **le revenu après l'état de grâce est trop bas.** Avec `p_bas` = 0,20 et `p_haut` = 0,60, on obtient
    environ +1 par mois à `p_∞` = 0,35 et 0 vers 0,25. C'est environ 12 points par an, sous la cible de 15 à
    40, avec un risque de capital qui gèle (revue B2, §9.1 et orientation 1).

Demandes :

1. **Caler la conversion sur la popularité simulée** (revue B2, orientation 1) : environ +2 par mois à `p_∞`
   centrale.
2. **Afficher la décomposition de la popularité en deux parts**, sans formule : « usure du mandat » (la
   composante structurelle) et « vos mesures » (le solde perçu, avec les segments qui pèsent le plus). C'est ce
   qui rend la boucle lisible.
3. **Option à étudier par `architecte` et `game-designer-systemes`** : un report des fractions de gain d'un mois
   sur l'autre. On garderait un seul arrondi par versement, sur le cumul. Les effets de β cesseraient alors
   d'être effacés par l'arrondi. Ce n'est pas bloquant.
4. **Abus A1 à suivre** (`testeur-de-jeu`) : au J1-B, une mesure financée par la dette crée du gain perçu sans
   aucune perte, donc de la popularité et du capital, dans les deux sens. Tant que l'évaluation du pays (phase C)
   n'existe pas, ce chemin n'a pas de contrepoids dans l'opinion. Les robots doivent le mesurer avant les
   testeurs.

## 3. Une famille sans siège (`souverainistes`) reste-t-elle jouable ?

**Oui. Il faut la garder au choix, sans modifier l'Assemblée.**

- Ce n'est pas un cas à part, c'est l'extrémité d'une échelle. Les familles qui ont peu de sièges (`ecologistes`
  avec 39, `droite` avec 47) doivent déjà rallier au moins deux groupes pour atteindre 289 voix. Les
  `souverainistes` aussi : par exemple `centre_liberal` et `droite_nationale`. La partie est plus difficile, mais
  ce n'est pas une impasse.
- Retirer cette famille serait une exclusion décidée par nous, plus difficile à défendre (P11) qu'une difficulté
  affichée. Modifier l'Assemblée pour elle ferait dépendre le scénario du choix du joueur : la fiche l'écarte à
  juste titre.
- **Conditions** :
  1. L'écran de lancement affiche pour **chaque** famille ses sièges, ses voix manquantes et le **nombre minimal
     de groupes à rallier**. Ce sont des chiffres concrets, sans jugement, et lisibles dès la phase B.
  2. La règle de vote du bloc `divers` (s'abstient-il ? peut-on le rallier ?) est écrite avant que le décompte
     des voix prévu ne s'affiche, en phase C. Sans elle, le nombre de voix manquantes n'a pas de sens.
  3. La variante de sensibilité des robots, au minimum pour `centre_liberal`, `droite` et `souverainistes`, est
     publiée avec R1 et R2.
  4. La phrase « Simplification de jeu » suivante est affichée : « L'Assemblée de départ est celle élue en 2024 ;
     dans la réalité, le Président pourrait la dissoudre. » La dissolution est inscrite à la feuille de route.

## 4. Quels paramètres simplifier ou fusionner sans perte ?

| Proposition | Raison de jeu | Neutralité |
| --- | --- | --- |
| *u* et *h* fixés (`fixe`) au J1, λ et ρ restent tirés | *u* n'a pas de source et *h* n'a aucun effet en phase B. Les tirer ajoute du bruit au coût sans rien apprendre au joueur : il ne peut pas les étudier utilement. Un coût plus stable d'un mois à l'autre se lit mieux | Inchangée : mêmes valeurs dans les deux sens |
| Une seule saturation forte au lieu de deux (*u*, puis `R_sat`) | Voir le §1 : le coût doit suivre l'ampleur | Inchangée |
| Appel à mobiliser déterministe sur le seuil caché (POL-004, ci-dessous) | Une seule source d'incertitude, le monde caché, qu'on peut apprendre. Le tirage mensuel en ajoute une seconde, qu'on ne peut pas apprendre | Inchangée : même seuil pour toutes les bases |
| Ne **pas** fusionner ρ (rétention du rejet) et ρ_g (état de grâce), même si leurs valeurs centrales sont égales | Ce sont deux phénomènes différents, et le joueur les lit dans deux parts distinctes de la popularité | — |
| `Y_min`, `p_min`, `p_max`, `n` : à garder, invisibles | Ce sont des garde-fous techniques ; le joueur ne les voit jamais | — |

## 5. POL-004 : la mobilisation

Une crise K3 est l'un des meilleurs moments dramatiques du J1. Elle doit être **méritée**, c'est-à-dire
annoncée par les conseillers avant la décision.

- **Avec un tirage chaque mois, la mobilisation dépend de la chance.** Avec `P_b = J_b/σ − 1`, une base à
  1,2 σ a 20 % de chances d'appeler chaque mois, soit environ 74 % en 6 mois. Le même monde rejoué peut donner
  une crise ou n'en donner aucune, et la révélation ne peut pas l'expliquer. Or rejouer un monde est le moteur
  principal de l'envie de rejouer (`design.md` §12.2).
- **Proposition** (à trancher par `politologue` avec `neutralite`) : l'appel est **déterministe** dès que `J_b`
  dépasse σ\*, la valeur du monde caché. Ce que les conseillers prévoient est la part de leurs membres pour qui
  `J_b` dépasse leur σ. L'incertitude reste entière, mais elle vient du monde : on peut l'apprendre, l'étudier
  et la révéler (« le seuil des retraités était plus bas que prévu par vos conseillers »).
- **Coût visible (P5)** : quand une mesure porte une base au-delà du seuil médian des conseillers, le bandeau le
  dit avant le dépôt : « Ce texte porte le rejet des ⟨base⟩ près du seuil de mobilisation (⟨k⟩ conseillers sur
  30 prévoient un appel). » Il ne suffit pas que l'information soit dans « Pourquoi ce chiffre ? ».
- **Retarder K3** jusqu'à ce que toutes les bases aient une assiette : d'accord avec la recommandation de
  `politologue` (question ouverte 1). Une crise qui ne peut frapper qu'un côté ne doit pas entrer dans une partie
  de test.

## 6. Verdicts

| Fiche | Verdict | Corrections ou conditions |
| --- | --- | --- |
| POL-001 | **À CORRIGER** | 1. Critère « doubler la mesure augmente le coût d'au moins la moitié », et une seule saturation forte s'il échoue. 2. *u* et *h* fixés au J1. 3. Les trois règles du §1 (texte en bloc, pas de gain à différer, coût qui change) ajoutées à la section « Limites » comme règles à afficher. L'affichage proposé au §1 est transmis à `ux-designer` |
| POL-002 | **OK sous conditions** | Conversion popularité → gain calée sur la popularité simulée, environ +2 par mois à `p_∞` centrale (avec `game-designer-equilibrage`). Décomposition affichée en « usure du mandat » et « vos mesures ». Abus A1 mesuré par les robots avant les testeurs. Gain sur la valeur publiée : accepté |
| POL-003 | **OK sous conditions** | `souverainistes` gardée au choix. À l'écran de lancement : sièges, voix manquantes et groupes à rallier pour chaque famille. Règle de vote du bloc `divers` avant la phase C. Variante de sensibilité publiée. Phrase « Simplification de jeu » sur la dissolution |
| POL-004 | **À CORRIGER** | Appel déterministe sur le seuil caché, au lieu d'un tirage mensuel (proposition à trancher avec `neutralite`). Risque de mobilisation affiché dans le bandeau avant le dépôt. K3 retardée jusqu'à ce que toutes les bases aient une assiette |
