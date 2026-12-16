import { describe, expect, it } from "vitest";
import { bulleAffichable, type ContexteBulle } from "./guide";

const libre: ContexteBulle = { moisDeJeu: 3, moment: false, pauseDecision: false, previsionEnCours: false, guideCoupe: false };

describe("bulles du guide", () => {
  it("paraissent aux mois 1 à 7, hors moment, pause de décision, prévision en cours et guide coupé", () => {
    expect(bulleAffichable(libre)).toBe(true);
    expect(bulleAffichable({ ...libre, moisDeJeu: 7 })).toBe(true);
    expect(bulleAffichable({ ...libre, moisDeJeu: 8 })).toBe(false);
    expect(bulleAffichable({ ...libre, moment: true })).toBe(false);
    expect(bulleAffichable({ ...libre, pauseDecision: true })).toBe(false);
    expect(bulleAffichable({ ...libre, previsionEnCours: true })).toBe(false);
    expect(bulleAffichable({ ...libre, guideCoupe: true })).toBe(false);
  });
});
