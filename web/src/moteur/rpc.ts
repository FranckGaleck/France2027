// Appel de procédure sur un canal (Worker réel ou canal en mémoire), commun au client du Worker moteur et aux
// clients des Workers de prévision : identifiants de requêtes, association des réponses, pannes et fermeture.

import { ErreurMoteur } from "./erreurs";
import type { Contrat, ParametresDe, Reponse, RequeteDeContrat, ResultatDe, TypeDe } from "./messages";

/** Canal vers un Worker (abstrait pour les tests : un canal en mémoire remplace le vrai Worker). */
export interface Canal<Q = unknown> {
  envoyer(requete: Q): void;
  /** Branche le traitement des réponses et des pannes (appelé une fois par le client). */
  ecouter(surReponse: (reponse: Reponse) => void, surPanne: (detail: string) => void): void;
  fermer(): void;
}

/** Canal au-dessus d'un vrai `Worker`. */
export function canalWorker<Q>(worker: Worker): Canal<Q> {
  return {
    envoyer: (requete) => {
      worker.postMessage(requete);
    },
    ecouter: (surReponse, surPanne) => {
      worker.addEventListener("message", (e: MessageEvent<Reponse>) => {
        surReponse(e.data);
      });
      worker.addEventListener("messageerror", () => {
        surPanne("réponse du Worker illisible");
      });
      worker.addEventListener("error", (e: ErrorEvent) => {
        e.preventDefault();
        surPanne(`Worker en erreur : ${e.message || "cause inconnue"}`);
      });
    },
    fermer: () => {
      worker.terminate();
    },
  };
}

interface EnAttente {
  resoudre(valeur: unknown): void;
  rejeter(erreur: ErreurMoteur): void;
}

/** Client d'un contrat : chaque appel envoie une requête et résout sa réponse, ou rejette une `ErreurMoteur`. */
export class ClientRpc<C extends Contrat<C>> {
  private prochainId = 1;
  private readonly enAttente = new Map<number, EnAttente>();
  private fermeture: ErreurMoteur | null = null;
  private readonly ecouteursCloture: ((erreur: ErreurMoteur) => void)[] = [];

  constructor(private readonly canal: Canal<RequeteDeContrat<C>>) {
    canal.ecouter(
      (r) => {
        this.recevoir(r);
      },
      (detail) => {
        this.panne(detail);
      },
    );
  }

  /** Nombre de requêtes sans réponse (diagnostic et tests). */
  get requetesEnAttente(): number {
    return this.enAttente.size;
  }

  /** Erreur de clôture (fermeture ou panne), ou `null` si le client est utilisable. */
  get cloture(): ErreurMoteur | null {
    return this.fermeture;
  }

  /** Appelé une fois, à la clôture (fermeture volontaire ou panne du Worker). */
  surCloture(ecouteur: (erreur: ErreurMoteur) => void): void {
    if (this.fermeture !== null) ecouteur(this.fermeture);
    else this.ecouteursCloture.push(ecouteur);
  }

  protected envoyer<K extends TypeDe<C>>(type: K, parametres: ParametresDe<C, K>): Promise<ResultatDe<C, K>> {
    if (this.fermeture !== null) return Promise.reject(this.fermeture);
    const id = this.prochainId++;
    const requete = { ...parametres, id, type } as unknown as RequeteDeContrat<C>;
    return new Promise<ResultatDe<C, K>>((resoudre, rejeter) => {
      this.enAttente.set(id, { resoudre, rejeter });
      try {
        this.canal.envoyer(requete);
      } catch (e) {
        this.enAttente.delete(id);
        const cause = e instanceof Error ? e.message : String(e);
        rejeter(new ErreurMoteur("MOTEUR_INDISPONIBLE", `envoi au Worker impossible : ${cause}`));
      }
    });
  }

  /** Clôt le client : requêtes en vol et suivantes rejetées avec `erreur`, canal fermé. */
  protected cloturer(erreur: ErreurMoteur): void {
    const premiere = this.fermeture === null;
    if (premiere) this.fermeture = erreur;
    for (const attente of this.enAttente.values()) attente.rejeter(erreur);
    this.enAttente.clear();
    this.canal.fermer();
    if (premiere) for (const e of this.ecouteursCloture.splice(0)) e(erreur);
  }

  private recevoir(reponse: Reponse): void {
    const attente = this.enAttente.get(reponse.id);
    if (attente === undefined) {
      // Réponse sans demandeur (identifiant -1 : requête illisible côté Worker) : une erreur ne doit pas se perdre.
      if (!reponse.ok) this.panne(`réponse orpheline du Worker : ${reponse.erreur.code}: ${reponse.erreur.message}`);
      return;
    }
    this.enAttente.delete(reponse.id);
    if (reponse.ok) attente.resoudre(reponse.resultat);
    else attente.rejeter(ErreurMoteur.depuisSerialisee(reponse.erreur));
  }

  private panne(detail: string): void {
    this.cloturer(new ErreurMoteur("MOTEUR_INDISPONIBLE", detail));
  }
}
