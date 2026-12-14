import { describe, expect, it } from "vitest";
import { construireEchelle, luminance, parseHex, RAMPE_BLEUE, rampColor } from "./couleurs";

describe("échelle de couleurs", () => {
  it("la rampe est monotone en luminance (lisible en niveaux de gris et pour les daltoniens)", () => {
    const l = RAMPE_BLEUE.map(luminance);
    for (let i = 1; i < l.length; i++) expect(l[i]).toBeLessThan(l[i - 1] ?? 1);
  });

  it("le contraste entre les deux extrémités dépasse 4,5 : 1", () => {
    const clair = luminance(RAMPE_BLEUE[0] ?? [0, 0, 0]);
    const sombre = luminance(RAMPE_BLEUE[RAMPE_BLEUE.length - 1] ?? [0, 0, 0]);
    expect((clair + 0.05) / (sombre + 0.05)).toBeGreaterThan(4.5);
  });

  it("une seule teinte : la composante bleue domine à chaque arrêt", () => {
    for (const [r, , b] of RAMPE_BLEUE) expect(b).toBeGreaterThan(r);
  });

  it("interpole entre les extrémités et borne t", () => {
    expect(rampColor(RAMPE_BLEUE, -1)).toEqual(RAMPE_BLEUE[0]);
    expect(rampColor(RAMPE_BLEUE, 2)).toEqual(RAMPE_BLEUE[RAMPE_BLEUE.length - 1]);
    expect(rampColor([parseHex("#000000"), parseHex("#ffffff")], 0.5)).toEqual([127.5, 127.5, 127.5]);
  });

  it("construireEchelle : domaine, positions et couleur croissante en sombre", () => {
    const e = construireEchelle([30000, 20000, 25000]);
    expect(e).not.toBeNull();
    if (!e) return;
    expect([e.min, e.max]).toEqual([20000, 30000]);
    expect(e.position(25000)).toBe(0.5);
    expect(e.position(99999)).toBe(1);
    expect(luminance(e.couleur(30000))).toBeLessThan(luminance(e.couleur(20000)));
  });

  it("domaine réduit à un point : milieu de rampe ; aucune valeur : pas d'échelle", () => {
    expect(construireEchelle([100, 100])?.position(100)).toBe(0.5);
    expect(construireEchelle([])).toBeNull();
    expect(construireEchelle([Number.NaN])).toBeNull();
  });
});
