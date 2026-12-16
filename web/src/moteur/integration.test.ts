// Intégration Node : le vrai module WASM (chargé par `initSync`) derrière l'exécuteur du Worker et le client, sur
// les fixtures du moteur ; on retrouve les empreintes de `engine/tests/reference/partie_j0.json`.
//
// Le module doit avoir été construit (`make wasm`). S'il manque, les tests sont sautés, sauf avec
// F2027_EXIGER_MOTEUR=1 (CI) où ils échouent, comme pour pytest (ADR 0003, D13).

import { existsSync, readFileSync } from "node:fs";
import { beforeAll, describe, expect, it } from "vitest";
import type { PartieReference } from "../banc/reference";
import { jouerPartieReference } from "../banc/reference";
import { canalMemoire } from "./canal-memoire";
import { ClientMoteur } from "./client";
import { ErreurMoteur } from "./erreurs";
import type { ModuleMoteur } from "./executeur";
import { ExecuteurMoteur } from "./executeur";
import type { DonneesBrutes } from "./types";

const urlWasm = new URL("./pkg/moteur_bg.wasm", import.meta.url);
const urlGlue = new URL("./pkg/moteur.js", import.meta.url);
const moteurConstruit = existsSync(urlWasm) && existsSync(urlGlue);
const exiger = process.env["F2027_EXIGER_MOTEUR"] === "1";

const engine = (chemin: string): URL => new URL(`../../../engine/${chemin}`, import.meta.url);
const lire = (chemin: string): Uint8Array => new Uint8Array(readFileSync(engine(chemin)));

const reference = JSON.parse(readFileSync(engine("tests/reference/partie_j0.json"), "utf8")) as PartieReference;
const fixtures: DonneesBrutes = {
  menages: lire("tests/fixtures/menages.json"),
  params: lire("tests/fixtures/params.json"),
  territoires: lire("tests/fixtures/territoires.json"),
};

async function erreurDe(p: Promise<unknown>): Promise<ErreurMoteur> {
  try {
    await p;
  } catch (e) {
    if (e instanceof ErreurMoteur) return e;
    throw e;
  }
  throw new Error("aucune erreur levée");
}

describe("module WASM construit", () => {
  it.runIf(exiger)("est présent (F2027_EXIGER_MOTEUR=1)", () => {
    expect(moteurConstruit, "web/src/moteur/pkg absent : lancer `make wasm`").toBe(true);
  });
});

describe.runIf(moteurConstruit)("pont du moteur sur le WASM réel (Node)", () => {
  let module: ModuleMoteur;
  let client: ClientMoteur;

  beforeAll(async () => {
    const pkg = (await import(/* @vite-ignore */ urlGlue.href)) as ModuleMoteur & {
      initSync: (o: { module: Uint8Array }) => unknown;
    };
    pkg.initSync({ module: new Uint8Array(readFileSync(urlWasm)) });
    module = pkg;
    client = new ClientMoteur(canalMemoire(new ExecuteurMoteur(module, () => Promise.reject(new Error("pas de réseau")))), {
      baseDonnees: null,
    });
    await client.fournirDonnees(fixtures);
  });

  it("retrouve les empreintes de la partie de référence", async () => {
    const r = await jouerPartieReference(client, reference);
    expect(r.info.graine).toBe(reference.graine);
    expect(r.info.mois).toBe(reference.mois_final);
    expect(r.info.empreinteDonnees).toBe(reference.empreinte_donnees);
    const enTete = JSON.parse(new TextDecoder().decode(fixtures.menages)) as { millesime: number };
    expect(r.info.millesimeDonnees).toBe(enTete.millesime);
    expect(r.info.millesimeDonnees).toBe(2024);
    expect(r.journal.length).toBeGreaterThan(0);
    // Journal v2 (ADR 0003-A4a, point 15) : chaque ligne porte en plus le prix payé.
    expect(r.journal.map(({ mois, commande }) => ({ mois, commande }))).toEqual(reference.journal);
    for (const ligne of r.journal) expect(ligne).toHaveProperty("prix.complet", true);
    expect(r.empreintes).toEqual(reference.empreintes);
    expect(await client.empreinte()).toBe(reference.empreintes.at(-1));
  });

  it("retrouve l'empreinte du banc libm", async () => {
    const banc = await client.bancLibm();
    expect(banc.empreinte).toBe(reference.banc_libm.empreinte);
    expect(banc.sorties.length).toBe(5 * 4096);
  });

  it("sauve, charge et rejoue à l'identique", async () => {
    await jouerPartieReference(client, reference);
    const sauvegarde = await client.sauver();
    const final = await client.empreinte();
    expect((await client.charger(sauvegarde)).empreinte).toBe(final);
    expect((await client.rejouer(sauvegarde)).empreinte).toBe(final);
  });

  it("refuse la sauvegarde conservée du format 1 (ADR 0003-A4a, point 15 : aucune migration)", async () => {
    const v1 = lire("tests/sauvegardes/partie_j0_v1.sav");
    expect((await erreurDe(client.rejouer(v1))).code).toBe("VERSION_INCOMPATIBLE");
    expect((await erreurDe(client.charger(v1))).code).toBe("VERSION_INCOMPATIBLE");
  });

  it("donne les agrégats dans l'ordre de territoires.json", async () => {
    await client.creerPartie(reference.graine);
    const territoires = JSON.parse(new TextDecoder().decode(fixtures.territoires)) as { territoires: { id: string }[] };
    const agregats = await client.agregatsTerritoires();
    expect(agregats.map((a) => a.id)).toEqual(territoires.territoires.map((t) => t.id));
    const national = await client.agregatNational();
    expect(national.foyers_synthetiques).toBe(agregats.reduce((s, a) => s + a.foyers_synthetiques, 0));
    const foyers = await client.sortiesFoyers();
    expect(foyers.id.length).toBe(national.foyers_synthetiques);
  });

  it("relaie les erreurs du moteur avec leur code", async () => {
    expect((await erreurDe(client.normaliserGraine("!!"))).code).toBe("GRAINE_INVALIDE");
    expect((await erreurDe(client.creerPartie("0000-00!0"))).code).toBe("GRAINE_INVALIDE");
    await client.creerPartie(reference.graine);
    const inconnu = await erreurDe(client.appliquer({ type: "FixerParametreLegal", id: "inconnu.x", valeur: 1 }));
    expect(inconnu.code).toBe("PARAMETRE_INCONNU");
    expect((await erreurDe(client.rejouer(new Uint8Array([1, 2, 3])))).code).toBe("SAUVEGARDE_INVALIDE");
    expect(await client.normaliserGraine(" 0000-01zb ")).toBe("0000-01ZB");
  });

  it("refuse une sauvegarde sur un autre paquet (PAQUET_DIFFERENT)", async () => {
    await jouerPartieReference(client, reference);
    const sauvegarde = await client.sauver();
    const menages = JSON.parse(new TextDecoder().decode(fixtures.menages)) as { menages: { poids: number[] } };
    menages.menages.poids[0] = 813.5;
    const autresMenages = new TextEncoder().encode(JSON.stringify(menages));
    const autreClient = new ClientMoteur(canalMemoire(new ExecuteurMoteur(module, () => Promise.reject(new Error("x")))));
    await autreClient.fournirDonnees({ ...fixtures, menages: autresMenages });
    expect((await erreurDe(autreClient.charger(sauvegarde))).code).toBe("PAQUET_DIFFERENT");
    await autreClient.fermer();
  });
});
