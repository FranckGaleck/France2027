# Pré-enregistrement C1 : règle 4 de D2 (part de l'effet sur le dernier décile) et chiffrage des biais de comportement (BIAIS-COMMUN)

- Auteur : econometre (tâche J1-C1-R1 ; réserves R-F2a et R-F4 de la revue de neutralité J1-N9 ; décision
  BIAIS-COMMUN du manager, `validation/decisions.yaml`)
- Date : 2026-12-15
- Statut : écrit **avant tout calcul**. Aucune variation de CSG, de TVA, d'IS, d'allègement ou de carbone n'a été
  calculée dans le moteur ni par foyer ; aucun écart de comportement n'a été chiffré. Ce que je savais en
  écrivant : les fiches FIS-002 à FIS-005 et TRA-001, les cas chiffrés qu'elles donnent, le diagnostic B10
  (foyers des tranches à 41 % et 45 % à 0,61 et 0,45 de la valeur publiée), l'estimation de la neutralité pour l'IS
  (écart d'environ 17 % au bord du domaine, sans transposition).
- Les mesures sont lancées après C1-4. Après le commit, rien n'y change sans décision écrite dans
  `validation/decisions.yaml`.
- **Amendé le 2026-12-15, avant tout calcul** (§ 4, amendement A1) : alignement sur la décision de l'humain du
  2026-12-15 (ADR 0006, point 40 ; `docs/equipe.md`, « Exposition des leviers »). Les passages remplacés sont
  marqués « [amendé, § 4] » et gardent leur texte d'origine.

## 1. Règle 4 de D2 : part de l'effet mécanique sur le dernier décile

Règle (annexe du périmètre de la démo, §2.1) : si plus de la moitié de l'effet mécanique d'un levier, mesuré par
econometre sur la population du jeu, tombe sur le dernier décile de RFR par part, le levier est `ferme_biais`
jusqu'à B10.

### 1.1 Mesure pour `csg` (FIS-002)

- **Réglages mesurés séparément** (R-F2a) : `δ_a` seul, `δ_r` seul, `δ_p` seul, puis les trois ensemble, chacun à
  +0,01 puis à −0,01. Assiettes centrales de `macro.json`, législation de départ.
- **Effet par foyer** : `ΔCSG_f` de FIS-002, équation 5, avec les `κ` calculés au chargement (sorties
  `csg_variation_foyer_euros`).
- **Population** : populations des graines 1 à 30 (`pipeline.population.construire`, comme B10 et IR-REC) ;
  verdict sur la médiane, intervalle [q10 ; q90] rapporté. La population du paquet du jeu (`data/jeu/menages.json`)
  est rapportée à part, c'est elle que le joueur voit.
- **Dernier décile** : foyers dont le RFR par part dépasse la borne du 9e dixième publiée du PAR_003 national
  (`dgfip-ir-deciles-rfr-part`, onglet de l'année de la population), comme IR-REC et B10. Rapportée aussi : la part
  du décile défini par le classement interne pondéré de la population.
- **Part** : `S = Σ_{f ∈ D10} w_f ΔCSG_f / Σ_f w_f ΔCSG_f` (sommes dans l'ordre D7). FIS-002 est linéaire : `S` est la
  même pour +0,01 et −0,01 ; un écart de plus de 1e-9 est un défaut du moteur, signalé à dev-moteur.
- **Correction du sommet** (la population sous-représente le sommet, et `δ_p` sous-estime sa part, R-F2a) :
  - si la reconstruction de la population avec les marges du taux marginal (correction C-B10-b, décision de
    l'humain du 2026-12-14) est intégrée au moment de la mesure, `S` est mesurée sur elle, sans autre correction ;
  - sinon, `S_c` est calculée en plus : poids des foyers des tranches marginales 4 et 5 multipliés par le rapport
    publié / simulé du nombre de foyers de leur tranche (tableau `dgfip-ir-taux-marginal`, même calcul que B10),
    `κ` recalculés sur ces poids, puis même formule. La décision porte sur `max(S, S_c)` : le biais connu va dans
    un seul sens, vers le bas.
- **Décision** [amendé, § 4, A1.2], par réglage et pour le levier entier :
  - médiane > 0,5 : sous R1, `ferme_biais` jusqu'à B10 ;
  - q10 ≤ 0,5 < q90 avec une médiane ≤ 0,5 : « incertain », proposé `ferme_biais` à la neutralité, qui relit ;
  - q90 ≤ 0,5 : la règle 4 ne s'applique pas.
  - Si `δ_p` seul est sous R1 et le levier entier ne l'est pas, seul le réglage séparé `δ_p` suit R1 (réserve N1 de
    la revue du périmètre) ; `trajectoire_csg` hérite de l'état du réglage qu'elle déplace.
- **Rapport** : par réglage, `S` (et `S_c`), médiane et [q10 ; q90], la part de chaque dixième (pour la vue
  « Gagnants et perdants »), le sha du commit et l'empreinte des populations.

### 1.2 Mesure pour `impot_fortune` [amendé, § 4, A1.3]

- Aucune fiche n'en calcule l'effet par foyer, et la population n'a pas de colonne de patrimoine. La mesure n'est
  donc pas faisable sur la population du jeu à cette date : statut « non mesurable », et le levier reste
  `ferme_biais` (déjà fixé par la neutralité, N1).
- Dès qu'une fiche (ISF et IFI) donne l'effet mécanique par foyer ou par segment, la même formule `S` s'applique,
  avec le même dernier décile et la même correction du sommet.
- Si la fiche ne descend qu'aux segments, `S` est la part des segments du dernier décile (les segments sont
  formés par dixième de RFR par part).

## 2. Biais de comportement omis (décision BIAIS-COMMUN)

Règle (manager, 2026-12-15) : quand un comportement omis par la fiche fait un écart de plus de 5 % de l'effet
mécanique au bord du domaine du levier, dans un sens ou dans l'autre, le levier porte un biais affiché, rédigé pour
la hausse comme pour la baisse.

### 2.1 Forme commune du chiffrage

- Chiffrage **analytique**, hors moteur, à partir de l'effet mécanique de la fiche et d'une élasticité sourcée :
  `e(δ) = (ΔR_avec_comportement(δ) − ΔR_mécanique(δ)) / |ΔR_mécanique(δ)|`, pris aux **deux bords** du domaine de
  validité de la fiche (`+δ_max` et `−δ_max`).
- L'élasticité est prise à sa centrale, à sa borne basse et à sa borne haute du registre, avec le facteur de
  transposition `T` écrit (centrale, basse, haute ; `hypothese_de_jeu` s'il n'est pas sourcé).
- **Décision** : biais affiché si `|e|` dépasse 0,05 à l'un des deux bords, **avec l'élasticité et `T` à leur
  centrale**. Les valeurs aux bornes sont publiées dans le rapport, sans entrer dans la décision. La même règle vaut
  pour tous les leviers.
- **Élasticité absente ou non vérifiée** [amendé, § 4, A1.1] à la date de la mesure : statut « non chiffré ». Le levier ne remplit pas la
  condition d'ouverture tant que l'écart n'est pas chiffré ou que le manager n'a pas décidé par écrit d'un biais
  affiché par défaut. Aucun chiffre n'est inventé pour l'éviter.
- Ce chiffrage ne change aucun résultat du moteur : il décide seulement de l'affichage.

### 2.2 IS (`impot_societes`, FIS-004) — en premier

- Bord du domaine : `δ_n = ±0,03` (FIS-004). Effet mécanique `δ_n B_25`, `B_25` assiette centrale de `macro.json`,
  taux de départ `τ_0 = 0,25`.
- **Comportement 1, bénéfices déclarés** : `B(δ) = B_25 exp(−100 β T δ)`, `β` semi-élasticité des bénéfices déclarés
  au taux, en % par point (`mobilite.benefices.semi_elasticite`, registre : 0,8 ; fourchette 0,8 à 1,4 ;
  Heckemeyer et Overesch 2017, Beer, de Mooij et Liu 2018, à vérifier) ;
  `ΔR = (τ_0 + δ) B(δ) − τ_0 B_25`. Facteur de transposition `T` : part de l'assiette au taux normal déclarée par des
  sociétés de groupes multinationaux (seul champ de l'élasticité) ; centrale et bornes à sourcer (DGFiP, Insee) ;
  à défaut, `T` = 1 en borne haute et 0,5 en centrale et borne basse, `hypothese_de_jeu` écrite ici.
- **Comportement 2, coût du capital** : l'investissement répond au coût du capital (élasticité de long terme
  −0,44, `insee-g2017-04-mesange`, p. 44), canal absent de MAC-001 au J1. Chiffrage informatif, hors décision tant
  que le passage du taux d'IS au coût d'usage n'est pas sourcé : `Δln I = −0,44 × Δln c`, avec
  `Δln c ≈ θ Δτ / (1 − τ_0)` et `θ` part du rendement du capital soumise à l'IS (à sourcer), puis effet sur
  l'excédent brut d'exploitation à l'horizon de 3 ans par le multiplicateur d'investissement de MAC-001
  (variante (a) de MULT-VARIANTES).
- Rapport : `e` aux deux bords pour le comportement 1 (décision) et le comportement 2 (information).

### 2.3 CSG (`csg`, FIS-002)

Bord du domaine : `δ = ±0,02` par assiette (FIS-002). Chiffrage par assiette, puis pour le levier entier (somme des
écarts sur la somme des effets mécaniques).

- **Activité** (`δ_a`) : réponse du revenu d'activité déclaré au taux de rétention, élasticité `ε` =
  `comportement.eri.ensemble` (0,02 ; 0 à 0,1 ; Cabannes, Houdré, Landais), sans transposition (étude française).
  `Δln B_a = −ε δ / (1 − τ_m)` ; l'écart compte la perte sur **tous** les prélèvements assis sur ce revenu
  (CSG, cotisations, IR), puisque le solde public affiché les contient : `e_a = −ε τ_m / (1 − τ_m) × (1 + δ / τ_m)`
  à l'ordre 1, avec `τ_m` taux marginal effectif moyen sur les revenus d'activité, à sourcer (borne basse 0,4,
  borne haute 0,6, centrale 0,5, `hypothese_de_jeu` faute de source).
- **Remplacement** (`δ_r`) : aucune réponse de base à court terme (FIS-002) ; `e_r = 0`, écrit.
- **Patrimoine** (`δ_p`) : élasticité des revenus du capital déclarés (réalisations, dividendes) au taux ; source à
  inscrire (évaluations du PFU de France Stratégie, comité d'évaluation de la fiscalité du capital). Tant qu'elle
  n'est pas vérifiée : « non chiffré » (règle du § 2.1).

### 2.4 TVA (`tva_taux_normal`, FIS-003)

- Bord du domaine : `δ_n = ±0,02`. Effet mécanique selon la définition déclarée par FIS-003 (brute ou nette de la
  TVA des administrations).
- Comportement omis : répercussion partielle sur les prix, qui réduit l'assiette hors taxes :
  `x = (1 − φ_sens) δ / (1 + τ_0)`, `ΔR = (τ_0 + δ) B (1 − x) − τ_0 B`, d'où `e = −(τ_0 + δ)(1 − φ_sens) / (1 + τ_0)`.
  `φ_sens` : répercussion d'une hausse et d'une baisse du taux normal, prises chacune dans la source qui l'établit
  (TVA-RESTO, Benzarti et Carloni ; Benzarti et al. pour l'asymétrie ; `a_verifier`). Une valeur établie sur une
  baisse ciblée (restauration) n'est appliquée au taux normal qu'avec un facteur de transposition écrit. Une
  asymétrie n'est retenue que sourcée et relue par neutralite ; sans source de l'asymétrie, la même `φ` est prise
  dans les deux sens.
- Le volume de consommation n'est pas un comportement omis : il est dans la couche « total » de MAC-001.
- Tant que la source n'est pas vérifiée : « non chiffré ».

### 2.5 Allègements de cotisations (`allegements_cotisations_patronales`, TRA-001)

- Bord du domaine : 10 points de taux sur une tranche (TRA-001). Effet mécanique : coût des allègements (TRA-001,
  section 2).
- La réponse de l'emploi n'est pas omise (TRA-001, couche « total ») : elle n'entre pas dans `e`.
- Comportement omis : déformation de la distribution des salaires autour des seuils et des barèmes dégressifs
  (tassement, « trappe à bas salaires », TRA-001 « Limites »), qui change l'assiette éligible. Élasticité à sourcer
  par eco-travail (évaluations des allègements généraux ; TEPP, LIEPP). Tant qu'elle n'est pas vérifiée :
  « non chiffré ».

### 2.6 Carbone (`accises_energie_carbone`, FIS-005), pour mémoire

- Le levier porte déjà le biais « les émissions ne réagissent pas au prix ». Chiffrage pour le rapport, sans
  changer la décision : bord `c − c_0 = ±15 €/tCO2` ; `E(c) = E_0 (p(c) / p_0)^{η}`, `η` élasticité-prix de court
  terme de la demande de carburants et de combustibles (`labandeira-labeaga-lopez-otero-2017`, à vérifier ;
  facteur de transposition à la France écrit), `p` prix moyen TTC des énergies fossiles taxées (à sourcer).

## 3. Ordre et rapport

1. Après C1-4 : mesures du § 1.1 (et § 1.2 si une fiche existe), puis chiffrages du § 2 dans l'ordre IS, CSG, TVA,
   allègements, carbone.
2. Un rapport par levier, publié dans `validation/rapports/` avec le sha du commit, joint à la proposition de
   changement d'état faite au manager. `neutralite` relit tout passage depuis `ferme_biais` et la mesure de la
   règle 4 jointe à tout passage à `ouvert`.

## 4. Amendement A1 (2026-12-15, econometre, J1-C1-R3), avant tout calcul

Motif : décision de l'humain du 2026-12-15 (ADR 0006, point 40 ; `docs/equipe.md`, « Exposition des leviers ») :
on préfère ouvrir un levier avec une valeur `hypothese_de_jeu` et sa fourchette, expliquées dans « Pourquoi ce
chiffre ? ». On ne le ferme que si son chiffre serait faux d'un facteur important (cas du sommet de l'IR) ou
contredirait en public un chiffrage officiel. Le point 40 remplace la règle « exposition si et seulement si épisode
vert ou biais affiché ».

État au moment de l'amendement : aucune mesure du § 1 et aucun chiffrage du § 2 n'ont été faits. Aucune variation de
CSG, de TVA, d'IS, d'allègement ou de carbone n'a été calculée, ni dans le moteur ni par foyer. Les règles
ci-dessous sont donc fixées sans connaître leur résultat. Comme le reste du fichier, elles ne changent plus sans
décision écrite dans `validation/decisions.yaml`, à consigner par le manager.

### A1.1 Élasticité non vérifiée (remplace la dernière phrase du premier paragraphe « Élasticité absente ou non vérifiée » du § 2.1)

- Une élasticité absente, ou dont la source n'est pas `verifiee`, **ne ferme plus le levier**. L'écart est
  « non chiffré », et le levier porte un **biais affiché « non chiffré »**, rédigé pour la hausse comme pour la
  baisse, avec le même texte et la même place à l'écran. Exemple de forme, que `narrative-designer` écrit : « Dans
  cette version, <comportement> ne réagit pas au taux, ni à la hausse ni à la baisse. L'écart n'est pas encore
  chiffré. »
- Le texte nomme le comportement omis (§ 2.2 à 2.6), jamais le sens supposé de l'écart. Si la littérature indique
  un sens, il n'est écrit qu'avec une source vérifiée.
- Le biais « non chiffré » devient chiffré, selon la règle de décision du § 2.1 (|e| > 0,05 à un bord), dès que
  l'élasticité est vérifiée. Si |e| ≤ 0,05 aux deux bords avec l'élasticité et `T` à leur centrale, le biais
  affiché est retiré. Les deux transitions suivent la même règle dans les deux sens.
- Un levier ne reste fermé pour ce motif que dans un cas : le comportement omis rendrait son effet faux d'un facteur
  important, et c'est établi par une source vérifiée. Le seuil est celui de l'A1.2 (facteur 1,5), soit |e| ≥ 0,5 à un
  bord avec les centrales. Sans élasticité vérifiée, ce cas ne peut pas être établi, et le levier s'ouvre avec le
  biais « non chiffré ».
- Leviers concernés à cette date : `impot_societes` (β, `mobilite.benefices.semi_elasticite`, source
  `a_verifier`) ; `csg` sur le patrimoine (`δ_p`, élasticité non inscrite) ; `tva_taux_normal` (`φ_sens`, source
  `a_verifier`) ; `allegements_cotisations_patronales` (élasticité non inscrite) ; `accises_energie_carbone`
  (`labandeira-labeaga-lopez-otero-2017`, `a_verifier`), qui porte déjà son biais. Pour `csg` sur l'activité,
  `comportement.eri.ensemble` (source `a_verifier`) suit la même règle.

### A1.2 Règle 4 de D2 relue avec le point 40 (remplace la « Décision » du § 1.1)

La règle 4 protégeait contre le biais connu du sommet de la population (B10 : foyers des tranches à 41 % et 45 % à
0,61 et 0,45 de la valeur publiée). Le point 40 garde la fermeture dans ce seul cas : un chiffre faux d'un facteur
important. La part `S` n'est donc plus, à elle seule, un motif de fermeture. Mesures inchangées (§ 1.1 : `S`, `S_c`,
médiane, [q10 ; q90], par réglage et pour le levier entier). En plus :

- `F_tot = ΔR_c / ΔR` : effet mécanique total avec les poids du sommet corrigés (même correction que `S_c`), sur
  l'effet total sans correction, en médiane sur les graines 1 à 30. Si la reconstruction C-B10-b est intégrée,
  `F_tot = 1` et `S_c = S` par construction.
- `F_D10 = S_c / S` : facteur sur la part du dernier décile.

Décision, la même pour tout levier et dans les deux sens (FIS-002 est linéaire, les facteurs ne dépendent pas du
signe) :
1. `max(F_tot, 1 / F_tot) ≥ 1,5` : l'effet total est faux d'un facteur important. Le réglage reste `ferme_biais`
   jusqu'à B10 (R1).
2. Sinon, si `F_D10 ≥ 1,5` : le réglage s'ouvre, si ses autres conditions sont remplies. La vue « Gagnants et
   perdants » de ce réglage par dixième reste sous R1 (`bareme_ir.lies_a_r1` : `vue_par_decile`). Le biais du
   sommet est affiché avec `S` et `S_c`, dans les deux sens.
3. Sinon : ouverture. Si `|F_D10 − 1| > 0,05`, le biais du sommet est affiché, chiffré, comme au point 2.
4. Le seuil de 1,5 est une **hypothèse de contrôle** fixée ici, sans source. Il est sous les deux facteurs du cas
   de référence du point 40 (1 / 0,61 = 1,64 et 1 / 0,45 = 2,2), qui serait donc fermé. `neutralite` le relit dans
   sa revue par lot, et le manager le confirme ou le remplace par décision écrite avant la mesure.

Le cas « incertain » du § 1.1 (q10 ≤ 0,5 < q90) disparaît : il ne portait que sur `S`.

### A1.3 `impot_fortune` (remplace le § 1.2), revu selon la même règle

Constat :
- aucune fiche n'existe (famille FIS, `id: null`) ;
- la population n'a pas de colonne de patrimoine ;
- l'effet mécanique d'un impôt sur la fortune vient presque tout entier du sommet.

Lecture avec le point 40 :
1. **Aujourd'hui, le levier est fermé faute de fiche, pas par la règle 4.** Aucun mécanisme n'est codé sans fiche
   validée (`AGENTS.md`). L'état proposé est `ferme`, avec le motif « pas de fiche », et non `ferme_biais`. Le texte
   affiché dans les deux sens reste celui des leviers fermés.
2. **Quand une fiche existera**, deux cas :
   - (a) l'effet est calculé sur la population du jeu, à partir des revenus du sommet de l'IR. Le chiffre serait
     faux d'un facteur important : c'est le cas du sommet nommé par le point 40, et on applique A1.2, point 1, avec
     `F_tot` mesuré. Le levier reste `ferme_biais` jusqu'à B10 tant que `max(F_tot, 1 / F_tot) ≥ 1,5`.
   - (b) l'effet est calculé par segment sur des données publiées de patrimoine taxable (par exemple les
     statistiques de l'IFI de la DGFiP), indépendantes du sommet de la population. Le levier s'ouvre aux conditions
     communes : rendement d'un point dans la fourchette d'un contrôle `RDT-` gelé avant calcul (référence publiée
     de l'IFI, et de l'ISF pour la variante, à inscrire par décision écrite), valeurs `hypothese_de_jeu` expliquées,
     et biais de comportement (A1.1, épisodes ISF-IFI-2018).
3. **Conséquences proposées pour `params/jeu/perimetre/demo.yaml`**, que je ne modifie pas. Le changement d'état
   revient au manager, après relecture de `neutralite` :
   - `impot_fortune` : passer de `etat: ferme_biais` à `etat: ferme`, motif « pas de fiche » ;
   - remplacer la condition « contrôle du sommet de la distribution (B10) » par le choix (a) ou (b) ci-dessus ;
   - n'ôter `impot_fortune` de `bareme_ir.lies_a_r1` que si la fiche retient (b) ;
   - la paire `retraites_patrimoine` ne dépend alors plus de B10 par principe, mais de la fiche et de son contrôle.
     La règle de la paire indivisible (les deux leviers ou aucun) ne change pas.

## Historique

- 2026-12-15 : création (econometre, J1-C1-R1), avant tout calcul.
- 2026-12-15 : amendement A1 (econometre, J1-C1-R3), avant tout calcul : élasticité non vérifiée, règle 4 de D2
  relue avec le point 40 de l'ADR 0006, `impot_fortune`.
