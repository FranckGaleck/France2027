import { describe, expect, it } from "vitest";
import {
  ecrireMoisAnnee,
  ecrirePart,
  ecrireSigne,
  ecrireTrimestre,
  graineNumerique,
  indiceVariante,
  MOINS,
  moisDuJeu,
} from "./format";

const cal = { depart_annee: 2027, depart_mois: 6 };

describe("mise en forme", () => {
  it("écrit les signes de façon symétrique, moins typographique", () => {
    expect(ecrireSigne(0.4, 1)).toBe("+0,4");
    expect(ecrireSigne(-0.4, 1)).toBe(`${MOINS}0,4`);
    expect(ecrireSigne(-0.04, 1)).toBe("0,0");
    expect(ecrirePart(0.072)).toBe("7,2 %");
    expect(ecrirePart(-0.003, true)).toBe(`${MOINS}0,3 %`);
  });

  it("convertit l'indice de mois en mois civil du calendrier de la partie", () => {
    expect(moisDuJeu(0, cal)).toEqual({ annee: 2027, mois: 6 });
    expect(moisDuJeu(11, cal)).toEqual({ annee: 2028, mois: 5 });
    expect(ecrireMoisAnnee(5, cal)).toBe("novembre 2027");
    expect(ecrireTrimestre({ annee: 2027, trimestre: 3 })).toBe("3e trimestre 2027");
    expect(ecrireTrimestre({ annee: 2028, trimestre: 1 }, true)).toBe("1er trim. 2028");
  });

  it("choisit une variante sans aléa, depuis la graine et le nombre de commandes", () => {
    expect(graineNumerique("0000-0001")).toBe(1);
    expect(graineNumerique("0000-0010")).toBe(32);
    expect(indiceVariante("0000-0001", 0, 2)).toBe(1);
    expect(indiceVariante("0000-0001", 1, 2)).toBe(0);
    expect(indiceVariante("ZZZZ-ZZZZ", 7, 3)).toBe(indiceVariante("zzzz zzzz".replace(" ", "-"), 7, 3));
    expect(() => graineNumerique("0000-000U")).toThrow();
  });
});
