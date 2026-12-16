// Outils des tests du téléphone : ralentissement du processeur et du réseau par CDP (Chromium seulement), appliqué
// à chaque page par une option de projet (playwright.config.ts, projet `chromium-mobile`).
//
// Profil réseau « 4G lente » de Lighthouse (aller-retour 150 ms, 1,6 Mbit/s descendant, 750 kbit/s montant) et
// processeur ×4 : le bas de gamme Android simulé de l'ADR 0006 (point 35). Réglages de mesure, pas des valeurs de jeu.

import { test as base } from "@playwright/test";
import type { Page } from "@playwright/test";

export interface OptionsMobile {
  /** Facteur de ralentissement du processeur (1 : aucun). */
  readonly ralentissementCpu: number;
  /** Réseau « 4G lente ». */
  readonly reseauLent: boolean;
}

export const RESEAU_4G_LENT = {
  offline: false,
  latency: 150,
  downloadThroughput: (1_600 * 1_024) / 8,
  uploadThroughput: (750 * 1_024) / 8,
} as const;

/** Applique les ralentissements à une page (sans effet hors de Chromium). */
export async function ralentir(page: Page, cpu: number, reseauLent: boolean): Promise<boolean> {
  if (page.context().browser()?.browserType().name() !== "chromium") return false;
  if (cpu <= 1 && !reseauLent) return false;
  const cdp = await page.context().newCDPSession(page);
  if (cpu > 1) await cdp.send("Emulation.setCPUThrottlingRate", { rate: cpu });
  if (reseauLent) {
    await cdp.send("Network.enable");
    await cdp.send("Network.emulateNetworkConditions", RESEAU_4G_LENT);
  }
  return true;
}

export const test = base.extend<OptionsMobile & { ralenti: boolean }>({
  ralentissementCpu: [1, { option: true }],
  reseauLent: [false, { option: true }],
  ralenti: [
    async ({ page, ralentissementCpu, reseauLent }, use) => {
      await use(await ralentir(page, ralentissementCpu, reseauLent));
    },
    { auto: true },
  ],
});

export { expect } from "@playwright/test";
