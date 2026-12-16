# Clarté de l'objectif : ce que le joueur cherche, et où il en est

- Auteur : `game-designer-experience` (version du prompt 1), tâche J1-GX1, 2026-12-15. Statut : proposition, à
  valider par `directeur-jeu` ; maquettes par `ux-designer`.
- Base : annexe des ressources §5 (objectifs : forme, seuils, états), `j1-perimetre-demo.md` §12.1 et §12.2
  (`BILAN_V1`), `design.md` §17.6 (hypothèse de croissance), `DATA_CONTRACTS.md` (`VueJoueur.objectifs`, `cartes`,
  `marqueurs`, `engagements`), `docs/ux/j1-chiffres.md`.

## 1. La règle

À tout moment, **sans clic**, l'écran répond à trois questions :

1. **Que cherché-je ?** Mon cap, c'est-à-dire mes objectifs déclarés.
2. **Où en suis-je ?** L'état de mon cap, et l'année en 4 chiffres.
3. **Qu'est-ce qui vient ?** Le prochain rendez-vous, et ce qui est en jeu.

Chaque réponse vient d'une donnée du moteur ou des paramètres : **aucun chiffre n'est calculé par l'interface**,
ni écart, ni pourcentage d'avancement, ni note. L'objectif est celui du joueur. Le jeu ne dit jamais quel levier ou
quel sens l'en rapproche.

## 2. Les cinq éléments

| Élément | Où | Ce qu'il montre | Source |
| --- | --- | --- | --- |
| **Pastille « Cap »** | Barre permanente, à gauche de la date ; mobile : barre compacte | Nom de l'objectif (ou des deux) et son état : « en cours », « atteint à ce jour », « atteint en ⟨mois⟩, repassé sous le seuil en ⟨mois⟩ ». Un point discret quand l'indicateur du cap vient d'être publié | `VueJoueur.objectifs` (état), paramètres (`jeu.objectifs.<id>.seuil`) |
| **Panneau du cap** | Au clic sur la pastille ; mobile : panneau du bas | Seuil ; valeur de référence (indice 0, avec sa date) ; dernière valeur publiée (avec sa date) ; variation publiée depuis la référence ; projection des conseillers à mai 2030, médiane et bande ; la phrase « mesuré en mai 2030 ; la démo s'arrête en mai 2028 ». Un axe peut porter la bande et le seuil, deux valeurs du moteur, sans barre de progression | Moteur (champs à ajouter, §4) |
| **L'année en 4 chiffres** | Bande repliable du tableau de bord ; mobile : en tête de l'onglet « Mois » | Les quatre indicateurs de `BILAN_V1`, dans l'ordre, avec leur valeur publiée, leur date et leur variation depuis le lancement. « Ce que montrera votre carte de fin », sans couleur ni classement | Même définition que la carte de fin (§4) |
| **Prochain rendez-vous** | Dans la barre, après la date | « Octobre 2027 · mois 5 sur 12 · prochain : dépôt du budget ». La colonne vertébrale de l'année : budget 2028 composé en octobre, voté en décembre, premier trimestre jugé en avril, bilan en mai | Calendrier et agenda du moteur |
| **Ce qui est en jeu** | Bloc du tableau de bord, 5 lignes au plus, triées par échéance | Paris et échéances : hypothèse de croissance (seuil provisoire, chance selon les conseillers, « jugée en avril ») ; engagement d'E9 ; affaire ouverte (risque mensuel, fin) ; engagement d'amender (échéance, coût) ; études en cours (date du résultat) ; nœuds en préparation (date) ; réformes en mise en œuvre (étape) ; compte à rebours de K1 | `cartes.marqueurs`, `cartes.engagements`, `etudes`, `parlement`, hypothèse (§17.6) |

La ligne de fin de mois (« capital +⟨n⟩, popularité ⟨p⟩ ») complète l'ensemble. Elle dit aussi un changement d'état
du cap (« Cap : atteint à ce jour »), lu dans `objectifs`.

## 3. Quand on le montre

| Moment | Ce qui est mis en avant |
| --- | --- |
| Lancement (« Votre cap ») | Seuil, échéance, « sans rien changer : environ 1 monde sur 5 », gain en une ligne, phrase sur la fin de la démo |
| Chaque mois | La pastille et le prochain rendez-vous, toujours visibles ; « Ce qui est en jeu » sous « Ce qui a changé » |
| Mois de résultats | Le point sur la pastille si l'indicateur du cap est publié ; la bande « 4 chiffres » se déplie une fois |
| Dépôt du budget | L'hypothèse choisie entre dans « Ce qui est en jeu » avec sa date de jugement |
| « À vous » (fin décembre) | Le cap, les 4 chiffres et ce qui est en jeu jusqu'en mai, sur une seule page |
| Bilan, écran 1 | Les objectifs, jamais « manqués » au mois 12 : « atteint à ce jour » ou « en cours », avec la projection à mai 2030 |
| Carte de fin | Les mêmes 4 chiffres que la bande du tableau de bord : le joueur les a suivis toute l'année |

**Jamais** : un score, une note globale, une jauge d'avancement calculée par l'écran, une couleur qui juge un sens,
une phrase « vous êtes sur la bonne voie », un conseil de levier.

## 4. Besoins pour que rien ne soit calculé par l'interface

- **`architecte`, `dev-moteur`** : ajouter à chaque élément de `VueJoueur.objectifs` le seuil, la valeur de
  référence et sa date, la dernière valeur publiée et sa date, la variation publiée, et la projection des
  conseillers à l'indice 36 (médiane et bande). Aujourd'hui, l'élément ne porte que `atteint` et `mois_atteint`,
  alors que l'annexe des ressources (§5.4) prévoit la projection dans l'état « en cours ».
- **`architecte`** : une seule définition de la variation des 4 chiffres depuis le lancement, partagée par la bande
  du tableau de bord et par la carte de fin (publiée par le moteur ou dérivée par l'hôte, à son choix), jamais
  recalculée par un écran.
- **`narrative-designer`** : libellés des cinq éléments, phrase sur la fin de la démo, formes sans adjectif pour un
  seuil négatif (« limiter la hausse à ⟨S⟩ »).

## 5. Vérification

- `panel-joueurs`, à chaque démo interne et pour chaque profil, aux mois 3, 7 et 10 : « Que cherchez-vous ? Où en
  êtes-vous ? Qu'est-ce qui vient ? ». Une réponse qui ne cite ni le cap ni une échéance est une friction.
- Proposition à `game-designer-equilibrage`, sans seuil, à sa décision : une question libre dans Q-A (fin du
  tutoriel), « En une phrase, que cherchez-vous à obtenir d'ici mai ? », codée « cap cité » ou non. Elle sert P2b
  (réponse précise à Q-B3) et P0b.
