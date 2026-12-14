// Mode à motifs : chaque classe porte, en plus de sa couleur, une trame distincte, pour qui ne distingue pas les
// couleurs (ou imprime en noir et blanc). Descripteurs seuls : le dessin sur canvas relève de la carte (tâche B5).
// Séquentielle : de la trame vide à la trame dense. Divergente : le sens de la hachure donne le signe
// (\ pour la baisse, / pour la hausse), la densité donne l'ampleur ; le centre reste uni.

export type FormeMotif = "uni" | "points" | "diagonale-montante" | "diagonale-descendante" | "quadrillage";

export interface Motif {
  readonly forme: FormeMotif;
  /** Écart entre deux éléments de trame, en pixels (0 pour uni). */
  readonly pas: number;
  /** Épaisseur du trait ou diamètre du point, en pixels. */
  readonly epaisseur: number;
}

export const MOTIFS_SEQUENTIELLE: readonly Motif[] = [
  { forme: "uni", pas: 0, epaisseur: 0 },
  { forme: "points", pas: 10, epaisseur: 1.5 },
  { forme: "points", pas: 6, epaisseur: 2 },
  { forme: "diagonale-montante", pas: 9, epaisseur: 1 },
  { forme: "diagonale-montante", pas: 5, epaisseur: 1.5 },
  { forme: "quadrillage", pas: 7, epaisseur: 1.5 },
  { forme: "quadrillage", pas: 4, epaisseur: 2 },
];

export const MOTIFS_DIVERGENTE: readonly Motif[] = [
  { forme: "diagonale-descendante", pas: 4, epaisseur: 2 },
  { forme: "diagonale-descendante", pas: 6, epaisseur: 1.5 },
  { forme: "diagonale-descendante", pas: 10, epaisseur: 1 },
  { forme: "uni", pas: 0, epaisseur: 0 },
  { forme: "diagonale-montante", pas: 10, epaisseur: 1 },
  { forme: "diagonale-montante", pas: 6, epaisseur: 1.5 },
  { forme: "diagonale-montante", pas: 4, epaisseur: 2 },
];

/** Trame pour les territoires sans donnée : points très espacés sur le gris neutre, distincte des 7 classes. */
export const MOTIF_SANS_DONNEE: Motif = { forme: "points", pas: 14, epaisseur: 1 };
