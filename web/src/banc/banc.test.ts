// Banc de déterminisme multi-hôtes (qa, T16), hôte WASM sous Node : le vrai module (chargé par `initSync`) derrière
// l'exécuteur du Worker et le client, sur le paquet de jeu réel ; même résultat que `tests/determinisme/banc_j0.json`.
// Module absent : tests sautés, sauf avec F2027_EXIGER_MOTEUR=1 (le test d'intégration du pont échoue alors).

import { existsSync, readFileSync } from "node:fs";
import { beforeAll, describe, expect, it } from "vitest";
import { canalMemoire } from "../moteur/canal-memoire";
import { ClientMoteur } from "../moteur/client";
import type { ModuleMoteur } from "../moteur/executeur";
import { ExecuteurMoteur } from "../moteur/executeur";
import type { DonneesBrutes } from "../moteur/types";
import type { Banc, Reprises, ResultatBanc } from "./banc";
import { jouerBanc } from "./banc";

const urlWasm = new URL("../moteur/pkg/moteur_bg.wasm", import.meta.url);
const urlGlue = new URL("../moteur/pkg/moteur.js", import.meta.url);
const moteurConstruit = existsSync(urlWasm) && existsSync(urlGlue);

const racine = (chemin: string): URL => new URL(`../../../${chemin}`, import.meta.url);
const banc = JSON.parse(readFileSync(racine("tests/determinisme/banc_j0.json"), "utf8")) as Banc & {
  donnees: Record<keyof DonneesBrutes, string>;
  donnees_autre_paquet: Record<keyof DonneesBrutes, string>;
};

function lirePaquet(chemins: Record<keyof DonneesBrutes, string>): DonneesBrutes {
  const lire = (c: string): Uint8Array => new Uint8Array(readFileSync(racine(c)));
  return { menages: lire(chemins.menages), params: lire(chemins.params), territoires: lire(chemins.territoires) };
}

describe.runIf(moteurConstruit)("banc de déterminisme, WASM sous Node", () => {
  let resultat: ResultatBanc;
  let reprises: Reprises;

  beforeAll(async () => {
    const pkg = (await import(/* @vite-ignore */ urlGlue.href)) as ModuleMoteur & {
      initSync: (o: { module: Uint8Array }) => unknown;
    };
    pkg.initSync({ module: new Uint8Array(readFileSync(urlWasm)) });
    const executeur = new ExecuteurMoteur(pkg, () => Promise.reject(new Error("pas de réseau dans les tests")));
    const client = new ClientMoteur(canalMemoire(executeur), { baseDonnees: null });
    ({ resultat, reprises } = await jouerBanc(client, banc, lirePaquet(banc.donnees), lirePaquet(banc.donnees_autre_paquet)));
    await client.fermer();
  }, 120_000);

  it("donne le résultat attendu au bit près (empreintes, journal, agrégats, refus typés)", () => {
    expect(Object.keys(resultat).sort()).toEqual(Object.keys(banc.attendu).sort());
    for (const cle of Object.keys(banc.attendu) as (keyof ResultatBanc)[]) {
      expect(resultat[cle], cle).toEqual(banc.attendu[cle]);
    }
  });

  it("sauver → charger ou rejouer → poursuivre retrouve la partie jouée", () => {
    const attendues = [...banc.attendu.empreintes, banc.attendu.empreinte_suite];
    expect(Object.keys(reprises).sort()).toEqual(
      ["charger_fin", "charger_intermediaire", "rejouer_fin", "rejouer_intermediaire"],
    );
    for (const [cas, liste] of Object.entries(reprises)) expect(liste, cas).toEqual(attendues);
  });
});
