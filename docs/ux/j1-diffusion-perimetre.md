# Périmètre « diffusion » de la démo (A1 à A8)

- Auteur : `ux-designer` (version du prompt 1), tâche J1-DIF1 ; mise à jour J1-DIF1b
- Date : 2026-12-14
- Statut : **décisions du directeur de jeu reportées** (`docs/spec/design-annexes/j1-perimetre-demo.md` §12, tâche
  J1-DJ4 : plan validé pour A1 et A2 ; défis et classements d'A5 validés sur le principe, leur sortie au J1b attend
  les taux de réussite par famille), avec les réserves EV9 et EV10 de `docs/neutralite/revue-evenements-demo-j1.md`.
  En cas d'écart, le §12 du cadrage fait foi. Rien ici ne repousse le gel du 15 février.
- Décisions de l'humain : ADR 0006, points 27 à 31. Objectif : **chaque partie produit de la diffusion.**
- Documents liés : `j1-carte-de-fin.md` (A1, A2), `j1-mobile.md` (A3), `docs/spec/design-annexes/j1-perimetre-demo.md`
  §7 (écran de fin, A8).
- Cadre technique : **ADR 0010** (architecte, accepté le 2026-12-14 : mobile, carte, lien de défi, défi
  hebdomadaire). Ce document s'y aligne ; en cas d'écart, l'ADR fait foi.

Coûts : S = jusqu'à 3 jours-agent, M = 3 à 8, L = plus de 8. Ce sont des estimations de conception, à revoir par
`architecte` et `dev-interface`. Le gel est dans 9 semaines ; `dev-interface` porte déjà la phase B, le bilan et
l'écran de fin : c'est lui le goulet.

---

## 1. Règles communes à tous les leviers de diffusion

1. **Mêmes règles pour tous les camps.** Aucun succès, défi, accroche, moment spectaculaire ni texte ne dépend de
   la famille, de la voie ou du sens d'une mesure. Toute condition orientée (un indicateur qui monte) a son miroir
   de même registre ; `neutralite` relit les paires ensemble.
2. **Mesure de symétrie par les robots** : pour chaque succès et chaque défi, `testeur-de-jeu` mesure la fréquence
   d'obtention par famille et par voie. Un écart de fréquence entre familles au-delà d'un seuil fixé par
   `game-designer-equilibrage` fait revoir la condition, jamais compenser par un bonus.
3. **Aucune personne réelle**, aucun parti réel, aucune date réelle sur un contenu partageable.
4. **Rien n'est envoyé sur le réseau**, sauf la télémétrie facultative de l'ADR 0007, sans champ de contenu. Les
   classements sont locaux ; la graine d'un défi se calcule sur l'appareil (ADR 0010, point 4), rien n'est
   téléchargé.
5. **Jamais un chiffre de prévision sans sa bande**, y compris dans un moment spectaculaire ou une « une » de
   journal.
6. **Le moteur décide, l'interface montre.** Aucun levier de diffusion ne change une règle, un coût ou un résultat.
7. **Accessibilité** : tout mouvement respecte `prefers-reduced-motion` et le réglage « moins d'animations »,
   aucun clignotement (plus de 3 éclairs par seconde interdit), tout moment se passe d'un toucher ou d'une touche.

## 2. Classement par priorité de l'humain

| Prio | Levier | Valeur pour la diffusion | Coût | Avant le gel | Version avant le gel | Reporté |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | **Carte de fin partageable** (carré, vertical) | Très haute : c'est l'objet qui circule | M | **oui** | Complète : 2 formats, accroche, 3 événements, 4 indicateurs publiés et leur variation en un an, code, télécharger, copier, partager, texte alternatif | — |
| A2 | **Lien de défi (même monde)** et carte comparée | Haute : chaque partie partagée amène un joueur sur le même monde | M | **oui** | Code et bilan annoncé (4 chiffres de `BILAN_V1`) dans le fragment de l'adresse (ADR 0010, point 3), bilan montré à la fin seulement, carte comparée sans verdict (colonne « Écart ») | Bilan vérifié par rejeu du journal : J2 au plus tôt (ADR 0010, point 3.4) |
| A3 | **Mobile** | Bloquant pour la sortie publique | M0 : S · M1 : L | **M0 oui**, M1 non | M0 : accueil mobile, « m'envoyer le lien », cartes d'exemple, défi reçu ; règles de socle dans B4 | M1 jouable : J1b, avant la sortie de mai, sur chaque plateforme au verdict « tient » de J1-DIF-PERF (1er février) |
| A4 | **Moments spectaculaires** (3 s au plus) | Moyenne à haute : matière des vidéos | « une » : S · hémicycle : S-M · carte : S-M | **partiel** | « Une » de journal fictif et hémicycle animé au vote | Carte qui s'allume : J1b (`dev-carte`, après la carte « ce qui a bougé ») |
| A5 | **Défis** (3 prédéfinis, un hebdomadaire, classement local) | Moyenne : fait revenir | M | **non** pour les objectifs ; la mécanique des graines est dans J1-DIF-2 | — (le lien A2 couvre le défi entre amis) | J1b : 3 défis prédéfinis et défi de la semaine, avec leurs critères et classements locaux (§4) ; aucun ne sort sans les taux de réussite par famille et par voie, relus par `neutralite` |
| A6 | **Succès drôles et symétriques** | Moyenne : captures et discussions | M | **non** | — | J1b (liste et détection locale) ; succès Steam au J4 |
| A7 | **Mode présentation** (streamers, enseignants) | Moyenne : audiences de diffusion en direct et de classe | S-M | **non** | — (le zoom et « moins d'animations » existent déjà) | J1b, avant le Next Fest de juin |
| A8 | **Appel à l'action Steam** en fin de démo | Haute pour la liste de souhaits | S | **oui** | Bloc de l'écran de fin (`j1-perimetre-demo.md` §7.2, point 5), masqué tant que l'adresse de la page n'est pas configurée | — |

**Charge avant le gel** (estimation) : A1 environ 8 jours-agent (dont 3 hors `dev-interface`), A2 3, A3 M0 3 à 5,
A4 partiel 4 à 5, A8 1 : de 19 à 22 jours-agent, dont environ 15 pour `dev-interface`. C'est la limite de ce que
le calendrier permet sans toucher au chemin critique (J1-C1, barème). Si le manager doit couper, l'ordre de coupe
est l'inverse des priorités : A4 d'abord (passe au J1b), puis la carte comparée d'A2 (le lien reste, la
comparaison attend).

## 3. A4 : moments spectaculaires

Trois moments, 3 secondes au plus chacun, toujours **passables** (un toucher, Échap ou Entrée), jamais au milieu
d'une saisie. Détail (états, chronologie, mobile, données, accroches pour `dev-ux`) : **`j1-moments.md`** (J1-UX3) et
maquettes 31 à 33 ; en cas d'écart, `j1-moments.md` fait foi.

| Moment | Déclencheur (fait du moteur) | Ce qu'on voit | Avant le gel |
| --- | --- | --- | --- |
| **« Une » de journal fictif** | Les faits de priorité ≥ 70 de `j1-carte-de-fin.md` §5.1 (censure, 49.3, démission, mobilisation, mise en cause, crise, loi spéciale), au plus une fois par mois | Une page de journal plein écran : nom du journal fictif, titre tiré des fragments, date du jeu, petite ligne « fiction · ⟨nom du jeu⟩ ». Le titre suit la règle d'accroche (aucun jugement, miroir pour toute formulation orientée) | **oui** (S : gabarit HTML et fragments ; la « une » est aussi une bonne capture) |
| **Hémicycle animé** | Vote d'un texte, vote d'une motion de censure | Les sièges se remplissent groupe par groupe (pour, contre, abstention), puis le décompte. Le **résultat** est calculé avant l'animation ; l'animation ne crée aucun suspense faux (elle ne montre pas un décompte qui hésite) | **oui** si l'écran Parlement est prêt fin janvier (S-M) |
| **Carte qui s'allume** | Publication d'un trimestre, ou fin de la mobilisation | Les régions prennent la classe de leur variation, du nord au sud, en 1,8 s | non : J1b (`dev-carte`) |

Règles : avec `prefers-reduced-motion` ou « moins d'animations », l'état final s'affiche directement. Aucun son
au J1. Le journal fictif a un nom inventé, relu par `neutralite` (aucune ressemblance avec un titre réel). Les
titres de la « une » sont des fragments de `narrative-designer`, écrits par paires pour toute formulation
orientée. Ils suivent les libellés de la carte (`j1-carte-de-fin.md` §5.1) : « Ministre mise en cause », jamais
« scandale » ; « Mobilisation contre la mesure », et « Grève » seulement pour la forme K3 avec une base de
salariés ou de la fonction publique. Aucun chiffre prévu dans une « une » ; un chiffre publié porte sa date.

## 4. A5 : défis (J1b)

La mécanique des graines est fixée par l'ADR 0010, point 4. Les critères, la réussite et le classement sont
décidés par le directeur de jeu (`j1-perimetre-demo.md` §12.3), sur la réserve EV10 de `neutralite`. Ce
paragraphe les reporte ; le cadrage fait foi.

### 4.1 Règle des classements

Un ordre entre deux bilans macroéconomiques n'est pas neutre : ranger « moins de dette » avant « moins de
chômage », ou l'inverse, revient à choisir des poids, et chaque doctrine choisit les siens. Un classement n'existe
donc que selon :
- **(a) le critère choisi par le joueur** : l'objectif de lancement qu'il a déclaré, affiché en tête du classement
  (« Classé selon votre objectif : ⟨objectif⟩ ») ;
- **(b) un fait de procédure**, dont le **taux de réussite par famille** (mesuré par les robots, sur l'ensemble
  des voies, robot du statu quo compris) est affiché sur la carte du défi, comme l'écart de difficulté au
  lancement.

**Jamais** sur un indicateur macroéconomique seul, **jamais** sur le capital politique : toute réforme coûte du
capital, un joueur inactif finit au plafond, et ce critère classerait le statu quo en tête par construction.

Le classement est **local** : il ne range que les essais du joueur sur ce navigateur (magasin `defis`, ADR 0010,
point 4.1), sans serveur. Un essai n'est rangé qu'avec les essais du **même critère** : changer d'objectif ouvre un
autre classement, il n'en fausse pas un. Aucun classement en ligne, ni dans la démo ni après, sans un critère
choisi par le joueur. Aucun rang ne figure sur la carte de fin (`j1-carte-de-fin.md` §10.5).

### 4.2 Défauts des défis

Chaque défi a une graine **dérivée de son identifiant** (aucun monde choisi à la main, ADR 0010, point 4.3) ; le
défi de la semaine, une graine dérivée de la semaine ISO en UTC, lue par `Hote.horloge`, jamais par le moteur
(ADR 0010, point 4.2) : même monde pour tous les joueurs de la semaine, sans serveur.

| Défi | Critère par défaut | Réussite | Départage entre essais réussis |
| --- | --- | --- | --- |
| **Défi de la semaine** | (a) votre objectif de lancement | Objectif atteint, mesuré par le moteur sur une valeur publiée | Le mois d'atteinte, le plus tôt d'abord ; puis l'essai le plus récent |
| **Défi 1 « Par la voie du vote »** | (b) le budget 2028 est adopté par un vote, sans 49.3 | Budget adopté au vote | L'écart de voix, le plus large d'abord |
| **Défi 2 « Douze mois debout »** | (b) le mois 12 est atteint sans motion de censure adoptée, avec au moins ⟨n⟩ textes de loi adoptés qui changent un levier, dans un sens ou dans l'autre | Les trois conditions | Le moins de recours au 49.3, puis l'essai le plus récent |
| **Défi 3 « Votre cap »** | (a) votre objectif de lancement, sur une graine fixe | Objectif atteint | Le mois d'atteinte, le plus tôt d'abord |

- **Défi de la semaine** : le monde est commun à tous, le critère est le vôtre. Le joueur peut prendre à la place
  le critère de l'un des trois défis prédéfinis, chacun dans son propre classement. La carte de fin d'un essai
  hebdomadaire porte « Défi de la semaine » dans son en-tête, sans numéro de semaine (`j1-carte-de-fin.md` §8) :
  les cartes publiées la même semaine se comparent d'elles-mêmes, et la discussion « qui a fait mieux » a lieu
  entre joueurs, chacun avec ses valeurs.
- **Défi 1** : procédure pure. Son taux de réussite dépend des sièges de la famille : il est affiché par famille.
- **Défi 2** : la condition d'action exclut la réussite par l'inaction, sans dire quoi réformer ni dans quel sens.
  ⟨n⟩ est fixé par `game-designer-equilibrage` après mesure par les robots, statu quo compris : le robot du statu
  quo doit échouer. L'ancien exemple « finir l'année avec au moins ⟨n⟩ de capital politique » est **retiré**
  (réserve EV10, point 2c). Un défi sur le capital ne serait admis que combiné à une action, et après mesure par
  les robots.
- **Défi 3** : le défi qui laisse le joueur choisir ses valeurs, sur un monde que tous connaissent.

### 4.3 Conditions communes

- Les trois défis prédéfinis et le défi de la semaine restent au **J1b** : aucun ne sort sans les taux de réussite
  par famille et par voie, relus par `neutralite`.
- Un défi de procédure dont le taux de réussite d'une famille sort des bornes fixées par
  `game-designer-equilibrage` est revu dans sa condition, jamais compensé par un bonus (règle 2 du §1).
- Un défi orienté (« baisser la dette de… ») n'est pas proposé ; il ne serait admis qu'avec son miroir proposé au
  même endroit, et après la même mesure.
- L'évaluation lit `VueJoueur` et le journal seulement (ADR 0010, point 4.3). Le classement selon l'objectif
  demande que l'état des objectifs de lancement (atteint, mois d'atteinte) soit lisible dans `VueJoueur` : besoin
  envers `architecte` (§9).
- Le magasin `defis` garde, par code (et semaine) **et par critère**, les essais avec le résultat du critère,
  l'objectif déclaré, l'issue et le bilan affiché ; pas un « meilleur bilan » rangé par indicateur (ADR 0010,
  points 4.1 et 4.3, à amender par `architecte`).

### 4.4 Écrans (à maquetter au J1b)

- **Carte du défi**, avant le lancement : nom du défi, critère, taux de réussite par famille (pour un critère de
  procédure, mesuré par les robots, avec la date de la campagne), écart de difficulté. Aucun taux n'est montré sans
  sa campagne de mesure.
- **Classement local**, à l'écran de fin d'un essai : en tête « Classé selon votre objectif : ⟨objectif⟩ » ou
  « Classé selon : ⟨fait de procédure⟩ » ; la liste des essais du même critère, avec le départage du tableau
  ci-dessus. Aucune valeur macroéconomique n'y sert d'ordre.

Pourquoi pas avant le gel : chaque condition demande une règle évaluée par l'hôte, un équilibrage et une mesure
par les robots, que la campagne de robots du J1b fournit.

## 5. A6 : succès drôles et symétriques (J1b)

Règles d'écriture (pour `game-designer-systemes`, `narrative-designer`, `neutralite`) :
- Un succès porte sur un **fait de procédure, de calendrier, de surprise ou d'ampleur** : jamais sur le sens d'une
  mesure ni sur le sens d'un indicateur. Une ampleur se mesure **en valeur absolue** (« une variation du chômage de
  plus de ⟨n⟩ point en un an, dans un sens ou dans l'autre »). Les conditions se lisent dans `VueJoueur` et le journal,
  comme celles des défis (ADR 0010, point 4.3).
- L'humour vise la situation, la procédure ou le hasard, avec le même degré pour tous (ADR 0006, point 15).
- Aucun succès pour une défaite volontaire ou pour un abus trouvé par les robots.
- Liste vérifiée par `neutralite` ; fréquence par famille mesurée par les robots (règle 2 du §1).

Exemples de forme (intitulés provisoires, à réécrire) :

| Intitulé provisoire | Condition | Pourquoi il est symétrique |
| --- | --- | --- |
| « Courbes plates » | Aucun des 4 indicateurs de la carte ne varie de plus de son seuil en un an | Pas de sens |
| « Dans les clous » | Aucune publication hors de la bande prévue de l'année | Dépend du monde, pas du camp |
| « Le monde avait d'autres plans » | Trois publications hors de la bande prévue | Idem |
| « Session extraordinaire, vraiment » | Texte de juillet adopté dans le mois | Procédure |
| « Une voix d'avance » | Texte adopté à une voix près, dans un sens ou dans l'autre | Procédure |
| « Ministre de passage » | Deux ministres différents au même portefeuille dans l'année | Gouvernement |
| « Pas de budget, pas de problème » | Année finie sous loi spéciale | Procédure |
| « Grand écart » | Une variation d'au moins ⟨n⟩ seuils sur un indicateur, dans un sens ou dans l'autre | Valeur absolue |

## 6. A7 : mode présentation (J1b)

Pour les diffusions en direct et la classe ; le vote se fait hors du jeu (sondage de la plateforme, main levée).

- Réglage « Mode présentation » : texte à 150 %, barre réduite aux valeurs, carnet masqué, **pause automatique
  avant chaque décision** avec un écran « Décision : ⟨titre⟩ » qui liste les options en gros, chacune avec son
  bandeau de coût, et un bouton « Révéler les options » pour laisser le public discuter avant.
- Rythme lent : « Mois suivant » seulement (pas « Jusqu'au prochain événement »), moments spectaculaires toujours
  joués, sauf « moins d'animations ».
- Aucun compte à rebours (règle T2 de `j1-accessibilite.md`) ; le présentateur garde la main.
- Aucune intégration au chat dans la démo web ; le vote du chat Twitch vient après la démo, version de bureau
  (ADR 0006, point 29).

## 7. A8 : appel à l'action Steam

Déjà spécifié par `j1-perimetre-demo.md` §7.2 (point 5) et §7.3 : bloc discret en bas de l'écran de fin, après la
carte de fin, « Voir la page Steam », note « Lien externe. Il ne transmet rien de votre partie. » Ajouts de ce
document :
- le bloc est **masqué** tant que l'adresse de la page Steam n'est pas configurée au build (pas de lien mort) ;
- il apparaît aussi en bas de l'accueil mobile (`j1-mobile.md` §6.2), au même niveau de discrétion ;
- la carte de fin **ne porte pas** d'appel Steam : elle porte le nom du jeu et l'adresse de la démo ;
- **deux liens distincts** (ADR 0010, point 7) : la note « Lien externe. Il ne transmet rien de votre partie. »
  vise le lien Steam et reste vraie. Le lien de défi (A2) est un autre objet : il porte le code de partie et, si le
  joueur le veut, son bilan, dans le fragment de l'adresse, seulement quand le joueur le copie ou le partage
  (`j1-carte-de-fin.md` §7.3 et §10.2).

## 8. Ce que je demande au directeur de jeu

Réponses du directeur de jeu (`j1-perimetre-demo.md` §12, J1-DJ4) reportées ; ce qui reste ouvert est marqué.

1. Classement et colonne « Avant le gel » du §2, ordre de coupe : A1 et A2 validés (plan validé, sous la condition
   de `pib.croissance_annuelle` avant J1-DIF-2) ; A5 validé sur le principe, au J1b. **Ouvert** pour le reste du
   tableau.
2. Ordre de l'écran de fin (`j1-carte-de-fin.md` §7.2) : **ouvert** pour la place de la carte de fin ; « Rejouer »
   et « Autre monde » en tête sont validés (`j1-perimetre-demo.md` §10.1, décision 7).
3. Niveau mobile : **ouvert** ; la question Q4 de `j1-mobile.md` relève de l'humain (avis du directeur de jeu au
   §12.5 du cadrage).
4. Défis : **répondu**. Critère du joueur (son objectif) ou fait de procédure avec taux par famille ; jamais un
   indicateur seul ni le capital ; pas de défi orienté (§4).
5. `BILAN_V1` : **répondu**, 4 identifiants (`j1-carte-de-fin.md` §4). Règle des événements marquants : libellés
   fixés (§12.4 du cadrage) ; **ouvert** pour la table des priorités (`j1-carte-de-fin.md` §5.1).

## 9. Besoins envers d'autres agents

| Agent | Besoin |
| --- | --- |
| `directeur-jeu` | Validation (§8) |
| `manager` | Tâches : A1 et A2 (`dev-interface`, `narrative-designer`, `neutralite`) ; M0 (`dev-interface`) ; A4 « une » et hémicycle ; A8 ; commande des fragments avant le 10 janvier |
| `narrative-designer` | Fragments de la carte (environ 80, `j1-carte-de-fin.md` §6.5), titres de « une » (par paires, mêmes libellés que la carte), nom du journal fictif, promesse de l'accueil mobile ; aucun « fais mieux que moi » dans les textes du jeu |
| `neutralite` | Relecture de toutes les paires ; nom du journal fictif ; règle des préréglages mobiles ; liste des succès et des défis au J1b, avec les taux de réussite par famille et par voie |
| `testeur-de-jeu` | Au J1b : fréquence des succès et des défis par famille et par voie, robot du statu quo compris (il doit échouer au défi 2) ; deux parties de sens opposés pour les cartes d'exemple de l'accueil mobile (avant le gel) |
| `architecte` | Faits publics datés dans `VueJoueur` (pour les événements de la carte et la « une ») ; état des objectifs de lancement lisible dans `VueJoueur` (atteint, mois d'atteinte) pour le classement selon l'objectif ; clé du magasin `defis` avec le critère (§4.3) ; schéma des fragments de la carte ; application d'un verdict mobile par plateforme sans lire l'agent utilisateur ; ajouts au schéma de télémétrie |
| `marketing` (quand il existera) | Zones sûres des formats, texte prêt à coller, annonce du défi de la semaine (J1b), en respectant la neutralité et l'anonymat (ADR 0006, points 30 et 31) |
