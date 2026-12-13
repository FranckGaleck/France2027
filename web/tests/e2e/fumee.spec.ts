import { expect, test } from "@playwright/test";

test("la page se charge", async ({ page }) => {
  await page.goto("/");
  await expect(page).toHaveTitle("France2027 — J0");
  await expect(page.getByRole("heading", { name: "France2027 — J0" })).toBeVisible();
});
