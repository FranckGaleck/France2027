import { describe, expect, it } from "vitest";
import { FAMILLES } from "./partis";

describe("familles du lancement", () => {
  it("les sept familles de content/partis.yaml, avec nom et sigle fictifs, en ordre alphabétique de famille", () => {
    expect(FAMILLES).toHaveLength(7);
    expect(FAMILLES.every((f) => f.nom.length > 0 && f.sigle.length > 0 && f.famille.length > 0)).toBe(true);
    const familles = FAMILLES.map((f) => f.famille);
    expect(familles).toEqual([...familles].sort((a, b) => a.localeCompare(b, "fr")));
    expect(new Set(FAMILLES.map((f) => f.id)).size).toBe(7);
  });
});
