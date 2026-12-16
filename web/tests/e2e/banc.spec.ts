// Banc de déterminisme multi-hôtes (qa, T16), hôtes navigateurs (Chromium, Firefox, WebKit) : le Worker réel joue le
// protocole de `tests/determinisme/banc_j0.json` sur le paquet de jeu servi par le serveur de prévisualisation et
// retrouve, au bit près, la section `attendu` produite en natif. Aucun appel réseau hors de ce serveur local.

import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";
import type { Page } from "@playwright/test";
import type { Banc } from "../../src/banc/banc";
import type { PartieReference } from "../../src/banc/reference";

const racine = (chemin: string): URL => new URL(`../../../${chemin}`, import.meta.url);
type Chemins = Record<"menages" | "params" | "territoires", string>;
const banc = JSON.parse(readFileSync(racine("tests/determinisme/banc_j0.json"), "utf8")) as Banc & {
  donnees: Chemins;
  donnees_autre_paquet: Chemins;
};
const reference = JSON.parse(readFileSync(racine("engine/tests/reference/partie_j0.json"), "utf8")) as PartieReference;
const octets = (chemins: Chemins): Record<keyof Chemins, number[]> => ({
  menages: [...readFileSync(racine(chemins.menages))],
  params: [...readFileSync(racine(chemins.params))],
  territoires: [...readFileSync(racine(chemins.territoires))],
});
const autrePaquet = octets(banc.donnees_autre_paquet);

async function ouvrirBanc(page: Page): Promise<void> {
  await page.goto("/banc.html");
  await expect(page.locator("#etat")).toHaveText("prêt");
}

test("le Worker joue le banc sur le paquet de jeu réel et retrouve le résultat attendu", async ({ page }) => {
  test.setTimeout(120_000);
  await ouvrirBanc(page);
  const { resultat, reprises } = await page.evaluate(
    async ({ protocole, autres }) => {
      const b = window.bancMoteur;
      if (!b) throw new Error("banc absent");
      // Paquet de jeu tel que servi à l'interface (publicDir = data/jeu), lu sur le serveur local.
      const lire = async (nom: string): Promise<Uint8Array> => {
        const r = await fetch(`/${nom}.json`);
        if (!r.ok) throw new Error(`${nom}.json : HTTP ${String(r.status)}`);
        return new Uint8Array(await r.arrayBuffer());
      };
      const donnees = { menages: await lire("menages"), params: await lire("params"), territoires: await lire("territoires") };
      const autresDonnees = {
        menages: new Uint8Array(autres.menages),
        params: new Uint8Array(autres.params),
        territoires: new Uint8Array(autres.territoires),
      };
      return b.jouerBanc(b.client, protocole, donnees, autresDonnees);
    },
    { protocole: banc, autres: autrePaquet },
  );

  expect(Object.keys(resultat).sort()).toEqual(Object.keys(banc.attendu).sort());
  for (const cle of Object.keys(banc.attendu) as (keyof typeof banc.attendu)[]) {
    expect(resultat[cle], cle).toEqual(banc.attendu[cle]);
  }
  const attendues = [...banc.attendu.empreintes, banc.attendu.empreinte_suite];
  for (const [cas, liste] of Object.entries(reprises)) expect(liste, cas).toEqual(attendues);
  expect(Object.keys(reprises)).toHaveLength(4);
});

test("les sauvegardes gelées : v2 (natif) se charge et se rejoue, le navigateur écrit les mêmes octets, v1 est refusée", async ({
  page,
}) => {
  // ADR 0003-A4a, point 15 : aucune migration avant la bêta ; la référence de la version courante se charge, chaque
  // référence plus ancienne est refusée par VERSION_INCOMPATIBLE.
  await ouvrirBanc(page);
  const fixtures = octets({
    menages: "engine/tests/fixtures/menages.json",
    params: "engine/tests/fixtures/params.json",
    territoires: "engine/tests/fixtures/territoires.json",
  });
  const v1 = [...readFileSync(racine("engine/tests/sauvegardes/partie_j0_v1.sav"))];
  const v2 = [...readFileSync(racine("engine/tests/sauvegardes/partie_j0_v2.sav"))];
  const r = await page.evaluate(
    async ({ donnees, ref, sav1, sav2 }) => {
      const b = window.bancMoteur;
      if (!b) throw new Error("banc absent");
      const code = async (p: Promise<unknown>): Promise<string> => {
        try {
          await p;
          return "OK";
        } catch (e) {
          return (e as { code: string }).code;
        }
      };
      await b.client.fournirDonnees({
        menages: new Uint8Array(donnees.menages),
        params: new Uint8Array(donnees.params),
        territoires: new Uint8Array(donnees.territoires),
      });
      await b.client.rejouer(new Uint8Array(sav2));
      const rejouees = await b.client.empreintes();
      await b.client.charger(new Uint8Array(sav2));
      const chargees = await b.client.empreintes();
      await b.jouerPartieReference(b.client, ref);
      const ecrite = [...(await b.client.sauver())];
      return {
        rejouees,
        chargees,
        ecrite,
        v1Charger: await code(b.client.charger(new Uint8Array(sav1))),
        v1Rejouer: await code(b.client.rejouer(new Uint8Array(sav1))),
      };
    },
    { donnees: fixtures, ref: reference, sav1: v1, sav2: v2 },
  );
  expect(r.rejouees).toEqual(reference.empreintes);
  expect(r.chargees).toEqual(reference.empreintes);
  expect(r.ecrite).toEqual(v2);
  expect(r.v1Charger).toBe("VERSION_INCOMPATIBLE");
  expect(r.v1Rejouer).toBe("VERSION_INCOMPATIBLE");
});
