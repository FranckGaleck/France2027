import { defineConfig, devices } from "@playwright/test";
import type { OptionsMobile } from "./tests/e2e/mobile";

// Port de vite preview configurable (F2027_PORT_E2E) pour lancer deux suites locales en parallèle ;
// le dossier de build suit F2027_DIST (lu par vite.config.ts, build et preview).
const port = process.env["F2027_PORT_E2E"] ?? "4173";

// Projets de bureau : tout sauf les tests propres au téléphone. Projets mobiles (ADR 0010, point 1.7, contrôle 1) :
// tests du téléphone (`*.mobile.spec.ts`), plus le pont du moteur et le banc, inchangés, qui doivent retrouver la
// même référence qu'au bureau. L'émulation garde le moteur de bureau : elle vérifie le profil, la mise en page et
// les gestes, pas le code machine ARM.
const MOBILE = /\.mobile\.spec\.ts$/;
const SUR_MOBILE = [MOBILE, /moteur\.spec\.ts$/, /banc\.spec\.ts$/];

export default defineConfig<OptionsMobile>({
  testDir: "tests/e2e",
  fullyParallel: true,
  forbidOnly: !!process.env["CI"],
  retries: 0,
  reporter: process.env["CI"] ? "github" : "list",
  use: { baseURL: `http://localhost:${port}` },
  projects: [
    { name: "chromium", use: { ...devices["Desktop Chrome"] }, testIgnore: MOBILE },
    { name: "firefox", use: { ...devices["Desktop Firefox"] }, testIgnore: MOBILE },
    { name: "webkit", use: { ...devices["Desktop Safari"] }, testIgnore: MOBILE },
    // Android de bas de gamme simulé : Pixel 7 émulé, processeur ralenti ×4 et réseau 4G lent (CDP, Chromium
    // seulement ; appliqués par les tests de tests/e2e/mobile.ts).
    {
      name: "chromium-mobile",
      use: { ...devices["Pixel 7"], ralentissementCpu: 4, reseauLent: true },
      testMatch: SUR_MOBILE,
      // Processeur ralenti : délais doublés.
      timeout: 60_000,
      expect: { timeout: 15_000 },
    },
    // iPhone 15 émulé dans WebKit (Linux) : profil, mise en page et gestes ; pas de ralentissement (CDP absent).
    { name: "webkit-mobile", use: { ...devices["iPhone 15"] }, testMatch: SUR_MOBILE },
  ],
  webServer: {
    command: `npm run build && npx vite preview --port ${port} --strictPort`,
    url: `http://localhost:${port}`,
    reuseExistingServer: !process.env["CI"],
    timeout: 120_000,
  },
});
