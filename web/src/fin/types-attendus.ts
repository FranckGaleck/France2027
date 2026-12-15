// Formes de données ATTENDUES du moteur, que `web/src/moteur/types.ts` ne porte pas encore (tâche J1-DX1).
//
// Elles reprennent l'ADR 0003-A7 (points 1 et 6), l'ADR 0003-A5 (point 8, `VueJoueur.faits`) et le besoin D9 de
// `docs/ux/j1-parcours.md` §8.1. Le pont (`web/src/moteur/`) appartient à `dev-interface` : quand le moteur
// publiera ces champs (C1-4, lot de la révélation, EV-M), `dev-interface` les ajoutera à `VueJoueur` et à
// `Revelation`, et ces types se réduiront à des alias. Rien ici n'est calculé : ce sont des formes, lues telles
// quelles par les composants de `web/src/fin/` et `web/src/spectacle/`.
//
// Champs marqués « D9 » : demandés au moteur, pas encore au contrat d'A7. Ils sont facultatifs ; sans eux, l'écran
// se replie (axe sans les 30 points, pas de limites des quarts, pas de position du publié).

import type { TrimestreCivil } from "../moteur/types";

/** Quart de la fourchette des conseillers où tombe la vraie valeur (A7, point 6). */
export type Quart = "bas" | "milieu_bas" | "milieu_haut" | "haut";

export const QUARTS: readonly Quart[] = ["bas", "milieu_bas", "milieu_haut", "haut"];

/** Un des trois paramètres qui ont le plus pesé (A7, point 6), plus les champs du besoin D9. */
export interface ParametreDeterminant {
  readonly id: string;
  readonly score: number;
  readonly theta: number;
  readonly mediane_conseillers: number;
  readonly quart: Quart;
  /** D9 : les avis des conseillers, un par membre, dans l'ordre des membres. */
  readonly membres?: readonly number[];
  /** D9 : bornes de leur fourchette (quantiles `q_b` et `q_h` de JEU-001). */
  readonly bas?: number;
  readonly haut?: number;
  /** D9 : limites entre quarts (bas | milieu_bas, milieu_haut | haut) ; la médiane sépare les deux du milieu. */
  readonly limites_quarts?: readonly [number, number];
  /** D9 : unité du registre. */
  readonly unite?: string;
}

/** Position d'une valeur publiée par rapport à la bande prévue (A7, point 2). */
export type PositionPublie = "dans" | "au_dessus" | "au_dessous";

/** Une erreur de prévision (A7, point 6), triée par le moteur. */
export interface ErreurDePrevision {
  readonly variable: string;
  readonly trimestre: TrimestreCivil;
  readonly publie: number;
  readonly mediane: number;
  readonly bas: number;
  readonly haut: number;
  readonly ecart_normalise: number;
  readonly canal: string | null;
  /** D9 : position du publié, reprise de `publiees`. */
  readonly position?: PositionPublie;
  /** D9 : mois (indice) où la prévision a été faite, pour « prévue en juillet ». */
  readonly mois_prevision?: number;
  /** D9 : unité de la variable (sinon lue dans `depuis_lancement`). */
  readonly unite?: string;
}

/** Révélation au contrat d'A7 (amende `Revelation` de `moteur/types.ts`). */
export interface RevelationA7 {
  readonly erreurs_de_prevision: readonly ErreurDePrevision[];
  readonly parametres_determinants: readonly ParametreDeterminant[];
}

/** Valeur d'un fait public (types de contexte de l'ADR 0008, point 3.3). */
export interface ValeurFait {
  readonly nom: string;
  readonly type: string;
  readonly valeur: string | number | null;
}

/** Fait public daté (`VueJoueur.faits`, ADR 0003-A5, point 8). */
export interface FaitPublic {
  readonly mois: number;
  readonly type: string;
  readonly objet: string;
  readonly valeurs: readonly ValeurFait[];
}

/** Élément de `VueJoueur.publications.depuis_lancement` (A7, point 1). */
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

/** Lecture d'une valeur nommée d'un fait. */
export function valeurDuFait(fait: FaitPublic, nom: string): string | number | null {
  return fait.valeurs.find((v) => v.nom === nom)?.valeur ?? null;
}
