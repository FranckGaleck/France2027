// Jetons du thème passés en propriétés CSS (aucune couleur en dur dans les feuilles de style de dev-ux) : palette de
// web/src/theme/jetons.ts, la même que docs/ux/maquettes/maquettes.css.

import { INTERFACE, TYPOGRAPHIE } from "../theme";

export const STYLE_THEME: Readonly<Record<string, string>> = {
  "--fond": INTERFACE.fond,
  "--surface": INTERFACE.surface,
  "--texte": INTERFACE.texte,
  "--texte-2": INTERFACE.texteSecondaire,
  "--bordure-legere": INTERFACE.bordureLegere,
  "--bordure": INTERFACE.bordure,
  "--accent": INTERFACE.accent,
  "--sur-accent": INTERFACE.accentSurTexte,
  "--focus": INTERFACE.focus,
  "--survol": INTERFACE.survol,
  "--famille": TYPOGRAPHIE.famille,
  "--famille-chiffres": TYPOGRAPHIE.familleChiffres,
};
