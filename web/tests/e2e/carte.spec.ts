import { expect, test, type Page } from "@playwright/test";

const SELECTEUR = '[data-testid="carte-canvas"]';

/** Attend que la carte ait été dessinée au moins une fois. */
async function carteDessinee(page: Page): Promise<void> {
  await page.goto("/");
  const toile = page.locator(SELECTEUR);
  await expect(toile).toBeVisible();
  await expect(toile).toHaveAttribute("data-dessins", /^[1-9]/);
}

/** Cherche, par échantillonnage, un point (en pixels CSS) dont la couleur est celle indiquée. */
async function trouverPoint(page: Page, rgb: [number, number, number]): Promise<{ x: number; y: number } | null> {
  return page.evaluate(
    ([sel, [r, g, b]]) => {
      const c = document.querySelector<HTMLCanvasElement>(sel);
      const ctx = c?.getContext("2d");
      if (!c || !ctx) return null;
      const k = c.width / c.getBoundingClientRect().width;
      for (let y = 10; y < c.height - 10; y += 6) {
        for (let x = 10; x < c.width - 10; x += 6) {
          const p = ctx.getImageData(x, y, 1, 1).data;
          if (p[0] !== r || p[1] !== g || p[2] !== b) continue;
          // Point bien à l'intérieur de l'aplat (pas sur un bord dilaté de case).
          const dedans = [[-8, 0], [8, 0], [0, -8], [0, 8]].every(([dx = 0, dy = 0]) => {
            const q = ctx.getImageData(x + dx, y + dy, 1, 1).data;
            return q[0] === r && q[1] === g && q[2] === b;
          });
          if (dedans) return { x: x / k, y: y / k };
        }
      }
      return null;
    },
    [SELECTEUR, rgb] as const,
  );
}

test("la carte se charge et se dessine : canvas non vide, plusieurs aplats", async ({ page }) => {
  await carteDessinee(page);
  const couleurs = await page.evaluate((sel) => {
    const c = document.querySelector<HTMLCanvasElement>(sel);
    const ctx = c?.getContext("2d");
    if (!c || !ctx) return 0;
    const vues = new Set<string>();
    for (let y = 0; y < c.height; y += 8) {
      for (let x = 0; x < c.width; x += 8) {
        const p = ctx.getImageData(x, y, 1, 1).data;
        vues.add(`${String(p[0])},${String(p[1])},${String(p[2])}`);
      }
    }
    return vues.size;
  }, SELECTEUR);
  expect(couleurs).toBeGreaterThanOrEqual(3);
});

test("sans données du modèle, l'état est explicite et le lien vers FIS-001 est présent", async ({ page }) => {
  await carteDessinee(page);
  await expect(page.getByTestId("legende-indisponible")).toContainText("Données du modèle indisponibles");
  await expect(page.getByRole("heading", { name: /Revenu après impôt sur le revenu, par foyer fiscal \(sortie du modèle, J0\)/ })).toBeVisible();
  await expect(page.getByText(/Pas le revenu disponible au sens de l'Insee/)).toBeVisible();
  await expect(page.getByRole("link", { name: "FIS-001" })).toHaveAttribute("href", /docs\/mecanismes\/FIS-001\.md$/);
});

test("le survol d'une région affiche une infobulle avec son nom", async ({ page }) => {
  await carteDessinee(page);
  // Aplat « sans donnée » d'un territoire français (#e3e5e8). La vue peut encore se recadrer juste après
  // le premier dessin (mise en page) : on retrouve le point et on survole jusqu'à ce que l'infobulle apparaisse.
  const bulle = page.getByRole("tooltip");
  await expect(async () => {
    const boite = await page.locator(SELECTEUR).boundingBox();
    if (!boite) throw new Error("canvas sans boîte");
    const point = await trouverPoint(page, [227, 229, 232]);
    if (!point) throw new Error("aplat introuvable");
    await page.mouse.move(boite.x + point.x, boite.y + point.y);
    await expect(bulle).toBeVisible({ timeout: 500 });
  }).toPass({ timeout: 10_000 });
  await expect(bulle).toContainText("Données du modèle indisponibles");
  await expect(bulle.locator("strong")).not.toBeEmpty();
});

test("glisser déplace la carte (le dessin change)", async ({ page }) => {
  await carteDessinee(page);
  const toile = page.locator(SELECTEUR);
  const avant = await toile.evaluate((c: HTMLCanvasElement) => c.toDataURL());
  const boite = await toile.boundingBox();
  if (!boite) throw new Error("canvas sans boîte");
  await page.mouse.move(boite.x + boite.width / 2, boite.y + boite.height / 2);
  await page.mouse.down();
  await page.mouse.move(boite.x + boite.width / 2 + 120, boite.y + boite.height / 2 + 40, { steps: 8 });
  await page.mouse.up();
  await expect.poll(() => toile.evaluate((c: HTMLCanvasElement) => c.toDataURL())).not.toBe(avant);
});
