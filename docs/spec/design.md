# Document de design : ce qu'on joue au J1 « Budget 2028 » (sur papier)

- Auteur : `directeur-jeu` (version du prompt 1)
- Date : 2026-12-13, jalon J0
- Statut : révision 2, après les revues de `neutralite` (réserve bloquante) et d'`econometre` (à corriger)
- Sources internes : `10-vision-et-jouabilite.md`, `20-modele-economique.md` (leviers, composition de la
  dépense), `30-politique-institutions-partis.md`, `50-moteur.md` (pas de temps), `51-carte-et-interface.md`,
  `80-jalons.md`, `docs/adr/0002-consignes-j0.md`, `docs/equipe.md`

**Règle de lecture : où vont les valeurs.**

- Une valeur qui entre dans une équation économique ou d'opinion va au **registre** (`params/registre/`),
  de nature « monde », avec le statut `source` ou `hypothese_de_jeu`, comme tout paramètre du moteur
  (exemples : coefficient d'aversion à la perte, horizon du rejet, fonction de qualité des services, seuils
  de mobilisation, loi des chocs d'énergie).
- `params/jeu/` ne contient que des **valeurs de ressources, de délais et de règles de jeu** (exemples : coût
  en capital politique d'un rang de nœud, plafond de capacité, places à l'ordre du jour, conversion du rejet
  prévu en capital politique, règle de défaite). Toutes les valeurs de ce type citées ici sont des ordres de
  grandeur `hypothese_de_jeu`, à inscrire par `game-designer-systemes` et à ajuster par
  `game-designer-equilibrage`.
- Les règles de droit (revalorisation du SMIC, plancher du Pilier 2, taux minimum de la directive TVA,
  plafonds de la LOLF, règles du Haut Conseil de stabilité financière) sont des **paramètres légaux** ou des
  **bornes de leviers** (`rules/institutions/`, `rules/ue/`), jamais du texte d'interface.
- Les seuils de plaisir de la section 13 vont dans `playtest/criteres.yaml`.
- Ce document ne contient aucune valeur économique. Une enveloppe en euros est notée « à sourcer ».

**Règle de conception.** Un nœud, un décret ou une crise ne produit aucun effet économique ou d'opinion par
lui-même. Il ouvre un instrument ; l'instrument modifie un levier ou un paramètre légal du moteur ; le moteur
calcule le reste, avec les mêmes équations pour une hausse et pour une baisse. Les ressources de jeu
(capital politique, capacité administrative, temps parlementaire) sont tenues **dans l'état du moteur**
(sauvegardées, rejouées, comprises dans l'empreinte), jamais dans l'interface.

**État des fiches.** Chaque effet cite la famille de fiche qui le porte (`FIS-`, `FIN-`, `MAC-`, `OUV-`,
`TRA-`, `RET-`, `SOC-`, `LOG-`, `POL-`, `UE-`, `JEU-`) et son état :

| État | Sens |
| --- | --- |
| `existante` | La fiche existe dans `docs/mecanismes/` (au J0 : FIS-001 seulement) |
| `prévue` | Le mécanisme est décrit dans `20-modele-economique.md` ou `30-politique-institutions-partis.md` ; la fiche reste à écrire au J1 |
| `nouvelle` | Le mécanisme n'a pas de support dans la spec (ou seulement une extension) ; fiche nouvelle à écrire et valider avant toute implémentation |

Le J0 n'écrit aucune fiche : ce document marque les dépendances, la section 16 les répartit.

---

## 1. Intention

### a) L'intention du joueur en une phrase

> Avec un crédit politique qui ne suffit jamais à tout faire, je choisis ce que je change d'abord et qui en
> paiera le prix, je vois ce prix avant de signer, puis je découvre sur la carte et dans les chiffres ce que
> le pays en a fait, parfois autrement que mes conseillers ne l'avaient prévu.

### Ce que le joueur doit ressentir

| Pilier | Ce qu'il ressent | Ce qui le produit |
| --- | --- | --- |
| Rareté | « Je ne peux faire que la moitié de ce que je voudrais. » | Trois ressources plafonnées ; un an de jeu rapporte environ la moitié du capital politique que demanderait tout ce qui est proposé |
| Prix visible | « Je savais ce que ça coûterait. » | Bandeau de coût affiché avant toute validation (section 6.4) |
| Conséquence lisible | « Je comprends pourquoi ce chiffre a bougé. » | Cascade par canal, « Pourquoi ce chiffre ? » en trois clics au plus |
| Surprise juste | « Mes conseillers se sont trompés, mais je comprends en quoi. » | Monde caché ; écart entre la médiane prévue et la réalité, expliqué par canal |
| Apprentissage | « La prochaine fois, je m'y prendrai autrement. » | Études d'évaluation, bilan comparé à la France tendancielle, graine affichée pour rejouer |

### Ce que le joueur ne fait jamais au J1

- Répartir le budget ligne à ligne : le budget part d'une **reconduction tendancielle** calculée par le
  moteur ; le joueur ne touche que les leviers qu'il veut changer.
- Lire une équation sans l'avoir demandée.
- Gérer chaque région à la main : la carte se lit, elle ne se pilote pas.
- Se voir fermer un arbre par son choix de départ (section 6.1, famille du joueur ; section 15, décision 3).

---

## 2. La boucle d'un mois

Un mois se joue toujours dans le même ordre, ce qui rend les mois rapides à lire :

1. **Ce qui a changé** : le tableau de bord met en avant au plus trois indicateurs qui ont bougé au-delà de
   leur bande, et le journal en texte donne trois titres (fragments de `content/textes/`).
2. **Ce qui m'attend** : l'agenda montre le mois en cours et les deux suivants (étapes parlementaires,
   fins de mise en œuvre, publications trimestrielles, comptes à rebours de crise).
3. **Décider ou non** : une carte de décret, une étape de texte, un nœud à débloquer, ou rien.
4. **Avancer** : « mois suivant », ou « jusqu'au prochain événement » avec pause automatique.

Pauses automatiques (réglables) : publication trimestrielle, carte de décret, étape parlementaire, crise ou
compte à rebours, fin de mise en œuvre d'une réforme, nœud prêt.

### Trois sortes de mois

Le moteur calcule l'économie au trimestre et l'opinion au mois (`50-moteur.md`). Les mois ne se ressemblent
donc pas, et le jeu l'assume au lieu de le cacher :

| Sorte de mois | Ce qui s'y passe | Durée visée | Par an (J1) |
| --- | --- | --- | --- |
| **Mois creux** | Opinion mise à jour ; indicateurs économiques affichés comme « estimation provisoire des conseillers » (voir ci-dessous) ; parfois un décret | 1 à 3 min | 5 |
| **Mois de résultats** (janvier, avril, juillet) | Le trimestre écoulé est publié : la réalité du monde caché remplace l'estimation ; écarts avec la prévision expliqués | 3 à 5 min | 3 |
| **Temps forts** | Saison budgétaire (septembre à décembre ; octobre est aussi un mois de résultats), texte ordinaire, crise | 5 à 20 min | 4 mois budgétaires, plus 1 texte et 0 à 2 crises qui se posent sur d'autres mois |

**Estimations provisoires.** Entre deux publications, les chiffres économiques mensuels viennent de
l'ensemble des conseillers (médiane des 30 tirages, plus un bruit d'estimation tiré d'un flux dédié du
moteur), **jamais du monde caché** : sinon ils révéleraient la réalité avant sa publication. Mécanisme :
fiche `JEU-001` (canal `jeu`, `nouvelle`), qui porte aussi la mise à jour de l'ensemble par les études
(nœuds C1 et C2).

---

## 3. b) Un mois creux, minute par minute : mars 2028

Situation : le budget 2028 est en vigueur depuis janvier ; un texte ordinaire est en navette ; rien
d'urgent. Les valeurs citées dans ce tableau et dans les suivants (popularité, coûts) sont des **exemples
fictifs** d'affichage.

| Temps | Écran | Ce que fait le joueur | Ce qu'il voit et pourquoi c'est intéressant |
| --- | --- | --- | --- |
| 0:00 à 0:20 | Tableau de bord | Lit les trois indicateurs mis en avant | « Chômage : estimation provisoire des conseillers en légère hausse, dans la bande prévue. » Un seul chiffre sort de sa bande : il est signalé sans clignotement agressif |
| 0:20 à 0:45 | Journal | Lit trois titres | Un titre sur le chiffre qui sort de sa bande, un sur le texte en navette, un d'ambiance ; tous remplis par le moteur |
| 0:45 à 1:10 | Carte | Ouvre le calque « ce qui a bougé ce mois-ci » (par défaut : popularité par région) | Deux régions changent de teinte ; un survol donne la phrase « rejet en hausse chez les locataires du privé : hausse des loyers (sortie du modèle) » |
| 1:10 à 1:50 | Carte de décret (une fois sur deux environ) | Choisit parmi 2 à 4 options, par exemple les aides au logement | Chaque option affiche son bandeau de coût (capital politique, effet budgétaire à 1 an avec bande, segments gagnants et perdants) |
| 1:50 à 2:10 | Agenda | Vérifie le mois suivant | « Avril : résultats du 1er trimestre ; vote du texte en navette » |
| 2:10 | — | « Mois suivant » ou « jusqu'au prochain événement » | Résumé de fin de mois en une ligne, par exemple fictif : « capital politique +2 (popularité 41 %) » |

Un mois creux sans décret dure moins d'une minute : c'est voulu. Le joueur qui n'a rien à faire avance
jusqu'au prochain événement ; aucun mois n'est rempli artificiellement.

---

## 4. b) Un mois de budget, minute par minute : octobre 2027

La saison budgétaire va de septembre à décembre. Au J1, le projet de loi de finances et celui de financement
de la Sécurité sociale forment **un seul texte budgétaire** (simplification à confirmer par `institutions-fr`).
Octobre est le mois le plus dense de l'année : dépôt, prévisions, négociation. C'est aussi un mois de
résultats (3e trimestre).

| Temps | Écran | Ce que fait le joueur | Ce qu'il voit, ce qu'il paie |
| --- | --- | --- | --- |
| 0:00 à 1:30 | Tableau de bord | Lit les résultats du 3e trimestre | Écart réalité contre prévision sur la croissance et le déficit ; un clic ouvre la cascade par canal. Le texte budgétaire part d'une base plus ou moins favorable selon ce trimestre |
| 1:30 à 3:00 | Atelier de loi : base tendancielle | Lit le budget « à règles inchangées » | Solde, dette et prime de risque à 1, 3 et 10 ans, avec bande ; c'est la France tendancielle de l'année |
| 3:00 à 8:00 | Atelier de loi : leviers | Modifie 2 à 5 leviers (sur les 12 et ceux débloqués) | À chaque modification : effet par canal et par horizon, bande d'incertitude, bandeau de coût mis à jour en direct. Les instruments qui relèvent d'un texte ordinaire sont grisés avec la mention « relève d'un texte ordinaire » |
| 8:00 à 10:30 | Gagnants et perdants | Trie les segments par perte à 1 an, ouvre la cascade d'un segment | Le joueur voit qui paie ; il peut revenir à l'atelier pour compenser un segment (ce qui coûte ailleurs) |
| 10:30 à 12:00 | Avis | Lit les trois centres d'études fictifs, un syndicat, une organisation patronale | Mêmes chiffres, trois grilles de lecture ; aucun avis n'est « le bon » |
| 12:00 à 12:30 | Atelier de loi | Dépose le texte | Paiement : capital politique (composante de rejet prévu), place à l'ordre du jour (réservée), capacité administrative si un instrument nouveau est mis en œuvre |
| 12:30 à 17:00 | Parlement | Compte les voix prévues ; examine les demandes des groupes | Chaque demande est une modification de levier, avec son coût en euros et son effet sur les segments, calculés par le moteur ; accepter coûte dans le budget, rallier sans concession coûte du capital politique |
| 17:00 à 18:00 | Parlement | Accepte ou refuse 1 à 3 demandes ; voit le décompte prévu avec sa bande | Si le décompte reste sous la majorité : le jeu affiche dès maintenant la voie du 49.3 en décembre et son risque de censure estimé, sans l'imposer |
| 18:00 à 19:00 | Fin de mois | Lit le résumé | Calendrier : examen en novembre, vote ou 49.3 en décembre, entrée en vigueur au 1er janvier |

Le reste de la saison : **septembre** (cadrage, 4 à 6 min : base tendancielle, deux ou trois priorités
notées, premiers avis), **novembre** (5 à 7 min : nouvelles demandes de groupes, réaction de l'opinion à
l'annonce), **décembre** (6 à 10 min : vote ou 49.3, motion de censure éventuelle, saisine du Conseil
constitutionnel avec ses deux règles du J1, promulgation). La saison complète dure 35 à 45 minutes.

---

## 5. Rythme : réconcilier « un mois en 1 à 3 minutes » et « une partie de 6 à 10 heures »

### Le problème

`10-vision-et-jouabilite.md` fixe à la fois « un mois de jeu en 1 à 3 minutes » et « une partie de 6 à
10 heures ». Un mandat de juin 2027 à la présidentielle suivante compte environ 59 mois : à 1 à 3 minutes
par mois, on obtient 1 à 3 heures, pas 6 à 10. Les deux phrases ne tiennent ensemble que si les mois sont
inégaux, ce qu'ils sont de toute façon (économie trimestrielle, calendrier budgétaire, crises).

### Budget de temps d'une année de jeu (J1, joueur moyen)

| Poste | Nombre par an | Durée unitaire | Total |
| --- | --- | --- | --- |
| Mois creux | 5 | 2 min | 10 min |
| Mois de résultats hors saison budgétaire | 3 | 4 min | 12 min |
| Saison budgétaire (septembre à décembre) | 1 | 35 à 45 min | 40 min |
| Texte ordinaire (composition, négociation, vote, répartis sur 2 à 4 mois) | 1 | 12 à 15 min | 13 min |
| Crise (compte à rebours et réponses) | 0 à 2 | 8 à 12 min | 10 min |
| Arbres (lecture, déblocage) | — | — | 5 min |
| **Année** | | | **80 à 100 min** |

Conséquences :

- **Partie du J1 (3 ans, juin 2027 à mai 2030)** : 4 à 5 heures, dont le tutoriel « Budget 2028 » (juin à
  décembre 2027, environ 60 à 75 minutes).
- **Mandat complet (5 ans, à partir du J3 avec la présidentielle)** : 7 à 8 heures, plus la campagne
  présidentielle : on retombe dans la fourchette de 6 à 10 heures.
- **Joueur pressé** : « jusqu'au prochain événement » saute les mois creux ; une année descend vers
  60 minutes sans rien retirer au jeu.

La règle proposée pour la vision est donc : *un mois ordinaire en 1 à 3 minutes, un temps fort en 5 à
20 minutes, une année en 80 à 100 minutes*. Elle demande une modification de `10-vision-et-jouabilite.md`
(section 15, décision 1).

### Garde-fous de rythme

- Pas plus de deux mois consécutifs sans information nouvelle ni décision possible (sinon, c'est un défaut
  de contenu, pas un mois creux).
- Une crise qui tombe pendant la saison budgétaire garde sa date et son compte à rebours (le rythme ne
  modifie jamais le moteur) ; l'interface présente ses décisions après l'étape budgétaire du mois et
  l'annonce dès l'agenda, pour que le joueur prépare les deux.
- Le joueur n'attend jamais le moteur : un mois simulé tient en 20 ms et une prévision d'ensemble en 2 s
  (`50-moteur.md`) ; au-delà, c'est un défaut de performance.

---

## 6. c) Les trois ressources du J1

Le J1 garde trois des quatre ressources de la vision : **capital politique**, **capacité administrative**,
**temps parlementaire**. Le capital diplomatique arrive au J4, avec le Conseil de l'UE : au J1, les règles
européennes (TVA, Pilier 2, déficit excessif) sont des bornes fixes (`rules/ue/`), pas des négociations, et
une ressource sans dépense possible serait du bruit.

Chaque ressource limite une chose différente, pour que le joueur ne puisse pas tout convertir en une seule
monnaie :

- le **capital politique** limite *combien de pertes* on peut imposer et *combien de fois* on force la
  procédure ;
- la **capacité administrative** limite *combien de dispositifs nouveaux* on met en place en même temps ;
- le **temps parlementaire** limite *combien de textes* on fait passer dans l'année.

### 6.1 Capital politique

| Élément | Règle | Ordre de grandeur | Où |
| --- | --- | --- | --- |
| Départ | Au lendemain de la présidentielle fictive | 60 | `params/jeu/`, `hypothese_de_jeu` |
| Plafond | Empêche la thésaurisation | 100 | `params/jeu/`, `hypothese_de_jeu` |
| Plancher | 0 ; sous le coût d'une action, l'action est impossible et l'écran dit ce qui manque | 0 | `params/jeu/`, `hypothese_de_jeu` |
| Gain mensuel | Fonction croissante de la popularité de l'exécutif (sortie du bloc opinion du moteur) | de −1 (popularité très basse) à +4 (haute) ; 15 à 40 par an | `params/jeu/`, `hypothese_de_jeu` |
| Gain ponctuel : texte adopté par un vote | Même règle pour tout texte | +2 | `params/jeu/`, `hypothese_de_jeu` |
| Gain ponctuel : objectif de lancement atteint | Mesuré par le moteur sur ses variables | +10 | `params/jeu/`, `hypothese_de_jeu` |
| Dépense : déposer un texte ordinaire | Coût de base plus composante de rejet prévu | 4 + 0 à 20 | `params/jeu/`, `hypothese_de_jeu` |
| Dépense : texte budgétaire | Pas de coût de base (le texte est obligatoire) ; composante de rejet prévu | 0 + 0 à 20 | `params/jeu/`, `hypothese_de_jeu` |
| Dépense : rallier un groupe sans concession | Par groupe, selon la distance entre le texte et ses positions (modèle du politologue) | 3 à 8 | conversion en `params/jeu/` ; distance au registre (`POL-`, `prévue`) |
| Dépense : 49.3 | Plus le risque de censure, affiché | 12 à 20 | `params/jeu/`, `hypothese_de_jeu` |
| Dépense : session extraordinaire (juillet) | Ouvre une place à l'ordre du jour | 5 | `params/jeu/`, `hypothese_de_jeu` |
| Dépense : débloquer un nœud | Selon son rang dans l'arbre | 8, 12 ou 18 | `params/jeu/`, `hypothese_de_jeu` |
| Dépense : décret | Composante de rejet prévu de l'option choisie | 0 à 8 | `params/jeu/`, `hypothese_de_jeu` |
| Dépense : retirer une mesure en vigueur | Un retrait est une mesure : même règle de coût qu'une adoption | comme ci-dessus | — |

**Composante de rejet prévu : définition unique.** Pour toute mesure, quels que soient son sens et l'arbre
d'où vient l'instrument :

1. pour chacun des 30 tirages de l'ensemble des conseillers (jamais le monde caché, pour que le coût soit
   connu avant de décider), le moteur calcule la part de la population qui perçoit une perte nette à
   l'horizon *h*, chaque personne étant pondérée par l'intensité de sa perte, avec le coefficient d'aversion
   à la perte du bloc opinion ;
2. la composante retenue est la **médiane** de cette part sur les 30 tirages ;
3. une fonction croissante, commune à toutes les mesures, la convertit en points de capital politique (0 à 20
   pour un texte, 0 à 8 pour un décret).

L'horizon *h* et le coefficient d'aversion à la perte sont des paramètres du bloc opinion : ils vont au
registre, par `politologue` (famille `POL-`, `prévue`), avec le statut `source` ou `hypothese_de_jeu`. Seule
la fonction de conversion (étape 3) est dans `params/jeu/`. Le rejet prévu est calculé sur toute la
population, sans référence à la famille politique du joueur.

**Famille du joueur et Assemblée de départ.** Au lancement, le joueur choisit sa famille politique parmi
celles de `content/partis.yaml`. L'Assemblée de départ est une **hypothèse de scénario indépendante de ce
choix**, sourcée par `politologue` : sa composition est la même quelle que soit la famille choisie ; seul le
groupe qui soutient le joueur change. La famille du joueur n'agit donc que par les sièges de ce groupe, donc
par le coût de ralliement des autres. L'écran de lancement affiche, pour chaque famille, l'écart de coût de
ralliement moyen qui en résulte, pour que personne ne découvre en cours de partie qu'il a choisi une partie
plus difficile. Aucun arbre n'est fermé par ce choix.

**Rareté visée.** Sur une année, la somme de ce que le jeu propose (un budget, un ou deux textes, trois ou
quatre nœuds, quelques décrets, un 49.3 éventuel) coûte de 80 à 120 points ; les gains en apportent 15 à 40,
plus le stock. Le joueur peut faire environ la moitié de ce qu'il voudrait. Cible à vérifier par les robots.

### 6.2 Capacité administrative

| Élément | Règle | Ordre de grandeur | Où |
| --- | --- | --- | --- |
| Départ | Capacité de l'État pour mettre en place des dispositifs nouveaux | 10 points | `params/jeu/`, `hypothese_de_jeu` |
| Plafond au J1 | 10 + 3 (nœud C3) + 3 (nœud C4) | 16 points | `params/jeu/`, `hypothese_de_jeu` |
| Gain | Uniquement par les nœuds C3 et C4 de l'arbre commun, payés en dépense publique dans le moteur | +3 chacun | `params/jeu/`, `hypothese_de_jeu` |
| Occupation | Critère unique ci-dessous | 0 à 4 par instrument, 1 par nœud en préparation | `params/jeu/`, `hypothese_de_jeu` |
| Dépassement | Pas de surcharge : la mesure entre en file d'attente, avec sa date de début affichée | — | `params/jeu/` |

**Critère unique d'occupation**, appliqué à tous les nœuds et à tous les instruments, de toutes les voies :

| Ce que l'instrument demande à l'administration | Occupation pendant sa mise en œuvre |
| --- | --- |
| Modifier des taux, montants, seuils, durées ou dates d'un dispositif existant, géré par ses circuits actuels | 0 point |
| Ajouter une règle ou une catégorie nouvelle à un dispositif existant (condition d'éligibilité, barème différencié, obligation déclarative) | 2 points |
| Créer un dispositif avec un circuit de gestion nouveau (collecte, versement, organisme ou fichier nouveaux) | 4 points |

En plus, **tout nœud** occupe 1 point pendant son délai de préparation. La durée de mise en œuvre suit le rang
(3, 6 ou 9 mois). `game-designer-equilibrage` peut changer l'échelle (0, 2, 4) ou les durées, mais seulement
pour tous les instruments à la fois, jamais nœud par nœud. Le classement de chaque instrument est reporté
dans les tableaux des sections 8 et 9 et totalisé en 9.4.

La capacité ne se consomme pas : elle s'occupe et se libère. La jauge est un rang de blocs, chacun étiqueté
avec la mesure qui l'occupe et sa date de libération.

### 6.3 Temps parlementaire

| Élément | Règle | Ordre de grandeur | Où |
| --- | --- | --- | --- |
| Gain | Le calendrier seulement : session ordinaire d'octobre à juin (article 28 de la Constitution), session extraordinaire possible (article 29) | — | `rules/institutions/`, à confirmer par `institutions-fr` |
| Plafond : session ordinaire | Textes ordinaires en navette en même temps | 2 places | `params/jeu/`, `hypothese_de_jeu` |
| Place réservée | Le texte budgétaire, d'octobre à décembre | 1 place, hors des 2 | `params/jeu/`, `hypothese_de_jeu` |
| Session extraordinaire (juillet) | Sur décision, contre du capital politique | 1 place | `params/jeu/`, `hypothese_de_jeu` |
| Août et septembre | Aucun texte en séance ; septembre sert au cadrage budgétaire | 0 | `params/jeu/`, `hypothese_de_jeu` |
| Dépense | Un texte occupe sa place du dépôt à l'adoption | 2 mois (procédure accélérée) à 4 mois | `params/jeu/`, `hypothese_de_jeu` |
| Contenu d'un texte ordinaire | Plafond de leviers par texte, pour garder les textes lisibles | 3 leviers ou instruments | `params/jeu/`, `hypothese_de_jeu` |
| Contenu du texte budgétaire | Mesures financières seulement ; les instruments marqués « texte ordinaire » en sont exclus (règle des cavaliers, à confirmer par `institutions-fr`) | — | `rules/institutions/` |

Aucun nœud n'augmente le temps parlementaire : le calendrier est celui de la Constitution.

### 6.4 Le coût visible avant de décider : le bandeau de coût

Toute action qui coûte affiche, avant le bouton de validation, un bandeau d'une ligne, détaillable. Exemple
fictif :

> **Capital politique** 14 (dont rejet prévu 10) · **Capacité** 2 points jusqu'en mars 2029 ·
> **Ordre du jour** 1 place jusqu'en février · **Solde public** à 1 an, avec sa bande

- Chaque terme s'ouvre sur « Pourquoi ce chiffre ? » (segments qui font le rejet prévu, mesure qui occupe
  la capacité, calendrier de la navette, cascade budgétaire).
- Si une ressource manque, le bandeau le dit et propose la prochaine date où l'action redeviendra possible.
- Le bandeau ne montre jamais de formule ; la fiche de mécanisme reste à un clic pour qui la veut.

---

## 7. Arbres de doctrines : règles communes du J1

1. **Ce qu'un nœud débloque** : un instrument nouveau (levier ou forme de levier absente des 12 de base), une
   action (commander plus d'études à la fois), ou de la capacité administrative. Jamais un meilleur
   coefficient, jamais une remise forfaitaire sur l'opinion ou l'économie, et au J1 aucune option de décret.
2. **Ce qu'un nœud coûte** : du capital politique au déblocage (8, 12 ou 18 selon le rang), 1 point de capacité
   pendant sa préparation, un délai de préparation fixé par le rang (3, 6 ou 9 mois). Quand le nœud finance
   quelque chose de réel (recrutements, numérisation), la dépense passe par le moteur comme toute dépense
   publique typée.
3. **Échelles identiques** pour toutes les voies : mêmes rangs, mêmes coûts et délais par rang, même critère
   d'occupation de la capacité (section 6.2).
4. **Ouverture** : au J1, aucun arbre n'est verrouillé ; « voie » désigne un arbre et la stratégie de robot qui
   le joue. Un nœud d'un autre arbre ne coûte rien de plus. Son coût politique d'usage est la composante de
   rejet prévu, définie en 6.1 sur toute la population et identique pour tous les joueurs.
5. **Utiliser** un instrument débloqué suit ensuite la règle commune : un texte (ou un décret), son bandeau de
   coût, son vote.
6. **Même instrument, deux chemins** : si deux nœuds de voies différentes ouvrent le même instrument, débloquer
   l'un rend l'autre inutile (grisé, aucun coût). Au J1, c'est le cas de l'instrument « Règles de licenciement
   et indemnisation du chômage » (SD5 et L6).
7. **Colonne « Passe par »** : le levier ou le mécanisme du moteur qui porte l'effet, avec la famille et
   l'état de sa fiche. Un nœud dont la fiche n'est pas `validee` à temps est remplacé par sa réserve
   (section 9.3), jamais livré avec un effet provisoire.
8. **Tout instrument débloqué se règle dans les deux sens** ; le nom du nœud décrit l'usage typique de la
   doctrine, pas une borne ; réduire un dispositif existant n'exige pas le nœud qui l'étend.
9. **Les prérequis sont des étapes de préparation politique et administrative**, pas des liens de causalité
   économique : ils servent le rythme et sont construits de la même façon dans les deux voies (section 9.4).

---

## 8. d) L'arbre commun : Capacité de l'État (7 nœuds)

Intention : donner à toutes les voies les mêmes moyens de mieux savoir (information), de faire plus à la fois
(capacité) et de mieux recouvrer ou verser (exécution). Le joueur qui néglige cet arbre joue plus à l'aveugle
et plus lentement ; celui qui y investit paie maintenant pour un gain plus tard.

Rangs : racine 8 CP et 3 mois, intermédiaire 12 CP et 6 mois (`hypothese_de_jeu`).

| ID | Nœud | Rang et prérequis | Coût | Ce qu'il débloque | Passe par (moteur ; famille, état) | Capacité (critère 6.2) | Risques modélisés |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C1 | Bureau d'évaluation des politiques publiques | Racine | 8 CP ; consommation publique (enveloppe à sourcer) | Les études d'évaluation, ouvertes à tous dès le début (`20-modele-economique.md`, Incertitude, point 5), passent de une à deux à la fois et rendent leur résultat en 2 trimestres au lieu de 4 (valeurs `hypothese_de_jeu` ; voir section 15, décision 4) | Mise à jour de l'ensemble des conseillers par les résultats observés ; `JEU-001`, `nouvelle` | 1 en préparation ; 0 ensuite | Coût budgétaire ; une étude peut confirmer que le monde est défavorable à la politique du joueur |
| C2 | Statistiques en temps réel | Intermédiaire ; C1 | 12 CP ; consommation publique (à sourcer) | À chaque mois de résultats, l'ensemble des conseillers se recale sur le trimestre publié, et le bruit des estimations provisoires diminue | `JEU-001`, `nouvelle` | 1 ; 0 | Coût ; gain d'information faible si le monde caché est déjà proche du centre des fourchettes |
| C3 | Numérisation des administrations | Racine | 8 CP ; investissement public typé « numérique de l'État » (enveloppe à sourcer), payé une fois | +3 points de capacité, 12 mois après le déblocage | Levier « investissement public » (demande à court terme, capital public) ; `MAC-`, `prévue` | 1 ; 0 | Coût pour la dette ; la capacité arrive tard |
| C4 | Recrutement et formation d'agents | Racine | 8 CP ; emploi public, versant État (effectifs à sourcer), dépense récurrente | +3 points de capacité, 6 mois après le déblocage | Levier « emploi public » avec ses trois effets séparés (`00-synthese-et-risques.md`, point 4) : **comptable** (production non marchande), **demande** (revenus, épargne de précaution), **qualité des services** (fonction unique, `hypothese_de_jeu`, désactivable, voir ci-dessous) ; `TRA-`, `FIN-`, `MAC-`, `prévue` | 1 ; 0 | Dépense récurrente, contrairement à C3 ; effet sur le déficit à 10 ans |
| C5 | Contrôle fiscal renforcé | Intermédiaire ; C3 ou C4 | 12 CP | Levier « moyens du contrôle fiscal » (effectifs et outils), réglable dans les deux sens | Recouvrement : recettes avec rendement tiré dans le monde caché, coût en emploi public ; `FIS-`, `nouvelle` | 1 ; 0 (moyens d'un dispositif existant) | Rendement décroissant ; coût ; perte perçue chez les segments contrôlés (bloc opinion) |
| C6 | Prestations versées à la source | Intermédiaire ; C3 | 12 CP | Instrument « pré-remplissage des prestations » : agit à la fois sur le non-recours et sur les versements indus | Taux de recours et erreurs de versement par prestation, effets de sens opposés sur la dépense, bilan calculé par le moteur ; `SOC-`, `nouvelle` ; réforme française en cours, à documenter par `eco-comparee` | 1 ; 4 (circuit de données nouveau) | Hausse de la dépense si le non-recours baisse plus que les indus ; coût de mise en œuvre |
| C7 | Loi de programmation et règle d'affectation | Intermédiaire ; C1 | 12 CP ; 1 place à l'ordre du jour (texte ordinaire) | Levier « règle d'affectation » : part des économies ou des recettes nouvelles fléchée, sur plusieurs années, vers la **dette**, l'**investissement public**, une **baisse de prélèvements** ou une **dépense courante typée** (transferts aux actifs, pensions, consommation publique) | Levier des « leviers ajoutés » de `20-modele-economique.md` ; une seule fonction de crédibilité, quel que soit l'objet de l'affectation, agit sur la prime de risque ; `FIN-`, `prévue` (hors des 12 leviers du J1) | 1 ; 2 (règle nouvelle) | Une règle annoncée puis non tenue coûte en crédibilité (prime de risque) ; rigidité face à une crise |

**Qualité des services publics.** Une seule fonction pour tout le jeu (`MAC-`, `prévue`, `hypothese_de_jeu`,
nature « monde » au registre), qui agit dans les deux sens (plus de moyens, plus de qualité ; moins de
moyens, moins de qualité, avec les mêmes paramètres) et que le joueur peut désactiver dans les options (la
désactivation est affichée dans le bilan). Elle sert à C4, à L5 et au décret D2, et à tout levier d'emploi ou
de consommation publics.

Les choix intéressants de cet arbre : **C3 ou C4** (payer une fois en investissement, lentement, ou chaque
année en salaires, plus vite, pour la même capacité) ; **C5 et C6** forment une paire (mieux recouvrer
l'impôt, mieux verser la prestation) ; **C7** sert toutes les voies, à des fins opposées selon l'affectation
choisie, et c'est le prérequis commun des deux voies.

---

## 9. e) Les deux voies partielles du J1

Chaque voie a la même structure : deux racines, deux intermédiaires, deux profonds. Un intermédiaire demande
C7 (même profondeur commune : C1 puis C7) ; l'autre demande une racine de la voie. Chaque profond demande un
intermédiaire et une racine. Rangs : racine 8 CP et 3 mois, intermédiaire 12 CP et 6 mois, profond 18 CP et
9 mois (`hypothese_de_jeu`).

### 9.1 Voie sociale-démocrate à la danoise

Intention : financer une protection forte des personnes plutôt que des emplois, par des prélèvements qui
portent davantage sur la consommation que sur le travail, avec de l'épargne collective et de la formation,
aux effets à long terme. Ce que le joueur doit ressentir : un pari sur la durée, coûteux tôt, dont une
partie des effets arrive après la fin d'une partie de 3 ans, et qui dépend de l'acceptation sociale.

| ID | Nœud | Rang et prérequis | Ce qu'il débloque (réglable dans les deux sens) | Passe par (moteur ; famille, état) | Texte | Capacité | Risques modélisés |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SD1 | Bascule entre TVA et cotisations | Racine | Instrument combiné : le taux normal de TVA et les cotisations bougent ensemble, **dans un sens ou dans l'autre**, avec un rendement net choisi par le joueur. Ce qu'il ajoute aux deux leviers de base : un vote unique, l'option « neutre ex ante » (le moteur calcule le second taux qui compense le premier selon la médiane des conseillers) et l'affectation de la fraction de TVA correspondante à la Sécurité sociale (comptes séparés État et Sécurité sociale) | Leviers « TVA » et « allègements de cotisations » ; répercussion de la TVA sur les prix, dont l'asymétrie est à sourcer dans la fiche (candidats : Benzarti, Carloni, Harju et Kosonen, *Journal of Political Economy*, 2020 ; Carbonnier, *Journal of Public Economics*, 2007) ; `FIS-`, `TRA-`, `FIN-`, `prévue` ; taux minimum de la directive TVA comme borne (`rules/ue/`) | Budgétaire | 0 | Prix et pouvoir d'achat des retraités et des inactifs, que les cotisations ne touchent pas (dans le sens TVA en hausse), ou recettes de la Sécurité sociale (dans l'autre sens) ; effet emploi selon le monde caché |
| SD2 | Gain à l'emploi renforcé | Racine | Forme ciblée du levier « minima sociaux » : barème de la prime d'activité par niveau de revenu d'activité | Levier « minima sociaux » ; participation sensible au gain net à l'emploi ; `TRA-`, `SOC-`, `prévue` | Budgétaire | 0 | Coût budgétaire ; effet sur la participation faible ou fort selon le monde caché ; effets de seuil |
| SD3 | Formation tout au long de la vie | Intermédiaire ; SD2 | Enveloppe pluriannuelle de dépense typée « éducation, recherche, formation » | Composition de la dépense : demande à court terme, capital humain avec plusieurs années de délai ; `TRA-`, `MAC-`, `prévue` | Budgétaire | 0 (enveloppe de dispositifs existants) | Effet tardif (souvent après une partie de 3 ans, visible dans la projection à 10 ans) ; rendement incertain ; coût pour la dette |
| SD4 | Indexation différenciée des pensions | Intermédiaire ; C7 (commun) | Forme du levier « retraites » : indexation différente au-dessus et au-dessous d'un seuil de pension, combinable avec la règle d'affectation de C7 | Levier « retraites » ; `RET-`, `prévue`. **Condition de données** : des pensions individuelles dans la population synthétique ; sans elles, SD4 passe en réserve (9.3) | À trancher par `institutions-fr` (hypothèse de travail : budgétaire) | 2 (barème différencié) | Perte de revenu concentrée sur les retraités concernés, qui votent beaucoup ; effet de demande à court terme |
| SD5 | Flexicurité | Profond ; SD3 et SD1 | Instrument partagé « Règles de licenciement et indemnisation du chômage » (voir 9.2 bis) | `TRA-`, `nouvelle` : structure des flux d'embauches et de séparations, indemnisation | Ordinaire | 2 | Voir 9.2 bis |
| SD6 | Capitalisation obligatoire | Profond ; SD4 et SD1 | Levier « capitalisation obligatoire » : taux de cotisation vers des fonds, gestion publique ou paritaire, part investie en France | Comptes stock-flux : épargne forcée des actifs, accumulation d'actifs, revenus futurs ; `RET-`, `MAC-`, `prévue` (« leviers ajoutés », hors des 12 du J1) | À trancher par `institutions-fr` (hypothèse de travail : ordinaire) | 4 (circuit nouveau) | Double paiement d'une génération pendant la transition ; demande plus faible à court terme ; rendement des fonds tiré dans le monde caché |

Risques de la voie, tels que le moteur les produit : **niveau des prélèvements** (TVA et cotisations dans les
prix et les revenus), **acceptation sociale** (rejet par segment et mobilisation K3), **horizon** (une part
des gains arrive après la partie).

### 9.2 Voie libérale

Intention : réduire les prélèvements et la réglementation sur l'investissement, l'activité et les prix, en
finançant la baisse par une baisse ou un ralentissement de la dépense. Ce que le joueur doit ressentir : un
pari sur la réaction des entreprises et des personnes mobiles, coûteux en recettes tôt, dont le rendement
dépend du monde caché et de la tenue de la dépense.

| ID | Nœud | Rang et prérequis | Ce qu'il débloque (réglable dans les deux sens) | Passe par (moteur ; famille, état) | Texte | Capacité | Risques modélisés |
| --- | --- | --- | --- | --- | --- | --- | --- |
| L1 | Trajectoire pluriannuelle de l'impôt sur les sociétés | Racine | Forme pluriannuelle du levier « IS » : un changement étalé sur 3 ans, voté en une fois. Au J1, c'est un **calendrier sans effet d'annonce** (les anticipations ne sont pas modélisées) | Levier « IS » ; calendrier des lois en vigueur ; coût du capital, bénéfices déclarés, localisation des investissements ; `FIS-`, `OUV-`, `prévue` ; plancher du Pilier 2 comme borne du levier (`rules/ue/`, directive (UE) 2022/2523) | Budgétaire | 0 | Recettes ; effet sur l'investissement selon le monde caché |
| L2 | Ouverture à la concurrence des services réglementés | Racine | Instrument « réglementation des marchés de services » par branche | Marges sur coûts par branche propagées par le tableau entrées-sorties (`MAC-`, `prévue`), plus une extension `MAC-`, `nouvelle` : part des professions réglementées par branche et écart de marge associé | Ordinaire | 2 (règles nouvelles) | Pertes concentrées chez les indépendants des branches visées (rejet) ; effet lent et incertain sur les prix |
| L3 | Régime des impatriés | Intermédiaire ; L1 | Levier « régime des impatriés » : exonération partielle pour les arrivants à hauts revenus, durée et plafond | Flux de résidents à hauts revenus avec élasticités distinctes pour nationaux et étrangers (`OUV-`, `prévue`) ; levier du régime : `OUV-`, `nouvelle` (extension) | Budgétaire | 0 (régime existant) | Recettes ; effet faible si la mobilité tirée est basse ; perte perçue (bloc opinion) |
| L5 | Revue des dépenses | Intermédiaire ; C7 (commun) | Levier « norme d'évolution de la consommation publique » (hors masse salariale), combinable avec la règle d'affectation de C7 | Composition de la dépense : consommation publique (demande, production non marchande, qualité des services par la fonction unique) ; `FIN-`, `MAC-`, `prévue` | Budgétaire | 0 | Demande plus faible à court terme ; baisse du PIB par convention comptable (`00-synthese-et-risques.md`, point 4) dans le sens d'une baisse ; rejet ; qualité des services |
| L4 | Impôts de production | Profond ; L3 et L2 | Levier « impôts sur la production » (taux ou assiette), absent des 12 de base | Prix par branche (marge sur coûts, qui inclut les impôts sur la production, `MAC-`, `prévue`) ; levier : `FIS-`, `nouvelle` (extension) | Budgétaire | 0 (impôts existants) | Recettes, notamment des collectivités ; effet sur les prix et l'investissement selon le monde caché |
| L6 | Réforme du marché du travail | Profond ; L5 et L2 | Instrument partagé « Règles de licenciement et indemnisation du chômage » (voir 9.2 bis) | `TRA-`, `nouvelle` (même fiche que SD5) | Ordinaire | 2 | Voir 9.2 bis |

Risques de la voie, tels que le moteur les produit : **recettes** (déficit, dette, prime de risque si la
dépense ne suit pas), **inégalités** (calque « gagnants et perdants », part des ménages perdants),
**rejet** (rejet par segment, mobilisation K3).

Les zones franches, envisagées dans la révision 1, sont reportées : le J1 n'a pas de bloc régional de
production, elles n'y sont pas modélisables (section 16).

### 9.2 bis L'instrument partagé de SD5 et L6

- **Intitulé à l'écran** : « Règles de licenciement et indemnisation du chômage », le même quel que soit le
  nœud qui l'a ouvert ; les noms « Flexicurité » et « Réforme du marché du travail » ne décrivent que l'usage
  typique de chaque doctrine (règle 8).
- **Réglages** : deux curseurs indépendants (règles de licenciement ; générosité et conditions de
  l'indemnisation). **Réglages par défaut : le statu quo**, pour les deux nœuds.
- **Fiche** : une seule (`TRA-`, `nouvelle`), avec la structure des flux d'embauches et de séparations ;
  mêmes équations pour tous les sens de réglage. Cas Danemark à documenter par `eco-comparee`.
- **Risques, identiques pour les deux nœuds** : chômage transitoire si les licenciements deviennent plus
  faciles avant que l'indemnisation et la formation ne jouent, ou embauches plus faibles s'ils deviennent plus
  difficiles ; coût de l'indemnisation si elle augmente, perte de revenu des chômeurs si elle baisse ;
  mobilisation K3 de toute base dont le rejet dépasse son seuil ; effet sur l'emploi selon le monde caché.

### 9.3 Nœuds de réserve

Si une fiche `nouvelle` n'est pas `validee` à temps, ou si la condition de données de SD4 n'est pas remplie, le
nœud est remplacé par sa réserve, qui **reprend son rang, ses prérequis et les nœuds qui dépendent de lui**.
Toutes les réserves sont du même type dans les deux voies : la forme pluriannuelle (3 ans, un seul vote, sans
effet d'annonce au J1) d'un levier de base, réglable dans les deux sens, donc sans fiche nouvelle.

| Nœud remplacé | Rang et place | Réserve | Passe par |
| --- | --- | --- | --- |
| SD4 | Intermédiaire ; ← C7 ; prérequis de SD6 | Trajectoire pluriannuelle de l'indexation des pensions (uniforme) | Levier « retraites » ; `RET-`, `prévue` |
| SD5 | Profond ; ← SD3 et SD1 | Trajectoire pluriannuelle de l'investissement public | Levier « investissement public » ; `MAC-`, `prévue` |
| L2 | Racine ; prérequis de L4 et L6 | Trajectoire pluriannuelle des allègements de cotisations | Levier « allègements » ; `TRA-`, `prévue` |
| L3 | Intermédiaire ; ← L1 ; prérequis de L4 | Trajectoire pluriannuelle du prélèvement forfaitaire unique | Levier « PFU » ; `FIS-`, `prévue` |
| L4 | Profond ; ← L3 et L2 | Trajectoire pluriannuelle des droits de succession | Levier « droits de succession » ; `FIS-`, `prévue` |
| L6 | Profond ; ← L5 et L2 | Trajectoire pluriannuelle de l'emploi public | Levier « emploi public » ; `TRA-`, `FIN-`, `prévue` |

Les réserves sont moins riches que les nœuds qu'elles remplacent : c'est un repli, pas une cible. À la
livraison du J1, les deux voies ont le même nombre de nœuds par rang ; si ce n'est pas le cas, l'écart
(nombre de réserves par voie et par rang) est publié dans les notes de version et dans le rapport de
`neutralite`. Si la fiche partagée de SD5 et L6 manque, les deux voies passent ensemble en réserve.

### 9.4 Tableau de symétrie (pour la revue de neutralité)

| Critère | Sociale-démocrate | Libérale |
| --- | --- | --- |
| Nœuds par rang (racine / intermédiaire / profond) | 2 / 2 / 2 | 2 / 2 / 2 |
| CP de la voie (8 + 8 + 12 + 12 + 18 + 18) | 76 | 76 |
| CP, prérequis communs compris (C1 8 + C7 12) | 96 | 96 |
| Chemin critique jusqu'au premier profond | SD5 ← SD3 ← SD2, et SD1 : 46 CP, 18 mois | L4 ← L3 ← L1, et L2 : 46 CP, 18 mois |
| Chemin critique jusqu'au second profond | SD6 ← SD4 ← C7 ← C1, et SD1 : 58 CP, 24 mois, 1 place (C7) | L6 ← L5 ← C7 ← C1, et L2 : 58 CP, 24 mois, 1 place (C7) |
| Prérequis communs | C7 (donc C1), pour SD4 | C7 (donc C1), pour L5 |
| Places parlementaires pour débloquer | 1 (C7) | 1 (C7) |
| Instruments qui exigent un texte ordinaire | SD5, SD6 (hypothèse de travail, à trancher par `institutions-fr`) : 2 | L2, L6 : 2 |
| Capacité en préparation (1 par nœud) | 6 | 6 |
| Capacité en mise en œuvre (critère 6.2) | SD1 0, SD2 0, SD3 0, SD4 2, SD5 2, SD6 4 : **8** | L1 0, L2 2, L3 0, L5 0, L4 0, L6 2 : **4** |
| Options de décret débloquées | 0 | 0 |
| Nœuds dépendant d'une fiche `nouvelle`, par rang (R / I / P) | 0 / 0 / 1 (SD5) ; plus SD4 sous condition de données | 1 (L2) / 1 (L3) / 2 (L4, L6) |
| Nœuds communs dépendant d'une fiche `nouvelle` | C1, C2 (`JEU-001`) ; C5 ; C6 — les mêmes pour les deux voies | idem |
| Risques de SD5 et L6 | Identiques (9.2 bis) | Identiques (9.2 bis) |
| Crises que la voie peut déclencher | K1, K3 | K1, K3 |

**Écarts publiés, avec leur raison.**

- *Capacité en mise en œuvre (8 contre 4).* L'écart vient du critère unique : la capitalisation obligatoire
  (SD6) crée un circuit de gestion nouveau ; la voie libérale modifie surtout des dispositifs existants. Le
  critère n'est pas ajusté pour l'annuler ; les nœuds C3 et C4 (+6) sont ouverts à toutes les voies. Les
  robots diront si cet écart pèse ; s'il pèse, seule l'échelle commune (0, 2, 4) peut changer.
- *Fiches `nouvelle` (1 contre 4, plus une condition de données côté sociale-démocrate).* C'est un écart de
  maturité de la spec, pas d'effet en jeu ; il expose davantage la voie libérale au repli sur ses réserves.
  Le manager en tient compte dans l'ordre des fiches du J1 (section 16).

Aucune voie n'a d'avantage écrit dans ses nœuds ; leur réussite dépend du monde caché, de l'ordre des
réformes et de la gestion des trois ressources. C'est ce que les robots doivent montrer (section 13).

---

## 10. f) Liste indicative : 12 leviers, 10 décrets, 3 crises

### 10.1 Les 12 leviers du J1 (disponibles dès le début, dans les deux sens)

Reprise de `20-modele-economique.md`. Pour chacun : la décision qu'il crée pour le joueur.

| Levier | Décision pour le joueur | Texte | Bornes légales |
| --- | --- | --- | --- |
| Barème de l'impôt sur le revenu | Qui, parmi les contribuables, paie plus ou moins | Budgétaire | Conseil constitutionnel (caractère confiscatoire) |
| CSG | Travail, remplacement ou capital : quelle assiette porte l'effort | Budgétaire | — |
| Allègements de cotisations patronales | Coût du travail au SMIC contre coût pour les finances publiques | Budgétaire | — |
| TVA (taux normal) | Rendement élevé contre prix et pouvoir d'achat | Budgétaire | Taux normal minimum de la directive TVA (`rules/ue/`) |
| Impôt sur les sociétés | Recettes contre coût du capital et bénéfices déclarés | Budgétaire | Plancher du Pilier 2 (`rules/ue/`) |
| Prélèvement forfaitaire unique | Revenus du capital : recettes contre comportements | Budgétaire | — |
| Taxe sur la détention immobilière | Propriétaires actuels contre acheteurs futurs (capitalisation dans les prix) | Budgétaire | — |
| Droits de succession | Transmission contre recettes | Budgétaire | — |
| Emploi public | Services et demande contre dépense | Budgétaire | — |
| Retraites (âge légal, indexation) | Retraités actuels, actifs âgés, solde à 10 ans | À confirmer par `institutions-fr` | — |
| Minima sociaux (RSA, prime d'activité) | Pauvreté contre dépense et gain à l'emploi | Budgétaire | — |
| Investissement public | Demande aujourd'hui, capital demain, dette entre les deux | Budgétaire | — |

### 10.2 Dix décrets (cartes à options, effet immédiat calculé par le moteur)

Chaque carte offre des options de part et d'autre du maintien, sauf là où le droit l'interdit (l'asymétrie est
alors celle du droit, citée). Chaque option a son bandeau de coût. La forme juridique de chaque décision est à
vérifier par `institutions-fr`.

| ID | Décret | Options | Passe par | Famille, état | Quand |
| --- | --- | --- | --- | --- | --- |
| D1 | Revalorisation du SMIC au 1er janvier | Revalorisation selon la règle légale ; revalorisation au-delà de la règle, modérée ; au-delà de la règle, forte. Pas d'option en dessous : la règle légale (Code du travail, articles L. 3231-4 et suivants, à vérifier) fixe un minimum, ce qui crée une asymétrie réelle, à sourcer | SMIC dans le bloc travail (salaires, demande de travail près du SMIC, prix) ; règle de revalorisation comme paramètre légal | `TRA-`, `prévue` | Décembre |
| D2 | Point d'indice de la fonction publique | Gel ; indexation partielle sur les prix ; indexation sur les prix ; revalorisation au-delà des prix | Rémunération par agent : dépense, demande, opinion des agents publics, qualité des services (fonction unique) | `TRA-`, `FIN-`, `nouvelle` (rémunération par agent) | Une fois par an |
| D3 | Gestion des crédits en cours d'année | Ouverture de crédits par décret d'avance ; aucune mesure ; mise en réserve ; annulation. Formes et plafonds de la LOLF à confirmer par `institutions-fr` | Dépense publique de l'année, typée par nature | `FIN-`, `prévue` ; plafonds LOLF comme paramètres légaux | Après un mois de résultats où l'écart à la prévision dépasse la bande, **dans un sens ou dans l'autre** |
| D4 | Règles de crédit immobilier (recommandation au Haut Conseil de stabilité financière) | Durcir ; maintenir ; assouplir (taux d'effort, durée) | Filtre d'accès au crédit du bloc logement : transactions, prix, accès des primo-accédants ; règles du HCSF comme paramètres légaux | `LOG-`, `prévue` | Deux fois par an |
| D5 | Aides au logement | Gel ; indexation ; revalorisation au-delà de l'indexation | Prestations logement, loyers (capture partielle), dépense | `LOG-`, `SOC-`, `prévue` | Une fois par an |
| D6 | Bouclier tarifaire sur l'énergie | Aucun ; ciblé sur les ménages modestes ; général | Prix de l'énergie payés par les ménages, consommation d'énergie par segment, dépense publique | `MAC-`, `nouvelle` (énergie exogène, données de consommation d'énergie des ménages) ; `FIN-`, `prévue` | Pendant la crise K2 |
| D7 | Encadrement des loyers | Étendre à un territoire ; maintenir ; supprimer là où il existe | Loyers et offre locative du bloc logement | `LOG-`, `prévue` | Sur demande d'un territoire (événement) |
| D8 | Aide exceptionnelle aux ménages | Aucune ; ciblée ; large | Transfert ponctuel : demande, pauvreté, dépense | `SOC-`, `MAC-`, `prévue` | Après un choc de prix |
| D9 | Réquisition pendant une grève bloquante | Ne pas réquisitionner ; réquisition ciblée | Durée de la mobilisation, perte de production, rejet par segment | `POL-`, `nouvelle`, `hypothese_de_jeu` | Pendant la crise K3 |
| D10 | Maturité des émissions de dette | Raccourcir ; maintenir ; allonger | Dette par maturité : charge d'intérêts immédiate contre risque de refinancement | `FIN-`, `nouvelle` (courbe des taux par maturité, extension) ; **sans cette fiche, D10 est retiré du J1** et `game-designer-systemes` le remplace par un décret qui ne demande que des mécanismes `prévue` | Une fois par an |

### 10.3 Trois crises (comptes à rebours, déclenchées par le moteur)

Aucune crise n'est scriptée à une date : elles naissent de l'état du moteur (endogènes) ou des chocs tirés
de la graine (exogènes). Chaque voie peut toutes les déclencher.

| ID | Crise | Déclenchement | Compte à rebours | Réponses proposées (toutes par le moteur) | Issue la plus grave | Famille, état |
| --- | --- | --- | --- | --- | --- | --- |
| K1 | Tension sur la dette | Endogène : la prime de risque dépasse un seuil (dette, déficit, note, instabilité politique) | 3 mois avant l'adjudication suivante jugée critique | Texte rectificatif (leviers) ; règle d'affectation (C7, qui porte aussi toute annonce de trajectoire) ; maturité (D10, s'il existe) ; attendre | Crise de financement : **défaite**, règle de jeu sur des variables du moteur (prime de risque, besoin de financement), seuils dans `params/jeu/` | `FIN-`, `prévue` |
| K2 | Choc énergétique | Exogène : choc de prix de l'énergie tiré de la graine ; la loi des chocs va au registre (nature « monde ») | Jusqu'à l'hiver suivant | Bouclier (D6), aide ciblée (D8), leviers fiscaux au budget suivant, attendre | Inflation et rejet durables, déficit | `MAC-`, `nouvelle` (énergie, même fiche que D6) |
| K3 | Mobilisation sociale | Endogène : le rejet d'une base dépasse son seuil et un groupe appelle à mobiliser. **Même fonction de seuil pour toutes les bases** de `30-politique-institutions-partis.md` (salariés, organisations patronales, agriculteurs, retraités, élus locaux, fonction publique, indépendants), quelle que soit la mesure qui crée le rejet | 4 à 8 semaines d'escalade | Retirer ou suspendre la mesure (un retrait est une mesure) ; accepter une demande (levier) ; tenir ; réquisition (D9) | Selon la base : grève générale, ou **blocages et manifestations** (routes, sites, services) ; perte de production, rejet, instabilité (prime de risque) | `POL-`, `prévue` (seuils `hypothese_de_jeu` au registre) ; perte de production et instabilité : `MAC-` et `FIN-`, `prévue` |

Pour K3, les épisodes de calibrage qualitatif comprennent des mobilisations contre des réformes de dépense
ou de retraite et des mobilisations contre des hausses de prélèvements (la taxe carbone de 2018 est déjà un
épisode de `30-politique-institutions-partis.md`) ; `politologue` en tient la liste.

**Pourquoi le départ d'un siège social n'est pas une crise au J1.** La vision le cite parmi les crises, mais
son mécanisme (sièges sociaux, valorisations, rachats) arrive au J5 avec les marchés financiers. Au J1, le
moteur n'a rien pour le déclencher ni pour en calculer les effets : l'écrire serait un effet hors moteur. De
même, le choc de l'IA attend le J5.

### Décompte des fiches `nouvelle` créées par ce document

| Fiche | Famille | Utilisée par |
| --- | --- | --- |
| Canal jeu : ensemble des conseillers, estimations provisoires, études | `JEU-001` | C1, C2, mois creux |
| Recouvrement et contrôle fiscal | `FIS-` | C5 |
| Recours aux prestations et versements indus | `SOC-` | C6 |
| Règles de licenciement et indemnisation (flux d'embauches et de séparations) | `TRA-` | SD5, L6 |
| Professions réglementées et marges (extension) | `MAC-` | L2 |
| Régime des impatriés (extension) | `OUV-` | L3 |
| Impôts sur la production comme levier (extension) | `FIS-` | L4 |
| Rémunération par agent public (extension) | `TRA-` / `FIN-` | D2 |
| Énergie exogène et consommation d'énergie des ménages | `MAC-` | D6, K2 |
| Réquisition et durée des mobilisations | `POL-` | D9 |
| Courbe des taux par maturité (extension) | `FIN-` | D10 |

Onze fiches `nouvelle`, plus une condition de données (pensions individuelles, SD4). Toutes les autres
dépendances sont `prévue` : leur fiche est de toute façon à écrire au J1.

---

## 11. Le tutoriel « Budget 2028 » (juin à décembre 2027, 60 à 75 minutes)

| Mois | Ce qu'on apprend | Ressource introduite |
| --- | --- | --- |
| Juin 2027 | Choisir sa famille et ses objectifs de lancement ; lire le tableau de bord et la carte | Capital politique (stock de départ) |
| Juillet | Session extraordinaire : un premier texte court, au choix parmi deux (voir ci-dessous) | Temps parlementaire ; bandeau de coût |
| Août | Mois creux : avancer jusqu'au prochain événement | — |
| Septembre | Cadrage budgétaire ; débloquer un premier nœud de l'arbre commun | Capacité administrative ; arbres |
| Octobre | Composer et déposer le budget (section 4) ; premier mois de résultats | « Pourquoi ce chiffre ? » ; gagnants et perdants |
| Novembre | Demandes des groupes ; première carte de décret | Décrets |
| Décembre | Vote ou 49.3 ; Conseil constitutionnel ; SMIC (D1) | Risque de censure |

**Les deux textes de juillet** ont des orientations différentes et un coût comparable : même enveloppe en
euros (à sourcer), même mode de financement, et une composante de rejet prévu qui ne diffère pas de plus de
2 points dans l'état initial (`hypothese_de_jeu`, vérifié par un test sur l'état de départ). Exemple de
paire : une hausse de l'investissement public, ou une baisse des cotisations patronales au voisinage du
SMIC, toutes deux financées par la dette ; le tutoriel montre ensuite où ce financement apparaît (dette,
prime de risque). Le choix définitif revient à `game-designer-systemes` et à `neutralite`.

Le tutoriel joue le vrai jeu avec la vraie graine : aucune règle n'y est assouplie. Il guide par des
questions, pas par des consignes (« Qui paie cette mesure ? Ouvrez “Gagnants et perdants” »).

---

## 12. Fin de partie au J1

- **Durée** : 36 mois (juin 2027 à mai 2030). Pas de présidentielle au J1.
- **Défaite** : crise de financement de la dette (K1 à son issue la plus grave).
- **Censure adoptée** : ce n'est pas une défaite (le joueur incarne l'exécutif) : le texte tombe, un nouveau
  gouvernement est nommé, le capital politique tombe à un plancher, aucun texte ne peut être déposé le mois
  suivant, l'indice d'instabilité du moteur monte. Valeurs `hypothese_de_jeu` dans `params/jeu/` ; règle à
  confirmer par `institutions-fr`.
- **Bilan** : objectifs de lancement atteints ou non ; écart avec la France tendancielle du robot « statu quo »
  sur la même graine, à 3 ans observés et à 10 ans projetés avec bande, sur :
  - l'économie et les finances publiques : dette, taux de l'OAT, emploi, revenu médian, **taux de
    prélèvements obligatoires** ;
  - la répartition : pauvreté, **inégalités** (un indicateur de dispersion du niveau de vie calculé sur la
    population synthétique, choisi par `data-scientist` et `eco-travail`) ;
  - la politique : **popularité, rejet par segment et intentions de vote projetées** (« projection du
    modèle ») en fin de partie.
- **Révélation du monde caché** (« votre monde avait des multiplicateurs élevés »), graine affichée et
  bouton « rejouer ce monde ». C'est le principal moteur de l'envie de rejouer : le joueur comprend ce qu'il
  aurait pu deviner, et veut l'essayer.

**Limite connue : la défaite est asymétrique au J1.** La seule défaite est financière : elle sanctionne une
trajectoire de dette, alors qu'une politique impopulaire n'a pas de sanction électorale (seulement la rareté
du capital politique et le risque de censure). C'est une limite du périmètre du J1, pas un choix de valeur ;
le bilan politique ci-dessus la rend visible, et elle est levée au J3 avec la présidentielle et les
législatives.

---

## 13. g) Critères de plaisir mesurables pour le J1

Mesures par deux voies : un **questionnaire** court passé aux testeurs (après le tutoriel, à 18 mois, en
fin de partie) et une **télémétrie locale** des tests (journal des commandes déjà tenu pour le rejeu, plus
des horodatages pris par l'interface dans une version de test, écrits dans un fichier local, jamais lus par
le moteur). Seuils `hypothese_de_jeu`, à publier dans `playtest/criteres.yaml` par
`game-designer-equilibrage` **avant** la première campagne.

### Testeurs extérieurs (5 au J1)

| # | Critère | Mesure | Seuil |
| --- | --- | --- | --- |
| P1 | Plaisir global | Note de 0 à 10 en fin de partie | Chaque testeur ≥ 7 (critère de `80-jalons.md`) |
| P2 | Envie de rejouer | « Relanceriez-vous une partie ? » et « Que feriez-vous autrement ? » | ≥ 4 sur 5 oui ; ≥ 3 sur 5 nomment un changement précis de stratégie |
| P3 | Autonomie | Partie finie sans aide ; blocages déclarés | 5 sur 5 finissent ; ≤ 3 blocages par testeur, aucun de plus de 5 minutes |
| P4 | Lisibilité des causes | À trois moments, le testeur explique en ses mots pourquoi un indicateur a bougé ; comparé au canal dominant de la cascade du moteur | ≥ 70 % de bonnes explications ; « Pourquoi ce chiffre ? » atteint en ≤ 3 clics |
| P5 | Coût visible | « Un coût vous a-t-il surpris après coup ? » ; contrôle automatique que toute action coûteuse affiche son bandeau | ≤ 1 surprise par heure de jeu ; 100 % des actions avec bandeau |
| P6 | Surprise juste | « Le pays a réagi autrement que prévu, et je comprends pourquoi » (échelle de 1 à 5) | Médiane ≥ 4 |
| P7 | Rythme | Durées mesurées par sorte de mois | Médiane mois creux 1 à 3 min ; octobre ≤ 20 min ; partie de 3 ans entre 3 h 30 et 5 h 30 |
| P8 | Aucun temps mort | Part des mois sans information nouvelle ni décision possible | ≤ 15 % ; jamais plus de 2 mois consécutifs |
| P9 | Tension sur les ressources | Actions voulues mais impossibles faute de ressource (bandeau rouge consulté puis abandon) | Au moins 1 par année de jeu ; au plus 30 % des actions tentées |
| P10 | Variété des choix | Nœuds débloqués, leviers modifiés | ≥ 5 nœuds par partie ; ≥ 3 leviers différents modifiés par an |
| P11 | Neutralité perçue | « Le jeu favorise-t-il une orientation ? Laquelle ? » | Aucune orientation citée par une majorité ; les réponses ne vont pas toutes dans le même sens |
| P12 | Bilan de fin | « Le bilan comparé à la France tendancielle vous a-t-il appris quelque chose ? » (1 à 5) | Médiane ≥ 4 |

Cinq testeurs ne font pas une statistique : ces seuils servent de signal d'alarme ; un échec sur P1, P2, P3
ou P4 bloque la fin du J1, les autres déclenchent des corrections.

### Robots joueurs (200 parties, mondes cachés variés)

| # | Critère | Seuil indicatif (fixé définitivement par `game-designer-equilibrage`) |
| --- | --- | --- |
| R1 | Aucune stratégie ne domine | Aucune stratégie n'est meilleure que toutes les autres sur tous les indicateurs du bilan dans plus de la moitié des mondes |
| R2 | Chaque voie peut réussir et échouer | Chaque robot de voie atteint ses objectifs dans une part des mondes comprise entre 20 % et 70 %. Les objectifs sont **tirés de la liste commune** des objectifs de lancement (`10-vision-et-jouabilite.md`, conditions de victoire), les mêmes pour toutes les voies, avec des seuils publiés avant la campagne |
| R3 | Le monde caché compte | Pour chaque voie, le résultat varie davantage d'un monde à l'autre que d'une variante de robot à l'autre sur un même monde |
| R4 | Aucune séquence absurde | Aucune séquence ne casse l'économie (invariants comptables verts, aucune variable hors de ses bornes) ; aucune boucle qui fabrique du capital politique |
| R5 | Rareté réelle | Le robot qui veut tout faire est bloqué par une ressource au moins 3 fois par an |
| R6 | Arbre commun utile mais non obligatoire | Le robot sans arbre commun n'est ni dominé partout ni dominant |
| R7 | Statu quo de référence | Le robot « statu quo » sert de ligne de base ; il n'est ni toujours le pire ni toujours le meilleur |

**Clause d'audit.** Un échec de P11, R1, R2 ou R7 déclenche un audit. Si le résultat découle de mécanismes
sourcés, il est documenté et publié, pas corrigé ; l'équilibrage n'ajuste que des échelles communes à toutes
les voies (coûts par rang, délais par rang, échelle de capacité, conversion du rejet prévu), jamais un nœud,
une voie ou une équation.

### Abus à chercher en priorité (`testeur-de-jeu`)

- **Financer par le déficit pour annuler le rejet prévu** : une mesure financée par la dette n'a pas de
  perdant à l'horizon *h*, donc presque pas de coût en capital politique. À tester **dans les deux sens** :
  baisse de prélèvements financée par le déficit, hausse de dépense financée par le déficit. Si l'abus est
  confirmé, la correction passe par le bloc opinion (évaluation du pays, dont la dette, déjà prévue dans
  `30-politique-institutions-partis.md`) ou par l'horizon *h*, au registre, jamais par une surcharge propre à
  un type de mesure.
- Découper une mesure impopulaire en petits textes pour réduire la composante de rejet.
- Retirer puis réadopter une mesure.
- Empiler des nœuds de capacité puis tout lancer en même temps.
- Garder le capital politique au plafond en évitant toute action.

---

## 14. Points de vigilance pour les revues

- **Neutralité** : vocabulaire de chaque nœud et décret, tableau 9.4 et ses écarts publiés, définition unique
  du rejet prévu (6.1), règle de la famille du joueur et de l'Assemblée de départ, réserves (9.3).
- **Econometre** : chaque ligne « Passe par » renvoie à une famille et à un état ; aucun nœud, décret ou crise
  n'a d'effet hors moteur ; les valeurs d'opinion et d'économie vont au registre, pas dans `params/jeu/`.
- **Architecte** : les trois ressources, les nœuds débloqués et les files d'attente vivent dans l'état du
  moteur (sauvegarde, rejeu, empreinte) ; la composante de rejet prévu et les estimations provisoires se
  calculent sur l'ensemble des conseillers, pas sur le monde caché ; le bruit d'estimation a son propre flux
  aléatoire.
- **Institutions-fr** : forme juridique des décrets (D1 à D10), texte budgétaire unique au J1, règle des
  cavaliers, type de texte de SD4 et SD6, décret d'avance et plafonds de la LOLF, conséquences d'une censure
  adoptée, sessions.

---

## 15. Décisions demandées à l'humain

> **Décisions de l'humain du 14 décembre 2026** : 1 acceptée (rythme reporté dans `10-vision-et-jouabilite.md`) ; 2 option légère (tutoriel et première année complète, environ 2 heures, reportée dans `80-jalons.md` ; le rythme de la partie de 3 ans sera testé au J2-J3) ; 3 acceptée (famille choisie, arbres ouverts) ; 4 lecture (a).

1. **Rythme (modifie `10-vision-et-jouabilite.md`, section « Rythme et difficulté »).** Remplacer
   « Un mois de jeu se joue en 1 à 3 minutes ; une partie complète dure 6 à 10 heures » par :
   « Un mois ordinaire se joue en 1 à 3 minutes, un temps fort (saison budgétaire, crise, élection) en 5 à
   20 minutes ; une année de jeu dure 80 à 100 minutes et un mandat complet 6 à 10 heures. »
   Raison : section 5 ; les deux phrases actuelles sont incompatibles sur un mandat de 59 mois.
2. **Ce que « finir une partie » veut dire pour le critère du J1** (`80-jalons.md`). Proposition : la partie
   de 3 ans (4 à 5 heures, en plusieurs séances avec sauvegarde), finie au mois 36 ou à une défaite.
   Alternative plus légère : tutoriel plus première année complète (environ 2 heures). La première
   proposition teste le rythme sur la durée ; la seconde recrute plus facilement des testeurs.
3. **Famille choisie, arbres ouverts au J1** (modifie la phrase « Il choisit une voie politique » de
   `10-vision-et-jouabilite.md`). Au J1, le joueur choisit sa famille politique (qui ne change que les sièges
   du groupe qui le soutient dans une Assemblée de départ fixe, section 6.1) et ses objectifs ; tous les
   arbres sont ouverts ; « voie » désigne un arbre et le robot qui le joue. Raison : avec deux voies
   partielles de 6 nœuds, un verrou appauvrit les choix et imposerait une identité que le jeu ne sait pas
   récompenser autrement que par un bonus, ce qui est exclu. Les ambitions propres à chaque voie arrivent au
   J2 avec les arbres complets.
4. **Études d'évaluation et nœud C1** (écart possible avec `20-modele-economique.md`, Incertitude, point 5,
   qui ouvre les études « en cours de partie » sans condition). Deux lectures :
   - **(a), recommandée** : les études restent ouvertes à tous dès le début, comme le dit la spec ; C1 les
     rend plus rapides et permet d'en mener deux à la fois. Aucune modification de `20-modele-economique.md`.
   - **(b)** : les études sont réservées à C1 ; il faut alors ajouter « après création du bureau
     d'évaluation (arbre commun) » au point 5 de `20-modele-economique.md`.
   Le document est écrit selon (a). Raison de la recommandation : apprendre son monde est au cœur du jeu et
   ne doit pas être caché derrière 8 points de capital politique dès la première partie.

Décisions prises dans le périmètre du directeur de jeu, signalées pour information : capital diplomatique
reporté au J4 (section 6) ; censure adoptée qui n'est pas une défaite au J1 (section 12) ; texte budgétaire
unique au J1 (sous réserve d'`institutions-fr`) ; zones franches reportées (section 9.2).

---

## 16. Suites pour la roadmap du J1

| Agent | Besoin issu de ce document |
| --- | --- |
| `game-designer-systemes` | Traduire les sections 6 à 10 en `content/arbres/`, `content/decrets/`, `params/jeu/` (valeurs de jeu seulement) ; choisir la paire de textes du tutoriel avec `neutralite` ; remplaçant de D10 si sa fiche manque |
| `game-designer-equilibrage` | Publier les seuils de la section 13 dans `playtest/criteres.yaml` avant la première campagne ; n'ajuster que les échelles communes |
| `econometre` | Fiche `JEU-001` (canal jeu : ensemble des conseillers, bruit des estimations provisoires, études) ; nature « monde » au registre pour l'aversion à la perte, l'horizon *h*, la qualité des services, les seuils de mobilisation, la loi des chocs d'énergie |
| `eco-fiscalite` | Fiches : recouvrement (C5, `FIS-`), impôts sur la production comme levier (L4, `FIS-`), règle d'affectation et crédibilité (C7, `FIN-`, avec `eco-macro`), courbe des taux par maturité (D10, `FIN-`) ; asymétrie de répercussion de la TVA dans la fiche TVA (SD1) ; enveloppes de C1 à C4 |
| `eco-travail` | Fiches : recours et indus (C6, `SOC-`), règles de licenciement et indemnisation avec flux d'embauches et de séparations (SD5 et L6, `TRA-`), rémunération par agent (D2) ; formation (SD3), indexation différenciée (SD4) et capitalisation (SD6, avec `eco-macro`) en `prévue` ; indicateur d'inégalités du bilan (avec `data-scientist`) |
| `eco-macro` | Fiches : professions réglementées et marges (L2, `MAC-`), régime des impatriés (L3, `OUV-`), énergie exogène et consommation des ménages (D6 et K2, `MAC-`) ; fonction unique de qualité des services ; bloc régional de production pour une éventuelle reprise des zones franches (après le J1) |
| `eco-comparee` | Cas : Danemark (flexicurité, capitalisation), solidarité à la source, régimes d'impatriés, réformes des professions réglementées |
| `data-scientist` | Pensions individuelles dans la population synthétique (condition de SD4) ; indicateur d'inégalités du bilan |
| `politologue` | Fonction de popularité vers capital politique ; horizon *h* et aversion à la perte au registre ; Assemblée de départ comme hypothèse de scénario sourcée ; fonction de seuil de mobilisation commune à toutes les bases, avec la forme « blocages et manifestations » ; liste des épisodes de calibrage de K3, dont des mobilisations contre des hausses de prélèvements ; réquisition (D9, `POL-`) |
| `institutions-fr` | Points de la section 14, dont la règle de revalorisation du SMIC (D1) et les formes de D3 |
| `institutions-ue` | Plancher du Pilier 2 et taux minimum de la directive TVA comme bornes de leviers dans `rules/ue/` |
| `architecte` | Ressources, nœuds et files d'attente dans l'état du moteur ; flux aléatoire du bruit d'estimation ; télémétrie de test hors moteur |
| `ux-designer` | Bandeau de coût, pauses automatiques, calque « ce qui a bougé ce mois-ci », écran de lancement (famille, écart de coût de ralliement), tutoriel par questions |
| `narrative-designer` | Fragments par sorte de mois (trois titres par mois, avis budgétaires, révélation du monde caché, bilan politique) |
| `manager` | Ordonner les fiches `nouvelle` du J1 en tenant compte de l'écart d'exposition aux réserves (9.4) |
