// Canal en mémoire entre un client et un exécuteur, sans Worker : pour les tests Node (vitest) et tout hôte sans
// Web Worker. Les messages sont clonés comme par `postMessage` (clonage structuré), de façon asynchrone.

import type { Canal } from "./client";
import type { Executeur } from "./execution";
import type { Reponse } from "./messages";

export interface OptionsCanalMemoire {
  /**
   * Retard de chaque réponse (tests de l'ordre d'arrivée) : la réponse est rendue après ce nombre de tours de la
   * boucle d'événements. Ne change que l'ordre d'arrivée, jamais le contenu.
   */
  readonly retard?: () => number;
}

function attendreTours(n: number): Promise<void> {
  let p = Promise.resolve();
  for (let i = 0; i < n; i++) p = p.then(() => new Promise<void>((r) => setTimeout(r, 0)));
  return p;
}

export function canalMemoire<Q = unknown>(executeur: Executeur, options: OptionsCanalMemoire = {}): Canal<Q> {
  let ecouteur: ((reponse: Reponse) => void) | null = null;
  let ouvert = true;
  return {
    envoyer: (requete) => {
      if (!ouvert) throw new Error("canal fermé");
      void executeur
        .traiter(structuredClone(requete))
        .then(async ({ reponse }) => {
          await attendreTours(options.retard?.() ?? 0);
          return reponse;
        })
        .then((reponse) => {
          if (ouvert) ecouteur?.(structuredClone(reponse));
        });
    },
    ecouter: (surReponse) => {
      ecouteur = surReponse;
    },
    fermer: () => {
      ouvert = false;
    },
  };
}
