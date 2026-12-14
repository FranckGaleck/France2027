import { describe, expect, it } from "vitest";
import { arrondi100, formaterFoyers, formaterRevenu, parserAgregats, sourceMoteur, type ResultatCalque, type SourceCalque } from "./calque";

// Valeurs FICTIVES, réservées aux tests : jamais affichées par l'application.
const AGREGATS_FICTIFS = JSON.stringify([
  { id: "FR1", foyers_synthetiques: 412, foyers_representes: 1.0, revenu_apres_ir_median_euros: 27123.4, ir_droits_simples_total_euros: 1 },
  { id: "FRK", foyers_synthetiques: 0, foyers_representes: 0, revenu_apres_ir_median_euros: null, ir_droits_simples_total_euros: 0 },
]);

/** Source de test : valeurs fictives, jamais utilisée hors des tests. */
export function sourceDeTest(): SourceCalque {
  return { lire: () => Promise.resolve<ResultatCalque>({ etat: "ok", valeurs: parserAgregats(AGREGATS_FICTIFS), millesime: 2024 }) };
}

const normaliser = (s: string): string => s.replace(/\s/g, " ");

describe("arrondi à 100 €", () => {
  it.each([
    [27123.4, 27100],
    [27149.99, 27100],
    [27150, 27200],
    [0, 0],
    [49.9, 0],
    [50, 100],
    [-27150, -27200],
  ])("%f -> %f", (entree, attendu) => {
    expect(arrondi100(entree)).toBe(attendu);
  });
});

describe("formatage", () => {
  it("revenu : arrondi, séparateur de milliers français, unité", () => {
    expect(normaliser(formaterRevenu(27123.4))).toBe("27 100 €/an");
    expect(normaliser(formaterRevenu(980))).toBe("1 000 €/an");
  });
  it("foyers synthétiques", () => {
    expect(normaliser(formaterFoyers(1234))).toBe("1 234 foyers synthétiques");
  });
});

describe("agrégats du moteur", () => {
  it("lit le contrat D12, médiane nulle comprise", () => {
    const m = parserAgregats(AGREGATS_FICTIFS);
    expect(m.get("FR1")).toEqual({ id: "FR1", foyersSynthetiques: 412, revenuApresIrMedianEuros: 27123.4 });
    expect(m.get("FRK")?.revenuApresIrMedianEuros).toBeNull();
  });
  it("refuse une forme inattendue", () => {
    expect(() => parserAgregats("{}")).toThrow();
    expect(() => parserAgregats('[{"id":1}]')).toThrow();
    expect(() => parserAgregats('[{"id":"A","foyers_synthetiques":1,"revenu_apres_ir_median_euros":"x"}]')).toThrow();
  });
});

describe("source du calque", () => {
  it("sans fournisseur : indisponible, pas de valeurs inventées", async () => {
    const r = await sourceMoteur({ fournisseur: null }).lire();
    expect(r.etat).toBe("indisponible");
  });
  it("fournisseur en échec : indisponible avec la raison", async () => {
    const r = await sourceMoteur({ fournisseur: () => Promise.reject(new Error("PAQUET_DIFFERENT: x")) }).lire();
    expect(r).toEqual({ etat: "indisponible", raison: "PAQUET_DIFFERENT: x" });
  });
  it("fournisseur valide : valeurs et millésime", async () => {
    const r = await sourceMoteur({ fournisseur: () => Promise.resolve({ agregats: AGREGATS_FICTIFS, millesime: 2024 }) }).lire();
    expect(r.etat).toBe("ok");
    if (r.etat === "ok") expect([r.valeurs.size, r.millesime]).toEqual([2, 2024]);
  });
  it("la source de test fournit des valeurs", async () => {
    expect((await sourceDeTest().lire()).etat).toBe("ok");
  });
});
