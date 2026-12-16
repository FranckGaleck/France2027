// Même résultat en profil mobile et en profil large, dans le navigateur (ADR 0010, points 1.1, 1.4 et 1.7) : dans le
// même navigateur, un contexte de téléphone émulé (profil `mobile`, K = 2) et un contexte de bureau (profil `large`,
// K de la formule de l'ADR 0003) jouent la partie de référence du J0 et prévoient avec un ensemble de 30 membres ;
// empreintes, sauvegarde et prévisions sont identiques au caractère près. Données lues localement et passées à la
// page : aucun appel réseau hors du serveur local.

import { readFileSync } from "node:fs";
import type { BrowserContext, Page } from "@playwright/test";
import type { PartieReference } from "../../src/banc/reference";
import { avecParametresJeu, CONSEILLERS } from "../../src/moteur/outils-test";
import { devices } from "@playwright/test";
import { expect, ralentir, test } from "./mobile";

const racine = (chemin: string): URL => new URL(`../../../${chemin}`, import.meta.url);
const lire = (chemin: string): number[] => [...readFileSync(racine(chemin))];
const reference = JSON.parse(readFileSync(racine("engine/tests/reference/partie_j0.json"), "utf8")) as PartieReference;
const fixtures = {
  menages: lire("engine/tests/fixtures/menages.json"),
  params: lire("engine/tests/fixtures/params.json"),
  territoires: lire("engine/tests/fixtures/territoires.json"),
};
const avecEnsemble = { ...fixtures, params: [...avecParametresJeu(new Uint8Array(fixtures.params), CONSEILLERS)] };

async function jouer(page: Page) {
  await page.goto("/banc.html");
  await expect(page.locator("#etat")).toHaveText("prêt", { timeout: 60_000 });
  return page.evaluate(
    async ({ ref, donnees, ensemble }) => {
      const b = window.bancMoteur;
      if (!b) throw new Error("banc absent");
      const brutes = (d: typeof donnees) => ({
        menages: new Uint8Array(d.menages),
        params: new Uint8Array(d.params),
        territoires: new Uint8Array(d.territoires),
      });
      await b.client.fournirDonnees(brutes(donnees));
      const partie = await b.jouerPartieReference(b.client, ref);
      const sauvegarde = [...(await b.client.sauver())];
      // Session complète avec les réglages du profil détecté (Workers réels).
      const reglages = b.reglagesProfil(b.profil);
      const k =
        reglages.workersPrevision === "auto"
          ? b.nombreWorkersPrevision(navigator.hardwareConcurrency)
          : reglages.workersPrevision;
      const session = await b.ouvrirPartie(
        { graine: "0000-01ZB" },
        { baseDonnees: null, donnees: brutes(ensemble), workersPrevision: k, horizonsDeFond: reglages.horizonsDeFond },
      );
      await session.preparation;
      const base = { nature: "Base", changements: [] } as const;
      const ans3 = JSON.stringify(await session.prevoir(base, "Ans3"));
      const ans10 = JSON.stringify(await session.prevoir(base, "Ans10"));
      const mois = await session.passerMois();
      await session.fermer();
      return { profil: b.profil, k, empreintes: partie.empreintes, sauvegarde, ans3, ans10, mois: mois.empreinte };
    },
    { ref: reference, donnees: fixtures, ensemble: avecEnsemble },
  );
}

test("même empreinte, même sauvegarde et même prévision en profil mobile et en profil large", async ({
  browser,
  browserName,
  page,
}) => {
  test.setTimeout(240_000);
  let bureau: BrowserContext | null = null;
  try {
    const mobile = await jouer(page);
    // Contexte de bureau explicite : sans cela, le contexte hériterait des options du projet (téléphone émulé).
    const ordinateur = browserName === "webkit" ? devices["Desktop Safari"] : devices["Desktop Chrome"];
    bureau = await browser.newContext({
      viewport: ordinateur.viewport,
      userAgent: ordinateur.userAgent,
      deviceScaleFactor: ordinateur.deviceScaleFactor,
      isMobile: false,
      hasTouch: false,
    });
    const pageBureau = await bureau.newPage();
    await ralentir(pageBureau, 1, false);
    const large = await jouer(pageBureau);

    expect(mobile.profil).toBe("mobile");
    expect(large.profil).toBe("large");
    expect(mobile.k).toBe(2);
    expect(mobile.empreintes).toEqual(reference.empreintes);
    expect(large.empreintes).toEqual(reference.empreintes);
    expect(mobile.sauvegarde).toEqual(large.sauvegarde);
    expect(mobile.ans3).toBe(large.ans3);
    expect(mobile.ans10).toBe(large.ans10);
    expect(mobile.mois).toBe(large.mois);
    expect(JSON.parse(mobile.ans3)).toHaveProperty("membres", 30);
  } finally {
    await bureau?.close();
  }
});
