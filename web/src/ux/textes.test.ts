import { describe, expect, it } from "vitest";
import { lireNomsEntites, lireParametres, rendreMessage, textesProvisoires } from "./textes";

describe("rendu provisoire des fragments", () => {
  it("remplit les emplacements simples, select et plural", () => {
    expect(rendreMessage("En {mois}, rien.", { mois: "mai 2028" })).toBe("En mai 2028, rien.");
    const sel = "a {q, select, bas {dans le bas} other {ailleurs}} z";
    expect(rendreMessage(sel, { q: "bas" })).toBe("a dans le bas z");
    expect(rendreMessage(sel, { q: "haut" })).toBe("a ailleurs z");
    const plu = "{n, plural, one {# mois} other {# mois de crise}}";
    expect(rendreMessage(plu, { n: 1 })).toBe("1 mois");
    expect(rendreMessage(plu, { n: 3 })).toBe("3 mois de crise");
  });

  it("refuse un argument manquant ou une accolade en trop", () => {
    expect(() => rendreMessage("{x}")).toThrow();
    expect(() => rendreMessage("a}")).toThrow();
  });

  it("lit les libellés repliés de parametres.yaml et les noms d'entités", () => {
    const p = lireParametres("parametres:\n  a:\n    b: Début\n      suite\n    c: Seul\n");
    expect(p.get("parametres.a.b")).toBe("Début suite");
    expect(p.get("parametres.a.c")).toBe("Seul");
    const e = lireNomsEntites('x:\n  journal_echo: {nom: "Écho", genre: m}\n');
    expect(e.get("journal_echo")).toEqual({ nom: "Écho", genre: "m" });
  });

  it("rend les fragments réels du crochet, de la une et de la clôture", () => {
    const tx = textesProvisoires();
    const crochet = tx.fragment("textes.rejeu.crochet.a", { parametre: "P", quart: "haut" });
    expect(crochet).toContain("dans le quart haut");
    expect(crochet).not.toMatch(/[{}]/);
    expect(tx.fragment("textes.rejeu.quart.milieu_bas")).toBe("quart juste sous la médiane");
    expect(tx.existe("textes.presse_une.budget_49_3.echo.a.titre")).toBe(true);
    expect(tx.fragment("textes.voix_ministre.cloture.terme.prudente")).toMatch(/^Les comptes sont clos/);
    expect(tx.entite("journal_echo")).toBe("Écho du Peuple");
    expect(tx.genre("vantrenne")).toBe("f");
    expect(tx.parametre("travail.cout.elasticite_emploi_bas_salaires")).toBe("Élasticité (en valeur absolue) de l'emploi au coût réel du travail, salaires jusqu'au seuil bas");
  });

  it("rend tous les fragments de presse avec des arguments plausibles", () => {
    const tx = textesProvisoires();
    const args = { mois: "mai 2028", personnage: "X", duree: 2, forme: "greve", personnage_genre: "f" };
    for (const type of ["defaite_k1", "censure_adoptee", "loi_speciale", "ministre_demission", "crise_k1", "mobilisation", "budget_non_depose", "mise_en_cause", "budget_49_3"]) {
      for (const j of ["echo", "courrier", "soir", "sillon", "rempart", "gazette"]) {
        const cle = `textes.presse_une.${type}.${j}.a.chapo`;
        expect(tx.existe(cle), cle).toBe(true);
        expect(tx.fragment(cle, args)).not.toMatch(/[{}]/);
      }
    }
  });
});
