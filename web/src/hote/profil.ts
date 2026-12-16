// Profil `large` ou `mobile` (ADR 0010, point 1.1) et réglages qu'il commande (points 1.4 et 1.5).
//
// Détection par les fonctionnalités du navigateur seulement : un pointeur grossier sans survol, ou une fenêtre de
// moins de 1 024 px CSS. Le user agent n'est jamais lu. Le profil est fixé une fois, au démarrage.
//
// Le profil ne change que la mise en page, le nombre K de Workers de prévision et l'ordre des calculs
// d'arrière-plan. K ne change aucun résultat (égalité « parallèle = séquentiel » au bit près, ADR 0003, A4a-19), et
// l'ordre des calculs non plus : une prévision non préparée d'avance est calculée à la demande, à l'identique.

import type { Horizon } from "../moteur/types";
import { HORIZONS } from "../moteur/types";
import type { Profil } from "./hote";

/** Requête média du pointeur grossier sans survol (téléphone, tablette sans souris). */
export const REQUETE_TACTILE = "(pointer: coarse) and (hover: none)";

/** Largeur de fenêtre, en px CSS, sous laquelle le profil est `mobile`. */
export const LARGEUR_MOBILE = 1024;

/** Ce que la détection lit du navigateur, et rien d'autre (jamais l'agent utilisateur). */
export interface EnvironnementProfil {
  readonly correspond: (requete: string) => boolean;
  readonly largeur: number;
}

export function detecterProfil(env: EnvironnementProfil): Profil {
  return env.correspond(REQUETE_TACTILE) || env.largeur < LARGEUR_MOBILE ? "mobile" : "large";
}

/** Environnement du navigateur courant ; `large` par défaut hors navigateur. */
export function environnementNavigateur(): EnvironnementProfil {
  const w = globalThis as unknown as Partial<Window>;
  return {
    correspond: (requete) => (typeof w.matchMedia === "function" ? w.matchMedia(requete).matches : false),
    largeur: typeof w.innerWidth === "number" ? w.innerWidth : LARGEUR_MOBILE,
  };
}

/** Réglages de performance tirés du profil. Aucun ne change un résultat. */
export interface ReglagesProfil {
  /**
   * Nombre de Workers de prévision, au sens de `ouvrirPartie` : `mobile` → 2, fixe (ADR 0010, point 1.4) ;
   * `large` → `"auto"`, la formule de l'ADR 0003-A4a (point 18), inchangée.
   */
  readonly workersPrevision: number | "auto";
  /**
   * Horizons que la session prépare d'avance, en fond, après chaque mois. Sur `mobile`, la projection `Ans10` est
   * calculée à la demande seulement, jamais d'avance (ADR 0010, point 1.5).
   */
  readonly horizonsDeFond: readonly Horizon[];
}

/** K du profil mobile : `dev-perf` peut le changer sur mesures (J1-DIF-PERF), sans changer aucun résultat. */
export const K_MOBILE = 2;

export function reglagesProfil(profil: Profil): ReglagesProfil {
  if (profil === "mobile") {
    return { workersPrevision: K_MOBILE, horizonsDeFond: HORIZONS.filter((h) => h !== "Ans10") };
  }
  return { workersPrevision: "auto", horizonsDeFond: HORIZONS };
}
