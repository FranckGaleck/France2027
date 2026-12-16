// Semaine ISO de la date UTC (ADR 0010, point 4.2) : vecteurs de l'ADR et comparaison jour par jour avec une
// définition directe, sur 1990-2100 (les tests peuvent lire Date ; le module, non).

import { describe, expect, it } from "vitest";
import { semaineIsoDepuisMs } from "./semaine";

const JOUR = 86_400_000;

describe("semaine ISO 8601 de la date UTC", () => {
  it.each([
    ["2026-12-28", "2026-W53"],
    ["2026-12-31", "2026-W53"],
    ["2027-01-01", "2026-W53"],
    ["2027-01-03", "2026-W53"],
    ["2027-01-04", "2027-W01"],
    ["2027-05-10", "2027-W19"],
    ["2027-06-14", "2027-W24"],
  ])("%s → %s (vecteurs de l'ADR 0010)", (date, semaine) => {
    const debut = Date.parse(`${date}T00:00:00Z`);
    expect(semaineIsoDepuisMs(debut)).toBe(semaine);
    expect(semaineIsoDepuisMs(debut + JOUR - 1)).toBe(semaine);
  });

  it("suit l'heure UTC, pas l'heure locale", () => {
    // Dimanche 3 janvier 2027 à 23 h 30 UTC (déjà lundi à Paris) : encore 2026-W53.
    expect(semaineIsoDepuisMs(Date.parse("2027-01-03T23:30:00Z"))).toBe("2026-W53");
    expect(semaineIsoDepuisMs(Date.parse("2027-01-04T00:00:00Z"))).toBe("2027-W01");
  });

  it("égale la définition directe chaque jour de 1990 à 2100", () => {
    const reference = (ms: number): string => {
      const d = new Date(ms);
      const jourIso = ((d.getUTCDay() + 6) % 7) + 1;
      const jeudi = new Date(ms + (4 - jourIso) * JOUR);
      const annee = jeudi.getUTCFullYear();
      const semaine = Math.floor((jeudi.getTime() - Date.UTC(annee, 0, 1)) / (7 * JOUR)) + 1;
      return `${String(annee)}-W${String(semaine).padStart(2, "0")}`;
    };
    const fin = Date.UTC(2100, 11, 31);
    let ecarts = 0;
    for (let ms = Date.UTC(1990, 0, 1) + 12 * 3_600_000; ms <= fin; ms += JOUR) {
      if (semaineIsoDepuisMs(ms) !== reference(ms)) ecarts++;
    }
    expect(ecarts).toBe(0);
  });

  it("refuse un instant invalide", () => {
    expect(() => semaineIsoDepuisMs(Number.NaN)).toThrow(RangeError);
  });
});
