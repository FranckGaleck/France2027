// Lecteur des libellés de paramètres : mêmes identifiants que les clés `parametres.*` de cles.gen.ts (outil Python
// de référence), repli des longues lignes en une espace.

import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { libelleParametre, lireLibelles } from "./parametres";

describe("libellés des paramètres", () => {
  it("a exactement les identifiants des clés parametres.* de cles.gen.ts", () => {
    const genere = readFileSync(new URL("./cles.gen.ts", import.meta.url), "utf8");
    const ids = [...genere.matchAll(/readonly "parametres\.([^"]+)":/g)].map((m) => m[1] ?? "");
    const lus = lireLibelles(readFileSync(new URL("../../../content/i18n/fr/parametres.yaml", import.meta.url), "utf8"));
    expect([...lus.keys()].sort()).toEqual(ids.sort());
    expect([...lus.values()].every((v) => v.length > 0 && !v.includes("\n") && !v.startsWith("'"))).toBe(true);
  });

  it("replie les scalaires sur plusieurs lignes et les chaînes entre apostrophes", () => {
    const lus = lireLibelles("parametres:\n  a:\n    b: Début du\n      libellé\n    c: 'Avec : deux\n      lignes l''une'\n");
    expect(lus.get("a.b")).toBe("Début du libellé");
    expect(lus.get("a.c")).toBe("Avec : deux lignes l'une");
  });

  it("donne le libellé du barème de l'impôt sur le revenu", () => {
    expect(libelleParametre("fiscal.ir.bareme.tranche_3.taux")).toBe("Barème de l'IR, taux marginal de la tranche 3");
    expect(libelleParametre("inconnu.x")).toBe("inconnu.x");
  });
});
