import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { classerCases, classeVoisins, englobantTerre } from "./cases";
import { parserCarte, parserTerritoires } from "./donnees";
import { makeGrid } from "./hex";

const lire = (nom: string): unknown => JSON.parse(readFileSync(new URL(`../../../data/jeu/${nom}`, import.meta.url), "utf8")) as unknown;
const territoires = parserTerritoires(lire("territoires.json"));
const carte = parserCarte(lire("carte.json"), territoires);

describe("carte.json et territoires.json (données du dépôt)", () => {
  it("14 territoires, 15 744 cases, 5 encarts, 18 contours", () => {
    expect(territoires).toHaveLength(14);
    expect(carte.casesPays).toHaveLength(15744);
    expect(carte.encarts).toHaveLength(5);
    expect(carte.contours).toHaveLength(18);
  });

  it("chaque territoire a des cases ; les pays voisins aussi ; les cases sont classées une fois", () => {
    const classes = classerCases(carte);
    expect(classes).toHaveLength(15);
    for (const c of classes) expect(c.bandes.flat().length).toBeGreaterThan(0);
    const total = classes.reduce((n, c) => n + c.bandes.flat().length, 0);
    const terre = Array.from(carte.casesPays).filter((p) => p >= 0).length;
    expect(total).toBe(terre);
    expect(classeVoisins(carte)).toBe(14);
  });

  it("le rectangle englobant couvre la terre, dans le monde", () => {
    const g = makeGrid({ radius: carte.grille.rayon, cols: carte.grille.colonnes, rows: carte.grille.lignes });
    const e = englobantTerre(carte, g);
    expect(e.x1 - e.x0).toBeGreaterThan(1000);
    expect(e.y1 - e.y0).toBeGreaterThan(1000);
  });

  it("refuse des territoires dans un autre ordre", () => {
    expect(() => parserCarte(lire("carte.json"), [...territoires].reverse())).toThrow();
  });
});
