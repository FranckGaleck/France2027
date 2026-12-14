// Banc WASM sous Node : charge le module de web/src/moteur/pkg (initSync) et le paquet data/jeu, puis écrit
// le résultat de banc_wasm.mjs en JSON sur la sortie standard.
// Usage : node perf/wasm_node.mjs <dossier pkg> <dossier data/jeu> <options JSON>

import { readFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { mesurer } from "./banc_wasm.mjs";

const [pkg, donnees, optionsJson] = process.argv.slice(2);
if (!pkg || !donnees || !optionsJson) {
  console.error("usage : node perf/wasm_node.mjs <pkg> <data/jeu> <options JSON>");
  process.exit(2);
}
const mod = await import(pathToFileURL(resolve(pkg, "moteur.js")).href);
const exports = mod.initSync({ module: readFileSync(join(pkg, "moteur_bg.wasm")) });
const lire = (nom) => new Uint8Array(readFileSync(join(donnees, nom)));
const octets = { menages: lire("menages.json"), params: lire("params.json"), territoires: lire("territoires.json") };
const resultat = mesurer(mod, exports.memory, octets, JSON.parse(optionsJson));
resultat.hote = `node ${process.version}`;
process.stdout.write(JSON.stringify(resultat));
