# Vérification des sources du J0 (FIS-001, cible IR-REC, données du pipeline)

- Auteur : `verificateur-sources`, tâche 6a du J0
- Date : 2026-12-13
- Registre mis à jour : `sources/registre.yaml` (27 entrées : 16 `verifiee`, 11 `a_verifier`, aucune `refusee`)

## Méthode

Chaque document a été téléchargé puis lu à la page ou au paragraphe : PDF de la DGFiP par extraction de texte,
pages BOFiP en HTML, classeurs Excel cellule par cellule. Je ne me suis fié à aucun résumé. Deux contrôles
indépendants complètent la lecture :

1. **Barèmes de lecture directe.** Les barèmes officiels des brochures DGFiP intègrent le plafonnement du quotient
   familial et la décote. Je les ai recalculés à partir des paramètres de `params/registre/fiscalite_ir.yaml`, en
   arithmétique décimale exacte et selon les équations de FIS-001 :
   - revenus 2024 (brochure 2025, p. 363 à 368) : 3 660 cellules, **aucun écart** ;
   - revenus 2025 (brochure 2026, p. 373 à 378), avec la variante 2025 de la fiche : 3 672 cellules, **aucun écart**.

   Le contrôle couvre les cinq situations : personne seule, case L, parent isolé (case T), veuf avec enfant, couple.
   Il porte sur le barème, les quatre plafonds du quotient familial, la réduction complémentaire des veufs et la
   décote.
2. **Cas types de la fiche.** Les 14 cas C1 à C14 ont été recalculés pour 2024 et 2025, abattements de 10 %,
   abattement des personnes âgées et réfaction outre-mer compris. Les 28 résultats sont identiques à ceux de la
   fiche.

Légifrance refuse l'accès automatisé, et l'outil a bloqué ma tentative. Je ne l'ai pas contournée. Comme le prévoit
le brief, les montants reposent sur le BOFiP et les brochures DGFiP. Les articles du CGI et des lois de finances
restent `a_verifier` : aucun identifiant LEGIARTI ou JORFTEXT n'est relevé, et aucun n'est inventé.

## 1. Sources de FIS-001

| Source | Statut | Relevé (page ou paragraphe) | Raison |
| --- | --- | --- | --- |
| `bofip-boi-ir-liq-20-10-2025` | verifiee | Version publiée du 14/04/2025 au 07/04/2026. § 1 et § 10 : méthode du quotient, impôt brut arrondi. § 40 : barème des revenus 2024 et indexation de 1,8 % (loi n° 2025-127, art. 2) | Ouvert, valeurs identiques |
| `bofip-boi-ir-liq-20-10-2026` | verifiee | Version du 07/04/2026, § 40 : barème des revenus 2025, indexation de 0,9 % (loi n° 2026-103, art. 4) | Idem |
| `bofip-boi-ir-liq-20-20-20` | verifiee | Version 2026 : § 20, 40, 70, 100, 210 et 220. Version du 14/04/2025 (`-20250414`) : 1 791, 4 224, 1 069 et 1 993 € pour 2024 | URL figée sur la version datée du 07/04/2026 (l'URL générique suit la dernière version) |
| `bofip-boi-ir-liq-20-20-30` | verifiee | Version 2026 : § 1 et 40. Version du 14/04/2025 : § 1, 10, 30 et 40 (889 / 1 470 €, 45,25 %) | URL figée ; écart mineur de seuil signalé plus bas |
| `bofip-boi-ir-liq-20-20-40` | verifiee | IV § 50 : arrondi à l'euro le plus proche | URL figée sur la version du 04/07/2018 |
| `bofip-boi-bareme-000035` | verifiee | § 70 : 504 / 14 426 € (2024), 509 / 14 555 € (2025) | URL figée sur la version du 17/02/2026 |
| `dgfip-brochure-ir-2025-calcul` | verifiee | p. 359 à 362 et 369 (voir le tableau des paramètres) ; p. 363 à 368 (barèmes recalculés) | Ouvert, aucun écart |
| `dgfip-brochure-ir-2026-calcul` | verifiee | p. 370-371 (montants 2025) ; p. 373 à 378 (barèmes recalculés) ; p. 380-381 (fiche de calculs) | Ouvert, aucun écart |
| `dgfip-brochure-ir-2026-aide-memoire` | verifiee | p. 52 (quotient familial, déduction de 10 %, pensions) ; p. 61 (personnes âgées, outre-mer, décote, notes 68 et 69) | Ouvert, aucun écart |
| `dgfip-ir-deciles-rfr-part` | verifiee | Voir la section 2 | Ouvert |
| `dgfip-ir-taux-marginal` | verifiee | Voir la section 2 | Ouvert |
| `dgfip-statistiques-53-ir-2025` | verifiee | Voir la section 2 | Ouvert |
| `cgi-art-83`, `cgi-art-157-bis`, `cgi-art-158`, `cgi-art-193`, `cgi-art-194`, `cgi-art-195`, `cgi-art-197`, `cgi-art-1417`, `cgi-art-1657` | a_verifier | — | Texte non ouvert (Légifrance) ; règles et montants vérifiés sur le BOFiP et les brochures, avec la référence notée dans chaque entrée |
| `lfi-2025-art-2`, `lfi-2026-art-4` | a_verifier | — | Texte non ouvert. L'URL du registre (vie-publique.fr) répond, mais c'est une synthèse, qui ne vaut pas vérification. Référence et taux d'indexation confirmés indirectement par le BOFiP (§ 40) |

Les 11 entrées `a_verifier` ne bloquent aucune valeur : chaque paramètre a au moins une source `verifiee` à la page.
Il reste à relever sur Légifrance, à la main, les versions datées des articles (version applicable aux revenus
2024) et les liens JORFTEXT des deux lois.

## 2. Paramètres de `params/registre/fiscalite_ir.yaml` (millésime 2024)

Abréviations : **B25** = brochure DGFiP 2025, calcul de l'impôt ; **AM** = aide-mémoire de la brochure 2026 ;
**BOI 20-10** = BOI-IR-LIQ-20-10 du 14/04/2025 ; **BOI 20-20-20 / 20-20-30** = versions du 14/04/2025.

| Paramètre | Valeur | Retrouvée à | Statut |
| --- | --- | --- | --- |
| `bareme.tranche_1.seuil` | 0 | B25 p. 361, tableau 5 ; BOI 20-10 § 40 | Confirmée |
| `bareme.tranche_1.taux` | 0 | Idem | Confirmée |
| `bareme.tranche_2.seuil` | 11 497 | BOI 20-10 § 40 ; B25 p. 361, tableau 5 | Confirmée |
| `bareme.tranche_2.taux` | 0,11 | Idem | Confirmée |
| `bareme.tranche_3.seuil` | 29 315 | Idem | Confirmée |
| `bareme.tranche_3.taux` | 0,30 | Idem | Confirmée |
| `bareme.tranche_4.seuil` | 83 823 | Idem | Confirmée |
| `bareme.tranche_4.taux` | 0,41 | Idem | Confirmée |
| `bareme.tranche_5.seuil` | 180 294 | Idem | Confirmée |
| `bareme.tranche_5.taux` | 0,45 | Idem | Confirmée |
| `qf.parts_base_personne_seule` | 1 | B25 p. 359, tableau 1 | Confirmée |
| `qf.parts_base_couple` | 2 | B25 p. 359, tableau 1 | Confirmée |
| `qf.majoration_enfant_rang_1_2` | 0,5 | B25 p. 359, tableau 1 (couple : 2 ; 2,5 ; 3) | Confirmée |
| `qf.majoration_enfant_rang_3_plus` | 1 | B25 p. 359, tableau 1 (couple, 3 enfants : 4 ; puis + 1 part par enfant) | Confirmée |
| `qf.majoration_parent_isole` | 0,5 | B25 p. 359, renvoi 6 | Confirmée |
| `qf.majoration_ancien_parent_isole` | 0,5 | B25 p. 359, renvoi 2 et colonne « cas particuliers » (1,5) | Confirmée |
| `qf.plafond_demi_part` | 1 791 | AM p. 52, colonne 2024 ; B25 p. 360 ; BOI 20-20-20 § 40 | Confirmée |
| `qf.plafond_parent_isole` | 4 224 | AM p. 52 ; B25 p. 361 ; BOI 20-20-20 § 70 | Confirmée |
| `qf.plafond_ancien_parent_isole` | 1 069 | AM p. 52 ; B25 p. 361 ; BOI 20-20-20 § 100 | Confirmée |
| `qf.reduction_complementaire_veuf` | 1 993 | AM p. 52 ; B25 p. 361 ; BOI 20-20-20 § 210 | Confirmée |
| `decote.plafond_personne_seule` | 889 | AM p. 61, note 68 ; B25 p. 361 ; BOI 20-20-30 § 40 | Confirmée |
| `decote.plafond_couple` | 1 470 | Idem | Confirmée |
| `decote.taux` | 0,4525 | Idem | Confirmée |
| `outre_mer.gmr.taux` | 0,30 | AM p. 61 ; B25 p. 362 | Confirmée |
| `outre_mer.gmr.plafond` | 2 450 | AM p. 61 ; B25 p. 362 | Confirmée |
| `outre_mer.guyane_mayotte.taux` | 0,40 | AM p. 61 ; B25 p. 362 | Confirmée |
| `outre_mer.guyane_mayotte.plafond` | 4 050 | AM p. 61 ; B25 p. 362 | Confirmée |
| `abattement_salaires.taux` | 0,10 | Titre du § 70 de BOI-BAREME-000035 ; AM p. 52 ; B25 p. 369 | Confirmée |
| `abattement_salaires.minimum` | 504 | BOI-BAREME-000035 § 70 ; AM p. 52 ; B25 p. 369 | Confirmée |
| `abattement_salaires.plafond` | 14 426 | Idem | Confirmée |
| `abattement_pensions.taux` | 0,10 | AM p. 52 ; B25 p. 369 | Confirmée |
| `abattement_pensions.minimum` | 450 | AM p. 52 ; B25 p. 369 (minimum par bénéficiaire) | Confirmée |
| `abattement_pensions.plafond` | 4 399 | AM p. 52 ; B25 p. 369 (plafond pour l'ensemble du foyer) | Confirmée |
| `abattement_age.seuil_1` | 17 510 | AM p. 61 ; B25 p. 360 | Confirmée |
| `abattement_age.montant_1` | 2 796 | Idem | Confirmée |
| `abattement_age.seuil_2` | 28 170 | Idem | Confirmée |
| `abattement_age.montant_2` | 1 398 | Idem | Confirmée |

**37 valeurs sur 37 confirmées, aucun écart.** La variante 2025 de la fiche est confirmée elle aussi : barème
(BOFiP 2026 § 40), plafonds (BOI-IR-LIQ-20-20-20 de 2026), décote (BOI-IR-LIQ-20-20-30 de 2026), abattements (AM,
colonne 2025 ; BOI-BAREME-000035) et 3 672 cellules recalculées. Les pages citées dans les champs `sources[].page`
sont exactes. La seule précision à ajouter : B25 p. 369 confirme que le minimum des pensions s'applique par
bénéficiaire et le plafond par foyer, comme dans l'équation 2 de la fiche. `econometre` peut passer les 37
paramètres au statut `source`.

Les règles de la fiche sont confirmées sur les mêmes documents : ordre plafonnement, réduction des veufs, outre-mer
puis décote (B26 p. 381 ; BOI 20-20-20 § 220 ; BOI 20-20-30 § 30) ; référence d'une part pour les veufs (BOI 20-20-20
§ 20) ; arrondi (BOI-IR-LIQ-20-20-40 § 50 ; B25 p. 362).

### Écarts relevés (sans effet sur les paramètres)

- **Seuil d'application de la décote 2024, personne seule** : 1 965 € dans BOI-IR-LIQ-20-20-30 (version du
  14/04/2025, § 1), 1 964 € dans B25 p. 361 et AM p. 61. Ce seuil se déduit de 889 / 0,4525 et n'est pas un
  paramètre (fiche FIS-001, remarques). Avec l'arrondi, la décote est nulle à 1 964 € : les deux formulations
  donnent le même impôt.

## 3. Cible candidate d'IR-REC : quelle grandeur publie chaque fichier

### `dgfip-ir-deciles-rfr-part` (impots.gouv.fr, node/25518, tableau PAR_003)

- URL du fichier (redirection de node/25518) :
  `https://www.impots.gouv.fr/sites/default/files/media/9_statistiques/0_etudes_et_stats/1_statistiques/1_impots_particuliers/ir/nid_25518_ir_deciles_rfr_par_part.xlsx`
  (mis à jour le 07/04/2026, onglets a2003 à a2024).
- Onglet a2024, 6e émission des revenus 2024. Ligne « Moyenne pour l'ensemble » : impôt au barème moyen par part
  1,45 k€, nombre de parts moyen 1,63. Ligne « Nombre de foyers » : 41,64 millions. **Valeur trouvée identique à la
  fiche** ; le produit vaut environ 98,4 Md€.
- **Grandeur** : la colonne s'appelle « Impôt au barème », sans définition dans le classeur. Elle est distincte de
  « Impôt forfaitaire et impositions additionnelles », de la CEHR et des RICI, donc **avant réductions et crédits**.
  Les moyennes par part sont des rapports de totaux : je l'ai vérifié sur les dixièmes de l'Île-de-France, où
  Σ (impôt par part × parts) / 10 redonne la moyenne d'ensemble à 0,005 % près.
- **Champ** : les 41,64 millions de foyers sont exactement le total d'IRCOM (41 635 259), **non-résidents compris**
  (298 023 foyers, ligne DINR d'IRCOM).
- **Après décote : très probable, mais déduit, non publié.** Dans les dixièmes 4 et 5 (RFR par part de 11 à 17 k€),
  l'impôt au barème publié vaut 0 à 60 € par part. Avant décote, il serait de l'ordre de 200 à 600 € par part. La
  table régionale d'Île-de-France montre la même chose (9 € par part dans le 4e dixième).
- **Réfaction outre-mer, revenus au quotient** : rien dans le classeur. Le BOI-IR-LIQ-20-20-30 (§ 10) applique la
  décote aux droits du barème, y compris l'impôt sur les revenus au quotient. Une grandeur après décote inclut donc
  très probablement ces revenus. Ce n'est pas écrit par la DGFiP.
- Note de bas de page vraisemblablement périmée dans l'onglet a2024 (« prélèvement à la source payé en 2023 ») : sans
  effet.

### `dgfip-statistiques-53-ir-2025` (DGFiP Statistiques n° 53, novembre 2026)

- Classeur `dgfip_stat_53_ir_2025.xlsx`, tableau 2, ligne « Total » : impôt au barème 2025 = 101 704 203 623 €,
  évolution 2,8638705 %. **Identique à la fiche.** Niveau 2024 déduit : 101 704 203 623 / 1,028638705 =
  **98,873 Md€** ; le graphique 1 (variation de + 2,827 Md€) donne 98,877 Md€.
- Encadré 1 (PDF, p. 8) : 2025 est la 3e émission, provisoire. L'évolution est appliquée à l'année 2024, établie
  sur données exhaustives. Le niveau 2024 qui s'en déduit est donc celui de la base exhaustive, mais c'est une
  **valeur calculée, non publiée** comme telle.
- Encadré 3 (PDF, p. 9) : l'impôt au barème s'obtient en appliquant le barème progressif au quotient familial ;
  l'impôt hors barème (PFU), la CEHR, la CDHR et les RICI sont à part. **Le document ne mentionne ni la décote, ni
  le plafonnement, ni l'outre-mer, ni les revenus au quotient, ni les non-résidents.**
- **Incohérence interne** : la p. 1 appelle « IR brut, avant RICI » les 101,7 Md€. Or c'est l'impôt au barème seul :
  avec l'impôt hors barème (8,4 Md€), la CEHR (1,4) et la CDHR (0,6), l'impôt avant RICI dépasse 112 Md€. Il faut
  s'en tenir au libellé du tableau 2.
- Le champ est national : il est cohérent avec PAR_003 (98,4 ± 0,7 Md€) et comprend les non-résidents (voir le
  rapprochement ci-dessous).

### Rapprochement : non-résidents (à trancher par `econometre`)

J'ai ouvert les 14 tableaux régionaux de la même série : impots.gouv.fr, node/25521 à node/25534 (12 régions
métropolitaines hors Corse, Corse, outre-mer), onglet 2024, 6e émission, valeurs à pleine précision. La somme de
(impôt au barème moyen par part × parts moyen × nombre de redevables) donne :

| Champ | Foyers | Impôt au barème 2024 |
| --- | --- | --- |
| 13 régions et outre-mer (somme des 14 tableaux) | 41,337 millions | **97,917 Md€** |
| National (PAR_003 ; n° 53 déduit) | 41,635 millions | 98,4 (arrondi) ; **98,873 Md€** |
| Écart = non-résidents (IRCOM, ligne DINR : 298 023 foyers ; impôt net 0,953 Md€) | 0,298 million | 0,956 Md€ |

L'écart de foyers égale à l'unité près la ligne DINR d'IRCOM. L'écart d'impôt au barème (0,956 Md€) est presque
égal à l'impôt net des non-résidents (0,953 Md€). **La cible nationale contient donc environ 1 % d'impôt de
non-résidents**, que la population du jeu (13 régions et outre-mer) ne représente pas. À ± 3 % de tolérance, c'est
un tiers de la marge. Je recommande à `econometre` de retenir **97,917 Md€** (champ résidents, même définition, même
émission), ou de documenter l'écart s'il garde le total national. Si la cible vient des tableaux régionaux, aucune
marge de calage ne doit en venir (ADR 0002-D3) : ils publient aussi le nombre de parts moyen et le RFR moyen par
part par région. Ces 14 fichiers ne sont pas encore au registre (voir les besoins).

### Témoin `dgfip-ir-taux-marginal` (node/25519)

- URL du fichier : `https://www.impots.gouv.fr/sites/default/files/media/9_statistiques/0_etudes_et_stats/1_statistiques/1_impots_particuliers/ir/nid_25519_ir_taux_marginal.xlsx`.
- Onglet 2024 : 13 132 148 / 20 930 797 / 6 868 031 / 434 112 / 61 476 foyers aux taux de 0, 11, 30, 41 et 45 %
  (total 41 426 564). **Identique à la fiche.**
- Classement : quotient = revenu net imposable / nombre de parts (note 2), même définition que la sortie
  `tranche_marginale` de FIS-001. Les 209 000 foyers au taux minimum, essentiellement des non-résidents, sont exclus
  (note 1). Ce témoin est donc à comparer à la population résidente.
- La colonne des montants est de l'**impôt net** émis par voie de rôle, après crédits d'impôt (note 3) : ce ne sont
  pas des droits simples, à ne pas comparer. Le numéro d'émission n'est pas indiqué.

### Licence de ces publications

Les mentions légales d'impots.gouv.fr (rubrique « Droits de reproduction ») placent les informations du site sous
**Licence Ouverte Etalab 2.0**, sauf mention de propriété intellectuelle de tiers. Les éléments graphiques restent
la propriété de la DGFiP. Aucun des classeurs ni le n° 53 ne portent de mention contraire. La licence vaut donc pour
les tableaux PAR_003, taux marginal et régionaux, pour le n° 53 et pour les brochures. Mention : « Source : DGFiP »
et date de mise à jour.

Le BOFiP (mentions légales, XIV et pied de page) est sous licence Etalab 2.0, sauf mention contraire. La
reproduction des commentaires est autorisée avec la mention « BOFiP-Impôts » et la date de publication. Le site
signale aussi un droit sui generis de producteur de base de données : sans effet pour quelques montants cités.

## 4. Sources de données du pipeline

| Source | URL exacte | Millésime | Licence | Statut |
| --- | --- | --- | --- | --- |
| `dgfip-ircom-2025-revenus-2024` | `https://static.data.gouv.fr/resources/limpot-sur-le-revenu-par-collectivite-territoriale-ircom/20260526-131537/ircom-2025-revenus-2024.zip` (18 181 698 octets, sha256 `3df14c80…338b00`, retéléchargé, identique au cache) | IRCOM 2025, revenus 2024 ; ressource créée le 2026-04-07 et modifiée le 2026-05-26 | `fr-lo` = Licence Ouverte 1.0 (API data.gouv.fr ; texte de licence Etalab 2014) | verifiee |
| `insee-filosofi-tcrd022-regions` | `https://www.insee.fr/fr/statistiques/fichier/2012717/TCRD_022.xlsx` (sha256 `1331aa54…e4b65a5`, identique au cache) ; page 2012717, parue le 11/05/2026 | Filosofi 2023 (niveau de vie 2023) ; onglet REG : 13 régions, France métropolitaine, La Réunion | Licence Ouverte 2.0 sauf mention contraire (page Insee 2008466) ; logos de l'Insee interdits | verifiee |
| `ign-admin-express-cog-carto-pe-2025` | WFS `data.geopf.fr`, couche `ADMINEXPRESS-COG-CARTO-PE.2025:region` (URL du registre) ; entités identiques à celles du cache | Édition 2025-01-01 (GetCapabilities) ; une édition `.2026` existe aussi | `lov2` = Licence Ouverte 2.0 (API data.gouv.fr, jeu IGN, modifié le 2026-11-23) | verifiee |
| `natural-earth-admin0-10m-v5-1-2` | `https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_10m_admin_0_countries.geojson` (sha256 `239eec57…ab4ce8f255`, identique au cache ; étiquette v5.1.2 = commit `f1890d9f`) | v5.1.2 | Domaine public (conditions d'utilisation de Natural Earth) ; les licences de tiers ne visent pas la couche admin 0 | verifiee |

Points à signaler :
- **IRCOM** : la notice `ircom2025_notice.pdf` contenue dans l'archive a son texte en images ; elle n'a pas été lue.
  `national.xls` confirme les montants en milliers d'euros, la ligne « Dont non-résidents (DINR) » et l'impôt net :
  l'impôt est émis par voie de rôle, hors PFO, hors prélèvements libératoires et hors plus-values immobilières.
  `regional/b31.xls` contient les non-résidents. La licence `fr-lo` est la version 1.0 ; sa compatibilité avec la 2.0
  a déjà été relevée par `conformite`.
- **Filosofi** : la note du registre affirme que Filosofi 2022 n'a pas été produit. La page ouverte ne le dit pas :
  cette affirmation reste non vérifiée, à sourcer ou à retirer.
- **Admin Express** : l'édition 2025 est cohérente avec IRCOM des revenus 2024. Les régions n'ont pas changé, donc
  l'édition 2026 ne changerait pas la carte du J0.

## 5. Structure a priori de la population synthétique (`dgfip-ir-declarations-2042-nat`)

Vérifié le 2026-12-14. Export JSON de l'API data.economie.gouv.fr (`ir-declarations-2042-nat`, filtre année 2024)
retéléchargé : 1 213 lignes, toutes de 2024, sha256 `f6172632…5502d157`, identique à celui du relevé. Champs
(métadonnées du jeu) : `nombre` = déclarations où la case est renseignée ; `montant` = somme des montants en euros,
ou somme d'un nombre de personnes selon le libellé.

| Valeur de `pipeline/population/structure_a_priori.yaml` | Relevé | Source (case, libellé, champ) | Verdict |
| --- | --- | --- | --- |
| `situation.marie` | 11 214 135 | 0AM, situation Mariés, `nombre` | conforme |
| `situation.pacse` | 1 840 777 | 0AO, situation Pacsés, `nombre` | conforme |
| `situation.celibataire` | 17 934 123 | 0AC, Célibataire, `nombre` | conforme |
| `situation.divorce` | 6 814 355 | 0AD, Divorcé, `nombre` | conforme |
| `situation.veuf` | 3 831 869 | 0AV, Veuf, `nombre` | conforme |
| `parent_isole_case_t` | 1 965 339 | 0BT, parent isolé, `nombre` | conforme |
| `ancien_parent_isole_case_l` | 1 356 818 | 0AL, enfant élevé 5 ans seul, `nombre` | conforme |
| `ne_vivant_pas_seul_case_n` | 492 426 | 0AN, ne vivant pas seul, `nombre` | conforme |
| `enfants_mineurs_case_f.declarations` | 8 784 002 | 0CF, `nombre` | conforme |
| `enfants_mineurs_case_f.personnes` | 15 153 706 | 0CF, « Nombre d'enfants mineurs ou handicapés », `montant` | conforme |
| `enfants_majeurs_rattaches_case_j.declarations` | 1 720 889 | 0DJ, `nombre` | conforme |
| `enfants_majeurs_rattaches_case_j.personnes` | 2 014 392 | 0DJ, « Nombre d'enfants célibataires rattachés », `montant` | conforme |
| `salaires_declarant2_case_1bj` | 6 401 545 | 1BJ, Salaires déclarant 2, `nombre` | conforme |
| `pensions_declarant2_case_1bs` | 4 315 408 | 1BS, Pensions déclarant 2, `nombre` | conforme |
| `complement_rfr_euros` | 94 955 813 546 | somme des `montant` de 2DC, 2TR, 2TS, 2CH, 2DH, 2EE, 2ZZ, 2FU, 3VG, 3UA, 3VZ | conforme (somme recalculée) |
| `millesime` | 2024 | champ `annee` | conforme |

Somme 0AM à 0AV : 41 635 259, égale au total d'IRCOM revenus 2024 (`dgfip-ircom-2025-revenus-2024`).

Points à signaler :
- **Champ** : le jeu n'écrit pas s'il comprend les non-résidents. L'égalité avec le total d'IRCOM (dont 298 023
  non-résidents, 0,72 %) appuie la mention « non-résidents compris » du YAML, mais c'est une déduction.
- **Complément de RFR** : la somme est exacte. Le choix des 11 cases est une construction, pas un agrégat publié ;
  son périmètre (CGI art. 1417 IV, recouvrement avec l'option 2OP) relève d'`eco-fiscalite`, pas de cette vérification.
- **Licence** : champ licence du jeu vide dans l'API ; miroir data.gouv.fr en `notspecified`. Le pied de page du
  portail place tout son contenu sous Licence Ouverte 2.0 sauf indication contraire, et le jeu n'en donne pas.
  Mention : DGFiP, « Impôt sur le revenu : les déclarations nationales », data.economie.gouv.fr, mise à jour du
  07/04/2026. À confirmer par `conformite` si une licence explicite au niveau du jeu est exigée.
- **URL** : l'URL `…/explore/dataset/ir-declarations-2042-nat/information/` répond par une redirection 302 vers
  `/explore/assets/ir-declarations-2042-nat/` ; la page est servie. Le lien depuis impots.gouv.fr est retrouvé.
- La pièce jointe `brochure_revenus_2024.pdf` est la brochure pratique de la déclaration, pas une note de méthode.

## Chiffres viraux ou sans étude derrière

Aucun dans ce périmètre : toutes les valeurs viennent de documents administratifs primaires.
