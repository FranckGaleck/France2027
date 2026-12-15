# docs/ux — expérience du joueur

Dossier de `ux-designer` (et `palette.md`, de `directeur-artistique`).

| Document | Contenu |
| --- | --- |
| `palette.md` | Palette neutre, échelles des calques, contrastes, motifs (J1-A8, directeur-artistique) |
| `j1-parcours.md` | Parcours de la première année (mois 1 à 12), écrans, règles de passage, télémétrie, frictions (J1-A5 ; révision J1-UX4 du 2026-12-15, §0 : parcours de J1-GX1 validé au §13.7 bis) |
| `j1-tutoriel.md` | Script du tutoriel « Budget 2028 », mois 1 à 7, par questions en bulles de première rencontre (J1-A5 ; révision J1-UX4) |
| `j1-chiffres.md` | États d'un chiffre, étiquette « effet mécanique, avant comportements » (R2), bandes et précision (R3), vocabulaire (J1-A5) |
| `j1-accessibilite.md` | Règles communes et listes de contrôle par écran (J1-A5) |
| `j1-carte-de-fin.md` | Carte de fin partageable (A1) et lien de défi (A2) : hiérarchie, règles de choix des événements et de l'accroche, états, accessibilité (J1-DIF1) |
| `j1-mobile.md` | La démo sur téléphone (A3) : repli M0 et parcours jouable M1, simplifications, ce qui tient avant le gel (J1-DIF1) |
| `j1-moments.md` | Moments spectaculaires (A4) : hémicycle animé, carte qui s'allume, « une » de journal ; états, chronologie de 3 s, moins d'animations, mobile, données du moteur, accroches pour `dev-ux` (J1-UX3) |
| `j1-diffusion-perimetre.md` | Périmètre « diffusion » de la démo, A1 à A8 : priorité, coût, ce qui tient avant le gel (J1-DIF1, à valider par `directeur-jeu`) |
| `maquettes/` | Maquettes basse fidélité en HTML statique (`NN-nom.html`, feuille `maquettes.css` aux couleurs du thème) et leurs captures PNG (`captures/`) |
| `maquettes/diffusion.css` | Feuille des maquettes 23 à 30 (carte de fin à taille réelle, cadres de téléphone), mêmes jetons |
| `maquettes/moments.mjs` | Images clés des moments (`captures/31-*.svg` à `33-*.svg`) et contrôle statique R-C9 de chaque scène, sans navigateur (`node docs/ux/maquettes/moments.mjs`) ; feuille `maquettes/moments.css` |
| `maquettes/verifier-boites.mjs` | Contrôle R-C9 des cartes de fin des maquettes : boîtes englobantes des blocs disjointes, dans les marges et les zones sûres (Playwright de `web/` ; `WEB=<web installé>` dans un worktree) |

Régénérer les captures (Playwright de `web/node_modules`, sans réseau) :

```sh
node docs/ux/maquettes/rendre-captures.mjs            # toutes ; F2027_NAVIGATEUR=chromium|firefox|webkit
node docs/ux/maquettes/rendre-captures.mjs 07         # une seule
```

Les maquettes ne sont pas du code de production : elles n'importent rien de `web/` ni du moteur, et ne sont
pas dans le build. Les valeurs affichées sont des exemples fictifs ; les valeurs réelles viennent du moteur et
de `params/`.

## Maquettes, dans l'ordre du parcours

| Mois | Maquette | Capture |
| --- | --- | --- |
| 0 | Lancement en deux écrans : famille, cap (J1-UX4) | `captures/01-lancement.png` (à régénérer) |
| 1 | Tableau de bord de juin : la ministre, brouillon épinglé (J1-UX4) | `captures/02-tableau-de-bord.png` (à régénérer) |
| 1 | Juin : brouillon du texte de juillet (J1-UX4) | `captures/34-juin-brouillon-juillet.png` (à produire) |
| 2 | Juillet : session extraordinaire, dépôt du brouillon (J1-UX4) | `captures/21-juillet-session-extraordinaire.png` (à régénérer) |
| 3 | Carte, calque « ce qui a bougé » | `captures/05-carte-ce-qui-a-bouge.png` |
| 4 | Atelier, étape 1 « Partir de la base », la ministre présente la base | `captures/06-atelier-1-base.png` |
| 4 | Arbres, déblocage d'un nœud | `captures/14-arbres-noeud.png` |
| 5 | Mois de résultats, pause automatique | `captures/03-mois-de-resultats-pause.png` |
| 5 | Pourquoi ce chiffre ? | `captures/04-pourquoi-ce-chiffre.png` |
| 4 | Atelier, étape 2 « Composer » : brouillon du budget (J1-UX4) | `captures/07-atelier-2-composer.png` (à régénérer) |
| 5 | Atelier, étape 3 « Prévoir », en cours | `captures/08-atelier-3-prevision-en-cours.png` |
| 5 | Atelier, étape 3 « Prévoir », complète | `captures/09-atelier-3-prevu.png` |
| 5 | Atelier, étape 4 « Peser » | `captures/10-atelier-4-peser.png` |
| 5 | Atelier, étape 5 « Déposer » : hypothèse de croissance et variantes (J1-UX4) | `captures/11-atelier-5-deposer.png` (à régénérer) |
| 6 | Parlement | `captures/12-parlement.png` |
| 6 | Carte de décret | `captures/13-carte-de-decret.png` |
| 7 | « À vous » | `captures/16-a-vous.png` |
| 9 | Pause « étude rendue », panneau des études | `captures/22-etude-rendue.png` |
| 11 | Question P4 (version de test) | `captures/15-question-p4.png` |
| Bilan | Objectifs et année | `captures/17-bilan-objectifs-annee.png` |
| Bilan | Choix de la suite | `captures/18-bilan-choix-suite.png` |
| Bilan | Écart à la France tendancielle | `captures/19-bilan-ecart-tendanciel.png` |
| Bilan | Révélation en temps successifs, boutons de rejeu en tête (J1-UX4) | `captures/20-revelation.png` (à régénérer) |
| Bilan | Téléphone : révélation en temps successifs (J1-UX4) | `captures/40-mobile-revelation.png` (à produire) |
| Fin | Écran de fin, bloc « Votre carte de fin » | `captures/23-fin-partager.png` |
| Fin | Carte de fin, format carré | `captures/24-carte-de-fin-carre.png` |
| Fin | Carte de fin, format vertical et zones sûres | `captures/25-carte-de-fin-verticale.png` |
| Fin | Carte de fin comparée (A2) | `captures/26-carte-de-fin-comparee.png` |
| Fin | Carte de fin : états | `captures/27-carte-de-fin-etats.png` |
| Fin | Carte de fin : contenus les plus longs permis (contrôle R-C9) | `captures/30-carte-de-fin-limites.png` |
| Téléphone | Accueil mobile de repli (M0), défi reçu, partage natif | `captures/28-mobile-accueil.png` |
| Téléphone | Parcours jouable minimal (M1) | `captures/29-mobile-parcours.png` |
| Tous | Pastille « Cap », panneau du cap, 4 chiffres, prochain rendez-vous, « Ce qui est en jeu », avril (J1-UX4) | `captures/35-cap-et-enjeux.png` (à produire) |
| Téléphone | Cap, 4 chiffres, « Ce qui est en jeu », avril (J1-UX4) | `captures/36-mobile-cap-et-enjeux.png` (à produire) |
| Tous | Carte d'événement (E1, E2), marqueurs à échéance (J1-UX4) | `captures/37-carte-evenement.png` (à produire) |
| Tous | « Ce qui a changé » et fil des voix, journal (J1-UX4) | `captures/38-fil-des-voix.png` (à produire) |
| Téléphone | Carte d'événement, marqueur, fil des voix (J1-UX4) | `captures/39-mobile-evenement-voix.png` (à produire) |
| 2, 6, 7 | Moment : hémicycle animé (vote d'un texte, motion de censure) | `captures/31-hemicycle-*.svg` |
| Trimestre | Moment : carte qui s'allume (J1b) | `captures/32-carte-*.svg` |
| Fait marquant | Moment : « une » de journal | `captures/33-une-*.svg` |

Révision J1-UX4 : les captures marquées « à régénérer » montrent encore l'état d'avant (commit 2f50627) et servent de
captures « avant » ; Playwright ne démarrant pas dans l'environnement de l'auteur, elles sont à refaire avec
`rendre-captures.mjs` sur une machine où il tourne.

Capture « avant » de `j1-mobile.md` : `captures/avant-mobile-02-tableau-de-bord.png`, la maquette 02 dans une
fenêtre de 390 × 844 px (hors du script : `page.setViewportSize({width: 390, height: 844})`, sans `fullPage`).
