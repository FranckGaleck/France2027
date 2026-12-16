// Révélation, écran de fin, carte de fin, « une » et bulle du guide (J1-DX1), sur la vitrine à fixtures
// (`vitrine-fin.html`) : le moteur ne publie pas encore la révélation d'A7, `depuis_lancement` ni les faits.
// Contrôles : temps successifs, variante sans mouvement, tout ce qui est dessiné dit en texte, R-C9 (aucun bloc ne se
// superpose), aucune requête réseau pendant la génération et le partage de la carte.

import { expect, test, type Page } from "@playwright/test";

/** Paires de blocs (sélecteur) qui se chevauchent. */
async function chevauchements(page: Page, selecteur: string): Promise<string[]> {
  return page.evaluate((sel) => {
    const blocs = [...document.querySelectorAll<HTMLElement>(sel)].filter((e) => e.getClientRects().length > 0);
    const r = blocs.map((e) => e.getBoundingClientRect());
    const fautes: string[] = [];
    for (let i = 0; i < r.length; i++)
      for (let j = i + 1; j < r.length; j++) {
        const a = r[i];
        const b = r[j];
        if (a === undefined || b === undefined) continue;
        if (blocs[i]?.contains(blocs[j] ?? null) === true || blocs[j]?.contains(blocs[i] ?? null) === true) continue;
        if (a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1) {
          fautes.push(`${blocs[i]?.className ?? ""} × ${blocs[j]?.className ?? ""}`);
        }
      }
    return fautes;
  }, selecteur);
}

/**
 * Ramène la page en haut et attend qu'elle y reste : WebKit fait défiler jusqu'à l'élément qui prend le focus au rendu
 * suivant, parfois après un `scrollTo(0, 0)` lancé trop tôt ; le bandeau collant passe alors par-dessus le contenu
 * défilé, ce qui n'est pas un chevauchement de mise en page.
 */
async function enHaut(page: Page): Promise<void> {
  await expect
    .poll(() =>
      page.evaluate(async () => {
        scrollTo(0, 0);
        for (let i = 0; i < 2; i++) await new Promise((r) => requestAnimationFrame(r));
        return scrollY;
      }),
    )
    .toBe(0);
}

test.describe("révélation en temps successifs", () => {
  test("les avis d'abord, la valeur tombe après 3 s, puis le quart en mots", async ({ page }) => {
    await page.goto("/vitrine-fin.html#revelation");
    const bandeau = page.getByRole("region", { name: "Rejouer ou passer" });
    await expect(bandeau.getByRole("button", { name: "Rejouer ce monde" })).toBeVisible();
    await expect(bandeau).toContainText("mêmes chocs");
    await expect(page.locator(".rv-avis.r0, .rv-avis.r1, .rv-avis.r2")).toHaveCount(30);
    await expect(page.locator("[data-valeur=tombee]")).toHaveCount(0);
    await expect(page.getByText("Dans quelques secondes")).toBeVisible();
    await expect(page.locator("[data-valeur=tombee]")).toHaveCount(1, { timeout: 5000 });
    await expect(page.locator("[data-bloc=quart]")).toContainText("quart haut");
    await expect(page.getByText("Dans ce monde : 1,1, valeur du monde caché.")).toBeVisible();
  });

  test("un geste montre la valeur sans attendre ; les temps suivants au rythme du joueur", async ({ page }) => {
    await page.goto("/vitrine-fin.html#revelation");
    await page.getByRole("button", { name: "Montrer maintenant" }).click();
    await expect(page.locator("[data-bloc=quart]")).toBeVisible();
    await page.getByRole("button", { name: /Paramètre suivant \(2 sur 3\)/ }).click();
    await expect(page.locator("[data-parametre]")).toHaveAttribute("data-quart", "milieu_bas");
    await page.getByRole("button", { name: "Continuer" }).click();
    await expect(page.getByRole("heading", { name: "Ce que vos conseillers ont manqué" })).toBeFocused();
    await expect(page.getByText("hors de la bande prévue, au-dessous")).toBeVisible();
    await page.getByRole("button", { name: "Continuer" }).click();
    await expect(page.locator("[data-temps=crochet]")).toContainText("rejouer en le sachant");
    await page.getByRole("button", { name: "Continuer" }).click();
    await expect(page.locator("[data-temps=cloture]")).not.toBeEmpty();
    await page.getByRole("button", { name: "Voir l'écran de fin" }).click();
    await expect(page.getByTestId("ecran-fin")).toBeVisible();
  });

  test("sans mouvement : la valeur et le quart sont là d'emblée, sans chute", async ({ page }) => {
    await page.emulateMedia({ reducedMotion: "reduce" });
    await page.goto("/vitrine-fin.html#revelation");
    await expect(page.locator(".rv")).toHaveAttribute("data-reduit", "oui");
    await expect(page.locator("[data-valeur=tombee]")).toHaveCount(1);
    await expect(page.locator(".rv-chute")).toHaveCount(0);
    await expect(page.locator("[data-bloc=quart]")).toContainText("quart haut");
  });

  test("le bandeau reste en tête au défilement ; Échap mène à l'écran de fin", async ({ page }) => {
    await page.setViewportSize({ width: 1280, height: 500 });
    await page.goto("/vitrine-fin.html#revelation");
    await page.mouse.wheel(0, 600);
    const boite = await page.locator(".rv-rejeu").boundingBox();
    expect(boite?.y ?? -1).toBeLessThanOrEqual(1);
    await page.keyboard.press("Escape");
    await expect(page.getByTestId("ecran-fin")).toBeVisible();
  });

  test("sans les champs D9 : fourchette absente, aucun point inventé", async ({ page }) => {
    await page.goto("/vitrine-fin.html#revelation-sans-d9");
    await expect(page.locator(".rv-avis.r0")).toHaveCount(0);
    await expect(page.locator(".rv-bande")).toHaveCount(0);
    await expect(page.getByText("Ce que vos conseillers ont manqué")).toHaveCount(0);
  });

  test("aucun bloc de la révélation ne se superpose", async ({ page }) => {
    await page.emulateMedia({ reducedMotion: "reduce" });
    await page.goto("/vitrine-fin.html#revelation");
    for (let i = 0; i < 3; i++) await page.getByRole("button", { name: "Continuer" }).click();
    // Dernier temps affiché et focus posé (le défilement vers lui est fait), puis mesure en haut de page : le bandeau
    // collant passe par-dessus le contenu défilé, par construction.
    await expect(page.locator("[data-temps=cloture] .rv-replique")).toBeFocused();
    await expect(page.getByRole("button", { name: "Voir l'écran de fin" })).toBeVisible();
    await enHaut(page);
    expect(await chevauchements(page, ".rv-rejeu, .rv-temps, .rv-suite, .rv-temps > *")).toEqual([]);
  });
});

test.describe("écran de fin et carte de fin", () => {
  test("rejouer en tête, carte générée sans réseau, Steam discret en dernier", async ({ page }) => {
    const requetes: string[] = [];
    await page.goto("/vitrine-fin.html#fin");
    page.on("request", (r) => {
      if (!r.url().startsWith("blob:") && !r.url().startsWith("data:")) requetes.push(r.url());
    });
    const boutons = page.locator("main.ef button");
    await expect(boutons.nth(0)).toHaveText("Rejouer ce monde");
    await expect(boutons.nth(1)).toHaveText("Autre monde");
    // Dimensions lues une fois l'image chargée (`data-etat="pret"`, posé à l'événement load) : avant, Chromium donne
    // 0 × 0 sur les machines plus lentes de la CI.
    const image = page.locator(".cf-apercu img");
    await expect(image).toBeVisible({ timeout: 10_000 });
    await expect(image).toHaveAttribute("alt", /Carte de fin de partie/);
    await expect(page.locator(".cf-apercu img[data-format=carre][data-etat=pret]")).toBeVisible();
    const taille = await image.evaluate((i: HTMLImageElement) => [i.naturalWidth, i.naturalHeight]);
    expect(taille).toEqual([1080, 1080]);
    await page.getByLabel("Vertical").check();
    await expect(page.locator(".cf-apercu img[data-format=vertical][data-etat=pret]")).toBeVisible();
    const v = await page.locator(".cf-apercu img").evaluate((i: HTMLImageElement) => [i.naturalWidth, i.naturalHeight]);
    expect(v).toEqual([1080, 1920]);
    const steam = page.getByRole("link", { name: "Voir la page Steam" });
    await expect(steam).toHaveAttribute("rel", "noopener noreferrer");
    await expect(page.getByText("Lien externe. Il ne transmet rien de votre partie.")).toBeVisible();
    expect(requetes).toEqual([]);
    expect(await chevauchements(page, ".ef-zone, .ef-pied, .cf-apercu, .cf-actions > *")).toEqual([]);
  });

  test("télécharger l'image : nom sans date ni nom, retour annoncé", async ({ page }) => {
    await page.goto("/vitrine-fin.html#fin");
    await expect(page.locator(".cf-apercu img")).toBeVisible({ timeout: 10_000 });
    const attente = page.waitForEvent("download");
    await page.getByRole("button", { name: "Télécharger l'image" }).click();
    const fichier = await attente;
    expect(fichier.suggestedFilename()).toBe("budget-2028-B28-7-7F3A-21C9-carre.png");
    await expect(page.locator(".cf-retour")).toContainText("Image enregistrée");
  });
});

test.describe("« une » de journal", () => {
  test("dialogue nommé, résumé en texte, un geste termine puis ferme", async ({ page }) => {
    await page.goto("/vitrine-fin.html#une");
    const dialogue = page.getByRole("dialog", { name: "À la une" });
    await expect(dialogue).toBeVisible();
    await expect(page.locator(".sc-resume")).toContainText("Quotidien du Soir");
    await expect(page.getByRole("button", { name: "Continuer" })).toBeFocused();
    await page.keyboard.press("Enter");
    await expect(page.locator(".sc-voile")).toHaveAttribute("data-etat", "arrivee");
    await page.keyboard.press("Enter");
    await expect(dialogue).toHaveCount(0);
  });

  test("sans mouvement : page posée d'emblée, blocs disjoints", async ({ page }) => {
    await page.emulateMedia({ reducedMotion: "reduce" });
    await page.goto("/vitrine-fin.html#une");
    await expect(page.locator(".sc-voile")).toHaveAttribute("data-etat", "arrivee");
    expect(await chevauchements(page, ".un-page [data-bloc]")).toEqual([]);
  });
});

test.describe("bulle du guide", () => {
  test("rôle note, reliée à l'élément visé, focus laissé en place, Échap = Plus tard", async ({ page }) => {
    await page.goto("/vitrine-fin.html#bulle");
    const bulle = page.getByRole("note");
    await expect(bulle).toBeVisible();
    await expect(page.locator("#cible-bulle")).toHaveAttribute("aria-describedby", "bulle-tableau");
    await expect(bulle.getByRole("button", { name: "Compris" })).not.toBeFocused();
    await page.keyboard.press("Escape");
    await expect(bulle).toHaveCount(0);
    await expect(page.locator("body")).toHaveAttribute("data-dernier", "plus_tard");
    await expect(page.locator("#cible-bulle")).not.toHaveAttribute("aria-describedby", /bulle/);
  });
});
