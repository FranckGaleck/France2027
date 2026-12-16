// Événements marquants de la carte de fin et des « unes » : faits publics du moteur (`VueJoueur.faits`, ADR
// 0003-A5, point 8) rangés dans les types d'affichage de docs/ux/j1-carte-de-fin.md §5.1, puis choisis par
// l'algorithme déterministe du §5.2. Aucun fait n'est déduit du monde caché ; aucun aléa.
//
// PROVISOIRE : priorités et familles sont des règles d'affichage qui doivent vivre en données avec les fragments
// (`content/textes/fin_carte.yaml`, à écrire par narrative-designer, table fixée par directeur-jeu). En attendant, la
// table du §5.1 est reprise ici, à l'identique, pour être remplacée sans changer l'algorithme.

import { type FaitPublic, valeurDuFait } from "../types-attendus";

export type TypeFaitCarte =
  | "defaite_k1"
  | "censure_adoptee"
  | "loi_speciale"
  | "ministre_demission"
  | "crise_k1"
  | "mobilisation"
  | "budget_non_depose"
  | "mise_en_cause"
  | "budget_49_3"
  | "cc_censure"
  | "censure_rejetee"
  | "budget_vote"
  | "texte_juillet";

export type FamilleFait = "dette" | "parlement" | "budget" | "gouvernement" | "rue";

export interface RegleFait {
  readonly type: TypeFaitCarte;
  readonly priorite: number;
  readonly famille: FamilleFait;
}

/** Table du §5.1, dans son ordre (qui départage les égalités). `evenement_choix` et `variation_extreme` attendent leurs données. */
export const TABLE_FAITS: readonly RegleFait[] = [
  { type: "defaite_k1", priorite: 100, famille: "dette" },
  { type: "censure_adoptee", priorite: 95, famille: "parlement" },
  { type: "loi_speciale", priorite: 90, famille: "budget" },
  { type: "ministre_demission", priorite: 85, famille: "gouvernement" },
  { type: "crise_k1", priorite: 85, famille: "dette" },
  { type: "mobilisation", priorite: 80, famille: "rue" },
  { type: "budget_non_depose", priorite: 80, famille: "budget" },
  { type: "mise_en_cause", priorite: 75, famille: "gouvernement" },
  { type: "budget_49_3", priorite: 70, famille: "budget" },
  { type: "cc_censure", priorite: 65, famille: "budget" },
  { type: "censure_rejetee", priorite: 60, famille: "parlement" },
  { type: "budget_vote", priorite: 50, famille: "budget" },
  { type: "texte_juillet", priorite: 45, famille: "parlement" },
];

/** Carte de l'événement E2 (mise en cause d'un ministre), `content/evenements/` ; à confirmer par designer-evenements. */
const CARTE_MISE_EN_CAUSE = "e2";

/** Type d'affichage d'un fait du moteur, ou `null` s'il ne figure pas sur la carte. */
export function typeDuFait(f: FaitPublic): TypeFaitCarte | null {
  const v = (nom: string) => valeurDuFait(f, nom);
  switch (f.type) {
    case "crise.issue":
      return v("issue") === "defaite" ? "defaite_k1" : null;
    case "crise.ouverture":
      return "crise_k1";
    case "censure.vote":
      return v("issue") === "adoptee" ? "censure_adoptee" : v("issue") === "rejetee" ? "censure_rejetee" : null;
    case "texte.issue": {
      if (v("nature") !== "TexteBudgetaire") return v("issue") === "adopte" || v("issue") === "rejete" ? "texte_juillet" : null;
      switch (v("issue")) {
        case "loi_speciale":
          return "loi_speciale";
        case "adopte_sans_vote":
          return "budget_49_3";
        case "adopte":
          return "budget_vote";
        default:
          return null;
      }
    }
    case "texte.non_depose":
      return v("nature") === "TexteBudgetaire" ? "budget_non_depose" : null;
    case "texte.decision_cc":
      return v("censure") === "partielle" || v("censure") === "totale" ? "cc_censure" : null;
    case "ministre.depart":
      return "ministre_demission";
    case "mobilisation":
      return "mobilisation";
    case "carte.choix":
      return v("carte") === CARTE_MISE_EN_CAUSE ? "mise_en_cause" : null;
    default:
      return null;
  }
}

/** Fait retenu pour l'affichage : le premier fait de son type, et combien de faits de ce type (§5.2, point 3). */
export interface FaitCarte extends RegleFait {
  readonly fait: FaitPublic;
  readonly nombre: number;
  /** Rang dans la table (départage). */
  readonly rang: number;
}

const ABSORPTIONS: readonly (readonly [TypeFaitCarte, TypeFaitCarte])[] = [
  ["censure_adoptee", "loi_speciale"],
  ["defaite_k1", "crise_k1"],
];

/** Faits typés, absorbés et regroupés (§5.2, points 1 à 3), dans l'ordre du moteur. */
export function faitsTypes(faits: readonly FaitPublic[]): FaitCarte[] {
  const parType = new Map<TypeFaitCarte, FaitCarte>();
  for (const f of faits) {
    const type = typeDuFait(f);
    if (type === null) continue;
    const deja = parType.get(type);
    if (deja !== undefined) {
      parType.set(type, { ...deja, nombre: deja.nombre + 1 });
      continue;
    }
    const rang = TABLE_FAITS.findIndex((r) => r.type === type);
    const regle = TABLE_FAITS[rang];
    if (regle === undefined) continue;
    parType.set(type, { ...regle, fait: f, nombre: 1, rang });
  }
  for (const [absorbant, absorbe] of ABSORPTIONS) if (parType.has(absorbant)) parType.delete(absorbe);
  return [...parType.values()];
}

/** Ordre de priorité : priorité décroissante, puis le plus tardif d'abord, puis l'ordre de la table (§5.2, point 4). */
export function parPriorite(a: FaitCarte, b: FaitCarte): number {
  return b.priorite - a.priorite || b.fait.mois - a.fait.mois || a.rang - b.rang;
}

/** Les 3 faits de la carte au plus, un par famille d'abord, affichés dans l'ordre chronologique (§5.2, points 4 à 6). */
export function faitsMarquants(faits: readonly FaitPublic[], maximum = 3): FaitCarte[] {
  const tries = faitsTypes(faits).sort(parPriorite);
  const retenus: FaitCarte[] = [];
  const familles = new Set<FamilleFait>();
  for (const f of tries) {
    if (retenus.length >= maximum) break;
    if (!familles.has(f.famille)) {
      retenus.push(f);
      familles.add(f.famille);
    }
  }
  for (const f of tries) {
    if (retenus.length >= maximum) break;
    if (!retenus.includes(f)) retenus.push(f);
  }
  return retenus.sort((a, b) => a.fait.mois - b.fait.mois || a.rang - b.rang);
}

/** Types du sort du budget (§5.2, point 7). */
export const SORT_DU_BUDGET: readonly TypeFaitCarte[] = [
  "budget_vote",
  "budget_49_3",
  "loi_speciale",
  "budget_non_depose",
  "censure_adoptee",
];
