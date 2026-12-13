import preact from "@preact/preset-vite";
import { defineConfig } from "vitest/config";

export default defineConfig({
  plugins: [preact()],
  // Données construites du jeu (versionnées) servies telles quelles.
  publicDir: "../data/jeu",
  build: { target: "es2022", outDir: "dist" },
  test: { include: ["src/**/*.test.ts", "src/**/*.test.tsx"], environment: "node" },
});
