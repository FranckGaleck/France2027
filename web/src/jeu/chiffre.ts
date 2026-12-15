// Un chiffre affiché et son état (docs/ux/j1-chiffres.md §1 et §2). Le type rend la règle impossible à contourner :
// un chiffre `prevu` ne se construit pas sans sa bande, un chiffre `mecanique` porte toujours son étiquette, un
// chiffre `publie` porte toujours sa période. Un chiffre sans état connu ne s'affiche pas (il n'a pas de forme ici).

import type { TrimestreCivil } from "../moteur/client";

/** Texte exact de l'étiquette R2 (la même à la hausse et à la baisse) : clé de traduction. */
export const ETIQUETTE_MECANIQUE = "chiffre.etat.mecanique" as const;

/** Unités d'affichage. */
export type UniteAffichage = "euros" | "part" | "foyers" | "entier";

interface Base {
  readonly valeur: number;
  readonly unite: UniteAffichage;
  /** Écrire le signe (variations). */
  readonly signe?: boolean;
}

export interface ChiffrePublie extends Base {
  readonly etat: "publie";
  readonly trimestre: TrimestreCivil;
  /** 1 : première estimation ; 2 : révisée. */
  readonly estimation: 1 | 2;
  /** Indice du mois de publication. */
  readonly publie_a: number;
  /** Historique initial : hypothèse de scénario plutôt que valeur observée. */
  readonly scenario: boolean;
}

export interface ChiffrePrevu {
  readonly etat: "prevu";
  readonly mediane: number;
  readonly bas: number;
  readonly haut: number;
  readonly unite: UniteAffichage;
  readonly signe?: boolean;
}

export interface ChiffreMecanique extends Base {
  readonly etat: "mecanique";
  readonly etiquette: typeof ETIQUETTE_MECANIQUE;
}

export interface ChiffreModele extends Base {
  readonly etat: "modele";
}

export interface ChiffreRegle extends Base {
  readonly etat: "regle";
}

export interface ChiffreEnCours {
  readonly etat: "en_cours";
  readonly recus: number;
  readonly total: number;
}

export type Chiffre = ChiffrePublie | ChiffrePrevu | ChiffreMecanique | ChiffreModele | ChiffreRegle | ChiffreEnCours;

export type EtatChiffre = Chiffre["etat"];

/** Seul constructeur d'un chiffre mécanique : l'étiquette ne peut pas manquer. */
export function mecanique(valeur: number, unite: UniteAffichage, signe = false): ChiffreMecanique {
  return { etat: "mecanique", valeur, unite, signe, etiquette: ETIQUETTE_MECANIQUE };
}

export function modele(valeur: number, unite: UniteAffichage): ChiffreModele {
  return { etat: "modele", valeur, unite };
}

export function regle(valeur: number, unite: UniteAffichage = "entier"): ChiffreRegle {
  return { etat: "regle", valeur, unite };
}
