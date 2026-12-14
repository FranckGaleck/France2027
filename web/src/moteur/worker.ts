// Web Worker du moteur : charge le module WASM, tient l'unique `Partie` (via `ExecuteurMoteur`) et répond aux
// requêtes du client selon le contrat de `messages.ts`.

import { chargerDonnees } from "./donnees";
import { convertirErreur } from "./erreurs";
import type { ModuleMoteur } from "./executeur";
import { ExecuteurMoteur } from "./executeur";
import type { Reponse } from "./messages";
import init, * as pkg from "./pkg/moteur";
import urlWasm from "./pkg/moteur_bg.wasm?url";

/** Portée d'un Worker dédié, réduite à ce qu'utilise le pont (évite de mêler les bibliothèques DOM et WebWorker). */
interface PorteeWorker {
  postMessage(message: Reponse, transfert: Transferable[]): void;
  addEventListener(type: "message", ecouteur: (evenement: MessageEvent<unknown>) => void): void;
}

const portee = self as unknown as PorteeWorker;

// Vérifie à la compilation que le module généré expose bien la surface attendue par le pont (D12).
const moduleMoteur: ModuleMoteur = pkg;

const pret: Promise<ExecuteurMoteur> = init({ module_or_path: urlWasm }).then(
  () => new ExecuteurMoteur(moduleMoteur, (base) => chargerDonnees(base, (url, opts) => fetch(url, opts))),
);

function repondre(reponse: Reponse, transfert: Transferable[]): void {
  portee.postMessage(reponse, transfert);
}

portee.addEventListener("message", (evenement: MessageEvent<unknown>) => {
  const message = evenement.data;
  pret.then(
    async (executeur) => {
      const { reponse, transfert } = await executeur.traiter(message);
      repondre(reponse, transfert);
    },
    (e: unknown) => {
      const cause = convertirErreur(e).message;
      const id = typeof message === "object" && message !== null ? (message as { id?: unknown }).id : undefined;
      repondre(
        {
          id: typeof id === "number" && Number.isInteger(id) ? id : -1,
          ok: false,
          erreur: { code: "MOTEUR_INDISPONIBLE", message: `chargement du WASM impossible : ${cause}` },
        },
        [],
      );
    },
  ).catch((e: unknown) => {
    // Échec d'envoi (réponse non clonable) : dernier recours, signalé par une réponse sans identifiant.
    repondre({ id: -1, ok: false, erreur: convertirErreur(e).versSerialisee() }, []);
  });
});
