// Images clés des trois moments spectaculaires (tâche J1-UX3, ux-designer) et contrôle statique de la règle R-C9.
// Outil de documentation, hors build et hors tests ; aucune dépendance, aucun navigateur, aucun réseau.
//
// Usage, depuis la racine du dépôt :  node docs/ux/maquettes/moments.mjs
// Écrit captures/31-*.svg (hémicycle), 32-*.svg (carte qui s'allume), 33-*.svg (« une » de journal), puis, pour
// chaque image dont la mise en page est à l'échelle 1, vérifie :
//   1. les blocs (data-bloc) sont deux à deux disjoints, et les sous-blocs d'un même bloc aussi ;
//   2. chaque bloc est dans la zone permise du format (16:9 : marges de 72 px sur les côtés, 96 px en haut sous
//      l'en-tête, 40 px en bas ; 9:16 : zones sûres de j1-carte-de-fin.md §7.1, haut 250, bas 420, droite 140) ;
//   3. aucun texte ne dépasse son nombre de lignes permis.
// Les largeurs de texte sont estimées par excès (largeur moyenne d'un caractère par police, en fraction du corps) :
// le contrôle est prudent, il ne remplace pas le test au rendu de dev-ux et qa (polices embarquées).
// Sortie : une ligne par image, puis « 0 défaut » ou la liste ; code de sortie 1 en cas de défaut.
//
// Les valeurs affichées sont des exemples fictifs ; les sièges de l'exemple reprennent l'ordre de grandeur de
// POL-003 sous des noms de groupe neutres (A à F, « Div. »). Les vraies valeurs viennent du moteur.
import { mkdirSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const ici = dirname(fileURLToPath(import.meta.url));
const sortie = join(ici, "captures");
mkdirSync(sortie, { recursive: true });

// Jetons de web/src/theme/jetons.ts et échelles de docs/ux/palette.md : aucune autre teinte.
const C = {
  fond: "#f6f7f9", surface: "#ffffff", texte: "#14181d", texte2: "#444d57", bordure: "#5b6673",
  bordureLegere: "#dde1e5", accent: "#4c276e", surAccent: "#ffffff", survol: "#ece8f1", desactive: "#8a929b",
  div: ["#4c276e", "#825ea9", "#b5a0cf", "#eeeeee", "#c2a678", "#966800", "#5d3200"],
  mer: "#f1f3f5",
};
const SANS = "system-ui, 'DejaVu Sans', 'Segoe UI', Roboto, Arial, sans-serif";
const SERIF = "Georgia, 'DejaVu Serif', 'Times New Roman', serif";
const MONO = "ui-monospace, 'DejaVu Sans Mono', Menlo, Consolas, monospace";
// Largeur moyenne d'un caractère, en fraction du corps, prise par excès.
const POLICES = {
  sans: { f: SANS, k: 0.58, w: 400 }, sansB: { f: SANS, k: 0.66, w: 700 },
  serifB: { f: SERIF, k: 0.68, w: 700 }, serifI: { f: SERIF, k: 0.56, w: 400, i: true },
  mono: { f: MONO, k: 0.62, w: 400 }, monoB: { f: MONO, k: 0.62, w: 700 },
};
const FORMATS = {
  "169": { w: 1920, h: 1080, zone: { x0: 72, y0: 96, x1: 1848, y1: 1040 } },
  "916": { w: 1080, h: 1920, zone: { x0: 72, y0: 250, x1: 940, y1: 1500 } },
};

const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const nb = (n) => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, " ");
const largeur = (s, taille, p) => [...s].length * taille * POLICES[p].k;

function couper(texte, taille, p, max) {
  const mots = texte.split(" ");
  const lignes = [];
  let l = "";
  for (const m of mots) {
    const essai = l ? l + " " + m : m;
    if (largeur(essai, taille, p) <= max || !l) l = essai;
    else { lignes.push(l); l = m; }
  }
  if (l) lignes.push(l);
  return lignes;
}

class Scene {
  constructor(nom, format, { verifier = true, zone = null } = {}) {
    Object.assign(this, { nom, format, verifier, ...FORMATS[format] });
    if (zone) this.zone = { ...this.zone, ...zone };
    this.el = [];
    this.blocs = [];
    this.defauts = [];
  }
  add(s) { this.el.push(s); }
  bloc(nom, x0, y0, x1, y1, { parent = null, exempt = false } = {}) {
    this.blocs.push({ nom, x0, y0, x1, y1, parent, exempt });
  }
  // Texte en flux : renvoie la hauteur occupée. `bloc` : nom du bloc enregistré (null : pas de bloc).
  texte({ x, y, larg, texte, taille, p = "sans", lh = 1.18, max = 9, couleur = C.texte, ancre = "start",
    bloc = null, parent = null, exempt = false }) {
    const lignes = couper(texte, taille, p, larg);
    if (lignes.length > max) this.defauts.push(`« ${texte.slice(0, 40)}… » sur ${lignes.length} lignes (au plus ${max})`);
    const P = POLICES[p];
    const pas = taille * lh;
    lignes.forEach((l, i) => {
      this.add(`<text x="${x}" y="${(y + i * pas + taille * 0.86).toFixed(1)}" font-family="${P.f}" font-size="${taille}" font-weight="${P.w}"${P.i ? ' font-style="italic"' : ""} fill="${couleur}" text-anchor="${ancre}">${esc(l)}</text>`);
    });
    const lmax = Math.max(...lignes.map((l) => largeur(l, taille, p)));
    if (lmax > larg + 1) this.defauts.push(`« ${texte.slice(0, 40)}… » déborde de sa largeur (${lmax.toFixed(0)} > ${larg})`);
    const h = lignes.length * pas;
    const x0 = ancre === "end" ? x - lmax : ancre === "middle" ? x - lmax / 2 : x;
    if (bloc) this.bloc(bloc, x0, y, x0 + lmax, y + h, { parent, exempt });
    return h;
  }
  entete(gauche, droite) {
    if (this.format === "169") {
      this.add(`<rect width="${this.w}" height="96" fill="${C.accent}"/>`);
      this.texte({ x: 72, y: 28, larg: 700, texte: gauche, taille: 34, p: "sansB", couleur: C.surAccent, max: 1, bloc: "entete", exempt: true });
      this.texte({ x: this.w - 72, y: 30, larg: 900, texte: droite, taille: 30, couleur: C.surAccent, ancre: "end", max: 1, bloc: "entete-droite", exempt: true });
    } else {
      // Vertical : l'en-tête occupe la zone haute masquée (250 px) ; il n'y porte rien d'essentiel.
      this.add(`<rect width="${this.w}" height="250" fill="${C.accent}"/>`);
      this.texte({ x: 72, y: 150, larg: 420, texte: gauche, taille: 34, p: "sansB", couleur: C.surAccent, max: 1, bloc: "entete", exempt: true });
      this.texte({ x: 940, y: 152, larg: 440, texte: droite, taille: 30, couleur: C.surAccent, ancre: "end", max: 1, bloc: "entete-droite", exempt: true });
    }
  }
  controler() {
    if (!this.verifier) return;
    const T = 1;
    const z = this.zone;
    for (const b of this.blocs) {
      if (b.exempt || b.parent) continue;
      if (b.x0 < z.x0 - T || b.y0 < z.y0 - T || b.x1 > z.x1 + T || b.y1 > z.y1 + T)
        this.defauts.push(`${b.nom} hors zone : [${b.x0.toFixed(0)},${b.y0.toFixed(0)} → ${b.x1.toFixed(0)},${b.y1.toFixed(0)}]`);
    }
    for (const b of this.blocs.filter((x) => x.parent)) {
      const p = this.blocs.find((x) => x.nom === b.parent);
      if (p && (b.x0 < p.x0 - T || b.y0 < p.y0 - T || b.x1 > p.x1 + T || b.y1 > p.y1 + T))
        this.defauts.push(`${b.nom} sort de ${b.parent}`);
    }
    for (let a = 0; a < this.blocs.length; a++)
      for (let d = a + 1; d < this.blocs.length; d++) {
        const p = this.blocs[a], q = this.blocs[d];
        if (p.parent !== q.parent) continue;
        const w = Math.min(p.x1, q.x1) - Math.max(p.x0, q.x0), h = Math.min(p.y1, q.y1) - Math.max(p.y0, q.y0);
        if (w > T && h > T) this.defauts.push(`${p.nom} recouvre ${q.nom} (${w.toFixed(0)} × ${h.toFixed(0)} px)`);
      }
  }
  svg() {
    return `<svg xmlns="http://www.w3.org/2000/svg" width="${this.w}" height="${this.h}" viewBox="0 0 ${this.w} ${this.h}" role="img" aria-label="${esc(this.nom)}">\n<rect width="${this.w}" height="${this.h}" fill="${C.surface}"/>\n${this.el.join("\n")}\n</svg>\n`;
  }
}

const MENTION = "Jeu de simulation · partis fictifs · monde tiré au hasard";

function mention(s, y, texte = MENTION) {
  const larg = s.zone.x1 - s.zone.x0;
  return s.texte({ x: s.zone.x0, y, larg, texte, taille: 26, couleur: C.texte2, max: 2, bloc: "mention" });
}

// ---------------------------------------------------------------------------------------------------------------
// 1. Hémicycle
// ---------------------------------------------------------------------------------------------------------------

// Places : rangées concentriques, places par rangée proportionnelles au rayon, puis tri par angle (de gauche à
// droite vu du perchoir) et attribution aux groupes dans l'ordre de l'hémicycle (donnée de contenu, jamais le
// résultat du vote). Dans un groupe : pour, abstention, contre, ne prend pas part, de gauche à droite.
function places(total, rangees, rIn, rOut) {
  const r = Array.from({ length: rangees }, (_, i) => rIn + (i * (rOut - rIn)) / (rangees - 1));
  const somme = r.reduce((a, b) => a + b, 0);
  const n = r.map((x) => Math.floor((total * x) / somme));
  for (let i = rangees - 1, reste = total - n.reduce((a, b) => a + b, 0); reste > 0; i = (i - 1 + rangees) % rangees, reste--) n[i]++;
  const pl = [];
  r.forEach((ri, i) => {
    for (let j = 0; j < n[i]; j++) {
      const th = Math.PI - ((j + 0.5) * Math.PI) / n[i];
      pl.push({ th, r: ri });
    }
  });
  pl.sort((a, b) => b.th - a.th || a.r - b.r);
  const dr = (rOut - rIn) / (rangees - 1);
  const pasMin = Math.min(...r.map((ri, i) => (Math.PI * ri) / n[i]));
  return { pl, rayon: 0.42 * Math.min(dr, pasMin) };
}

function siege(x, y, rs, etat) {
  const f = (v) => v.toFixed(1);
  switch (etat) {
    case "pour": return `<circle cx="${f(x)}" cy="${f(y)}" r="${f(rs)}" fill="${C.accent}"/>`;
    case "contre": return `<circle cx="${f(x)}" cy="${f(y)}" r="${f(rs * 0.8)}" fill="${C.surface}" stroke="${C.texte}" stroke-width="${f(rs * 0.4)}"/>`;
    case "abstention": return `<circle cx="${f(x)}" cy="${f(y)}" r="${f(rs * 0.86)}" fill="${C.surface}" stroke="${C.texte}" stroke-width="${f(rs * 0.22)}"/><circle cx="${f(x)}" cy="${f(y)}" r="${f(rs * 0.36)}" fill="${C.texte}"/>`;
    default: return `<circle cx="${f(x)}" cy="${f(y)}" r="${f(rs * 0.7)}" fill="${C.bordureLegere}"/>`; // vide, ne prend pas part
  }
}

const CHRONO_H = { entree: 0.25, pasGroupe: 0.25, dureeGroupe: 0.35, decompte: 2.1, dureeBarre: 0.3, issue: 2.4, dureeIssue: 0.25, fin: 3.0 };

function dessinerHemicycle(s, d, t, { cx, cy, rOut, rIn, rangees, labelR }) {
  const { pl, rayon } = places(577, rangees, rIn, rOut);
  let k = 0;
  const etiquettes = [];
  const parties = d.groupes.filter((g) => g.sieges > 0);
  parties.forEach((g, gi) => {
    const sienne = pl.slice(k, k + g.sieges);
    k += g.sieges;
    const ordre = d.censure
      ? [["pour", g.pour], ["npp", g.sieges - g.pour]]
      : [["pour", g.pour], ["abstention", g.abstention], ["contre", g.contre], ["npp", g.sieges - g.pour - g.abstention - g.contre]];
    const etats = ordre.flatMap(([e, n]) => Array(n).fill(e));
    const debut = CHRONO_H.entree + gi * CHRONO_H.pasGroupe;
    sienne.forEach((p, i) => {
      const pose = debut + (CHRONO_H.dureeGroupe * i) / sienne.length;
      const etat = t >= pose ? etats[i] : "vide";
      s.add(siege(cx + p.r * Math.cos(p.th), cy - p.r * Math.sin(p.th), rayon, etat));
    });
    // Étiquette du groupe (sigle) au milieu de son arc, à l'extérieur.
    const thm = (sienne[0].th + sienne[sienne.length - 1].th) / 2;
    const lx = cx + labelR * Math.cos(thm), ly = cy - labelR * Math.sin(thm);
    etiquettes.push({ sigle: g.sigle, lx, ly });
  });
  const taille = 26;
  const ext = etiquettes.map((e) => ({ ...e, w: largeur(e.sigle, taille, "sansB") }));
  const x0 = Math.min(cx - rOut - rayon, ...ext.map((e) => e.lx - e.w / 2)) - 2;
  const x1 = Math.max(cx + rOut + rayon, ...ext.map((e) => e.lx + e.w / 2)) + 2;
  const y0 = Math.min(cy - rOut - rayon, ...ext.map((e) => e.ly - taille * 0.6)) - 2;
  s.bloc("hemicycle", x0, y0, x1, cy + rayon + 4);
  for (const e of ext) {
    const w = e.w;
    s.add(`<text x="${e.lx.toFixed(1)}" y="${(e.ly + taille * 0.35).toFixed(1)}" font-family="${SANS}" font-size="${taille}" font-weight="700" fill="${C.texte}" text-anchor="middle">${esc(e.sigle)}</text>`);
    s.bloc(`sigle ${e.sigle}`, e.lx - w / 2, e.ly - taille * 0.6, e.lx + w / 2, e.ly + taille * 0.6, { parent: "hemicycle" });
  }
  return rayon;
}

function legendeSieges(s, x, y, larg, censure, rs) {
  const items = censure
    ? [["pour", "pour la motion"], ["npp", "ne vote pas la motion"]]
    : [["pour", "pour"], ["contre", "contre"], ["abstention", "abstention"], ["npp", "ne prend pas part, ou siège vacant"]];
  const taille = 26;
  let cx = x, cy = y;
  const r = Math.max(rs * 1.4, 10);
  for (const [e, lib] of items) {
    const w = 2 * r + 10 + largeur(lib, taille, "sans");
    if (cx + w > x + larg) { cx = x; cy += 40; }
    s.add(siege(cx + r, cy + 16, r, e));
    s.add(`<text x="${(cx + 2 * r + 10).toFixed(1)}" y="${cy + 25}" font-family="${SANS}" font-size="${taille}" fill="${C.texte}">${esc(lib)}</text>`);
    cx += w + 28;
  }
  s.bloc("legende", x, y, x + larg, cy + 36);
  return cy + 36 - y;
}

function decompte(s, d, t, x, y, larg) {
  if (t < CHRONO_H.decompte) return 0;
  const a = Math.min(1, (t - CHRONO_H.decompte) / CHRONO_H.dureeBarre);
  let h = 0;
  const lignes = d.censure
    ? [["Pour la motion", d.totaux.pour]]
    : [["Pour", d.totaux.pour], ["Contre", d.totaux.contre], ["Abstention", d.totaux.abstention]];
  const colonnes = s.format === "916";
  if (colonnes) {
    const cw = larg / 3;
    lignes.forEach(([lib, v], i) => {
      s.add(`<text x="${x + i * cw}" y="${y + 30}" font-family="${SANS}" font-size="30" fill="${C.texte2}" opacity="${a}">${esc(lib)}</text>`);
      s.add(`<text x="${x + i * cw}" y="${y + 92}" font-family="${MONO}" font-size="64" font-weight="700" fill="${C.texte}" opacity="${a}">${nb(v)}</text>`);
    });
    h = 108;
  } else {
    lignes.forEach(([lib, v], i) => {
      s.add(`<text x="${x}" y="${y + 58 + i * 76}" font-family="${SANS}" font-size="34" fill="${C.texte2}" opacity="${a}">${esc(lib)}</text>`);
      s.add(`<text x="${x + larg}" y="${y + 58 + i * 76}" font-family="${MONO}" font-size="68" font-weight="700" fill="${C.texte}" text-anchor="end" opacity="${a}">${nb(v)}</text>`);
    });
    h = lignes.length * 76 + 14;
  }
  s.bloc("decompte", x, y, x + larg, y + h);
  y += h + 18;
  // Barre : exprimés (texte) ou membres (motion), repère de la majorité requise, toutes valeurs du moteur.
  const base = d.base;
  const bw = larg, bh = 30;
  const leg = colonnes ? 0 : 40; // légende de la barre : ordinateur seulement (en vertical, le libellé suffit)
  y -= 40 - leg;
  const wp = (bw * d.totaux.pour) / base * a;
  s.add(`<rect x="${x}" y="${y + 40}" width="${bw}" height="${bh}" fill="${C.surface}" stroke="${C.texte}" stroke-width="3"/>`);
  s.add(`<rect x="${x}" y="${y + 40}" width="${wp.toFixed(1)}" height="${bh}" fill="${C.accent}"/>`);
  const mx = x + (bw * d.majorite) / base;
  s.add(`<line x1="${mx.toFixed(1)}" y1="${y + 30}" x2="${mx.toFixed(1)}" y2="${y + 40 + bh + 10}" stroke="${C.texte}" stroke-width="4"/>`);
  const libMaj = `Majorité requise : ${nb(d.majorite)} (${d.censure ? "majorité des membres" : "moitié des exprimés, plus un"})`;
  const hm = s.texte({ x, y: y + 40 + bh + 18, larg, texte: libMaj, taille: s.format === "916" ? 26 : 28, couleur: C.texte, max: 2 });
  const hb = s.texte({ x, y: y + 40 + bh + 18 + hm + 2, larg, texte: d.censure ? `Base : ${nb(base)} sièges` : `Exprimés : ${nb(base)} · ne prennent pas part : ${nb(d.totaux.npp)}`, taille: 26, couleur: C.texte2, max: 2 });
  if (leg) s.add(`<text x="${x}" y="${y + 24}" font-family="${SANS}" font-size="24" fill="${C.texte2}" opacity="${a}">${d.censure ? "Voix pour la motion, sur l'ensemble des sièges" : "Pour, sur les suffrages exprimés"}</text>`);
  s.bloc("barre", x, y + 40 - leg, x + larg, y + 40 + bh + 18 + hm + 2 + hb);
  return h + 18 + leg + bh + 18 + hm + 2 + hb;
}

function issue(s, d, t, x, y, larg) {
  if (t < CHRONO_H.issue) return 0;
  const a = Math.min(1, (t - CHRONO_H.issue) / CHRONO_H.dureeIssue);
  const sc = 1.06 - 0.06 * a;
  const g = [];
  const pad = 22;
  const s2 = new Scene("tmp", s.format, { verifier: false });
  const h1 = s2.texte({ x: x + pad, y: y + pad, larg: larg - 2 * pad, texte: d.issue, taille: s.format === "916" ? 56 : 44, p: "sansB", max: 2 });
  const h2 = s2.texte({ x: x + pad, y: y + pad + h1 + 4, larg: larg - 2 * pad, texte: d.ecart, taille: 34, max: 1 });
  const h = pad + h1 + 4 + h2 + pad;
  s.defauts.push(...s2.defauts);
  const cxs = x + larg / 2, cys = y + h / 2;
  g.push(`<g opacity="${a.toFixed(2)}" transform="translate(${cxs} ${cys}) scale(${sc.toFixed(3)}) translate(${-cxs} ${-cys})">`);
  g.push(`<rect x="${x + 3}" y="${y + 3}" width="${larg - 6}" height="${h - 6}" fill="${C.surface}" stroke="${C.texte}" stroke-width="6"/>`);
  g.push(...s2.el, "</g>");
  s.add(g.join("\n"));
  s.bloc("issue", x, y, x + larg, y + h);
  return h;
}

function sceneHemicycle(nom, format, d, t) {
  const s = new Scene(nom, format);
  s.entete("⟨Nom du jeu⟩", d.date);
  if (format === "169") {
    s.texte({ x: 72, y: 124, larg: 1776, texte: d.titre, taille: 52, p: "sansB", max: 1, bloc: "titre" });
    const rs = dessinerHemicycle(s, d, t, { cx: 600, cy: 800, rOut: 450, rIn: 170, rangees: 12, labelR: 490 });
    legendeSieges(s, 72, 834, 1056, d.censure, rs);
    let y = 250;
    y += decompte(s, d, t, 1160, y, 688) + 30;
    issue(s, d, t, 1160, y, 688);
    mention(s, 992);
  } else {
    let y = 282;
    y += s.texte({ x: 72, y, larg: 868, texte: d.titre, taille: 46, p: "sansB", max: 2, bloc: "titre" }) + 30;
    const rOut = 330, labelR = 362;
    const cy = y + labelR;
    const rs = dessinerHemicycle(s, d, t, { cx: 506, cy, rOut, rIn: 128, rangees: 11, labelR });
    y = cy + rs + 18;
    y += legendeSieges(s, 72, y, 868, d.censure, rs) + 20;
    const hd = decompte(s, d, t, 72, y, 868);
    y += (hd || 250) + 20;
    issue(s, d, t, 72, y, 868);
    mention(s, 1466);
  }
  return s;
}

const BUDGET = {
  titre: "Texte budgétaire 2028 : vote en séance",
  date: "Décembre 2027",
  censure: false,
  groupes: [
    { sigle: "A", sieges: 87, pour: 0, contre: 87, abstention: 0 },
    { sigle: "B", sieges: 39, pour: 0, contre: 39, abstention: 0 },
    { sigle: "C", sieges: 67, pour: 50, contre: 5, abstention: 12 },
    { sigle: "D", sieges: 124, pour: 124, contre: 0, abstention: 0 },
    { sigle: "E", sieges: 101, pour: 95, contre: 2, abstention: 4 },
    { sigle: "F", sieges: 120, pour: 0, contre: 120, abstention: 0 },
    { sigle: "G", sieges: 0, pour: 0, contre: 0, abstention: 0 },
    { sigle: "Div.", sieges: 39, pour: 18, contre: 15, abstention: 3 },
  ],
  totaux: { pour: 287, contre: 268, abstention: 19, npp: 3 },
  base: 555, majorite: 278,
  issue: "Texte adopté", ecart: "19 voix d'écart",
};
// Contenus les plus longs permis : titre de scrutin de 48 caractères, sigles de 4, issue la plus longue de la liste
// fermée (38), écart de 30.
const CENSURE = {
  titre: "Motion de censure, déposée par plusieurs groupes",
  date: "Septembre 2027",
  censure: true,
  groupes: [
    { sigle: "AAAA", sieges: 87, pour: 87 }, { sigle: "BBBB", sieges: 39, pour: 39 },
    { sigle: "CCCC", sieges: 67, pour: 45 }, { sigle: "DDDD", sieges: 124, pour: 0 },
    { sigle: "EEEE", sieges: 101, pour: 0 }, { sigle: "FFFF", sieges: 120, pour: 120 },
    { sigle: "GGGG", sieges: 0, pour: 0 }, { sigle: "Div.", sieges: 39, pour: 0 },
  ],
  totaux: { pour: 291 }, base: 577, majorite: 289,
  issue: "Motion adoptée : gouvernement renversé", ecart: "2 voix au-delà de la majorité",
};

// ---------------------------------------------------------------------------------------------------------------
// 2. Carte qui s'allume
// ---------------------------------------------------------------------------------------------------------------

// Régions schématiques de la maquette 05 (repère 520 × 420), lettres A à J.
const REGIONS = [
  { id: "A", pts: [[200, 30], [290, 25], [310, 90], [230, 110], [190, 80]], l: [240, 70] },
  { id: "B", pts: [[310, 90], [400, 70], [430, 150], [340, 170]], l: [365, 125] },
  { id: "C", pts: [[100, 110], [190, 80], [230, 110], [210, 190], [120, 190]], l: [150, 150] },
  { id: "D", pts: [[230, 110], [310, 90], [340, 170], [280, 220], [210, 190]], l: [265, 165] },
  { id: "E", pts: [[340, 170], [430, 150], [450, 250], [360, 260]], l: [395, 210] },
  { id: "F", pts: [[60, 200], [120, 190], [210, 190], [190, 280], [80, 290]], l: [130, 240] },
  { id: "G", pts: [[210, 190], [280, 220], [300, 300], [190, 280]], l: [240, 250] },
  { id: "H", pts: [[280, 220], [340, 170], [360, 260], [380, 340], [300, 300]], l: [325, 280] }, // trou de la maquette 05 comblé
  { id: "I", pts: [[80, 290], [190, 280], [210, 370], [100, 380]], l: [140, 335] },
  { id: "J", pts: [[190, 280], [300, 300], [300, 380], [210, 370]], l: [245, 340] },
];
const CHRONO_C = { entree: 0.25, balayage: 1.5, fondu: 0.3, impulsion: 0.4, reperes: 2.05, fin: 3.0 };

const hex2 = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
const melange = (a, b, k) => "#" + hex2(a).map((v, i) => Math.round(v + (hex2(b)[i] - v) * k).toString(16).padStart(2, "0")).join("");

function dessinerCarte(s, d, t, { x, y, w, h }) {
  const k = Math.min(w / 520, h / 420);
  const ox = x + (w - 520 * k) / 2, oy = y + (h - 420 * k) / 2;
  const P = ([px, py]) => [ox + px * k, oy + py * k];
  s.add(`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${C.mer}"/>`);
  const cys = REGIONS.map((r) => r.pts.reduce((a, p) => a + p[1], 0) / r.pts.length);
  const ymin = Math.min(...cys), ymax = Math.max(...cys);
  const reperes = [];
  REGIONS.forEach((r, i) => {
    const v = d.valeurs[r.id];
    const cible = C.div[v.classe];
    const debut = CHRONO_C.entree + (CHRONO_C.balayage * (cys[i] - ymin)) / (ymax - ymin);
    const a = Math.max(0, Math.min(1, (t - debut) / CHRONO_C.fondu));
    const fill = melange(C.div[3], cible, a);
    const u = (t - debut) / CHRONO_C.impulsion;
    const change = v.classe !== 3;
    const sw = change && u > 0 && u < 1 ? 2 + 4 * (1 - Math.abs(2 * u - 1)) : 2;
    const pts = r.pts.map((p) => P(p).map((c) => c.toFixed(1)).join(",")).join(" ");
    s.add(`<polygon points="${pts}" fill="${fill}" stroke="${sw > 2 ? C.texte : C.bordure}" stroke-width="${sw.toFixed(1)}" stroke-linejoin="round"/>`);
    const [lx, ly] = P(r.l);
    const sombre = a > 0.5 && [0, 1, 5, 6].includes(v.classe);
    s.add(`<text x="${lx.toFixed(1)}" y="${(ly + 10).toFixed(1)}" font-family="${SANS}" font-size="28" font-weight="700" fill="${sombre ? C.surface : C.texte}" text-anchor="middle">${r.id}</text>`);
    s.bloc(`lettre ${r.id}`, lx - 11, ly - 14, lx + 11, ly + 14, { parent: "carte" });
    const rang = d.top.indexOf(r.id);
    if (rang >= 0) reperes.push({ rang, lx, ly });
  });
  s.bloc("carte", x, y, x + w, y + h);
  if (t >= CHRONO_C.reperes) {
    for (const rp of reperes) {
      const bx = rp.lx + 36, by = rp.ly - 4, rr = 22;
      s.add(`<circle cx="${bx.toFixed(1)}" cy="${by.toFixed(1)}" r="${rr}" fill="${C.surface}" stroke="${C.texte}" stroke-width="4"/><text x="${bx.toFixed(1)}" y="${(by + 10).toFixed(1)}" font-family="${SANS}" font-size="28" font-weight="700" fill="${C.texte}" text-anchor="middle">${rp.rang + 1}</text>`);
      s.bloc(`repère ${rp.rang + 1}`, bx - rr - 2, by - rr - 2, bx + rr + 2, by + rr + 2, { parent: "carte" });
    }
  }
}

function legendeCarte(s, d, x, y, larg) {
  const n = 7, sw = Math.min(90, larg / n);
  let h = 0;
  h += s.texte({ x, y, larg, texte: "Légende", taille: 30, p: "sansB", max: 1 });
  for (let i = 0; i < n; i++) s.add(`<rect x="${(x + i * sw).toFixed(1)}" y="${y + h + 4}" width="${sw.toFixed(1)}" height="40" fill="${C.div[i]}" stroke="${C.bordure}" stroke-width="2"/>`);
  h += 54;
  h += s.texte({ x, y: y + h, larg, texte: d.bornes, taille: 24, p: "mono", max: 1 }) + 6;
  h += s.texte({ x, y: y + h, larg, texte: "Violet : baisse · ambre : hausse · même sens pour tous les calques", taille: 26, max: 3 }) + 6;
  h += s.texte({ x, y: y + h, larg, texte: d.precision, taille: 26, couleur: C.texte2, max: 3 });
  s.bloc("legende", x, y, x + larg, y + h);
  return h;
}

function listeCarte(s, d, t, x, y, larg) {
  if (t < CHRONO_C.reperes) return 0;
  let h = s.texte({ x, y, larg, texte: d.titreListe, taille: 30, p: "sansB", max: 1 }) + 4;
  d.liste.forEach((l, i) => {
    h += s.texte({ x, y: y + h, larg, texte: `${i + 1}. ${l}`, taille: 28, max: 2 }) + 4;
  });
  h += s.texte({ x, y: y + h, larg, texte: d.national, taille: 28, p: "sansB", max: 2 });
  s.bloc("liste", x, y, x + larg, y + h);
  return h;
}

function sceneCarte(nom, format, d, t) {
  const s = new Scene(nom, format);
  s.entete("⟨Nom du jeu⟩", d.date);
  if (format === "169") {
    let y = 124;
    y += s.texte({ x: 72, y, larg: 1776, texte: d.titre, taille: 52, p: "sansB", max: 1, bloc: "titre" }) + 4;
    s.texte({ x: 72, y, larg: 1776, texte: d.etat, taille: 30, couleur: C.texte2, max: 1, bloc: "etat" });
    dessinerCarte(s, d, t, { x: 72, y: 260, w: 960, h: 700 });
    let yd = 270;
    yd += legendeCarte(s, d, 1110, yd, 738) + 34;
    listeCarte(s, d, t, 1110, yd, 738);
    mention(s, 992);
  } else {
    let y = 282;
    y += s.texte({ x: 72, y, larg: 868, texte: d.titre, taille: 50, p: "sansB", max: 2, bloc: "titre" }) + 4;
    y += s.texte({ x: 72, y, larg: 868, texte: d.etat, taille: 28, couleur: C.texte2, max: 2, bloc: "etat" }) + 14;
    dessinerCarte(s, d, t, { x: 72, y, w: 868, h: 440 });
    y += 440 + 20;
    const hl = listeCarte(s, d, t, 72, y, 868);
    y += (hl || 250) + 18;
    y += legendeCarte(s, d, 72, y, 868) + 14;
    mention(s, Math.max(y, 1466));
  }
  return s;
}

const valeursChomage = { A: [0.0, 3], B: [0.3, 5], C: [-0.1, 3], D: [0.2, 4], E: [0.4, 5], F: [-0.2, 2], G: [0.1, 3], H: [0.6, 6], I: [-0.3, 2], J: [0.0, 3] };
const CHOMAGE = {
  titre: "Chômage par région : variation sur un trimestre",
  etat: "● publié au 3e trim. 2027 · variation depuis le 2e trim. 2027",
  date: "Novembre 2027",
  valeurs: Object.fromEntries(Object.entries(valeursChomage).map(([k, [v, c]]) => [k, { v, classe: c }])),
  top: ["H", "E", "I"],
  bornes: "−0,7 −0,5 −0,3 −0,1 +0,1 +0,3 +0,5 +0,7",
  precision: "Un écart de moins de 0,2 point entre deux régions n'est pas significatif.",
  titreListe: "Plus fortes variations",
  liste: ["Région H : +0,6 point", "Région E : +0,4 point", "Région I : −0,3 point"],
  national: "France : +0,2 point, à 7,6 % au 3e trim. 2027",
};
// Contenus les plus longs permis : titre de calque de 48, état de 64, ligne de liste de 50 (nom de région de 28 et
// valeur avec bande, projection), précision de 90.
const valeursPop = { A: [-1, 2], B: [-3, 1], C: [0, 3], D: [2, 5], E: [-4, 0], F: [1, 4], G: [0, 3], H: [-2, 2], I: [3, 6], J: [1, 4] };
const POPULARITE = {
  titre: "Popularité de l'exécutif par région, sur un mois",
  etat: "projection du modèle, pas un sondage · de septembre à octobre 2027",
  date: "Octobre 2027",
  valeurs: Object.fromEntries(Object.entries(valeursPop).map(([k, [v, c]]) => [k, { v, classe: c }])),
  top: ["E", "I", "B"],
  bornes: "−4,0 −2,9 −1,7 −0,6 +0,6 +1,7 +2,9 +4,0",
  precision: "Bande à 80 %. Un écart de moins de 2 points entre deux régions n'est jamais significatif.",
  titreListe: "Plus fortes variations",
  liste: ["Provence-Alpes-Côte d'Azur : −4 points (−7 à −1,5)", "Bourgogne-Franche-Comté : +3 points (0 à +6)", "Auvergne-Rhône-Alpes : −3 points (−6 à 0)"],
  national: "France : −1 point (−3 à +1), projection",
};

// ---------------------------------------------------------------------------------------------------------------
// 3. « Une » de journal
// ---------------------------------------------------------------------------------------------------------------

const CHRONO_U = { voile: 0.2, vrille: 1.0, tours: 1.5, echelleArrivee: 1.03, fin: 3.0 };

function page(s, d, { px, py, pw, ph, zx0, zx1 }) {
  // Papier (décor, hors contrôle), puis blocs dans la zone.
  s.add(`<rect x="${px + 8}" y="${py + 10}" width="${pw}" height="${ph}" fill="${C.bordureLegere}"/>`);
  s.add(`<rect x="${px}" y="${py}" width="${pw}" height="${ph}" fill="${C.surface}" stroke="${C.bordure}" stroke-width="2"/>`);
  const larg = zx1 - zx0, mid = (zx0 + zx1) / 2;
  const vertical = s.format === "916";
  let y = vertical ? 132 : py + 30;
  // Bandeau-titre du journal.
  y += s.texte({ x: mid, y, larg, texte: d.journal, taille: vertical ? 52 : 84, p: "serifB", max: 1, ancre: "middle", bloc: "journal", exempt: vertical }) + 2;
  y += s.texte({ x: mid, y, larg, texte: d.devise, taille: 28, p: "serifI", couleur: C.texte2, max: 1, ancre: "middle", bloc: "devise", exempt: vertical }) + 10;
  s.add(`<line x1="${zx0}" y1="${y}" x2="${zx1}" y2="${y}" stroke="${C.texte}" stroke-width="4"/><line x1="${zx0}" y1="${y + 8}" x2="${zx1}" y2="${y + 8}" stroke="${C.texte}" stroke-width="1.5"/>`);
  y += 16;
  s.texte({ x: zx0, y, larg: larg / 2 - 10, texte: d.dateUne, taille: 26, couleur: C.texte, max: 1, bloc: "date", exempt: vertical });
  s.texte({ x: zx1, y, larg: larg / 2 - 10, texte: "Édition fictive", taille: 26, couleur: C.texte2, max: 1, ancre: "end", bloc: "edition", exempt: vertical });
  y += 40;
  s.add(`<line x1="${zx0}" y1="${y}" x2="${zx1}" y2="${y}" stroke="${C.texte}" stroke-width="1.5"/>`);
  y += vertical ? Math.max(24, 286 - y) : 24;
  // Titre.
  y += s.texte({ x: zx0, y, larg, texte: d.titre, taille: vertical ? 76 : 88, p: "serifB", lh: 1.06, max: vertical ? 4 : 3, bloc: "titre" }) + 22;
  if (vertical) {
    y += s.texte({ x: zx0, y, larg, texte: d.chapo, taille: 38, p: "serifI", lh: 1.28, max: 6, bloc: "chapo" }) + 22;
    y += encart(s, d, zx0, y, larg) + 20;
    y += breves(s, d, zx0, y, larg) + 16;
  } else {
    const col = (larg - 60) * 0.52;
    const hc = s.texte({ x: zx0, y, larg: col, texte: d.chapo, taille: 34, p: "serifI", lh: 1.28, max: 6, bloc: "chapo" });
    s.add(`<line x1="${zx0 + col + 30}" y1="${y}" x2="${zx0 + col + 30}" y2="${y + 300}" stroke="${C.bordureLegere}" stroke-width="2"/>`);
    const x2 = zx0 + col + 60, l2 = larg - col - 60;
    let y2 = y;
    y2 += encart(s, d, x2, y2, l2) + 20;
    y2 += breves(s, d, x2, y2, l2);
    y = Math.max(y + hc, y2) + 20;
  }
  return y;
}

function encart(s, d, x, y, larg) {
  const pad = 16;
  const s2 = new Scene("tmp", s.format, { verifier: false });
  let h = s2.texte({ x: x + pad + 8, y: y + pad, larg: larg - 2 * pad - 8, texte: "Le fait", taille: 24, p: "sansB", couleur: C.texte2, max: 1 });
  h += s2.texte({ x: x + pad + 8, y: y + pad + h, larg: larg - 2 * pad - 8, texte: d.fait, taille: 32, p: "sansB", max: 2 });
  h += 2 * pad;
  s.defauts.push(...s2.defauts);
  s.add(`<rect x="${x}" y="${y}" width="${larg}" height="${h}" fill="${C.survol}"/><rect x="${x}" y="${y}" width="8" height="${h}" fill="${C.accent}"/>`);
  s.el.push(...s2.el);
  s.bloc("fait", x, y, x + larg, y + h);
  return h;
}

function breves(s, d, x, y, larg) {
  if (!d.breves.length) return 0;
  let h = s.texte({ x, y, larg, texte: "Plus tôt dans l'année", taille: 24, p: "sansB", couleur: C.texte2, max: 1 }) + 2;
  // Libellé long s'il tient sur une ligne, sinon libellé court (même règle que la carte de fin, R-C9).
  for (const [mois, long, court] of d.breves) {
    const l = largeur(`${mois} · ${long}`, 26, "sans") <= larg ? long : court;
    h += s.texte({ x, y: y + h, larg, texte: `${mois} · ${l}`, taille: 26, max: 1 }) + 2;
  }
  s.bloc("breves", x, y, x + larg, y + h);
  return h;
}

function sceneUne(nom, format, d, t) {
  // La une n'a pas d'en-tête de jeu : en 16:9, la zone commence à 54 px (marge de titre de 5 %).
  const s = new Scene(nom, format, { verifier: t >= CHRONO_U.vrille, zone: format === "169" ? { y0: 54 } : null });
  s.add(`<rect width="${s.w}" height="${s.h}" fill="${C.fond}"/>`);
  // Jeu assombri derrière (voile), figuré par des bandes neutres.
  const voile = Math.min(1, t / CHRONO_U.voile) * 0.55;
  for (let i = 0; i < 6; i++) s.add(`<rect x="0" y="${i * s.h / 6 + 20}" width="${s.w}" height="${s.h / 6 - 40}" fill="${C.bordureLegere}"/>`);
  s.add(`<rect width="${s.w}" height="${s.h}" fill="${C.texte}" opacity="${voile.toFixed(2)}"/>`);
  if (t < CHRONO_U.voile) return s;
  const vertical = format === "916";
  const geo = vertical
    ? { px: 40, py: 40, pw: 1000, ph: 1840, zx0: 72, zx1: 940 }
    : { px: 160, py: 40, pw: 1600, ph: 1000, zx0: 216, zx1: 1704 };
  const cx = geo.px + geo.pw / 2, cy = geo.py + geo.ph / 2;
  let rot = 0, sc = 1;
  if (t < CHRONO_U.vrille) {
    const u = (t - CHRONO_U.voile) / (CHRONO_U.vrille - CHRONO_U.voile);
    const e = 1 - (1 - u) ** 3;
    rot = -360 * CHRONO_U.tours * (1 - e);
    sc = 0.15 + (CHRONO_U.echelleArrivee - 0.15) * e;
  } else {
    const u = (t - CHRONO_U.vrille) / (CHRONO_U.fin - CHRONO_U.vrille);
    sc = CHRONO_U.echelleArrivee - (CHRONO_U.echelleArrivee - 1) * Math.min(1, u);
  }
  const avant = s.el.length;
  const bas = page(s, d, geo);
  const yMention = vertical ? Math.max(bas, 1460) : Math.max(bas, 968);
  s.texte({ x: geo.zx0, y: yMention, larg: geo.zx1 - geo.zx0, texte: d.mention, taille: 26, couleur: C.texte2, max: 2, bloc: "mention" });
  const contenu = s.el.splice(avant);
  s.add(`<g transform="translate(${cx} ${cy}) rotate(${rot.toFixed(1)}) scale(${sc.toFixed(3)}) translate(${-cx} ${-cy})">\n${contenu.join("\n")}\n</g>`);
  if (Math.abs(sc - 1) > 0.001) s.verifier = false; // contrôle sur la mise en page à l'échelle 1 seulement
  return s;
}

const UNE_A = {
  journal: "⟨LE JOURNAL A⟩",
  devise: "⟨devise du journal A, 48 caractères au plus⟩",
  dateUne: "Décembre 2027",
  titre: "49.3 : le Parlement prié de regarder ailleurs",
  chapo: "Faute de majorité, le gouvernement engage sa responsabilité sur le budget. Plusieurs groupes annoncent une motion de censure.",
  fait: "Décembre · Budget adopté par le 49.3",
  breves: [["Novembre", "Mobilisation contre la mesure", "Mobilisation contre la mesure"], ["Octobre", "Ministre mise en cause", "Ministre mise en cause"]],
  mention: "Journal fictif · ⟨Nom du jeu⟩, jeu de simulation",
};
const UNE_B = {
  ...UNE_A,
  journal: "⟨LE JOURNAL B⟩",
  devise: "⟨devise du journal B, 48 caractères au plus⟩",
  titre: "Enfin un budget : le 49.3 clôt le feuilleton",
  chapo: "Après six semaines de débats, le texte budgétaire est considéré comme adopté. Les oppositions promettent une motion de censure.",
};
// Contenus les plus longs permis : journal 24, devise 48, titre 60, chapô 160, fait « mois · libellé » (libellé 45),
// brèves au libellé long ou court.
const UNE_LIMITES = {
  journal: "LE COURRIER DES COULOIRS",
  devise: "Tout ce qu'on se dit dans les couloirs, en pire.",
  dateUne: "Septembre 2027",
  titre: "Démission aux Comptes publics : la ministre claque la porte",
  chapo: "Après trois mois de tensions avec ses collègues, la ministre quitte le gouvernement. Son successeur hérite d'un budget à boucler et d'une majorité introuvable.",
  fait: "Septembre · Démission de la ministre des Comptes publics",
  breves: [["Septembre", "Tension sur la dette, 12 mois de crise", "Tension sur la dette"], ["Septembre", "Texte de la session extraordinaire adopté", "Texte de juillet adopté"]],
  mention: "Journal fictif · ⟨Nom du jeu⟩, jeu de simulation",
};

// ---------------------------------------------------------------------------------------------------------------

const images = [
  ["31-hemicycle-169-0.0s", () => sceneHemicycle("Hémicycle, départ (0 s)", "169", BUDGET, 0)],
  ["31-hemicycle-169-1.2s", () => sceneHemicycle("Hémicycle, groupes en place (1,2 s)", "169", BUDGET, 1.2)],
  ["31-hemicycle-169-2.2s", () => sceneHemicycle("Hémicycle, décompte (2,2 s)", "169", BUDGET, 2.2)],
  ["31-hemicycle-169-3.0s", () => sceneHemicycle("Hémicycle, arrivée (3 s)", "169", BUDGET, 3)],
  ["31-hemicycle-916-3.0s", () => sceneHemicycle("Hémicycle, arrivée, vertical", "916", BUDGET, 3)],
  ["31-hemicycle-169-limites", () => sceneHemicycle("Hémicycle, motion de censure, contenus les plus longs", "169", CENSURE, 3)],
  ["31-hemicycle-916-limites", () => sceneHemicycle("Hémicycle, motion de censure, contenus les plus longs, vertical", "916", CENSURE, 3)],
  ["32-carte-169-0.0s", () => sceneCarte("Carte, départ (0 s)", "169", CHOMAGE, 0)],
  ["32-carte-169-1.0s", () => sceneCarte("Carte, balayage (1 s)", "169", CHOMAGE, 1.0)],
  ["32-carte-169-3.0s", () => sceneCarte("Carte, arrivée (3 s)", "169", CHOMAGE, 3)],
  ["32-carte-916-3.0s", () => sceneCarte("Carte, arrivée, vertical", "916", CHOMAGE, 3)],
  ["32-carte-169-limites", () => sceneCarte("Carte, projection avec bandes, contenus les plus longs", "169", POPULARITE, 3)],
  ["32-carte-916-limites", () => sceneCarte("Carte, projection avec bandes, contenus les plus longs, vertical", "916", POPULARITE, 3)],
  ["33-une-169-0.1s", () => sceneUne("Une, voile (0,1 s)", "169", UNE_A, 0.1)],
  ["33-une-169-0.6s", () => sceneUne("Une, vrille (0,6 s)", "169", UNE_A, 0.6)],
  ["33-une-169-3.0s", () => sceneUne("Une, arrivée (3 s), journal A", "169", UNE_A, 3)],
  ["33-une-169-3.0s-b", () => sceneUne("Une, arrivée (3 s), journal B, même fait", "169", UNE_B, 3)],
  ["33-une-916-3.0s", () => sceneUne("Une, arrivée, vertical", "916", UNE_A, 3)],
  ["33-une-169-limites", () => sceneUne("Une, contenus les plus longs", "169", UNE_LIMITES, 3)],
  ["33-une-916-limites", () => sceneUne("Une, contenus les plus longs, vertical", "916", UNE_LIMITES, 3)],
];

let defauts = 0;
for (const [fichier, fabriquer] of images) {
  const s = fabriquer();
  s.controler();
  writeFileSync(join(sortie, fichier + ".svg"), s.svg());
  const bas = Math.max(0, ...s.blocs.filter((b) => !b.parent && !b.exempt).map((b) => b.y1));
  const ctl = s.verifier ? `${s.blocs.filter((b) => !b.parent).length} blocs, bas ${Math.round(bas)} / ${s.zone.y1} px` : "en mouvement, non contrôlée";
  console.log(`${fichier} (${s.format}) : ${ctl} : ${s.defauts.length ? s.defauts.length + " défaut(s)" : "ok"}`);
  for (const p of s.defauts) console.log("   - " + p);
  defauts += s.defauts.length;
}
console.log(`${defauts} défaut(s)`);
process.exit(defauts ? 1 : 0);
