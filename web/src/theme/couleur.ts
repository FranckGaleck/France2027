// Outils de couleur purs (hors moteur) : analyse hexadécimale, luminance et contraste WCAG 2.x, simulation de
// daltonisme (Machado, Oliveira et Fernandes 2009, sévérité 1) et écart CIEDE2000. Servent aux jetons, au test
// de la palette et à la légende ; aucune valeur économique ne passe ici.

export type Rgb = readonly [number, number, number];

export function depuisHex(hex: string): Rgb {
  if (!/^#[0-9a-fA-F]{6}$/.test(hex)) throw new RangeError(`couleur hexadécimale invalide : ${hex}`);
  const n = parseInt(hex.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}

const versLineaire = (v: number): number => {
  const x = v / 255;
  return x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4;
};

const depuisLineaire = (x: number): number => {
  const y = x < 0 ? 0 : x > 1 ? 1 : x;
  return Math.round(255 * (y <= 0.0031308 ? 12.92 * y : 1.055 * y ** (1 / 2.4) - 0.055));
};

/** Luminance relative WCAG (0 à 1). */
export function luminance(c: Rgb): number {
  return 0.2126 * versLineaire(c[0]) + 0.7152 * versLineaire(c[1]) + 0.0722 * versLineaire(c[2]);
}

/** Rapport de contraste WCAG (1 à 21) ; AA exige 4,5 pour le texte courant, 3 pour le texte large et les éléments graphiques. */
export function contraste(a: Rgb, b: Rgb): number {
  const la = luminance(a);
  const lb = luminance(b);
  return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05);
}

export type Daltonisme = "deuteranopie" | "protanopie" | "tritanopie";

const MATRICES: Readonly<Record<Daltonisme, readonly (readonly [number, number, number])[]>> = {
  deuteranopie: [
    [0.367322, 0.860646, -0.227968],
    [0.280085, 0.672501, 0.047413],
    [-0.01182, 0.04294, 0.968881],
  ],
  protanopie: [
    [0.152286, 1.052583, -0.204868],
    [0.114503, 0.786281, 0.099216],
    [-0.003882, -0.048116, 1.051998],
  ],
  tritanopie: [
    [1.255528, -0.076749, -0.178779],
    [-0.078411, 0.930809, 0.147602],
    [0.004733, 0.691367, 0.3039],
  ],
};

/** Couleur telle que la perçoit une personne atteinte de l'anomalie donnée (dichromatie complète). */
export function simuler(c: Rgb, type: Daltonisme): Rgb {
  const l = [versLineaire(c[0]), versLineaire(c[1]), versLineaire(c[2])] as const;
  const m = MATRICES[type];
  const s = (i: 0 | 1 | 2): number => {
    const r = m[i];
    return depuisLineaire((r?.[0] ?? 0) * l[0] + (r?.[1] ?? 0) * l[1] + (r?.[2] ?? 0) * l[2]);
  };
  return [s(0), s(1), s(2)];
}

function versLab(c: Rgb): readonly [number, number, number] {
  const r = versLineaire(c[0]);
  const g = versLineaire(c[1]);
  const b = versLineaire(c[2]);
  const x = (0.4124564 * r + 0.3575761 * g + 0.1804375 * b) / 0.95047;
  const y = 0.2126729 * r + 0.7151522 * g + 0.071175 * b;
  const z = (0.0193339 * r + 0.119192 * g + 0.9503041 * b) / 1.08883;
  const f = (t: number): number => (t > 216 / 24389 ? Math.cbrt(t) : ((24389 / 27) * t + 16) / 116);
  return [116 * f(y) - 16, 500 * (f(x) - f(y)), 200 * (f(y) - f(z))];
}

const rad = (d: number): number => (d * Math.PI) / 180;

/** Écart de couleur CIEDE2000 ; environ 2 = à peine perceptible côte à côte, 10 et plus = nettement distinct. */
export function deltaE2000(a: Rgb, b: Rgb): number {
  const [l1, a1, b1] = versLab(a);
  const [l2, a2, b2] = versLab(b);
  const cb = (Math.hypot(a1, b1) + Math.hypot(a2, b2)) / 2;
  const g = 0.5 * (1 - Math.sqrt(cb ** 7 / (cb ** 7 + 25 ** 7)));
  const a1p = (1 + g) * a1;
  const a2p = (1 + g) * a2;
  const c1 = Math.hypot(a1p, b1);
  const c2 = Math.hypot(a2p, b2);
  const h1 = (Math.atan2(b1, a1p) * 180) / Math.PI + (Math.atan2(b1, a1p) < 0 ? 360 : 0);
  const h2 = (Math.atan2(b2, a2p) * 180) / Math.PI + (Math.atan2(b2, a2p) < 0 ? 360 : 0);
  const dL = l2 - l1;
  const dC = c2 - c1;
  let dh = 0;
  if (c1 * c2 !== 0) {
    dh = h2 - h1;
    if (dh > 180) dh -= 360;
    else if (dh < -180) dh += 360;
  }
  const dH = 2 * Math.sqrt(c1 * c2) * Math.sin(rad(dh / 2));
  const lb = (l1 + l2) / 2;
  const cbp = (c1 + c2) / 2;
  let hb = h1 + h2;
  if (c1 * c2 !== 0) {
    if (Math.abs(h1 - h2) <= 180) hb = (h1 + h2) / 2;
    else hb = h1 + h2 < 360 ? (h1 + h2 + 360) / 2 : (h1 + h2 - 360) / 2;
  }
  const t =
    1 - 0.17 * Math.cos(rad(hb - 30)) + 0.24 * Math.cos(rad(2 * hb)) + 0.32 * Math.cos(rad(3 * hb + 6)) - 0.2 * Math.cos(rad(4 * hb - 63));
  const sl = 1 + (0.015 * (lb - 50) ** 2) / Math.sqrt(20 + (lb - 50) ** 2);
  const sc = 1 + 0.045 * cbp;
  const sh = 1 + 0.015 * cbp * t;
  const rc = 2 * Math.sqrt(cbp ** 7 / (cbp ** 7 + 25 ** 7));
  const rt = -rc * Math.sin(rad(60 * Math.exp(-(((hb - 275) / 25) ** 2))));
  return Math.sqrt((dL / sl) ** 2 + (dC / sc) ** 2 + (dH / sh) ** 2 + rt * (dC / sc) * (dH / sh));
}
