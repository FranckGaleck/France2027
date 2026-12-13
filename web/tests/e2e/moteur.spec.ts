// Pont du moteur dans le navigateur : le Worker charge le WASM, joue la partie de référence du J0 sur les fixtures
// et retrouve ses empreintes (engine/tests/reference/partie_j0.json). Banc complet : qa (T16).
// Les fichiers sont lus localement et passés à la page ; aucun appel réseau hors du serveur de prévisualisation.

import { existsSync, readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";
import type { Page } from "@playwright/test";
import type { PartieReference } from "../../src/banc/reference";

const engine = (chemin: string): URL => new URL(`../../../engine/${chemin}`, import.meta.url);
const octets = (chemin: string): number[] => [...readFileSync(engine(chemin))];

const reference = JSON.parse(readFileSync(engine("tests/reference/partie_j0.json"), "utf8")) as PartieReference;
const fixtures = {
  menages: octets("tests/fixtures/menages.json"),
  params: octets("tests/fixtures/params.json"),
  territoires: octets("tests/fixtures/territoires.json"),
};

async function ouvrirBanc(page: Page): Promise<void> {
  await page.goto("/banc.html");
  await expect(page.locator("#etat")).toHaveText("prêt");
}

test("le Worker joue la partie de référence et retrouve ses empreintes", async ({ page }) => {
  await ouvrirBanc(page);
  await expect(page.locator("#libm")).toHaveText(reference.banc_libm.empreinte);

  const resultat = await page.evaluate(
    async ({ ref, donnees }) => {
      const banc = window.bancMoteur;
      if (!banc) throw new Error("banc absent");
      await banc.client.fournirDonnees({
        menages: new Uint8Array(donnees.menages),
        params: new Uint8Array(donnees.params),
        territoires: new Uint8Array(donnees.territoires),
      });
      const r = await banc.jouerPartieReference(banc.client, ref);
      const sauvegarde = await banc.client.sauver();
      const rejeu = await banc.client.rejouer(sauvegarde);
      return { ...r, rejeu };
    },
    { ref: reference, donnees: fixtures },
  );

  expect(resultat.journal.length).toBeGreaterThan(0);
  expect(resultat.journal).toEqual(reference.journal);
  expect(resultat.info.empreinteDonnees).toBe(reference.empreinte_donnees);
  expect(resultat.empreintes).toEqual(reference.empreintes);
  expect(resultat.info.empreinte).toBe(reference.empreintes.at(-1));
  expect(resultat.rejeu.empreinte).toBe(reference.empreintes.at(-1));
});

test("une erreur du moteur arrive typée, avec son code", async ({ page }) => {
  await ouvrirBanc(page);
  const erreur = await page.evaluate(async () => {
    try {
      await window.bancMoteur?.client.normaliserGraine("!!");
      return null;
    } catch (e) {
      const { name, code } = e as { name: string; code: string };
      return { name, code };
    }
  });
  expect(erreur).toEqual({ name: "ErreurMoteur", code: "GRAINE_INVALIDE" });
});

test("les fichiers servis depuis data/jeu sont chargés, ou leur absence signalée", async ({ page }) => {
  await ouvrirBanc(page);
  const issue = await page.evaluate(async () => {
    try {
      await window.bancMoteur?.client.chargerDonnees();
      return { code: "OK", detail: "" };
    } catch (e) {
      const { code, detail } = e as { code: string; detail: string };
      return { code, detail };
    }
  });
  // menages.json arrive avec la population synthétique (T9) ; avant, l'absence doit être explicite.
  if (existsSync(new URL("../../../data/jeu/menages.json", import.meta.url))) {
    expect(issue.code).toBe("OK");
  } else {
    expect(issue.code).toBe("DONNEES_ABSENTES");
    expect(issue.detail).toContain("menages.json");
  }
});
