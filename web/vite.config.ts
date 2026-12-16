import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import preact from "@preact/preset-vite";
import { defineConfig } from "vitest/config";

// Fiche de mécanisme servie avec le build, sous un chemin relatif (fiches/FIS-001.html) : page simple qui
// affiche le texte Markdown de docs/mecanismes/FIS-001.md, sans dépendance réseau ni identité externe.
const FICHE_ID = "FIS-001";
const FICHE_CHEMIN = `fiches/${FICHE_ID}.html`;
function pageFiche(): string {
  const md = readFileSync(fileURLToPath(new URL(`../docs/mecanismes/${FICHE_ID}.md`, import.meta.url)), "utf8");
  const echappe = md.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  return `<!doctype html>\n<html lang="fr"><head><meta charset="UTF-8" /><meta name="viewport" content="width=device-width, initial-scale=1.0" />\n<title>Fiche ${FICHE_ID}</title>\n<style>body{font-family:system-ui,sans-serif;max-width:60rem;margin:1rem auto;padding:0 1rem}pre{white-space:pre-wrap;line-height:1.4}</style></head>\n<body><main><h1>Fiche de mécanisme ${FICHE_ID}</h1><pre>${echappe}</pre></main></body></html>\n`;
}
const fichePlugin = {
  name: "france2027-fiche",
  configureServer(serveur: { middlewares: { use: (f: (req: { url?: string }, res: { setHeader: (n: string, v: string) => void; end: (b: string) => void }, next: () => void) => void) => void } }) {
    serveur.middlewares.use((req, res, next) => {
      if (req.url?.split("?")[0]?.endsWith(`/${FICHE_CHEMIN}`)) {
        res.setHeader("Content-Type", "text/html; charset=utf-8");
        res.end(pageFiche());
      } else next();
    });
  },
  generateBundle(this: { emitFile: (f: { type: "asset"; fileName: string; source: string }) => void }) {
    this.emitFile({ type: "asset", fileName: FICHE_CHEMIN, source: pageFiche() });
  },
};

const page = (nom: string): string => fileURLToPath(new URL(nom, import.meta.url));

export default defineConfig({
  plugins: [preact(), fichePlugin],
  // Données construites du jeu (versionnées) servies telles quelles.
  publicDir: "../data/jeu",
  build: {
    target: "es2022",
    // Dossier de build configurable (F2027_DIST) : deux suites e2e locales ne partagent pas le même dist.
    outDir: process.env["F2027_DIST"] ?? "dist",
    // Deux pages : le jeu et le banc de déterminisme (pont du moteur, T13 ; banc complet de qa, T16).
    // Troisième page : vitrine des composants de dev-ux sur fixtures (J1-DX1), pour les tests e2e et les captures.
    rolldownOptions: { input: { index: page("index.html"), banc: page("banc.html"), vitrine: page("vitrine-fin.html") } },
  },
  // Le Worker du moteur est un module ES (import du code généré par wasm-bindgen).
  worker: { format: "es" },
  test: { include: ["src/**/*.test.ts", "src/**/*.test.tsx"], environment: "node" },
});
