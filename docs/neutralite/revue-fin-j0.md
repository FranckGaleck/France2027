# Revue de neutralité de fin du J0

- Agent : neutralite (revue en lecture seule, inclut la tâche 18 : carte et légende)
- Date : 2026-12-14, sur la branche `j0-fondations` après la population corrigée (61cb573)
- Verdict : **RÉSERVE NON BLOQUANTE**

Aucun levier n'est jouable au J0 et la médiane régionale est peu sensible au défaut du sommet : rien
n'empêche de clore le jalon. Deux biais de données orienteraient les premiers leviers du J1 (barème de
l'IR, quotient familial), et le calque affichait un classement des régions que le bruit de tirage ne
soutient pas.

## Verdict par élément

| Élément | Verdict |
| --- | --- |
| Titre, sous-titre et source du calque (`web/src/carte/textes.ts`) | conforme, vocabulaire descriptif (ADR 0002-D7) |
| Échelle à une teinte, arrondi, ordre du tableau | conforme pour la forme |
| Précision affichée de la médiane régionale | réserve 1, **corrigée** (ab2c4df) |
| Biais du revenu affiché | réserve 2, **corrigée** (ab2c4df) |
| Lien vers la fiche | réserve 3, **corrigée** (ab2c4df) |
| FIS-001 : mêmes équations à la hausse et à la baisse | conforme ; test +δ/−δ étendu aux deux ordres (réserve 4, **corrigée**, 107202c) |
| Étiquette « effet mécanique, avant comportements » | sans objet au J0 (aucun levier exposé) ; J1, R2 |
| Biais de la population | réserves 5 et 6, **documentées** dans FIS-001 « Limites » et le README de la population (7d5c53c, 107202c) |
| Procédure d'IR-REC | respectée (point 7) |
| Personnes réelles, partis réels, vocabulaire militant | aucun dans le contenu du jeu |

## Réserves

1. **Précision régionale.** Sur 30 populations, l'intervalle à 80 % de la médiane régionale vaut
   environ 600 à 1 700 € ; seuls l'Île-de-France et l'outre-mer gardent leur rang, les autres régions
   bougent de 4 à 7 places. Correction faite : ligne de légende « un écart de moins d'environ 1 000 €
   entre deux régions n'est pas significatif ». Au J1 : médiane de l'ensemble avec sa bande (R3).
2. **Biais du revenu affiché.** Le sous-titre n'en nommait que deux sur quatre. Correction faite : bloc
   « Biais connus » repris de FIS-001.
3. **Lien de la fiche** vers un compte personnel GitHub, sur `main`, demandant le réseau. Correction
   faite : fiche servie avec le build sous un chemin relatif.
4. **Symétrie** testée dans un seul ordre par paramètre. Correction faite : les deux ordres.
5. **Part des couples** 36,0 % contre 31,4 % relevés : leviers liés au couple surévalués d'environ 15 %
   en effectif. Documenté ; condition J1 (R4).
6. **Sommet sous-imposé** : complément à 55 % et 80 % du RFR au dernier centième et millième, contre
   environ 40 % et 65 % selon l'indicateur tiré du PFU ; tranches à 41 % et 45 % à −39 % et −55 % de
   foyers ; Île-de-France à −16,8 %. Documenté ; condition bloquante avant d'exposer ces leviers au J1
   (R1).
7. **Procédure d'IR-REC** : les sections 1 à 4 du diagnostic n'ont pas changé après 06de9d4 ; IR-REC.yaml
   n'a reçu que des corrections de texte tracées ; une seule passe (dcc8c5d, 9f4ebc9, 61cb573, d7eb8ff,
   22c1fa4) ; la grille de forme n'a lu que les contrôles hors impôt. Les contrôles C3 et C4 ont servi à
   choisir la forme a priori : ils ne sont pas des vérifications indépendantes (écrit dans le README).

## Points reportés au J1 (`docs/ROADMAP.md`)

R1 condition du sommet avant les leviers de barème, PFU, impatriés et gagnants-perdants ; R2 étiquette
d'effet mécanique testée dans les deux sens ; R3 indicateurs territoriaux avec bande et domaine fixe ;
R4 contrôle de situation familiale et source d'âge ; R5 palette sans teinte de famille politique pour les
calques économiques ; R6 outre-mer désagrégé.
