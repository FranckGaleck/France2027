# Spécification de données : épisodes TAUX-2022 (pour data-engineer)

- Auteur : econometre (tâche J1-A3c), 2026-12-14
- Épisodes servis : `validation/episodes/TAUX-2022.yaml`, `TAUX-2022-TRANSACTIONS.yaml`, `TAUX-2022-CHANTIERS.yaml`
- Fichier à produire : `validation/donnees/taux_2022.json` (constructeur `pipeline/build/`, contrat à ajouter à
  `docs/DATA_CONTRACTS.md`, section « Données de validation »)
- Règle : data-engineer **extrait** des séries publiées et ne calcule aucune cible. La cible se déduit des valeurs
  extraites par la règle gelée dans chaque épisode, appliquée par econometre, qui inscrit ensuite les bornes et
  passe le statut à `extraite`. Personne ne regarde de sortie du moteur sur ces blocs avant ce gel.

## 1. Fenêtre et dates

| Élément | Valeur | Raison |
| --- | --- | --- |
| Trimestre de base | 2022T2 | Dernier trimestre avant la première hausse des taux directeurs de la BCE (juillet 2022, à vérifier dans `bce-taux-directeurs`) |
| Trimestre final | 2024T2 | Huit trimestres après la base ; dernier trimestre avant la première baisse des taux (juin 2024, à vérifier) |
| Mois de base et final (séries mensuelles) | juin 2022 et juin 2024 | Fins des trimestres de base et final |

La fenêtre est fixée par le calendrier de la politique monétaire, pas par les points hauts ou bas des séries.
Si `bce-taux-directeurs` contredit l'une des deux dates, data-engineer le signale et ne change rien : la
fenêtre se corrige par décision écrite du manager.

## 2. Séries à extraire (résultats comparés)

Pour chaque série : identifiant exact, libellé tel que publié, unité, correction (brute ou CVS), date de
publication du millésime lu, URL, taille et sha256 du fichier téléchargé, valeurs de la base et de la fin de la
fenêtre, et toutes les valeurs intermédiaires (pour les graphiques du rapport).

| Clé | Grandeur | Source (registre) | Niveau géographique | Fréquence | Correction | Remarques |
| --- | --- | --- | --- | --- | --- | --- |
| `prix_anciens_france` | Indice des prix des logements anciens, ensemble (appartements et maisons) | `insee-ipla-indicateur` (BDM de l'Insee) | France (hors Mayotte) | Trimestrielle | CVS si publiée, sinon brute, et le dire | Base 100 en 2015 ; millésime le plus récent (les indices sont révisés) |
| `prix_anciens_idf` | Même indice | idem | Île-de-France | Trimestrielle | idem | — |
| `prix_anciens_province` | Même indice | idem | Province | Trimestrielle | idem | — |
| `transactions_anciens_france` | Nombre de transactions de logements anciens cumulé sur 12 mois | Série nationale publiée par l'IGEDD à partir des données notariales et de la DGFiP, reprise dans les Informations rapides Notaires-Insee : **source à identifier et à inscrire au registre** (`a_verifier`) | France | Trimestrielle (fin de trimestre) | Brute | Si la série n'est publiée qu'en graphique, le dire : la cible restera alors `a_extraire` |
| `transactions_dvf_regions` | Nombre de mutations de type « vente » de maisons et d'appartements, par région, cumulé sur 12 mois | `dgfip-dvf` | 13 régions métropolitaines de 2016 (hors Alsace-Moselle, absente de DVF) ; DOM hors Mayotte | Annuelle glissante, calculée des fichiers semestriels ou annuels | Brute | Comptage selon une règle écrite dans le constructeur (une mutation = une vente ; logements seulement ; doublons de lignes par lot dédupliqués) ; témoin de ventilation, pas une cible nationale |
| `chantiers_france` | Logements commencés, cumul sur 12 mois | `sdes-sitadel-series-mensuelles` | France | Mensuelle | Données estimées en date réelle ; brutes | — |
| `chantiers_regions` | Même série | idem | 13 régions de 2016 et DOM | Mensuelle | idem | Régions de 2016 seulement (les anciennes régions ne sont plus publiées) |

## 3. Données d'entrée du scénario (exogènes du moteur, pas des cibles)

| Clé | Grandeur | Source | Fréquence |
| --- | --- | --- | --- |
| `taux_bce_depot` | Taux de la facilité de dépôt de la BCE | `bce-taux-directeurs` | Dates de décision |
| `taux_credit_habitat` | Taux moyen des crédits nouveaux à l'habitat des ménages | Banque de France, Webstat : **série à identifier et à inscrire au registre** | Mensuelle |
| `taux_oat_10_ans` | Taux de l'OAT à 10 ans | Banque de France ou Agence France Trésor : **série à identifier et à inscrire au registre** | Mensuelle |

Ces séries servent au scénario simulé (trajectoire observée des taux), sur toute la fenêtre plus quatre
trimestres avant la base (2021T2 à 2024T2).

## 4. Format de `validation/donnees/taux_2022.json`

```json
{
  "fenetre": {"base": "2022T2", "fin": "2024T2"},
  "series": {
    "<cle>": {
      "source": "<id du registre>",
      "identifiant": "<identifiant de la série>",
      "libelle": "<libellé publié>",
      "unite": "<unité>",
      "correction": "brute | cvs | cvs-cjo",
      "millesime": "<date de publication>",
      "provenance": {"url": "…", "telecharge_le": "AAAA-MM-JJ", "taille": 0, "sha256": "…"},
      "valeurs": {"<période>": 0.0}
    }
  }
}
```

- Une série régionale porte une entrée par région, avec le code de région du `territoires.json` du jeu.
- Aucune valeur arrondie : les valeurs sont recopiées telles que publiées.
- `check()` : présence des clés, base et fin présentes pour chaque série, provenance complète ; passe en CI sans
  cache (il ne lit que `validation/donnees/`).

## 5. Ce que data-engineer rend

- Le fichier ci-dessus et son constructeur ; les entrées de registre ajoutées (`a_verifier`).
- Pour chaque série, une ligne « trouvée / non trouvée / seulement en graphique ».
- Aucun calcul de variation ni de fourchette : econometre applique la règle des épisodes.
