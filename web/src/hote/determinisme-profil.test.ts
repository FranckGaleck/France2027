// Le profil ne change aucun résultat (ADR 0010, points 1.1, 1.4 et 1.5 ; critère de J1-DIF-1) : une même partie
// ouverte avec les réglages du profil `mobile` (K = 2, `Ans10` à la demande) et ceux du profil `large` (K de la
// formule de l'ADR 0003 pour 8 processeurs, soit 4, et tout préparé en fond) donne la même empreinte et la même
// prévision, au caractère près. Module WASM réel sous Node ; sauté s'il n'est pas construit, sauf avec
// F2027_EXIGER_MOTEUR=1 (le test de présence est dans `moteur/integration.test.ts`).

import { beforeAll, describe, expect, it } from "vitest";
import type { ModuleMoteur } from "../moteur/executeur";
import { nombreWorkersPrevision } from "../moteur/groupe-prevision";
import { chargerModule, clientMoteur, FIXTURES_ENSEMBLE, groupeEnMemoire, moteurConstruit } from "../moteur/outils-test";
import { SessionPartie } from "../moteur/session";
import type { Horizon, Lot } from "../moteur/types";
import { LOT_BASE } from "../moteur/types";
import type { Profil } from "./hote";
import { reglagesProfil } from "./profil";

const GRAINE = "0000-01ZB";
const PROCESSEURS_LARGE = 8;
const BAISSE: Lot = { nature: "TexteOrdinaire", changements: [{ id: "fiscal.ir.bareme.tranche_2.taux", valeur: 0.1 }] };

describe.runIf(moteurConstruit)("même résultat en profil mobile et en profil large (WASM réel)", () => {
  const modules: ModuleMoteur[] = [];

  beforeAll(async () => {
    for (let i = 1; i <= 4; i++) modules.push(await chargerModule(`profil-${String(i)}`));
  });

  function k(profil: Profil): number {
    const w = reglagesProfil(profil).workersPrevision;
    return w === "auto" ? nombreWorkersPrevision(PROCESSEURS_LARGE) : w;
  }

  async function ouvrir(profil: Profil): Promise<SessionPartie> {
    const moteur = await clientMoteur(await chargerModule(`moteur-${profil}`), FIXTURES_ENSEMBLE);
    const groupe = groupeEnMemoire(modules.slice(0, k(profil)), profil === "mobile" ? 11 : 29);
    return SessionPartie.ouvrir(moteur, groupe, { graine: GRAINE }, undefined, {
      horizonsDeFond: reglagesProfil(profil).horizonsDeFond,
    });
  }

  it("K = 2 sur mobile, K de la formule de l'ADR 0003 sur large", () => {
    expect(k("mobile")).toBe(2);
    expect(k("large")).toBe(4);
  });

  it("même empreinte et même prévision, Ans10 à la demande seulement sur mobile", async () => {
    const mobile = await ouvrir("mobile");
    const large = await ouvrir("large");
    expect(mobile.info.empreinte).toBe(large.info.empreinte);

    for (const mois of [0, 1]) {
      if (mois === 1) {
        for (const s of [mobile, large]) await s.deposer(BAISSE);
        const [a, b] = await Promise.all([mobile.passerMois(), large.passerMois()]);
        expect(a.empreinte).toBe(b.empreinte);
        expect(JSON.stringify(a.vue)).toBe(JSON.stringify(b.vue));
      }
      await Promise.all([mobile.preparation, large.preparation]);
      // Ordre des calculs (point 1.5) : la projection à 10 ans n'est jamais préparée d'avance sur mobile.
      const plan = await large.moteur.previsionsAPreparer();
      const horizons = new Set<Horizon>(plan.map((p) => p.horizon));
      expect(horizons.has("Ans10")).toBe(true);
      expect(await mobile.moteur.previsionEnCache(LOT_BASE, "Ans10")).toBeNull();
      expect(await large.moteur.previsionEnCache(LOT_BASE, "Ans10")).not.toBeNull();
      expect(await mobile.moteur.previsionEnCache(LOT_BASE, "Ans3")).not.toBeNull();
      for (const [lot, horizon] of [
        [LOT_BASE, "Ans3"],
        [LOT_BASE, "Ans10"],
        [BAISSE, "Ans3"],
      ] as const) {
        const [pm, pl] = await Promise.all([mobile.prevoir(lot, horizon), large.prevoir(lot, horizon)]);
        expect(JSON.stringify(pm), `mois ${String(mois)}, ${horizon}`).toBe(JSON.stringify(pl));
        expect(pm.membres).toBe(30);
      }
    }
    const [sm, sl] = await Promise.all([mobile.sauver(), large.sauver()]);
    expect(sm).toEqual(sl);
    await Promise.all([mobile.fermer(), large.fermer()]);
  });
}, 120_000);
