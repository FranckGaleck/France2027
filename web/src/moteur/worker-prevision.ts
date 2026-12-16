// Web Worker de prévision (ADR 0003-A4a, point 9) : sa propre instance WASM, le contexte diffusé par le Worker
// moteur, un membre à la fois (`ContratPrevision` de `messages.ts`). Aucun réseau : le WASM est servi avec le build.

import type { ModulePrevision } from "./executeur";
import { ExecuteurPrevision } from "./executeur-prevision";
import { servir } from "./hote-worker";
import init, * as pkg from "./pkg/moteur";
import urlWasm from "./pkg/moteur_bg.wasm?url";

// Vérifie à la compilation que le module généré expose la surface du Worker de prévision.
const modulePrevision: ModulePrevision = pkg;

servir(init({ module_or_path: urlWasm }).then(() => new ExecuteurPrevision(modulePrevision)));
