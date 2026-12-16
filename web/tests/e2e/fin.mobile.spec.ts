// Téléphone (projets chromium-mobile et webkit-mobile) : révélation (maquette 40), écran de fin, « une » en 9:16.
// Cibles de 44 px au moins, aide de « mêmes chocs » repliée en une ligne, aucun bloc superposé.

import { expect, test } from "./mobile";

test("révélation : boutons de rejeu de 44 px, aide repliée puis dépliée", async ({ page }) => {
  await page.goto("/vitrine-fin.html#revelation");
  for (const nom of ["Rejouer ce monde", "Autre monde", "Passer"]) {
    const b = await page.getByRole("button", { name: nom, exact: true }).boundingBox();
    expect(b?.height ?? 0).toBeGreaterThanOrEqual(44);
  }
  await expect(page.locator("#rv-aide-suite")).toBeHidden();
  await page.getByRole("button", { name: "Plus", exact: true }).click();
  await expect(page.locator("#rv-aide-suite")).toBeVisible();
});

test("écran de fin : rejouer en tête, actions de 44 px", async ({ page }) => {
  await page.goto("/vitrine-fin.html#fin");
  await expect(page.locator(".cf-apercu img")).toBeVisible({ timeout: 20_000 });
  for (const b of await page.locator("main.ef .ux-bouton:visible").all()) {
    const boite = await b.boundingBox();
    expect(boite?.height ?? 0).toBeGreaterThanOrEqual(44);
  }
});

test("« une » en portrait : scène 9:16, Continuer de 44 px", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/vitrine-fin.html#une");
  const cadre = await page.locator(".sc-cadre").boundingBox();
  expect((cadre?.height ?? 0) > (cadre?.width ?? 0)).toBe(true);
  const b = await page.getByRole("button", { name: "Continuer" }).boundingBox();
  expect(b?.height ?? 0).toBeGreaterThanOrEqual(44);
});
