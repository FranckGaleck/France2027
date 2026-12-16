import { describe, expect, it } from "vitest";
import { textesProvisoires } from "../../ux/textes";
import {
  FIXTURE_CALENDRIER,
  FIXTURE_DEPUIS_LANCEMENT,
  FIXTURE_GRAINE,
  FIXTURE_REVELATION,
  FIXTURE_REVELATION_SANS_D9,
} from "../fixtures";
import type { RevelationA7 } from "../types-attendus";
import { type EntreeRevelation, modeleAxe, modeleRevelation } from "./modele";

const entree = (revelation: RevelationA7, autre: Partial<EntreeRevelation> = {}): EntreeRevelation => ({
  revelation,
  depuisLancement: FIXTURE_DEPUIS_LANCEMENT,
  calendrier: FIXTURE_CALENDRIER,
  graine: FIXTURE_GRAINE,
  commandes: 4,
  fin: { nature: "terme" },
  trait: "prudente",
  ...autre,
});

describe("modèle de la révélation (fixture : champs d'A7 et D9 pas encore publiés)", () => {
  const tx = textesProvisoires();

  it("reprend l'ordre du moteur et dit le quart en mots", () => {
    const m = modeleRevelation(entree(FIXTURE_REVELATION), tx);
    expect(m.parametres.map((p) => p.id)).toEqual(FIXTURE_REVELATION.parametres_determinants.map((p) => p.id));
    const p = m.parametres[0];
    expect(p?.quartMots).toBe("quart haut");
    expect(p?.texteQuart).toContain("quart haut");
    expect(p?.texteValeur).toContain("1,1");
    expect(p?.texteConseillers).toContain("0,8");
    expect(p?.avis).toHaveLength(30);
    expect(m.ecart).toContain("3e trimestre 2027");
    expect(m.manque?.position).toBe("hors de la bande prévue, au-dessous");
    expect(m.manque?.prevision).toContain("prévue en juillet");
    expect(m.autres).toHaveLength(1);
  });

  it("place tout sur l'axe entre 0 et 1, valeur comprise", () => {
    const p = FIXTURE_REVELATION.parametres_determinants[0];
    if (p === undefined) throw new Error("fixture");
    const axe = modeleAxe(p);
    for (const x of [axe.valeur, axe.mediane, ...axe.points.map((q) => q.x), ...axe.limites]) {
      expect(x).toBeGreaterThan(0);
      expect(x).toBeLessThan(1);
    }
    expect(axe.valeur).toBeGreaterThan(axe.mediane);
  });

  it("se replie sans les champs D9 : ni points, ni fourchette, ni prévision manquée", () => {
    const m = modeleRevelation(entree(FIXTURE_REVELATION_SANS_D9), tx);
    expect(m.parametres[0]?.axe.points).toEqual([]);
    expect(m.parametres[0]?.axe.bas).toBeNull();
    expect(m.manque).toBeNull();
    expect(m.ecart).toBeNull();
    expect(m.crochet).toContain("quart haut");
  });

  it("choisit le crochet et la clôture de façon déterministe, selon la fin", () => {
    const a = modeleRevelation(entree(FIXTURE_REVELATION), tx);
    const b = modeleRevelation(entree(FIXTURE_REVELATION), tx);
    expect(a).toEqual(b);
    const crise = modeleRevelation(entree(FIXTURE_REVELATION, { fin: { nature: "crise", mois: 8 } }), tx);
    expect(crise.crochet).toContain("février 2028");
    expect(crise.cloture).toContain("février 2028");
    expect(modeleRevelation(entree(FIXTURE_REVELATION, { trait: null }), tx).cloture).toBeNull();
  });

  it("le crochet ne dépend pas du sens : même forme pour les quarts bas et haut", () => {
    const miroir = (quart: "bas" | "haut") =>
      modeleRevelation(
        entree({
          parametres_determinants: [{ id: "travail.cout.elasticite_emploi_bas_salaires", score: 1, theta: 1, mediane_conseillers: 0, quart }],
          erreurs_de_prevision: [],
        }),
        tx,
      ).crochet ?? "";
    expect(miroir("bas").replace("quart bas", "Q")).toBe(miroir("haut").replace("quart haut", "Q"));
  });
});
