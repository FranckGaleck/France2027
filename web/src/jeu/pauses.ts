// Pauses automatiques (docs/ux/j1-parcours.md §3.3) lues dans la vue du moteur : mois de résultats, étude rendue ;
// session extraordinaire (étape parlementaire de juillet), repérée par le mois civil de la vue et le paramètre du
// calendrier tant que l'agenda du moteur manque (D5). Les autres motifs (décret, événement, crise, nœud prêt)
// attendent l'agenda et les cartes du moteur.

import type { VueJoueur } from "../moteur/client";
import { MOIS_SESSION_EXTRAORDINAIRE } from "./calendrier";

export type MotifPause = "session_extraordinaire" | "publication" | "etude_rendue";

export function pausesDuMois(vue: VueJoueur): MotifPause[] {
  const motifs: MotifPause[] = [];
  if (vue.date.mois === MOIS_SESSION_EXTRAORDINAIRE) motifs.push("session_extraordinaire");
  if (vue.mois_de_resultats) motifs.push("publication");
  if (vue.etudes.rendues.some((e) => e.mois_rendu === vue.mois)) motifs.push("etude_rendue");
  return motifs;
}
