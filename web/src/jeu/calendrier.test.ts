// Mois de dépôt lus dans les paramètres du calendrier ; paire de juillet lue dans son fichier, dans l'ordre de repli.

import { describe, expect, it } from "vitest";
import { lireCalendrier, MOIS_DEPOT, MOIS_SESSION_EXTRAORDINAIRE } from "./calendrier";
import { PAIRE_JUILLET } from "./paire";

describe("calendrier de la démo", () => {
  it("lit la valeur centrale de chaque paramètre", () => {
    const c = lireCalendrier("- id: a.b\n  unite: entier\n  centrale: 7\n  basse: 7\n- id: c\n  centrale: 10\n");
    expect([...c]).toEqual([
      ["a.b", 7],
      ["c", 10],
    ]);
  });

  it("session extraordinaire et dépôt du budget viennent de params/jeu/calendrier.yaml", () => {
    expect(MOIS_SESSION_EXTRAORDINAIRE).toBe(7);
    expect(MOIS_DEPOT).toEqual({ juillet: 7, budget: 10 });
  });
});

describe("paire de juillet", () => {
  it("deux cartes à deux sens, dans l'ordre croissant de cle_ordre, qui est l'ordre du fichier", () => {
    expect(PAIRE_JUILLET.repli).toBe("croissant");
    expect(PAIRE_JUILLET.cartes.map((c) => c.id)).toEqual(["juillet_2027_allegements", "juillet_2027_investissement"]);
    const cles = PAIRE_JUILLET.cartes.map((c) => c.cleOrdre);
    expect(cles).toEqual([...cles].sort());
    expect(PAIRE_JUILLET.sens).toEqual(["baisse", "hausse"]);
    expect(PAIRE_JUILLET.sens).toEqual([...PAIRE_JUILLET.sens].sort());
    for (const c of PAIRE_JUILLET.cartes) expect(c.levier.length).toBeGreaterThan(0);
  });
});
