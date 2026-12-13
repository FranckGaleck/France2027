import js from "@eslint/js";
import globals from "globals";
import tseslint from "typescript-eslint";

export default tseslint.config(
  { ignores: ["eslint.config.js", "dist", "node_modules", "playwright-report", "test-results", "src/moteur/pkg"] },
  js.configs.recommended,
  ...tseslint.configs.strictTypeChecked,
  {
    languageOptions: {
      globals: { ...globals.browser, ...globals.node },
      parserOptions: { projectService: true, tsconfigRootDir: import.meta.dirname },
    },
    rules: {
      // Déterminisme : le moteur ne doit pas dépendre des fonctions mathématiques du navigateur.
      "no-restricted-properties": [
        "error",
        ...["exp", "log", "pow", "sin", "cos", "tan", "atan2", "random"].map((property) => ({
          object: "Math",
          property,
          message: "Interdit : passer par le moteur (déterminisme, voir AGENTS.md).",
        })),
      ],
    },
  },
);
