// Canal en mémoire entre le client et un `ExecuteurMoteur`, sans Worker : pour les tests Node (vitest) et tout
// hôte sans Web Worker. Les messages sont clonés comme par `postMessage` (clonage structuré), de façon asynchrone.

import type { CanalMoteur } from "./client";
import type { ExecuteurMoteur } from "./executeur";
import type { Reponse } from "./messages";

export function canalMemoire(executeur: ExecuteurMoteur): CanalMoteur {
  let ecouteur: ((reponse: Reponse) => void) | null = null;
  let ouvert = true;
  return {
    envoyer: (requete) => {
      if (!ouvert) throw new Error("canal fermé");
      void executeur.traiter(structuredClone(requete)).then(({ reponse }) => {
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
