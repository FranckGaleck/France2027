# Les dix frictions les plus probables, classées par impact sur P0

- Auteur : `game-designer-experience` (version du prompt 1), tâche J1-GX1, 2026-12-15. Statut : proposition, à
  arbitrer par `directeur-jeu` et le manager.
- Sources : lecture des documents de conception et des maquettes (`docs/ux/`, `j1-parcours.md` §7 pour F1 à F11),
  sans session de joueur : aucun rapport de `panel-joueurs` n'existe encore. Classement à revoir après le premier
  passage du panel sur la démo interne.
- **P0a** : finir (bilan ouvert). **P0b** : vouloir rejouer après la révélation. **P0c** : revenir pour de vrai.

| Rang | Friction probable | P0 touché | Correction | Porteur | Vérification |
| --- | --- | --- | --- | --- | --- |
| 1 | **Rien à décider pendant 10 à 13 minutes.** Le lancement et juin ne sont que de la lecture ; le visiteur web part avant son premier choix | P0a (abandon précoce) | Lancement en deux écrans ; texte de juillet préparé en juin ; questions de juin en bulles de première rencontre (`cinq-premieres-minutes.md`) | `ux-designer` (parcours, tutoriel), `dev-interface` | Premier `bandeau_affiche` ≤ 3 min et première `action_validee` ≤ 5 min, en médiane |
| 2 | **Octobre écrase** : publication, composition, hypothèse, gagnants et perdants, avis, Parlement et neuf questions en 18 à 20 min | P0a (fatigue au milieu du tutoriel), P7b | Composer le brouillon du budget en septembre (atelier gratuit) ; octobre garde publication, prévision, hypothèse et dépôt ; avis et comparaison facultatifs ; demandes des groupes en novembre (F1 de `j1-parcours.md`) | `ux-designer`, avis de `directeur-jeu` | P7b ; aucun abandon en octobre chez les pilotes |
| 3 | **Février, mars et mai paraissent vides**, juste avant le bilan, alors que K3 et E4 sont absents de la partie aujourd'hui | P0a (abandon avant la révélation), P8 | Un rendez-vous par mois (étude rendue, étape du texte, pari d'avril, dernier mois annoncé) ; « Jusqu'au prochain événement » mis en avant ; brouillon d'octobre ouvert (`rythme-annee.md` §4) | `designer-evenements` (E10, reports), `game-designer-systemes` (calendrier du texte ordinaire), `ux-designer` | P8a, P8b ; « rien ne se passait » cité par au plus un profil du panel |
| 4 | **La révélation ne mord pas** : des paramètres « dans le quart haut » restent abstraits, et rien ne dit quoi essayer ensuite | P0b (direct), P0c | Révélation en temps successifs avec la vraie valeur qui tombe parmi les 30 conseillers ; crochet de rejeu rempli par le moteur ; boutons de rejeu en tête (`retours-par-decision.md`, A7) | `ux-designer` (maquette 20), `dev-ux`, `narrative-designer` | Q-C1 (P0b) ; part de Q-C2 qui cite le monde ou un paramètre |
| 5 | **Le cap reste flou** : l'objectif est mesuré en mai 2030, la démo s'arrête en mai 2028, et il reste « en cours » toute l'année | P0b (« rejouer pour quoi faire ? »), P2b | Pastille Cap, projection des conseillers à mai 2030, 4 chiffres de l'année, « Ce qui est en jeu » (`clarte-objectif.md`) | `ux-designer`, `architecte` (champs des objectifs), `narrative-designer` | Questions de clarté du panel ; Q-B3 codée « précise » (P2b) |
| 6 | **Les décisions ne se sentent pas** : un dépôt ou un décret ne change rien de visible avant un trimestre | P0a, P1 | Jauge qui baisse du prix exact, tampon, anneau de préparation, titre du journal et suivi de la réforme le mois suivant (`retours-par-decision.md`, A4) | `dev-ux`, `dev-interface` | Panel : « avez-vous senti l'effet de vos décisions ? » ; Q-A2 et Q-B4 (P5) |
| 7 | **L'attente de la prévision passe pour une panne** (2 s, jusqu'à 5 s sur téléphone) ; « Déposer » reste grisé sans raison lisible | P0a (blocage), P3 | Les points des tirages tombent au rythme réel ; « n sur 30 » ; raison écrite sous le bouton ; prévisions préparées pendant l'avance du mois et pendant le lancement | `dev-ux`, `dev-perf`, `architecte` | P3c, P3d ; temps de réponse du design §6.4.3 |
| 8 | **Trop d'états et d'étiquettes** : publié, provisoire, prévu, mécanique, bande, 30 conseillers, dès le premier mois | P0a (découragement), P4 | Une mention par écran (annexe démo §11.4) ; chaque notion expliquée à sa première rencontre ; les 30 conseillers montrés comme 30 points avant d'être nommés | `ux-designer`, `narrative-designer` | P4a ; questions du panel sur la différence entre prévu et publié |
| 9 | **Le pari d'avril et le départ de la ministre paraissent arbitraires**, parce que le choix d'octobre est oublié | P0b (sentiment d'injustice), P6 | Hypothèse épinglée dans « Ce qui est en jeu » avec sa chance selon les conseillers ; rappel dans l'agenda de mars ; en avril, seuil provisoire et seuil final côte à côte, avec le canal qui explique l'écart | `ux-designer`, `dev-interface`, `narrative-designer` (lettre) | Q-B5 (P6) ; panel : « la démission était-elle juste ? » |
| 10 | **Capital à sec après un 49.3 en décembre** : « je ne peux plus rien faire » de janvier à mars | P0a, P9b | Toujours une action utile et gratuite (brouillon, études, options de maintien) ; le bandeau dit la date où l'action redevient possible ; signal S7 suivi par les robots | `game-designer-equilibrage`, `ux-designer` | P9b ; S7 (mois consécutifs sous le coût de base d'un texte) |

## Hors classement, à suivre

- **Visiteurs sur téléphone** : P0 se mesure sur ordinateur, mais le public de mai arrive souvent par le téléphone.
  M0 doit offrir les vraies cartes d'exemple et « m'envoyer le lien » en premier (`cinq-premieres-minutes.md` §2).
  À mesurer avec `envoyer_lien_ordinateur` et `essayer_quand_meme` (`dev-interface`, `marketing`).
- **Borne basse de P7c (55 min)** : la friction 1, corrigée, raccourcit le tutoriel de 8 à 10 minutes et peut faire
  passer sa médiane sous 55. Un tutoriel plus court sert P0a. Question à `game-designer-equilibrage` : la borne
  basse doit-elle rester un critère, ou devenir un signal ?
- **Deux heures d'un trait sur le web** : la sauvegarde automatique et « Reprendre » sur l'écran titre (ROADMAP)
  sont la parade. Ils sont à vérifier dès la première démo interne, parce qu'un joueur interrompu sans reprise est
  un abandon (P0a).
