# Revue de neutralité : valeur de α, réserve P1 (tâche J1-N4, 2026-12-14)

Objet : `docs/mecanismes/POL-001.md`, section « Valeur de α » et limites P1, et `params/registre/politique.yaml`
(`politique.opinion.perception_solde`), dans l'état du commit 068def1 (branche `j1-budget-2028`). Règle de
référence : P1-c (`docs/mecanismes/revues/POL-j1-neutralite.md`, deuxième passage).

## Verdict

**P1 est levée sur la valeur, pour la fiche.** Le tableau ci-dessous en donne les conditions C1 à C4. Le
contrôle de la valeur passe dans une **réserve d'exposition, P1-d, BLOQUANTE**. Le rejet prévu n'est montré au
public qu'une fois P1-d levée.

| Élément relu | Verdict | Passage en cause | Correction |
| --- | --- | --- | --- |
| Question 1 : un rapport publié mais non borné est traité comme une absence de source | **OK**, avec une précision de rédaction (C1) | « Calcul », dernier paragraphe : « Le résultat est le même : la source ne fixe pas `α_haut` » | C1 |
| Question 2 : plafond `α_haut = 1` | **RÉSERVE** (non bloquante pour la fiche) | « Bornes et mode », repli de l'étape 4 ; colonne « Source » du registre | C1, C2, C3 |
| Variantes de sensibilité `α = 0` et triangulaire [0 ; 3,71] | **RÉSERVE** : le principe est conforme, la définition est incomplète | « Variantes de sensibilité pour les robots » | C2, C3 |
| Mode 0,5, borne basse 0, refus du modèle à 0,72 | **OK** | « Mode » et « Bornes et mode » | aucune |
| Exposition du rejet prévu au public | **RÉSERVE BLOQUANTE (P1-d)** | Encadré de tête ; limite « P1, solde public » | Conditions de la section 3 |
| Page Méthode, paragraphe sur α | à écrire | — | Texte de la section 4 |

## 1. Question 1 : la lecture de la règle

**Lecture acceptée.** Dans l'échantillon fixé par la règle (pays développés), l'intervalle du coefficient de
croissance contient 0. Le rapport n'a donc pas de borne haute finie. L'étape 3 ne donne aucun nombre, et le seul
repli écrit avant la lecture des coefficients est celui de l'étape 4. Prendre à la place le seul modèle borné
(démocraties anciennes, échantillon élargi) reviendrait à choisir l'échantillon après avoir vu les résultats. La
règle P1-c l'interdit justement. Ce refus vaut dans les deux sens : 0,72 ne déplace pas le mode, et 3,71 ne
devient pas la borne haute.

**C1 (rédaction).** La source ne se tait pas : elle ne borne pas. Ce qu'elle mesure va du côté d'un poids du solde
**au moins égal** à celui de la croissance : le solde pèse (p = 0,026), la croissance n'a pas d'effet mesurable.
La fiche et le registre doivent l'écrire, à la place de « même résultat qu'une absence de source » :

> « La source ne borne pas `α_haut` : dans les pays développés, le solde pèse sur la réélection et la croissance
> n'y a pas d'effet mesurable, et ce rapport est compatible avec des valeurs supérieures à 1. Le plafond 1 est un
> choix théorique (équivalence ricardienne). Les données ne le soutiennent pas. »

## 2. Question 2 : le plafond de 1 et les variantes

Le plafond de 1 est acceptable **comme repli écrit avant la lecture** : c'est la borne de la perception pleinement
anticipée, et il est inscrit `hypothese_de_jeu`. Il n'est pas acceptable comme constat. Son sens est connu : plus
`α_haut` est bas, moins une mesure qui creuse le déficit coûte, et moins une mesure qui le réduit rapporte. Le
plafond ne favorise aucune famille, puisque les baisses d'impôt comme les hausses de dépense peuvent creuser le
déficit. En revanche, il peut favoriser une **voie** qui finance par le déficit. Les robots doivent mesurer cet
effet, et le même terme s'applique dans les deux sens.

**C2 (définition des variantes).**

- **V-α0** : `α = 0` fixe.
- **V-haute** : triangulaire [0 ; `α_haut'`]. Son mode est au milieu, par la même règle P1-c ; avec 3,71, il vaut
  1,855. La fiche ne le précise pas aujourd'hui.
- **Plan apparié** : la valeur inscrite et les deux variantes tournent sur les mêmes graines et les mêmes mondes. Seul
  le tirage de α change.

**C3 (unité du rapport, à faire contrôler par `econometre`).** D'après la fiche, `BALCH_term` est une variation de
solde **sur le mandat**. `GDPPC_gr` est une croissance **annuelle moyenne** sur le mandat. Dans l'équation 1 bis,
`ΔS` et `Δ_i` sont deux variations de flux annuels du même type. Si ces définitions sont exactes, un point de
croissance annuelle moyenne fait environ `T` points de niveau de revenu en fin de mandat, `T` étant la durée du
mandat. Le rapport de la fiche **sous-estime** alors α d'un facteur proche de `T` (3 à 5), toujours dans le même
sens. Cela ne change ni la conclusion « non borné » ni le repli. Mais 3,71 ne serait plus « la plus haute borne
que donne la source », et 0,72 dépasserait 1 une fois converti.

**Correction.** `econometre` vérifie les deux définitions dans la source, page à l'appui :

- si elles sont confirmées, la borne de V-haute devient `α_haut' = T̄ × 3,71`, `T̄` étant la durée moyenne des mandats
  de l'échantillon, sourcée ;
- sinon, l'écart d'unité est écrit dans « Limites du calcul », avec son sens.

Les coefficients relevés restent `a_verifier` : `verificateur-sources` les contrôle avant que la page Méthode ne les
cite.

**C4.** L'encadré de tête, la limite « P1 » et le front matter (`neutralite: reserve_bloquante_P1`) passent à
« P1 levée sur la valeur (J1-N4) ; réserve d'exposition P1-d ». Côté neutralité, la fiche peut passer `validee`
une fois C1 à C4 appliquées.

## 3. Le rejet prévu dans la démo (réserve P1-d, bloquante)

**Avant la fusion de `J1-C3` : non.** `ΔS` n'est pas fourni. Une baisse du barème de l'IR n'a alors aucun perdant
et presque aucun rejet, alors que la hausse miroir paie le rejet de ses perdants. L'avantage vient de l'ordre des
lots, pas d'une source. Un biais affiché ne suffit pas, parce qu'il s'agit d'une voie favorisée par construction.
La démo interne peut montrer le rejet avec la mention « réserve P1 ».

**Repli possible (décision de `directeur-jeu` et du manager).** Afficher le rejet prévu **seulement** pour un
brouillon dont la variation mécanique de recettes est nulle, à une tolérance publiée près. Pour tout autre
brouillon, afficher « non estimé », avec le même texte dans les deux sens. La même règle vaut alors pour une hausse
et pour une baisse, et `ΔS ≈ 0` rend le terme absent légitime.

**Après `J1-C3` : oui, si les quatre conditions suivantes sont remplies.**

1. `ΔS` vient de `FIN-`, α est actif avec sa distribution inscrite, et la fenêtre `[d, d + h]` tient compte des
   comportements, des prix et de l'emploi (P1-b). Les tests « miroir du solde » et « proportionnalité » sont verts.
2. **Une campagne appariée** (scénario de référence, 200 parties) donne les résultats par voie pour la valeur
   inscrite, V-α0 et V-haute. Elle comprend aussi l'abus « financer par le déficit » mesuré dans les deux sens
   (baisse de prélèvements et hausse de dépense, avec leurs miroirs en consolidation).
3. **Critère de levée** : pour aucune voie, un verdict R1, R2 ou R7 ne change entre la valeur inscrite et
   V-haute en faveur d'une voie. En pratique :
   - une voie qui domine (échec de R1) ou dépasse 70 % (R2) avec la valeur inscrite, mais pas avec V-haute, gagne à
     cause du plafond ;
   - le statu quo qui change de rang (R7) compte de la même façon.

   V-α0 sert à mesurer le sens et l'ampleur de l'effet. Elle ne fait pas échouer le critère.
4. Le texte de la section 4 est publié sur la page Méthode avant la démo publique.

**Si le critère échoue.** Le plafond décide alors du résultat. Or il n'est pas soutenu par les données : la
clause d'audit ne permet donc pas de le « documenter sans corriger ». Le rejet prévu reste non montré au public.
L'humain choisit entre trois voies :

- une source qui borne le rapport dans l'échantillon fixé, ou une source qui mesure directement la perception du
  solde par les ménages (question 4 de la fiche) ;
- l'adoption de la fourchette de V-haute comme fourchette inscrite ;
- le repli « rejet affiché seulement à recettes constantes ».

Aucune voie n'est rééquilibrée à la main.

## 4. Texte de la page Méthode sur α

> **Le déficit dans le rejet prévu.** Une mesure change le revenu des ménages et le solde public. Le jeu compte les
> deux, avec la même règle pour une hausse et pour une baisse du déficit. Le poids du solde, α, va de 0 (le solde
> n'est pas perçu) à 1 (un euro de déficit est perçu comme un euro d'impôt futur). La valeur la plus probable est
> 0,5, au milieu, faute d'étude qui situe la perception moyenne. Cette fourchette est une **hypothèse de jeu**, pas
> une mesure. L'étude lue (Brender et Drazen, version de travail de 2006) trouve que, dans les pays développés, le
> déficit pèse sur la réélection et que la croissance n'y a pas d'effet mesurable. Elle ne permet pas de fixer une
> borne haute, et elle n'exclut pas un poids supérieur à 1. Avec un poids plus élevé, creuser le déficit coûterait
> plus cher, et le réduire rapporterait davantage. Nous publions les résultats des parties simulées par voie avec
> α = 0 et avec une fourchette plus haute, pour montrer ce qui change.

Sur cette page, « illusion fiscale » et « sanction des déficits » sont remplacés par leur description, comme dans le
texte ci-dessus. La phrase sur les parties simulées n'est publiée qu'avec les résultats de la condition 2.

## Besoins

| Réserve | Agent | Correction | Bloque |
| --- | --- | --- | --- |
| C1, C2, C4 | politologue | Rédaction, variantes complètes, front matter | `validee` de POL-001 |
| C3 | econometre, verificateur-sources | Unité de `BALCH_term` et de `GDPPC_gr`, durée moyenne des mandats ; coefficients vérifiés | V-haute ; citation sur la page Méthode |
| P1-d | testeur-de-jeu, game-designer-equilibrage | Campagne appariée et abus « financer par le déficit » dans les deux sens, après `J1-C3` | Rejet prévu montré au public ; campagnes pour R1, R2, R7 |
| P1-d, repli | directeur-jeu, manager | Décider du repli « à recettes constantes » si `J1-C3` n'est pas fusionné avant le gel | Démo publique |
| Section 4 | ux-designer, narrative-designer | Texte de la page Méthode | Démo publique |
