// Rendu Canvas 2D de la carte (adapté de third_party/europe-civilization/web/js/render/map.js, MIT, voir hex.ts).
// Un aplat par territoire : les cases d'une classe sont dessinées d'un seul tracé (Path2D, par bandes de lignes),
// puis les contours des régions, les cadres des encarts outre-mer et le territoire survolé.

import type { Camera } from "./camera";
import { classerCases, LIGNES_PAR_BANDE, type ClasseCases } from "./cases";
import { COULEUR_MER, COULEUR_PAYS_VOISINS, COULEUR_SANS_DONNEE, css, type Rgb } from "./couleurs";
import type { CarteDonnees } from "./donnees";
import { makeGrid, type Grille } from "./hex";

/** Les sommets sont dilatés de 3 % pour que deux cases voisines du même aplat ne laissent aucune couture. */
const DILATATION = 1.03;

export interface PreparationRendu {
  carte: CarteDonnees;
  grille: Grille;
  /** Chemins des cases : [classe][bande]. */
  chemins: (Path2D | null)[][];
  contours: Path2D[];
  cadres: { nom: string; cadre: readonly [number, number, number, number] }[];
}

export function preparerRendu(carte: CarteDonnees): PreparationRendu {
  const g = carte.grille;
  const grille = makeGrid({ radius: g.rayon, cols: g.colonnes, rows: g.lignes });
  const classes: ClasseCases[] = classerCases(carte);
  const chemins = classes.map((c) =>
    c.bandes.map((cases) => {
      if (cases.length === 0) return null;
      const p = new Path2D();
      for (const i of cases) {
        const cx = grille.cx(i);
        const cy = grille.cy(i);
        grille.corners.forEach(([dx, dy], k) => {
          if (k === 0) p.moveTo(cx + dx * DILATATION, cy + dy * DILATATION);
          else p.lineTo(cx + dx * DILATATION, cy + dy * DILATATION);
        });
        p.closePath();
      }
      return p;
    }),
  );
  const contours = carte.contours.map((c) => {
    const p = new Path2D();
    for (const anneau of c.anneaux) {
      for (let k = 0; k + 1 < anneau.length; k += 2) {
        const x = anneau[k] ?? 0;
        const y = anneau[k + 1] ?? 0;
        if (k === 0) p.moveTo(x, y);
        else p.lineTo(x, y);
      }
      p.closePath();
    }
    return p;
  });
  const cadres = carte.encarts.map((e) => ({ nom: e.nom, cadre: e.cadre }));
  return { carte, grille, chemins, contours, cadres };
}

export interface EtatDessin {
  camera: Camera;
  dpr: number;
  /** Couleur de l'aplat de chaque territoire (même ordre que territoires.json) ; null = sans donnée. */
  couleurs: readonly (Rgb | null)[];
  /** Indice du territoire survolé, ou -1. */
  survol: number;
}

const COULEUR_CONTOUR = "rgba(16, 28, 44, 0.62)";
const COULEUR_CONTOUR_SURVOL = "#0b1320";

export function dessiner(ctx: CanvasRenderingContext2D, prep: PreparationRendu, etat: EtatDessin): void {
  const { camera: cam, dpr } = etat;
  const s = cam.scale;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.fillStyle = COULEUR_MER;
  ctx.fillRect(0, 0, cam.w, cam.h);

  const vue = cam.view();
  const { r0, r1 } = prep.grille.range(vue.x0, vue.y0, vue.x1, vue.y1);
  const b0 = Math.trunc(r0 / LIGNES_PAR_BANDE);
  const b1 = Math.trunc(r1 / LIGNES_PAR_BANDE);

  ctx.setTransform(dpr * s, 0, 0, dpr * s, dpr * (cam.w / 2 - cam.x * s), dpr * (cam.h / 2 - cam.y * s));

  // Fond des encarts outre-mer : un cadre posé en mer, avec sa propre échelle.
  ctx.fillStyle = "#e6eaee";
  for (const { cadre } of prep.cadres) ctx.fillRect(cadre[0], cadre[1], cadre[2] - cadre[0], cadre[3] - cadre[1]);

  const voisins = prep.carte.territoires.length;
  for (let classe = 0; classe < prep.chemins.length; classe++) {
    const couleur = classe === voisins ? null : (etat.couleurs[classe] ?? null);
    ctx.fillStyle = classe === voisins ? COULEUR_PAYS_VOISINS : couleur ? css(couleur) : COULEUR_SANS_DONNEE;
    const bandes = prep.chemins[classe];
    if (!bandes) continue;
    for (let b = b0; b <= b1; b++) {
      const chemin = bandes[b];
      if (chemin) ctx.fill(chemin);
    }
  }

  ctx.lineJoin = "round";
  ctx.strokeStyle = COULEUR_CONTOUR;
  ctx.lineWidth = 1 / s;
  prep.contours.forEach((p, i) => {
    if (prep.carte.territoires[etat.survol]?.id !== prep.carte.contours[i]?.territoire) ctx.stroke(p);
  });
  if (etat.survol >= 0) {
    ctx.strokeStyle = COULEUR_CONTOUR_SURVOL;
    ctx.lineWidth = 2.6 / s;
    prep.contours.forEach((p, i) => {
      if (prep.carte.territoires[etat.survol]?.id === prep.carte.contours[i]?.territoire) ctx.stroke(p);
    });
  }

  ctx.strokeStyle = "#5b6673";
  ctx.lineWidth = 1.2 / s;
  for (const { cadre } of prep.cadres) ctx.strokeRect(cadre[0], cadre[1], cadre[2] - cadre[0], cadre[3] - cadre[1]);

  // Noms des encarts, en pixels écran.
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.font = "12px system-ui, sans-serif";
  ctx.fillStyle = "#2b3440";
  ctx.textBaseline = "top";
  for (const { nom, cadre } of prep.cadres) {
    const [sx, sy] = cam.toScreen(cadre[0], cadre[1]);
    // Le nom n'est écrit que s'il tient dans le cadre (sinon les noms se chevauchent en vue d'ensemble).
    if (ctx.measureText(nom).width + 8 <= (cadre[2] - cadre[0]) * s) ctx.fillText(nom, sx + 4, sy + 4);
  }
}
