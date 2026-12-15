import { describe, expect, it } from "vitest";
import {
  FIXTURE_CALENDRIER,
  FIXTURE_DEPUIS_LANCEMENT,
  FIXTURE_FAITS,
  FIXTURE_FRAGMENTS_CARTE,
  FIXTURE_FRAGMENTS_LIMITES,
  FIXTURE_GRAINE,
} from "../fixtures";
import type { FaitPublic } from "../types-attendus";
import { faitsMarquants, typeDuFait } from "./faits";
import { defautsRC9, type Mesure, miseEnPage } from "./mise-en-page";
import { type EntreeCarte, modeleCarte, nomDeFichier, texteAColler } from "./modele";

const entree = (autre: Partial<EntreeCarte> = {}): EntreeCarte => ({
  depuisLancement: FIXTURE_DEPUIS_LANCEMENT,
  faits: FIXTURE_FAITS,
  commandes: 6,
  graine: FIXTURE_GRAINE,
  code: "B28-7-0000-01ZB",
  domaine: "exemple.invalid",
  studio: null,
  calendrier: FIXTURE_CALENDRIER,
  indiceDernierMois: 11,
  moisDefaite: null,
  fragments: FIXTURE_FRAGMENTS_CARTE,
  ...autre,
});

const fait = (mois: number, type: string, valeurs: [string, string | number | null][]): FaitPublic => ({
  mois,
  type,
  objet: `${type}#${String(mois)}`,
  valeurs: valeurs.map(([nom, valeur]) => ({ nom, type: "variable", valeur })),
});

describe("faits marquants (j1-carte-de-fin.md §5.2 ; fixture : VueJoueur.faits pas encore publié)", () => {
  it("range les faits du moteur dans les types d'affichage", () => {
    expect(typeDuFait(fait(6, "texte.issue", [["nature", "TexteBudgetaire"], ["issue", "adopte_sans_vote"]]))).toBe("budget_49_3");
    expect(typeDuFait(fait(6, "texte.issue", [["nature", "TexteBudgetaire"], ["issue", "loi_speciale"]]))).toBe("loi_speciale");
    expect(typeDuFait(fait(6, "censure.vote", [["issue", "rejetee"]]))).toBe("censure_rejetee");
    expect(typeDuFait(fait(6, "crise.issue", [["issue", "close"]]))).toBeNull();
    expect(typeDuFait(fait(1, "carte.choix", [["carte", "e1"]]))).toBeNull();
  });

  it("garde 3 faits au plus, un par famille, dans l'ordre chronologique", () => {
    const r = faitsMarquants(FIXTURE_FAITS);
    expect(r.map((f) => f.type)).toEqual(["mobilisation", "budget_49_3", "ministre_demission"]);
  });

  it("absorbe la loi spéciale dans la censure, la crise dans la défaite, et regroupe un même type", () => {
    const r = faitsMarquants([
      fait(6, "censure.vote", [["issue", "adoptee"]]),
      fait(6, "texte.issue", [["nature", "TexteBudgetaire"], ["issue", "loi_speciale"]]),
      fait(7, "crise.ouverture", [["crise", "k1"]]),
      fait(9, "crise.issue", [["crise", "k1"], ["issue", "defaite"]]),
      fait(3, "ministre.depart", [["personnage", "a"]]),
      fait(8, "ministre.depart", [["personnage", "b"]]),
    ]);
    expect(r.map((f) => f.type)).toEqual(["ministre_demission", "censure_adoptee", "defaite_k1"]);
    expect(r[0]?.nombre).toBe(2);
    expect(r[0]?.fait.mois).toBe(3);
  });
});

describe("modèle de la carte de fin", () => {
  it("lit les 4 indicateurs de BILAN_V1 dans les publications, signe et flèche écrits", () => {
    const m = modeleCarte(entree());
    expect(m.indicateurs.map((i) => i.valeur)).toEqual(["0,8", "7,2", "1,9", "114,8"]);
    expect(m.indicateurs[0]?.variation).toBe("▼ −0,4 point en un an");
    expect(m.indicateurs[3]?.variation).toBe("▲ +1,6 point en un an");
    expect(m.teteBilan).toBe("● publié au 1er trim. 2028 · variation depuis le 1er trim. 2027");
    expect(m.contexte).toBe("Budget 2028 · juin 2027 → mai 2028");
    expect(m.evenements.map((e) => e.mois)).toEqual(["Novembre", "Décembre", "Avril"]);
    expect(m.accroche).toBe("Ministre démissionnaire, mobilisation contre la mesure");
    expect(m.rejouer).toContain("B28-7-0000-01ZB");
  });

  it("écrit « non publié à cette date » à la place d'un indicateur absent, sans le remplacer", () => {
    const m = modeleCarte(entree({ depuisLancement: FIXTURE_DEPUIS_LANCEMENT.filter((d) => d.id !== "prix.inflation") }));
    expect(m.indicateurs[2]?.valeur).toBeNull();
    expect(m.alt).toContain("inflation non publié à cette date");
  });

  it("construit le texte alternatif depuis les mêmes données, signes en toutes lettres", () => {
    const m = modeleCarte(entree());
    expect(m.alt).toContain("chômage 7,2 %, moins 0,3 point");
    expect(m.alt).toContain("dette publique 114,8 % du PIB, plus 1,6 point");
    expect(m.alt).toContain("novembre, mobilisation contre la mesure");
    expect(m.alt.length).toBeLessThanOrEqual(900);
    expect(m.alt).not.toMatch(/[−▲▼]/);
  });

  it("ne lit ni famille, ni mesure, ni monde caché : le modèle ne dépend que de ses entrées", () => {
    expect(modeleCarte(entree())).toEqual(modeleCarte(entree()));
    const texte = JSON.stringify(modeleCarte(entree()));
    expect(texte).not.toMatch(/famille|theta|revelation|ecologiste|bravo/i);
  });

  it("donne une défaite avant le budget sa ligne fixe, et une année calme la sienne", () => {
    const defaite = modeleCarte(entree({ faits: [fait(4, "crise.issue", [["crise", "k1"], ["issue", "defaite"]])], moisDefaite: 4 }));
    expect(defaite.contexte).toBe("Fin de partie\u00a0: octobre 2027");
    expect(defaite.ligneFixe).toBe("Partie arrêtée avant le vote du budget");
    expect(defaite.accroche).toBe("Fin de partie avant le mois 12");
    const calme = modeleCarte(entree({ faits: [fait(6, "texte.issue", [["nature", "TexteBudgetaire"], ["issue", "adopte"]])] }));
    expect(calme.ligneFixe).toBe("Aucun autre événement marquant cette année");
    expect(calme.accroche).toBe("Douze mois sans motion de censure");
  });

  it("donne un texte à coller sans « fais mieux que moi » et un nom de fichier sans date", () => {
    const m = modeleCarte(entree());
    const texte = texteAColler(m, "https://exemple.invalid/v/7/#/defi/B28-7-0000-01ZB");
    expect(texte.length).toBeLessThanOrEqual(280);
    expect(texte).not.toMatch(/mieux/i);
    expect(nomDeFichier(m, "vertical")).toBe("budget-2028-B28-7-0000-01ZB-vertical.png");
  });
});

/** Mesure de test, plus large qu'une police proportionnelle courante : capitales à 0,72 em, gras à +8 %, le reste à 0,55 em. */
const mesure: Mesure = (texte, police) =>
  Array.from(texte).reduce((s, c) => s + (/[A-ZÉ]/.test(c) ? 0.72 : 0.55) * police.taille * (police.graisse >= 700 ? 1.08 : 1), 0);

describe("mise en page de la carte (R-C9)", () => {
  for (const format of ["carre", "vertical"] as const) {
    it(`${format} : blocs disjoints, dans les marges, contenu ordinaire`, () => {
      const p = miseEnPage(modeleCarte(entree()), format, mesure);
      expect(defautsRC9(p, format)).toEqual([]);
      expect(p.palier).toBeLessThan(3);
    });

    it(`${format} : blocs disjoints avec les contenus les plus longs permis`, () => {
      const m = modeleCarte(
        entree({
          fragments: FIXTURE_FRAGMENTS_LIMITES,
          studio: "Studio",
          code: "B28-99-ZZZZ-ZZZZ",
          domaine: "exemple-de-domaine.invalid",
          faits: [
            fait(2, "censure.vote", [["issue", "rejetee"]]),
            fait(5, "mobilisation", [["forme", "x"]]),
            fait(6, "texte.issue", [["nature", "TexteBudgetaire"], ["issue", "adopte_sans_vote"]]),
          ],
        }),
      );
      const p = miseEnPage(m, format, mesure);
      expect(defautsRC9(p, format)).toEqual([]);
      for (const l of p.lignes) {
        expect(l.texte.endsWith("…"), l.texte).toBe(false);
      }
    });
  }
});
