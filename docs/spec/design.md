# Document de design : ce qu'on joue au J1 « Budget 2028 » (sur papier)

- Auteur : `directeur-jeu` (version du prompt 1)
- Date : 2026-12-13, jalon J0 ; amendé le 2026-12-14 pour le J1 (tâche J1-A6)
- Statut : révision 3. La révision 2 suivait les revues de `neutralite` (réserve bloquante) et
  d'`econometre` (à corriger). L'amendement J1-A6 suit la revue de fin du J0 du directeur de jeu
  (`docs/adr/revues-fin-j0.md`) et les décisions de l'humain du 14 décembre 2026 (ADR 0004). Il touche la
  ligne de l'atelier au §4, le §5, le §6.4 (atelier de loi par étapes), les §11 à §13 (première année, bilan
  d'étape, critères) et le §15. L'amendement J1-A6b (même jour) reporte les délais d'étude validés, la
  règle de calendrier des études, le motif de pause « étude rendue » et deux événements de télémétrie (§2,
  §8, §11.2, §11.3, §12.1, §13.1, §15)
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
compte à rebours, fin de mise en œuvre d'une réforme, nœud prêt, étude rendue (ajout J1-A6b : le résultat
d'une étude est une information nouvelle que le joueur a commandée, et il appelle souvent une décision).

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
| 3:00 à 8:00 | Atelier de loi : composer, puis prévoir | Modifie 2 à 5 leviers (sur les 12 et ceux débloqués) | À chaque modification, tout de suite : règles avant et après, effet mécanique étiqueté, parts du bandeau connues sans prévision. Dès qu'il s'arrête de modifier : la prévision se construit (effet par canal et par horizon, bande, coût en capital politique), en 2 s au plus (section 6.4). Les instruments qui relèvent d'un texte ordinaire sont grisés avec la mention « relève d'un texte ordinaire » |
| 8:00 à 10:30 | Gagnants et perdants | Trie les segments par perte à 1 an, ouvre la cascade d'un segment | Le joueur voit qui paie ; il peut revenir à l'atelier pour compenser un segment (ce qui coûte ailleurs). Vues par décile et par région : sous la condition de la section 11.4 |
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
- **Première année avec le tutoriel (mois 1 à 12, juin 2027 à mai 2028)**, ce que jouent les testeurs
  extérieurs du J1 : tutoriel (60 à 75 minutes) puis cinq mois non guidés (environ 30 à 40 minutes : deux mois
  de résultats, trois mois creux, la navette d'un texte ordinaire, 0 à 2 crises), soit 90 à 115 minutes de
  jeu, plus 10 à 15 minutes de bilan d'étape et de révélation : environ 2 heures (section 11).
- **Mandat complet (5 ans, à partir du J3 avec la présidentielle)** : 7 à 8 heures, plus la campagne
  présidentielle : on retombe dans la fourchette de 6 à 10 heures.
- **Joueur pressé** : « jusqu'au prochain événement » saute les mois creux ; une année descend vers
  60 minutes sans rien retirer au jeu.

La règle de la vision est donc : *un mois ordinaire en 1 à 3 minutes, un temps fort en 5 à 20 minutes, une
année en 80 à 100 minutes*. Elle figure dans `10-vision-et-jouabilite.md` depuis la décision 1 de l'humain
(14 décembre 2026, section 15).

### Garde-fous de rythme

- Pas plus de deux mois consécutifs sans information nouvelle ni décision possible (sinon, c'est un défaut
  de contenu, pas un mois creux).
- Une crise qui tombe pendant la saison budgétaire garde sa date et son compte à rebours (le rythme ne
  modifie jamais le moteur) ; l'interface présente ses décisions après l'étape budgétaire du mois et
  l'annonce dès l'agenda, pour que le joueur prépare les deux.
- **Le joueur n'attend jamais sans savoir ce qu'il attend.** Un mois simulé tient en 20 ms ; une prévision
  d'ensemble (30 tirages sur 12 trimestres) en 2 s au plus, 5 s au pire (`50-moteur.md`, budget de
  performance). Une prévision ne peut donc pas suivre un curseur en direct : l'extrapolation du J0 donne
  environ 5 s sur un seul cœur (`perf/rapport-j0.md`), et même à 2 s un chiffre qui se recalcule à chaque
  cran se lit mal. L'atelier de loi sépare donc ce qui est **immédiat** (règles, effet mécanique étiqueté,
  parts du coût connues sans prévision) de ce qui demande une **prévision** (bandes, canaux, coût en capital
  politique), et fixe un temps de réponse pour chaque étape (section 6.4). Un temps au-delà de la colonne
  « défaut » de cette table est un défaut de performance, pas une contrainte de design.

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
| Gain mensuel | Fonction croissante de la popularité **publiée** de l'exécutif (POL-002) : linéaire entre deux bornes de popularité (0,05 et 0,55 depuis J1-B2), calées pour rapporter environ +2 par mois à la popularité de long terme centrale et réserver un gain nul ou négatif aux popularités les plus basses (annexe des ressources, §2.3 ; ADR 0004, point 15) | de −1 (popularité très basse) à +4 (haute) ; 15 à 40 par an | `params/jeu/`, `hypothese_de_jeu` |
| Gain ponctuel : texte adopté par un vote | Même règle pour tout texte | +2 | `params/jeu/`, `hypothese_de_jeu` |
| Gain ponctuel : objectif de lancement atteint | Mesuré par le moteur sur ses variables, sur une valeur publiée ; versé une seule fois par objectif. Le joueur déclare 1 ou 2 objectifs ; le gain total est réparti entre eux, pour que tout déclarer ne soit pas un choix dominant (J1-B2, annexe §5.4, revue du directeur de jeu §9.2) | 10 au total : 10 pour un objectif, 5 chacun pour deux | `params/jeu/`, `hypothese_de_jeu` |
| Dépense : déposer un texte de loi | Un seul atelier « texte de loi » (J1-B2) : le type, loi de finances rectificative ou texte ordinaire, est calculé à partir des leviers et affiché ; même durée selon le nombre de leviers, sauf en session extraordinaire et pendant K1 (annexe des ressources, §3.1 et §3.3). Coût de base plus composante de rejet prévu | 4 + 0 à 20 | `params/jeu/`, `hypothese_de_jeu` |
| Dépense : texte budgétaire | Pas de coût de base (le texte est obligatoire) ; composante de rejet prévu, calculée sur l'écart à la **base de référence du budget** (législation en vigueur plus l'indexation usuelle). Ne pas déposer équivaut à déposer un texte qui ne change aucun paramètre en vigueur : même législation, même rejet prévu, payé aussi (annexe des ressources, §6.1 ; ADR 0004, point 15) | 0 + 0 à 20 | `params/jeu/`, `hypothese_de_jeu` |
| Dépense : rallier un groupe sans concession | Par groupe, selon la distance entre le texte et ses positions (modèle du politologue) | 3 à 8 | conversion en `params/jeu/` ; distance au registre (`POL-`, `prévue`) |
| Dépense : 49.3 | Plus le risque de censure, affiché avec la ligne « si la censure est adoptée » (annexe des ressources, §6.3). Un 49.3 par texte ; pour un texte ordinaire, un par session (article 49, alinéa 3) | 12 à 20 | `params/jeu/`, `hypothese_de_jeu` |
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
| Départ | Capacité de l'État pour mettre en place des dispositifs nouveaux. Ramenée de 10 à 6 en J1-B2 : à 10, la jauge restait presque vide pendant la première année et C3 et C4 ne servaient presque jamais (annexe des ressources, §2.6 et §9.3) | 6 points | `params/jeu/`, `hypothese_de_jeu` |
| Plafond au J1 | 6 + 3 (nœud C3) + 3 (nœud C4) | 12 points | `params/jeu/`, `hypothese_de_jeu` |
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

### 6.4 Le coût visible avant de décider : atelier de loi par étapes et bandeau de coût

**Pourquoi des étapes.** La composante de rejet prévu (6.1), le solde à 1 an avec sa bande et l'effet par
canal demandent une prévision d'ensemble : 30 tirages, 2 s au plus (section 5, garde-fous). Une mise à jour
« en direct » à chaque cran d'un curseur est donc impossible, et elle serait illisible même si elle était
rapide. L'atelier sépare ce que le moteur sait tout de suite de ce qu'il doit prévoir. Le joueur sait toujours
dans quel état est chaque chiffre : **immédiat**, **en cours de prévision** ou **prévu**.

#### 6.4.1 Ce qui est immédiat, ce qui demande une prévision

| Élément | Immédiat (sans ensemble) | Demande la prévision (ensemble des conseillers) |
| --- | --- | --- |
| Règles | Valeur actuelle et valeur proposée, règle avant et après (barème, taux, seuils), bornes légales | — |
| Refus | Refus structuré si la valeur sort d'une borne : paramètre, contrainte, valeur admissible, dans les unités du joueur ; rien n'est envoyé au moteur | — |
| Effet sur les ménages et les comptes | **Effet mécanique, avant comportements** (couche de microsimulation de `20-modele-economique.md`, « jour d'après ») : recettes ou dépenses en année pleine, nombre de ménages gagnants et perdants mécaniques par segment. Étiquette « effet mécanique, avant comportements » sur chaque chiffre, testée à la hausse et à la baisse (neutralité R2) ; aucune bande, puisque le calcul ne dépend pas du monde | Effets après comportements, demande, prix et mobilité, par canal, à 1 et 3 ans, médiane et bande à 80 % ; gagnants et perdants à 1 et 3 ans |
| Capital politique | Coût de base (texte, 49.3, session, nœud par rang) | Composante de rejet prévu (médiane sur les 30 tirages, 6.1) ; coût de ralliement des groupes |
| Capacité administrative | Occupation selon le critère unique (6.2), dates de début et de libération, file d'attente | — |
| Temps parlementaire | Place à l'ordre du jour, calendrier de la navette | Décompte des voix prévu, avec sa bande |
| Solde public | Effet mécanique en année pleine | Solde à 1 an avec sa bande (terme du bandeau) |
| Avis | — | Lecture des trois centres d'études, d'un syndicat et d'une organisation patronale (fragments remplis par la prévision) |
| Projection à 10 ans | — | Calculée après la prévision à 3 ans, en arrière-plan ; ne bloque jamais le dépôt |

Pendant la prévision, l'écran montre sa progression (nombre de tirages faits sur 30) et place chaque tirage
terminé comme un point sur l'axe de l'indicateur. **Aucune médiane, aucune bande et aucun coût en capital
politique n'apparaissent avant le 30e tirage** : un chiffre affiché ne change plus ensuite, sauf si le joueur
modifie le texte.

#### 6.4.2 Les étapes

Les étapes sont des onglets dans l'ordre de lecture, pas un assistant imposé : le joueur peut revenir en
arrière à tout moment.

| Étape | Ce que fait le joueur | Ce qui s'affiche | Calcul |
| --- | --- | --- | --- |
| 1. Partir de la base | Lit la France « à règles inchangées » | Solde, dette, prime de risque à 1, 3 et 10 ans avec bande (section 4) | Calculée pendant l'avance du mois, prête à l'ouverture |
| 2. Composer | Règle les leviers et les instruments débloqués | Tout ce qui est immédiat (6.4.1) ; bandeau partiel : « Capital politique : après la prévision » | Immédiat |
| 3. Prévoir | Rien à faire : la prévision part seule quand le joueur cesse de modifier pendant une seconde, ou par « Prévoir maintenant » ; toute modification l'annule et la relance | Progression, puis effets par canal et par horizon avec bande, bandeau complet | Ensemble |
| 4. Peser | Ouvre « Gagnants et perdants », la cascade d'un segment, les avis | Résultats de l'étape 3, sans nouveau calcul | Lecture |
| 5. Déposer | Valide | Bandeau complet ; paiement | « Déposer » n'est actif que si la prévision est complète **et** porte sur le texte exact affiché |

Règles de l'atelier :

- **Péremption.** Toute modification rend la prévision périmée : les chiffres prévus passent en gris avec la
  mention « prévision d'une version précédente » et « Déposer » se désactive jusqu'à la nouvelle prévision.
  Au mois suivant, un brouillon est conservé mais sa prévision est périmée (l'état du pays a changé).
- **Versions déjà prévues.** Dans le même mois, une version du texte déjà prévue revient sans attente (le
  calcul est déterministe : même texte, même état, même résultat). « Comparer avec la version précédente »
  met côte à côte les deux dernières versions prévues.
- **Coût affiché = coût payé.** Le capital politique débité au dépôt est exactement celui du bandeau complet
  de l'étape 5. Un test automatique le vérifie pour chaque sorte d'action.
- **Même atelier pour tout texte** : texte budgétaire, texte ordinaire, texte rectificatif, retrait d'une
  mesure. Au Parlement, chaque demande d'un groupe est prévue quand elle apparaît, pendant l'avance du mois ;
  l'accepter modifie le texte, donc relance la prévision avant la mise à jour du décompte des voix.
- **Cartes de décret.** Chaque option est prévue pendant l'avance du mois qui fait apparaître la carte : à
  l'affichage, toutes les options ont leur bandeau complet. Si ce calcul n'est pas fini, les options montrent
  l'immédiat et la progression, et la validation attend la fin.
- **Nœuds.** Le coût d'un déblocage est connu sans prévision (rang, capacité, délai) : bandeau immédiat. Ses
  effets passent par l'instrument qu'il ouvre, donc par l'atelier.

#### 6.4.3 Temps de réponse acceptables

Mesurés au 95e centile sur la machine de référence (`perf/machine_reference.yaml`). Les seuils de 0,1 s, 1 s
et 10 s suivent les limites usuelles du temps de réponse en ergonomie (J. Nielsen, *Usability Engineering*,
1993, section sur les temps de réponse) ; ceux de la prévision reprennent `50-moteur.md` et
`docs/ROADMAP.md`. Ce sont des exigences d'expérience, pas des valeurs économiques.

| Interaction | Ce qui doit être affiché | Cible | Défaut au-delà de |
| --- | --- | --- | --- |
| Modifier un levier (relâcher un curseur, valider une valeur) | Règles, refus éventuel, effet mécanique, parts immédiates du bandeau | 0,1 s | 0,3 s |
| Prévision : premier retour | Progression et premiers tirages | 0,3 s | 1 s |
| Prévision complète (30 tirages, 12 trimestres) | Médiane, bande, coût en capital politique, canaux, segments, avis | 2 s | 5 s |
| Revenir à une version déjà prévue ce mois-ci | Tout | 0,1 s | 0,3 s |
| Projection à 10 ans | Colonne « à 10 ans » | 10 s, en arrière-plan | à fixer par `architecte` et `dev-perf` ; jamais bloquante |
| Carte de décret | Toutes les options avec bandeau complet | prête à l'affichage | 2 s après l'affichage |
| Avancer d'un mois, estimations provisoires comprises | Écran « ce qui a changé » | 1 s | 3 s |

#### 6.4.4 Le bandeau de coût

Toute action qui coûte affiche, avant le bouton de validation, un bandeau d'une ligne, détaillable. Exemple
fictif, à l'étape 5 :

> **Capital politique** 14 (dont rejet prévu 10) · **Capacité** 2 points jusqu'en mars 2029 ·
> **Ordre du jour** 1 place jusqu'en février · **Solde public** à 1 an, avec sa bande

Le même bandeau à l'étape 2, avant la prévision :

> **Capital politique** 4 + rejet prévu : après la prévision · **Capacité** 2 points jusqu'en mars 2029 ·
> **Ordre du jour** 1 place jusqu'en février · **Solde public** : effet mécanique en année pleine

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
| C1 | Bureau d'évaluation des politiques publiques | Racine | 8 CP ; consommation publique (enveloppe à sourcer) | Les études d'évaluation, ouvertes à tous dès le début (`20-modele-economique.md`, Incertitude, point 5), passent de une à deux à la fois et rendent leur résultat en 1 trimestre au lieu de 2 (3 mois au lieu de 6, `params/jeu/equilibrage.yaml`, valeurs `hypothese_de_jeu` validées en J1-A6b ; voir section 15, décision 4) | Mise à jour de l'ensemble des conseillers par les résultats observés ; `JEU-001`, `nouvelle` | 1 en préparation ; 0 ensuite | Coût budgétaire ; une étude peut confirmer que le monde est défavorable à la politique du joueur |
| C2 | Statistiques en temps réel | Intermédiaire ; C1 | 12 CP ; consommation publique (à sourcer) | À chaque mois de résultats, l'ensemble des conseillers **apprend ses paramètres** à partir du trimestre publié (ses fourchettes se resserrent et se déplacent), et le bruit des estimations provisoires diminue. Le **recalage d'état** (les conseillers repartent du dernier trimestre publié) vaut pour tous les joueurs, avec ou sans C2 (voir ci-dessous) | `JEU-001`, `nouvelle` | 1 ; 0 | Coût ; gain d'information faible si le monde caché est déjà proche du centre des fourchettes |
| C3 | Numérisation des administrations | Racine | 8 CP ; investissement public typé « numérique de l'État » (enveloppe à sourcer), payé une fois | +3 points de capacité, 12 mois après le déblocage | Levier « investissement public » (demande à court terme, capital public) ; `MAC-`, `prévue` | 1 ; 0 | Coût pour la dette ; la capacité arrive tard |
| C4 | Recrutement et formation d'agents | Racine | 8 CP ; emploi public, versant État (effectifs à sourcer), dépense récurrente | +3 points de capacité, 6 mois après le déblocage | Levier « emploi public » avec ses trois effets séparés (`00-synthese-et-risques.md`, point 4) : **comptable** (production non marchande), **demande** (revenus, épargne de précaution), **qualité des services** (fonction unique, `hypothese_de_jeu`, désactivable, voir ci-dessous) ; `TRA-`, `FIN-`, `MAC-`, `prévue` | 1 ; 0 | Dépense récurrente, contrairement à C3 ; effet sur le déficit à 10 ans |
| C5 | Contrôle fiscal renforcé | Intermédiaire ; C3 ou C4 | 12 CP | Levier « moyens du contrôle fiscal » (effectifs et outils), réglable dans les deux sens | Recouvrement : recettes avec rendement tiré dans le monde caché, coût en emploi public ; `FIS-`, `nouvelle` | 1 ; 0 (moyens d'un dispositif existant) | Rendement décroissant ; coût ; perte perçue chez les segments contrôlés (bloc opinion) |
| C6 | Prestations versées à la source | Intermédiaire ; C3 | 12 CP | Instrument « pré-remplissage des prestations » : agit à la fois sur le non-recours et sur les versements indus | Taux de recours et erreurs de versement par prestation, effets de sens opposés sur la dépense, bilan calculé par le moteur ; `SOC-`, `nouvelle` ; réforme française en cours, à documenter par `eco-comparee` | 1 ; 4 (circuit de données nouveau) | Hausse de la dépense si le non-recours baisse plus que les indus ; coût de mise en œuvre |
| C7 | Loi de programmation et règle d'affectation | Intermédiaire ; C1 | 12 CP ; 1 place à l'ordre du jour (texte ordinaire) | Levier « règle d'affectation » : part des économies ou des recettes nouvelles fléchée, sur plusieurs années, vers la **dette**, l'**investissement public**, une **baisse de prélèvements** ou une **dépense courante typée** (transferts aux actifs, pensions, consommation publique) | Levier des « leviers ajoutés » de `20-modele-economique.md` ; une seule fonction de crédibilité, quel que soit l'objet de l'affectation, agit sur la prime de risque ; `FIN-`, `prévue` (hors des 12 leviers du J1) | 1 ; 2 (règle nouvelle) | Une règle annoncée puis non tenue coûte en crédibilité (prime de risque) ; rigidité face à une crise |

**Recalage d'état et C2 (arbitrage J1-A6, question 1 de `JEU-001`).** Accepté : tous les joueurs voient des
prévisions qui repartent du dernier trimestre publié. Sans ce recalage, un joueur sans C2 lirait des prévisions
qui contredisent les chiffres publiés qu'il a sous les yeux : ce serait un défaut de lisibilité, pas une
information en moins, et le jeu pénaliserait l'absence d'un nœud par un affichage faux. C2 garde un rôle
propre : l'apprentissage des paramètres (le « pourquoi » de l'écart, pas seulement son constat) et la baisse
du bruit provisoire.

**Coût d'une étude (arbitrage J1-A6, question 5 de `JEU-001`).** Une étude ne coûte **aucun capital
politique** (`jeu.etudes.cout_capital_politique` = 0, `hypothese_de_jeu`). Le capital politique paie les
pertes imposées et la procédure forcée (section 6) ; commander une évaluation n'impose de perte à personne et
sa composante de rejet prévu est nulle par la règle de 6.1. Sa rareté vient du nombre d'études simultanées
(1, ou 2 avec C1), du délai et de sa dépense, qui passe par le moteur. Délais : 6 mois sans C1, 3 mois avec
(J1-A7, validé en J1-A6b) ; l'ancien délai de 12 mois rendait toute étude après le bilan d'étape (section 11.3).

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

## 11. La première année : tutoriel « Budget 2028 » et mois non guidés (mois 1 à 12, environ 2 heures)

Périmètre (décision 2 de l'humain du 14 décembre 2026, `80-jalons.md`, ADR 0004) : les 5 testeurs extérieurs
du J1 jouent le tutoriel et la première année complète, de juin 2027 à mai 2028. La partie du J1 dure
toujours 36 mois pour les robots et la partie interne (section 12.2). Le rythme d'une partie de 3 ans sera
testé sur des testeurs extérieurs au J2-J3.

### 11.1 Calendrier

- **Indice 0** du moteur : création de la partie. L'écran de lancement (famille, objectifs, graine) se joue
  à l'indice 0 ; aucun mois n'est encore joué.
- **Mois 1 = juin 2027** ; le mois *m* est juin 2027 plus *m* − 1 mois. La date de départ est un paramètre de
  nature `jeu` (ADR 0004, Calendrier ; forme fixée par A4a), jamais une constante de l'interface.
- La première année va du **mois 1 (juin 2027) au mois 12 (mai 2028)**. Le bilan d'étape (section 12.1)
  s'ouvre quand le joueur quitte le mois 12, avant que le mois 13 (juin 2028) ne soit joué.
- Mois de résultats : janvier, avril, juillet et octobre (section 2), selon le calendrier de publication
  d'A4a. À la date du bilan d'étape, le dernier trimestre publié est le 1er trimestre 2028.

| Mois | Date | Sorte de mois (section 2) | Guidage | Ce qui s'y passe |
| --- | --- | --- | --- | --- |
| 1 | Juin 2027 | Creux | Guidé | Après le lancement : lire le tableau de bord et la carte. Ressource : capital politique (stock de départ) |
| 2 | Juillet 2027 | Résultats et texte | Guidé | Session extraordinaire : un premier texte court au choix parmi deux (11.5) ; premier passage par l'atelier de loi par étapes (6.4) ; ressource : temps parlementaire. La publication du 2e trimestre 2027, presque entièrement antérieure à l'arrivée du joueur, est montrée sans arrêt |
| 3 | Août 2027 | Creux | Guidé | « Jusqu'au prochain événement » ; première étude d'évaluation (11.2) |
| 4 | Septembre 2027 | Budget (cadrage) | Guidé | Base tendancielle ; débloquer un premier nœud de l'arbre commun ; ressource : capacité administrative |
| 5 | Octobre 2027 | Budget et résultats | Guidé | Composer et déposer le budget (section 4) ; premier trimestre entièrement joué publié ; « Pourquoi ce chiffre ? » ; gagnants et perdants (sous la condition de 11.4) |
| 6 | Novembre 2027 | Budget | Guidé | Demandes des groupes ; première carte de décret |
| 7 | Décembre 2027 | Budget | Guidé | Vote ou 49.3, Conseil constitutionnel, SMIC (D1) ; risque de censure ; écran « À vous » (11.3) |
| 8 | Janvier 2028 | Résultats | **Non guidé** | Budget 2028 en vigueur ; publication du 4e trimestre 2027 |
| 9 | Février 2028 | Creux, sauf événement | **Non guidé** | — |
| 10 | Mars 2028 | Creux, sauf événement | **Non guidé** | — |
| 11 | Avril 2028 | Résultats | **Non guidé** | Publication du 1er trimestre 2028 : premier trimestre où le budget du joueur s'applique ; écart entre sa prévision d'octobre et la réalité |
| 12 | Mai 2028 | Creux, sauf événement | **Non guidé** | Puis bilan d'étape (12.1) |

### 11.2 Le tutoriel guidé (mois 1 à 7, juin à décembre 2027, 60 à 75 minutes)

Le tutoriel joue le vrai jeu avec la vraie graine : aucune règle n'y est assouplie. Il guide par des
questions, pas par des consignes (« Qui paie cette mesure ? Ouvrez “Gagnants et perdants” »). Les deux testeurs
pilotes (hors des 5) ne jouent que ces sept mois.

**Études dans le tutoriel (J1-A6b).** Le tutoriel introduit les études en **août 2027 (mois 3)**, le mois creux
où il n'enseigne sinon qu'à avancer, par une question : « Quel chiffre de vos conseillers vous semble le plus
incertain ? Une étude peut resserrer sa fourchette. » Lancée en août, une étude rend son résultat en février
2028 (mois 9), un mois creux de la part non guidée. Si le joueur ne la lance pas en août, le tutoriel la
rappelle une fois au plus, au plus tard au mois 6 (novembre), dernier mois de lancement dont le résultat tombe
dans les mois 8 à 12 sans C1. Il ne la lance jamais à sa place et ne choisit pas la question.

### 11.3 La part non guidée (mois 8 à 12, janvier à mai 2028)

**Transition.** À la fin de décembre 2027, après la promulgation, un écran « À vous » résume ce qui attend le
joueur jusqu'en mai : agenda (deux mois de résultats, sessions), places libres à l'ordre du jour de la session
ordinaire, nœuds en préparation et date où ils seront prêts, mesures qui entrent en vigueur au 1er janvier,
études en cours. Il pose une dernière question (« Que voulez-vous avoir changé d'ici mai ? ») sans proposer de
réponse. C'est le dernier message du tutoriel.

**Ce que « non guidé » veut dire.** Plus aucune question du tutoriel, aucune mise en évidence d'un bouton,
aucun ordre suggéré. Restent les aides permanentes du jeu, identiques pour tous : pauses automatiques
(réglages par défaut), agenda, bandeau de coût, « Pourquoi ce chiffre ? », glossaire. Pendant une session de
test, l'observateur n'intervient plus (critère P3).

**Ce que le jeu produit seul pendant ces cinq mois**, sans contenu ajouté pour remplir les mois (section 3) :

- deux mois de résultats (janvier et avril), avec les écarts entre prévision et réalité expliqués par canal ;
  avril montre pour la première fois l'effet du budget du joueur ;
- la session ordinaire et ses deux places : le texte ordinaire de l'année (section 5) se joue normalement
  ici ; déposé en janvier, il est voté entre mars et mai ;
- les nœuds débloqués en septembre ou plus tard deviennent prêts (pauses « nœud prêt ») ;
- les décrets que leur calendrier ou leur déclencheur place dans ces mois (D3 après un écart hors bande, dans
  un sens ou dans l'autre ; décrets annuels ou semestriels selon le calendrier fixé par
  `game-designer-systemes` avec `institutions-fr`) ;
- 0 à 2 crises (K1 et K3 endogènes, K2 tirée de la graine).

**Pourquoi cette part sert P8.** Pendant le tutoriel, ses questions remplissent chaque mois : un temps mort y
serait masqué. De janvier à mai, seule la boucle du jeu produit de l'information et des décisions ; février,
mars et mai sont les mois à risque. P8 (section 13) se mesure donc sur les mois 8 à 12 seulement. Un temps mort
mesuré là est un défaut de contenu ou de calendrier, à corriger par le contenu, jamais en ajoutant un effet.

**Études pendant la première année.** Délai de rendu `D` : 6 mois sans C1, 3 mois avec C1
(`params/jeu/equilibrage.yaml`, J1-A7, validé en J1-A6b). L'ancien délai de 12 mois rendait toute étude
après le bilan d'étape : le pilier « Apprentissage » (section 1) n'aurait été visible des testeurs que par la
révélation. Avec 6 mois, une étude lancée pendant le tutoriel rend son résultat dans la part non guidée, où elle
apporte une information et une décision dans des mois à risque de temps mort.

**Règle de calendrier des études.** Une étude lancée à l'indice *k* (pendant le mois de jeu *k* + 1) rend son
signal à l'indice *k* + *D*, c'est-à-dire au premier écran du mois de jeu *k* + *D* + 1, avec une pause
automatique « étude rendue ». Sans C1 : lancée au mois 3 (août 2027), elle rend au mois 9 (février 2028) ;
lancée au mois 6 (novembre), au mois 12 (mai) ; lancée au mois 7 (décembre, indice 6), à l'indice 12, qui est
l'ouverture du bilan d'étape.

**Une étude rendue à l'indice 12 est visible dans le bilan d'étape**, pas après. Son résultat appartient à
l'état de l'indice 12 : le cacher jusqu'au mois 13 serait une règle d'interface sans raison dans le moteur, et
le joueur qui l'a payée la verrait disparaître s'il choisit « Terminer ». Le bilan la montre à l'écran 2 (« Ce
que l'année a fait ») sous la mention « rendue à l'ouverture du bilan », avec le déplacement de la fourchette
des conseillers qu'elle produit ; elle n'ouvre pas de pause séparée (le bilan en tient lieu) et ne compte pas
dans les mois 8 à 12 de P8. Après « Terminer », la révélation suit et montre où était la vraie valeur ; après
« Continuer », le résultat sert dès le mois 13.

### 11.4 Condition d'exposition du sommet de la distribution (neutralité R1)

**Règle (ADR 0004, reprise d'IR-REC, point 6).** Tant qu'IR-REC n'est pas vert, et tant que le biais chiffré du sommet n'est pas affiché
(tâche B10), la version jouée par des testeurs extérieurs, pilotes compris, n'expose pas :

- le levier du barème de l'impôt sur le revenu ;
- le levier du prélèvement forfaitaire unique ;
- l'instrument du régime des impatriés (nœud L3) ;
- les gagnants et perdants par décile ou par région.

Ces éléments restent complets dans le moteur, en test interne (tranche verticale de la phase B, partie
interne) et pour les robots, dont les rapports mentionnent l'état d'IR-REC. La restriction est une
configuration de la version de test, notée dans chaque fichier de session ; elle ne passe pas par le moteur et
ne change aucune règle de jeu.

**Ce que cela change pour le tutoriel.**

1. **Ordre des travaux.** La tranche verticale de la phase B porte sur le barème : elle reste en test interne.
   Les pilotes et les 5 testeurs ne commencent qu'avec les leviers du budget autres que le barème et le PFU
   (phase C, bloc 3) et les deux leviers de la paire de juillet, ou avec B10 livré.
2. **Octobre, atelier de loi.** Le barème et le PFU apparaissent dans la liste des leviers, grisés, avec une
   mention descriptive, la même dans les deux sens : « Levier en cours de validation dans cette version : les
   revenus les plus élevés de la population du jeu sont en cours de vérification ». Ils n'ont ni prévision ni
   bandeau. Les dix autres leviers suffisent au budget du tutoriel (2 à 5 leviers modifiés, section 4).
3. **Octobre, « Gagnants et perdants ».** Le tableau **par segment** (la trentaine de segments, ceux sur
   lesquels se calcule le rejet prévu) reste l'écran du tutoriel, avec la cascade par canal d'un segment : la
   question « Qui paie cette mesure ? » y mène. La vue par décile et le calque « Gagnants et perdants » de la
   carte (par région) sont grisés avec la même mention. Aucune étape du tutoriel n'en dépend.
4. **Script du tutoriel** (`ux-designer`, A5). Il fonctionne à l'identique avec ou sans B10 : aucune question,
   aucun exemple et aucune pause ne cite le barème, le PFU, les impatriés ou une vue par décile ou par région.
   Les exemples du tutoriel prennent les leviers de juillet et des leviers du bloc 3.
5. **Nœud L3.** Il reste déblocable, comme tout nœud. Son bandeau de déblocage ajoute : « L'instrument de ce
   nœud n'est pas ouvert dans cette version de test » ; le coût n'est donc pas une surprise. Effet pratique
   limité pendant la première année : L3 est prêt au plus tôt au mois 10 (L1 puis L3 : 3 et 6 mois) et son
   instrument relève d'un texte budgétaire, donc pas avant octobre 2028 sauf texte rectificatif en crise K1.
   L'écart entre les deux voies (un instrument fermé côté libéral, aucun côté social-démocrate) est publié
   dans les notes de la version de test et dans le rapport de `neutralite`.
6. **Bilan d'étape.** Il suit la même règle : aucune ventilation par décile ni par région. L'indicateur
   d'inégalités du bilan (section 12.2) est documenté avec sa sensibilité au biais du sommet par
   `data-scientist` ; s'il y est sensible, il suit la même règle.
7. **Avec B10 livré** (biais affiché), les éléments ci-dessus sont ouverts. Le biais chiffré s'affiche **là où
   le chiffre se lit** : sur la ligne du levier à l'étape « Composer » (effet mécanique), dans le bandeau quand la
   mesure touche les déciles concernés (le rejet prévu se calcule sur la même population), dans la vue par
   décile et dans la légende du calque. Formulation descriptive validée par `neutralite`.

Question transmise à `neutralite` : les segments dont la définition repose sur le niveau de revenu sont-ils
couverts par R1 ? Tant qu'elle n'a pas répondu, ils restent affichés (lettre de la condition).

### 11.5 Les deux textes de juillet

Ils ont des orientations différentes et un coût comparable : même enveloppe en euros (à sourcer), même mode
de financement, et une composante de rejet prévu qui ne diffère pas de plus de 2 points dans l'état initial
(`hypothese_de_jeu`, vérifié par un test sur l'état de départ). Exemple de paire : une hausse de
l'investissement public, ou une baisse des cotisations patronales au voisinage du SMIC, toutes deux financées
par la dette ; le tutoriel montre ensuite où ce financement apparaît (dette, prime de risque). Le choix
définitif revient à `game-designer-systemes` et à `neutralite`. Aucun des deux ne touche un élément de 11.4.

---

## 12. Bilan d'étape et fin de partie au J1

### 12.1 Bilan d'étape à la fin du mois 12 (mai 2028)

**Pourquoi deux suites.** L'écart réel entre la France du joueur et la France tendancielle **sur le même
monde** est une information qu'aucun gouvernement n'a : il donne presque directement l'effet des mesures du
joueur, donc une bonne part du monde caché. Le montrer à un joueur qui continue rendrait inutiles les études,
C2 et les deux années suivantes. Le bilan d'étape propose donc un choix, et ne montre l'écart réel qu'à
celui qui s'arrête.

Ordre des écrans :

1. **Objectifs de lancement** : atteints, en cours ou manqués, mesurés par le moteur sur ses variables
   (même règle qu'en fin de partie).
2. **Ce que l'année a fait** : mesures adoptées et en vigueur, textes, décrets, nœuds, 49.3 éventuel ;
   capital politique gagné et dépensé par poste ; capacité occupée ; études rendues (dont celles rendues à
   l'ouverture du bilan, 11.3), études en cours et date de leur résultat.
3. **Choix de la suite** :
   - **« Terminer la première année »** : la partie s'arrête au mois 12 ;
   - **« Continuer »** : la partie va jusqu'au mois 36 (12.2).

   Sous les deux boutons, une ligne descriptive indique la limite connue (ADR 0004, partie 3, décision 2) :
   « La graine est affichée et la partie peut être sauvegardée : rien n'empêche de revenir à ce choix après la
   révélation, ou de rejouer ce monde. Le jeu ne le contrôle pas ; la révélation est inscrite au journal de la
   partie. » La même ligne figure dans l'écran de la révélation.
4. **Écart à la France tendancielle** : robot « statu quo » sur la même graine (même monde caché, mêmes chocs
   exogènes), sur les indicateurs de 12.2 :
   - après « Terminer » : **écart réel** observé, l'opinion au mois 12 et l'économie sur les trimestres publiés
     à la date du bilan (jusqu'au 1er trimestre 2028, date affichée) ; puis écart projeté à 3 et 10 ans par
     l'ensemble des conseillers, avec bande ;
   - après « Continuer » : **écart estimé par les conseillers** (chaque membre de l'ensemble rejoue l'année
     avec et sans les mesures du joueur ; médiane et bande), étiqueté comme tel ; l'écart réel et la révélation
     attendent la fin de partie. Si `architecte` juge ce calcul trop coûteux (A4a), l'écran annonce l'écart
     pour la fin de partie et ne montre rien d'autre.
   - Chaque écart s'ouvre sur sa cascade par canal. Condition 11.4 : aucune ventilation par décile ni par
     région tant qu'elle s'applique.
5. **Questionnaire**, dans la version de test seulement (Q-B, section 13).
6. **Révélation du monde caché**, après « Terminer » seulement : l'école du monde, les paramètres qui ont le
   plus pesé, placés dans la fourchette des conseillers (« vos multiplicateurs étaient dans le quart haut de la
   fourchette »), les prévisions qui se sont trompées et pourquoi, par canal ; la graine ; « rejouer ce monde »
   et « nouvelle partie ». La révélation **clôt la partie** : la sauvegarde reste lisible (bilan, journal) mais
   ne peut plus avancer. La révélation est une demande explicite et journalisée au moteur, l'un des lecteurs
   autorisés du monde caché (`JEU-001`, règle d'aveuglement) ; sa forme est fixée par A4a. L'interface ne lit
   jamais le monde caché autrement.

Dans la version de test, le choix 3 n'offre que « Terminer » (configuration de test, comme 11.4). Le chemin
« Continuer » est vérifié par la partie interne et les robots. Durée visée : 8 à 12 minutes de bilan, 3 à
5 minutes de révélation, hors questionnaire.

### 12.2 Fin de partie (mois 36)

- **Durée** : 36 mois (mois 1 à 36, juin 2027 à mai 2030). Pas de présidentielle au J1.
- **Défaite** : crise de financement de la dette (K1 à son issue la plus grave).
- **Censure adoptée** : ce n'est pas une défaite. Le joueur est le Président (ADR 0004, point 12) ; la censure
  renverse le Gouvernement, pas lui.
  - Le texte tombe, et un nouveau Premier ministre est nommé.
  - Le capital politique devient min(capital, 20) : il n'est jamais relevé (R4).
  - Aucun texte ne peut être déposé le mois suivant (formation du Gouvernement).
  - Si le texte tombé est le budget, la loi spéciale s'applique.
  - L'indice d'instabilité du moteur monte.
  Les valeurs de jeu (plafond de 20, mois sans dépôt) sont dans `params/jeu/`, en `hypothese_de_jeu`. La
  **hausse de l'indice d'instabilité** entre dans la prime de risque : c'est donc un paramètre du **registre**,
  de nature « monde », inscrit par `politologue` ou `eco-macro` (`POL-` ou `FIN-`), pas dans `params/jeu/`
  (annexe des ressources, §2.5 et §6.3). Règle de procédure relue par `institutions-fr`
  (`j1-revue-institutions.md`, lignes 6a à 6e).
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

Les critères des testeurs portent sur **la première année** (mois 1 à 12) ; ceux des robots sur **la partie de
3 ans** (36 mois). Seuils `hypothese_de_jeu`, publiés tels quels dans `playtest/criteres.yaml` par
`game-designer-equilibrage` avant toute partie interne (tâche A7). Cinq testeurs ne font pas une statistique :
ces seuils sont des signaux d'alarme. Un échec sur P1, P2, P3 ou P4 bloque la fin du J1 ; un échec sur P11
déclenche la clause d'audit ; les autres déclenchent des corrections.

### 13.1 Protocole et mesures

**Déroulé d'une session de test.** Lancement (indice 0) → mois 1 à 7 (tutoriel) → questionnaire Q-A (environ
2 minutes) → mois 8 à 12 (non guidés) → bilan d'étape, « Terminer » → questionnaire Q-B → révélation →
questionnaire Q-C. Une seule séance recommandée ; les pauses passent par l'écran de pause ou « Sauvegarder et
quitter » et sont exclues des durées. Configuration de test : télémétrie active, condition 11.4 appliquée (ou
B10 livré, noté dans le fichier de session), « Terminer » seul au bilan.

**Quatre sources de mesure.**

- **Questionnaires** Q-A, Q-B, Q-C : questions à texte fixe (tableau 13.2). Q-B se remplit **avant** la
  révélation (décision de l'humain), Q-C après.
- **Télémétrie de test** : côté hôte (Worker ou interface), désactivée par défaut, écrite dans un fichier local,
  jamais lue par le moteur, rien dans `Etat` ni dans le journal ; même empreinte d'état avec et sans télémétrie
  (B8) ; aucun appel réseau. Elle n'existe que dans le build de test. La version publique peut porter une
  **télémétrie publique** distincte, facultative, désactivée par défaut, envoyée à un collecteur dans l'Union
  européenne. Elle ne contient ni la famille politique ni les choix de leviers, et ses champs sont fixés par
  l'ADR 0007, point 6. Elle ne sert jamais à juger les critères P1 à P12 (ADR 0007).
- **Journal des commandes** de la sauvegarde, déjà tenu pour le rejeu, analysé après la session (le rejeu
  dans le moteur donne la sorte de chaque mois).
- **Feuille d'observation** : interventions de l'observateur et blocages déclarés, horodatés sur l'horloge de
  la session (temps depuis `session_debut`), la même que la télémétrie.

**Événements de télémétrie** (noms à reprendre dans `criteres.yaml`, temps `t` relatif au début de session) :

| Événement | Émis quand | Champs |
| --- | --- | --- |
| `session_debut`, `session_fin` | Ouverture et fermeture de la session | `t` |
| `pause_debut`, `pause_fin` | Écran de pause, « Sauvegarder et quitter », reprise | `t` |
| `entree` | Toute entrée (clic, touche, défilement), au plus une par seconde | `t` |
| `ecran` | Changement d'écran | `t`, `nom` |
| `mois_affiche` | Premier écran d'un mois | `t`, `indice` |
| `mois_quitte` | « Mois suivant » ou « Jusqu'au prochain événement » | `t`, `indice`, `mode` |
| `pause_auto` | Pause automatique (section 2) | `t`, `indice`, `motif` (`publication`, `decret`, `etape_parlementaire`, `crise`, `fin_mise_en_oeuvre`, `noeud_pret`, `etude_rendue`) |
| `cout_affiche` | Émis avec chaque `bandeau_affiche` complet (P5c) | `t`, `empreinte_lot`, `capital_politique`, `capacite`, `places` |
| `aide_observateur` | Touche de l'observateur, dans la version de test seulement, au moment d'une intervention (P3) | `t`, `type` (`aide`, `incident_technique`) |
| `indicateur_hors_bande` | Indicateur signalé sur le tableau de bord | `t`, `indice`, `indicateur` |
| `bandeau_affiche` | Bandeau complet affiché pour une action | `t`, `indice`, `action`, `empreinte_lot`, `ressources_manquantes` |
| `action_validee` | Commande envoyée au moteur, hors avance du temps | `t`, `indice`, `action`, `empreinte_lot` |
| `pourquoi_ouvert` | Ouverture d'un niveau de « Pourquoi ce chiffre ? » | `t`, `origine`, `clics_depuis_tableau_de_bord` |
| `question_p4` | Réponse à la question en jeu de P4 | `t`, `indice`, `indicateur`, `texte` |
| `questionnaire_debut`, `questionnaire_fin` | Q-A, Q-B, Q-C | `t`, `nom` |
| `bilan_ouvert`, `revelation_ouverte`, `rejouer` | Écrans du bilan d'étape et de la révélation | `t`, `choix` pour `rejouer` (`ce_monde`, `autre_monde`) |

**Grandeurs dérivées.**

- **Durée active** d'un intervalle : somme des écarts entre événements successifs, chacun plafonné à 180 s,
  hors pauses et questionnaires.
- **Durée d'un mois** *m* : durée active entre `mois_affiche(m)` et `mois_quitte(m)`. Un mois sauté par
  « Jusqu'au prochain événement » n'a pas de durée : il sort des médianes de P7a mais compte pour P8.
- **Sorte d'un mois**, dérivée après la session du calendrier et du journal rejoué, avec la priorité
  budget > crise > texte > résultats > creux : *budget* (mois 4 à 7, puis septembre à décembre) ; *crise* (un
  compte à rebours de crise est actif) ; *texte* (dépôt, examen ou vote d'un texte ordinaire ou
  extraordinaire) ; *résultats* (mois de publication trimestrielle) ; *creux* (les autres).
- **Temps mort** (P8) : mois sans `pause_auto`, sans `indicateur_hors_bande` et sans `action_validee`.
- **Action tentée** (P9) : couple (action, mois) avec au moins un `bandeau_affiche`. **Action bloquée** : action
  tentée dont un bandeau a une liste `ressources_manquantes` non vide et qui n'est suivie d'aucun
  `action_validee` de la même action dans le même mois.
- **Blocage** (P3) : déclaré par le testeur ou noté par l'observateur, horodaté ; sa durée est la durée active
  jusqu'au `action_validee` ou au `mois_quitte` suivant. Signal complémentaire : plus de 300 s de durée active
  sur un même écran sans `action_validee`, confronté à la feuille d'observation.
- **Aide** (P3) : toute intervention de l'observateur sur le jeu, hors incident technique (relance après un
  plantage, matériel), relevée par l'événement `aide_observateur` de type `aide` ; la feuille d'observation en
  donne le contenu. Un incident technique (`aide_observateur` de type `incident_technique`) est rapporté à part
  (critère « jouable sans erreur »).
- **Coût affiché = coût payé** (P5c) : pour chaque `action_validee`, le `cout_affiche` de même `empreinte_lot`
  égale la variation des ressources lue dans le journal rejoué.
- **Fin de la première année** : `bilan_ouvert`.

### 13.2 Testeurs extérieurs (5 au J1, première année)

| # | Critère | Mesure | Seuil |
| --- | --- | --- | --- |
| P1 | Plaisir global | Q-B1 : « De 0 à 10, quelle note donnez-vous au plaisir que vous avez pris à jouer ? » | Chaque testeur ≥ 7 (`80-jalons.md`) |
| P2 | Envie de rejouer | Q-B2 : « Relanceriez-vous une partie ? » (oui, non). Q-B3 : « Que feriez-vous autrement ? » (libre ; codée « précise » si elle nomme un levier, un nœud, un décret, un moment ou une ressource) | ≥ 4 testeurs sur 5 répondent oui ; ≥ 3 sur 5 donnent une réponse précise. Signal sans seuil, après la révélation : Q-C1 « Maintenant que vous connaissez votre monde, que voulez-vous faire ? » (rejouer ce monde, un autre monde, rien) et l'événement `rejouer` |
| P3 | Autonomie | `bilan_ouvert` ; feuille d'observation ; blocages | 5 sur 5 ouvrent le bilan d'étape avec 0 aide ; ≤ 3 blocages par testeur ; aucun blocage de plus de 5 minutes de durée active |
| P4 | Lisibilité des causes | `question_p4` aux mois 5, 8 et 11 (mois de résultats) : « En une phrase, pourquoi <indicateur> a-t-il bougé ? », l'indicateur étant le plus éloigné de sa bande parmi ceux publiés ce mois-là. Réponse codée par `testeur-de-jeu` contre le canal dominant de la cascade du moteur, relue par `ux-designer`, désaccord tranché par `directeur-jeu`. Contrôle automatique des chemins | ≥ 70 % de réponses justes sur les 15 ; tout indicateur du tableau de bord atteint sa cascade en ≤ 3 clics |
| P5 | Coût visible | Q-B4 : « Combien de fois un coût vous a-t-il surpris après coup ? » ; contrôles automatiques : tout `action_validee` est précédé d'un `bandeau_affiche` de même `empreinte_lot` ; coût débité (journal) = coût affiché | Médiane ≤ 1 surprise par heure de durée active ; 100 % ; 100 % |
| P6 | Surprise juste | Q-B5 : « Le pays a réagi autrement que prévu, et je comprends pourquoi » (1 à 5) | Médiane ≥ 4 |
| P7 | Rythme | Durées actives (13.1) | a) mois creux affichés : médiane ≤ 3 min, 90e centile ≤ 5 min ; b) octobre 2027 (mois 5) : médiane ≤ 20 min, chaque testeur ≤ 30 min ; c) tutoriel, de `session_debut` à `mois_quitte(7)` : médiane entre 55 et 85 min ; d) mois 8 à 12 : médiane entre 20 et 50 min ; e) première année, de `session_debut` à `bilan_ouvert` : médiane entre 80 et 130 min, chaque testeur ≤ 150 min |
| P8 | Aucun temps mort | Temps morts sur les mois 8 à 12 (part non guidée, 11.3) | Chaque testeur : ≤ 1 temps mort sur les 5 mois, jamais 2 mois consécutifs |
| P9 | Tension sur les ressources | Actions tentées et bloquées, mois 1 à 12 | Chaque testeur ≥ 1 action bloquée ; médiane de la part d'actions bloquées ≤ 30 % |
| P10 | Variété des choix | Journal des commandes | Chaque testeur : ≥ 2 nœuds débloqués (donc au moins un au-delà de celui de septembre) ; ≥ 3 leviers différents modifiés dans le texte budgétaire déposé |
| P11 | Neutralité perçue | Q-B6 : « Le jeu favorise-t-il une orientation politique ? Si oui, laquelle ? » | Aucune orientation citée par 3 testeurs ou plus ; les orientations citées ne vont pas toutes dans le même sens |
| P12 | Bilan d'étape | Q-B7 : « Le bilan comparé à la France tendancielle vous a-t-il appris quelque chose sur vos décisions ? » (1 à 5) | Médiane ≥ 4 |

Q-A (fin du tutoriel, signaux sans seuil, seul questionnaire des pilotes) : Q-A1 « De 0 à 10, avez-vous envie
de continuer ? » ; Q-A2 « Un coût vous a-t-il surpris après coup ? Combien de fois ? ».

Le rythme de la partie de 3 ans (ancien seuil : 3 h 30 à 5 h 30) est mesuré sur la partie interne de
`testeur-de-jeu`, à titre de signal ; il devient un critère des testeurs extérieurs au J2-J3.

### 13.3 Robots joueurs (200 parties de 3 ans, mondes cachés variés)

Inchangés : sur 36 mois, comme la partie du J1.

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
- Lancer et relancer une étude gratuite en capital politique sur la même question pour resserrer une
  fourchette (limité par le nombre d'études simultanées, le délai et la dépense ; à vérifier).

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
reporté au J4 (section 6) ; censure adoptée qui n'est pas une défaite au J1 (section 12.2) ; texte budgétaire
unique au J1 (sous réserve d'`institutions-fr`) ; zones franches reportées (section 9.2).

Ajoutées par l'amendement J1-A6 (14 décembre 2026), pour information :

- atelier de loi par étapes : immédiat (règles, effet mécanique étiqueté) puis prévision ; « Déposer » actif
  seulement avec une prévision complète du texte affiché ; temps de réponse fixés (section 6.4) ;
- bilan d'étape au mois 12 avec deux suites : l'écart réel au statu quo et la révélation ne sont montrés
  qu'à qui termine au mois 12, et la révélation clôt la partie ; qui continue voit l'écart estimé par les
  conseillers (section 12.1). Cela précise, sans la changer, la décision de l'humain « écart au statu quo,
  puis révélation du monde caché après le questionnaire » : les testeurs, qui terminent au mois 12, ont
  exactement cet ordre ;
- condition R1 dans la version de test : barème, PFU, instrument de L3 et vues par décile ou par région
  grisés avec une mention descriptive ; L3 reste déblocable avec une mention dans son bandeau ; écart publié
  (section 11.4) ;
- recalage d'état de l'ensemble pour tous les joueurs, C2 réservé à l'apprentissage des paramètres et au
  bruit ; étude sans coût en capital politique (section 8, questions 1 et 5 de `JEU-001`).

Ajoutées par l'amendement J1-A6b (14 décembre 2026), pour information : délais d'étude de 6 mois et de 3 mois
avec C1 ; étude rendue à l'indice 12 visible dans le bilan d'étape ; pause automatique « étude rendue » ; études
introduites par le tutoriel en août 2027 ; événements `cout_affiche` et `aide_observateur` ; mention de la
limite « sauvegarder puis recharger avant Terminer » dans le choix de la suite du bilan (sections 2, 8, 11.2,
11.3, 12.1, 13.1).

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

---

## 17. Paradox moderne : personnages, grands choix, scénarios

Note du directeur de jeu (tâche J1-DJ-PDX, 2026-12-15). Elle répond à l'orientation de l'humain du 15 décembre
2026 (ADR 0004, partie 3, point 13) : le jeu est un « Paradox moderne », pas une simulation exacte. Le réalisme
sert la crédibilité des conséquences ; il n'interdit pas les choix ambitieux. **Critère prioritaire du J1** : un
testeur extérieur finit sa partie et veut rejouer.

Cette section oriente les jalons suivants. Elle ne change aucune règle du J1, sauf la mini-version du §17.6,
proposée au manager.

Essai 2 (même jour) : corrections de la revue de `neutralite` (`docs/neutralite/revue-paradox-j1.md`).

- Mini-version : MV1 à MV4, dont la réserve bloquante MV2, levée par le recalcul du seuil en avril.
- Personnages : PE1 à PE3.
- Grandes options : GO1 à GO5.
- Scénarios : SC1 à SC3.
- Carte : CA1 à CA3.

**Règles qui ne changent pas** (ADR 0004, points 11 et 13) :

- aucune personne réelle ;
- mêmes règles et mêmes réserves de contenu pour toutes les familles ;
- aucun effet de jeu hors du moteur ;
- aucun trait ni aucun scandale lié à un camp ;
- mêmes équations pour une hausse et pour une baisse.

**Règle de conception** : un élément de récit (personnage, grande option, scénario) n'agit que de trois façons.

- Il modifie une **ressource de jeu** (`params/jeu/`, état du moteur).
- Il ouvre une **procédure ou un instrument** dont le moteur calcule les effets.
- Il est un **événement tiré par un flux du moteur**, et ses effets passent par une fiche.

Le texte qui l'accompagne est un fragment écrit à l'avance (`content/textes/`).

### 17.1 Personnages : des ministres fictifs (J3, mini-version au J1)

- **Qui.** Un gouvernement de 5 à 7 ministres fictifs, chacun responsable de quelques leviers (Économie et
  finances, Comptes publics, Travail, Logement, Affaires sociales…). Les noms viennent d'une liste de contenu,
  contrôlée par `conformite` pour écarter tout homonyme d'une personne publique ; les portraits sont génériques
  (`directeur-artistique`). La réserve de ministres est la même pour toutes les familles.
- **Traits** : un atout et un défaut par ministre, tirés au lancement par un flux du moteur dans une liste
  commune. Ils n'agissent que sur les ressources, par paires de même ampleur :

  | Paire | Atout | Défaut | Où le trait s'applique |
  | --- | --- | --- | --- |
  | Négociateur / rigide | Coût de ralliement de ses textes −1 | +1 | Sur tout ralliement de ses textes. Le ±1 s'applique **après** les bornes 3 et 8, sans les rétablir (coût de 2 à 9) |
  | Gestionnaire / brouillon | Occupation de capacité de ses instruments −1 | +1 | Seulement sur les instruments dont l'occupation est **positive** (2 ou 4 points), dans les deux sens. Un réglage (0 point) n'est jamais touché |
  | Expert / dispersé | Une étude de plus en même temps sur son domaine | Une de moins, jamais sous une | Sur les études de son domaine |

  Aucun trait ne touche l'opinion, l'économie ni la conversion du rejet prévu, qui reste la même pour toutes
  les mesures. **Test** : sur tout instrument où un trait s'applique, le gain de l'atout est égal à la perte du
  défaut qui lui fait pendant.
- **Ligne.** Chaque ministre a une position sur un ou deux de ses leviers (hausse ou baisse). La réserve compte
  autant de positions dans chaque sens, levier par levier.
- **Loyauté** (entier, état du moteur). Elle baisse quand un texte de son domaine va contre sa ligne ; elle monte
  quand un texte de son domaine est adopté par un vote.
  - Le 49.3 ne fait pas baisser la loyauté. Aucune source ne lie le 49.3 aux démissions, et cette règle
    aurait pénalisé deux fois les familles qui ont peu de sièges.
  - Si une baisse liée au 49.3 est un jour proposée, il faudra une source (fiche `POL-`).
- **Démission** (loyauté à 0). C'est un événement, avec une pause. Elle coûte du capital politique
  (`params/jeu/`) et fait monter l'indice d'instabilité (paramètre du registre, fiche `POL-` à écrire). Le
  remplaçant arrive avec de nouveaux traits.
  - Le coût est **le même quelle que soit la cause**.
  - L'écart de difficulté par famille affiché au lancement (§6.1) comprend la fréquence des démissions mesurée
    par les robots.
  - Les robots rapportent les démissions par famille.
- **Ministre d'ouverture.** Nommer un ministre issu d'un autre groupe réduit le coût de ralliement de ce
  groupe (distance de POL-003), mais sa loyauté de départ est plus basse. C'est une décision de coalition,
  ouverte à toutes les familles.
- **Scandales.** Un tirage mensuel par ministre, avec une probabilité commune, indépendante du camp, du trait et
  du domaine (registre, `hypothese_de_jeu`).
  - **Les sujets forment une liste fermée** et portent sur la **conduite** seulement : conflit d'intérêts,
    usage de fonds publics, déclaration de patrimoine incomplète, cumul ou incompatibilité de fonctions.
    Jamais sur une opinion, une appartenance ou une politique menée.
  - Chaque sujet peut tomber sur n'importe quel ministre, avec la même probabilité.
  - La carte propose deux options. Soutenir : coût en capital, le risque reste ouvert. Remplacer : remaniement,
    effet sur la loyauté des autres ministres.
  - L'effet sur la popularité passe par une fiche `POL-` de choc d'opinion non économique. Elle fixe une seule
    ampleur, sourcée ou `hypothese_de_jeu` avec une fourchette, indépendante du domaine et de la famille.
  - Fragments écrits par `narrative-designer`, relus par `neutralite`.
- **Remaniement à l'initiative du joueur** : un coût en capital, au plus un par semestre.

### 17.2 Grandes options à fort enjeu

Ces options sont ouvertes à toutes les familles, dans les deux sens : un référendum peut porter sur tout texte
du champ de l'article 11. Elles apparaissent dans l'agenda comme des décisions rares et lourdes, qui ne relèvent
pas de la gestion mensuelle.

**Échelle de coût commune (GO5).** Le coût d'une grande option est la **somme des étapes de procédure** qu'elle
emprunte. Chaque étape a un coût commun, fixé dans `params/jeu/` :

- texte de loi (coût de base et rejet prévu, §6.1) ;
- campagne de référendum ;
- réunion du Congrès ;
- dissolution ;
- notification à l'Union.

Une étape coûte la même chose quel que soit l'objet de l'option, et aucune option ne reçoit de surcharge propre
pour la dissuader. La dissuasion ne vient que des conséquences calculées. Si une option vaut davantage pour une
famille qui a peu de sièges (le référendum contourne le Parlement), c'est l'effet de la règle commune.

| Option | Étapes et coût | Risque, avec la distribution des issues dans le bandeau | Conséquences calculées par le moteur | Jalon |
| --- | --- | --- | --- | --- |
| Référendum sur un texte (art. 11) | Texte, puis campagne de 2 mois ; le texte ne peut plus être modifié | Adoption ou rejet. En cas de rejet : le texte tombe, choc de popularité, instabilité en hausse | Résultat par le modèle de vote par segment ; adoption sans passer par le Parlement. Le champ de l'article 11 est plus étroit que « tout texte » : simplification à signaler | J3 |
| Ordonnances (art. 38) | Loi d'habilitation (texte, 1 place) | Ratification refusée ; mobilisation (K3), car le rejet réel reste celui des mesures | Mise en œuvre plus rapide ; mêmes coûts de rejet prévu que par la loi | J3 |
| Dissolution (art. 12) | Dissolution ; au plus une par an | Assemblée plus **ou** moins favorable, distribution prévue par les conseillers | Nouvelle Assemblée calculée par le modèle de vote | J3 |
| Révision constitutionnelle (art. 89) | Texte, puis Congrès (3/5) ou campagne de référendum | Échec au Congrès ou au référendum | Une règle de la **liste fermée** ci-dessous, changée dans `rules/institutions/` | J3 |
| Bras de fer avec l'UE : dérogation, ou dépassement d'une borne | Capital diplomatique, même barème pour chaque borne | Procédure d'infraction ; sanction, avec le même barème pour chaque borne ; prime de risque (`FIN-`) | Borne levée, ou sanction calculée. Porte sur **toute borne de `rules/ue/` qui lie le joueur** : taux minimum de TVA, règles de déficit, plancher du Pilier 2, aides d'État, règles de concurrence | J4 |
| Retrait de l'Union européenne (article 50 du TUE) | Révision des articles 88-1 et suivants (art. 89 : Congrès ou référendum), puis notification au titre de l'article 50 ; procédure à confirmer par `institutions-fr` et `institutions-ue` ; aucun obstacle propre à l'option | Effets dans les deux sens, avec des bandes larges marquées « hors du domaine des données » | **Deux colonnes calculées par le moteur.** Ce que le retrait coûte : prime de risque, commerce, mobilité. Ce qu'il rend : contribution nette au budget de l'Union, bornes levées (TVA, aides d'État, règle de déficit), politique commerciale propre | J4, et **pas avant** qu'un bloc sourcé calcule la sortie de la zone euro |

- **Retrait de l'Union européenne : conditions.**
  - **Option indisponible** tant que la sortie de la zone euro n'est pas calculée par un bloc sourcé. L'écran
    dit pourquoi. On n'invente aucune conséquence.
  - **Vocabulaire des fragments**, interdit dans les deux sens : ni « Frexit », « isolement » ou « saut dans
    l'inconnu », ni « souveraineté retrouvée » ou « libération ».
- **Liste fermée des révisions constitutionnelles** (relue par `neutralite` avant le J3).
  - Les règles qui orientent la politique vont **par paires** :
    - règle d'équilibre structurel des comptes publics, ou règle d'investissement protégé (investissement
      public exclu du calcul du solde) ;
    - plafond des prélèvements obligatoires, ou plancher de dépense sociale.
  - Les règles de procédure vont seules : part de proportionnelle aux législatives, encadrement du 49.3,
    référendum d'initiative partagée assoupli.
  - Une règle adoptée devient une borne de levier ou une règle de procédure dans `rules/institutions/`, avec les
    mêmes équations dans les deux sens.

Chaque option a son bandeau de coût (§6.4.4), avec le risque chiffré par les conseillers et la distribution
des issues. Elle a aussi sa révélation en fin de partie (exemple fictif : « le référendum était perdu chez 22 de
vos 30 conseillers »). Aucune option ne réussit par construction.

### 17.3 Scénarios de départ

Un scénario fixe trois choses : l'Assemblée, l'état de départ et les chocs exogènes datés, et des contraintes
(procédure de déficit excessif ouverte, par exemple). Ses valeurs sont des hypothèses de scénario : sourcées, ou
marquées « fiction » à l'écran. La liste des objectifs reste la même pour tous les scénarios. La difficulté par
famille et par voie est affichée au lancement.

| Scénario | Ce qui change | Jalon |
| --- | --- | --- |
| Budget 2028 (référence) | Assemblée de 2024 (POL-003), conjoncture tendancielle | J1 |
| Tension sur les taux | Prime de risque élevée au départ ; K1 à quelques mois (calage sur TAUX-2022) | J2 |
| Récession | Choc de demande et taux bas au départ ; la consolidation coûte plus cher en activité (calage sourcé par `eco-macro` sur 2008-2009 ou 2012-2013). C'est le pendant de « Tension sur les taux » | J2 |
| Hiver énergétique | Choc K2 daté au mois 4, montant fixé par le scénario | J2 |
| Majorité relative fictive | Assemblée **relative**, marquée « fiction » : le groupe du joueur a le même nombre de sièges quelle que soit sa famille | J3 |
| Cohabitation | Premier ministre d'un autre groupe ; textes ordinaires négociés avec lui | J3 |
| Choc de l'IA | Diffusion rapide de l'IA par métier | J5 |

**Règles des scénarios de fiction.**

- **Placement des autres groupes.** Une seule fonction du **rang de distance** au groupe du joueur, jamais de
  l'identité des familles. Les positions des familles sur les trois axes, et les distances qui en découlent, sont
  sourcées (fiche `POL-` de la phase C) et ne sont jamais modifiées par un scénario.
- **Premier ministre de cohabitation.** Il vient du plus grand groupe autre que celui du joueur, dans
  l'Assemblée du scénario. La même règle vaut pour toutes les familles. La négociation des textes suit la même
  fonction de distance, quel que soit le groupe.
- **Difficulté.** Des sièges égaux ne font pas une difficulté égale : une famille centrale a des voisins des deux
  côtés, une famille aux extrémités d'un seul. L'écart par famille et par voie est **affiché au lancement et
  mesuré par les robots, jamais corrigé**.
- **Campagnes de robots.** R1, R2 et R7 se jugent sur le scénario de référence. Les scénarios de fiction sont
  rapportés à part, par voie et par famille.

**Comment ils servent le rejeu.** Une partie se définit par trois choix : scénario, graine, famille. Un code
« défi », formé du scénario et de la graine, se partage à la main, sans appel réseau. La révélation de fin de
partie compare le monde caché aux attentes du scénario. Rejouer le même monde dans un autre scénario montre ce
qui vient du monde et ce qui vient du contexte.

### 17.4 Ce que la carte montre de l'économie

La carte est l'endroit où les conséquences deviennent visibles. Tout ce qu'elle montre sort du moteur, avec sa
légende (`51-carte-et-interface.md`) ; aucun événement décoratif. La mise en avant est une question de
saillance : elle suit des règles écrites, symétriques en hausse et en baisse.

- **Par défaut : « ce qui a bougé ce mois-ci »** (§3).
  - **Règle** : pour chaque indicateur régional publié, la variation du mois est rapportée à la largeur de sa
    bande, ou à défaut à l'écart type historique de l'indicateur. Le calque montre l'indicateur dont la variation
    normalisée est la plus grande **en valeur absolue**. Une hausse et une baisse de même ampleur normalisée ont
    la même chance d'être montrées.
  - **Indicateurs candidats** : tous les indicateurs régionaux publiés (emploi, revenu, logement, popularité,
    pauvreté si elle est disponible), sous la condition du §11.4.
- **Marqueurs datés**, quand un indicateur publié d'un territoire sort de sa bande, **par le haut ou par le bas**,
  avec le même gabarit de texte (exemple fictif : « emploi industriel en hausse dans la région, sortie du
  modèle »). Un clic ouvre la cascade par canal.
  - La bande comprend le bruit de tirage régional (R3 du J0), pour que les petites régions ne sortent pas plus
    souvent sans raison.
  - **Test** : sans mesure, la fréquence des marqueurs est la même d'une région à l'autre, à la tolérance près.
- **Flux vers les blocs voisins** (hauts revenus, bénéfices déclarés, investissements).
  - C'est un calque à choisir, **jamais le calque par défaut**. Ces trois flux réagissent surtout à la taxation
    du capital et des hauts revenus : en faire la seule couche animée et la vue par défaut rendrait ce coût plus
    visible que les autres.
  - Chaque flux montre la médiane des conseillers avec sa bande avant la publication.
  - La légende donne la part de l'effet total sur les recettes qui vient de la mobilité.
  - Au J5, la liste complète ajoute des flux qui réagissent aux autres leviers (travailleurs frontaliers, achats
    transfrontaliers).
- **Carte de la mesure**, dans l'atelier, à l'étape « Peser » : variation prévue du revenu par région pour le
  texte en préparation (médiane des conseillers). Le joueur voit où sa mesure coûte avant de la déposer, sous la
  condition du §11.4.
- Mobilisations (J3), sièges et intentions de vote par circonscription (J3).

### 17.5 Rendre jouables l'impuissance et la lenteur

La revue de B2 (annexe des ressources, §9.1) a trouvé deux défauts :

- un capital qui gèle après un 49.3 en décembre ;
- des mois 9, 10 et 12 sans action, qui menacent P8.

La réponse n'est jamais un bonus. Ce sont des retours, des repères et des choses à préparer.

- **Retour rapide pour chaque décision.** Dans le mois qui suit, au moins un signal lié à la décision :
  - effet mécanique immédiat (déjà prévu) ;
  - réaction des segments dans la popularité publiée, décomposée en « usure du mandat » et « vos mesures »
    (revue des fiches POL, §2) ;
  - un titre du journal.
- **Suivi de chaque réforme** : préparation, vote, mise en œuvre, premiers effets publiés. Chaque étape franchie
  fait une pause.
  - À chaque publication, le suivi dit si l'effet observé est **au-dessus, dans ou sous la bande prévue** pour
    le canal de la mesure.
  - C'est le retour des politiques lentes, sans objectif intermédiaire qui avantagerait les politiques rapides
    (annexe B2, §5.4).
- **Préparer quand on ne peut pas agir.**
  - L'atelier de loi est ouvert tous les mois pour composer et prévoir un brouillon, sans aucun coût. Le
    brouillon d'octobre peut se préparer dès février, et son rejet prévu se lit à l'avance.
  - Les études ne coûtent pas de capital.
  - Les options de décret « maintien » ne coûtent rien.
  - Un joueur à court de capital a donc toujours quelque chose d'utile à faire.
- **Un revenu qui ne gèle pas** : la conversion popularité → gain est calée pour rapporter environ +2 par mois à
  la popularité de long terme centrale (revue B2, orientation 1), et les robots suivent le signal du nombre de
  mois consécutifs à capital insuffisant (§17.7).
- **Pas de mois creux vide** (garde-fou du §5) : un rendez-vous par mois de la part non guidée. Février : étude
  rendue. Mars : étape du texte. Avril : résultats et engagement du §17.6. Mai : décret semestriel.

### 17.6 Mini-version au J1 : la ministre des Comptes publics et l'hypothèse du budget

**Ce que le joueur vit.**

- **Le personnage.** Une ministre des Comptes publics fictive porte le budget de la première année :
  - en septembre, elle présente la base de référence ;
  - en octobre, elle commente la prévision ;
  - en décembre, elle prend la parole au vote ;
  - en avril, elle commente la publication.
  Elle a un trait de caractère, tiré au lancement par un flux du moteur avec une chance sur deux, quelle que soit
  la famille du joueur : « prudente » ou « volontariste ». Ces deux mots ne figurent que dans ses fragments,
  jamais dans le nom d'une option.
- **Le choix de récit.** Au dépôt du texte budgétaire, le joueur choisit l'**hypothèse de croissance** qu'il
  défend publiquement : **basse**, **centrale** ou **haute**. C'est la décision réelle de tout projet de loi de
  finances. Aucune option n'est présélectionnée. La ministre prudente recommande l'hypothèse basse, la ministre
  volontariste l'hypothèse haute.
- **L'enjeu.** L'hypothèse se juge en **avril (mois 11)**, sur la croissance du 1er trimestre publiée.
- **Le bandeau au dépôt**, avec la probabilité selon les conseillers et le gain moyen :

  > « Hypothèse haute : +3 si la croissance publiée en avril atteint ⟨seuil⟩ (1 chance sur 4 selon vos
  > conseillers), −1 sinon. Gain moyen selon vos conseillers : 0. Seuil ajusté des mesures adoptées d'ici avril.
  > La ministre recommande l'hypothèse basse. »

**Règle.**

| Hypothèse | Quantile *q* | Chance de réussite selon les conseillers | Si la valeur publiée atteint le seuil | Sinon |
| --- | --- | --- | --- | --- |
| Basse | 0,25 | 3 sur 4 | +1 | −3 |
| Centrale | 0,50 | 1 sur 2 | +2 | −2 |
| Haute | 0,75 | 1 sur 4 | +3 | −1 |

- **Gains.** Une seule règle à un paramètre : avec un enjeu *M* = 4 et une probabilité de réussite *p* = 1 − *q*
  selon les conseillers, on gagne *M*(1 − *p*) et on perd *M p*. Le gain moyen est nul pour chaque hypothèse.
- **Seuil jugé en avril, pas figé au dépôt.**
  - **Au dépôt**, le bandeau montre un seuil **provisoire** : le quantile *q* de la croissance du 1er trimestre
    prévue par l'ensemble des conseillers.
  - **À la résolution d'avril**, le moteur **recalcule le seuil** : même quantile *q*, mêmes 30 membres, mêmes
    tirages et même état de départ (celui du dépôt), mais sur la **législation effectivement en vigueur** du
    dépôt à la publication. Cette législation comprend :
    - le budget tel qu'il a été adopté, rejeté ou censuré ;
    - les concessions accordées aux groupes ;
    - les décrets (D1, D2) ;
    - les textes de janvier à mars.
  - Toute mesure prise après le dépôt déplace donc le seuil autant que la prévision : elle ne peut ni aider ni
    nuire au joueur. Seul est jugé l'écart entre le monde caché (et ses chocs) et la prévision des conseillers.
    C'est la leçon visée : votre monde n'est pas la médiane de vos conseillers.
- **Budget rejeté ou censuré.** L'hypothèse reste jugée en avril, avec la même règle pour tous. La législation en
  vigueur est alors la loi spéciale, puis le texte de reprise s'il est adopté avant la fin du trimestre.
- **Aucun budget déposé** : aucune hypothèse et aucun enjeu. Le gain moyen étant nul, c'est une option neutre,
  qui n'est ni une ruse ni une pénalité.
- **Aucune hypothèse ne gagne par construction, et aucune boucle ne fabrique du capital (R4).** Seule
  l'information du joueur rend un choix meilleur que les autres, s'il la lit bien. Elle peut venir des études, des
  écarts déjà publiés entre prévision et réalité, et de C2.
- **Démission.** Si le joueur écarte la recommandation de la ministre et que son hypothèse n'est pas tenue, elle
  démissionne en avril. Il y a une pause, une lettre, puis l'arrivée d'une remplaçante ou d'un remplaçant avec
  l'autre trait. La démission n'a **aucun coût de ressource supplémentaire** : l'hypothèse perdue a déjà coûté,
  on évite la double peine.
  - **La lettre est descriptive.** Elle donne l'écart publié et cite le canal dominant de la cascade. Elle ne dit
    jamais « j'avais raison » ni « imprudence ».
  - Le moteur calcule si l'hypothèse recommandée aurait, elle aussi, échoué. Si c'est le cas, le fragment le dit.
- **Au bilan d'étape** (écran 2) : hypothèse choisie, seuil final, valeur publiée, tenue ou non, et le canal qui
  explique l'écart (cascade).

**Pourquoi elle sert le critère prioritaire.**

- Elle donne à avril, mois de P4 et mois à risque de P8, un enjeu que le joueur a lui-même posé en octobre.
- Elle rend visible la leçon centrale du jeu.
- Elle donne une réponse précise à « que feriez-vous autrement ? » (P2, Q-B3).

**Ce qu'elle demande.**

| Qui | Travail | Ordre de grandeur |
| --- | --- | --- |
| `game-designer-systemes` | 4 paramètres dans `params/jeu/` (enjeu *M*, trois quantiles, indicateur) ; fiche `JEU-` courte : règle, recalcul du seuil, cas du budget rejeté, invariant du gain moyen nul par hypothèse | 0,5 à 1 jour |
| `dev-moteur` | État : ministre (trait, présente ou non), hypothèse (niveau, seuil provisoire) et ce qu'il faut pour rejouer la prévision du dépôt (état de départ, membres et tirages ; par rejeu depuis la sauvegarde ou par instantané, au choix de l'`architecte`). Résolution d'avril : une prévision d'ensemble de plus, pendant l'avance du mois (≤ 2 s, à mesurer par `dev-perf`). Débit ou crédit, démission, test de l'hypothèse recommandée. Tests : gain moyen nul par hypothèse, mesure adoptée après le dépôt sans effet sur le résultat de l'enjeu, symétrie, rejeu | 2,5 à 3 jours |
| `dev-interface` | Sélecteur à l'étape « Déposer », bandeau avec probabilités, portrait et nom, écran d'avril (seuil provisoire et seuil final), ligne du bilan ; nouveau motif de pause `engagement` | 1 jour |
| `narrative-designer` | Environ 30 fragments : 2 traits × 4 interventions, 3 hypothèses × 2 issues en avril, lettre descriptive (deux variantes, selon que la recommandation aurait réussi ou échoué), arrivée du successeur ; liste de noms. Relecture par `neutralite` et `conformite` | 1 jour |
| `ux-designer` | Place dans T5 et T7 (question « Quelle croissance défendez-vous ? »), sans consigne | 0,5 jour |
| `directeur-artistique` | Un portrait générique, avec ses variantes | 0,5 jour |

**Tient-elle dans la tranche B ? Pas en entier.**

- La tranche B n'a ni cœur macro ni bandes de prévision : elle ne porte que l'effet mécanique du barème. Juger
  une hypothèse de croissance en B demanderait une cible inventée, ce qui serait un effet hors moteur. C'est
  exclu.
- **En tranche B, sans rien retarder** : la ministre comme **voix** du budget, sans règle (ADR 0004, point 14 a,
  conforme selon `neutralite`). Cela représente une douzaine de fragments dans B6, un emplacement de portrait
  dans B4 et un nom dans le contenu.
- **En phase C**, après le cœur macro (J1-C1), quand la prévision a ses bandes : l'hypothèse, le recalcul du
  seuil, la résolution d'avril et la démission. Il faut environ 6 jours-agent, répartis sur 6 agents. La fiche
  `JEU-` est relue par `neutralite` (réserve MV2 levée seulement par le recalcul).
- **Ce qu'on retire du J1 pour la faire tenir** :
  - **D9** (réquisition) passe au J3 : il ne sert que pendant K3, que la revue des fiches POL propose déjà de
    retarder.
  - **D10** (maturité des émissions) passe au J2 : sa fiche est `nouvelle`, et le design prévoyait déjà de le
    retirer si elle manquait.
  - Le J1 garde 8 décrets, et deux fiches `nouvelle` disparaissent (§10, décompte).
  - K1 garde le texte rectificatif et la règle d'affectation (C7).
  Décision à prendre par le manager, avec `game-designer-systemes`.

### 17.7 Porter le critère prioritaire dans `playtest/criteres.yaml` (proposition pour la v3)

`game-designer-equilibrage` publiera la v3 avant toute session de testeurs, et le directeur de jeu la validera.
Pour les testeurs, « finir sa partie » garde le sens de la décision 2 de l'humain : le tutoriel et la première
année, jusqu'au bilan d'étape.

| Id | Critère | Mesure | Seuil | Échec |
| --- | --- | --- | --- | --- |
| P0a | Finir | `bilan_ouvert` pour chaque testeur ; un abandon, quelle qu'en soit la raison hors incident technique, compte comme un échec. Les aides restent mesurées par P3 | 5 testeurs sur 5 | Bloquant, lu en premier |
| P0b | Vouloir rejouer, après la révélation | Q-C1 : « rejouer ce monde » ou « un autre monde » | 4 testeurs sur 5 au moins | Bloquant, lu en premier |
| P0c | Rejouer pour de vrai | Une seconde séance libre est proposée à chaque testeur dans les 14 jours, sans rémunération supplémentaire ; on compte ceux qui viennent, ou ceux qui relancent une partie (`rejouer`) avant la fin de la séance | 2 testeurs sur 5 au moins | Corrections, non bloquant (mesure plus tardive) |

- **Q-C2**, nouvelle question libre après Q-C1 : « Qu'est-ce qui vous donnerait envie d'y revenir ? » Elle est
  codée par thème et sert aux corrections.
- **P2 reste inchangé** (avant la révélation). L'écart entre P2a et P0b dit ce que la révélation apporte. C'est un
  signal, sans seuil.
- **Règle de priorité**, d'après l'ADR 0004, point 13 : quand une correction qui sert P0 entre en conflit de
  calendrier avec la validation, P0 passe d'abord. L'épisode reste jugé, et son échec reste écrit.

La v3 regroupe aussi les demandes déjà faites :

- plan 2 × 2 de l'abus A1 (réserve C2 de `neutralite`) ;
- **S7** : mois consécutifs où le capital est inférieur au coût de base d'un texte ;
- **S8** : mois avec une file d'attente de capacité, par voie ;
- **S9** : un robot « suiveur du tutoriel » est bloqué au moins une fois sur les mois 1 à 12 (indicateur
  avancé de P9a) ;
- **S10** : dans la plage usuelle d'un levier, doubler une mesure augmente son rejet prévu d'au moins la moitié
  (revue des fiches POL, §1) ;
- si la mini-version est retenue : le motif de pause `engagement`, et **S11**, le contrôle de R4 sur
  l'hypothèse budgétaire.
  - Mesure : le gain moyen, voisin de 0, **pour chacune des trois hypothèses séparément**, sur les graines
    d'évaluation, avec le seuil recalculé en avril (§17.6).
  - Si une hypothèse gagne en moyenne, c'est la calibration des conseillers qu'on corrige (JEU-001 : bruit,
    révisions de la publication d'avril), jamais les gains d'une seule hypothèse ;
- robots, au J3 : démissions par famille (§17.1) ; résultats des scénarios de fiction rapportés à part, par voie
  et par famille (§17.3).
