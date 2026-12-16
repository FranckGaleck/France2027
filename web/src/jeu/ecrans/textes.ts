// Textes composés à partir de clés : dates de jeu, trimestres, indices de mois. Aucun calcul de calendrier : la date
// vient de la vue, l'indice est seulement numéroté à partir de 1 pour la lecture.

import type { CleInterface } from "../../i18n/t";
import { t } from "../../i18n/t";
import type { DateMois, TrimestreCivil } from "../../moteur/client";
import type { Texte } from "../pourquoi";

const MOIS: readonly CleInterface[] = [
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
];

/** « juin 2027 ». */
export function texteDate(d: DateMois): string {
  const cle = MOIS[d.mois - 1];
  return t("calendrier.date", { mois: cle === undefined ? String(d.mois) : t(cle as "calendrier.mois.m1"), annee: d.annee });
}

/** « trimestre 3 de 2027 ». */
export function texteTrimestre(q: TrimestreCivil): string {
  return t("calendrier.trimestre", { trimestre: q.trimestre, annee: q.annee });
}

/** « mois 3 de la partie » (indice 2). */
export function texteIndice(indice: number): string {
  return t("calendrier.indice", { n: indice + 1 });
}

/** Texte d'une clé avec arguments facultatifs. */
export function rendre(x: Texte): string {
  return (t as (cle: CleInterface, args?: Readonly<Record<string, string | number>>) => string)(x.cle, x.args);
}

/** « octobre » (mois civil de 1 à 12, lu dans les paramètres ou dans la vue). */
export function nomMois(mois: number): string {
  const cle = MOIS[mois - 1];
  return cle === undefined ? String(mois) : t(cle as "calendrier.mois.m1");
}
