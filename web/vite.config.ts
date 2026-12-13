import { fileURLToPath } from "node:url";
import preact from "@preact/preset-vite";
import { defineConfig } from "vitest/config";

const page = (nom: string): string => fileURLToPath(new URL(nom, import.meta.url));

export default defineConfig({
  plugins: [preact()],
  // Données construites du jeu (versionnées) servies telles quelles.
  publicDir: "../data/jeu",
  build: {
    target: "es2022",
    outDir: "dist",
    // Deux pages : le jeu et le banc de déterminisme (pont du moteur, T13 ; banc complet de qa, T16).
    rolldownOptions: { input: { index: page("index.html"), banc: page("banc.html") } },
  },
  // Le Worker du moteur est un module ES (import du code généré par wasm-bindgen).
  worker: { format: "es" },
  test: { include: ["src/**/*.test.ts", "src/**/*.test.tsx"], environment: "node" },
});
