// Socle commun des exécuteurs de Worker (moteur et prévision) : file d'exécution, validation de la forme des
// messages, conversion des erreurs, mise hors service après une panique WASM et tampons à transférer.
// Aucune logique économique : conversion de types et d'erreurs seulement.

import { convertirErreur, ErreurMoteur } from "./erreurs";
import type { Contrat, Reponse, RequeteContrat, RequeteDeContrat, ResultatDe, TypeDe } from "./messages";
import { identifiantDe } from "./messages";

/** Réponse et tampons à transférer avec elle. */
export interface SortieExecuteur {
  readonly reponse: Reponse;
  readonly transfert: Transferable[];
}

/** Ce que sait faire un exécuteur, vu d'un canal (Worker réel ou canal en mémoire). */
export interface Executeur {
  traiter(message: unknown): Promise<SortieExecuteur>;
}

/** Gestionnaire de chaque type de requête d'un contrat. */
export type Gestionnaires<C extends Contrat<C>> = {
  readonly [K in TypeDe<C>]: (requete: RequeteContrat<C, K>) => Promise<ResultatDe<C, K>> | ResultatDe<C, K>;
};

/** JSON produit par le moteur ; son type (contrat de `docs/DATA_CONTRACTS.md`) est donné à l'endroit de l'appel. */
// eslint-disable-next-line @typescript-eslint/no-unnecessary-type-parameters -- le paramètre nomme la forme du contrat attendue
export function analyser<T>(json: string): T {
  return JSON.parse(json) as T;
}

/** Une panique Rust apparaît en JavaScript comme une `WebAssembly.RuntimeError` : l'instance n'est plus sûre. */
function estPanique(e: unknown): boolean {
  return typeof WebAssembly !== "undefined" && e instanceof WebAssembly.RuntimeError;
}

/** Tampon possédé en entier (jamais une vue sur la mémoire du WASM ni un tampon partagé). */
function tamponPossede(v: unknown): ArrayBuffer | null {
  if (!(v instanceof Uint8Array)) return null;
  const tampon = v.buffer;
  if (!(tampon instanceof ArrayBuffer)) return null;
  return v.byteOffset === 0 && v.byteLength === tampon.byteLength ? tampon : null;
}

/**
 * Tampons à transférer avec un résultat : le résultat lui-même s'il est un `Uint8Array` possédé, ou ceux de ses
 * champs directs (`{ octets }` d'un contexte ou d'un membre). Jamais deux fois le même tampon.
 */
export function tamponsATransferer(resultat: unknown): Transferable[] {
  const tampons = new Set<ArrayBuffer>();
  const direct = tamponPossede(resultat);
  if (direct !== null) tampons.add(direct);
  else if (typeof resultat === "object" && resultat !== null && !Array.isArray(resultat)) {
    for (const valeur of Object.values(resultat)) {
      const t = tamponPossede(valeur);
      if (t !== null) tampons.add(t);
    }
  }
  return [...tampons];
}

/** Exécuteur d'un contrat : requêtes traitées une à une, dans l'ordre d'arrivée. */
export abstract class ExecuteurContrat<C extends Contrat<C>> implements Executeur {
  private horsService: string | null = null;
  private file: Promise<unknown> = Promise.resolve();

  protected abstract readonly gestionnaires: Gestionnaires<C>;
  protected abstract estRequete(message: unknown): message is RequeteDeContrat<C>;
  /** Oublie l'instance WASM devenue inutilisable (panique). */
  protected abstract oublierInstance(): void;

  /**
   * Traite un message reçu. Les requêtes sont exécutées une à une dans l'ordre d'arrivée (le chargement des
   * données est asynchrone : sans file, deux requêtes pourraient s'entrelacer).
   */
  traiter(message: unknown): Promise<SortieExecuteur> {
    const suite = this.file.then(() => this.traiterMaintenant(message));
    this.file = suite.catch(() => undefined);
    return suite;
  }

  private async traiterMaintenant(message: unknown): Promise<SortieExecuteur> {
    if (!this.estRequete(message)) {
      return echec(identifiantDe(message), new ErreurMoteur("REQUETE_INVALIDE", "message hors contrat"));
    }
    const { id, type } = message;
    if (this.horsService !== null && type !== "fermer") {
      return echec(id, new ErreurMoteur("MOTEUR_INDISPONIBLE", this.horsService));
    }
    try {
      const gestionnaire = this.gestionnaires[type];
      const resultat = await gestionnaire(message);
      return { reponse: { id, ok: true, resultat }, transfert: tamponsATransferer(resultat) };
    } catch (e) {
      if (estPanique(e)) {
        this.horsService = `le moteur a paniqué et doit être rechargé (${e instanceof Error ? e.message : String(e)})`;
        this.oublierInstance();
        return echec(id, new ErreurMoteur("MOTEUR_INDISPONIBLE", this.horsService));
      }
      return echec(id, convertirErreur(e));
    }
  }
}

function echec(id: number, erreur: ErreurMoteur): SortieExecuteur {
  return { reponse: { id, ok: false, erreur: erreur.versSerialisee() }, transfert: [] };
}
