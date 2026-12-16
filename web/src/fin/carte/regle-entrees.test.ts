// Entrées de la carte, liste fermée (ADR 0010, point 2.2) : aucun accès à la révélation ni à l'écart à la France
// tendancielle depuis web/src/fin/carte/ (même règle que web/src/partage/, appliquée aussi par eslint).

import { readdirSync, readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";

const dossier = new URL("./", import.meta.url);
const sources = readdirSync(dossier).filter((f) => /\.tsx?$/.test(f) && !/\.test\.tsx?$/.test(f));

describe("carte de fin : rien du monde caché", () => {
  it("existe", () => {
    expect(sources.length).toBeGreaterThan(2);
  });

  it.each(sources)("%s n'importe ni la révélation ni l'écart réel", (f) => {
    const texte = readFileSync(new URL(f, dossier), "utf8");
    const imports = [...texte.matchAll(/^import[^;]*?from\s+"([^"]+)"/gms)].map((m) => m[0]);
    for (const i of imports) {
      expect(i).not.toMatch(/revelation|Revelation|ParametreDeterminant|ErreurDePrevision|ecartReelStatuQuo|EcartStatuQuo/);
    }
    expect(texte).not.toMatch(/ecartReelStatuQuo|\.revelation\b|theta/);
  });
});
