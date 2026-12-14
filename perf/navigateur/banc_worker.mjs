// Worker du banc navigateur : charge le module WASM servi sous /__pkg/ et le paquet servi à la racine, puis
// exécute perf/banc_wasm.mjs (servi sous /__perf/).
import init, * as mod from "/__pkg/moteur.js";
import { mesurer } from "/__perf/banc_wasm.mjs";

self.onmessage = async (e) => {
  try {
    const exports = await init({ module_or_path: "/__pkg/moteur_bg.wasm" });
    const lire = async (nom) => new Uint8Array(await (await fetch(`/${nom}`)).arrayBuffer());
    const octets = {
      menages: await lire("menages.json"),
      params: await lire("params.json"),
      territoires: await lire("territoires.json"),
    };
    const r = mesurer(mod, exports.memory, octets, e.data);
    r.isolation = self.crossOriginIsolated;
    self.postMessage(r);
  } catch (err) {
    self.postMessage({ erreur: String(err?.stack ?? err) });
  }
};
