// Écriture des nombres (docs/ux/j1-chiffres.md §5) : virgule décimale, espace fine insécable pour les milliers,
// signe moins U+2212, unité toujours écrite. Règle d'affichage seulement : aucune valeur n'est calculée ici, le
// nombre reçu est seulement arrondi et mis en forme (le passage d'une part à des pour cent est un changement d'unité).

import { t } from "../i18n/t";

const MOINS = "−";
const FINE = " ";

/** Écrit `|v|` avec `decimales` chiffres après la virgule, milliers groupés. */
function absolu(v: number, decimales: number): string {
  const [entier = "0", fraction] = Math.abs(v).toFixed(decimales).split(".");
  const groupe = entier.replace(/\B(?=(\d{3})+(?!\d))/g, FINE);
  return fraction === undefined ? groupe : `${groupe},${fraction}`;
}

/** Nombre en français ; `signe` : toujours écrire le signe, même pour zéro arrondi (signe de la valeur non arrondie). */
export function nombre(v: number, decimales: number, signe = false): string {
  const corps = absolu(v, decimales);
  const negatif = v < 0 || Object.is(v, -0);
  if (negatif) {
    // Un zéro arrondi garde le signe de la valeur non arrondie, mais seulement quand le signe est demandé.
    return signe || /[1-9]/.test(corps) ? `${MOINS}${corps}` : corps;
  }
  return signe ? `+${corps}` : corps;
}

/** Montant en euros : milliards (0,1), millions, ou euros, selon l'ordre de grandeur. */
export function euros(v: number, signe = false): string {
  const a = Math.abs(v);
  if (a >= 1e9) return t("format.milliards_euros", { v: nombre(v / 1e9, 1, signe) });
  if (a >= 1e7) return t("format.millions_euros", { v: nombre(v / 1e6, 0, signe) });
  if (a >= 1e6) return t("format.millions_euros", { v: nombre(v / 1e6, 1, signe) });
  return t("format.euros", { v: nombre(v, 0, signe) });
}

/** Part (0,075) écrite en pour cent (7,5 %). */
export function pourcent(v: number, decimales = 1, signe = false): string {
  return t("format.pourcent", { v: nombre(v * 100, decimales, signe) });
}

/** Différence de parts écrite en points (−0,3 point). */
export function points(v: number, decimales = 1): string {
  return t("format.points", { v: nombre(v * 100, decimales, true) });
}

/** Effectif de foyers : en millions au-delà d'un million, sinon en unités. */
export function foyers(n: number): string {
  if (Math.abs(n) >= 1e6) return t("format.millions_foyers", { v: nombre(n / 1e6, 1) });
  return t("format.foyers", { v: nombre(n, 0) });
}

/** Valeur dans l'unité du registre (`part`, `euros`, autres sans dimension). */
export function selonUnite(v: number, unite: string, signe = false): string {
  if (unite === "part") return pourcent(v, 2, signe);
  if (unite === "euros") return t("format.euros", { v: nombre(v, 0, signe) });
  return nombre(v, 4, signe);
}
