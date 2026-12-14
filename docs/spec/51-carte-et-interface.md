## Carte, calques et interface

La carte reprend le plateau hexagonal du dépôt, recadré sur l'Europe de l'Ouest, mais ses couleurs politiques et économiques se lisent par département ou par circonscription : un hexagone de 260 km² couvre en moyenne 16 communes et ne correspond à aucune unité électorale. Les hexagones portent le relief, les villes et l'ambiance ; les aplats portent l'information.

### Calques

| Famille | Calques | Unité | Jalon |
| --- | --- | --- | --- |
| Politique | Intentions de vote par parti, parti en tête, rejet du gouvernement, abstention projetée, adhérents modélisés, résultats passés, sièges | Circonscription, département | J1 (régions), J3 complet |
| Gagnants et perdants | Variation du revenu disponible médian, part des ménages perdants, variation du patrimoine | Département | J1 |
| Économie | Emploi par branche, chômage, revenu, pauvreté, spécialisation sectorielle | Département, zone d'emploi | J1 partiel |
| Logement | Prix, loyers, taux d'effort, construction, tension | Département, puis aires urbaines | J1 |
| Flux | Flèches animées vers et depuis les blocs voisins : hauts revenus, bénéfices déclarés, investissements, frontaliers, sièges sociaux | Bloc | J1 (3 flux), J5 complet |
| Mobilisation | Grèves et manifestations en cours | Département | J3 |

Chaque calque a une légende avec sa source ou la mention « sortie du modèle », et un curseur temporel pour revoir son évolution depuis le début de la partie.

### Écrans

1. **Tableau de bord** : indicateurs nationaux avec tendance, alerte et bande de prévision ; agenda politique ; popularité.
2. **Carte** : calques ci-dessus ; un clic sur un territoire ouvre sa fiche (segments, emploi, logement, vote).
3. **Atelier de loi** : leviers avec valeurs actuelles et proposées ; effet mécanique immédiat, puis prévision par canal à la demande (atelier par étapes, `design.md` §6.4) ; décrets disponibles.
4. **Gagnants et perdants** : tableau des segments trié par gain ou perte, à 1, 3 et 10 ans ; graphique en cascade par canal pour un segment choisi.
5. **Parlement** : hémicycle, décompte des voix, groupes à convaincre et leurs demandes, étape de la procédure, bouton 49.3 avec risque de censure estimé.
6. **Avis** : centres d'études, syndicats, patronat, presse.
7. **Pourquoi ce chiffre ?** : depuis n'importe quel chiffre, la cascade de ses contributions, les paramètres en jeu, leur fourchette et leur source, avec un lien vers la fiche de mécanisme.
8. **Paramètres** (bac à sable) : éditeur du registre, avec rappel de la fourchette publiée et badge « hors validation ».
9. **Arbres de doctrines** : nœuds débloqués, coûts, prérequis, effets attendus et risques.
10. **Europe et monde** : Conseil de l'UE, États et leurs positions, initiatives en cours, capital diplomatique, accords OCDE et G20.

### Principes d'interface

- Une information complexe, une entrée simple : chaque écran a un résumé en une ligne et un détail à la demande.
- Les incertitudes sont toujours visibles : jamais un chiffre de prévision sans sa bande.
- Couleurs de partis neutres et accessibles (contrastes contrôlés, palette lisible par les daltoniens) ; aucun code couleur ne qualifie un camp de « bon » ou « mauvais ».
- Langue : français d'abord, chaînes externalisées pour une traduction ultérieure.
