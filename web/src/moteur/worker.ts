// Web Worker du moteur : charge le module WASM, tient l'unique `Partie` (via `ExecuteurMoteur`) et répond aux
// requêtes du client selon le contrat `ContratMoteur` de `messages.ts`.

import { chargerDonnees } from "./donnees";
import type { ModuleMoteur } from "./executeur";
import { ExecuteurMoteur } from "./executeur";
import { servir } from "./hote-worker";
import init, * as pkg from "./pkg/moteur";
import urlWasm from "./pkg/moteur_bg.wasm?url";

// Vérifie à la compilation que le module généré expose bien la surface attendue par le pont (D12, A4a point 17).
const moduleMoteur: ModuleMoteur = pkg;

servir(
  init({ module_or_path: urlWasm }).then(
    () => new ExecuteurMoteur(moduleMoteur, (base) => chargerDonnees(base, (url, opts) => fetch(url, opts))),
  ),
);
