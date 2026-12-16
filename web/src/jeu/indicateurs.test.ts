// Ce que le tableau de bord choisit d'afficher dans la vue du moteur, sans rien calculer : publication la plus
// récente (révisée si elle existe), emplacements marqués quand le moteur ne rend rien, pauses du mois, écriture des
// nombres en français.

import { describe, expect, it } from "vitest";
import type { Publication, VueJoueur } from "../moteur/client";
import { euros, foyers, nombre, pourcent } from "./format";
import { BILAN_V1, chiffresAnnee, dernierePublication, tuilesModele, tuilesNationales, VARIABLES_TABLEAU } from "./indicateurs";
import { pausesDuMois } from "./pauses";

const T = (annee: number, trimestre: number) => ({ annee, trimestre });

function vue(publiees: Publication[] = [], extra: Partial<VueJoueur> = {}): VueJoueur {
  return {
    mois: 4,
    date: { annee: 2027, mois: 10 },
    trimestre: T(2027, 4),
    rang_dans_trimestre: 1,
    mois_de_resultats: false,
    graine: "0000-0001",
    terminee: false,
    legislation: [],
    ressources: { capital_politique: 60, capacite_administrative: 0, places_ordre_du_jour: 0 },
    parlement: { textes: [] },
    etudes: { en_cours: [], rendues: [] },
    publications: {
      historique_initial: [],
      publiees: publiees.map((p) => ({ ...p, prevu: null, position: null })),
      provisoires: [],
      depuis_lancement: [],
    },
    conseillers: { membres: 30, revision: 0 },
    agregat_national: {
      foyers_synthetiques: 5000,
      foyers_representes: 41_000_000,
      revenu_apres_ir_median_euros: 24_734,
      ir_droits_simples_total_euros: null,
    },
    leviers: null,
    banc: false,
    textes_prepares: [],
    ...extra,
  };
}

describe("tuiles du tableau de bord", () => {
  it("six tuiles JEU-001 et quatre chiffres BILAN_V1, emplacements marqués sans publication", () => {
    const tuiles = tuilesNationales(vue());
    expect(tuiles.map((t) => t.variable)).toEqual([...VARIABLES_TABLEAU]);
    expect(tuiles.every((t) => t.chiffre === null)).toBe(true);
    const annee = chiffresAnnee(vue());
    expect(annee.map((t) => t.variable)).toEqual([...BILAN_V1]);
    expect(annee.every((t) => t.chiffre === null && t.depuisLancement === null)).toBe(true);
  });

  it("prend la publication la plus récente, révisée si elle existe", () => {
    const p = (t: number, y1: number, y2: number | null): Publication => ({
      variable: "chomage.taux",
      trimestre: T(2027, t),
      y1: { valeur: y1, publie_a: t },
      y2: y2 === null ? null : { valeur: y2, publie_a: t + 3 },
    });
    const v = vue([p(3, 0.074, null), p(2, 0.075, 0.076)]);
    expect(dernierePublication(v, "chomage.taux")?.trimestre).toEqual(T(2027, 3));
    const chomage = tuilesNationales(v)[1];
    expect(chomage?.chiffre).toMatchObject({ etat: "publie", valeur: 0.074, estimation: 1 });
    const revise = tuilesNationales(vue([p(2, 0.075, 0.076)]))[1];
    expect(revise?.chiffre).toMatchObject({ etat: "publie", valeur: 0.076, estimation: 2, publie_a: 5 });
  });

  it("agrégats du modèle : sortie du modèle, ou emplacement si le moteur rend null", () => {
    const [ir, revenu] = tuilesModele(vue());
    expect(ir?.chiffre).toBeNull();
    expect(revenu?.chiffre).toEqual({ etat: "modele", valeur: 24_734, unite: "euros" });
  });
});

describe("pauses automatiques", () => {
  it("publication au mois de résultats, étude rendue ce mois-ci", () => {
    expect(pausesDuMois(vue())).toEqual([]);
    expect(pausesDuMois(vue([], { mois_de_resultats: true }))).toEqual(["publication"]);
    const etudes = { en_cours: [], rendues: [{ question: "q", rang: 1, mois_rendu: 4, signal: [], precision: 0 }] };
    expect(pausesDuMois(vue([], { etudes }))).toEqual(["etude_rendue"]);
  });

  it("session extraordinaire au mois civil du calendrier (juillet), avant la publication", () => {
    const juillet = { annee: 2027, mois: 7 };
    expect(pausesDuMois(vue([], { date: juillet, mois_de_resultats: true }))).toEqual(["session_extraordinaire", "publication"]);
  });
});

describe("écriture des nombres", () => {
  it("virgule, espace fine, moins U+2212, signe gardé pour zéro arrondi", () => {
    expect(nombre(1234567.891, 2)).toBe("1 234 567,89");
    expect(nombre(-0.04, 1, true)).toBe("−0,0");
    expect(nombre(0.04, 1, true)).toBe("+0,0");
    expect(nombre(-0.04, 1)).toBe("0,0");
  });
  it("unités écrites", () => {
    expect(euros(94_489_102_129)).toBe("94,5 Md€");
    expect(euros(-92_602_117, true)).toBe("−93 M€");
    expect(pourcent(0.075)).toBe("7,5 %");
    expect(foyers(7_397_755)).toBe("7,4 millions de foyers");
  });
});
