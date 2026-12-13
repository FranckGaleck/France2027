import { describe, expect, it } from "vitest";
import { lireMillesime } from "./donnees";
import { ErreurMoteur } from "./erreurs";

const octets = (texte: string): Uint8Array => new TextEncoder().encode(texte);

function codeDe(f: () => unknown): string {
  try {
    f();
  } catch (e) {
    if (e instanceof ErreurMoteur) return e.code;
    throw e;
  }
  return "AUCUNE";
}

describe("lireMillesime", () => {
  it("lit le champ millesime de l'en-tête de menages.json", () => {
    expect(lireMillesime(octets('{"format":"france2027.menages","version_format":1,"millesime":2024}'))).toBe(2024);
  });

  it.each([
    ["absent", '{"format":"france2027.menages"}'],
    ["texte", '{"millesime":"2024"}'],
    ["non entier", '{"millesime":2024.5}'],
    ["nul", '{"millesime":null}'],
    ["racine non objet", "[2024]"],
    ["JSON illisible", "{millesime"],
  ])("refuse un millésime %s (DONNEES_INVALIDES)", (_cas, texte) => {
    expect(codeDe(() => lireMillesime(octets(texte)))).toBe("DONNEES_INVALIDES");
  });
});
