// Semaine ISO 8601 d'un instant UTC (ADR 0010, point 4.2), par un algorithme entier : ni `Intl`, ni fuseau, ni
// lecture de l'heure ici (l'instant est fourni par `Hote.horloge`). Conversion jour ↔ date civile : algorithme de
// H. Hinnant (calendrier grégorien proleptique), en entiers seulement.

import type { SemaineIso } from "./hote";

const MS_PAR_JOUR = 86_400_000;

/** Division entière arrondie vers −∞ (exacte pour les entiers de cette taille). */
const div = (a: number, b: number): number => Math.floor(a / b);

/** Année civile du jour `jours` (0 = 1970-01-01). */
function anneeDuJour(jours: number): number {
  const z = jours + 719_468;
  const ere = div(z, 146_097);
  const jde = z - ere * 146_097;
  const ade = div(jde - div(jde, 1_460) + div(jde, 36_524) - div(jde, 146_096), 365);
  const jda = jde - (365 * ade + div(ade, 4) - div(ade, 100));
  const mp = div(5 * jda + 2, 153);
  const mois = mp < 10 ? mp + 3 : mp - 9;
  return ade + ere * 400 + (mois <= 2 ? 1 : 0);
}

/** Numéro du jour (0 = 1970-01-01) du 1er janvier de `annee`. */
function premierJanvier(annee: number): number {
  const a = annee - 1;
  const ere = div(a, 400);
  const ade = a - ere * 400;
  // 1er janvier = mois 11 (janvier) du comput mars → février : jda = (153 × 10 + 2) / 5 = 306.
  const jde = ade * 365 + div(ade, 4) - div(ade, 100) + 306;
  return ere * 146_097 + jde - 719_468;
}

/** Semaine ISO de l'instant `ms` (millisecondes depuis 1970-01-01T00:00:00Z). */
export function semaineIsoDepuisMs(ms: number): SemaineIso {
  if (!Number.isFinite(ms)) throw new RangeError("instant invalide");
  const jours = div(ms, MS_PAR_JOUR);
  // 1970-01-01 est un jeudi : jour ISO 1 (lundi) à 7 (dimanche).
  const jourIso = (((jours + 3) % 7) + 7) % 7 + 1;
  const jeudi = jours - (jourIso - 1) + 3;
  const annee = anneeDuJour(jeudi);
  const semaine = div(jeudi - premierJanvier(annee), 7) + 1;
  return `${String(annee)}-W${String(semaine).padStart(2, "0")}` as SemaineIso;
}
