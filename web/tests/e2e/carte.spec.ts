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
type Aplat = "sans-donnee" | "echelle";

async function trouverPoint(page: Page, aplat: Aplat): Promise<{ x: number; y: number } | null> {
  return page.evaluate(
    ([sel, mode]) => {
      const c = document.querySelector<HTMLCanvasElement>(sel);
      const ctx = c?.getContext("2d");
      if (!c || !ctx) return null;
      const k = c.width / c.getBoundingClientRect().width;
      const img = ctx.getImageData(0, 0, c.width, c.height).data;
      // « sans-donnee » : #e3e5e8 ; « echelle » : bleu de la rampe (le bleu domine nettement le rouge).
      const est = (x: number, y: number): boolean => {
        const i = (y * c.width + x) * 4;
        const r = img[i] ?? 0;
        const g = img[i + 1] ?? 0;
        const b = img[i + 2] ?? 0;
        return mode === "sans-donnee" ? r === 227 && g === 229 && b === 232 : b - r > 40;
      };
      for (let y = 10; y < c.height - 10; y += 6) {
        for (let x = 10; x < c.width - 10; x += 6) {
          // Point bien à l'intérieur de l'aplat (pas sur un bord dilaté de case).
          if (est(x, y) && est(x - 8, y) && est(x + 8, y) && est(x, y - 8) && est(x, y + 8)) return { x: x / k, y: y / k };
        }
      }
      return null;
    },
    [SELECTEUR, aplat] as const,
  );
}

test("la carte se charge et se dessine : canvas non vide, plusieurs aplats", async ({ page }) => {
  await carteDessinee(page);
  // Le premier dessin peut précéder la mise en page finale (taille du canvas, cadrage) : on attend que la toile
  // ait sa taille finale (celle de son cadre CSS) et porte au moins 3 couleurs d'aplat.
  await expect
    .poll(
      () =>
        page.evaluate((sel) => {
          const c = document.querySelector<HTMLCanvasElement>(sel);
          const ctx = c?.getContext("2d");
          if (!c || !ctx) return 0;
          const r = c.getBoundingClientRect();
          const k = window.devicePixelRatio || 1;
          if (r.width < 100 || r.height < 100 || Math.abs(c.width - r.width * k) > 3 * k) return 0;
          // Une seule lecture de la toile, comme trouverPoint : un getImageData par point coûte plusieurs secondes
          // sous Firefox (une lecture synchrone du canvas à chaque appel).
          const img = ctx.getImageData(0, 0, c.width, c.height).data;
          const vues = new Set<string>();
          for (let y = 0; y < c.height; y += 8) {
            for (let x = 0; x < c.width; x += 8) {
              const i = (y * c.width + x) * 4;
              vues.add(`${String(img[i])},${String(img[i + 1])},${String(img[i + 2])}`);
            }
          }
          return vues.size;
        }, SELECTEUR),
      { timeout: 15_000 },
    )
    .toBeGreaterThanOrEqual(3);
});

async function survolerUneRegion(page: Page, aplat: Aplat) {
  // La vue peut encore se recadrer juste après le premier dessin (mise en page) : on retrouve le point et on
  // survole jusqu'à ce que l'infobulle apparaisse.
  const bulle = page.getByRole("tooltip");
  await expect(async () => {
    const boite = await page.locator(SELECTEUR).boundingBox();
    if (!boite) throw new Error("canvas sans boîte");
    const point = await trouverPoint(page, aplat);
    if (!point) throw new Error("aplat introuvable");
    await page.mouse.move(boite.x + point.x, boite.y + point.y);
    await expect(bulle).toBeVisible({ timeout: 500 });
  }).toPass({ timeout: 20_000 });
  return bulle;
}

const TITRE_CALQUE = /Revenu après impôt sur le revenu, par foyer fiscal \(sortie du modèle, J0\)/;

test.describe("avec les données du modèle (data/jeu/menages.json)", () => {
  test("titre, légende avec millésime, lien FIS-001", async ({ page }) => {
    await carteDessinee(page);
    await expect(page.getByRole("heading", { name: TITRE_CALQUE })).toBeVisible();
    await expect(page.getByText(/Pas le revenu disponible au sens de l'Insee/)).toBeVisible();
    await expect(page.getByTestId("legende-echelle")).toBeVisible();
    await expect(page.getByText(/arrondi à 100 €, millésime 2024/)).toBeVisible();
    await expect(page.getByTestId("legende-indisponible")).toHaveCount(0);
    await expect(page.getByTestId("legende-precision")).toContainText("n'est pas significatif");
    await page.getByText("Biais connus").click();
    await expect(page.getByText(/avant réductions et crédits d'impôt/)).toBeVisible();
    await expect(page.getByText(/prélèvement forfaitaire unique/)).toBeVisible();
    // La fiche est servie avec le build, sans réseau externe.
    const fiche = await page.request.get(new URL("fiches/FIS-001.html", page.url()).href);
    expect(fiche.ok()).toBe(true);
    expect(await fiche.text()).toContain("FIS-001");
    await expect(page.getByRole("link", { name: "FIS-001" })).toHaveAttribute("href", /^fiches\/FIS-001\.html$|\/fiches\/FIS-001\.html$/);
  });

  test("le survol d'une région donne son nom, sa médiane en €/an et ses foyers synthétiques", async ({ page }) => {
    await carteDessinee(page);
    const bulle = await survolerUneRegion(page, "echelle");
    await expect(bulle.locator("strong")).not.toBeEmpty();
    await expect(bulle).toContainText(/Médiane par foyer fiscal : [\d\s\u00a0\u202f]*\d00\s€\/an/);
    await expect(bulle).toContainText(/\d[\d\s\u00a0\u202f]* foyers synthétiques/);
    await expect(bulle).toContainText("Source : sortie du modèle, fiche FIS-001");
  });
});

test.describe("sans données du modèle (menages.json en 404)", () => {
  test.beforeEach(async ({ context }) => {
    await context.route("**/menages.json", (route) => route.fulfill({ status: 404, body: "" }));
  });

  test("l'état est explicite, sans valeur inventée, et le lien FIS-001 reste présent", async ({ page }) => {
    await carteDessinee(page);
    await expect(page.getByTestId("legende-indisponible")).toContainText("Données du modèle indisponibles");
    await expect(page.getByTestId("legende-echelle")).toHaveCount(0);
    await expect(page.getByRole("heading", { name: TITRE_CALQUE })).toBeVisible();
    await expect(page.getByRole("link", { name: "FIS-001" })).toHaveAttribute("href", /^fiches\/FIS-001\.html$|\/fiches\/FIS-001\.html$/);
  });

  test("le survol d'une région indique que les données sont indisponibles", async ({ page }) => {
    await carteDessinee(page);
    const bulle = await survolerUneRegion(page, "sans-donnee");
    await expect(bulle.locator("strong")).not.toBeEmpty();
    await expect(bulle).toContainText("Données du modèle indisponibles");
    await expect(bulle).not.toContainText("€/an");
  });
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
