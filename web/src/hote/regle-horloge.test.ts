// Règle eslint de l'horloge (ADR 0010, point 4.2) : `Date` n'est lu que par l'implémentation web de
// `Hote.horloge` ; dans src/moteur, la règle de déterminisme (D6) l'interdit aussi, avec performance.now.
// ESLint est lancé avec la configuration réelle, sur du code en mémoire.

import { fileURLToPath } from "node:url";
import { ESLint } from "eslint";
import { beforeAll, describe, expect, it } from "vitest";

const racineWeb = fileURLToPath(new URL("../..", import.meta.url));

let eslint: ESLint;

beforeAll(() => {
  eslint = new ESLint({
    cwd: racineWeb,
    overrideConfig: { languageOptions: { parserOptions: { projectService: false, project: null } } },
    ruleFilter: ({ ruleId }) => ["no-restricted-globals", "no-restricted-properties"].includes(ruleId),
  });
});

async function erreurs(code: string, fichier: string): Promise<number> {
  const [r] = await eslint.lintText(code, { filePath: `${racineWeb}/${fichier}` });
  return (r?.messages ?? []).filter((m) => m.severity === 2).length;
}

describe("Date seulement dans Hote.horloge", () => {
  it.each([
    ["src/accueil/essai.ts", "export const x = Date.now();"],
    ["src/partage/essai.ts", "export const x = new Date();"],
    ["src/hote/essai.ts", "export const x = Date.now();"],
    ["src/moteur/essai.ts", "export const x = Date.now();"],
    ["src/moteur/essai.ts", "export const x = performance.now();"],
  ])("refuse dans %s : %s", async (fichier, code) => {
    expect(await erreurs(code, fichier)).toBeGreaterThan(0);
  });

  it("permet Date dans src/hote/web/horloge.ts et dans les tests", async () => {
    expect(await erreurs("export const x = Date.now();", "src/hote/web/horloge.ts")).toBe(0);
    expect(await erreurs("export const x = Date.now();", "src/accueil/essai.test.ts")).toBe(0);
  });
}, 60_000);
