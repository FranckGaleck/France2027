// Durées d'affichage de la révélation (retours-par-decision.md A7, valeurs d'interface réglées par dev-ux). Ce sont
// des réglages de mise en scène, pas des valeurs économiques ; toutes s'annulent en mouvement réduit.

export const DUREES_REVELATION = {
  /** Temps 1 → 2 : la valeur du monde tombe 3 s après l'affichage des avis (sauf geste du joueur). */
  attenteChute: 3000,
  /** Chute du triangle (CSS, `revelation.css`). */
  chute: 500,
  /** Apparition du crochet de rejeu (CSS). */
  crochet: 300,
} as const;
