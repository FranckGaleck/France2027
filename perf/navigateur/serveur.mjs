// Serveur statique du banc navigateur (perf/navigateur/mesurer.mjs), sans réseau extérieur.
//
// - `/`        : la construction de l'interface (web/dist), comme `vite preview`, compressée en gzip (niveau 6) ;
// - `/__pkg/`  : le module WASM généré (web/src/moteur/pkg), pour le banc du moteur en Web Worker ;
// - `/__perf/` : les pages et scripts de perf/.
//
// En-têtes COOP/COEP : la page est isolée (crossOriginIsolated), ce qui donne une horloge fine dans le Worker
// et `performance.measureUserAgentSpecificMemory()` dans Chromium. `Cache-Control: no-store` : chaque
// chargement est un chargement à froid. Chaque réponse est consignée (chemin, octets bruts, octets envoyés).
// `fixerLiaison({mbits, latenceMs})` : débit et latence simulés côté serveur (file d'attente unique, comme un lien partagé).

import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { extname, join, normalize, resolve } from "node:path";
import { gzipSync } from "node:zlib";

const TYPES = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".mjs": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".wasm": "application/wasm",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".ico": "image/x-icon",
};
const COMPRESSIBLES = new Set([".html", ".js", ".mjs", ".css", ".json", ".wasm", ".svg"]);
export const NIVEAU_GZIP = 6;
const MORCEAU = 16 * 1024;

const attendre = (ms) => new Promise((r) => setTimeout(r, ms));

/**
 * @param {{racines: Record<string, string>}} options
 *   racines : préfixe d'URL → dossier (le plus long préfixe l'emporte)
 */
export async function demarrerServeur({ racines }) {
  const prefixes = Object.keys(racines).sort((a, b) => b.length - a.length);
  const cache = new Map();
  const journal = [];
  let liaison = null;
  let libreA = 0;

  const fichier = async (chemin) => {
    if (!cache.has(chemin)) {
      const brut = await readFile(chemin);
      const ext = extname(chemin);
      cache.set(chemin, { brut, gz: COMPRESSIBLES.has(ext) ? gzipSync(brut, { level: NIVEAU_GZIP }) : null, ext });
    }
    return cache.get(chemin);
  };

  const envoyer = async (res, corps) => {
    if (!liaison) {
      res.end(corps);
      return;
    }
    await attendre(liaison.latenceMs);
    const octetsParMs = (liaison.mbits * 1e6) / 8 / 1000;
    for (let i = 0; i < corps.length; i += MORCEAU) {
      const bout = corps.subarray(i, i + MORCEAU);
      const maintenant = performance.now();
      const debut = Math.max(maintenant, libreA);
      libreA = debut + bout.length / octetsParMs;
      if (libreA > maintenant) await attendre(libreA - maintenant);
      res.write(bout);
    }
    res.end();
  };

  const serveur = createServer(async (req, res) => {
    const url = new URL(req.url ?? "/", "http://localhost");
    let chemin = decodeURIComponent(url.pathname);
    const prefixe = prefixes.find((p) => chemin.startsWith(p));
    if (!prefixe) {
      res.writeHead(404).end();
      return;
    }
    const racine = resolve(racines[prefixe]);
    let relatif = chemin.slice(prefixe.length);
    if (relatif === "" || relatif.endsWith("/")) relatif += "index.html";
    chemin = normalize(join(racine, relatif));
    if (!chemin.startsWith(racine)) {
      res.writeHead(403).end();
      return;
    }
    let f;
    try {
      f = await fichier(chemin);
    } catch {
      journal.push({ chemin: url.pathname, statut: 404, octets_bruts: 0, octets_envoyes: 0 });
      res.writeHead(404, { "Cross-Origin-Embedder-Policy": "require-corp" }).end();
      return;
    }
    const gzip = f.gz && /\bgzip\b/.test(String(req.headers["accept-encoding"] ?? ""));
    const corps = gzip ? f.gz : f.brut;
    res.writeHead(200, {
      "Content-Type": TYPES[f.ext] ?? "application/octet-stream",
      "Content-Length": String(corps.length),
      ...(gzip ? { "Content-Encoding": "gzip" } : {}),
      "Cache-Control": "no-store",
      "Cross-Origin-Opener-Policy": "same-origin",
      "Cross-Origin-Embedder-Policy": "require-corp",
      "Cross-Origin-Resource-Policy": "same-origin",
    });
    journal.push({ chemin: url.pathname, statut: 200, octets_bruts: f.brut.length, octets_envoyes: corps.length });
    await envoyer(res, corps);
  });

  await new Promise((r) => serveur.listen(0, "127.0.0.1", r));
  const adresse = serveur.address();
  return {
    url: `http://127.0.0.1:${adresse.port}`,
    journal,
    viderJournal: () => journal.splice(0, journal.length),
    fixerLiaison: (l) => {
      liaison = l;
      libreA = 0;
    },
    fermer: () =>
      new Promise((r) => {
        serveur.close(r);
        serveur.closeAllConnections();
      }),
  };
}
