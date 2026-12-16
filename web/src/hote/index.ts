// Point d'entrée de l'hôte : le reste de l'interface obtient `Hote` une fois, au démarrage, par `creerHote()`.
// L'implémentation de bureau (`web/src/hote/bureau/`, ADR 0007) sera choisie au build par une constante de Vite,
// jamais par une détection à l'exécution.

import type { Hote } from "./hote";
import { creerHoteWeb } from "./web";

export type * from "./hote";

export function creerHote(): Hote {
  return creerHoteWeb();
}
