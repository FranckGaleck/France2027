# ADR 0006 — Réorientation produit : démo web, Steam, accès anticipé

- Statut : accepté (décisions de l'humain, 2026-12-14)
- Date : 2026-12-14
- Auteur : manager
- Références : `docs/ROADMAP.md` (version du 2026-12-14), `docs/spec/80-jalons.md`, ADR 0004 (partie 3, points 11
  à 15), consultations de l'architecte, du directeur de jeu, d'econometre, de la neutralité et de la veille
  (2026-12-14).

## Contexte

L'humain veut un produit qui se vend : « Democracy 4 enrichi ». La France réelle (vrais impôts, vrai budget, chiffres
sourcés), les vraies institutions, le monde caché et la carte forment la base. La profondeur « Paradox » arrive par
couches. Cette orientation prime sur l'ordre des jalons fixé en tête de projet. Avant de valider la roadmap, l'humain
a demandé à la voir.

## Décisions

### Calendrier et distribution

1. **J1 = démo « Budget 2028 »**, publique et gratuite, mise en ligne **début mai 2027, après le second tour** de la
   présidentielle.
   - Elle couvre le tutoriel et la première année, et s'arrête au mois 12.
   - L'écran de fin invite à suivre le jeu sur Steam.
   - Gel du périmètre le 15 février 2027, démo prête mi-mars, testeurs extérieurs en mars.
2. **Steam** : page publique et inscription au **Steam Next Fest de juin 2027** avant la date limite. Elle est citée
   au 25 avril ; veille la vérifie sur Steamworks.
   - La démo du Next Fest est la **version de bureau**.
   - L'étude Tauri (overlay Steam, Workers WASM, signature, avec Electron en repli) passe donc dans le J1, en février
     et mars.
3. **Jalons suivants** :
   - J1b : clôture du J1 et page Steam ;
   - J2 : arc du mandat ;
   - J3 : largeur fiscale et sociale ;
   - J4 : accès anticipé payant ;
   - puis mises à jour et extensions par domaine.

   Le reclassement des anciens J4 à J7 est dans `docs/ROADMAP.md` ; `80-jalons.md` est aligné.

### Validation et exposition

4. **ISF-IFI-2018, RETR-2010 et TAUX-2022** (et leurs témoins) sont reportés à la clôture du J1 (J1b).
   - Leurs cibles, marges, témoins et usages ne changent pas.
   - Leurs leviers restent fermés au public jusqu'à ce qu'ils soient verts.
   - Les épisodes de la démo sont **CICE** et **IR-2020**, plus les invariants.
   - Le champ `bloquant_des` des épisodes reportés passera à une référence J1b, au prochain passage d'econometre.
5. **Barème de l'IR** : fermé par défaut. Son ouverture est **l'objectif prioritaire avant le gel**, en deux temps :
   d'abord le contrôle du sommet (B10, puis correction si possible), ensuite le contrôle de rendement d'un point
   contre les chiffrages publiés.
6. **Exposition commandée par la validation** : un levier est exposé au public si et seulement si :
   - sa fiche est `validee` ;
   - son épisode est vert, ou son biais affiché ;
   - ses deux sens sont réglables.

   La liste des leviers exposés est une donnée contrôlée en CI. Un levier fermé l'est pour tous, avec le même texte
   dans les deux sens.

### Contenu ajouté à la démo

7. **Levier carbone/énergie**, en « effet mécanique ».
8. **Famille écologiste** au choix de départ, avec les mêmes règles que les autres.
9. **Ministre-personnage** et **choix de récit** : selon l'ADR 0004, point 14, avec le coupe-circuit du directeur de
   jeu. Si J1-C1 n'est pas fusionné 4 semaines avant le gel, la règle sort et la ministre reste une voix.
10. **Clés de traduction** pour toutes les chaînes (français d'abord, anglais prévu).
11. **Télémétrie** facultative, hors moteur.
    - L'humain est responsable de traitement.
    - La famille politique jouée n'est pas collectée.
    - Aucun réglage par camp, aucun test A/B sur les règles (neutralité).
12. **Noms des partis fictifs** : narrative-designer en propose 3 jeux, l'humain choisit.

### Méthode

13. Méthode de travail :
    - chaque tâche d'agent tourne dans son propre worktree ;
    - le manager ne commite que les fichiers listés dans le rapport de l'agent, après contrôle de l'index (défaut
      13970e8) ;
    - le journal porte la date système ;
    - commits et push fréquents, avec une PR brouillon du jalon ouverte pour que la CI tourne à chaque push.
14. Le nom du jeu et le modèle de vente seront décidés plus tard. L'avis du déontologue relève de l'humain, sujet clos.

## Décisions complémentaires de l'humain (2026-12-14, après les revues J1-CF3 et J1-N3)

15. **Noms de partis parodiques et identifiables.** Ils remplacent les jeux A, B et C de
    `docs/narration/j1-noms-de-partis.md`.
    - Ils évoquent les partis réels sans les copier (ton : « La France Indignée », « Renouveau Perpétuel »).
    - **Le degré d'humour est exactement le même pour chaque camp**, et la neutralité vérifie cette symétrie.
    - narrative-designer propose 2 jeux, l'humain choisit.
16. **Aucun jeu de mots sur une personne réelle** dans le jeu de base : les dirigeants sont des personnages fictifs.
17. **Modding.** Les noms de partis et de personnages restent dans des fichiers remplaçables, documentés pour le modding,
    afin que les joueurs puissent faire leurs propres versions.
18. **Ministre des Comptes publics** : Aurélie Vantrenne.
19. **Crédits** : ils portent la mention « personnages et partis fictifs ; toute ressemblance est fortuite ».

## Correction de dates

Des documents écrits le 2026-12-14 portent la date supposée du « 15 décembre » ou du « 2026-12-15 ». La date
système était le 2026-12-14 :
- le journal, `validation/decisions.yaml` et l'ADR 0004 sont corrigés ;
- les autres documents (fiches POL, revues, annexes, `IR-2020.yaml` gelé, `criteres.yaml` à empreinte) gardent leur
  date et se lisent « 2026-12-14 ».

## Conséquences

- Le chemin critique de la démo passe par :
  - J1-C1 (cœur macro) ;
  - la valeur de α (POL-001, réserve P1, sans laquelle le rejet prévu n'est pas montré au public) ;
  - B10 et le rendement d'un point (barème) ;
  - l'étude Tauri.
- Sortent du chemin critique :
  - les années 2 et 3 (J1-C5) ;
  - J1-C4 ;
  - TAUX-2022 ;
  - K2 ;
  - D4, D5, D7, D9 et D10 ;
  - le PFU, les successions et la taxe immobilière séparée ;
  - les 200 parties de robots, qui passent en J1b.
- Les critères de fin du J1 de `80-jalons.md` sont remplacés par ceux de la démo (`docs/ROADMAP.md`, J1).
