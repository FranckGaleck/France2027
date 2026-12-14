## Validation : la suite de non-régression économique

Le moteur est validé en variantes, comme Mésange : pour chaque réforme passée, on simule l'économie de l'année précédente avec et sans la réforme, et l'écart doit tomber dans la fourchette des évaluations publiées. Un test passe si la médiane de l'ensemble est dans la fourchette cible et si l'intervalle à 80 % la recoupe. Aucun jalon n'est clos avec un test rouge sans décision écrite.

### Format d'un épisode

`validation/episodes/<id>.yaml` : réforme (leviers et calendrier), année de départ, grandeur estimée exactement comme dans l'évaluation (même champ, même horizon, même définition), fourchette cible, sources avec page ou tableau, usage (calibrage ou validation), mécanismes concernés.

### Épisodes

| Id | Réforme | Grandeur testée | Cible | Source | Usage | Jalon |
| --- | --- | --- | --- | --- | --- | --- |
| IR-REC | Aucune (état initial) | Recettes de l'impôt sur le revenu et répartition par décile | ± 3 % | Lois de finances, DGFiP | Calibrage | J0 |
| ISF-IFI-2018 | ISF remplacé par l'IFI, création du PFU | Coût budgétaire ; hausse des dividendes versés aux ménages ; effet sur l'investissement à 3 ans | Coût supérieur à 4 Md€ ([vie-publique](https://www.vie-publique.fr/en-bref/291443-impot-de-solidarite-sur-la-fortune-isf-le-cout-de-son-remplacement)) ; autres cibles à extraire du [rapport final 2023](https://www.strategie.gouv.fr/sites/strategie.gouv.fr/files/atoms/files/fs-2023-rapport-isf-quatrieme_rapport_complet_17octobre.pdf) | France Stratégie, comité d'évaluation de la fiscalité du capital | Validation | J1 |
| CICE | Crédit d'impôt de 4 puis 6 % de la masse salariale sous 2,5 SMIC | Emplois créés ou sauvegardés 2013-2016 ; taux de marge ; investissement | 111 000 à 281 000 emplois salariés marchands en niveau 2015, effet bouclé avec financement partiel (Ducoudré et Yol 2018, OFCE document de travail 2018-30, tableau 12 ; correction du J1, ADR 0004 partie 3 point 8) ; investissement sans effet nettement détecté | [France Stratégie 2020](https://www.vie-publique.fr/sites/default/files/rapport/pdf/276212.pdf), TEPP, OFCE, [Banque de France](https://www.banque-france.fr/system/files/2023-01/bdf231-6_politiques-economiques.pdf) | Calibrage | J1 |
| RETR-2010 | Âge légal de 60 à 62 ans | Activité et emploi des générations concernées ; report vers chômage et inactivité ; coût pour l'assurance chômage | +19 à +22 points d'activité ; hausse du chômage indemnisé en fin de carrière | Insee G2016/08 ; Rabaté et Rochut ; IPP rapport 61 | Validation | J1 |
| TAUX-2022 | Hausse des taux de la BCE en 2022-2023 | Prix des logements anciens, transactions, mises en chantier, par zone | À extraire des indices Insee-Notaires, DVF, Sit@del2 | Insee, SDES | Validation | J1 |
| TAXE-75 | Contribution exceptionnelle sur les rémunérations au-delà de 1 M€ (2013-2014) | Rendement ; nombre d'entreprises redevables ; censure de la première version | Rendement faible, à extraire des rapports parlementaires ; censure reproduite par les règles du Conseil constitutionnel | Assemblée nationale, décision 2012-662 DC | Validation | J2 |
| TVA-RESTO | TVA de la restauration de 19,6 % à 5,5 % (2009) | Répercussion sur les prix, partage entre prix, salaires et marges | Répercussion partielle et faible | Benzarti et Carloni | Calibrage | J2 |
| EMPLOI-PUB-UK | Baisse de l'emploi public britannique 2010-2015 | Réabsorption par le privé ; chômage | À extraire (ONS) | ONS, études d'évaluation | Validation | J5 |
| EMPLOI-PUB-GR-PT | Baisses d'emploi et de salaires publics en Grèce et au Portugal | Chômage et PIB, avec taux plancher et sans dévaluation | À extraire ; même mécanisme, contexte opposé au Royaume-Uni | FMI, Bandeira et al., Lopes et Ferreira do Amaral | Validation | J5 |
| DANEMARK | Régime fiscal préférentiel des étrangers | Part des étrangers dans les hauts revenus | 7,5 % contre 4 % sans le régime | Kleven, Landais, Saez, Schultz | Calibrage | J5 |
| CARBONE-2018 | Trajectoire de la taxe carbone et carburants | Opinion des segments ruraux et périurbains, mobilisation | Qualitatif : chute de popularité, mobilisation durable | Sondages publiés, Insee | Validation (opinion) | J3 |
| RETR-2023 | Âge légal de 62 à 64 ans, 49.3 | Opinion, grèves, censure évitée de peu | Qualitatif et nombre de voix sur la motion | Assemblée nationale, sondages | Validation (politique) | J3 |
| OAT-2024 | Instabilité politique 2024-2025 | Écart de taux France-Allemagne | À extraire (Banque de France) | Banque de France Webstat | Calibrage | J5 |

### Épisodes étrangers et cas comparés

Ces épisodes servent à calibrer et à tester les arbres de doctrines. Règle : on retient les études publiées sur données administratives, pas les chiffres viraux. Le cas norvégien le montre : le chiffre d'une perte de 594 millions de dollars circule dans des tribunes, alors que l'étude sur données fiscales complètes ne trouve qu'une centaine de départs.

| Id | Épisode | Grandeur testée | Cible | Source | Usage | Jalon |
| --- | --- | --- | --- | --- | --- | --- |
| NORVEGE-2022 | Hausse de l'impôt sur la fortune norvégien et durcissement de l'exit tax | Départs de grandes fortunes ; recettes nettes ; activité des entreprises détenues | Au plus 100 départs liés aux réformes, concentrés dans le 0,1 % le plus riche, surtout en 2022-2023 ; départs des très riches multipliés par plus de 3 | Ring, [NBER w35854, 2026](https://www.nber.org/papers/w35854) ; thèse sur données administratives ([Harvard DASH](https://dash.harvard.edu/server/api/core/bitstreams/09b918d3-ec45-41e7-9ff5-4bfc92b4c80f/content)) | Calibrage (mobilité des fortunes) | J4 |
| YACHTS-2018 | Taxe sur les grands yachts créée avec l'IFI | Rendement contre prévision | 86 700 € collectés en 2018 pour 10 M€ prévus | [Question écrite à l'Assemblée](https://questions.assemblee-nationale.fr/dyn/17/questions/QANR5L17QE1902.pdf) | Validation (assiette mobile et évitement par le pavillon) | J2 |
| ARGENTINE-2024 | Consolidation budgétaire et désinflation sous Milei | Inflation, PIB, pauvreté, sur 3 ans | Inflation de plus de 200 % ramenée vers 30 % ; PIB −1,7 % en 2024, +4,4 % en 2025, environ +0,6 % attendu en 2026 ; pauvreté à 28 % fin 2025 puis 32,3 % au premier semestre 2026 | INDEC, rapporté par [Buenos Aires Times](https://batimes.com.ar/news/economy/three-years-on-mileis-economic-model-under-scrutiny.phtml) | Validation qualitative (pays hors zone euro, à transposer avec prudence) | J5 |
| VENEZUELA-2013 | Contrôle des prix, expropriations, financement monétaire, dépendance au pétrole | Effondrement du PIB, hyperinflation | À extraire (FMI, Banque mondiale) | À vérifier | Validation de la branche autoritaire et des contrôles de prix | J3 |
| DANEMARK-MODELE | Flexicurité, retraites par capitalisation obligatoire, impôts élevés | Emploi, chômage, actifs de retraite | Actifs de retraite de 206 % du PIB, le plus haut de l'OCDE ([OCDE 2025](https://www.oecd.org/en/publications/pensions-at-a-glance-2025_e40274c1-en/full-report/assets-earmarked-for-retirement_089c3f13)) ; le reste à extraire | OCDE, Statistics Denmark | Calibrage de l'arbre « danois » | J2 |
| ALGERIE-MAROC | Deux trajectoires voisines : rente d'hydrocarbures et État très présent, contre ouverture et investissements | Croissance, diversification, investissement étranger | À extraire | Banque mondiale, FMI | Cas comparé illustratif, poids faible (trop de différences hors politique économique) | J5 |

Les cibles « à extraire » sont la première tâche de l'économètre pour chaque épisode : lire la source, relever la valeur avec sa page, et la soumettre en revue. La répartition calibrage et validation est fixée avant de lancer le moindre calibrage, et ne change plus sans décision écrite.

### Autres tests économiques

- **Invariants comptables** à chaque pas (soldes sectoriels, égalité emplois et ressources, dette = dette précédente + déficit + ajustements).
- **Propriétés de signe** tirées des fiches : une hausse de taux d'impôt ne fait jamais baisser l'effet mécanique de recette ; un choc de demande positif ne baisse pas l'emploi à court terme.
- **Stabilité** : sans réforme, l'économie converge vers une trajectoire tendancielle plausible sur 15 ans (pas d'explosion ni d'effondrement).
- **Symétrie de traitement** (agent neutralité) : pour chaque levier, les effets d'une hausse et d'une baisse sont calculés par les mêmes équations ; toute asymétrie est documentée par une source.
