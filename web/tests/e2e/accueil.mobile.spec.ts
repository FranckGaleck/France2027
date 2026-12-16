// Parcours M0 sur téléphone (ADR 0010, point 1.9 ; docs/ux/j1-mobile.md §6 ; maquette 28) : accueil en profil
// mobile, partage natif du lien avec repli « copier », lien de défi reçu (fragment gardé, bilan jamais montré),
// « Essayer quand même », cibles de 44 px et ordre de focus, aucune requête hors du serveur local.

import type { Page } from "@playwright/test";
import { expect, test } from "./mobile";

const DEFI = "#/defi/B28-7-0000-01ZB";
const BILAN = "1ABCDEFGHJKMNPQRSTVWXYZ01";

/** Remplace la feuille de partage et le presse-papiers du navigateur par des enregistreurs. */
async function simulerPartage(page: Page, options: { share: boolean; clipboard: boolean }): Promise<void> {
  await page.addInitScript((o) => {
    const w = window as unknown as { __partages: unknown[]; __copies: string[] };
    w.__partages = [];
    w.__copies = [];
    Object.defineProperty(Navigator.prototype, "share", {
      configurable: true,
      value: o.share
        ? (d: ShareData) => {
            w.__partages.push(d);
            return Promise.resolve();
          }
        : undefined,
    });
    Object.defineProperty(Navigator.prototype, "clipboard", {
      configurable: true,
      get: () =>
        o.clipboard
          ? {
              writeText: (t: string) => {
                w.__copies.push(t);
                return Promise.resolve();
              },
            }
          : undefined,
    });
  }, options);
}

const partages = (page: Page) =>
  page.evaluate(() => (window as unknown as { __partages: ShareData[] }).__partages);
const copies = (page: Page) => page.evaluate(() => (window as unknown as { __copies: string[] }).__copies);

/** Requêtes vers un autre serveur que le serveur local de prévisualisation. */
function surveillerReseau(page: Page, origine: string): string[] {
  const exterieures: string[] = [];
  page.on("request", (r) => {
    const url = r.url();
    if (!url.startsWith(origine) && !url.startsWith("data:") && !url.startsWith("blob:")) exterieures.push(url);
  });
  return exterieures;
}

test.describe("accueil mobile M0", () => {
  test("s'affiche en profil mobile, sans charger le jeu", async ({ page, baseURL }) => {
    const exterieures = surveillerReseau(page, baseURL ?? "");
    const workers: string[] = [];
    page.on("worker", (w) => workers.push(w.url()));
    await page.goto("/");
    await expect(page.getByRole("heading", { level: 1, name: "France2027" })).toBeVisible();
    await expect(page.locator("html")).toHaveAttribute("data-profil", "mobile");
    await expect(page.getByText("Gouvernez la France pendant un an.")).toBeVisible();
    // Deux emplacements marqués « Exemple », sans aucune valeur.
    await expect(page.locator(".am-exemple")).toHaveCount(2);
    await expect(page.locator(".am-marque")).toHaveText(["Exemple", "Exemple"]);
    for (const exemple of await page.locator(".am-exemple").all()) await expect(exemple).not.toContainText(/\d/);
    // Ni formulaire, ni champ de saisie : aucune adresse demandée.
    await expect(page.locator("form, input, textarea")).toHaveCount(0);
    expect(workers).toEqual([]);
    expect(exterieures).toEqual([]);
  });

  test("cibles d'au moins 44 px, ordre de focus lisible, pas de défilement horizontal", async ({ page }) => {
    await page.goto("/");
    const boutons = page.getByRole("button");
    await expect(boutons).toHaveCount(2);
    for (const b of await boutons.all()) {
      const boite = await b.boundingBox();
      expect(boite?.height ?? 0).toBeGreaterThanOrEqual(44);
      expect(boite?.width ?? 0).toBeGreaterThanOrEqual(44);
    }
    await page.keyboard.press("Tab");
    await expect(page.getByTestId("envoyer-lien")).toBeFocused();
    await page.keyboard.press("Tab");
    await expect(page.getByTestId("essayer")).toBeFocused();
    const debordement = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    expect(debordement).toBeLessThanOrEqual(0);
  });

  test("« M'envoyer le lien » ouvre la feuille de partage avec l'adresse de la version, rien d'autre", async ({
    page,
    baseURL,
  }) => {
    await simulerPartage(page, { share: true, clipboard: true });
    const exterieures = surveillerReseau(page, baseURL ?? "");
    await page.goto("/?source=essai");
    await page.getByRole("button", { name: "M'envoyer le lien pour jouer sur ordinateur" }).click();
    await expect.poll(() => partages(page)).toHaveLength(1);
    const [envoi] = await partages(page);
    expect(envoi?.url).toBe(`${baseURL ?? ""}/`);
    expect(Object.keys(envoi ?? {}).sort()).toEqual(["text", "title", "url"]);
    expect(await copies(page)).toEqual([]);
    expect(exterieures).toEqual([]);
  });

  test("sans partage natif : « Copier le lien », puis « Lien copié »", async ({ page, baseURL }) => {
    await simulerPartage(page, { share: false, clipboard: true });
    await page.goto("/");
    await page.getByRole("button", { name: "Copier le lien" }).click();
    await expect(page.getByRole("status")).toHaveText("Lien copié");
    expect(await copies(page)).toEqual([`${baseURL ?? ""}/`]);
  });

  test("ni partage ni presse-papiers : l'adresse s'affiche, à sélectionner", async ({ page, baseURL }) => {
    await simulerPartage(page, { share: false, clipboard: false });
    await page.goto("/");
    await page.getByRole("button", { name: "Copier le lien" }).click();
    await expect(page.getByTestId("adresse")).toHaveText(`${baseURL ?? ""}/`);
  });

  test("lien de défi reçu : code affiché, bilan caché, fragment gardé et partagé", async ({ page, baseURL }) => {
    await simulerPartage(page, { share: true, clipboard: true });
    await page.goto(`/${DEFI}/${BILAN}`);
    await expect(page.getByRole("heading", { level: 1, name: "Un défi sur ce monde" })).toBeVisible();
    await expect(page.getByTestId("code-defi")).toHaveText("B28-7-0000-01ZB");
    await expect(page.locator("body")).not.toContainText(BILAN);
    await page.getByRole("button", { name: "M'envoyer ce défi pour jouer sur ordinateur" }).click();
    await expect.poll(() => partages(page)).toHaveLength(1);
    expect((await partages(page))[0]?.url).toBe(`${baseURL ?? ""}/${DEFI}/${BILAN}`);
    expect(await page.evaluate(() => location.hash)).toBe(`${DEFI}/${BILAN}`);
  });

  test("lien de défi piégé : message fixe, rien de l'URL à l'écran ni dans le partage", async ({ page, baseURL }) => {
    await simulerPartage(page, { share: true, clipboard: true });
    let alerte = false;
    page.on("dialog", (d) => {
      alerte = true;
      void d.dismiss();
    });
    await page.goto(`/#/defi/<img src=x onerror=alert(1)>`);
    await expect(page.getByText("Ce lien de défi n'est pas lisible.")).toBeVisible();
    await expect(page.locator("body")).not.toContainText("img");
    await expect(page.locator("main img")).toHaveCount(0);
    await page.getByRole("button", { name: "M'envoyer le lien pour jouer sur ordinateur" }).click();
    await expect.poll(() => partages(page)).toHaveLength(1);
    expect((await partages(page))[0]?.url).toBe(`${baseURL ?? ""}/`);
    expect(alerte).toBe(false);
  });

  test("« Essayer quand même » ouvre le jeu, fragment intact", async ({ page }) => {
    test.setTimeout(60_000);
    await page.goto(`/${DEFI}`);
    await page.getByRole("button", { name: "Essayer quand même sur ce téléphone" }).click();
    await expect(page.getByRole("heading", { name: "France2027 — J0" })).toBeVisible();
    expect(await page.evaluate(() => location.hash)).toBe(DEFI);
  });
});

test("temps d'affichage de M0 (processeur ×4 et 4G lente sur chromium-mobile)", async ({ page, ralenti }, info) => {
  // Instant où le bouton principal entre dans le DOM, relevé dans la page (depuis le début de la navigation).
  await page.addInitScript(() => {
    const w = window as unknown as { __m0?: number };
    new MutationObserver((_m, obs) => {
      if (document.querySelector('[data-testid="envoyer-lien"]')) {
        w.__m0 = performance.now();
        obs.disconnect();
      }
    }).observe(document, { childList: true, subtree: true });
  });
  await page.goto("/", { waitUntil: "commit" });
  await expect(page.getByTestId("envoyer-lien")).toBeVisible({ timeout: 15_000 });
  const mesure = await page.evaluate(() => {
    const fcp = performance.getEntriesByName("first-contentful-paint")[0]?.startTime;
    const nav = performance.getEntriesByType("navigation")[0] as PerformanceNavigationTiming | undefined;
    return {
      visible: Math.round((window as unknown as { __m0?: number }).__m0 ?? Number.NaN),
      fcp: fcp === undefined ? null : Math.round(fcp),
      domContentLoaded: nav === undefined ? null : Math.round(nav.domContentLoadedEventEnd),
    };
  });
  info.annotations.push({
    type: "mesure",
    description: `M0 ${ralenti ? "ralenti (CPU ×4, 4G lente)" : "sans ralentissement"} : bouton principal dans le DOM à ${String(mesure.visible)} ms, premier rendu ${String(mesure.fcp)} ms, DOMContentLoaded ${String(mesure.domContentLoaded)} ms`,
  });
  console.log(info.annotations.at(-1)?.description);
  // Seuil de l'ADR 0010 (point 1.8) pour le temps avant interaction en 4G simulée : 5 s.
  expect(mesure.visible).toBeLessThan(5_000);
});
