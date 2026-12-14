// Implémentation web de `Hote` (ADR 0007, point 1 : `web/src/hote/web/`).

import type { Hote } from "../hote";
import { detecterProfil, environnementNavigateur } from "../profil";
import { creerHorlogeWeb } from "./horloge";
import { creerPartageWeb } from "./partage";

export function creerHoteWeb(): Hote {
  return {
    // Fixé une fois, au démarrage (ADR 0010, point 1.1).
    profil: detecterProfil(environnementNavigateur()),
    partage: creerPartageWeb(),
    horloge: creerHorlogeWeb(),
  };
}
