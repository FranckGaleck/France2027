# Spécification : contrôle du rendement d'un point des leviers exposés

- Auteur : econometre (tâche J1-B10), 2026-12-14
- Décision servie : ADR 0006, points 5 et 6 ; `docs/ROADMAP.md`, J1, critère « rendement d'un point de chaque
  levier exposé, dans la fourchette des chiffrages publiés ».
- Données gelées : `validation/specifications/rendement-d-un-point.yaml` (références, transports, marges,
  fourchettes), **gelé avant tout calcul** du rendement d'un point dans le moteur.
- Ce fichier ne change plus sans décision écrite dans `validation/decisions.yaml`.

## 1. Objet

Un levier exposé au public produit, pour une unité (un point de taux, 1 %, 10 € par tonne), un effet statique
sur les recettes ou les dépenses publiques. Ce contrôle vérifie que cet effet est dans la fourchette des
chiffrages publiés. Il ne valide pas les effets de comportement ni les effets macroéconomiques : ceux-ci relèvent
des épisodes (CICE, IR-2020, et, en J1b, ISF-IFI-2018, RETR-2010, TAUX-2022).

C'est un contrôle de **calibrage mécanique**. Il ne remplace pas un épisode de validation.

## 2. Grandeur mesurée dans le moteur

Pour chaque contrôle `c` du fichier gelé :

1. **État** : état initial du moteur (mois 0, aucune commande), pour chaque membre de l'ensemble : graines 1 à 30
   de la population pour les leviers des ménages (comme IR-REC) ; membres de l'ensemble des conseillers pour les
   blocs macro, quand ils existent.
2. **Variation** : on applique `+1 unité` au seul paramètre légal du levier (les autres paramètres sont
   inchangés), puis `−1 unité`, chacune sur une copie de l'état initial.
3. **Mesure** : différence de la grandeur `grandeur` du contrôle entre l'état modifié et l'état initial, dans la
   **première année pleine**, sans effet de comportement ni bouclage macroéconomique (effet mécanique,
   première ronde). La grandeur est exactement celle de la source : par exemple, droits simples de l'IR pour le
   barème ; valeur du point au sens de la DSS pour la CSG ; TVA nette théorique, brute ou nette des
   administrations publiques, pour la TVA (le moteur déclare sa définition, la fourchette correspondante
   s'applique).
4. **Millésime** : le moteur déclare le millésime `m0` de l'assiette de son état initial (2024 pour l'IR). La
   fourchette du fichier est transportée de `m` à `m0` par la règle du champ `transport` (§ 3).
5. **Ce que la mesure ne lit jamais** : les cibles et témoins des épisodes ; aucun paramètre n'est réglé sur ce
   contrôle (un réglage ferait du contrôle une contrainte de construction, sans valeur de vérification).

## 3. Fourchette et verdict

- **Transport** : `n = m0 − m` ; facteurs `(1 + g_bas)^n` et `(1 + g_haut)^n` ; le plus petit multiplie la borne
  basse, le plus grand la borne haute. Pour RDT-IR-T5, le transport de 2012 à 2024 est un facteur explicite
  (1,2815 à 2,0), déjà appliqué à la fourchette du fichier.
- **Verdict** (`regle_verdict` du fichier) : médiane de l'effet de `+1` dans la fourchette, intervalle
  [q10 ; q90] qui la recoupe ; même règle pour la valeur absolue de l'effet de `−1` ; écart relatif des deux
  médianes au plus `asymetrie_max`. Trois conditions remplies : « réussi ». Sinon : « échec », sans
  ajustement.
- **Statuts** :
  - `evaluable` : verdict ordinaire.
  - `ordre_de_grandeur` (RDT-IR-T2, RDT-CARBONE : chiffrages composites) : verdict ordinaire ; un « réussi » est
    affiché « rendement contrôlé en ordre de grandeur ».
  - `non_evaluable` (RDT-IR-T3, RDT-IR-T4, RDT-EMPLOI-PUBLIC) : aucune référence publiée trouvée ; verdict
    « non évaluable », qui vaut un échec pour l'exposition (§ 5). Une référence ne s'ajoute que par décision
    écrite, **avant** que le moteur ait calculé l'effet du levier.

## 4. Tableau des contrôles gelés

| Contrôle | Unité | Référence publiée (source, page) | Valeur par unité | Fourchette (millésime) | Statut |
| --- | --- | --- | --- | --- | --- |
| RDT-IR-T5 (45 %) | 1 point | AN, rapport d'information n° 2172 (2014), p. 51-52 : 343,6 M€ pour 4 points, revenus 2012 | 85,9 M€ (2012) | 99 à 189 M€ (2024) | evaluable |
| RDT-IR-T2 (11 %) | 1 point | Fipeco, réformes du quinquennat (2022), p. 7 et 9 : 5,4 Md€ pour la réforme de 2020 (composite) | 1,8 Md€ (2020) | 1,17 à 2,43 Md€ (2020) | ordre_de_grandeur |
| RDT-IR-T3 (30 %) | 1 point | aucune | — | — | non_evaluable |
| RDT-IR-T4 (41 %) | 1 point | aucune | — | — | non_evaluable |
| RDT-CSG | 1 point, tous les taux | DSS, REPSS Financement (PLACSS 2024), p. 31 : 17,6 Md€ ; Fipeco, IR et CSG (2026), p. 5 : 18 Md€ (2025) | 17,6 Md€ (2024) | 16,72 (2024) à 18,9 (2025) Md€ | evaluable |
| RDT-TVA-NORMAL | 1 point du taux de 20 % | Fipeco, TVA (2026), p. 3, d'après la DG Trésor : 8,9 Md€ brut, 11,5 / 14 net des APU ; Trésor-Éco n° 371 (non ouvert) | 8,9 brut ; 7,31 net (2025) | brut 8,28 à 9,52 ; net 6,80 à 8,03 Md€ (2025) | evaluable |
| RDT-IS | 1 point | Fipeco (2022), p. 1 et 9, d'après le RESF du PLF 2022 : 11,1 Md€ pour 8,33 points | 1,332 Md€ (2022) | 1,0 à 1,665 Md€ (2022) | evaluable |
| RDT-ALLEG-MALADIE | 1 point de réduction | DSS, REPSS Financement, p. 46, tableau 1 : 26,4 Md€ pour 6 points | 4,40 Md€ (2024) | 3,96 à 4,84 Md€ (2024) | evaluable |
| RDT-ALLEG-RG | 1 % du coefficient | même tableau : 39,4 Md€ | 0,394 Md€ (2024) | 0,355 à 0,433 Md€ (2024) | evaluable |
| RDT-CARBONE | + 10 €/t CO2 | Sénat, rapport général n° 108 (2017-2018), t. III, annexe 11, section III : 3,7 Md€ ; Fipeco (2022), p. 8 : 14 Md€ (composites) | ≤ 2,51 à 2,62 Md€ | 1,26 à 2,75 Md€ (2018) | ordre_de_grandeur |
| RDT-POINT-INDICE | + 1 % | Sénat, avis n° 134 (2023-2024), t. V, tableau : 7,6 Md€ pour + 3,5 % | 2,171 Md€ (2023) | 1,954 à 2,389 Md€ (2023) | evaluable |
| RDT-EMPLOI-PUBLIC | 10 000 ETP | aucune | — | — | non_evaluable |
| RDT-MINIMA | + 1 % | DREES, Minima sociaux 2025, fiche 07, p. 79, tableau 1 : 31 625 M€ (2023) (page corrigée, addendum A1) | 0,316 Md€ (2023) | 0,300 à 0,332 Md€ (2023) | evaluable |

Les marges de méthode (5 à 35 %) et les croissances admises de l'assiette sont des **hypothèses de contrôle**,
écrites et justifiées dans le fichier gelé. Elles ne sont pas tirées d'une source.

## 5. Règle de la CI : un levier exposé passe ce contrôle

Mise en œuvre : devops (contrôle de CI) et econometre (évaluateur), à relayer par le manager.

1. **Liste des leviers exposés** : `params/jeu/leviers_exposes.yaml` (donnée prévue par la roadmap, tenue par le
   manager et game-designer-systemes). Chaque levier y porte :
   - `controles_rendement` : la liste des identifiants `RDT-…` qui couvrent ses paramètres. Pour le barème de
     l'IR : un contrôle par taux réglable par le joueur.
   - `fiche`, `episode` et, le cas échéant, `biais_affiche` : la référence de l'affichage du biais (B10).
2. **Évaluateur** : `validation/rendement.py` (econometre, à écrire quand les leviers existent dans le moteur,
   bloc J1-C2 ; pour le barème, dès maintenant). Il applique le § 2 et le § 3 et écrit, dans le rapport de
   `make valider`, une section `rendement_point` : pour chaque contrôle, les valeurs de `+1` et `−1`, médiane,
   intervalle, fourchette transportée, asymétrie et verdict.
3. **Contrôle de la CI** (`tools/check_exposition.py`, devops, lancé par `make check` sur la liste et par la CI
   après `make valider` sur le rapport) : la CI **échoue** si un levier de la liste :
   - n'a pas de contrôle `RDT-…` pour chacun de ses paramètres réglables ;
   - a un contrôle `non_evaluable` ou absent du fichier gelé ;
   - a un contrôle dont le verdict du rapport de validation du même commit n'est pas « réussi » ;
   - n'a pas sa fiche au statut `validee`, ou son épisode n'est ni vert ni couvert par un `biais_affiche` (ADR
     0006, point 6) ;
   - n'est réglable que dans un sens.
4. **Levier fermé** : il l'est pour tous, avec le même texte dans les deux sens (ADR 0006, point 6). Un taux du
   barème dont le contrôle échoue ou n'est pas évaluable reste fixé à sa valeur légale ; s'exposer un barème
   partiel (certains taux seulement) est une décision de game design et de neutralité, pas de ce contrôle.
5. **Aucune exception par voie ou par famille** : le contrôle porte sur le levier, jamais sur qui l'actionne.

## 6. Limites

- Les références sont des chiffrages officiels ou d'experts, statiques pour la plupart, à des millésimes
  différents de l'état initial : le transport ajoute une incertitude couverte par les croissances admises.
- RDT-IR-T2 et RDT-CARBONE reposent sur des chiffrages composites : leur pouvoir de détection est faible.
- La référence de la tranche à 45 % date de 2012 ; le transport repose sur le seuil indexé et le nombre de foyers
  publié en 2024 (borne basse) et sur une hypothèse de contrôle (borne haute).
- Trois contrôles ne sont pas évaluables faute de chiffrage publié trouvé. La recherche continue
  (verificateur-sources, eco-fiscalite, eco-travail) ; une référence trouvée s'ajoute par décision écrite avant
  tout calcul du levier.
- Toutes les sources nouvelles sont au statut `a_verifier` dans `sources/registre.yaml` : verificateur-sources
  les ouvre avant que ce contrôle serve à exposer un levier.

## Addenda

Les addenda ne changent ni une référence chiffrée, ni un transport, ni une marge, ni une fourchette du fichier gelé.
Tout changement de cette nature reste soumis à une décision écrite dans `validation/decisions.yaml` (tenu par le
manager). Aucun addendum n'a été écrit après un calcul du moteur : à leur date, aucun effet d'une unité d'un levier
n'a été calculé dans le moteur.

### A1. RDT-MINIMA : page de la référence (2026-12-15, econometre, J1-C1-R3)

Relevé de `verificateur-sources` (J1-VS4) : le tableau 1 de la fiche 07 est en **p. 79**, pas en p. 78 (la p. 78
donne le total dans le texte, 31,6 Md€). Page corrigée dans le fichier gelé et dans le tableau du § 4, avec un
commentaire. Valeur (31 625 M€), transport, marge et fourchette inchangés. Correction de forme, demandée par le
brief J1-C1-R3 du manager ; à consigner par lui s'il le juge utile.

### A2. RDT-TVA-NORMAL : grandeur comparée (2026-12-15, econometre, J1-C1-R3)

**Grandeur comparée, fixée ici avant tout calcul du moteur : la variation brute**, c'est-à-dire `ΔR_TVA` de
FIS-003 (équation 1), somme des trois payeurs (ménages, administrations publiques, entreprises et associations).
Elle est jugée contre la fourchette `brut` du fichier : 8,28 à 9,52 Md€ au millésime 2025, soit **7,89 à 9,52 Md€**
transportée au millésime 2024 de l'état initial (n = −1 ; facteurs 1,05⁻¹ = 0,952 et 1). La variation nette des
administrations, `(1 − μ_apu) ΔR_TVA`, est rapportée comme témoin contre la fourchette `net_des_apu` (6,47 à
8,03 Md€ en 2024), **sans verdict**.

Raisons du choix de la brute :
1. La seule référence vérifiée est brute : Fipeco (2026), p. 3, d'après l'étude de 2025 de la DG Trésor, 8,9 Md€
   pour le taux de 20 %, « près de 14 Md€ » pour tous les taux, et 11,5 Md€ nets de la TVA payée par les
   administrations (`fipeco-tva-2026`, vérifiée). La valeur de 7,5 Md€ attribuée au Trésor-Éco n° 371 vient d'un
   extrait de moteur de recherche ; elle est très probablement **nette** : 8,9 × 11,5 / 14 = 7,31 Md€, à 3 % de 7,5.
2. `ΔR_TVA` est la sortie directe de l'équation 1. La nette dépend en plus de `μ_apu` (paramètre de 2022, tous taux)
   et du traitement par FIN-001 de la TVA payée par les administrations : un verdict sur la nette jugerait aussi ces
   deux choix.

Conséquence connue, par arithmétique de la fiche et non par calcul du moteur (revue J1-C1-R1, § 7) : si FIS-003
garde `B_n` = 750 Md€ comme assiette **brute** (7,5 Md€ lus comme bruts), le contrôle échouera (7,5 < 7,89). Si
FIS-003 lit les 7,5 Md€ comme nets, l'assiette brute équivalente vaut 7,5 / (1 − 0,14) = 8,72 Md€ par point
(9,13 avec le rapport 14 / 11,5 de Fipeco), dans la fourchette brute. Ce choix revient à eco-fiscalite, **sur la
lecture de la source**, jamais pour faire passer le contrôle ; la fourchette ne bouge pas.

**Ce que le relevé humain du Trésor-Éco n° 371 doit trancher** (`docs/sources/releves-humains.md`, ligne 1) :
1. Le sens de « net » pour le rendement d'un point du taux normal : net de la TVA payée par les administrations
   publiques, net des remboursements et crédits, ou les deux.
2. Les deux valeurs pour le taux de 20 % : brute (8,9 Md€ selon Fipeco ?) et nette (7,5 Md€ selon l'extrait ?), avec
   l'année de la législation et de l'assiette (2025 ?), le graphique ou le tableau et la page.
3. Les mêmes valeurs pour tous les taux (14 et 11,5 Md€ selon Fipeco ; 11,4 selon l'extrait) et par taux (10 %,
   5,5 %, 2,1 %).
4. La part de la TVA du taux normal payée par les administrations, si elle est publiée (comparée à `μ_apu` = 0,14,
   tous taux, 2022).
5. Si le Trésor donne 7,5 Md€ **brut** pour le taux normal, Fipeco cite mal sa source : la référence brute (8,9) est
   alors à remplacer par décision écrite (voie du gel), marge (7 %) et transport inchangés.

### A3. RDT-IS : diagnostic des définitions et décision proposée (2026-12-15, econometre, J1-C1-R3)

**Écart.** FIS-004 donne 2,535 Md€ par point (0,01 × 253,53 Md€). La fourchette gelée vaut 1,0 à 1,665 Md€ au
millésime 2022, soit 0,90 à 1,84 Md€ transportée en 2024 (facteurs 0,95² et 1,05²). Le rapport 2,535 / 1,332 vaut
1,90 ; le transport admis en explique au plus 1,10.

**Définitions comparées.**

| Point | FIS-004 (levier) | Référence de RDT-IS (Fipeco 2022, d'après le RESF du PLF 2022) |
| --- | --- | --- |
| Grandeur | Variation statique de l'IS brut pour un point du seul taux normal, taux réduit des PME inchangé | Coût budgétaire de la baisse du taux normal de 33⅓ % à 25 % sur 2018-2022 |
| Assiette | Bénéfice imposable au taux normal, exercices 2024 (DGFiP n° 39, classeur, Graphique 2, 253,53 Md€, données provisoires, vérifiée) | Bénéfices prévus à l'automne 2021 pour 2022, non publiés |
| Brut ou net des crédits | Brut ; un point de taux ne change ni le CIR ni les autres crédits, donc brut et net ne diffèrent qu'à la marge (crédits plafonnés, contribution sociale de 3,3 % non comptée, environ + 3 %) | Non précisé ; même remarque |
| Année et comptabilité | Année pleine, exercice | Année budgétaire 2022 : encaissements de l'année (acomptes au nouveau taux, solde de l'exercice précédent), ex ante |
| Contrefactuel | Législation de départ, un point | Non publié dans la source secondaire : la législation de 2017 (33⅓ %) ou la trajectoire déjà votée avant 2018 vers 28 % (à vérifier dans le RESF) ; selon le cas, la baisse compte 8,33 points ou environ 3 points |
| Uniformité de la baisse | Un point sur toute l'assiette au taux normal | Baisse non uniforme : taux de 28 % sur les premiers 500 000 € dès 2018, puis calendrier par tranche et par taille |

Brut contre net n'explique pas l'écart. Il vient de l'**année de caisse**, du **contrefactuel** et de la **base
ex ante de 2022**, que la source secondaire ne publie pas. La division 11,1 / 8,33 suppose un contrefactuel à 33⅓ %
sur toute l'assiette et une année pleine : le RESF ne le dit pas, d'après ce que Fipeco en rapporte.

**Aligner la grandeur comparée sur la référence n'est pas faisable** sans construire, pour le seul contrôle, un
calendrier d'acomptes et de solde, la législation de 2017 et la base ex ante de 2022. Ce serait façonner le moteur
sur la référence. Je ne le propose pas.

**Décision proposée (une seule), à prendre par le manager dans `validation/decisions.yaml` :**

> RDT-IS est déclaré **non comparable** : sa référence (11,1 Md€ en 2022 pour 8,33 points, RESF du PLF 2022 cité par
> Fipeco) mesure un coût budgétaire de l'année 2022, sur une base ex ante et contre un contrefactuel non publiés,
> et non le rendement statique d'un point du taux normal. Le contrôle passe au statut `non_evaluable`. La
> référence, le transport, la marge et la fourchette restent écrits et gelés dans le fichier, sans modification.
> Le contrôle redevient évaluable, par une décision écrite **avant** tout calcul du levier, dans l'un de ces deux
> cas : (a) le RESF annexé au PLF 2022 (source primaire) est ouvert et sa définition permet de construire la même
> grandeur ; (b) un chiffrage officiel du rendement d'un point du seul taux normal est trouvé et vérifié. En
> attendant, conformément à la décision de l'humain du 2026-12-15 (ADR 0006, point 40), le levier `impot_societes`
> n'est pas fermé pour ce motif : son rendement d'un point (2,535 Md€) est déduit d'une assiette officielle
> vérifiée et ne contredit aucun chiffrage officiel publié d'un point. « Pourquoi ce chiffre ? » explique l'écart
> avec les 11 Md€ de 2022 (année de caisse, baisse étalée et non uniforme). L'épisode IS-2018-2022 (validation)
> reste le contrôle indépendant du levier.

Conséquences à traiter par le manager : le § 5, point 3, fait échouer la CI pour un contrôle `non_evaluable`. Il
date d'avant le point 40 de l'ADR 0006 et doit être relu avec lui (devops, `tools/check_exposition.py`). Un contrôle
d'implémentation, non indépendant (effet d'un point = 0,01 × `base_is_taux_normal_euros` de `macro.json`, à 1e-9
près), peut s'ajouter à la PR de C1-4. Il vérifie le code, pas le chiffre.

### A4. RDT-ALLEG-MALADIE et RDT-ALLEG-RG : édition de la CCSS (2026-12-15, econometre, J1-C1-R3)

PDF rechargé le 2026-12-15 (même SHA-256, c582bca3…), p. 46 et 47 imprimées (PDF 48 et 49). Le tableau 1 et le
graphique 1 portent « Source : Rapport de la Commission des comptes de la Sécurité sociale de mai 2024 ». La
p. 47 (précisions méthodologiques) reprend « mai 2024 » et précise « en droits constatés ». Le texte de la p. 46
présente 2024 comme constaté : « En 2024, le montant total des exonérations de cotisations a atteint 88,9 Md€ ».
Un rapport de mai 2024 ne peut pas contenir l'exécution de 2024 : la mention « mai 2024 » est **très probablement
reprise de l'édition précédente**. La colonne 2024 est alors celle de la CCSS du printemps 2025, en droits
constatés. Je ne peux pas le confirmer sans ouvrir le rapport de la CCSS de 2025 : relevé laissé à
`verificateur-sources`. Effet sur les contrôles : nul sur la règle. Si la colonne était une prévision, l'écart
attendu avec l'exécution est de quelques pour cent, sous la marge de 10 % des deux contrôles. La référence reste
« colonne 2024 du tableau 1, p. 46 », sans changement.
