// Ce que le tableau de bord affiche, choisi parmi ce que rend le moteur (`VueJoueur`). Règle de l'ADR 0003-A7 :
// l'interface ne calcule rien ; elle choisit quoi afficher. Ici : la publication la plus récente d'une variable
// (valeur en vigueur : révisée si elle existe, sinon première estimation), et les agrégats du modèle. Un indicateur
// que le moteur ne rend pas encore a un emplacement marqué, sans chiffre.

import type { PositionPublie, PublicationPubliee, TrimestreCivil, VariationDepuisLancement } from "../moteur/client";
import type { Chiffre, ChiffrePublie } from "./chiffre";
import { modele } from "./chiffre";
import type { PublicationLue, VueEtendue } from "./vue-a-venir";

/** Les six tuiles de JEU-001 (identifiants du tableau « Variables publiées » de DATA_CONTRACTS), dans l'ordre. */
export const VARIABLES_TABLEAU = [
  "pib.croissance_trimestrielle",
  "chomage.taux",
  "prix.inflation",
  "apu.solde_part_pib",
  "apu.dette_part_pib",
  "taux.prime_de_risque",
] as const;

/** `BILAN_V1` (DATA_CONTRACTS, « bilan annoncé ») : les 4 chiffres de l'année, dans cet ordre. */
export const BILAN_V1 = ["pib.croissance_annuelle", "chomage.taux", "prix.inflation", "apu.dette_part_pib"] as const;

export type VariablePubliee = (typeof VARIABLES_TABLEAU)[number] | (typeof BILAN_V1)[number];

/** Identifiant d'un chiffre qui porte « Pourquoi ce chiffre ? ». */
export type IdIndicateur =
  | `publication:${VariablePubliee}`
  | "modele:recettes_ir"
  | "modele:revenu_median"
  | "ressource:capital_politique"
  | "ressource:capacite_administrative"
  | "ressource:places_ordre_du_jour"
  | "atelier:effet_mecanique"
  | "atelier:prix";

export interface Tuile {
  readonly id: IdIndicateur;
  readonly variable: VariablePubliee | "recettes_ir" | "revenu_median";
  /** `null` : emplacement marqué (le moteur ne rend pas encore ce chiffre). */
  readonly chiffre: Chiffre | null;
  /** Position du publié dans la bande prévue, si le moteur la rend (ADR 0003-A7, point 2). */
  readonly position: PositionPublie | null;
}

const rangTrimestre = (t: TrimestreCivil): number => t.annee * 4 + t.trimestre;

/** Publication la plus récente d'une variable, parmi l'historique initial et les publications de la partie. */
export function dernierePublication(vue: VueEtendue, variable: string): PublicationLue | null {
  let meilleure: PublicationLue | null = null;
  for (const p of [...vue.publications.historique_initial, ...vue.publications.publiees]) {
    if (p.variable !== variable || (p.y1 === null && p.y2 === null)) continue;
    if (meilleure === null || rangTrimestre(p.trimestre) >= rangTrimestre(meilleure.trimestre)) meilleure = p;
  }
  return meilleure;
}

/** Chiffre publié d'une publication : valeur en vigueur (`y2` si elle existe, sinon `y1`). */
export function chiffrePublie(p: PublicationLue): ChiffrePublie | null {
  const m = p.y2 ?? p.y1;
  if (m === null) return null;
  return {
    etat: "publie",
    valeur: m.valeur,
    unite: "part",
    trimestre: p.trimestre,
    estimation: p.y2 !== null ? 2 : 1,
    publie_a: m.publie_a,
    scenario: p.nature === "scenario",
  };
}

function tuilePublication(vue: VueEtendue, variable: VariablePubliee): Tuile {
  const p = dernierePublication(vue, variable);
  return {
    id: `publication:${variable}`,
    variable,
    chiffre: p === null ? null : chiffrePublie(p),
    // Seules les publications de la partie ont une bande prévue ; l'historique initial n'en a pas.
    position: p !== null && "position" in p ? p.position : null,
  };
}

/** Les six tuiles nationales. */
export function tuilesNationales(vue: VueEtendue): Tuile[] {
  return VARIABLES_TABLEAU.map((v) => tuilePublication(vue, v));
}

/** Un des 4 chiffres de l'année : la tuile, et la variation depuis le lancement rendue par le moteur. */
export interface ChiffreAnnee extends Tuile {
  /** `null` : le moteur ne rend pas encore `depuis_lancement` (ADR 0003-A7, point 1). */
  readonly depuisLancement: VariationDepuisLancement | null;
}

/** La bande « L'année en 4 chiffres » (BILAN_V1), lue dans `depuis_lancement` si le moteur la rend. */
export function chiffresAnnee(vue: VueEtendue): ChiffreAnnee[] {
  return BILAN_V1.map((variable) => {
    const d = vue.publications.depuis_lancement.find((x) => x.id === variable) ?? null;
    return { ...tuilePublication(vue, variable), depuisLancement: d };
  });
}

/** Agrégats du modèle sur la population du jeu (FIS-001), état « sortie du modèle ». */
export function tuilesModele(vue: VueEtendue): Tuile[] {
  const a = vue.agregat_national;
  return [
    {
      id: "modele:recettes_ir",
      variable: "recettes_ir",
      chiffre: a.ir_droits_simples_total_euros === null ? null : modele(a.ir_droits_simples_total_euros, "euros"),
      position: null,
    },
    {
      id: "modele:revenu_median",
      variable: "revenu_median",
      chiffre: a.revenu_apres_ir_median_euros === null ? null : modele(a.revenu_apres_ir_median_euros, "euros"),
      position: null,
    },
  ];
}

/** Publications du mois courant (variables publiées à cet indice) : pour le résumé et la pause. */
export function publieesCeMois(vue: VueEtendue): PublicationPubliee[] {
  return vue.publications.publiees.filter(
    (p) => p.y1?.publie_a === vue.mois || p.y2?.publie_a === vue.mois,
  );
}
