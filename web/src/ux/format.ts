// Mise en forme d'affichage commune aux écrans de `dev-ux` : nombres, signes, mois et trimestres du jeu, choix
// déterministe d'une variante. Rien n'est calculé ici au sens économique : une valeur du moteur est seulement écrite
// (changement d'unité d'affichage, `part` en %), et un indice de mois devient un nom de mois.

import { t } from "../i18n/t";
import type { TrimestreCivil } from "../moteur/types";

/** Signe moins typographique (U+2212), comme dans `j1-chiffres.md`. */
export const MOINS = "−";

function nombre(valeur: number, decimales: number): string {
  return new Intl.NumberFormat("fr-FR", {
    minimumFractionDigits: decimales,
    maximumFractionDigits: decimales,
    useGrouping: true,
  }).format(valeur);
}

/** Nombre sans signe imposé (le moins typographique s'il est négatif). */
export function ecrireNombre(valeur: number, decimales: number): string {
  const texte = nombre(Math.abs(valeur), decimales);
  return valeur < 0 && texte !== nombre(0, decimales) ? `${MOINS}${texte}` : texte;
}

/** Nombre signé (`+`, `−` ; zéro sans signe). */
export function ecrireSigne(valeur: number, decimales: number): string {
  const texte = nombre(Math.abs(valeur), decimales);
  if (texte === nombre(0, decimales)) return texte;
  return `${valeur < 0 ? MOINS : "+"}${texte}`;
}

/** Valeur d'un paramètre ou d'une grandeur sans unité de pourcentage : trois chiffres significatifs. */
export function ecrireValeur(valeur: number): string {
  const texte = new Intl.NumberFormat("fr-FR", { maximumSignificantDigits: 3 }).format(Math.abs(valeur));
  return valeur < 0 ? `${MOINS}${texte}` : texte;
}

/** Une grandeur en `part` s'écrit en % avec une décimale (pas propre des indicateurs, `j1-chiffres.md` §4.3). */
export function ecrirePart(valeur: number, signe = false): string {
  const pourcent = valeur * 100;
  return `${signe ? ecrireSigne(pourcent, 1) : ecrireNombre(pourcent, 1)} %`;
}

/** Selon l'unité du registre : `part` en %, le reste en chiffres significatifs. */
export function ecrireSelonUnite(valeur: number, unite: string | undefined, signe = false): string {
  if (unite === "part") return ecrirePart(valeur, signe);
  return signe && valeur > 0 ? `+${ecrireValeur(valeur)}` : ecrireValeur(valeur);
}

/** Début de la partie (paramètres `jeu.calendrier.depart_annee` et `depart_mois`, lus par l'hôte). */
export interface Calendrier {
  readonly depart_annee: number;
  /** 1 à 12. */
  readonly depart_mois: number;
}

/** Mois civil de l'indice `k` (0 = mois de départ). Pure conversion de calendrier, sans heure réelle. */
export function moisDuJeu(k: number, cal: Calendrier): { readonly annee: number; readonly mois: number } {
  const rang = cal.depart_mois - 1 + k;
  return { annee: cal.depart_annee + Math.floor(rang / 12), mois: (rang % 12) + 1 };
}

const CLES_MOIS = [
  "calendrier.mois.m1",
  "calendrier.mois.m2",
  "calendrier.mois.m3",
  "calendrier.mois.m4",
  "calendrier.mois.m5",
  "calendrier.mois.m6",
  "calendrier.mois.m7",
  "calendrier.mois.m8",
  "calendrier.mois.m9",
  "calendrier.mois.m10",
  "calendrier.mois.m11",
  "calendrier.mois.m12",
] as const;

/** Nom du mois (« novembre »). */
export function nomDuMois(mois: number): string {
  const cle = CLES_MOIS[mois - 1];
  if (cle === undefined) throw new Error(`mois hors de 1 à 12 : ${String(mois)}`);
  return t(cle);
}

/** « novembre 2027 » pour l'indice `k`. */
export function ecrireMoisAnnee(k: number, cal: Calendrier): string {
  const d = moisDuJeu(k, cal);
  return t("calendrier.date", { mois: nomDuMois(d.mois), annee: d.annee });
}

/** Première lettre en capitale (« Novembre »), pour un début de ligne. */
export function capitale(texte: string): string {
  return texte.charAt(0).toLocaleUpperCase("fr-FR") + texte.slice(1);
}

/** « 3e trimestre 2027 », ou en abrégé « 3e trim. 2027 ». */
export function ecrireTrimestre(tr: TrimestreCivil, court = false): string {
  const args = { annee: tr.annee };
  switch (tr.trimestre) {
    case 1:
      return court ? t("date.trimestre_court.t1", args) : t("date.trimestre.t1", args);
    case 2:
      return court ? t("date.trimestre_court.t2", args) : t("date.trimestre.t2", args);
    case 3:
      return court ? t("date.trimestre_court.t3", args) : t("date.trimestre.t3", args);
    case 4:
      return court ? t("date.trimestre_court.t4", args) : t("date.trimestre.t4", args);
    default:
      throw new Error(`trimestre hors de 1 à 4 : ${String(tr.trimestre)}`);
  }
}

// ------------------------------------------------------------------------------------------------------------
// Choix déterministe d'une variante (j1-carte-de-fin.md §6.2 ; j1-moments.md §5.6, point 5) : aucun aléa, deux
// entrées de la liste fermée (la graine et le nombre de commandes au journal).

const CROCKFORD = "0123456789ABCDEFGHJKMNPQRSTVWXYZ";

/** Graine canonique `XXXX-XXXX` (base 32 de Crockford) lue comme un entier (40 bits, exact en double). */
export function graineNumerique(graine: string): number {
  let n = 0;
  for (const car of graine.replace(/-/g, "").toUpperCase()) {
    const v = CROCKFORD.indexOf(car);
    if (v < 0) throw new Error("graine hors de l'alphabet de Crockford");
    n = n * 32 + v;
  }
  return n;
}

/** Indice `(graine numérique + nombre de commandes) mod nombre de variantes`. */
export function indiceVariante(graine: string, commandes: number, variantes: number): number {
  if (variantes <= 0) throw new Error("aucune variante");
  return (graineNumerique(graine) + commandes) % variantes;
}
