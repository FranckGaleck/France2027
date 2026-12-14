// Jetons d'interface. Principe (docs/ux/palette.md, réserve R5 de la neutralité) : aucune teinte d'interface ne
// renvoie à une famille politique ni ne dit « bien » ou « mal ». Les états passent par l'icône, le libellé et la
// forme, jamais par un rouge/vert. Gris froids pour le fond et le texte ; violet profond pour l'accent ; une seule
// teinte (sarcelle) réservée aux partis fictifs, et à eux seuls.

export const INTERFACE = {
  fond: "#f6f7f9",
  surface: "#ffffff",
  texte: "#14181d",
  texteSecondaire: "#444d57",
  bordure: "#5b6673",
  bordureLegere: "#dde1e5",
  accent: "#4c276e",
  accentSurTexte: "#ffffff",
  focus: "#4c276e",
  survol: "#ece8f1",
  selection: "#d9cde6",
  desactive: "#8a929b",
  /** Avertissement et erreur d'interface : même teinte d'encre ambrée, distinguées par icône et libellé. */
  attention: "#6b4300",
  attentionFond: "#fbedd5",
} as const;

/** Teinte réservée aux partis fictifs (content/partis.yaml) et à eux seuls : aucun calque ni état ne l'emploie. */
export const COULEUR_PARTIS_FICTIFS = "#1b6f7a" as const;

/** Fonds de carte (hors aplats d'information), repris de la carte du J0. */
export const FONDS_CARTE = {
  mer: "#f1f3f5",
  paysVoisins: "#d5d8dc",
  sansDonnee: "#e3e5e8",
  contour: "#5b6673",
} as const;

export const TYPOGRAPHIE = {
  famille: 'system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif',
  familleChiffres: 'ui-monospace, "SF Mono", Menlo, Consolas, monospace',
  tailles: { petite: "0.8rem", base: "1rem", grande: "1.25rem", titre: "1.6rem" },
} as const;

export const ESPACEMENTS = { xs: 4, s: 8, m: 12, l: 16, xl: 24 } as const;
