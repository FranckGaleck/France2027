# Décisions d'architecture et de conception (ADR)

Un fichier par décision : `NNNN-<sujet>.md` avec Contexte, Décision, Alternatives, Conséquences. Une décision
acceptée ne se réécrit pas : elle s'amende (section « Amendements », `An`) ou est remplacée par un nouvel ADR.

| ADR | Sujet | Statut | Amendements |
| --- | --- | --- | --- |
| [0001](0001-moteur-rust-ou-typescript.md) | Moteur en Rust ou en TypeScript (point de décision de fin du J0) : Rust maintenu | acceptée (2026-12-14) | — |
| [0002](0002-consignes-j0.md) | Consignes et arbitrages du jalon 0 (décisions 1 à 16) | accepté (2026-12-13) | Décisions 13 à 16 du 2026-12-14 (premier verdict d'IR-REC, clôture avec IR-REC en échec) |
| [0003](0003-architecture-moteur-j0.md) | Architecture du moteur au J0 : crates, déterminisme, sauvegarde, API et contrats de données (D1 à D16) | accepté (2026-12-13) | A1 liquidation en entiers exacts ; A2 régularisations (`CommandeInvalide`, unités de jeu) ; A3 régularisations de fin du J0 (format v1 à la fusion, deux fichiers de référence, borne de 2^49 € des entrées de FIS-001) ; A4a contrats de la tranche B du J1 (calendrier, trimestre agrégé, `Etat` v2, crate `f27-conseil` et aveuglement, tirages indexés, prévision par membre et Workers, `Lot`, prix et refus structurés, `bornes`, études, clôture, unités de jeu, versions des sauvegardes) |
| [0004](0004-consignes-j1.md) | Consignes du jalon 1 « Budget 2028 » : décisions de l'humain, reprise d'IR-REC, plan, décisions du manager en cours de jalon | accepté (2026-12-14) | Partie 3, points 1 à 10 (2026-12-14 et 15) |
| [0005](0005-millesimes.md) | Paquets de validation par millésime (IR-2020) : `params/millesimes/<a>/`, `validation/paquets/<a>/`, champ `usage` de `params.json`, chargement réservé aux évaluateurs (amende D15, complète D12 et A4a-4) | accepté (2026-12-14) | — |
| [0006](0006-reorientation-produit.md) | Réorientation produit : démo web « Budget 2028 » en mai 2027, Steam Next Fest de juin (version de bureau), accès anticipé ; épisodes reportés au J1b ; exposition commandée par la validation ; méthode (worktrees, dates système) | accepté (2026-12-14) | — |
| [0007](0007-hote-web-et-bureau.md) | Hôte web et bureau : interface `Hote`, sauvegardes IndexedDB (rotation, `persist()`, `.sav`), déploiement statique `/v/N/` sans service worker, navigateurs, reprise après plantage, télémétrie publique facultative (liste fermée, ni famille ni leviers), règles réseau et CSP, étude Tauri et repli Electron (complète D9 ; amende design.md §13.1, `70-licences.md`, `52-stack.md`) | accepté (2026-12-14) | — |
| [0008](0008-i18n.md) | Traduction : catalogues `content/i18n/<langue>/`, sous-ensemble ICU, pluriels et formats sans `Intl`, fragments `{id, emplacements typés}` choisis par `f27-textes` sans langue, formes des entités, événements en YAML (pas Ink), parité des clés dans `make check` (complète D12 ; amende `40-textes-sans-llm.md` et `51-carte-et-interface.md`) | accepté (2026-12-14) | — |
