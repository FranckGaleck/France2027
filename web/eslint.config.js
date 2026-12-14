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
  },
  {
    // Déterminisme (ADR 0003, D6) : dans le pont du moteur, aucun calcul flottant du navigateur, aucune heure,
    // aucun aléa. Ailleurs dans web/, Math sert à la mise en forme et au dessin (hexagones de la carte), jamais à
    // calculer une grandeur économique. Le dossier généré src/moteur/pkg est ignoré (voir plus haut).
    files: ["src/moteur/**/*.ts", "src/moteur/**/*.tsx"],
    rules: {
      "no-restricted-globals": [
        "error",
        ...["Math", "Date", "performance", "crypto"].map((name) => ({
          name,
          message: `Interdit dans src/moteur : ${name} (déterminisme, ADR 0003 D6 ; tout calcul passe par le moteur).`,
        })),
      ],
      "no-restricted-properties": [
        "error",
        // Formes explicites demandées par D6, et accès par l'objet global qui échapperaient à no-restricted-globals.
        { object: "Math", property: "random", message: "Interdit : aucun aléa hors des flux du moteur (D6)." },
        { object: "Date", property: "now", message: "Interdit : aucune dépendance à l'heure (D6)." },
        { object: "performance", property: "now", message: "Interdit : aucune dépendance à l'heure (D6)." },
        ...["globalThis", "self", "window"].flatMap((object) =>
          ["Math", "Date", "performance", "crypto"].map((property) => ({
            object,
            property,
            message: `Interdit dans src/moteur : ${object}.${property} (déterminisme, ADR 0003 D6).`,
          })),
        ),
      ],
      "no-restricted-syntax": [
        "error",
        {
          selector: "BinaryExpression[operator='**']",
          message: "Interdit dans src/moteur : l'opérateur ** (puissance du navigateur, D6).",
        },
        {
          selector: "AssignmentExpression[operator='**=']",
          message: "Interdit dans src/moteur : l'opérateur **= (puissance du navigateur, D6).",
        },
      ],
    },
  },
);
