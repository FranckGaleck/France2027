## Jalons et critères de fin

> **Réorientation du 2026-12-14 (ADR 0006).** L'ordre et le contenu des jalons sont remplacés par `docs/ROADMAP.md`.
> Voici le découpage :
> - **J1** : démo web « Budget 2028 », publique début mai 2027 ; mois 1 à 12 ; épisodes CICE et IR-2020 ; critères P0.
> - **J1b** : clôture du J1, années 2 et 3, ISF-IFI-2018, RETR-2010, TAUX-2022, page Steam, démo de bureau pour le Next Fest de juin.
> - **J2** : arc du mandat (élection, partis, ministres, événements).
> - **J3** : largeur fiscale et sociale.
> - **J4** : accès anticipé payant.
> - **Ensuite** : mises à jour et extensions (IA, Europe complète, marchés, retraites par génération, modding).
>
> Le tableau ci-dessous est conservé comme référence du contenu à répartir. Ses critères de validation restent ceux
> des mécanismes concernés, quel que soit leur nouveau jalon.

Huit jalons mènent à une bêta publique en un an environ, à raison d'une dizaine d'heures de supervision par semaine. Le J1 est la seule promesse ferme : un jeu jouable, petit, validé sur quatre épisodes. Chaque jalon suivant ajoute de la profondeur sans casser la suite de validation.

| Jalon | Contenu | Critères de fin | Durée estimée |
| --- | --- | --- | --- |
| **J0 — Fondations** | Dépôt, CI, équipe d'agents ; moteur Rust minimal (boucle de temps, générateur aléatoire, empreinte d'état, sauvegarde et rejeu) compilé en WASM et en Python ; pipeline avec 3 sources ; registre des paramètres et des sources ; gabarit de fiche ; **un mécanisme de bout en bout** : barème de l'impôt sur le revenu sur 5 000 ménages synthétiques ; carte recadrée affichant le revenu disponible par région ; document de design du directeur de jeu (boucle, ressources, premier arbre sur papier) | `make test` et `make lint` verts ; épisode IR-REC dans ± 3 % ; même empreinte d'état après rejeu dans Chromium, Firefox, WebKit et Python ; fiche FIS-001 validée ; sources vérifiées par le vérificateur ; budget de performance mesuré sur ta machine ; décision Rust ou TypeScript consignée dans un ADR | 3 semaines |
| **J1 — Tranche verticale « Budget 2028 »** | 14 territoires, 5 blocs voisins, 12 leviers, cœur macro stock-flux à 10 branches, travail, logement, finances publiques, 3 flux de mobilité, ~30 segments, opinion et vote simplifiés, Parlement simplifié, règles européennes de base (TVA, Pilier 2, déficit excessif), monde caché ; **jeu** : 3 ressources, arbre commun et deux voies partielles (6 nœuds chacune), 10 décrets, 3 crises, tutoriel ; interface complète du J1 ; 300 fragments de texte ; robots joueurs v1 | Partie de 3 ans jouable sans erreur ; épisodes ISF-IFI-2018, CICE, RETR-2010, TAUX-2022 verts ; invariants comptables verts ; sur 200 parties de robots, aucune stratégie ne domine ; 5 testeurs extérieurs finissent sans aide le tutoriel et la première année complète (environ 2 heures) et lui donnent au moins 7/10 en plaisir de jeu ; budget de performance tenu sur ta machine | 7 à 9 semaines |
| **J2 — Fiscalité complète** | Départements ; 30 000 ménages ; tous les impôts ; oracle OpenFisca ; patrimoine et successions ; arbres social-démocrate et libéral complets | Épisodes TAXE-75 et TVA-RESTO verts ; oracle à 1 € près ; recettes à ± 3 % ; équilibrage des deux voies validé par les robots | 6 semaines |
| **J3 — Politique complète** | Partis, chefs, groupes d'intérêt, grèves ; procédure parlementaire complète ; Sénat ; élections par circonscription ; dissolution ; arbre souverainiste et autoritaire avec sa cascade institutionnelle | Résultats 2024 reproduits par département à moins de 5 points par famille ; épisodes CARBONE-2018 et RETR-2023 verts ; la voie autoritaire déclenche bien censure, CEDH et prime de risque | 8 semaines |
| **J4 — Europe et monde** | Conseil de l'UE et capital diplomatique, initiatives, désobéissance, sortie de l'Union ; OCDE et G20 ; accords qui réduisent la concurrence fiscale ; arbre socialiste complet (pacte de réinvestissement, fonds souverain, dividende citoyen) | Épisode « impôt plancher de 2 % » reproduit dans la procédure ; un accord OCDE réduit bien la fuite dans le moteur ; robots : la voie socialiste réussit dans certains mondes et échoue dans d'autres | 6 semaines |
| **J5 — IA et marchés** | Scénario IA par métier, leviers IA ; marchés financiers (valorisations, rachats étrangers, fusions) ; axes d'investissement stratégique ; voisins réactifs, sièges sociaux, frontaliers, prime de risque et notation | Épisodes DANEMARK, EMPLOI-PUB-UK, EMPLOI-PUB-GR-PT, OAT-2024 verts ; faits 2025-2026 sur l'emploi des jeunes reproduits en ordre de grandeur | 7 semaines |
| **J6 — Retraites et protection sociale** | Modèle par génération, assurance chômage, prestations détaillées | Projections du Conseil d'orientation des retraites reproduites à ± 0,3 point de PIB sur le solde à 10 ans | 6 semaines |
| **J7 — Bêta publique** | Événements, 3 000 fragments, équilibrage final, modding documenté, version bureau, direction artistique finale | Revue de neutralité complète ; 20 testeurs ; aucun bug bloquant ; budget de performance tenu | 8 semaines |

Une fonctionnalité hors du jalon en cours va dans `docs/ROADMAP.md`, pas dans le code. Un jalon qui dépasse le double de sa durée estimée déclenche une revue de périmètre par le manager et l'architecte, puis ta décision.
