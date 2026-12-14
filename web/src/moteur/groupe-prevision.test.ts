// Groupe de Workers de prévision sur un module factice (sans WASM) : ordre des membres, file dynamique,
// annulation, priorité, perte d'un Worker, contrôles de cohérence. Le calcul réel est testé dans
// `prevision-wasm.test.ts`.

import { describe, expect, it } from "vitest";
import { canalMemoire } from "./canal-memoire";
import type { ModulePrevision } from "./executeur";
import { ExecuteurPrevision } from "./executeur-prevision";
import type { ProgressionMembre } from "./groupe-prevision";
import { ClientPrevision, GroupePrevision, nombreWorkersPrevision } from "./groupe-prevision";
import type { RequetePrevision } from "./messages";
import { erreurDe, generateur } from "./outils-test";
import type { Canal } from "./rpc";
import type { ContextePrevision, Lot } from "./types";
import { LOT_BASE } from "./types";

const LOT: Lot = { nature: "TexteOrdinaire", changements: [{ id: "fiscal.ir.bareme.tranche_2.taux", valeur: 0.12 }] };

/** Module factice : le « résultat » du membre m est l'octet m suivi d'un octet propre au contexte. */
function moduleFactice(appels: number[] = [], options: { echec?: number } = {}): ModulePrevision {
  return {
    prevoirMembre: (contexte, m) => {
      appels.push(m);
      if (m === options.echec) throw new Error("CALCUL_NUMERIQUE: membre en échec");
      return new Uint8Array([m, contexte[0] ?? 0]);
    },
    resumeMembre: (o) =>
      JSON.stringify({ m: o[0], empreinte_contexte: `c${String(o[1])}`, empreinte_lot: "l", horizon: "Ans3" }),
    versionMoteur: () => "0.0.0-factice",
  };
}

function contexte(n: number, membres: number): ContextePrevision {
  return { octets: new Uint8Array([n]), empreinte: `c${String(n)}`, membres };
}

function groupe(k: number, module: ModulePrevision, graineOrdre = 7): GroupePrevision {
  const tirer = generateur(graineOrdre);
  const clients: ClientPrevision[] = [];
  for (let i = 0; i < k; i++) {
    clients.push(new ClientPrevision(canalMemoire(new ExecuteurPrevision(module), { retard: () => tirer() % 5 })));
  }
  return new GroupePrevision(clients);
}

describe("nombre de Workers de prévision (ADR 0003-A4a, point 18)", () => {
  it.each([
    [undefined, 2],
    [1, 2],
    [4, 2],
    [5, 2],
    [6, 3],
    [8, 4],
    [16, 4],
    [64, 4],
  ])("%s processeurs : K = %s", (n, k) => {
    expect(nombreWorkersPrevision(n)).toBe(k);
  });
});

describe("groupe de prévision", () => {
  it.each([1, 2, 4])("remet les membres dans l'ordre 1 à M quel que soit l'ordre d'arrivée (K = %s)", async (k) => {
    const g = groupe(k, moduleFactice(), 11 * k);
    await g.diffuserContexte(contexte(3, 30));
    const progression: ProgressionMembre[] = [];
    const membres = await g.calculer(LOT, "Ans3", { surMembre: (p) => progression.push(p) }).resultat;
    expect(membres.map((o) => o[0])).toEqual(Array.from({ length: 30 }, (_, i) => i + 1));
    expect(membres.every((o) => o[1] === 3)).toBe(true);
    expect(progression.map((p) => p.recus)).toEqual(Array.from({ length: 30 }, (_, i) => i + 1));
    expect(progression.every((p) => p.total === 30)).toBe(true);
    expect(new Set(progression.map((p) => p.m)).size).toBe(30);
    await g.fermer();
  });

  it("distribue un membre à la fois par Worker (file dynamique)", async () => {
    const appels: number[] = [];
    const g = groupe(2, moduleFactice(appels));
    await g.diffuserContexte(contexte(1, 10));
    await g.calculer(LOT, "Ans3").resultat;
    expect([...appels].sort((a, b) => a - b)).toEqual(Array.from({ length: 10 }, (_, i) => i + 1));
  });

  it("retire les membres pas encore commencés d'une tâche annulée", async () => {
    const appels: number[] = [];
    const g = groupe(2, moduleFactice(appels));
    await g.diffuserContexte(contexte(1, 30));
    const tache = g.calculer(LOT, "Ans3");
    tache.annuler("brouillon modifié");
    expect((await erreurDe(tache.resultat)).code).toBe("PREVISION_ANNULEE");
    // Laisse finir les membres déjà commencés.
    await g.calculer(LOT_BASE, "Ans3").resultat;
    const avantBase = appels.length - 30;
    expect(avantBase).toBeLessThanOrEqual(2);
  });

  it("sert les tâches interactives avant les tâches de fond", async () => {
    const appels: number[] = [];
    const g = groupe(1, moduleFactice(appels));
    await g.diffuserContexte(contexte(1, 5));
    const ordre: string[] = [];
    const fond = g.calculer(LOT_BASE, "Ans3", { priorite: "fond", surMembre: () => ordre.push("fond") });
    const interactive = g.calculer(LOT, "Ans3", { priorite: "interactive", surMembre: () => ordre.push("interactive") });
    await Promise.all([fond.resultat, interactive.resultat]);
    // Le premier membre de la tâche de fond était déjà parti ; ensuite l'interactive passe devant.
    expect(ordre.slice(0, 6)).toEqual(["fond", "interactive", "interactive", "interactive", "interactive", "interactive"]);
  });

  it("annule les tâches d'un contexte périmé à la diffusion d'un nouveau contexte", async () => {
    const g = groupe(2, moduleFactice());
    await g.diffuserContexte(contexte(1, 30));
    const ancienne = g.calculer(LOT, "Ans3");
    await g.diffuserContexte(contexte(2, 30));
    expect((await erreurDe(ancienne.resultat)).code).toBe("PREVISION_ANNULEE");
    const membres = await g.calculer(LOT, "Ans3").resultat;
    expect(membres.every((o) => o[1] === 2)).toBe(true);
  });

  it("refuse une prévision sans contexte diffusé", () => {
    const g = groupe(1, moduleFactice());
    expect(() => g.calculer(LOT, "Ans3")).toThrow(/PREVISION_INCOHERENTE/);
  });

  it("rend une liste vide pour un ensemble vide (le moteur refusera l'intégration)", async () => {
    const g = groupe(2, moduleFactice());
    await g.diffuserContexte(contexte(1, 0));
    expect(await g.calculer(LOT, "Ans3").resultat).toEqual([]);
  });

  it("relaie l'erreur d'un membre et arrête la tâche", async () => {
    const g = groupe(2, moduleFactice([], { echec: 4 }));
    await g.diffuserContexte(contexte(1, 10));
    expect((await erreurDe(g.calculer(LOT, "Ans3").resultat)).code).toBe("CALCUL_NUMERIQUE");
  });

  it("refuse un résumé qui ne correspond pas au membre demandé", async () => {
    const module = moduleFactice();
    const faux: ModulePrevision = { ...module, resumeMembre: (o) => module.resumeMembre(new Uint8Array([99, o[1] ?? 0])) };
    const g = groupe(1, faux);
    await g.diffuserContexte(contexte(1, 3));
    expect((await erreurDe(g.calculer(LOT, "Ans3").resultat)).code).toBe("PREVISION_INCOHERENTE");
  });

  it("redonne à un autre Worker le membre d'un Worker tombé", async () => {
    let panne: ((detail: string) => void) | null = null;
    // Worker qui ne répond jamais aux prévisions et tombe en panne au premier membre.
    const enPanne: Canal<RequetePrevision> = {
      envoyer: (r) => {
        if (r.type === "prevoirMembre") setTimeout(() => panne?.("Worker en erreur : boum"), 0);
      },
      ecouter: (_surReponse, surPanne) => {
        panne = surPanne;
      },
      fermer: () => undefined,
    };
    const sain = new ClientPrevision(canalMemoire(new ExecuteurPrevision(moduleFactice())));
    const g = new GroupePrevision([new ClientPrevision(enPanne), sain]);
    // Le Worker en panne n'accuse pas réception du contexte : la diffusion n'est pas attendue (chaque Worker traite
    // ses messages dans l'ordre, le sain a donc le contexte avant son premier membre).
    void g.diffuserContexte(contexte(1, 8)).catch(() => undefined);
    const membres = await g.calculer(LOT, "Ans3").resultat;
    expect(membres.map((o) => o[0])).toEqual([1, 2, 3, 4, 5, 6, 7, 8]);
    expect(g.taille).toBe(1);
  });

  it("échoue en MOTEUR_INDISPONIBLE si tous les Workers tombent", async () => {
    const pannes: ((detail: string) => void)[] = [];
    const canal = (): Canal<RequetePrevision> => ({
      envoyer: (r) => {
        if (r.type === "prevoirMembre") {
          setTimeout(() => {
            for (const p of pannes) p("boum");
          }, 0);
        }
      },
      ecouter: (_r, surPanne) => {
        pannes.push(surPanne);
      },
      fermer: () => undefined,
    });
    const g = new GroupePrevision([new ClientPrevision(canal()), new ClientPrevision(canal())]);
    void g.diffuserContexte(contexte(1, 4)).catch(() => undefined);
    expect((await erreurDe(g.calculer(LOT, "Ans3").resultat)).code).toBe("MOTEUR_INDISPONIBLE");
    expect(g.disponible).toBe(false);
  });

  it("refuse dans le Worker une requête sur un contexte qu'il ne tient pas", async () => {
    const client = new ClientPrevision(canalMemoire(new ExecuteurPrevision(moduleFactice())));
    expect((await erreurDe(client.prevoirMembre("c9", 1, LOT, "Ans3"))).code).toBe("PREVISION_INCOHERENTE");
    expect(await client.pret).toEqual({ versionMoteur: "0.0.0-factice" });
  });
});
