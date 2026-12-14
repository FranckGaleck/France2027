// Banc WASM partagé par Node (perf/wasm_node.mjs) et le navigateur (perf/banc_worker.mjs) : mêmes appels que
// le banc natif (perf/natif/src/main.rs). Durées en millisecondes (performance.now()). L'horloge sert au banc
// seulement : le moteur n'en lit aucune.

/**
 * @param {object} mod module généré par wasm-bindgen (web/src/moteur/pkg/moteur.js), déjà initialisé
 * @param {WebAssembly.Memory} memoire mémoire linéaire de l'instance
 * @param {{menages: Uint8Array, params: Uint8Array, territoires: Uint8Array}} octets paquet de données
 * @param {{graine: string, mois: number, repetitions: number, commandes: [string, string]}} options
 */
export function mesurer(mod, memoire, octets, options) {
  const { graine, mois, repetitions, commandes } = options;
  const memoireAvant = memoire.buffer.byteLength;
  const creation = [];
  let partie = null;
  for (let i = 0; i < repetitions; i += 1) {
    const t = performance.now();
    const p = new mod.Partie(octets.menages, octets.params, octets.territoires, graine);
    creation.push(performance.now() - t);
    if (partie) partie.free();
    partie = p;
  }
  const pas = [];
  let empreinte = "";
  const debutSerie = performance.now();
  for (let k = 0; k < mois; k += 1) {
    partie.appliquer(commandes[k % 2]);
    const t = performance.now();
    empreinte = partie.avancerMois();
    pas.push(performance.now() - t);
  }
  const serie = performance.now() - debutSerie;
  const chrono = (f) => {
    const d = [];
    for (let i = 0; i < repetitions; i += 1) {
      const t = performance.now();
      const json = f();
      // Le pont analyse le JSON : on le compte avec l'appel, comme dans le Worker du jeu.
      JSON.parse(json);
      d.push(performance.now() - t);
    }
    return d;
  };
  const agregatsTerritoires = chrono(() => partie.agregatsTerritoires());
  const agregatNational = chrono(() => partie.agregatNational());
  const sortiesFoyers = chrono(() => partie.sortiesFoyers());
  const resultat = {
    creation_ms: creation,
    pas_ms: pas,
    serie_pas_ms: serie,
    agregats_territoires_ms: agregatsTerritoires,
    agregat_national_ms: agregatNational,
    sorties_foyers_ms: sortiesFoyers,
    empreinte_finale: empreinte,
    mois: partie.mois(),
    memoire_wasm_octets_avant: memoireAvant,
    memoire_wasm_octets: memoire.buffer.byteLength,
  };
  partie.free();
  return resultat;
}
