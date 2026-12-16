// Règles eslint de l'ADR 0008 : pas de texte en dur dans le JSX (point 7.5) ; ni localeCompare ni Intl.Collator
// dans src/moteur (point 5.2). ESLint est lancé avec la configuration réelle, sur du code en mémoire.

import { fileURLToPath } from "node:url";
import { ESLint } from "eslint";
import { beforeAll, describe, expect, it } from "vitest";

const racineWeb = fileURLToPath(new URL("..", import.meta.url));

let eslint: ESLint;

beforeAll(() => {
  eslint = new ESLint({
    cwd: racineWeb,
    overrideConfig: { languageOptions: { parserOptions: { projectService: false, project: null } } },
    ruleFilter: ({ ruleId }) => ruleId === "no-restricted-syntax",
  });
});

async function messages(code: string, fichier: string) {
  const [resultat] = await eslint.lintText(code, { filePath: `${racineWeb}/${fichier}` });
  return resultat?.messages ?? [];
}

const jsx = (corps: string): string => `export const A = () => ${corps};`;

describe("texte en dur dans le JSX", () => {
  it.each([
    ["texte entre balises", jsx("<p>Bonjour</p>")],
    ["chaîne en expression", jsx('<p>{"Bonjour"}</p>')],
    ["aria-label", jsx('<button aria-label="Fermer">{t("x")}</button>')],
    ["aria-label en expression", jsx('<button aria-label={"Fermer"}>{t("x")}</button>')],
    ["title", jsx('<div title="Aide">{t("x")}</div>')],
    ["alt", jsx('<img alt="Carte" />')],
  ])("signale %s, en avertissement", async (_, code) => {
    const m = await messages(code, "src/ecran/Ecran.tsx");
    expect(m.length).toBeGreaterThan(0);
    expect(m.every((x) => x.severity === 1)).toBe(true);
  });

  it.each([
    ["clé de traduction", jsx('<p>{t("carte.titre")}</p>')],
    ["attribut dynamique", jsx("<button aria-label={t(cle)}>{t(cle)}</button>")],
    ["classe et identifiant", jsx('<div class="carte" id="c">{t(cle)}</div>')],
    ["espaces entre balises", jsx("<div>\n  <p>{t(cle)}</p>\n</div>")],
  ])("laisse passer %s", async (_, code) => {
    expect(await messages(code, "src/ecran/Ecran.tsx")).toEqual([]);
  });

  it("ignore les tests et src/i18n", async () => {
    expect(await messages(jsx("<p>Bonjour</p>"), "src/i18n/Essai.tsx")).toEqual([]);
    expect(await messages(jsx("<p>Bonjour</p>"), "src/ecran/Ecran.test.tsx")).toEqual([]);
  });
});

describe("ordre de jeu indépendant de la langue dans src/moteur", () => {
  it.each([
    ["localeCompare", "export const x = (a: string, b: string) => a.localeCompare(b);"],
    ["Intl.Collator", 'export const x = new Intl.Collator("fr");'],
  ])("refuse %s en erreur", async (_, code) => {
    const m = await messages(code, "src/moteur/essai.ts");
    expect(m).toHaveLength(1);
    expect(m[0]?.severity).toBe(2);
  });

  it("laisse localeCompare hors de src/moteur (tri d'affichage)", async () => {
    expect(await messages("export const x = (a: string, b: string) => a.localeCompare(b);", "src/ecran/tri.ts")).toEqual([]);
  });
});
