# Fixtures du moteur

Fixtures de test conformes au contrat D15 de `docs/adr/0003-architecture-moteur-j0.md` (`menages.json`,
`params.json`, `territoires.json`). Elles servent aux tests du moteur (Rust et Python) et au fichier de
référence `../reference/partie_j0.json`.

- `params.json` : les 37 paramètres légaux `fiscal.ir.*` de FIS-001, copiés de `data/jeu/params.json`
  (barème 2024, sources dans `params/registre/fiscalite_ir.yaml`), plus deux paramètres fictifs `test.*`
  (nature `monde` et `jeu`, statut `hypothese_de_jeu`) pour les tests des natures, et les deux paramètres de
  la date de départ `jeu.calendrier.depart_annee` et `depart_mois` (copies de `params/jeu/calendrier.yaml`,
  exigés à la création d'une partie depuis l'ADR 0003-A4a, point 1).
- `menages.json` : 6 ménages et 7 foyers ; les colonnes d'entrée de FIS-001 reprennent les cas types C1, C3,
  C8, C4, C9, C10 et C7 de `docs/mecanismes/FIS-001.md` ; les autres colonnes sont fictives, sans valeur
  économique (tests des types de colonnes).
- `territoires.json` : trois territoires fictifs, dont un d'outre-mer.

Modifier une fixture change l'empreinte du paquet et les empreintes de référence : régénérer
`../reference/partie_j0.json` et `../sauvegardes/` et le justifier dans le message de commit.
