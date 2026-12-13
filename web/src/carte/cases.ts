// Classement des cases par aplat : une classe par territoire, une pour les pays voisins, la mer est omise.
// Fonctions pures (testables sans navigateur) ; le dessin vit dans rendu.ts.

import type { CarteDonnees } from "./donnees";
import type { Grille } from "./hex";

/** Hauteur d'une bande de lignes de cases : unité de découpage pour ne dessiner que le visible. */
export const LIGNES_PAR_BANDE = 8;

export interface ClasseCases {
  /** Indice dans `territoires` (0 à n−1), ou n pour les pays voisins. */
  classe: number;
  /** Cases de la classe, groupées par bande de lignes. */
  bandes: number[][];
}

export const classeVoisins = (carte: CarteDonnees): number => carte.territoires.length;

export function classeDeCase(carte: CarteDonnees, i: number): number | null {
  const pays = carte.casesPays[i] ?? -1;
  if (pays < 0) return null;
  const territoire = carte.casesTerritoire[i] ?? -1;
  return territoire >= 0 ? territoire : classeVoisins(carte);
}

export function classerCases(carte: CarteDonnees): ClasseCases[] {
  const nbBandes = Math.ceil(carte.grille.lignes / LIGNES_PAR_BANDE);
  const classes: ClasseCases[] = Array.from({ length: carte.territoires.length + 1 }, (_, classe) => ({
    classe,
    bandes: Array.from({ length: nbBandes }, () => []),
  }));
  const taille = carte.grille.colonnes * carte.grille.lignes;
  for (let i = 0; i < taille; i++) {
    const c = classeDeCase(carte, i);
    if (c === null) continue;
    const bande = Math.trunc(i / carte.grille.colonnes / LIGNES_PAR_BANDE);
    classes[c]?.bandes[bande]?.push(i);
  }
  return classes;
}

/** Rectangle englobant (centres des cases terrestres), pour la vue d'ensemble. */
export function englobantTerre(carte: CarteDonnees, grille: Grille): { x0: number; y0: number; x1: number; y1: number } {
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  const taille = grille.size;
  for (let i = 0; i < taille; i++) {
    if (classeDeCase(carte, i) === null) continue;
    const x = grille.cx(i);
    const y = grille.cy(i);
    x0 = Math.min(x0, x);
    x1 = Math.max(x1, x);
    y0 = Math.min(y0, y);
    y1 = Math.max(y1, y);
  }
  const marge = grille.R;
  return { x0: x0 - marge, y0: y0 - marge, x1: x1 + marge, y1: y1 + marge };
}
