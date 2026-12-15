// Règles d'affichage des bulles du guide (docs/ux/j1-parcours.md §5). Pures ; la file (ordre du script, bulles déjà
// vues) est tenue par l'état du jeu (`Jeu.premiereBulle`, dev-interface).

/** Dernier mois de jeu (1 à 12) où une bulle peut paraître : après « À vous », plus aucune. */
export const DERNIER_MOIS_DES_BULLES = 7;

export interface ContexteBulle {
  /** Mois de jeu, de 1 à 12 (`VueJoueur.mois + 1`). */
  readonly moisDeJeu: number;
  /** Un moment spectaculaire est à l'écran. */
  readonly moment: boolean;
  /** Une pause « décision en attente » vient de s'ouvrir. */
  readonly pauseDecision: boolean;
  /** Une prévision est en cours de calcul. */
  readonly previsionEnCours: boolean;
  /** Le guide est coupé (« Options » au lancement, ou menu). */
  readonly guideCoupe: boolean;
}

/** Une bulle peut-elle paraître maintenant ? Au plus une à la fois : la suivante attend la fermeture de la première. */
export function bulleAffichable(c: ContexteBulle): boolean {
  return !c.guideCoupe && !c.moment && !c.pauseDecision && !c.previsionEnCours && c.moisDeJeu <= DERNIER_MOIS_DES_BULLES;
}
