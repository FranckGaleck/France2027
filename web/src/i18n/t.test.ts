// Socle provisoire de t() (J1-DIF-1) : le catalogue lu par l'analyseur TypeScript a exactement les clés d'interface
// de cles.gen.ts (produit par l'outil Python de référence), et l'analyseur refuse ce qu'il ne sait pas lire.

import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { lireCatalogue } from "./catalogue";
import { formater, t } from "./t";

const racine = (chemin: string): URL => new URL(`../../../${chemin}`, import.meta.url);

describe("catalogue d'interface fr", () => {
  it("a exactement les clés d'interface de cles.gen.ts", () => {
    const genere = readFileSync(new URL("./cles.gen.ts", import.meta.url), "utf8");
    const cles = [...genere.matchAll(/readonly "([^"]+)":/g)]
      .map((m) => m[1] ?? "")
      .filter((c) => !c.startsWith("parametres."));
    const catalogue = lireCatalogue(readFileSync(racine("content/i18n/fr/interface.yaml"), "utf8"));
    expect([...catalogue.keys()].sort()).toEqual(cles.sort());
    expect([...catalogue.values()].every((v) => typeof v === "string" && v.length > 0)).toBe(true);
  });

  it("lit aussi le catalogue en (null : à traduire)", () => {
    const en = lireCatalogue(readFileSync(racine("content/i18n/en/interface.yaml"), "utf8"));
    expect(en.get("langue.nom")).toBe("English");
    expect(en.get("accueil_mobile.envoyer")).toBeNull();
  });

  it.each([
    ["liste", "a:\n  - x\n"],
    ["bloc littéral", "a: |\n  x\n"],
    ["chaîne mal fermée", 'a: "x\n'],
    ["indentation de trois espaces", "a:\n   b: \"x\"\n"],
    ["dictionnaire vide", "a:\nb: \"x\"\n"],
    ["dictionnaire vide en fin de fichier", "a:\n"],
    ["clé en double", 'a: "x"\na: "y"\n'],
    ["chaîne entre apostrophes", "a: 'x'\n"],
  ])("refuse : %s", (_nom, texte) => {
    expect(() => lireCatalogue(texte)).toThrow();
  });

  it("lit les dictionnaires imbriqués, les guillemets échappés et les commentaires", () => {
    const c = lireCatalogue('# commentaire\na:\n  b: "x \\"y\\""\n  c:\n    d: mot\ne: "z"\n');
    expect(Object.fromEntries(c)).toEqual({ "a.b": 'x "y"', "a.c.d": "mot", e: "z" });
  });
});

describe("t()", () => {
  it("rend le texte d'une clé", () => {
    expect(t("accueil_mobile.essayer")).toBe("Essayer quand même");
    expect(t("langue.nom")).toBe("Français");
  });

  it("formate les emplacements simples et refuse le reste", () => {
    expect(formater("{n} cartes", { n: 2 })).toBe("2 cartes");
    expect(() => formater("{n, plural, one {#} other {#}}", { n: 2 })).toThrow();
    expect(() => formater("<em>x</em>")).toThrow();
    expect(() => formater("{n}")).toThrow();
  });
});
