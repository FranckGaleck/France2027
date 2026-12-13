## Architecture du modèle économique

Le modèle a quatre couches qui tournent chaque trimestre dans un ordre fixe : microsimulation (effet mécanique par ménage), comportements (réponses d'offre et de mobilité), cœur macro stock-flux avec entrées-sorties (demande, prix, emploi, bouclage), puis agrégation par groupe et territoire pour l'opinion. Chaque effet est étiqueté par canal, ce qui permet d'afficher « d'où vient ce chiffre ».

### Secteurs institutionnels (comptabilité stock-flux)

| Secteur | Stocks suivis | Flux principaux |
| --- | --- | --- |
| Ménages (par segment) | Dépôts, actifs financiers, logement, dette immobilière | Salaires, revenus du capital, prestations, impôts, consommation, investissement logement |
| Sociétés non financières (17 branches) | Capital, dette, trésorerie | Valeur ajoutée, salaires, impôts, dividendes, investissement |
| Banques (agrégé) | Crédits, dépôts, titres publics | Intérêts ; offre de crédit soumise aux règles HCSF |
| Administrations : État, Sécurité sociale, collectivités | Dette par maturité, trésorerie | Prélèvements, dépenses, transferts entre administrations |
| Reste du monde (5 blocs + reste) | Avoirs et engagements nets | Commerce, revenus, flux de personnes et de bénéfices |
| BCE (exogène) | — | Taux directeur fixé par une règle sur l'inflation de la zone euro, où la France pèse environ un cinquième |

Invariant vérifié à chaque pas et en CI : la somme des capacités et besoins de financement des secteurs est nulle, et chaque flux a un émetteur et un récepteur.

### Ordre de calcul d'un trimestre

1. **Lois en vigueur** : le calendrier d'application des mesures met à jour les paramètres légaux.
2. **Microsimulation** : impôts et prestations de chaque ménage synthétique avant comportement (effet mécanique, « jour d'après »).
3. **Comportements micro** : revenu déclaré (élasticité du revenu imposable), participation, départs et arrivées de hauts revenus, optimisation entre assiettes.
4. **Comportements des entreprises** : coût du capital et du travail après impôts, bénéfices déclarés, localisation des investissements, prix (marge sur coûts).
5. **Bouclage macro** : consommation, investissement, commerce extérieur, production par branche via le tableau entrées-sorties, emploi, salaires, inflation, comptes publics, dette, prime de risque.
6. **Logement** : prix, loyers, construction, transactions par territoire.
7. **Agrégation** : revenu, patrimoine, risque de chômage et prix pour chaque segment et territoire, envoyés au bloc opinion.

Les étapes 2 à 6 sont résolues ensemble par itération de point fixe (convergence en moins de 10 itérations attendue, plafond à 50 avec alerte).

### Court terme et long terme

Le cœur suit le schéma de Mésange : la demande détermine la production à court terme ; à long terme, la production converge vers un potentiel fixé par l'offre (capital, travail, productivité). Une mesure active donc toujours les deux canaux ; leur bilan dans le temps est la sortie, jamais une hypothèse.

```latex
Y^{pot}_t = A_t \, K_t^{\alpha} \, (L_t \, h_t)^{1-\alpha}, \qquad \Delta \ln Y_t = \lambda \, (\ln Y^{pot}_t - \ln Y_{t-1}) + \Delta \ln D_t
```

Ici D est la demande effective issue du bloc keynésien et λ la vitesse de rappel vers le potentiel. Le travail effectif L·h répond aux taux marginaux et à la participation ; le capital K répond au coût d'usage après impôt ; une option d'hystérèse laisse un chômage durable abaisser le potentiel.

### Incertitude : le monde caché

1. Chaque paramètre du registre a une distribution (triangulaire ou normale tronquée sur sa fourchette).
2. Au lancement, le moteur tire un vecteur de paramètres à partir de la graine de la partie : c'est le monde caché. Les tirages sont corrélés par école (un monde à forts multiplicateurs a plutôt des élasticités d'offre basses), avec une matrice de corrélation qui est elle-même une hypothèse de jeu documentée.
3. Les conseillers prévoient avec un ensemble de 30 tirages (hypercube latin, graine fixe) et affichent la médiane et l'intervalle de 80 %.
4. La réalité est calculée avec le monde caché, plus des chocs exogènes tirés de la même graine.
5. En cours de partie, le joueur peut commander des études d'évaluation qui resserrent une fourchette après quelques trimestres : apprendre son monde fait partie du jeu.

### Décomposition par canal

Toute variable de sortie est stockée avec ses contributions : mécanique, comportement micro, demande, prix, offre de long terme, mobilité internationale, événements. L'interface affiche cette cascade pour n'importe quel chiffre et n'importe quel groupe.

## Systèmes économiques

Chaque système ci-dessous deviendra une série de fiches de mécanisme (format en Partie III). Ici : ses variables d'état, ses règles principales, son calibrage et ce qui reste hypothèse de jeu.

### Fiscalité

- **Impôts couverts** (complets au J2) : impôt sur le revenu (barème, quotient familial, décote, principales niches), CSG et CRDS, cotisations sociales salariales et patronales avec allègements généraux, TVA (taux normal, intermédiaire, réduits, par poste de consommation), impôt sur les sociétés, prélèvement forfaitaire unique, IFI, taxe foncière, droits de mutation, droits de succession et donation, accises sur l'énergie.
- **Effet mécanique** : calculé ménage par ménage sur la population synthétique, et par branche pour les entreprises.
- **Comportements** : revenu déclaré (élasticité par tranche), transferts entre assiettes (dividendes contre salaires, effet clé de la réforme de 2018), bénéfices déclarés par les multinationales, répercussion de la TVA sur les prix (asymétrique), optimisation du patrimoine.
- **Calibrage** : recettes réelles par impôt de l'année de départ à ± 3 % ; distribution de l'impôt sur le revenu par décile publiée par la DGFiP.
- **Hypothèse de jeu** : vitesse à laquelle les réponses comportementales atteignent leur niveau de long terme (étalée sur 1 à 3 ans).

### Économie ouverte et mobilité

- **Blocs voisins** (J1) : Allemagne ; Belgique et Luxembourg ; Suisse ; Espagne et Italie ; Irlande et Pays-Bas ; reste du monde. Chacun a un PIB tendanciel, une inflation, une fiscalité synthétique (taux marginal supérieur, IS effectif, impôt sur la fortune ou non) et une règle de réaction.
- **Flux suivis** : commerce (élasticités-prix et revenus des échanges) ; résidents à hauts revenus (stock par tranche, flux d'arrivées et de départs en fonction de l'écart de taux net, avec des élasticités distinctes pour nationaux et étrangers) ; bénéfices déclarés (semi-élasticité) ; investissement direct ; travailleurs frontaliers (Suisse, Luxembourg, Allemagne, Belgique) ; sièges sociaux (événements rares, probabilité fonction de l'écart fiscal).
- **Réaction des voisins** : si l'écart créé par la France dépasse un seuil, un voisin ajuste sa fiscalité avec un délai et une probabilité. C'est une **hypothèse de jeu** appuyée sur la littérature sur la concurrence fiscale ; la force de réaction est un paramètre visible.
- **Calibrage** : stocks de frontaliers et d'expatriés (Insee, statistiques nationales), comptes de balance des paiements (Banque de France).

### Logement

- **État par territoire** : parc par statut (propriétaires occupants, accédants, locatif privé, social, vacant), prix, loyers, construction, transactions, encours de crédit.
- **Prix** : convergence lente vers une valeur d'actif égale au loyer divisé par le coût d'usage, qui inclut taux d'intérêt, taxes de détention, dépréciation et hausse attendue. Une taxe sur la détention se capitalise donc dans les prix selon le coefficient du registre.
- **Accès** : chaque ménage synthétique candidat à l'achat passe le filtre des règles de crédit (apport, taux d'effort maximal de 35 %, 25 ans). C'est ce filtre qui rend visible l'effet d'accès d'une baisse des prix.
- **Offre** : mises en chantier fonction du rapport prix sur coût de construction, avec l'élasticité du territoire (0,5 en moyenne, moins dans les zones tendues) et des délais de 2 à 3 ans.
- **Loyers** : offre et demande locative, aides au logement partiellement capturées, encadrement là où il existe.
- **Patrimoine et opinion** : la valeur du logement entre dans le patrimoine perçu des propriétaires (effet de richesse sur la consommation, et sur leur jugement du gouvernement).
- **Calibrage** : DVF et indices Insee-Notaires, Sit@del2, RPLS ; validation sur la hausse des taux de 2022-2023.

### Finances publiques

- **État** : recettes par impôt et dépenses par grande mission ; **Sécurité sociale** par branche ; **collectivités** en bloc avec règle d'équilibre de fonctionnement.
- **Dette** : encours par tranche de maturité (refinancement progressif, maturité moyenne d'environ 8 ans à vérifier auprès de l'Agence France Trésor) ; charge d'intérêts = taux des titres émis chaque trimestre sur les tranches renouvelées.
- **Taux souverain** : taux allemand plus prime de risque, fonction de la dette, du déficit, de la note et d'un indice d'instabilité politique (motions de censure, dissolutions).
- **Notation** : agences fictives à règles (seuils de dette et de trajectoire) ; **hypothèse de jeu**.
- **Règles européennes** : procédure pour déficit excessif, trajectoire de dépenses ; effets surtout politiques et sur la prime de risque.

### Marché du travail

- **État** : emploi par branche, emploi public par versant, population active par âge, chômeurs, salaires, SMIC.
- **Demande de travail** : production de la branche et coût du travail (élasticité plus forte près du SMIC).
- **Offre** : participation par âge et sexe, sensible au gain net à l'emploi (prime d'activité, RSA, âge de retraite).
- **Salaires** : courbe de négociation (le chômage freine les salaires) et indexation du SMIC.
- **Emploi public** : levier direct. Les postes supprimés passent par le chômage et sont réabsorbés au rythme des embauches privées, plus lentement quand la demande est faible. Trois effets séparés : comptable sur le PIB, demande, qualité des services (hypothèse de jeu).
- **Épargne de précaution** : le taux d'épargne de chaque segment monte avec son risque de chômage et un indice d'incertitude (réformes annoncées, grèves, instabilité).

### Retraites et protection sociale

- **J1** : retraites en bloc (pensions moyennes par segment, âge légal, indexation) avec l'effet sur l'activité des seniors issu de la réforme de 2010.
- **J6** : modèle par génération (âge légal, durée d'assurance, décote et surcote, minimum contributif), calé sur les projections du Conseil d'orientation des retraites.
- **Prestations** : RSA, prime d'activité, aides au logement, allocations familiales, assurance chômage (règles simplifiées), santé en dépenses agrégées.

### Prix, salaires et commerce

- **Prix par branche** : marge sur coûts unitaires (travail, consommations intermédiaires, impôts sur la production), propagée par le tableau entrées-sorties.
- **Inflation importée et énergie** : exogènes, sujettes à chocs.
- **Commerce** : exportations fonction de la demande des blocs et de la compétitivité-prix ; importations fonction de la demande intérieure.

### Les 12 leviers du J1

| Levier | Variable | Unité |
| --- | --- | --- |
| Barème de l'impôt sur le revenu | Taux de chaque tranche | points |
| CSG | Taux sur les revenus d'activité, de remplacement, du capital | points |
| Allègements de cotisations patronales | Taux au SMIC et point de sortie | points, multiple du SMIC |
| TVA | Taux normal | points |
| Impôt sur les sociétés | Taux normal | points |
| Prélèvement forfaitaire unique | Taux global | points |
| Taxe sur la détention immobilière | Taux sur la valeur, abattement | ‰, euros |
| Droits de succession | Abattement en ligne directe, taux supérieur | euros, points |
| Emploi public | Effectifs par versant | milliers d'ETP par an |
| Retraites | Âge légal, indexation | mois, points |
| Minima sociaux | Montant du RSA et de la prime d'activité | euros par mois |
| Investissement public | Enveloppe annuelle | milliards d'euros |

### Composition de la dépense : où va l'argent compte autant que combien

Deux pays très taxés peuvent avoir des trajectoires opposées selon ce que financent leurs impôts. Le moteur type donc chaque euro de dépense, et chaque type a ses propres effets à court et à long terme.

| Type de dépense | Effet à court terme | Effet à long terme | Exemple |
| --- | --- | --- | --- |
| Pensions versées | Consommation des retraités, faible effet sur l'offre | Aucun sur le capital ; charge croissante avec le vieillissement | Pensions par répartition |
| Transferts aux actifs | Consommation ; effets sur l'incitation à travailler selon leur forme | Selon leur conditionnalité à l'emploi | RSA, prime d'activité, assurance chômage |
| Investissement public | Demande à court terme | Stock de capital public, productivité | Infrastructures, énergie, numérique |
| Éducation, recherche, formation | Demande | Capital humain, innovation, avec plusieurs années de délai | Écoles, universités, reconversion |
| Consommation publique | Demande ; production non marchande | Qualité des services (hypothèse de jeu) | Santé, sécurité, administration |
| Épargne collective (capitalisation, fonds souverain) | Freine la demande à court terme | Accumule du capital et des revenus futurs | Fonds de pension danois, fonds norvégien |

La différence de structure avec le Danemark est réelle et mesurée : ses actifs de retraite atteignent 206 % du PIB, quand les fonds de pension français ne dépassaient pas 2,6 % du PIB en 2020 selon l'OCDE. Une partie de l'effort danois pour la retraite est donc de l'épargne investie, là où la France paie les pensions d'aujourd'hui avec les cotisations d'aujourd'hui. Nuance à garder : le Danemark dépense lui aussi beaucoup en transferts sociaux, mais davantage ciblés sur les actifs.

### Leviers ajoutés

| Levier | Variable | Ce que le joueur peut faire de l'argent |
| --- | --- | --- |
| Plafonnement des pensions | Plafond mensuel, indexation différenciée au-dessus d'un seuil | Le réaffecter à l'investissement public, à une baisse d'impôts, à la dette ou à un fonds |
| Capitalisation obligatoire | Taux de cotisation vers des fonds de pension, gestion publique ou paritaire | Constituer progressivement un stock d'épargne investie, en France ou non |
| Règle d'affectation | Part des économies fléchée vers l'investissement | Rendre crédible l'usage des économies (effet sur la prime de risque) |
| Fonds souverain | Dotation, mandat d'investissement | Investir en France ou dans le monde, verser un dividende |

La transition est le cœur du jeu : passer de la répartition à une part de capitalisation oblige une génération à payer deux fois (les pensions en cours et sa propre épargne). Le moteur le montre par segment d'âge, avec l'effet sur le vote des retraités, qui votent le plus.

Les effets de long terme de l'investissement public (élasticité de la production au capital public, multiplicateurs à 4 ans) entrent au registre avec leurs fourchettes, à extraire des méta-analyses et des travaux du FMI par l'économètre.

### Marchés financiers et contrôle des entreprises

La fiscalité des entreprises se lit aussi en Bourse : ce que l'État prélève sur les bénéfices réduit ce qui revient aux actionnaires, donc la valeur des entreprises, donc leur capacité à acheter ou leur risque d'être achetées.

- **Valorisation** : pour chaque branche cotée, valeur = bénéfices après impôt attendus, actualisés au taux sans risque plus une prime de risque actions, moins la croissance attendue. Un IS plus lourd, une instabilité politique ou une menace d'expropriation font baisser la valeur ; une baisse d'impôt ou une croissance plus forte la font monter.
- **Rachats étrangers** : quand la valeur d'une entreprise française baisse par rapport à ses concurrentes étrangères, la probabilité d'une offre de rachat augmente. Ce sont des événements : le joueur peut laisser faire, bloquer au titre du contrôle des investissements étrangers (avec un coût diplomatique et un signal aux investisseurs), entrer au capital par le fonds souverain, ou négocier des engagements (emploi, siège, recherche).
- **Fusions et acquisitions** : quand les entreprises françaises sont bien valorisées, elles rachètent à l'étranger ; cela renforce les grands groupes, mais peut déplacer des centres de décision et des emplois.
- **Patrimoine des ménages** : la valeur des actions entre dans le patrimoine perçu des ménages aisés et dans les fonds de retraite par capitalisation, s'ils existent ; elle pèse sur leur consommation et leur opinion.
- **Calibrage** : capitalisations et bénéfices par branche (Banque de France, émetteurs cotés), part des capitaux étrangers dans les grandes entreprises, décisions de contrôle des investissements étrangers. Les probabilités de rachat sont une **hypothèse de jeu** calée sur les fréquences historiques.

### Politique industrielle : les axes d'investissement stratégique

Au lieu de baisser les impôts, le joueur peut concentrer l'argent sur des axes : robotique, IA, énergie, santé, spatial et défense, semi-conducteurs. Chaque axe se débloque dans un arbre et reçoit une enveloppe pluriannuelle.

| Canal | Effet modélisé | Délai |
| --- | --- | --- |
| Recherche publique et crédits aux entreprises | Hausse de la productivité de la branche, avec des retombées sur les autres | 3 à 10 ans |
| Attraction des chercheurs | Arrivées de chercheurs et d'ingénieurs selon les moyens, les salaires et la fiscalité comparés ; leur mobilité est un paramètre sourcé | 1 à 5 ans |
| Capital public dans des entreprises du secteur | Investissement, emplois, valeur détenue par le fonds | 2 à 8 ans |
| Robotisation à grande échelle | Productivité et compétitivité à l'export ; tâches automatisées ; selon les règles choisies par le joueur, baisse des heures, hausse des salaires ou suppressions de postes | 3 à 10 ans |

Les risques sont modélisés avec la même rigueur que les gains : mauvais choix d'axe (le monde caché décide quels axes rapportent), éviction de l'investissement privé, aides d'État refusées par Bruxelles hors des projets européens autorisés, coût pour la dette si les gains tardent. Les cas de référence (plan France 2030, Plan Calcul, politique industrielle coréenne et chinoise, Agence de projets de recherche américaine) sont à extraire par l'économiste des cas comparés.

C'est l'outil central d'une voie « socialiste d'investissement » : des impôts élevés, mais affectés à du capital productif plutôt qu'à des transferts. Elle peut réussir ou échouer selon les axes choisis et le monde tiré ; c'est ce qui la rend intéressante à jouer.
