# ADR 0002 — Consignes et arbitrages du jalon 0

- Statut : accepté
- Date : 2026-12-13
- Auteur : manager, après consultation d'`architecte`, `directeur-jeu`, `econometre` et `conformite`
  (plan validé par l'architecte et le directeur de jeu)

## Contexte

La ligne J0 de `docs/spec/80-jalons.md` laisse ouverts plusieurs choix : grandeur exacte comparée par
l'épisode IR-REC, unité de la population synthétique, libellé du calque de la carte, sources de données et
contours, agents activés hors de la colonne « Actif dès ». Règle du manager : l'option la plus simple et la
plus réversible, consignée ici.

## Décisions

1. **Cible d'IR-REC.** La grandeur comparée est le montant des **droits simples issus du barème** (après
   quotient familial, plafonnement et décote ; avant réductions, crédits et prélèvements libératoires), au
   niveau national, tel que publié par une source nationale de la DGFiP distincte des marges de calage. Un seul
   millésime, commun à la cible, aux marges et au barème (barème de la loi de finances N+1 pour les revenus N),
   fixé par `econometre` après vérification de la source. Les recettes budgétaires (qui incluent le PFU, les
   crédits et les effets de caisse du prélèvement à la source) ne sont pas une cible honnête pour un barème seul.
2. **Tranches plutôt que déciles.** La « répartition par décile » de `60-validation.md` est remplacée, pour IR-REC,
   par la répartition par **tranche de revenu fiscal de référence** publiée par la DGFiP. Au J0 elle est
   informative ; seul le total à ± 3 % est bloquant, jugé selon la règle de `60-validation.md` (médiane de
   l'ensemble dans la fourchette, intervalle à 80 % qui la recoupe) sur un ensemble d'environ 30 populations à
   graines fixes. La valeur obtenue sur la population du jeu est rapportée à côté.
3. **Pas de validation circulaire.** L'impôt n'entre pas dans les marges de calage ; la situation familiale et
   les parts viennent d'un tableau distinct de celui de la cible ; au moins une grandeur témoin reste hors
   calage ; marges, cible et témoin sont gelés dans `validation/episodes/IR-REC.yaml` avant la construction de
   la population. Le rapport qualifie IR-REC de **contrôle comptable** du barème et de la population, pas de
   validation indépendante. Tout paramètre calé est inscrit au registre comme tel.
4. **Hauts revenus sur-représentés.** La population de 5 000 foyers sur-échantillonne les hautes tranches, avec
   des poids, pour que le dernier centile ne domine pas le bruit.
5. **Ménage et foyer.** Au J0 un ménage synthétique contient exactement un foyer fiscal (hypothèse de jeu) ; le
   modèle de données et le fichier distinguent déjà ménage et foyer, pour ne pas casser le contrat au J2.
6. **Territoires.** 13 régions métropolitaines et l'outre-mer agrégé (14 territoires, comme au J1) ; l'outre-mer
   apparaît dans un encart de la carte (une entrée de légende n'est qu'un dernier recours, à l'appréciation du
   directeur de jeu).
7. **Calque de la carte.** Titre : « Revenu après impôt sur le revenu, par foyer fiscal (sortie du modèle, J0) »,
   avec la mention « pas le revenu disponible au sens de l'Insee ». Statistique : médiane par foyer, en euros par
   an, millésime indiqué, arrondie à 100 €. Échelle séquentielle à une teinte, accessible ; contours des régions ;
   survol (valeur, nombre de foyers synthétiques, source) ; lien vers la fiche FIS-001. Filosofi ne sert que de
   contrôle d'ordre de grandeur.
8. **Sources de données du pipeline.** DGFiP (impôt sur le revenu par commune et statistiques nationales de
   l'IR), Insee Filosofi (tableaux régionaux publiés), IGN Admin Express COG-CARTO, couche régions (pas de GISCO
   pour la France, conformément à `70-licences.md`) ; Natural Earth (domaine public) pour les pays voisins. Seule
   la couche utile est téléchargée, dans le cache non versionné. Les autres sources du registre restent
   `a_verifier`.
9. **Fichiers construits.** `data/jeu/` (versionné) ; `data/cache/` et `data/interim/` ignorés par git. Une seule
   population (graine fixée) est versionnée ; les autres tirages de l'ensemble sont régénérés par la validation.
10. **Agents.** `data-scientist` est activé pour la seule population synthétique, `dev-interface` pour le seul pont
    moteur ↔ interface ; `ux-designer` reste inactif.
11. **Point de décision Rust ou TypeScript (ADR 0001).** Numérateur « outillage Rust » : installation, liaisons
    WASM et Python, jobs CI moteur, WASM et Python, corrections dues à la compilation croisée. Dénominateur :
    toutes les tâches du jalon, en durée réelle d'agent et en allers-retours. `devops` et `dev-moteur` séparent
    « outillage » et « logique » dans leurs rapports ; le manager relève les durées.
12. **WebKit en local.** La CI fait foi ; l'humain lance une fois `sudo npx playwright install-deps` s'il veut
    WebKit sous WSL2.

## Alternatives écartées

- Cible sur les recettes budgétaires de l'IR : non reproductibles par un barème seul à ± 3 %.
- Contours GISCO NUTS : plus légers, mais copyright EuroGeographics à vérifier ; `70-licences.md` impose l'IGN.
- Libellé « revenu disponible » : trompeur au J0 (ni cotisations, ni CSG, ni prestations).

## Conséquences

- `validation/episodes/IR-REC.yaml` et `docs/spec/60-validation.md` divergent sur « décile » : l'épisode fait foi
  pour le J0 ; la spec sera alignée en fin de jalon.
- Hors périmètre, reporté dans `docs/ROADMAP.md` : leviers jouables, interface hors carte, autres impôts,
  départements, prestations, monde caché complet, robots joueurs, OpenFisca.

## Décisions du manager du 14 décembre 2026 (premier verdict IR-REC)

Premier verdict de `make valider` : échec (médiane 104,849 Md€, +7,1 %). Le diagnostic
d'econometre (`validation/diagnostics/IR-REC-2026-12-14.md`), écrit avant tout recalcul et fondé
sur des grandeurs hors impôt, relève des défauts de construction de la population.

13. **Corriger avant de décider.** Le critère « IR-REC dans ± 3 % » est un critère de fin du J0 :
    les corrections C1 à C5 du diagnostic sont faites dans le jalon. Elles se jugent sur leurs
    grandeurs de contrôle (complément de RFR, RFR par part, parts au sommet), jamais sur l'impôt
    obtenu ni sur les témoins. Une seule passe de correction ; si l'épisode reste rouge, le
    verdict est consigné tel quel et la décision de clore remonte à l'humain.
14. **Pas de dégel d'IR-REC.** Les contrôles des corrections C3 et C4 (effectifs et RFR par part
    des dixièmes, parts du dernier centième et du dernier millième) restent de la structure a
    priori contrôlée, pas des marges de calage.
15. **Texte gelé sur les revenus au quotient.** Le sens du biais écrit dans IR-REC.yaml est faux
    (le modèle les impose au barème plein, donc il est plus haut). La phrase est corrigée par
    econometre avec une trace dans le fichier ; cible, marges et témoins sont inchangés.
16. **Clôture du J0 avec IR-REC en échec (décision de l'humain, 14 décembre 2026).** Après la passe
    unique de correction, la médiane est de 94,070 Md€ (−3,9 %), hors de la fourchette. L'humain a
    choisi de clore le jalon avec l'échec écrit dans `validation/decisions.yaml`, plutôt qu'une seconde
    passe sur la part hors barème au sommet. Le critère « IR-REC dans ± 3 % » du J0 n'est donc pas
    atteint ; l'épisode est repris au J1, avec un contrôle du sommet fixé par écrit avant tout calcul.
