import js from "@eslint/js";
import globals from "globals";
import tseslint from "typescript-eslint";

export default tseslint.config(
  { ignores: ["eslint.config.js", "dist", "dist-*", "node_modules", "playwright-report", "test-results", "src/moteur/pkg"] },
  js.configs.recommended,
  ...tseslint.configs.strictTypeChecked,
  {
    languageOptions: {
      globals: { ...globals.browser, ...globals.node },
      parserOptions: { projectService: true, tsconfigRootDir: import.meta.dirname },
    },
  },
  {
    // Texte en dur dans le JSX (ADR 0008, point 7.5) : toute chaîne affichée passe par une clé de traduction.
    // Avertissement tant que l'interface existante n'est pas migrée (tâche J1-I18N-2), puis erreur.
    files: ["src/**/*.tsx"],
    ignores: ["src/i18n/**", "src/**/*.test.tsx"],
    rules: {
      "no-restricted-syntax": [
        "warn",
        {
          selector: "JSXText[value=/\\S/]",
          message: "Texte en dur dans le JSX : utiliser une clé de traduction, t(\"...\") (ADR 0008, point 7.5).",
        },
        {
          selector: "JSXElement > JSXExpressionContainer > Literal[value=/[A-Za-z\\u00C0-\\u024F]/]",
          message: "Chaîne en dur dans le JSX : utiliser une clé de traduction (ADR 0008, point 7.5).",
        },
        {
          selector: "JSXAttribute[name.name=/^(aria-label|title|alt|placeholder)$/] > Literal",
          message: "Attribut accessible en dur (aria-label, title, alt, placeholder) : utiliser une clé de traduction (ADR 0008, point 7.5).",
        },
        {
          selector: "JSXAttribute[name.name=/^(aria-label|title|alt|placeholder)$/] > JSXExpressionContainer > Literal",
          message: "Attribut accessible en dur (aria-label, title, alt, placeholder) : utiliser une clé de traduction (ADR 0008, point 7.5).",
        },
        {
          selector: "JSXAttribute[name.name=/^(aria-label|title|alt|placeholder)$/] > JSXExpressionContainer > TemplateLiteral",
          message: "Attribut accessible en dur (aria-label, title, alt, placeholder) : utiliser une clé de traduction (ADR 0008, point 7.5).",
        },
      ],
    },
  },
  {
    // Carte de fin (ADR 0010, point 2.2) : entrées en liste fermée, rien du monde caché. Même règle que pour
    // src/partage/** : aucun import de la révélation ni de l'écart à la France tendancielle.
    files: ["src/fin/carte/**/*.ts", "src/fin/carte/**/*.tsx", "src/partage/**/*.ts", "src/partage/**/*.tsx"],
    rules: {
      "no-restricted-imports": [
        "error",
        {
          patterns: [
            { group: ["**/revelation/**", "**/revelation"], message: "La carte de fin ne lit pas la révélation (ADR 0010, point 2.2)." },
            {
              group: ["**/types-attendus", "**/moteur/types"],
              importNames: ["RevelationA7", "ParametreDeterminant", "ErreurDePrevision", "Revelation", "EcartStatuQuo"],
              message: "La carte de fin ne lit rien du monde caché (ADR 0010, point 2.2).",
            },
          ],
        },
      ],
    },
  },
  {
    // Date (ADR 0010, point 4.2) : `Hote.horloge` est le seul accès à la date pour un usage de jeu ; son
    // implémentation web est le seul fichier de src/ qui lit `Date`. Dans src/moteur, la règle de déterminisme
    // ci-dessous (qui interdit aussi Date) remplace celle-ci.
    files: ["src/**/*.ts", "src/**/*.tsx"],
    ignores: ["src/hote/web/horloge.ts", "src/**/*.test.ts", "src/**/*.test.tsx"],
    rules: {
      "no-restricted-globals": [
        "error",
        {
          name: "Date",
          message: "Date hors de Hote.horloge : passer par l'hôte (ADR 0010, point 4.2 ; src/hote/web/horloge.ts).",
        },
      ],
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
        // Ordre de jeu indépendant de la langue (ADR 0008, point 5.2).
        {
          selector: "CallExpression[callee.property.name='localeCompare']",
          message: "Interdit dans src/moteur : localeCompare dépend de la langue (ADR 0008, point 5.2).",
        },
        {
          selector: "MemberExpression[object.name='Intl'][property.name='Collator']",
          message: "Interdit dans src/moteur : Intl.Collator dépend de la langue (ADR 0008, point 5.2).",
        },
      ],
    },
  },
);
