// Port TypeScript de third_party/europe-civilization/web/js/hex.js (licence MIT, voir en bas du fichier).
// Grille hexagonale à sommet en haut, disposition « odd-r » ; identique à pipeline/core/hexgrid.py.
// Différences avec l'original : types ; sommets écrits en dur (pas de sin/cos) ; pas de hash01 (relief hors J0).
//
// Origine : Europe-Civilization, Copyright (c) 2026 Andrej Karpathy et les contributeurs europeciv (MIT).

export const SQRT3 = Math.sqrt(3);

/** Directions : 0 E, 1 SE, 2 SO, 3 O, 4 NO, 5 NE. L'arête d relie le sommet d au sommet d+1. */
const VOISINS: readonly (readonly (readonly [number, number])[])[] = [
  [[1, 0], [0, 1], [-1, 1], [-1, 0], [-1, -1], [0, -1]], // lignes paires
  [[1, 0], [1, 1], [0, 1], [-1, 0], [0, -1], [1, -1]], // lignes impaires
];

export interface PlageCases {
  r0: number;
  r1: number;
  c0: number;
  c1: number;
}

export interface Grille {
  readonly R: number;
  readonly W: number;
  readonly H: number;
  readonly cols: number;
  readonly rows: number;
  readonly size: number;
  /** Sommets relatifs au centre, dans l'ordre des directions (angles −30°, 30°, 90°, … 270°). */
  readonly corners: readonly (readonly [number, number])[];
  cx(i: number): number;
  cy(i: number): number;
  neighbour(i: number, d: number): number;
  cellAt(x: number, y: number): number;
  range(x0: number, y0: number, x1: number, y1: number): PlageCases;
}

export function makeGrid(parametres: { radius: number; cols: number; rows: number }): Grille {
  const { radius: R, cols, rows } = parametres;
  const W = SQRT3 * R;
  const H = 1.5 * R;
  const demi = W / 2;
  const corners: readonly (readonly [number, number])[] = [
    [demi, -R / 2],
    [demi, R / 2],
    [0, R],
    [-demi, R / 2],
    [-demi, -R / 2],
    [0, -R],
  ];
  return {
    R, W, H, cols, rows, size: cols * rows, corners,
    cx(i) {
      const r = Math.trunc(i / cols);
      return W * ((i % cols) + 0.5 * (r & 1));
    },
    cy(i) {
      return H * Math.trunc(i / cols);
    },
    neighbour(i, d) {
      const c = i % cols;
      const r = Math.trunc(i / cols);
      const decalage = VOISINS[r & 1]?.[d];
      if (!decalage) return -1;
      const nc = c + decalage[0];
      const nr = r + decalage[1];
      return nc < 0 || nr < 0 || nc >= cols || nr >= rows ? -1 : nr * cols + nc;
    },
    cellAt(x, y) {
      const q = ((SQRT3 / 3) * x - y / 3) / R;
      const r = ((2 / 3) * y) / R;
      let rx = Math.round(q);
      let rz = Math.round(r);
      const ry = Math.round(-q - r);
      const dx = Math.abs(rx - q);
      const dy = Math.abs(ry - (-q - r));
      const dz = Math.abs(rz - r);
      if (dx > dy && dx > dz) rx = -ry - rz;
      else if (dy <= dz) rz = -rx - ry;
      const row = rz;
      const col = rx + ((row - (row & 1)) >> 1);
      return col < 0 || row < 0 || col >= cols || row >= rows ? -1 : row * cols + col;
    },
    /** Plage inclusive de lignes et colonnes de cases touchant un rectangle du plan. */
    range(x0, y0, x1, y1) {
      return {
        r0: Math.max(0, Math.floor(y0 / H) - 1),
        r1: Math.min(rows - 1, Math.ceil(y1 / H) + 1),
        c0: Math.max(0, Math.floor(x0 / W) - 1),
        c1: Math.min(cols - 1, Math.ceil(x1 / W) + 1),
      };
    },
  };
}

/*
MIT License

Copyright (c) 2026 Andrej Karpathy
Copyright (c) 2026 the europeciv contributors (Europe adaptation)
*/
