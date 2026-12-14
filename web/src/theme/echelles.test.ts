import { describe, expect, it } from "vitest";
import { contraste, deltaE2000, depuisHex, luminance, simuler, type Daltonisme } from "./couleur";
import { CENTRE_DIVERGENTE, DIVERGENTE, NB_CLASSES, SEQUENTIELLE, bornesDivergente, bornesSequentielle, classeDivergente, classeSequentielle } from "./echelles";
import { COULEUR_PARTIS_FICTIFS, INTERFACE } from "./jetons";
import { MOTIFS_DIVERGENTE, MOTIFS_SEQUENTIELLE } from "./motifs";

function at<T>(t: readonly T[], i: number): T {
  const v = t[i];
  if (v === undefined) throw new Error(`indice hors bornes : ${String(i)}`);
  return v;
}
function rang(r: number | null): number {
  if (r === null) throw new Error("classe absente");
  return r;
}

const SIMULATIONS: readonly Daltonisme[] = ["deuteranopie", "protanopie", "tritanopie"];
const seq = SEQUENTIELLE.map(depuisHex);
const div = DIVERGENTE.map(depuisHex);

describe("échelle séquentielle", () => {
  it("a 7 classes et sa luminance décroît strictement du clair au sombre", () => {
    expect(seq).toHaveLength(NB_CLASSES);
    for (let i = 1; i < seq.length; i++) expect(luminance(at(seq, i))).toBeLessThan(luminance(at(seq, i - 1)));
  });
  it("garde des classes adjacentes distinctes (CIEDE2000 >= 8), y compris en daltonisme", () => {
    for (const type of [null, ...SIMULATIONS]) {
      const cs = type === null ? seq : seq.map((c) => simuler(c, type));
      for (let i = 1; i < cs.length; i++) expect(deltaE2000(at(cs, i - 1), at(cs, i))).toBeGreaterThanOrEqual(8);
    }
  });
  it("classe sur un domaine fixe, sans dépendre des valeurs affichées", () => {
    const d = { min: 0, max: 70 };
    expect(classeSequentielle(0, d)).toBe(0);
    expect(classeSequentielle(9.99, d)).toBe(0);
    expect(classeSequentielle(10, d)).toBe(1);
    expect(classeSequentielle(69.9, d)).toBe(6);
    expect(classeSequentielle(70, d)).toBe(6);
    expect(classeSequentielle(-5, d)).toBe(0);
    expect(classeSequentielle(1e6, d)).toBe(6);
    expect(classeSequentielle(Number.NaN, d)).toBeNull();
    expect(() => classeSequentielle(1, { min: 3, max: 3 })).toThrow(RangeError);
    expect(bornesSequentielle(d)).toEqual([0, 10, 20, 30, 40, 50, 60, 70]);
  });
  it("est monotone : une valeur plus grande ne tombe jamais dans une classe plus claire", () => {
    const d = { min: -3, max: 11 };
    let prec = -1;
    for (let v = -4; v <= 12; v += 0.05) {
      const r = rang(classeSequentielle(v, d));
      expect(r).toBeGreaterThanOrEqual(prec);
      prec = r;
    }
  });
});

describe("échelle divergente", () => {
  it("a 7 classes avec un centre neutre", () => {
    expect(div).toHaveLength(NB_CLASSES);
    const [r, g, b] = at(div, CENTRE_DIVERGENTE);
    expect(Math.max(r, g, b) - Math.min(r, g, b)).toBeLessThanOrEqual(2);
  });
  it("est symétrique en luminance autour du centre : les deux bras partent du même clair et finissent au même sombre", () => {
    const lum = div.map(luminance);
    for (let k = 1; k <= 3; k++) {
      const moins = at(lum, CENTRE_DIVERGENTE - k);
      const plus = at(lum, CENTRE_DIVERGENTE + k);
      expect(Math.abs(moins - plus) / Math.max(moins, plus)).toBeLessThan(0.25);
    }
    for (let k = 1; k <= 3; k++) {
      expect(at(lum, CENTRE_DIVERGENTE - k)).toBeLessThan(at(lum, CENTRE_DIVERGENTE - k + 1));
      expect(at(lum, CENTRE_DIVERGENTE + k)).toBeLessThan(at(lum, CENTRE_DIVERGENTE + k - 1));
    }
  });
  it("est symétrique en classes : classe(-v) = 6 - classe(v), et zéro tombe au centre", () => {
    expect(classeDivergente(0, 5)).toBe(CENTRE_DIVERGENTE);
    for (let v = 0; v <= 8; v += 0.01) expect(classeDivergente(-v, 5)).toBe(NB_CLASSES - 1 - rang(classeDivergente(v, 5)));
    expect(classeDivergente(1e9, 5)).toBe(6);
    expect(classeDivergente(-1e9, 5)).toBe(0);
    expect(classeDivergente(Number.NaN, 5)).toBeNull();
    expect(() => classeDivergente(1, 0)).toThrow(RangeError);
  });
  it("a des bornes symétriques", () => {
    const b = bornesDivergente(7);
    expect(b).toEqual([-7, -5, -3, -1, 1, 3, 5, 7]);
    for (let i = 0; i < b.length; i++) expect(b[i]).toBe(-at(b, b.length - 1 - i));
  });
  it("garde des classes adjacentes distinctes (CIEDE2000 >= 15), y compris en daltonisme", () => {
    for (const type of [null, ...SIMULATIONS]) {
      const cs = type === null ? div : div.map((c) => simuler(c, type));
      for (let i = 1; i < cs.length; i++) expect(deltaE2000(at(cs, i - 1), at(cs, i))).toBeGreaterThanOrEqual(15);
    }
  });
  it("a des motifs symétriques (même densité, sens de hachure opposé)", () => {
    for (let k = 1; k <= 3; k++) {
      const m = at(MOTIFS_DIVERGENTE, CENTRE_DIVERGENTE - k);
      const p = at(MOTIFS_DIVERGENTE, CENTRE_DIVERGENTE + k);
      expect([m.pas, m.epaisseur]).toEqual([p.pas, p.epaisseur]);
      expect(m.forme).toBe("diagonale-descendante");
      expect(p.forme).toBe("diagonale-montante");
    }
  });
});

describe("motifs et interface", () => {
  it("les 7 motifs séquentiels sont tous distincts", () => {
    expect(new Set(MOTIFS_SEQUENTIELLE.map((m) => JSON.stringify(m))).size).toBe(NB_CLASSES);
  });
  it("le texte atteint WCAG AA (4,5) sur le fond et la surface", () => {
    for (const fond of [INTERFACE.fond, INTERFACE.surface]) {
      for (const t of [INTERFACE.texte, INTERFACE.texteSecondaire, INTERFACE.accent, COULEUR_PARTIS_FICTIFS, INTERFACE.attention]) {
        expect(contraste(depuisHex(t), depuisHex(fond))).toBeGreaterThanOrEqual(4.5);
      }
      expect(contraste(depuisHex(INTERFACE.bordure), depuisHex(fond))).toBeGreaterThanOrEqual(3);
    }
    expect(contraste(depuisHex(INTERFACE.accentSurTexte), depuisHex(INTERFACE.accent))).toBeGreaterThanOrEqual(4.5);
    expect(contraste(depuisHex(INTERFACE.texte), depuisHex(INTERFACE.attentionFond))).toBeGreaterThanOrEqual(4.5);
    expect(contraste(depuisHex(INTERFACE.attention), depuisHex(INTERFACE.attentionFond))).toBeGreaterThanOrEqual(4.5);
  });
  it("la teinte des partis fictifs n'est utilisée par aucune échelle", () => {
    for (const c of [...SEQUENTIELLE, ...DIVERGENTE]) expect(c).not.toBe(COULEUR_PARTIS_FICTIFS);
  });
});
