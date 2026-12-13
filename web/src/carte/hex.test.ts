import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { makeGrid } from "./hex";

interface Fixture {
  grid: { radius: number; cols: number; rows: number };
  cell_at: { kind: string; x: number; y: number; cell: number }[];
  center: { cell: number; x: number; y: number }[];
  neighbours: { cell: number; neighbours: number[] }[];
}

const fixture = JSON.parse(
  readFileSync(new URL("../../../third_party/europe-civilization/tests/fixtures/hex_cases.json", import.meta.url), "utf8"),
) as Fixture;
const grille = makeGrid({ radius: fixture.grid.radius, cols: fixture.grid.cols, rows: fixture.grid.rows });

describe("grille hexagonale (cas de référence d'Europe-Civilization)", () => {
  it("cellAt retrouve la case de chaque point de référence", () => {
    expect(fixture.cell_at.length).toBeGreaterThan(10);
    for (const c of fixture.cell_at) expect(grille.cellAt(c.x, c.y), `${c.kind} (${String(c.x)}, ${String(c.y)})`).toBe(c.cell);
  });

  it("les centres correspondent", () => {
    for (const c of fixture.center) {
      expect(grille.cx(c.cell)).toBeCloseTo(c.x, 9);
      expect(grille.cy(c.cell)).toBeCloseTo(c.y, 9);
    }
  });

  it("les voisins (hors grille exclus) correspondent", () => {
    for (const c of fixture.neighbours) {
      const voisins = [0, 1, 2, 3, 4, 5].map((d) => grille.neighbour(c.cell, d)).filter((n) => n >= 0);
      expect([...voisins].sort((a, b) => a - b), `case ${String(c.cell)}`).toEqual([...c.neighbours].sort((a, b) => a - b));
    }
  });

  it("les sommets sont à distance R du centre, à ±30° du plan", () => {
    for (const [dx, dy] of grille.corners) expect(Math.hypot(dx, dy)).toBeCloseTo(grille.R, 9);
    expect(grille.corners[0]?.[0]).toBeCloseTo((Math.sqrt(3) / 2) * grille.R, 9);
    expect(grille.corners[0]?.[1]).toBeCloseTo(-grille.R / 2, 9);
  });

  it("range couvre les cases d'un rectangle", () => {
    const r = grille.range(0, 0, 100, 100);
    expect(r.r0).toBe(0);
    expect(r.c0).toBe(0);
    expect(r.r1).toBeGreaterThanOrEqual(3);
    expect(r.c1).toBeGreaterThanOrEqual(2);
  });
});
