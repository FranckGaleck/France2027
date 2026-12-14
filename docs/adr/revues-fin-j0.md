# Revues de fin du J0 : architecte et directeur de jeu

La revue de neutralité est dans `docs/neutralite/revue-fin-j0.md`.

## Architecte — REVUE TECHNIQUE : RÉSERVES (levées)

- Une seule réserve bloquante, documentaire : l'amendement A3 de l'ADR 0003. **Levée** par 2cd6771
  (format v1 à la fusion du J0, deux fichiers de référence, borne de 2^49 €, index des ADR).
- Condition de fusion : WebKit vert en CI. Le déterminisme WebKit est prouvé dans la CI de la PR #3
  (`banc.spec.ts` et `moteur.spec.ts` verts).

Points tranchés :
1. `version_format` = 1 gardé malgré le typage des sorties : acceptable (aucun format publié avant la
   fusion), écrit dans A3.
2. Contraintes `abattement_age.montant_2 ≤ montant_1` et `parts_base_personne_seule ≤
   parts_base_couple` : valides, symétriques, testées.
3. Arrondi de B hors loi : conforme à A1 (demi-euros exacts en i128).
4. Second fichier de référence `tests/determinisme/banc_j0.json` : acceptable, règles écrites dans A3.
5. Aucune dérive : règle eslint du pont, aucune constante économique dans `engine/` ni `web/`,
   traçabilité `#[mecanisme("FIS-001")]`, D12 et D15 respectés, épinglages de D13 tenus.

Défauts (inscrits au journal, corrections au J1) : seconde implémentation Python de FIS-001
(`pipeline/population/fiscal.py`) ; convention de B non testée par l'oracle ; B codé avant d'être écrit
dans la fiche (régularisé) ; commande refusée au rejeu sans `REJEU_DIVERGENT` ; lien GitHub absolu
(corrigé, ab2c4df) ; page de banc dans le build de production.

## Directeur de jeu — EXPÉRIENCE : FAVORABLE

La carte est une base saine pour la boucle de `design.md` : source du calque séparée du rendu, aucune
valeur inventée, rampe à une teinte, tableau accessible, navigation souris et clavier, encarts lisibles.

Ce qui gênera au J1 : échelle min-max recalculée sur les valeurs affichées ; pas d'échelle divergente ;
infobulle qui masque la région et absente au toucher ; carte qui crée sa propre partie ; pas de
sélecteur de calque ni de curseur temporel ; précision régionale à qualifier.

Conséquences sur le design : la prévision d'ensemble ne tient pas en mise à jour directe (atelier de loi
par étapes, amendement de design.md §5 et §6.4) ; IR-REC à −3,9 % fausse surtout les variations des
tranches hautes (levier du barème non montré aux testeurs extérieurs avant validation du sommet) ;
refus de commande à structurer.

Décisions de design.md §15 à trancher par l'humain avant le J1 : 1 (rythme), 2 (finir une partie),
3 (famille et arbres) ; la 4 suit la lecture (a) par défaut.

Les points du J1 sont repris dans `docs/ROADMAP.md`.
