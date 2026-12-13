// Couleurs : extraits portés de third_party/europe-civilization/web/js/color.js (MIT, voir hex.ts), plus l'échelle
// séquentielle du calque. Aucune couleur ne qualifie un camp (docs/spec/51-carte-et-interface.md).

export type Rgb = readonly [number, number, number];

export function parseHex(hex: string): Rgb {
  const n = parseInt(hex.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}

export const mix = (a: Rgb, b: Rgb, t: number): Rgb => [
  a[0] + (b[0] - a[0]) * t,
  a[1] + (b[1] - a[1]) * t,
  a[2] + (b[2] - a[2]) * t,
];

export const css = (c: Rgb): string => `rgb(${String(Math.round(c[0]))},${String(Math.round(c[1]))},${String(Math.round(c[2]))})`;

/** Interpolation linéaire entre les arrêts d'une rampe, t borné à [0, 1]. */
export function rampColor(arrets: readonly Rgb[], t: number): Rgb {
  const tt = Math.min(1, Math.max(0, t));
  const dernier = arrets.length - 1;
  const f = tt * dernier;
  const k = Math.min(dernier - 1, Math.floor(f));
  const a = arrets[k];
  const b = arrets[k + 1];
  if (!a || !b) throw new Error("rampe d'au moins deux arrêts requise");
  return mix(a, b, f - k);
}

/** Luminance relative (0 à 1) d'une couleur sRGB. */
export function luminance(c: Rgb): number {
  const f = (v: number): number => {
    const x = v / 255;
    return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4;
  };
  return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]);
}

// Rampe séquentielle d'une seule teinte (bleus), du clair au sombre : la luminosité décroît de façon monotone,
// donc la lecture reste possible en niveaux de gris et pour les daltoniens. Aucun jugement porté par la teinte.
export const RAMPE_BLEUE: readonly Rgb[] = ["#cfe1f2", "#a6c8e4", "#7aaed6", "#5392c4", "#3374b0", "#1d5694", "#103a6e", "#08244a"].map(parseHex);

export const COULEUR_MER = "#f1f3f5";
export const COULEUR_PAYS_VOISINS = "#d5d8dc";
export const COULEUR_SANS_DONNEE = "#e3e5e8";

export interface Echelle {
  readonly min: number;
  readonly max: number;
  /** Couleur d'une valeur, bornée au domaine. */
  couleur(v: number): Rgb;
  /** Position de 0 à 1 dans le domaine (0,5 si le domaine est réduit à un point). */
  position(v: number): number;
}

/** Échelle linéaire sur [min, max] des valeurs données ; null si aucune valeur finie. */
export function construireEchelle(valeurs: readonly number[]): Echelle | null {
  const finies = valeurs.filter((v) => Number.isFinite(v));
  if (finies.length === 0) return null;
  const min = Math.min(...finies);
  const max = Math.max(...finies);
  const position = (v: number): number => (max > min ? Math.min(1, Math.max(0, (v - min) / (max - min))) : 0.5);
  return { min, max, position, couleur: (v) => rampColor(RAMPE_BLEUE, position(v)) };
}
