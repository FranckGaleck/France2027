// Pauses automatiques (docs/ux/j1-parcours.md §3.3) lues dans la vue du moteur : mois de résultats, étude rendue.
// Les autres motifs (étape parlementaire, décret, crise, nœud prêt) attendent l'agenda et les cartes du moteur.

import type { VueJoueur } from "../moteur/client";

export type MotifPause = "publication" | "etude_rendue";

export function pausesDuMois(vue: VueJoueur): MotifPause[] {
  const motifs: MotifPause[] = [];
  if (vue.mois_de_resultats) motifs.push("publication");
  if (vue.etudes.rendues.some((e) => e.mois_rendu === vue.mois)) motifs.push("etude_rendue");
  return motifs;
}
