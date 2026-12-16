# Palette neutre et échelles des calques (J1-A8)

Auteur : directeur-artistique. Code : `web/src/theme/` (jetons, échelles, motifs, outils de couleur, test
`echelles.test.ts`). Non branché dans la carte : c'est la tâche B5 de dev-carte. Réserve visée : **R5** de
`docs/neutralite/revue-fin-j0.md` (palette sans teinte de famille politique pour les calques économiques) et
la consigne du directeur de jeu (`docs/adr/revues-fin-j0.md`) : domaine fixe fourni par le calque, jamais
recalculé sur les valeurs affichées, et échelle divergente disponible pour les variations.

## 1. Teintes à éviter et pourquoi

`content/partis.yaml` ne fixe aucune couleur ; il liste sept familles : gauche radicale, sociale-démocrate,
écologiste, centre libéral, droite, droite nationale, souverainiste. Les associations d'usage en France que la
palette évite pour tout calque économique :

| Teinte | Famille évoquée | Décision |
| --- | --- | --- |
| rouge, rose, magenta | gauche radicale, sociale-démocratie | exclue partout, y compris des états d'interface |
| vert | écologistes | exclu (donc pas de rouge/vert « bien/mal » non plus) |
| bleu franc, bleu marine | droite, centre, droite nationale | exclu des calques ; l'ancienne rampe bleue du J0 (`RAMPE_BLEUE`) est remplacée à la tâche B5 |
| orange vif, jaune vif | centre libéral | exclus : on reste sur des ocres et bruns désaturés |
| marron-bleu foncé « marine » | droite nationale, souverainistes | exclu |

Aucune teinte n'est neutre au sens absolu : un violet ou un ocre peuvent aussi servir quelque part. Le critère
retenu est donc plus faible et vérifiable : aucune des teintes choisies n'est la couleur d'usage d'une des sept
familles, et aucune ne forme avec une autre la paire sémantique « bien/mal » (rouge/vert) ou « gauche/droite »
(rouge/bleu).

## 2. Échelle séquentielle (niveaux), 7 classes

Une seule teinte, l'ocre-sable (teinte OKLCH 80), du clair au sombre. Une teinte unique évite qu'un changement
de teinte soit lu comme un changement de nature ; le clair-sombre porte seul l'ordre, ce qui est aussi ce qui
survit à toute forme de daltonisme.

| Classe | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Couleur | `#fbedd5` | `#e9cd9d` | `#d6ad68` | `#ba8d37` | `#976b03` | `#724e00` | `#483000` |
| Luminance relative | 0,859 | 0,634 | 0,452 | 0,298 | 0,171 | 0,090 | 0,035 |

- **Domaine fixe** : `classeSequentielle(v, {min, max})` découpe `[min, max]` en 7 classes de largeur égale ; les
  bornes sont celles du calque (registre, source, ou borne documentée), jamais celles des valeurs affichées.
  Une valeur hors domaine tombe dans la classe extrême ; une valeur non finie renvoie `null` (rendu « sans
  donnée »). Domaine vide ou invalide : `RangeError`, pour que l'erreur du calque ne passe pas inaperçue.
- **Choix de 7 classes** : au-delà, les classes adjacentes passent sous un écart ΔE de 8 en daltonisme ;
  en deçà de 5, la carte perd de la lecture.

## 3. Échelle divergente (variations), 7 classes centrées sur zéro

Deux teintes : violet (OKLCH 305) pour les baisses, ambre (OKLCH 80) pour les hausses, centre gris neutre.

| Classe | 0 | 1 | 2 | 3 (centre) | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Couleur | `#4c276e` | `#825ea9` | `#b5a0cf` | `#eeeeee` | `#c2a678` | `#966800` | `#5d3200` |
| Luminance | 0,041 | 0,156 | 0,395 | 0,855 | 0,401 | 0,164 | 0,046 |

- **Symétrie** : `classeDivergente(-v, m) = 6 - classeDivergente(v, m)` pour tout `v` ; zéro tombe dans la
  classe centrale (|v| < m/7). Les luminances miroirs diffèrent de 2 % à 11 % au plus (rapport 0,98, 0,95,
  0,89) : les deux bras ont le même poids visuel, ni la hausse ni la baisse n'est mise en avant.
- **Pas de jugement** : violet et ambre ne sont ni rouge/vert (bien/mal), ni rouge/bleu (gauche/droite) ; une
  hausse du chômage et une hausse du PIB reçoivent la même teinte, le sens économique est dit par la légende
  et la fiche du calque, pas par la couleur. Le sens de la teinte (violet = baisse, ambre = hausse) est fixe
  pour tous les calques, jamais inversé selon que la grandeur est « souhaitable ».
- Paire de teintes classique des atlas lisibles par les daltoniens (type PuOr), donc sûre en deutéranopie et
  protanopie.
- Domaine : `[-m, +m]`, `m` fourni par le calque (demi-largeur fixe). Jamais `max(|valeurs|)`.

## 4. Jetons d'interface

| Jeton | Valeur | Rôle | Contraste (fond `#f6f7f9` / surface `#ffffff`) |
| --- | --- | --- | --- |
| `fond` | `#f6f7f9` | fond de page | n/a |
| `surface` | `#ffffff` | cartes, bandeaux | n/a |
| `texte` | `#14181d` | texte courant | 16,6 / 17,8 |
| `texteSecondaire` | `#444d57` | légendes, aides | 8,0 / 8,6 |
| `bordure` | `#5b6673` | contours des contrôles (non-texte, seuil 3) | 5,5 / 5,8 |
| `accent`, `focus` | `#4c276e` | liens, boutons, anneau de focus | 10,8 / 11,5 |
| `accentSurTexte` | `#ffffff` | texte sur accent | 11,5 |
| `attention` sur `attentionFond` | `#6b4300` sur `#fbedd5` | avertissements et erreurs d'interface | 7,5 |
| `desactive` | `#8a929b` | contrôles désactivés (exemptés de WCAG 1.4.3) | 2,9 |
| `COULEUR_PARTIS_FICTIFS` | `#1b6f7a` | **uniquement** les partis fictifs | 5,4 / 5,8 |

- **États** : survol `#ece8f1` et sélection `#d9cde6` sont des teintes de l'accent (violet très pâle). Aucun
  rouge ni vert d'état : avertissement et erreur partagent la teinte d'encre ambrée et se distinguent par une
  icône et un libellé, jamais par la seule couleur.
- **Couleur des partis fictifs** : une sarcelle sombre unique, réservée au repère « ceci est un parti » (pastille,
  bordure de fiche). Elle ne distingue pas un parti d'un autre (les sept partis ne reçoivent pas sept teintes
  : cela reviendrait à fabriquer des couleurs de camps) ; elle est absente des deux échelles (testé) et ne sert
  à aucun état. Écart minimal avec toute classe des échelles : ΔE2000 de 28 en vision normale, 10 en
  deutéranopie, 13 en protanopie, 38 en tritanopie.
- Contraste du bord de carte : les classes très claires (classe 0 : `#fbedd5`, contraste 1,04 avec la mer
  `#f1f3f5`) ne se distinguent pas du fond par la seule couleur ; la carte garde donc son contour sombre
  (`bordure`, 5,5:1) autour de chaque aplat. Exigence pour B5.
- Typographie et espacements : pile système, sans police à charger (`TYPOGRAPHIE`, `ESPACEMENTS`).
- Pas de thème sombre au J1 (reporté).

## 5. Texte sur les aplats

Texte `#14181d` (noir) ou `#ffffff` (blanc), au meilleur contraste (AA, 4,5 pour le texte courant) :

| Séquentielle | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Noir | **15,4** | **11,6** | **8,5** | **5,9** | 3,8 | 2,4 | 1,4 |
| Blanc | 1,2 | 1,5 | 2,1 | 3,0 | **4,8** | **7,5** | **12,4** |

| Divergente | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Noir | 1,5 | 3,5 | **7,5** | **15,4** | **7,7** | 3,6 | 1,6 |
| Blanc | **11,5** | **5,1** | 2,4 | 1,2 | 2,3 | **4,9** | **10,9** |

Règle : noir sur les classes 0 à 3 (séquentielle) et 2 à 4 (divergente), blanc sur les autres ; toutes les
combinaisons retenues dépassent 4,5.

## 6. Lisibilité en daltonisme (simulation)

Méthode : dichromatie complète, matrices de Machado, Oliveira et Fernandes (2009, sévérité 1) en RVB linéaire,
écart CIEDE2000 entre classes adjacentes (`couleur.ts`, recoupé par un calcul indépendant en Python ;
indications : 2 = à peine perceptible côte à côte, 10 et plus = nettement distinct). Valeurs ci-dessous : écarts
entre classes 0-1, 1-2, … 5-6.

**Séquentielle**

| Vision | 0-1 | 1-2 | 2-3 | 3-4 | 4-5 | 5-6 | minimum |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Normale | 10,1 | 9,3 | 9,8 | 12,5 | 11,6 | 12,0 | 9,3 |
| Deutéranopie | 9,9 | 8,8 | 9,4 | 12,3 | 12,0 | 12,1 | 8,8 |
| Protanopie | 10,5 | 9,9 | 10,4 | 13,1 | 11,0 | 11,3 | 9,9 |
| Tritanopie | 10,2 | 8,9 | 9,4 | 12,6 | 11,2 | 11,5 | 8,9 |

**Divergente**

| Vision | 0-1 | 1-2 | 2-3 | 3-4 | 4-5 | 5-6 | minimum |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Normale | 18,5 | 21,8 | 25,2 | 24,0 | 22,1 | 20,5 | 18,5 |
| Deutéranopie | 18,6 | 21,1 | 22,1 | 23,6 | 20,9 | 19,4 | 18,6 |
| Protanopie | 18,5 | 21,6 | 23,0 | 24,6 | 23,3 | 18,9 | 18,5 |
| Tritanopie | 18,6 | 20,7 | 18,6 | 23,8 | 21,2 | 18,1 | 18,1 |

Seuils garantis par le test : ΔE >= 8 (séquentielle) et >= 15 (divergente) pour chaque paire adjacente dans les
quatre visions. Limite : un ΔE de 9 entre deux classes adjacentes est suffisant pour comparer deux aplats
côte à côte, mais non pour identifier une classe isolée sans légende ; d'où la légende numérotée et les motifs
(section 7).

## 7. Mode à motifs et autres appuis

Les motifs (`motifs.ts`) ajoutent à chaque classe une trame propre : descripteurs seuls (forme, pas,
épaisseur), le dessin sur canvas revient à B5.

- Séquentielle : uni, points épars, points serrés, hachures montantes larges puis serrées, quadrillage large
  puis serré. Les 7 trames sont distinctes (testé).
- Divergente : le **sens** de la hachure dit le signe (`\` baisse, `/` hausse), la **densité** dit l'ampleur ;
  le centre est uni. Motifs miroirs de même densité (testé).
- Territoires sans donnée : gris neutre `#e3e5e8` avec points très espacés, distinct des 7 classes.
- À prévoir côté B5 et dev-interface : interrupteur « Motifs » dans les réglages d'accessibilité (par défaut :
  désactivé, mémorisé), et la valeur numérique de chaque territoire toujours accessible en infobulle et dans
  le tableau de lecture (déjà présent, `carte__legende`) : la carte n'est jamais le seul vecteur d'un chiffre.
- Légende : classe numérotée, bornes chiffrées (`bornesSequentielle`, `bornesDivergente`), source du domaine.

## 8. Écarts et limites à connaître

- Ocre/ambre et violet restent des teintes d'usage libre dans l'imaginaire politique ; je n'en connais aucune
  qui soit à elle seule la couleur d'une famille française, mais la neutralité peut ajouter une vérification
  auprès de non-joueurs ; le jeu d'essai chiffré est dans le test, pas dans l'opinion.
- Les valeurs sont validées par calcul (simulation, ΔE, WCAG), non par des tests avec des personnes
  daltoniennes ; à prévoir en bêta.
- Le sens fixe violet = baisse et ambre = hausse doit être rappelé dans chaque légende de calque divergent.
- L'ancienne rampe bleue `RAMPE_BLEUE` de `web/src/carte/couleurs.ts` reste en place jusqu'à B5.
