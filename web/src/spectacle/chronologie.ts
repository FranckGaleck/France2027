// Durées des moments spectaculaires, en millisecondes (docs/ux/j1-moments.md §3.3, §4.3, §5.3). Réglages d'affichage,
// pas des valeurs économiques ; tous s'annulent en mouvement réduit (M4).

export const CHRONOLOGIE = {
  une: {
    /** Voile de 0 à 55 %. */
    voile: 200,
    /** Vrille de la page (−540° → 0°, échelle 0,15 → 1,03). */
    vrille: 800,
    /** Retour lent de 1,03 à 1 ; le texte est entier et immobile dès la fin de la vrille. */
    pose: 2000,
  },
} as const;

/** Durée totale de la « une » (3 s au plus, G3). */
export const DUREE_UNE = CHRONOLOGIE.une.voile + CHRONOLOGIE.une.vrille + CHRONOLOGIE.une.pose;
