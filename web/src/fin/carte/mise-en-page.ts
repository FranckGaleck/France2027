// Mise en page de la carte de fin aux deux formats (docs/ux/j1-carte-de-fin.md §3 et §7.1 ; maquettes 24, 25, 30).
//
// Fonction pure du modèle, du format et d'une fonction de mesure du texte (celle du canvas en jeu, une mesure de test
// ailleurs) : elle rend les lignes de texte à dessiner et la boîte de chaque bloc. La mise en page est en flux, le pied
// suit le contenu ; `blocsDisjoints` contrôle la règle R-C9 (boîtes deux à deux disjointes, dans les marges et hors des
// zones masquées du format vertical). Les paliers et replis suivent le §3 : accroche au second palier, puis variante
// courte ; libellé court d'un événement ; points de suspension en dernier recours.

import type { FormatCarte, ModeleCarte } from "./modele";

export interface Police {
  readonly taille: number;
  readonly graisse: 400 | 600 | 700 | 800;
  readonly chiffres?: boolean;
}

/** Largeur d'un texte dans une police (pixels de la carte). */
export type Mesure = (texte: string, police: Police) => number;

export interface LigneTexte {
  readonly texte: string;
  readonly x: number;
  /** Haut de la ligne (le dessin utilise `textBaseline = "top"`). */
  readonly y: number;
  readonly police: Police;
  readonly couleur: "texte" | "texte2" | "surAccent";
  readonly aligne?: "gauche" | "droite";
}

export interface Rectangle {
  readonly x: number;
  readonly y: number;
  readonly l: number;
  readonly h: number;
}

export interface Bloc extends Rectangle {
  readonly nom: "entete" | "accroche" | "bilan" | "evenements" | "rejouer" | "mention" | "studio";
}

export interface Trait extends Rectangle {
  readonly couleur: "accent" | "texte" | "survol";
}

export interface MiseEnPage {
  readonly largeur: number;
  readonly hauteur: number;
  readonly aplats: readonly Trait[];
  readonly lignes: readonly LigneTexte[];
  readonly blocs: readonly Bloc[];
  /** Palier de l'accroche retenu (1, 2) ou 3 pour la variante courte. */
  readonly palier: 1 | 2 | 3;
}

interface Gabarit {
  readonly largeur: number;
  readonly hauteur: number;
  readonly hautEntete: number;
  readonly gauche: number;
  readonly droite: number;
  readonly hautCorps: number;
  readonly basPied: number;
  readonly accroche: readonly [number, number];
  readonly lignesAccroche: number;
}

export const GABARITS: Readonly<Record<FormatCarte, Gabarit>> = {
  carre: { largeur: 1080, hauteur: 1080, hautEntete: 96, gauche: 72, droite: 1008, hautCorps: 132, basPied: 1046, accroche: [64, 48], lignesAccroche: 2 },
  vertical: { largeur: 1080, hauteur: 1920, hautEntete: 250, gauche: 72, droite: 940, hautCorps: 286, basPied: 1500, accroche: [76, 62], lignesAccroche: 3 },
};

const INTERLIGNE = 1.25;
const ELLIPSE = "…";

/** Découpe gloutonne en lignes (mots entiers) ; `null` si un mot seul dépasse. */
export function couper(texte: string, largeur: number, police: Police, mesure: Mesure): string[] | null {
  const mots = texte.split(/\s+/).filter((m) => m !== "");
  const lignes: string[] = [];
  let courante = "";
  for (const mot of mots) {
    const essai = courante === "" ? mot : `${courante} ${mot}`;
    if (mesure(essai, police) <= largeur) {
      courante = essai;
      continue;
    }
    if (courante === "") return null;
    lignes.push(courante);
    courante = mot;
    if (mesure(mot, police) > largeur) return null;
  }
  if (courante !== "") lignes.push(courante);
  return lignes;
}

/** Une ligne, coupée par des points de suspension si elle ne tient pas (dernier recours). */
function uneLigne(texte: string, largeur: number, police: Police, mesure: Mesure): string {
  if (mesure(texte, police) <= largeur) return texte;
  let s = texte;
  while (s.length > 1 && mesure(`${s}${ELLIPSE}`, police) > largeur) s = s.slice(0, -1);
  return `${s.trimEnd()}${ELLIPSE}`;
}

export function miseEnPage(m: ModeleCarte, format: FormatCarte, mesure: Mesure): MiseEnPage {
  const g = GABARITS[format];
  const L = g.droite - g.gauche;
  const lignes: LigneTexte[] = [];
  const blocs: Bloc[] = [];
  const aplats: Trait[] = [{ x: 0, y: 0, l: g.largeur, h: g.hautEntete, couleur: "accent" }];

  // En-tête : nom du jeu à gauche, contexte à droite, sur une ligne, en bas du bandeau.
  const pTitre: Police = { taille: 34, graisse: 700 };
  const pContexte: Police = { taille: 30, graisse: 400 };
  const yEntete = g.hautEntete - (format === "vertical" ? 36 + 34 : (g.hautEntete - 34) / 2 + 34);
  lignes.push({ texte: m.titreJeu, x: g.gauche, y: yEntete, police: pTitre, couleur: "surAccent" });
  const largeurTitre = mesure(m.titreJeu, pTitre);
  const contexte = uneLigne(m.contexte, g.largeur - 2 * g.gauche - largeurTitre - 30, pContexte, mesure);
  lignes.push({ texte: contexte, x: g.largeur - g.gauche, y: yEntete + 3, police: pContexte, couleur: "surAccent", aligne: "droite" });
  blocs.push({ nom: "entete", x: 0, y: 0, l: g.largeur, h: g.hautEntete });

  // Accroche : premier palier, second palier (une ligne de plus), variante courte, puis suspension.
  let y = g.hautCorps;
  let palier: 1 | 2 | 3 = 1;
  let lignesAccroche: string[] | null = null;
  let pAccroche: Police = { taille: g.accroche[0], graisse: 800 };
  const essais: [1 | 2 | 3, string, number, number][] = [
    [1, m.accroche, g.accroche[0], g.lignesAccroche],
    [2, m.accroche, g.accroche[1], g.lignesAccroche + 1],
  ];
  if (m.accrocheCourte !== null) essais.push([3, m.accrocheCourte, g.accroche[1], g.lignesAccroche + 1]);
  for (const [p, texte, taille, max] of essais) {
    const police: Police = { taille, graisse: 800 };
    const coupe = couper(texte, L, police, mesure);
    if (coupe !== null && coupe.length <= max) {
      lignesAccroche = coupe;
      palier = p;
      pAccroche = police;
      break;
    }
  }
  if (lignesAccroche === null) {
    pAccroche = { taille: g.accroche[1], graisse: 800 };
    palier = 2;
    lignesAccroche = [uneLigne(m.accroche, L, pAccroche, mesure)];
  }
  const hAccroche = pAccroche.taille * 1.08;
  const debutAccroche = y;
  for (const texte of lignesAccroche) {
    lignes.push({ texte, x: g.gauche, y, police: pAccroche, couleur: "texte" });
    y += hAccroche;
  }
  blocs.push({ nom: "accroche", x: g.gauche, y: debutAccroche, l: L, h: y - debutAccroche });
  y += 22;

  // Bilan : en-tête (filet), puis grille 2 × 2.
  const debutBilan = y;
  aplats.push({ x: g.gauche, y, l: L, h: 3, couleur: "texte" });
  y += 3 + 14;
  const pTete: Police = { taille: 28, graisse: 400 };
  for (const texte of couper(m.teteBilan, L, pTete, mesure) ?? [uneLigne(m.teteBilan, L, pTete, mesure)]) {
    lignes.push({ texte, x: g.gauche, y, police: pTete, couleur: "texte2" });
    y += 28 * INTERLIGNE;
  }
  y += 14;
  const pLib: Police = { taille: 30, graisse: 400 };
  const pVal: Police = { taille: 52, graisse: 700, chiffres: true };
  const pEt: Police = { taille: 28, graisse: 400 };
  const colonne = (L - 40) / 2;
  const hCellule = 30 * INTERLIGNE + 52 * 1.1 + 28 * INTERLIGNE;
  m.indicateurs.forEach((ind, i) => {
    const x = g.gauche + (i % 2) * (colonne + 40);
    const yc = y + Math.floor(i / 2) * (hCellule + 14);
    lignes.push({ texte: uneLigne(ind.libelle, colonne, pLib, mesure), x, y: yc, police: pLib, couleur: "texte2" });
    const yv = yc + 30 * INTERLIGNE;
    if (ind.valeur === null) {
      lignes.push({ texte: uneLigne(m.nonPublie, colonne, pLib, mesure), x, y: yv + 14, police: pLib, couleur: "texte2" });
      return;
    }
    lignes.push({ texte: ind.valeur, x, y: yv, police: pVal, couleur: "texte" });
    const lv = mesure(ind.valeur, pVal);
    lignes.push({ texte: uneLigne(ind.unite, colonne - lv - 10, pLib, mesure), x: x + lv + 10, y: yv + 52 * 1.1 - 30 * INTERLIGNE, police: pLib, couleur: "texte" });
    if (ind.variation !== null) {
      lignes.push({ texte: uneLigne(ind.variation, colonne, pEt, mesure), x, y: yv + 52 * 1.1, police: pEt, couleur: "texte2" });
    }
  });
  y += 2 * hCellule + 14;
  blocs.push({ nom: "bilan", x: g.gauche, y: debutBilan, l: L, h: y - debutBilan });
  y += 26;

  // Événements : une ligne chacun, libellé court s'il le faut.
  const debutEvts = y;
  aplats.push({ x: g.gauche, y, l: L, h: 3, couleur: "texte" });
  y += 3 + 14;
  const pEvtMois: Police = { taille: 31, graisse: 700 };
  const pEvt: Police = { taille: 31, graisse: 400 };
  const colMois = 200;
  const hEvt = 31 * INTERLIGNE + 8;
  for (const ev of m.evenements) {
    lignes.push({ texte: ev.mois, x: g.gauche, y: y + 4, police: pEvtMois, couleur: "texte" });
    const place = L - colMois;
    const texte = mesure(ev.libelle, pEvt) <= place ? ev.libelle : uneLigne(ev.court, place, pEvt, mesure);
    lignes.push({ texte, x: g.gauche + colMois, y: y + 4, police: pEvt, couleur: "texte" });
    y += hEvt;
  }
  if (m.ligneFixe !== null) {
    lignes.push({ texte: uneLigne(m.ligneFixe, L, pEvt, mesure), x: g.gauche, y: y + 4, police: pEvt, couleur: "texte2" });
    y += hEvt;
  }
  blocs.push({ nom: "evenements", x: g.gauche, y: debutEvts, l: L, h: y - debutEvts });
  y += 26;

  // Rejouer : fond de survol, filet d'accent à gauche ; en vertical, le code sur sa propre ligne.
  if (m.rejouer !== null) {
    const pRej: Police = { taille: 30, graisse: 400 };
    const interieur = L - 8 - 2 * 18;
    const coupe = couper(m.rejouer, interieur, pRej, mesure) ?? [uneLigne(m.rejouer, interieur, pRej, mesure)];
    const debut = y;
    let yl = y + 14;
    for (const texte of coupe) {
      lignes.push({ texte, x: g.gauche + 8 + 18, y: yl, police: pRej, couleur: "texte" });
      yl += 30 * INTERLIGNE;
    }
    const h = yl + 14 - debut;
    aplats.push({ x: g.gauche, y: debut, l: L, h, couleur: "survol" }, { x: g.gauche, y: debut, l: 8, h, couleur: "accent" });
    blocs.push({ nom: "rejouer", x: g.gauche, y: debut, l: L, h });
    y = debut + h;
  }

  // Pied : mention (à gauche, sur une ou deux lignes) et studio (à droite), posé en bas, au-dessus de la zone masquée.
  const pPied: Police = { taille: 26, graisse: 400 };
  const pStudio: Police = { taille: 26, graisse: 600 };
  const lStudio = m.studio === null ? 0 : mesure(m.studio, pStudio) + 30;
  const lignesMention = couper(m.mention, L - lStudio, pPied, mesure) ?? [uneLigne(m.mention, L - lStudio, pPied, mesure)];
  const hMention = lignesMention.length * 26 * 1.3;
  const yPied = Math.max(y + 18, g.basPied - hMention);
  lignesMention.forEach((texte, i) => {
    lignes.push({ texte, x: g.gauche, y: yPied + i * 26 * 1.3, police: pPied, couleur: "texte2" });
  });
  blocs.push({ nom: "mention", x: g.gauche, y: yPied, l: Math.max(...lignesMention.map((x) => mesure(x, pPied))), h: hMention });
  if (m.studio !== null) {
    lignes.push({ texte: m.studio, x: g.droite, y: yPied, police: pStudio, couleur: "texte", aligne: "droite" });
    blocs.push({ nom: "studio", x: g.droite - mesure(m.studio, pStudio), y: yPied, l: mesure(m.studio, pStudio), h: 26 * 1.3 });
  }

  return { largeur: g.largeur, hauteur: g.hauteur, aplats, lignes, blocs, palier };
}

const disjoints = (a: Rectangle, b: Rectangle): boolean =>
  a.x + a.l <= b.x || b.x + b.l <= a.x || a.y + a.h <= b.y || b.y + b.h <= a.y;

/** Défauts de la règle R-C9 : blocs qui se recouvrent, ou qui sortent des marges et des zones sûres. */
export function defautsRC9(p: MiseEnPage, format: FormatCarte): string[] {
  const g = GABARITS[format];
  const defauts: string[] = [];
  p.blocs.forEach((a, i) => {
    p.blocs.slice(i + 1).forEach((b) => {
      if (!disjoints(a, b)) defauts.push(`${a.nom} recouvre ${b.nom}`);
    });
    if (a.nom === "entete") return;
    if (a.x < g.gauche - 0.5 || a.x + a.l > g.droite + 0.5) defauts.push(`${a.nom} hors des marges latérales`);
    if (a.y + a.h > g.basPied + 0.5) defauts.push(`${a.nom} sous la limite basse`);
  });
  return defauts;
}
