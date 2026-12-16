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

const BLOCS = ".barre > *, .nav, .zone, .tuile, .annee-chiffre, .carte-texte, .pourquoi, .bulle, .pause-auto, .resume, .message, .menu";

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

test("juin : brouillon du texte de juillet, sans présélection ni dépôt ; effet mécanique étiqueté dans les deux sens", async ({ page }) => {
  await lancer(page);
  await expect(page.getByTestId("ministre")).toBeVisible();
  await page.getByTestId("voir-textes").click();
  // Deux cartes à deux sens au même rang, rien de présélectionné, « Ne rien préparer » au même rang.
  const paire = page.getByTestId("paire-juillet");
  await expect(paire.locator("[data-carte]")).toHaveCount(2);
  await expect(paire.locator("[data-sens]")).toHaveCount(4);
  await expect(page.locator('[data-texte="rien"]')).toBeVisible();
  await expect(page.getByTestId("etiquette-levier").first()).toBeVisible();
  const ligne = page.locator('[data-parametre="fiscal.ir.bareme.tranche_3.taux"]');
  for (const sens of ["Hausse d'un pas", "Baisse d'un pas", "Baisse d'un pas"]) {
    await ligne.getByRole("button", { name: sens }).click();
  }
  const effet = page.getByTestId("effet");
  await expect(effet.getByTestId("etiquette-mecanique")).toHaveCount(3);
  await expect(effet.getByTestId("etiquette-mecanique").first()).toHaveText("effet mécanique, avant comportements");
  await ligne.getByRole("button", { name: "Hausse d'un pas" }).click();
  await ligne.getByRole("button", { name: "Hausse d'un pas" }).click();
  await expect(effet.getByTestId("etiquette-mecanique")).toHaveCount(3);
  // Bandeau complet, prix d'un dépôt en juillet ; aucun bouton « Déposer » en juin, la raison le dit.
  await expect(page.getByTestId("bandeau")).toHaveAttribute("data-complet", "true", { timeout: 30_000 });
  await expect(page.getByTestId("mention-fenetre")).toBeVisible();
  await expect(page.getByTestId("deposer")).toHaveCount(0);
  await expect(page.getByTestId("raison-depot")).toContainText("juillet");
  expect(await chevauchements(page, BLOCS)).toEqual([]);
  await page.getByTestId("preparer").click();
  await expect(page.getByTestId("preparer")).toHaveText("Préparer pour juillet");
});

test("juillet : session extraordinaire, brouillon de juin en tête, dépôt, puis l'emplacement de E1", async ({ page }) => {
  await lancer(page);
  await page.getByTestId("voir-textes").click();
  const ligne = page.locator('[data-parametre="fiscal.ir.bareme.tranche_3.taux"]');
  await ligne.getByRole("button", { name: "Hausse d'un pas" }).click();
  await expect(page.getByTestId("bandeau")).toHaveAttribute("data-complet", "true", { timeout: 30_000 });
  await page.getByTestId("preparer").click();
  await page.locator('[data-ecran="tableau"]').click();
  await page.getByTestId("mois-suivant").click();
  const session = page.getByTestId("session-juillet");
  await expect(session).toBeVisible({ timeout: 30_000 });
  await expect(session.getByRole("button", { name: "Ne rien déposer cette session" })).toBeVisible();
  await expect(session.getByRole("button", { name: "Prendre l'autre texte" })).toBeVisible();
  await expect(session.getByTestId("deposer")).toBeEnabled({ timeout: 30_000 });
  expect(await chevauchements(page, BLOCS)).toEqual([]);
  await session.getByTestId("deposer").click();
  await expect(session.getByTestId("depose")).toBeVisible();
  await expect(session.getByTestId("e1")).toBeVisible();
});

test("septembre : brouillon du budget ; octobre : dépôt après le choix d'une hypothèse, sans présélection", async ({ page }) => {
  await lancer(page);
  for (let i = 0; i < 3; i++) {
    const date = await page.getByTestId("date").textContent();
    await page.getByTestId("mois-suivant").click();
    await expect(page.getByTestId("date")).not.toHaveText(date ?? "", { timeout: 30_000 });
  }
  await expect(page.getByTestId("date")).toContainText("septembre");
  await page.locator('[data-ecran="atelier"]').click();
  await page.locator('[data-texte="budget"]').click();
  const ligne = page.locator('[data-parametre="fiscal.ir.bareme.tranche_4.taux"]');
  await ligne.getByRole("button", { name: "Hausse d'un pas" }).click();
  // Le moteur ne chiffre le texte budgétaire qu'en octobre (refus HORS_CALENDRIER du prix) : la prévision reste
  // affichée et le bandeau dit quand le coût complet sera connu (F7, aucun écran figé).
  await expect(page.getByTestId("prevision")).toHaveAttribute("data-etat", "faite", { timeout: 30_000 });
  await expect(page.getByTestId("bandeau")).toHaveAttribute("data-prix", "attente_fenetre");
  await expect(page.getByTestId("bandeau")).toHaveAttribute("data-complet", "false");
  await expect(page.getByTestId("prix-attente")).toContainText("octobre");
  await expect(page.getByTestId("deposer")).toHaveCount(0);
  await expect(page.getByTestId("raison-depot")).toContainText("octobre");
  await expect(page.getByTestId("preparer")).toHaveText("Préparer pour octobre");
  expect(await chevauchements(page, BLOCS)).toEqual([]);
  await page.getByTestId("preparer").click();
  await page.getByTestId("mois-suivant").click();
  await expect(page.getByTestId("date")).toContainText("octobre", { timeout: 30_000 });
  const hypothese = page.getByTestId("hypothese");
  await expect(hypothese.locator('[aria-checked="true"]')).toHaveCount(0);
  await expect(page.getByTestId("raison-depot")).toContainText("hypothèse", { timeout: 30_000 });
  // Octobre : le moteur chiffre le prix complet du budget.
  await expect(page.getByTestId("bandeau")).toHaveAttribute("data-complet", "true");
  await expect(page.getByTestId("prix-attente")).toHaveCount(0);
  await expect(page.getByTestId("deposer")).toBeDisabled();
  await hypothese.locator('[data-hypothese="centrale"]').click();
  await expect(page.getByTestId("deposer")).toBeEnabled();
  expect(await chevauchements(page, BLOCS)).toEqual([]);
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
