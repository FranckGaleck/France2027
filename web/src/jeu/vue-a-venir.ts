// Champs de `VueJoueur` prévus par les contrats mais absents du moteur du J0 : leviers exposés (ADR 0003-A4b,
// point 19), bande prévue et position des publications, variation « depuis le lancement » (ADR 0003-A7, points 1
// et 2, livrés avec C1-4), nature de l'historique initial (`macro.json`).
//
// Ils ne sont pas dans `moteur/types.ts`, dont `formes.test.ts` vérifie les clés exactes sur le moteur réel : ils y
// entreront avec la livraison du moteur. D'ici là, l'interface les lit s'ils sont présents, par ce seul module, et
// affiche un emplacement marqué sinon. Rien n'est calculé ici : ce sont des formes, pas des valeurs.

import type { Publication, TrimestreCivil, VueJoueur } from "../moteur/client";

/** Bande que les conseillers prévoyaient pour un trimestre publié (ADR 0003-A7, point 2). */
export interface BandePrevue {
  readonly mediane: number;
  readonly bas: number;
  readonly haut: number;
}

/** Position du publié par rapport à la bande prévue (bornes incluses dans `dans`). */
export type PositionPublie = "dans" | "au_dessus" | "au_dessous";

/** Publication enrichie par C1-4 (champs absents avant). */
export interface PublicationEtendue extends Publication {
  readonly nature?: "observe" | "scenario";
  readonly prevu?: BandePrevue | null;
  readonly position?: PositionPublie | null;
}

/** Variation « depuis le lancement » (ADR 0003-A7, point 1) : une seule définition, rendue par le moteur. */
export interface DepuisLancement {
  readonly id: string;
  readonly unite: string;
  readonly reference: { readonly valeur: number; readonly trimestre: TrimestreCivil };
  readonly derniere: {
    readonly valeur: number;
    readonly trimestre: TrimestreCivil;
    readonly mois_publication: number;
  } | null;
  readonly variation: number | null;
}

export type EtiquetteLevier = "valide" | "calibre_non_valide" | "effet_mecanique" | "simplification_de_jeu";

/** Levier exposé (ADR 0003-A4b, point 19) : un levier fermé est absent de la liste. */
export interface LevierExpose {
  readonly id: string;
  readonly parametres: readonly string[];
  readonly etiquette: EtiquetteLevier;
}

/** Vue du joueur avec les champs à venir, tous facultatifs. */
export type VueEtendue = Omit<VueJoueur, "publications" | "leviers"> & {
  readonly publications: {
    readonly historique_initial: readonly PublicationEtendue[];
    readonly publiees: readonly PublicationEtendue[];
    readonly provisoires: VueJoueur["publications"]["provisoires"];
    readonly depuis_lancement?: readonly DepuisLancement[];
  };
  /** `null` ou absent : le paquet n'a pas de liste de leviers (comportement du J0). */
  readonly leviers?: readonly LevierExpose[] | null;
};

/** Lecture de la vue avec ses champs à venir (aucune copie, aucune transformation). */
export const etendre = (vue: VueJoueur): VueEtendue => vue;
