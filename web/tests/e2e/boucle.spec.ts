// Boucle jouable v0 (J1-B4b) dans le navigateur, avec le vrai Worker du moteur et le paquet servi : titre, lancement
// en deux écrans, tableau de bord, « Pourquoi ce chiffre ? », atelier (étiquette mécanique, bandeau, dépôt), mois
// suivant, sauvegarde automatique et « Reprendre » après rechargement. Contrôle R-C9 : aucun bloc ne se superpose.

import { expect, test, type Page } from "@playwright/test";

async function lancer(page: Page): Promise<void> {
  await page.goto("/");
  await page.getByRole("button", { name: "Nouvelle partie" }).click();
  await expect(page.getByRole("heading", { name: "Votre famille" })).toBeVisible();
  await page.locator("[data-famille]").first().click();
  await page.getByRole("button", { name: "Continuer" }).click();
  await expect(page.getByRole("heading", { name: "Votre cap" })).toBeVisible();
  await page.getByTestId("commencer").click();
  await expect(page.getByTestId("tableau-de-bord")).toBeVisible({ timeout: 30_000 });
}

/** Boîtes des blocs donnés qui se chevauchent (R-C9), par paires. */
async function chevauchements(page: Page, selecteur: string): Promise<string[]> {
  return page.evaluate((sel) => {
    const blocs = [...document.querySelectorAll<HTMLElement>(sel)].filter((e) => e.offsetParent !== null);
    const r = blocs.map((e) => e.getBoundingClientRect());
    const fautes: string[] = [];
    for (let i = 0; i < r.length; i++)
      for (let j = i + 1; j < r.length; j++) {
        const a = r[i];
        const b = r[j];
        if (a === undefined || b === undefined) continue;
        const dedans = blocs[i]?.contains(blocs[j] ?? null) === true || blocs[j]?.contains(blocs[i] ?? null) === true;
        if (dedans) continue;
        if (a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1) {
          fautes.push(`${blocs[i]?.className ?? ""} × ${blocs[j]?.className ?? ""}`);
        }
      }
    return fautes;
  }, selecteur);
}

const BLOCS = ".barre > *, .nav, .zone, .tuile, .annee-chiffre, .pourquoi, .bulle, .pause-auto, .resume, .message, .menu";

test("titre, lancement en deux écrans, tableau de bord avec emplacements marqués", async ({ page }) => {
  await lancer(page);
  await expect(page.getByTestId("date")).toContainText("2027");
  await expect(page.getByTestId("annee-4-chiffres").locator("[data-indicateur]")).toHaveCount(4);
  // Aucun chiffre inventé : sans publication, chaque tuile nationale est un emplacement marqué.
  await expect(page.locator('[data-indicateur^="publication:"] [data-testid="emplacement"]').first()).toBeVisible();
  expect(await chevauchements(page, BLOCS)).toEqual([]);
});

test("« Pourquoi ce chiffre ? » sur chaque indicateur affiché, niveau 2 en un clic de plus", async ({ page }) => {
  await lancer(page);
  const boutons = page.locator("[data-pourquoi]");
  const n = await boutons.count();
  expect(n).toBeGreaterThanOrEqual(15);
  for (let i = 0; i < n; i++) {
    const b = boutons.nth(i);
    const id = await b.getAttribute("data-pourquoi");
    await b.click();
    await expect(page.getByTestId("pourquoi")).toHaveAttribute("data-indicateur", id ?? "");
  }
  await page.getByRole("button", { name: "Détail" }).click();
  await expect(page.getByTestId("pourquoi-niveau2")).toBeVisible();
  expect(await chevauchements(page, BLOCS)).toEqual([]);
  await page.keyboard.press("Escape");
  await expect(page.getByTestId("pourquoi")).toHaveCount(0);
});

test("atelier : effet mécanique étiqueté à la hausse et à la baisse, bandeau, dépôt", async ({ page }) => {
  await lancer(page);
  await page.locator('[data-ecran="atelier"]').click();
  await page.locator('[data-texte="juillet"]').click();
  await expect(page.getByTestId("etiquette-levier").first()).toBeVisible();
  const ligne = page.locator('[data-parametre="fiscal.ir.bareme.tranche_3.taux"]');
  for (const sens of ["Hausse d'un pas", "Baisse d'un pas", "Baisse d'un pas"]) {
    await ligne.getByRole("button", { name: sens }).click();
  }
  // Une baisse d'un pas par rapport à la règle en vigueur.
  const effet = page.getByTestId("effet");
  await expect(effet.getByTestId("etiquette-mecanique")).toHaveCount(3);
  await expect(effet.getByTestId("etiquette-mecanique").first()).toHaveText("effet mécanique, avant comportements");
  await expect(page.getByTestId("bandeau").getByTestId("etiquette-mecanique")).toHaveCount(1);
  await ligne.getByRole("button", { name: "Hausse d'un pas" }).click();
  await ligne.getByRole("button", { name: "Hausse d'un pas" }).click();
  await expect(effet.getByTestId("etiquette-mecanique")).toHaveCount(3);
  // Déposer suit le prix complet ; sa raison est écrite tant qu'il est inactif.
  await expect(page.getByTestId("deposer")).toBeEnabled({ timeout: 30_000 });
  await expect(page.getByTestId("bandeau")).toHaveAttribute("data-complet", "true");
  expect(await chevauchements(page, BLOCS)).toEqual([]);
  await page.getByTestId("deposer").click();
  await expect(page.getByTestId("depose")).toBeVisible();
});

test("mois suivant, sauvegarde automatique, « Reprendre » après rechargement", async ({ page }) => {
  await lancer(page);
  const date = await page.getByTestId("date").textContent();
  await page.getByTestId("mois-suivant").click();
  await expect(page.getByTestId("date")).not.toHaveText(date ?? "", { timeout: 30_000 });
  await expect(page.getByTestId("message")).toContainText("Sauvegardé");
  const apres = await page.getByTestId("date").textContent();
  await page.reload();
  await page.getByTestId("reprendre").click();
  await expect(page.getByTestId("date")).toHaveText(apres ?? "", { timeout: 30_000 });
});

test("« Jusqu'au prochain événement » : l'avance se lit, puis la pause du mois de résultats", async ({ page }) => {
  await lancer(page);
  await page.getByTestId("prochain-evenement").click();
  await expect(page.getByTestId("pause-auto")).toBeVisible({ timeout: 60_000 });
  await expect(page.getByTestId("etat-avance")).toHaveText("");
  expect(await chevauchements(page, BLOCS)).toEqual([]);
});
