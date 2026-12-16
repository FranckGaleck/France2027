# Annexe de FIS-003 : correspondance poste de consommation → taux de TVA (part au taux normal par segment)

Auteur : eco-fiscalite, 2026-12-15 (tâche J1-C1-FIS7, point 9). Destinataire : `data-engineer`, pour la colonne
`segments[].part_consommation_taux_normal` (`π_s`) de `macro.json` (FIS-003, équation 4).

**Statut d'ensemble : `a_relever`.** Aucune source ouverte trouvée ne publie la part de chaque poste de consommation
soumise au taux normal. Le barème de l'IPP (« Taxation indirecte », baremes.ipp.eu) donne les taux par catégorie
légale depuis 1954, sans correspondance avec une nomenclature de consommation. Les textes qui fixent les taux (CGI
art. 278, 278-0 bis, 279, 281 quater et suivants : `cgi-art-278`) sont sur Légifrance, fermé aux agents. Tant que la
colonne manque, FIS-003 applique un `π_s` commun à tous les segments (`simplification_de_jeu`).

## 1. Ce que la colonne doit contenir

`π_s = Σ_p C_{s,p} θ_p / Σ_p C_{s,p}`, où `C_{s,p}` est la dépense du segment `s` en poste `p` (enquête Budget de
famille 2017, `insee-bdf-2017-depenses`, tableau TF206 (structure par décile de niveau de vie), comme `macro.json` ;
TF106 donne les montants) et `θ_p` la part de la dépense du poste
taxée à 20 %. Le numérateur et le dénominateur portent sur la **consommation des ménages toutes taxes comprises**,
loyers compris (exonérés, donc `θ = 0`), pour que `π_s` dise bien quelle part du budget est touchée.

## 2. Structure proposée, par division de la nomenclature des fonctions de consommation (COICOP)

Classement : **N** (presque tout au taux normal, `θ` proche de 1), **R** (presque rien au taux normal, `θ` proche de 0),
**M** (mixte, `θ` à relever au niveau des sous-postes). Les régimes indiqués sont ceux de 2024, à confirmer par le
relevé humain des articles du CGI ; aucun `θ` chiffré n'est proposé ici.

| Division | Libellé | Régime principal (2024) | Classe | Ce qui reste à relever |
| --- | --- | --- | --- | --- |
| 01 | Produits alimentaires et boissons non alcoolisées | 5,5 % (art. 278-0 bis), sauf confiserie, chocolats, margarines et quelques produits à 20 % | M (proche de R) | part des produits à 20 % dans le poste |
| 02 | Boissons alcoolisées et tabac | 20 % | N | — |
| 03 | Habillement et chaussures | 20 % | N | — |
| 04 | Logement, eau, gaz, électricité, autres combustibles | loyers exonérés ; eau 5,5 % ; électricité et gaz : abonnement 5,5 % en 2024, consommation 20 % ; combustibles 20 % ; petits travaux 10 % ou 5,5 % | M | part de l'énergie hors abonnement ; part des loyers (pas au taux normal) |
| 05 | Meubles, équipement ménager, entretien courant | 20 % (services à domicile : 10 % pour certains) | N (proche) | part des services à domicile |
| 06 | Santé | médicaments remboursables 2,1 %, autres 10 % ; soins exonérés ; optique et appareillage 20 % ou 5,5 % | M (proche de R) | part de l'optique et des produits à 20 % |
| 07 | Transports | véhicules, carburants, entretien 20 % ; transport de voyageurs 10 % | M (proche de N) | part du transport de voyageurs |
| 08 | Communications | 20 % (service postal universel exonéré) | N | — |
| 09 | Loisirs et culture | livres et spectacles 5,5 %, presse 2,1 %, équipement et jeux 20 % | M | part des biens et services à 20 % |
| 10 | Enseignement | exonéré pour l'essentiel | R | — |
| 11 | Restaurants et hôtels | 10 % (boissons alcoolisées servies : 20 %) | M (proche de R) | part des boissons alcoolisées |
| 12 | Autres biens et services | assurance et services financiers exonérés ; soins personnels et biens divers 20 % ; garde d'enfants exonérée ou 5,5 % | M | part des biens et services à 20 % |

Conséquence attendue (qualitative, à vérifier sur les données) : les ménages modestes consacrent une part plus grande
de leur budget à l'alimentation et au loyer, peu ou pas taxés au taux normal ; leur `π_s` devrait donc être plus
bas que celui des ménages aisés. Ce sens n'est pas une valeur : il ne doit servir ni à fixer ni à contrôler `θ`.

## 3. Pistes de sources ouvertes (à ouvrir et à vérifier avant tout usage)

1. **Comptes nationaux de l'Insee, tableau des ressources par produit** : la colonne des impôts sur les produits
   (dont la TVA) rapportée à la consommation finale des ménages, produit par produit, donnerait un taux apparent par
   produit, donc `θ_p` après passage à la nomenclature COICOP. Tableau et colonne exacts à identifier par
   `data-engineer` ; non ouvert dans cette tâche.
2. **BOFiP, BOI-TVA-LIQ-30** (taux réduits, ouvert aux agents) : listes de biens et services par taux, à relier aux
   sous-postes de la nomenclature de l'enquête (si TF206 ne publie que des postes à trois chiffres, à vérifier sur le fichier, la part `θ` des
   postes mixtes doit venir d'une autre source, piste 1).
3. **Relevé humain** des articles du CGI (`cgi-art-278`), versions au 1er janvier 2024.

## 4. Contrôle de cohérence proposé (pour `data-engineer`, avant de publier la colonne)

`Σ_s w_s C_s π_s`, multiplié par la consommation nationale, doit approcher la part de l'assiette du taux normal qui
revient aux ménages : `μ_m × B_n` = 0,65 × 885,5 = 575,6 Md€ (FIS-003), avec la tolérance qu'econometre
fixera. Un écart fort signale un `θ` mal classé, pas une valeur à caler.

## Sources consultées le 2026-12-15

- IPP, barèmes de la taxation indirecte : https://baremes.ipp.eu/parameters/taxation-indirecte/ (taux par catégorie
  légale, sans correspondance avec la consommation). L'ancienne adresse
  https://www.ipp.eu/en/ipp-tax-and-benefit-tables/indirect-taxation/ répond 404.
- Insee, Budget de famille 2017, TF206 (`insee-bdf-2017-depenses`), déjà au registre ; champ : ménages ordinaires, France
  hors Mayotte (Insee Première n° 1749, https://www.insee.fr/fr/statistiques/4127596), à confirmer.
