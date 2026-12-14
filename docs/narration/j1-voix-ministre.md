# J1-B6a : la voix de la ministre des Comptes publics (tranche B, sans règle de jeu)

Date : 2026-12-14. Auteur : narrative-designer. Références : design.md §17.6 ; revue de neutralité
`revue-paradox-j1.md` (MV1, MV4) ; ADR 0004 point 14 a ; ADR 0006 point 9.
La ministre est ici une **voix** : aucun effet sur le jeu, aucune démission, aucune règle. Si la règle de jugement de
l'hypothèse (J1-C1) est fusionnée, ses fragments de démission s'ajouteront (MV4 : lettre descriptive).

## 1. Nom de la ministre

**Aurélie Vantrenne**, choix de l'humain (ADR 0006, point 18). Personnage fictif ; `conformite` refait le contrôle
d'homonymie (Légifrance, presse, réseaux). Le nom est une donnée de contenu (`content/personnages/`, forme dans
`entites.yaml`, ADR 0008 point 4), pas une constante de code, et le joueur peut le remplacer (`docs/modding/noms.md`).

## 2. Règles d'écriture appliquées

- **Descriptif seulement** : chaque fragment dit ce qui est déposé, voté ou publié, avec des emplacements ; il ne
  juge ni le choix du joueur ni un camp. Jamais « j'avais raison », « imprudence », « irresponsable ».
- **Même formule dans les deux sens** : les montants et écarts sont des emplacements signés (`signe` = « + » ou
  « − » rendu par le formateur de l'emplacement) ; aucune formule du type « économie réussie » ou « dérapage ».
  `{solde_delta}` vaut +X ou −X dans le même fragment, sans changer un seul mot.
- **Traits** : « prudente » et « volontariste » ne sont pas écrits dans les fragments ; ils ne se lisent que par
  la manière : le fragment prudent cite la fourchette basse d'abord et dit son choix de chiffre ; le volontariste
  cite la fourchette haute d'abord. Les deux restent factuels et ont la même longueur (à 10 % près).
  Le mot « prudente » ou « volontariste » ne figure dans aucune étiquette d'option ni dans le bandeau (MV1).
- **Hypothèses** : toujours nommées « basse », « centrale », « haute », avec leur probabilité selon les
  conseillers (emplacement).
- Aucun chiffre écrit à la main. Aucun parti, aucune personne réelle, aucun slogan de camp.

## 3. Emplacements typés

| Emplacement | Type | Exemple d'affichage |
| --- | --- | --- |
| `montant` | `eur_md` (milliards d'euros, arrondi commun) | 12 Md€ |
| `delta_signe` | `eur_md_signe` (même unité, signe affiché) | +12 Md€ ou −12 Md€ |
| `segment` | `segment_id` (libellé de segment) | les locataires du parc privé |
| `mois` | `mois` (nom de mois) | octobre |
| `solde` | `eur_md_signe` | −85 Md€ |
| `probabilite` | `chance_sur_n` | 1 chance sur 4 |
| `hypothese` | `enum` : basse, centrale, haute (celle du joueur) | haute |
| `hypothese_reco` | `enum` : basse, centrale, haute (celle que la ministre recommandait) | centrale |
| `delta_segment_signe` | `pct_1d_signe` (pourcentage à une décimale, signe affiché) ; **nouveau type à créer** | +0,4 % ou −0,4 % |
| `croissance_pub`, `seuil` | `pct_1d` | 0,4 % |
| `canal` | `canal_id` (libellé du canal) | demande des ménages |
| `n_leviers` | `entier` | 3 |
| `groupe` | `groupe_id` | groupe de la majorité |

## 4. Fragments

Format de transition (proche de `content/textes/*.yaml`) : `id`, `moment`, `conditions`, `emplacements`, `texte`
(phrase complète, emplacements entre accolades, **aucune concaténation de morceaux**), `poids`. Le format définitif
suivra l'ADR 0008 (i18n) : chaque `id` devient la clé de traduction, `texte` devient un message avec paramètres
nommés et typés (équivalent d'un message ICU : `{montant, eur_md}`), et la variante prudente ou volontariste est
une condition, jamais une chaîne assemblée.

```yaml
# Voix de la ministre des Comptes publics. nom_ministre est un emplacement (donnée de contenu).
- id: ministre.atelier.base
  moment: atelier_septembre
  conditions: {}
  emplacements: {solde: eur_md_signe, n_leviers: entier}
  texte: "Voici la base à règles inchangées : le solde de l'année s'établit à {solde}. Vous composez le texte levier par levier ; {n_leviers} sont déjà modifiés."
  poids: 1

- id: ministre.atelier.mesure
  moment: atelier_modification
  conditions: {}
  emplacements: {delta_signe: eur_md_signe, segment: segment_id, delta_segment_signe: pct_1d_signe}
  texte: "Cette mesure change le solde de {delta_signe} l'an prochain. Le revenu {segment, forme, de} est celui qui change le plus ({delta_segment_signe})."
  poids: 1

- id: ministre.depot.prudente
  moment: depot_octobre
  conditions: {trait: prudente}
  emplacements: {hypothese: enum, probabilite: chance_sur_n, mois: mois}
  texte: "Je présente d'abord la fourchette basse. Pour l'hypothèse {hypothese}, vos conseillers donnent {probabilite} ; elle sera jugée en {mois}."
  poids: 1

- id: ministre.depot.volontariste
  moment: depot_octobre
  conditions: {trait: volontariste}
  emplacements: {hypothese: enum, probabilite: chance_sur_n, mois: mois}
  texte: "Je présente d'abord la fourchette haute. Pour l'hypothèse {hypothese}, vos conseillers donnent {probabilite} ; elle sera jugée en {mois}."
  poids: 1

- id: ministre.depot.reco_prudente
  moment: depot_recommandation
  conditions: {trait: prudente}
  emplacements: {hypothese: enum, seuil: pct_1d}
  texte: "Je recommande l'hypothèse {hypothese}, qui correspond à une croissance du premier trimestre d'au moins {seuil} dans l'estimation provisoire."
  poids: 1

- id: ministre.depot.reco_volontariste
  moment: depot_recommandation
  conditions: {trait: volontariste}
  emplacements: {hypothese: enum, seuil: pct_1d}
  texte: "Je recommande l'hypothèse {hypothese}, qui correspond à une croissance du premier trimestre d'au moins {seuil} dans l'estimation provisoire."
  poids: 1

- id: ministre.vote.adopte
  moment: vote_decembre
  conditions: {issue: adopte_par_vote}
  emplacements: {groupe: groupe_id, delta_signe: eur_md_signe}
  texte: "Le texte est adopté par vote. Le {groupe} a voté pour ; l'effet sur le solde est de {delta_signe}."
  poids: 1

- id: ministre.vote.article_49_3
  moment: vote_decembre
  conditions: {issue: engage_49_3}
  emplacements: {mois: mois}
  texte: "Le Premier ministre engage la responsabilité du Gouvernement sur ce texte (article 49, alinéa 3 de la Constitution). Une motion de censure peut être déposée ; le texte est adopté si elle ne l'est pas, et le résultat est connu en {mois}."
  poids: 1

- id: ministre.loi_speciale.annonce
  moment: loi_speciale
  conditions: {issue: pas_de_budget_adopte}
  emplacements: {mois: mois}
  texte: "Aucun budget n'est adopté. Une loi spéciale reconduit en {mois} la législation en vigueur ; un texte de reprise pourra être déposé ensuite."
  poids: 1

- id: ministre.loi_speciale.effet
  moment: loi_speciale
  conditions: {issue: pas_de_budget_adopte, bareme_non_indexe: vrai}
  emplacements: {delta_signe: eur_md_signe}
  texte: "Sans indexation du barème ni des seuils, l'écart au solde de la base est de {delta_signe} sur l'année."
  poids: 1

- id: ministre.bilan.tenue
  moment: bilan_avril
  conditions: {hypothese_tenue: vrai}
  emplacements: {hypothese: enum, croissance_pub: pct_1d, seuil: pct_1d, canal: canal_id}
  texte: "L'hypothèse {hypothese} est tenue : la croissance publiée est de {croissance_pub}, pour un seuil de {seuil}. Le canal qui pèse le plus dans l'écart est {canal}."
  poids: 1

- id: ministre.bilan.non_tenue
  moment: bilan_avril
  conditions: {hypothese_tenue: faux}
  emplacements: {hypothese: enum, croissance_pub: pct_1d, seuil: pct_1d, canal: canal_id}
  texte: "L'hypothèse {hypothese} n'est pas tenue : la croissance publiée est de {croissance_pub}, pour un seuil de {seuil}. Le canal qui pèse le plus dans l'écart est {canal}."
  poids: 1

- id: ministre.bilan.reco_aussi_echouee
  moment: bilan_avril
  conditions: {reco_suivie: faux, reco_tenue: faux}
  emplacements: {hypothese_reco: enum}
  texte: "L'hypothèse {hypothese_reco} que je recommandais n'aurait pas été tenue."
  poids: 1

- id: ministre.bilan.reco_aussi_tenue
  moment: bilan_avril
  conditions: {reco_suivie: faux, reco_tenue: vrai}
  emplacements: {hypothese_reco: enum}
  texte: "L'hypothèse {hypothese_reco} que je recommandais aurait été tenue."
  poids: 1
```

## 5. Couverture

| Moment | Fragments | Conditions couvertes |
| --- | --- | --- |
| Atelier (septembre, modification) | 2 | toujours |
| Dépôt (octobre) et recommandation | 4 | prudente et volontariste, chacune avec la même longueur |
| Vote ou 49.3 (décembre) | 2 | adopté par vote ; 49.3 engagé. Cas « censuré » à ajouter dès que le moteur expose l'issue (aucune formule jugeante) |
| Loi spéciale | 2 | sans budget adopté ; barème non indexé |
| Bilan d'avril | 4 | tenue ; non tenue ; recommandation non suivie, qu'elle aurait été tenue ou non |
| **Total** | **14** | |

Cas non couverts, à ajouter si le moteur les expose : budget rejeté puis texte de reprise ; censure adoptée ; aucun
budget déposé (décision du joueur : un fragment « aucune hypothèse défendue » de même ton) ; lettre de démission
(dépend de la règle J1-C1, MV4 : écart publié, canal, mention de la recommandation aussi échouée, jamais « j'avais
raison » ni « imprudence »).

## 6. Pour la relecture

- `neutralite` : vérifier la symétrie prudente/volontariste (même structure, même longueur), l'absence de verbe de
  valeur, et que `delta_signe` s'affiche de la même façon pour une hausse et une baisse.
- `ux-designer` : la lecture du trait par le joueur ne dépend que de l'ordre des fourchettes ; confirmer que cela
  suffit à porter le caractère (sinon, un portrait ou un geste, sans mot de jugement).
- `dev-interface` : rendu des types d'emplacement (`eur_md`, `chance_sur_n`, `pct_1d`) par le formateur de
  locale, jamais par concaténation.

## 7. Corrections de la revue de neutralité (J1-N3, section 7)

- **N13** : `atelier.mesure` ne dit plus « le segment le plus touché » (« touché » se lit comme une perte). La phrase
  est « Le revenu {segment, forme, de} est celui qui change le plus ({delta_segment_signe}). » : l'emplacement est
  signé, la même phrase sert pour un gain et pour une perte. Le type `pct_1d_signe` est à créer par `dev-interface`.
- **N14** : `ministre.bilan.reco_aussi_tenue` ajouté. Le texte est le même que `reco_aussi_echouee`, sauf la
  négation, sans « non plus » ni « j'avais raison ». Les deux fragments s'affichent quand le joueur n'a pas suivi la
  recommandation (`reco_suivie: faux`), que l'hypothèse recommandée ait été tenue ou non. J'ai retiré la condition
  `hypothese_tenue: faux` de `reco_aussi_echouee` : avec elle, le fragment ne s'affichait que quand le joueur avait
  échoué, et la symétrie avec `reco_aussi_tenue` était rompue. **`neutralite` confirme ce choix.** La clé est renommée
  `hypothese_reco` dans les deux fragments ; `hypothese` ne désigne plus que celle du joueur.
- **N15** : l'engagement de responsabilité est prononcé par le **Premier ministre** (Constitution, article 49,
  alinéa 3). La ministre le décrit et n'engage rien. Le texte nomme la source juridique ; c'est une référence
  de droit, pas une valeur de jeu. `institutions-fr` confirme la formulation et `neutralite` accepte la référence
  d'article écrite dans le texte.
