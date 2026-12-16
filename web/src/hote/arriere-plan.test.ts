import { describe, expect, it } from "vitest";
import type { DocumentVisibilite } from "./arriere-plan";
import { SauvegardeArrierePlan } from "./arriere-plan";

class FauxDocument implements DocumentVisibilite {
  visibilityState: DocumentVisibilityState = "visible";
  private ecouteurs = new Set<() => void>();
  addEventListener(_type: "visibilitychange", f: () => void): void {
    this.ecouteurs.add(f);
  }
  removeEventListener(_type: "visibilitychange", f: () => void): void {
    this.ecouteurs.delete(f);
  }
  passer(etat: DocumentVisibilityState): void {
    this.visibilityState = etat;
    for (const f of this.ecouteurs) f();
  }
}

const tours = (): Promise<void> => new Promise((r) => setTimeout(r, 0));

describe("sauvegarde au passage en arrière-plan (ADR 0010, point 1.5)", () => {
  it("ne sauvegarde que si des commandes ont été validées depuis la dernière sauvegarde", async () => {
    const doc = new FauxDocument();
    let sauvegardes = 0;
    const g = new SauvegardeArrierePlan(doc, () => (sauvegardes++, Promise.resolve()));
    doc.passer("hidden");
    await tours();
    expect(sauvegardes).toBe(0);
    doc.passer("visible");
    g.commandeValidee();
    doc.passer("visible");
    await tours();
    expect(sauvegardes).toBe(0);
    doc.passer("hidden");
    await tours();
    expect(sauvegardes).toBe(1);
    expect(g.enAttente).toBe(false);
    doc.passer("visible");
    doc.passer("hidden");
    await tours();
    expect(sauvegardes).toBe(1);
  });

  it("la sauvegarde mensuelle vide l'attente", async () => {
    const doc = new FauxDocument();
    let sauvegardes = 0;
    const g = new SauvegardeArrierePlan(doc, () => (sauvegardes++, Promise.resolve()));
    g.commandeValidee();
    g.sauvegardeEcrite();
    doc.passer("hidden");
    await tours();
    expect(sauvegardes).toBe(0);
  });

  it("un échec laisse les commandes en attente ; une seule écriture à la fois", async () => {
    const doc = new FauxDocument();
    const resolutions: ((ok: boolean) => void)[] = [];
    const g = new SauvegardeArrierePlan(
      doc,
      () =>
        new Promise<void>((res, rej) => {
          resolutions.push((ok) => {
            if (ok) res();
            else rej(new Error("écriture"));
          });
        }),
    );
    g.commandeValidee();
    doc.passer("hidden");
    doc.passer("visible");
    doc.passer("hidden");
    expect(resolutions).toHaveLength(1);
    resolutions[0]?.(false);
    await tours();
    expect(g.enAttente).toBe(true);
    doc.passer("hidden");
    expect(resolutions).toHaveLength(2);
    resolutions[1]?.(true);
    await tours();
    expect(g.enAttente).toBe(false);
  });

  it("arreter retire l'écouteur", async () => {
    const doc = new FauxDocument();
    let sauvegardes = 0;
    const g = new SauvegardeArrierePlan(doc, () => (sauvegardes++, Promise.resolve()));
    g.commandeValidee();
    g.arreter();
    doc.passer("hidden");
    await tours();
    expect(sauvegardes).toBe(0);
  });
});
