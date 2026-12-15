import { describe, expect, it } from "vitest";
import { FIXTURE_CALENDRIER, FIXTURE_FAITS, FIXTURE_FRAGMENTS_CARTE, FIXTURE_GRAINE } from "../fin/fixtures";
import type { FaitPublic } from "../fin/types-attendus";
import { textesProvisoires } from "../ux/textes";
import { DUREE_UNE } from "./chronologie";
import { type EntreeUne, lireJournaux, modeleUne, unesDeLaPartie, unesNouvelles } from "./une";

const entree = (autre: Partial<EntreeUne> = {}): EntreeUne => ({
  faits: FIXTURE_FAITS,
  graine: FIXTURE_GRAINE,
  commandes: 6,
  calendrier: FIXTURE_CALENDRIER,
  textes: textesProvisoires(),
  fragmentsCarte: FIXTURE_FRAGMENTS_CARTE,
  ...autre,
});

const v = (nom: string, valeur: string | number | null) => ({ nom, type: "variable", valeur });

describe("« une » de journal (fixture : VueJoueur.faits pas encore publié)", () => {
  it("lit les six journaux dans l'ordre du fichier, blocs alternés", () => {
    expect(lireJournaux().map((j) => j.id)).toEqual(["echo", "courrier", "soir", "sillon", "rempart", "gazette"]);
  });

  it("retient une « une » par mois, faits de priorité 70 ou plus, dans l'ordre des mois", () => {
    const unes = unesDeLaPartie(FIXTURE_FAITS);
    expect(unes.map((u) => [u.mois, u.fait.type, u.rang])).toEqual([
      [3, "mise_en_cause", 0],
      [5, "mobilisation", 1],
      [6, "budget_49_3", 2],
      [10, "ministre_demission", 3],
    ]);
  });

  it("garde le fait le plus prioritaire d'un mois chargé, avec l'absorption", () => {
    const faits: FaitPublic[] = [
      { mois: 7, type: "texte.issue", objet: "t", valeurs: [v("nature", "TexteBudgetaire"), v("issue", "loi_speciale")] },
      { mois: 7, type: "censure.vote", objet: "c", valeurs: [v("issue", "adoptee")] },
      { mois: 7, type: "mobilisation", objet: "m", valeurs: [v("forme", "greve")] },
    ];
    expect(unesDeLaPartie(faits).map((u) => u.fait.type)).toEqual(["censure_adoptee"]);
  });

  it("change de journal à chaque « une », jamais deux fois de suite le même bloc", () => {
    const blocs: Record<string, string> = { echo: "G", sillon: "G", courrier: "D", rempart: "D", soir: "C", gazette: "C" };
    const j = lireJournaux();
    for (let rang = 0; rang < 12; rang += 1) {
      expect(blocs[j[rang % j.length]?.id ?? ""]).not.toBe(blocs[j[(rang + 1) % j.length]?.id ?? ""]);
    }
  });

  it("rend titre, chapô, encart et brèves depuis les fragments, sans trou ni chiffre inventé", () => {
    const unes = unesDeLaPartie(FIXTURE_FAITS);
    const derniere = unes[3];
    if (derniere === undefined) throw new Error("fixture");
    const m = modeleUne(derniere, entree());
    if (m === null) throw new Error("une attendue");
    expect(m.journal).toBe("Sillon Vert");
    expect(m.titre).toContain("Aurélie Vantrenne");
    expect(m.chapo).toContain("avril 2028");
    expect(m.fait).toBe("Avril · Démission de la ministre des Comptes publics");
    expect(m.breves.map((b) => b.court)).toEqual(["Décembre · Budget au 49.3", "Novembre · Mobilisation contre la mesure"]);
    expect(m.date).toBe("Avril 2028");
    expect(m.mention).toContain("Journal fictif");
    for (const x of [m.titre, m.titreCourt, m.chapo, m.devise, m.journal]) expect(x).not.toMatch(/[{}]/);
    expect(m).toEqual(modeleUne(derniere, entree()));
  });

  it("choisit la variante par la graine et le nombre de commandes", () => {
    const une = unesDeLaPartie(FIXTURE_FAITS)[1];
    if (une === undefined) throw new Error("fixture");
    const titres = new Set([0, 1, 2, 3].map((c) => modeleUne(une, entree({ commandes: c }))?.titre));
    expect(titres.size).toBe(2);
  });

  it("saute une « une » dont le fait ne porte pas la valeur demandée, sans l'inventer", () => {
    const miseEnCause = unesDeLaPartie(FIXTURE_FAITS)[0];
    if (miseEnCause === undefined) throw new Error("fixture");
    expect(modeleUne(miseEnCause, entree())).toBeNull();
  });

  it("ne voit que les « unes » nouvelles d'une avance du mois", () => {
    expect(unesNouvelles(FIXTURE_FAITS.slice(0, 3), FIXTURE_FAITS).map((u) => u.mois)).toEqual([6, 10]);
  });

  it("dure 3 s au plus", () => {
    expect(DUREE_UNE).toBeLessThanOrEqual(3000);
  });
});
