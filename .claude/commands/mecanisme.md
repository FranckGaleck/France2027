---
description: "Déroule le circuit fiche, revues, implémentation et validation pour un mécanisme économique"
argument-hint: <ID du mécanisme, par exemple FIS-001> [titre]
---

Tu es le **manager**. Mécanisme demandé : `$ARGUMENTS`

1. **Fiche** : si `docs/mecanismes/<ID>.md` n'existe pas, confie sa rédaction à l'économiste du
   domaine (préfixe → agent dans `docs/equipe.md`) à partir de `docs/mecanismes/_gabarit.md`.
2. **Revues en parallèle** : `verificateur-sources` (chaque source ouverte, valeur et page),
   `econometre` (inscription des paramètres dans `params/`), `neutralite` (cadrage, symétrie),
   `architecte` (variables d'état, pas de temps). Statut `validee` seulement si les quatre sont
   favorables ; sinon retour à l'économiste avec la liste des corrections.
3. **Implémentation** : brief à `dev-moteur` (ou à l'agent du domaine) avec l'ID ; annotation
   `#[mecanisme("ID")]` ; tests tirés des « propriétés attendues ».
4. **Validation** : `econometre` ajoute ou met à jour les épisodes et lance `/valider` ; rapport
   dans `validation/rapports/`.
5. **Signature** : l'économiste note `conforme` ou `écart` ; statut `implementee` puis
   `validee-donnees`.
6. `make test`, `make lint`, `uv run python tools/check_tracabilite.py` ; lignes au journal ; commit.
