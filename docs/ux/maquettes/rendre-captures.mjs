// Rendu des captures PNG des maquettes du J1 (tâche J1-A5). Outil de documentation, hors build et hors tests.
// Usage, depuis la racine du dépôt :  node docs/ux/maquettes/rendre-captures.mjs [prefixe]
// Utilise le Playwright déjà installé dans web/node_modules (firefox par défaut, F2027_NAVIGATEUR pour un autre), sans réseau : les maquettes ne chargent
// que maquettes.css.
import { createRequire } from "node:module";
import { readdirSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const ici = dirname(fileURLToPath(import.meta.url));
const require = createRequire(join(ici, "../../../web/package.json"));
const pw = require("@playwright/test");
const moteur = pw[process.env["F2027_NAVIGATEUR"] ?? "firefox"];

const filtre = process.argv[2] ?? "";
const pages = readdirSync(ici).filter((f) => /^\d\d-.*\.html$/.test(f) && f.startsWith(filtre)).sort();
const sortie = join(ici, "captures");
mkdirSync(sortie, { recursive: true });

const navigateur = await moteur.launch();
const page = await navigateur.newPage({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
// Toute requête hors fichiers locaux est refusée (aucun appel réseau).
await page.route(/^(?!file:)/, (route) => route.abort());
for (const f of pages) {
  await page.goto(pathToFileURL(join(ici, f)).href);
  await page.screenshot({ path: join(sortie, f.replace(/\.html$/, ".png")), fullPage: true });
  console.log("capture :", f);
}
await navigateur.close();
