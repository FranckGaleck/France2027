// La règle eslint de déterminisme (ADR 0003, D6) s'applique à src/moteur et pas ailleurs (src/carte dessine des
// hexagones avec Math.cos et Math.sin). ESLint est lancé avec la configuration réelle du dépôt, sur du code en mémoire.

import { fileURLToPath } from "node:url";
import { ESLint } from "eslint";
import { beforeAll, describe, expect, it } from "vitest";

const racineWeb = fileURLToPath(new URL("../..", import.meta.url));

const REGLES_DETERMINISME = ["no-restricted-globals", "no-restricted-properties", "no-restricted-syntax"];

let eslint: ESLint;

beforeAll(() => {
  // Seules les règles de déterminisme sont évaluées ; sans elles, l'analyse typée exigerait un fichier sur disque.
  eslint = new ESLint({
    cwd: racineWeb,
    overrideConfig: { languageOptions: { parserOptions: { projectService: false, project: null } } },
    ruleFilter: ({ ruleId }) => REGLES_DETERMINISME.includes(ruleId),
  });
});

async function reglesDeclenchees(code: string, fichier: string): Promise<string[]> {
  const [resultat] = await eslint.lintText(code, { filePath: `${racineWeb}/${fichier}` });
  return (resultat?.messages ?? []).map((m) => m.ruleId ?? `erreur d'analyse : ${m.message}`);
}


describe("règle eslint de déterminisme", () => {
  it("analyse bien un fichier sans infraction dans src/moteur", async () => {
    expect(await reglesDeclenchees("export const x = 1 + 2;", "src/moteur/essai_regle.ts")).toEqual([]);
  });

  it.each([
    ["Math.exp", "export const x = Math.exp(1);"],
    ["Math.random", "export const x = Math.random();"],
    ["Date.now", "export const x = Date.now();"],
    ["performance.now", "export const x = performance.now();"],
    ["globalThis.Math", "export const x = globalThis.Math.log(2);"],
    ["opérateur **", "export const x = (n: number): number => n ** 2;"],
    ["new Date", "export const x = new Date();"],
  ])("attrape %s dans src/moteur", async (_nom, code) => {
    const regles = await reglesDeclenchees(code, "src/moteur/essai_regle.ts");
    expect(regles.length).toBeGreaterThan(0);
    expect(regles.every((r) => REGLES_DETERMINISME.includes(r))).toBe(true);
  });

  it("laisse Math.exp, Math.cos et Math.sin hors de src/moteur (carte)", async () => {
    const code = "export const x = Math.exp(1) + Math.cos(1) + Math.sin(1);";
    expect(await reglesDeclenchees(code, "src/carte/essai_regle.ts")).toEqual([]);
  });
}, 60_000);
