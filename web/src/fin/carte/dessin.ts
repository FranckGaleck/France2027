// Dessin de la carte de fin dans un `<canvas>` du fil principal, puis PNG par `toBlob` (ADR 0010, points 2.1, 2.3,
// 2.4 et 2.6). Aucune requête réseau, aucune métadonnée ajoutée. Le canvas est remis à 0 × 0 après usage (iOS plafonne
// la mémoire des canvas).
//
// Polices : l'ADR 0010 (point 2.3) demande des polices embarquées (woff2, licence libre) choisies par
// directeur-artistique. Elles n'existent pas encore : `POLICES_CARTE` prend la pile du thème, et `policesPretes`
// attend `document.fonts.load` pour chaque graisse. Quand les polices embarquées arriveront, seule `POLICES_CARTE`
// change ; si l'une manque, la carte n'est pas générée (jamais de police du système en repli).

import { INTERFACE, TYPOGRAPHIE } from "../../theme";
import { type Mesure, miseEnPage, type Police } from "./mise-en-page";
import type { FormatCarte, ModeleCarte } from "./modele";

export const POLICES_CARTE = { texte: TYPOGRAPHIE.famille, chiffres: TYPOGRAPHIE.familleChiffres } as const;

const COULEURS = {
  texte: INTERFACE.texte,
  texte2: INTERFACE.texteSecondaire,
  surAccent: INTERFACE.accentSurTexte,
  accent: INTERFACE.accent,
  survol: INTERFACE.survol,
} as const;

function css(p: Police): string {
  return `${String(p.graisse)} ${String(p.taille)}px ${p.chiffres === true ? POLICES_CARTE.chiffres : POLICES_CARTE.texte}`;
}

/** Charge chaque graisse employée ; `false` si une police déclarée manque. */
export async function policesPretes(): Promise<boolean> {
  if (typeof document === "undefined" || !("fonts" in document)) return true;
  try {
    const graisses = [400, 600, 700, 800];
    await Promise.all([
      ...graisses.map((g) => document.fonts.load(`${String(g)} 30px ${POLICES_CARTE.texte}`)),
      document.fonts.load(`700 52px ${POLICES_CARTE.chiffres}`),
    ]);
    return true;
  } catch {
    return false;
  }
}

/** Mesure d'un contexte 2D (sert à la mise en page et aux tests de rendu). */
export function mesureCanvas(ctx: CanvasRenderingContext2D): Mesure {
  return (texte, police) => {
    ctx.font = css(police);
    return ctx.measureText(texte).width;
  };
}

/** Dessine la carte et rend le PNG. Lève une erreur si le canvas est refusé (repli texte de l'écran). */
export async function dessinerCarte(modele: ModeleCarte, format: FormatCarte): Promise<Blob> {
  const canvas = document.createElement("canvas");
  const ctx = canvas.getContext("2d");
  if (ctx === null) throw new Error("canvas 2D indisponible");
  try {
    const page = miseEnPage(modele, format, mesureCanvas(ctx));
    canvas.width = page.largeur;
    canvas.height = page.hauteur;
    ctx.fillStyle = INTERFACE.surface;
    ctx.fillRect(0, 0, page.largeur, page.hauteur);
    for (const a of page.aplats) {
      ctx.fillStyle = COULEURS[a.couleur];
      ctx.fillRect(a.x, a.y, a.l, a.h);
    }
    ctx.textBaseline = "top";
    for (const l of page.lignes) {
      ctx.font = css(l.police);
      ctx.fillStyle = COULEURS[l.couleur];
      ctx.textAlign = l.aligne === "droite" ? "right" : "left";
      ctx.fillText(l.texte, l.x, l.y);
    }
    return await new Promise<Blob>((resoudre, rejeter) => {
      canvas.toBlob((b) => {
        if (b === null) rejeter(new Error("encodage PNG refusé"));
        else resoudre(b);
      }, "image/png");
    });
  } finally {
    canvas.width = 0;
    canvas.height = 0;
  }
}
