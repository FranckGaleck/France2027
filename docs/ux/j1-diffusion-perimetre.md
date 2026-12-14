# Périmètre « diffusion » de la démo (A1 à A8)

- Auteur : `ux-designer` (version du prompt 1), tâche J1-DIF1
- Date : 2026-12-14
- Statut : **proposition à faire valider par `directeur-jeu`**, puis arbitrée par le manager. Rien ici ne repousse
  le gel du 15 février.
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
| A2 | **Lien « fais mieux que moi »** et carte comparée | Haute : chaque partie partagée amène un joueur sur le même monde | M | **oui** | Code et bilan annoncé dans le fragment de l'adresse (ADR 0010, point 3), bilan montré à la fin seulement, carte comparée sans verdict | Bilan vérifié par rejeu du journal : J2 au plus tôt (ADR 0010, point 3.4) |
| A3 | **Mobile** | Bloquant pour la sortie publique | M0 : S · M1 : L | **M0 oui**, M1 non | M0 : accueil mobile, « m'envoyer le lien », cartes d'exemple, défi reçu ; règles de socle dans B4 | M1 jouable : J1b, avant la sortie de mai, sur chaque plateforme au verdict « tient » de J1-DIF-PERF (1er février) |
| A4 | **Moments spectaculaires** (3 s au plus) | Moyenne à haute : matière des vidéos | « une » : S · hémicycle : S-M · carte : S-M | **partiel** | « Une » de journal fictif et hémicycle animé au vote | Carte qui s'allume : J1b (`dev-carte`, après la carte « ce qui a bougé ») |
| A5 | **Défis** (3 prédéfinis, un hebdomadaire, classement local) | Moyenne : fait revenir | M | **non** pour les objectifs ; la mécanique des graines est dans J1-DIF-2 | — (le lien A2 couvre le défi entre amis) | J1b : 3 défis prédéfinis et défi de la semaine, avec leurs objectifs et classements locaux |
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
d'une saisie.

| Moment | Déclencheur (fait du moteur) | Ce qu'on voit | Avant le gel |
| --- | --- | --- | --- |
| **« Une » de journal fictif** | Les faits de priorité ≥ 70 de `j1-carte-de-fin.md` §5.1 (censure, 49.3, démission, grève, crise, loi spéciale), au plus une fois par mois | Une page de journal plein écran : nom du journal fictif, titre tiré des fragments, date du jeu, petite ligne « fiction · ⟨nom du jeu⟩ ». Le titre suit la règle d'accroche (aucun jugement, miroir pour toute formulation orientée) | **oui** (S : gabarit HTML et fragments ; la « une » est aussi une bonne capture) |
| **Hémicycle animé** | Vote d'un texte, vote d'une motion de censure | Les sièges se remplissent groupe par groupe (pour, contre, abstention), puis le décompte. Le **résultat** est calculé avant l'animation ; l'animation ne crée aucun suspense faux (elle ne montre pas un décompte qui hésite) | **oui** si l'écran Parlement est prêt fin janvier (S-M) |
| **Carte qui s'allume** | Publication d'un trimestre, ou fin de la mobilisation | Les régions prennent leur nouvelle classe d'est en ouest, en 2 s | non : J1b (`dev-carte`) |

Règles : avec `prefers-reduced-motion` ou « moins d'animations », l'état final s'affiche directement. Aucun son
au J1. Le journal fictif a un nom inventé, relu par `neutralite` (aucune ressemblance avec un titre réel). Les
titres de la « une » sont des fragments de `narrative-designer`, écrits par paires pour toute formulation
orientée. Aucun chiffre prévu dans une « une » ; un chiffre publié porte sa date.

## 4. A5 : défis (J1b)

La mécanique des graines est fixée par l'ADR 0010, point 4 ; ce qui reste à concevoir, ce sont les objectifs et
le classement.

- **Trois défis prédéfinis**, chacun = un scénario, une graine **dérivée de son identifiant** (aucun monde choisi à
  la main, ADR 0010, point 4.3) et une **condition de réussite** évaluée par l'hôte sur `VueJoueur` et le journal.
  Les conditions portent sur la **procédure** ou les **ressources**, pas sur le sens d'un indicateur. Exemples de
  forme, à définir par `game-designer-systemes` :
  - « Faire adopter le budget 2028 par un vote, sans 49.3 » ;
  - « Finir l'année avec au moins ⟨n⟩ de capital politique » ;
  - « Atteindre l'objectif de votre choix sur ce monde » (le joueur choisit son objectif au lancement ; le jeu ne
    choisit pas ses valeurs à sa place).

  Un défi orienté (« baisser la dette de… ») n'est admis qu'avec son miroir proposé au même endroit, et après
  mesure par les robots de la fréquence de réussite par famille (règle 2 du §1).
- **Défi de la semaine** : graine dérivée de la semaine ISO en UTC, lue par `Hote.horloge`, jamais par le moteur
  (ADR 0010, point 4.2). Même monde pour tous les joueurs de la semaine, sans serveur. Objectif : le même que l'un
  des défis prédéfinis, en rotation fixe (proposition), ou « l'objectif de votre choix ».
- **Classement local** : les tentatives du joueur sur ce défi, sur ce navigateur (magasin `defis`, ADR 0010,
  point 4.1), triées par le **critère du défi** (une procédure tenue, un capital restant), jamais par un indicateur
  macroéconomique qui supposerait un « mieux » (ADR 0010, point 3.6). Aucun classement en ligne dans la démo.
- Pourquoi pas avant le gel : chaque condition demande une règle évaluée par l'hôte, un équilibrage et une mesure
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
- la carte de fin **ne porte pas** d'appel Steam : elle porte le nom du jeu et l'adresse de la démo.

## 8. Ce que je demande au directeur de jeu

1. Valider le classement et la colonne « Avant le gel » du §2, et l'ordre de coupe.
2. Valider l'ordre de l'écran de fin (`j1-carte-de-fin.md` §7.2) : la carte de fin passe juste après « Rejouer ».
3. Valider le niveau mobile : M0 au gel, M1 au J1b sur chaque plateforme au verdict « tient » (J1-DIF-PERF, 1er février).
4. Dire si les trois défis prédéfinis doivent porter sur la procédure et les ressources (recommandation), ou si un
   défi orienté avec son miroir est souhaité.
5. Fixer `BILAN_V1` et la règle des événements marquants, que l'ADR 0010 lui confie (`j1-carte-de-fin.md` §4 et §5).

## 9. Besoins envers d'autres agents

| Agent | Besoin |
| --- | --- |
| `directeur-jeu` | Validation (§8) |
| `manager` | Tâches : A1 et A2 (`dev-interface`, `narrative-designer`, `neutralite`) ; M0 (`dev-interface`) ; A4 « une » et hémicycle ; A8 ; commande des fragments avant le 10 janvier |
| `narrative-designer` | Fragments de la carte (environ 70), titres de « une » (par paires), nom du journal fictif, promesse de l'accueil mobile |
| `neutralite` | Relecture de toutes les paires ; nom du journal fictif ; règle des préréglages mobiles ; liste des succès et des défis au J1b |
| `testeur-de-jeu` | Au J1b : fréquence des succès et des défis par famille et par voie ; deux parties de sens opposés pour les cartes d'exemple de l'accueil mobile (avant le gel) |
| `architecte` | Faits publics datés dans `VueJoueur` (pour les événements de la carte et la « une ») ; schéma des fragments de la carte ; application d'un verdict mobile par plateforme sans lire l'agent utilisateur ; ajouts au schéma de télémétrie |
| `marketing` (quand il existera) | Zones sûres des formats, texte prêt à coller, annonce du défi de la semaine (J1b), en respectant la neutralité et l'anonymat (ADR 0006, points 30 et 31) |
