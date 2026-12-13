---
id: FIS-001
titre: Barème de l'impôt sur le revenu, effet mécanique
statut: brouillon          # brouillon | revue | validee | implementee | validee-donnees
domaine: fiscalite
canal: mecanique           # mecanique | comportement | demande | offre | mobilite | opinion | jeu
variables_entree: [revenu_imposable, parts_fiscales]
variables_sortie: [ir_net, revenu_disponible]
parametres: [ir.bareme.taux, ir.bareme.seuils, ir.decote]   # identifiants de params/registre
sources: [lfi-2026-art2]                                     # identifiants de sources/registre.yaml
episodes: [IR-REC]                                           # identifiants de validation/episodes
hypothese_de_jeu: non
auteur: eco-fiscalite
revues: {verificateur-sources: en_attente, econometre: en_attente, neutralite: en_attente, architecte: en_attente}
---

## Résumé
Ce que fait le mécanisme, en trois phrases, et pourquoi il existe dans le jeu.

## Équations
```latex
% équations, avec unités
```

## Paramètres
| Identifiant | Centrale | Fourchette | Source et page | Statut |
| --- | --- | --- | --- | --- |

## Domaine de validité
Au-delà, la fourchette est doublée et l'interface affiche « hors du domaine des données ».

## Propriétés attendues (deviennent des tests)
- Sens : …
- Bornes : …
- Symétrie hausse / baisse : …

## Lecture selon les écoles
Ce que chaque école retient de ce mécanisme et sur quel bord de la fourchette elle se place.

## Limites et hypothèses de jeu

## Historique
- AAAA-MM-JJ — création (auteur)
