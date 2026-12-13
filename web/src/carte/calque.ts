// Calque « revenu après IR par région » : source de données, arrondi et formatage d'affichage.
// La source est séparée du rendu (interface SourceCalque) : implémentation « moteur » ici, implémentation de
// test dans les tests seulement. Aucune valeur économique n'est écrite en dur dans ce module.

import { TEXTES } from "./textes";

export interface AgregatTerritoire {
  id: string;
  foyersSynthetiques: number;
  /** null si le territoire n'a aucun foyer synthétique. */
  revenuApresIrMedianEuros: number | null;
}

export type ResultatCalque =
  | { etat: "ok"; valeurs: ReadonlyMap<string, AgregatTerritoire>; millesime: number | null }
  | { etat: "indisponible"; raison: string };

export interface SourceCalque {
  lire(): Promise<ResultatCalque>;
}

/** Lit la sortie (JSON ou liste déjà décodée) de `agregatsTerritoires()` (ADR 0003, D12) : un objet par territoire. */
export function parserAgregats(entree: string | readonly unknown[]): Map<string, AgregatTerritoire> {
  const brut: unknown = typeof entree === "string" ? JSON.parse(entree) : entree;
  if (!Array.isArray(brut)) throw new Error("agregatsTerritoires : liste attendue");
  const sortie = new Map<string, AgregatTerritoire>();
  for (const element of brut as unknown[]) {
    if (typeof element !== "object" || element === null) throw new Error("agregatsTerritoires : objet attendu");
    const o = element as Record<string, unknown>;
    const id = o["id"];
    const foyers = o["foyers_synthetiques"];
    const mediane = o["revenu_apres_ir_median_euros"];
    if (typeof id !== "string" || typeof foyers !== "number") throw new Error("agregatsTerritoires : champs id ou foyers_synthetiques invalides");
    if (mediane !== null && (typeof mediane !== "number" || !Number.isFinite(mediane))) {
      throw new Error("agregatsTerritoires : revenu_apres_ir_median_euros invalide");
    }
    sortie.set(id, { id, foyersSynthetiques: foyers, revenuApresIrMedianEuros: mediane });
  }
  return sortie;
}

export interface SortieMoteur {
  /** Résultat de `agregatsTerritoires()` (texte JSON ou liste déjà décodée). */
  agregats: string | readonly unknown[];
  /** Millésime des revenus de la population (`millesimeDonnees` de InfoPartie), s'il est connu. */
  millesime: number | null;
}

export interface OptionsSourceMoteur {
  /** Interroge le moteur (via le pont, dans le Worker). */
  fournisseur: (() => Promise<SortieMoteur>) | null;
}

/** Source branchée sur le moteur ; sans fournisseur ou en cas d'échec, le calque est « indisponible ». */
export function sourceMoteur(options: OptionsSourceMoteur): SourceCalque {
  return {
    async lire() {
      if (!options.fournisseur) return { etat: "indisponible", raison: TEXTES.raisonMoteurAbsent };
      try {
        const sortie = await options.fournisseur();
        return { etat: "ok", valeurs: parserAgregats(sortie.agregats), millesime: sortie.millesime };
      } catch (erreur) {
        return { etat: "indisponible", raison: erreur instanceof Error ? erreur.message : String(erreur) };
      }
    },
  };
}

/** Arrondi d'affichage à 100 €, symétrique autour de zéro. */
export function arrondi100(euros: number): number {
  const r = Math.round(Math.abs(euros) / 100) * 100;
  return euros < 0 ? -r : r;
}

const ESPACE_INSECABLE = String.fromCharCode(160);
const FORMAT_ENTIER = new Intl.NumberFormat("fr-FR", { maximumFractionDigits: 0 });

export function formaterNombre(n: number): string {
  return FORMAT_ENTIER.format(n);
}

/** « 27 100 €/an » : valeur arrondie à 100 €, séparateur de milliers français. */
export function formaterRevenu(euros: number): string {
  return `${formaterNombre(arrondi100(euros))}${ESPACE_INSECABLE}${TEXTES.unite}`;
}

export function formaterFoyers(n: number): string {
  return `${formaterNombre(n)} ${TEXTES.foyers}`;
}
