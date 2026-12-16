// Branchement d'un exécuteur sur la portée d'un Worker dédié : chaque message reçu est traité dans l'ordre et sa
// réponse renvoyée avec les tampons à transférer. Partagé par le Worker moteur et les Workers de prévision.

import { convertirErreur } from "./erreurs";
import type { Executeur } from "./execution";
import type { Reponse } from "./messages";
import { identifiantDe } from "./messages";

/** Portée d'un Worker dédié, réduite à ce qu'utilise le pont (évite de mêler les bibliothèques DOM et WebWorker). */
interface PorteeWorker {
  postMessage(message: Reponse, transfert: Transferable[]): void;
  addEventListener(type: "message", ecouteur: (evenement: MessageEvent<unknown>) => void): void;
}

/** Sert les requêtes reçues par le Worker courant avec l'exécuteur `pret` (WASM chargé de façon asynchrone). */
export function servir(pret: Promise<Executeur>): void {
  const portee = self as unknown as PorteeWorker;
  const repondre = (reponse: Reponse, transfert: Transferable[]): void => {
    portee.postMessage(reponse, transfert);
  };
  portee.addEventListener("message", (evenement: MessageEvent<unknown>) => {
    const message = evenement.data;
    pret
      .then(
        async (executeur) => {
          const { reponse, transfert } = await executeur.traiter(message);
          repondre(reponse, transfert);
        },
        (e: unknown) => {
          const cause = convertirErreur(e).message;
          repondre(
            {
              id: identifiantDe(message),
              ok: false,
              erreur: { code: "MOTEUR_INDISPONIBLE", message: `chargement du WASM impossible : ${cause}` },
            },
            [],
          );
        },
      )
      .catch((e: unknown) => {
        // Échec d'envoi (réponse non clonable) : dernier recours, signalé par une réponse sans identifiant.
        repondre({ id: -1, ok: false, erreur: convertirErreur(e).versSerialisee() }, []);
      });
  });
}
