// Seul champ de `VueJoueur` encore à venir : la nature (`observe` ou `scenario`) des valeurs de l'historique initial,
// que `macro.json` porte (`docs/DATA_CONTRACTS.md`, « historique_initial ») mais que la vue du joueur ne rend pas.
//
// Les champs livrés par le moteur avec C1-4 (leviers exposés, bande prévue et position des publications, variation
// « depuis le lancement », textes préparés) sont dans `moteur/types.ts`, dont `formes.test.ts` vérifie les clés
// exactes sur le moteur réel. Rien n'est calculé ici : ce sont des formes, pas des valeurs.

import type { Publication, PublicationPubliee, VueJoueur } from "../moteur/types";

// Transitoire : `fin/types-attendus.ts` (périmètre de dev-ux) importe encore ces deux noms d'ici. Une seule
// définition, celle de `moteur/types.ts`.
export type { PositionPublie, VariationDepuisLancement as DepuisLancement } from "../moteur/types";

/** Nature d'une valeur de l'historique initial ; absente tant que la vue ne la rend pas. */
export interface NaturePublication {
  readonly nature?: "observe" | "scenario";
}

/** Publication lue par le tableau de bord : historique initial (sans bande) ou publication de la partie. */
export type PublicationLue = (Publication | PublicationPubliee) & NaturePublication;

/** Vue du joueur dont l'historique initial peut porter sa nature. */
export type VueEtendue = Omit<VueJoueur, "publications"> & {
  readonly publications: Omit<VueJoueur["publications"], "historique_initial"> & {
    readonly historique_initial: readonly (Publication & NaturePublication)[];
  };
};

/** Lecture de la vue avec son champ à venir (aucune copie, aucune transformation). */
export const etendre = (vue: VueJoueur): VueEtendue => vue;
