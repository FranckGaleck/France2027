// Mesures navigateur du budget de performance (Playwright, Chromium et Firefox, sans affichage) :
// chargement à froid de la page carte (octets transférés, temps avant interaction), images par seconde pendant
// un déplacement et un zoom scriptés, mémoire (tas JS, mémoire des processus), pas mensuel du moteur en Web
// Worker. Résultats bruts en JSON sur la sortie standard ; perf/mesurer.py calcule les statistiques.
//
// Usage : node perf/navigateur/mesurer.mjs <options JSON>
//   { "web": "web", "dist": "web/dist", "pkg": "web/src/moteur/pkg", "perf": "perf", "navigateurs": ["chromium", "firefox"],
//     "chargements": 5, "chargements_liaison": 3, "liaison": {"mbits": 20, "latenceMs": 40},
//     "fenetre": [1920, 1080], "banc": { …options de banc_wasm.mjs… } }

import { readFileSync, readdirSync } from "node:fs";
import { createRequire } from "node:module";
import { join, resolve } from "node:path";
import { demarrerServeur } from "./serveur.mjs";

const options = JSON.parse(process.argv[2] ?? "{}");
const web = resolve(options.web ?? "web");
const require = createRequire(join(web, "package.json"));
const { chromium, firefox } = require("@playwright/test");
const TYPES = { chromium, firefox };

const SELECTEUR = '[data-testid="carte-canvas"]';
const LEGENDE = '[data-testid="legende-echelle"]';

// Script injecté avant la page : instants du premier dessin, du calque, du premier dessin avec calque, et
// enregistrement des images dessinées (rAF qui incrémente data-dessins : instant, durée du rappel).
const SCRIPT_INITIAL = `(() => {
  const P = { premierDessin: null, calque: null, interactif: null, mesure: false, images: [] };
  window.__perf = P;
  const raf = window.requestAnimationFrame.bind(window);
  const toile = () => document.querySelector(${JSON.stringify(SELECTEUR)});
  window.requestAnimationFrame = (cb) => raf((t) => {
    const c = toile();
    const avant = c ? c.dataset.dessins : undefined;
    const d = performance.now();
    cb(t);
    const fin = performance.now();
    const apres = c ? c.dataset.dessins : (toile() ? toile().dataset.dessins : undefined);
    if (apres !== undefined && apres !== avant) {
      if (P.premierDessin === null) P.premierDessin = fin;
      if (P.calque === null && document.querySelector(${JSON.stringify(LEGENDE)})) P.calque = fin;
      if (P.calque !== null && P.interactif === null) P.interactif = fin;
      if (P.mesure) P.images.push([t, fin - d]);
    }
  });
})();`;

function descendants(pid) {
  const parents = new Map();
  for (const n of readdirSync("/proc")) {
    if (!/^\d+$/.test(n)) continue;
    try {
      const stat = readFileSync(`/proc/${n}/stat`, "utf8");
      const ppid = Number(stat.slice(stat.lastIndexOf(")") + 2).split(" ")[1]);
      parents.set(Number(n), ppid);
    } catch {
      /* processus terminé */
    }
  }
  const tous = new Set([pid]);
  let ajoute = true;
  while (ajoute) {
    ajoute = false;
    for (const [p, pp] of parents) {
      if (!tous.has(p) && tous.has(pp)) {
        tous.add(p);
        ajoute = true;
      }
    }
  }
  return [...tous];
}

/** Rôle d'un processus du navigateur d'après sa ligne de commande (Chromium : --type= ; Firefox : -isForBrowser, tab…). */
function role(pid) {
  let cmd = "";
  try {
    cmd = readFileSync(`/proc/${pid}/cmdline`, "utf8").split("\0").join(" ");
  } catch {
    return "inconnu";
  }
  const type = /--type=([a-z-]+)/.exec(cmd)?.[1];
  if (type) return type === "utility" ? `utility:${/--utility-sub-type=([\w.]+)/.exec(cmd)?.[1] ?? "?"}` : type;
  if (/-contentproc/.test(cmd)) return `contenu:${/\s(tab|gpu|socket|rdd|utility|forkserver)\s*$/.exec(cmd)?.[1] ?? / (tab|gpu|socket|rdd|utility) /.exec(cmd)?.[1] ?? "?"}`;
  return "principal";
}

/**
 * Mémoire de l'arbre de processus du navigateur, en octets : PSS (part proportionnelle, sans double compte des
 * bibliothèques partagées, swap compris) et RSS, au total et par processus avec son rôle.
 */
function memoireProcessus(pid) {
  let pss = 0;
  let rss = 0;
  const detail = [];
  for (const p of descendants(pid)) {
    try {
      const s = readFileSync(`/proc/${p}/smaps_rollup`, "utf8");
      // PSS résidente + PSS en swap : sous pression mémoire (swap de WSL2 plein), la seule PSS baisse sans que
      // la page consomme moins.
      const pp =
        (Number(/^Pss:\s+(\d+) kB/m.exec(s)?.[1] ?? 0) + Number(/^SwapPss:\s+(\d+) kB/m.exec(s)?.[1] ?? 0)) * 1024;
      const rr = Number(/^Rss:\s+(\d+) kB/m.exec(s)?.[1] ?? 0) * 1024;
      pss += pp;
      rss += rr;
      detail.push({ role: role(p), pss_octets: pp, rss_octets: rr });
    } catch {
      /* processus terminé ou illisible */
    }
  }
  detail.sort((a, b) => b.pss_octets - a.pss_octets);
  return { pss_octets: pss, rss_octets: rss, processus: detail };
}

const attendre = (ms) => new Promise((r) => setTimeout(r, ms));

async function chargerCarte(contexte, serveur, { attendreInteractif = true } = {}) {
  const page = await contexte.newPage();
  serveur.viderJournal();
  await page.goto(`${serveur.url}/`, { waitUntil: "load" });
  if (attendreInteractif) {
    await page.waitForFunction(() => window.__perf && window.__perf.interactif !== null, null, { timeout: 60_000 });
  }
  const temps = await page.evaluate(() => {
    const nav = performance.getEntriesByType("navigation")[0];
    return {
      dom_pret_ms: nav ? nav.domContentLoadedEventEnd : null,
      chargement_ms: nav ? nav.loadEventEnd : null,
      premier_dessin_ms: window.__perf.premierDessin,
      calque_ms: window.__perf.calque,
      interactif_ms: window.__perf.interactif,
    };
  });
  const requetes = serveur.journal.map((r) => ({ ...r }));
  return { page, temps, requetes };
}

async function scenarioRendu(page) {
  const toile = page.locator(SELECTEUR);
  const boite = await toile.boundingBox();
  if (!boite) throw new Error("canvas sans boîte");
  const cx = boite.x + boite.width / 2;
  const cy = boite.y + boite.height / 2;
  await page.evaluate((sel) => document.querySelector(sel)?.focus(), SELECTEUR);
  // Rapprochement initial (×1,25³), laissé au repos, pour que le déplacement parcoure la carte.
  for (let i = 0; i < 3; i += 1) await page.keyboard.press("+");
  await attendre(800);

  const phase = async (nom, action) => {
    await page.evaluate(() => {
      window.__perf.images = [];
      window.__perf.mesure = true;
    });
    const t0 = Date.now();
    await action();
    const duree = Date.now() - t0;
    const images = await page.evaluate(() => {
      window.__perf.mesure = false;
      return window.__perf.images;
    });
    return { nom, duree_ms: duree, images };
  };

  // Déplacement au clavier : la caméra avance à vitesse constante et la carte est redessinée à chaque image.
  // (Un glisser à la souris serait cadencé par l'injection des événements de Playwright, pas par le rendu.)
  const deplacement = await phase("deplacement", async () => {
    for (const touche of ["ArrowRight", "ArrowDown", "ArrowLeft", "ArrowUp"]) {
      await page.keyboard.down(touche);
      await attendre(800);
      await page.keyboard.up(touche);
    }
  });
  await attendre(500);
  const zoom = await phase("zoom", async () => {
    await page.mouse.move(cx, cy);
    for (let cycle = 0; cycle < 3; cycle += 1) {
      for (const sens of [-1, 1]) {
        for (let i = 0; i < 8; i += 1) {
          await page.mouse.wheel(0, sens * 120);
          await attendre(60);
        }
      }
    }
    await attendre(300);
  });
  return [deplacement, zoom];
}

async function memoirePage(page, nomNavigateur, contexte) {
  const r = {};
  if (nomNavigateur === "chromium") {
    const cdp = await contexte.newCDPSession(page);
    await cdp.send("HeapProfiler.enable");
    await cdp.send("HeapProfiler.collectGarbage");
    await cdp.send("Performance.enable");
    const { metrics } = await cdp.send("Performance.getMetrics");
    const m = Object.fromEntries(metrics.map((x) => [x.name, x.value]));
    r.tas_js_page_utilise_octets = m.JSHeapUsedSize ?? null;
    r.tas_js_page_total_octets = m.JSHeapTotalSize ?? null;
    r.ua_memoire = await page
      .evaluate(async () => {
      if (!self.crossOriginIsolated || !performance.measureUserAgentSpecificMemory) return null;
      const m = await performance.measureUserAgentSpecificMemory();
      return {
        octets: m.bytes,
        repartition: m.breakdown
          .filter((b) => b.bytes > 0)
          .map((b) => ({ octets: b.bytes, types: b.types, portee: b.attribution.map((a) => a.scope) })),
      };
    })
      .catch((e) => ({ indisponible: String(e?.message ?? e) }));
  }
  return r;
}

async function infoGpu(page) {
  return page.evaluate(() => {
    const c = document.createElement("canvas");
    const gl = c.getContext("webgl");
    if (!gl) return { webgl: false };
    const ext = gl.getExtension("WEBGL_debug_renderer_info");
    return {
      webgl: true,
      fabricant: ext ? gl.getParameter(ext.UNMASKED_VENDOR_WEBGL) : gl.getParameter(gl.VENDOR),
      rendu: ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER),
    };
  });
}

async function mesurerNavigateur(nom, serveur) {
  const type = TYPES[nom];
  const args = nom === "chromium" ? ["--enable-blink-features=ForceEagerMeasureMemory"] : [];
  const serveurNav = await type.launchServer({ headless: true, args });
  const pid = serveurNav.process().pid;
  const navigateur = await type.connect(serveurNav.wsEndpoint());
  const [largeur, hauteur] = options.fenetre ?? [1920, 1080];
  const nouveauContexte = async () => {
    const c = await navigateur.newContext({ viewport: { width: largeur, height: hauteur }, deviceScaleFactor: 1 });
    await c.addInitScript(SCRIPT_INITIAL);
    return c;
  };
  const sortie = { navigateur: nom, version: navigateur.version(), fenetre: [largeur, hauteur] };
  try {
    // Mémoire de référence : navigateur avec une page vide.
    {
      const c = await navigateur.newContext();
      const p = await c.newPage();
      await p.goto("about:blank");
      await attendre(1000);
      sortie.memoire_page_vide = memoireProcessus(pid);
      await c.close();
    }

    // Mémoire puis rendu, sur une page chargée, dans le navigateur encore neuf (juste après la page vide) : les
    // contextes fermés des chargements à froid laisseraient de la mémoire non rendue (Firefox la libère tard).
    {
      const c = await nouveauContexte();
      const { page } = await chargerCarte(c, serveur);
      await attendre(500);
      sortie.memoire_apres_chargement = { ...memoireProcessus(pid), ...(await memoirePage(page, nom, c)) };
      sortie.rendu = await scenarioRendu(page);
      await attendre(500);
      sortie.memoire_apres_rendu = { ...memoireProcessus(pid), ...(await memoirePage(page, nom, c)) };
      await c.close();
    }

    // Chargements à froid (nouveau contexte à chaque fois, aucun cache).
    sortie.chargements = [];
    for (let i = 0; i < (options.chargements ?? 5); i += 1) {
      const c = await nouveauContexte();
      const { page, temps, requetes } = await chargerCarte(c, serveur);
      sortie.chargements.push({ temps, requetes });
      if (i === 0) sortie.gpu = await infoGpu(page);
      await c.close();
    }

    // Chargements à froid sur liaison simulée.
    if (options.liaison && (options.chargements_liaison ?? 0) > 0) {
      sortie.liaison = options.liaison;
      sortie.chargements_liaison = [];
      serveur.fixerLiaison(options.liaison);
      try {
        for (let i = 0; i < options.chargements_liaison; i += 1) {
          const c = await nouveauContexte();
          const { temps } = await chargerCarte(c, serveur);
          sortie.chargements_liaison.push({ temps });
          await c.close();
        }
      } finally {
        serveur.fixerLiaison(null);
      }
    }

    // Moteur en Web Worker (banc).
    {
      const c = await navigateur.newContext();
      const p = await c.newPage();
      const q = encodeURIComponent(JSON.stringify(options.banc));
      await p.goto(`${serveur.url}/__perf/navigateur/banc.html?options=${q}`);
      await p.waitForFunction(() => window.__resultat !== undefined, null, { timeout: 120_000 });
      sortie.banc = await p.evaluate(() => window.__resultat);
      await c.close();
    }
  } finally {
    await navigateur.close();
    await serveurNav.close();
  }
  return sortie;
}

const serveur = await demarrerServeur({
  racines: {
    "/": resolve(options.dist ?? join(web, "dist")),
    "/__pkg/": resolve(options.pkg ?? join(web, "src/moteur/pkg")),
    "/__perf/": resolve(options.perf ?? "perf"),
  },
});
const resultats = [];
try {
  for (const nom of options.navigateurs ?? ["chromium", "firefox"]) {
    try {
      resultats.push(await mesurerNavigateur(nom, serveur));
    } catch (e) {
      resultats.push({ navigateur: nom, erreur: String(e?.stack ?? e) });
    }
  }
} finally {
  await serveur.fermer();
}
process.stdout.write(JSON.stringify(resultats));
