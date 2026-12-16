// Contrôle des chevauchements de la carte de fin (règle R-C9 de docs/ux/j1-carte-de-fin.md).
// Maquettes seulement (tâche J1-DIF1, ux-designer) ; qa écrit le test de production sur le rendu du jeu.
//
// Pour chaque carte (.cf) des maquettes listées, mesure dans le navigateur les boîtes englobantes des blocs
// marqués data-bloc, ramenées à la taille réelle de la carte (1 080 px de large), et vérifie :
//   1. les blocs sont deux à deux disjoints ;
//   2. chaque bloc est dans la carte, à l'intérieur des marges (72 px sur les côtés, 34 px en bas) et, en vertical,
//      hors des zones masquées (250 px en haut, sauf l'en-tête ; 420 px en bas ; 140 px à droite) ;
//   3. aucun élément d'un bloc ne déborde de son bloc (texte sans retour à la ligne, code de partie) ;
//   4. chaque événement tient sur une ligne ; l'accroche tient en 2 lignes en carré et 3 en vertical au premier palier,
//      une de plus au second (classe p2).
//
// Lancement (Playwright de web/) : node docs/ux/maquettes/verifier-boites.mjs
// (dans un worktree sans node_modules : WEB=<chemin du web/ installé> node …)
// Sortie : une ligne par carte, puis « 0 défaut » ou la liste des défauts ; code de sortie 1 en cas de défaut.
import { createRequire } from "node:module";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const ici = dirname(fileURLToPath(import.meta.url));
// WEB : dossier web/ qui a ses node_modules (par défaut celui du dépôt).
const require = createRequire(join(process.env.WEB ?? join(ici, "../../../web"), "package.json"));
const pw = require("@playwright/test");

const PAGES = [
  "23-fin-partager", "24-carte-de-fin-carre", "25-carte-de-fin-verticale", "26-carte-de-fin-comparee",
  "27-carte-de-fin-etats", "28-mobile-accueil", "30-carte-de-fin-limites",
];

const nav = await pw.firefox.launch();
const page = await nav.newPage({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
await page.route(/^(?!file:)/, (r) => r.abort());
let defauts = 0;
for (const n of PAGES) {
  await page.goto(pathToFileURL(join(ici, n + ".html")).href);
  const res = await page.evaluate(() => {
    const T = 1; // tolérance en pixels de la carte réelle
    return [...document.querySelectorAll(".cf")].map((cf, i) => {
      const c = cf.getBoundingClientRect();
      const k = c.width / 1080;
      const vertical = cf.classList.contains("vertical");
      const H = vertical ? 1920 : 1080;
      const rel = (r) => ({ x0: (r.left - c.left) / k, y0: (r.top - c.top) / k, x1: (r.right - c.left) / k, y1: (r.bottom - c.top) / k });
      const blocs = [...cf.querySelectorAll("[data-bloc]")].map((el) => ({ nom: el.dataset.bloc, el, b: rel(el.getBoundingClientRect()) }));
      const pb = [];
      for (const { nom, b } of blocs) {
        // Zone permise : la carte pour l'en-tête ; sinon l'intérieur des marges (72 px, 34 px en bas) en carré,
        // et en vertical l'espace hors des zones masquées (haut 250, bas 420, droite 140).
        let z = { x0: 0, y0: 0, x1: 1080, y1: H };
        if (nom !== "entete") z = vertical ? { x0: 72, y0: 250, x1: 940, y1: 1500 } : { x0: 72, y0: 96, x1: 1008, y1: 1046 };
        if (b.x0 < z.x0 - T || b.y0 < z.y0 - T || b.x1 > z.x1 + T || b.y1 > z.y1 + T)
          pb.push(`${nom} hors zone : [${b.x0.toFixed(0)},${b.y0.toFixed(0)} → ${b.x1.toFixed(0)},${b.y1.toFixed(0)}]`);
      }
      for (let a = 0; a < blocs.length; a++)
        for (let d = a + 1; d < blocs.length; d++) {
          const p = blocs[a].b, q = blocs[d].b;
          const w = Math.min(p.x1, q.x1) - Math.max(p.x0, q.x0), h = Math.min(p.y1, q.y1) - Math.max(p.y0, q.y0);
          if (w > T && h > T) pb.push(`${blocs[a].nom} recouvre ${blocs[d].nom} (${w.toFixed(0)} × ${h.toFixed(0)} px)`);
        }
      for (const { nom, el, b } of blocs)
        for (const e of el.querySelectorAll("*")) {
          const r = rel(e.getBoundingClientRect());
          if (r.x1 - r.x0 === 0) continue;
          if (r.x0 < b.x0 - T || r.y0 < b.y0 - T || r.x1 > b.x1 + T || r.y1 > b.y1 + T)
            pb.push(`débordement dans ${nom} : <${e.tagName.toLowerCase()} class="${e.className}">`);
        }
      for (const li of cf.querySelectorAll("[data-bloc=evenements] li")) {
        const lh = parseFloat(getComputedStyle(li).lineHeight);
        if (li.getBoundingClientRect().height / k > 1.6 * lh + 8) pb.push(`événement sur plus d'une ligne : « ${li.textContent} »`);
      }
      const acc = cf.querySelector("[data-bloc=accroche]");
      const lignes = acc ? Math.round(acc.getBoundingClientRect().height / parseFloat(getComputedStyle(acc).lineHeight) / k) : 0;
      const bas = Math.max(...blocs.map((x) => x.b.y1));
      const p2 = acc && acc.classList.contains("p2");
      const max = (vertical ? 3 : 2) + (p2 ? 1 : 0); // second palier : une ligne de plus permise
      if (lignes > max) pb.push(`accroche sur ${lignes} lignes (au plus ${max})`);
      return { i, format: vertical ? "vertical" : "carre", nb: blocs.length, lignes, bas: Math.round(bas), pb };
    });
  });
  for (const r of res) {
    const limite = r.format === "vertical" ? 1500 : 1080;
    console.log(`${n} carte ${r.i + 1} (${r.format}) : ${r.nb} blocs, accroche ${r.lignes} ligne(s), bas du dernier bloc ${r.bas} / ${limite} px : ${r.pb.length ? r.pb.length + " défaut(s)" : "ok"}`);
    for (const p of r.pb) console.log("   - " + p);
    defauts += r.pb.length;
  }
}
await nav.close();
console.log(`${defauts} défaut(s)`);
process.exit(defauts ? 1 : 0);
