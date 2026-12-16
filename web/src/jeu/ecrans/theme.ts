// Jetons du thème passés en propriétés CSS (aucune couleur en dur dans la feuille de style ; docs/ux/palette.md).

import { INTERFACE, TYPOGRAPHIE } from "../../theme";

export const STYLE_THEME: Readonly<Record<string, string>> = {
  "--fond": INTERFACE.fond,
  "--surface": INTERFACE.surface,
  "--texte": INTERFACE.texte,
  "--texte-2": INTERFACE.texteSecondaire,
  "--bordure": INTERFACE.bordure,
  "--bordure-legere": INTERFACE.bordureLegere,
  "--accent": INTERFACE.accent,
  "--sur-accent": INTERFACE.accentSurTexte,
  "--focus": INTERFACE.focus,
  "--survol": INTERFACE.survol,
  "--selection": INTERFACE.selection,
  "--desactive": INTERFACE.desactive,
  "--attention": INTERFACE.attention,
  "--attention-fond": INTERFACE.attentionFond,
  "--famille": TYPOGRAPHIE.famille,
  "--famille-chiffres": TYPOGRAPHIE.familleChiffres,
};
