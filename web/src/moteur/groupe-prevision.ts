// Groupe de K Workers de prévision (ADR 0003-A4a, point 9).
//
// Chaque Worker a sa propre instance WASM et le contexte diffusé après chaque mois. Les membres d'une prévision sont
// distribués **un par un** (file dynamique : un Worker libre prend le membre suivant), et les résultats sont remis
// **dans l'ordre de m** (1 à M) quel que soit leur ordre d'arrivée. Le groupe ne lit pas les octets des membres et ne
// calcule rien : l'agrégation (médiane, quantiles, sommes dans l'ordre des membres) est faite par le moteur
// (`integrerPrevision` sur le Worker moteur). Aucun `SharedArrayBuffer` : des messages et des `ArrayBuffer` suffisent.
//
// Annulation : une tâche annulée retire ses membres pas encore commencés ; ceux qui sont en cours finissent et leur
// résultat est ignoré. On ne tue pas de Worker.

import { ErreurMoteur } from "./erreurs";
import type { ContratPrevision, RequetePrevision, ResultatMembreTransporte } from "./messages";
import type { Canal } from "./rpc";
import { canalWorker, ClientRpc } from "./rpc";
import type { ContextePrevision, Horizon, Lot, ResumeMembre } from "./types";

/** Client d'un Worker de prévision. */
export class ClientPrevision extends ClientRpc<ContratPrevision> {
  readonly pret: Promise<{ versionMoteur: string }>;

  constructor(canal: Canal<RequetePrevision>) {
    super(canal);
    this.pret = this.envoyer("initialiser", {});
    this.pret.catch(() => undefined);
  }

  fournirContexte(octets: Uint8Array, empreinte: string): Promise<null> {
    return this.envoyer("fournirContexte", { octets, empreinte });
  }

  prevoirMembre(empreinteContexte: string, m: number, lot: Lot, horizon: Horizon): Promise<ResultatMembreTransporte> {
    return this.envoyer("prevoirMembre", { empreinteContexte, m, lot, horizon });
  }

  async fermer(): Promise<void> {
    if (this.cloture !== null) return;
    try {
      await this.envoyer("fermer", {});
    } finally {
      this.cloturer(new ErreurMoteur("MOTEUR_FERME", "Worker de prévision fermé"));
    }
  }
}

/**
 * Nombre de Workers de prévision recommandé par l'ADR 0003-A4a (point 18) : `min(4, max(2, ⌊n / 2⌋))` pour `n`
 * processeurs logiques ; 2 si `n` est inconnu. Arithmétique entière seulement.
 */
export function nombreWorkersPrevision(processeurs: number | undefined): number {
  if (processeurs === undefined || !Number.isInteger(processeurs) || processeurs < 0) return 2;
  const moitie = (processeurs - (processeurs % 2)) / 2;
  if (moitie < 2) return 2;
  if (moitie > 4) return 4;
  return moitie;
}

/** Progression d'une prévision : un point par membre reçu. */
export interface ProgressionMembre {
  /** Membre reçu (1 à M). */
  readonly m: number;
  /** Nombre de membres reçus pour cette prévision. */
  readonly recus: number;
  /** M. */
  readonly total: number;
  readonly resume: ResumeMembre;
}

export type Priorite = "interactive" | "fond";

export interface OptionsTache {
  /** `interactive` : servie avant les tâches de fond (préparation pendant l'avance). Par défaut : `fond`. */
  readonly priorite?: Priorite;
  readonly surMembre?: (progression: ProgressionMembre) => void;
}

/** Tâche de prévision confiée au groupe. */
export interface TachePrevision {
  /** Octets des membres 1 à M, dans l'ordre de `m` ; rejet `PREVISION_ANNULEE` si la tâche est annulée. */
  readonly resultat: Promise<Uint8Array[]>;
  /** Empreinte du contexte sur lequel la tâche est calculée. */
  readonly empreinteContexte: string;
  /** Retire les membres pas encore commencés et ignore ceux en cours. */
  annuler(motif?: string): void;
  /** Passe la tâche en priorité interactive. */
  prioriser(): void;
}

interface Tache {
  readonly numero: number;
  readonly lot: Lot;
  readonly horizon: Horizon;
  readonly empreinteContexte: string;
  readonly total: number;
  priorite: Priorite;
  /** Membres pas encore distribués, en ordre croissant. */
  readonly aDistribuer: number[];
  /** Résultat du membre m à l'indice m − 1. */
  readonly resultats: (Uint8Array | undefined)[];
  recus: number;
  finie: boolean;
  readonly surMembre: ((p: ProgressionMembre) => void) | undefined;
  resoudre(membres: Uint8Array[]): void;
  rejeter(e: ErreurMoteur): void;
}

interface Membre {
  readonly client: ClientPrevision;
  occupe: boolean;
  vivant: boolean;
}

export class GroupePrevision {
  private readonly membres: Membre[];
  private contexte: { readonly empreinte: string; readonly membres: number } | null = null;
  private taches: Tache[] = [];
  private prochaineTache = 1;
  private ferme = false;

  constructor(clients: readonly ClientPrevision[]) {
    if (clients.length === 0) throw new ErreurMoteur("ERREUR_INTERNE", "groupe de prévision sans Worker");
    this.membres = clients.map((client) => ({ client, occupe: false, vivant: true }));
    for (const w of this.membres) {
      w.client.surCloture(() => {
        this.retirer(w);
      });
    }
  }

  /** Nombre de Workers encore utilisables. */
  get taille(): number {
    return this.membres.filter((w) => w.vivant).length;
  }

  /** Vrai tant qu'au moins un Worker est utilisable. */
  get disponible(): boolean {
    return !this.ferme && this.taille > 0;
  }

  /** Empreinte du contexte diffusé, ou `null`. */
  get empreinteContexte(): string | null {
    return this.contexte?.empreinte ?? null;
  }

  /**
   * Diffuse un nouveau contexte à tous les Workers. Les tâches calculées sur un autre contexte sont annulées. Le
   * contexte est envoyé avant toute requête de membre qui le cite : chaque Worker traite ses messages dans l'ordre.
   */
  async diffuserContexte(contexte: ContextePrevision): Promise<void> {
    this.exigerOuvert();
    for (const t of [...this.taches]) {
      if (t.empreinteContexte !== contexte.empreinte) this.terminer(t, annulee("nouveau contexte de prévision"));
    }
    this.contexte = { empreinte: contexte.empreinte, membres: contexte.membres };
    await Promise.all(
      this.membres
        .filter((w) => w.vivant)
        .map((w) =>
          w.client.fournirContexte(contexte.octets, contexte.empreinte).catch((e: unknown) => {
            // Un Worker qui ne prend pas le contexte est retiré du groupe ; les autres continuent.
            this.retirer(w, e);
          }),
        ),
    );
    if (this.taille === 0) throw new ErreurMoteur("MOTEUR_INDISPONIBLE", "aucun Worker de prévision utilisable");
  }

  /** Confie une prévision au groupe : tous les membres 1 à M du contexte courant, pour ce lot et cet horizon. */
  calculer(lot: Lot, horizon: Horizon, options: OptionsTache = {}): TachePrevision {
    this.exigerOuvert();
    const contexte = this.contexte;
    if (contexte === null) {
      throw new ErreurMoteur("PREVISION_INCOHERENTE", "aucun contexte de prévision diffusé au groupe");
    }
    let resoudre: (m: Uint8Array[]) => void = () => undefined;
    let rejeter: (e: ErreurMoteur) => void = () => undefined;
    const resultat = new Promise<Uint8Array[]>((ok, ko) => {
      resoudre = ok;
      rejeter = ko;
    });
    // Le rejet est relayé à qui attend `resultat` ; aucun rejet non traité si personne n'attend.
    resultat.catch(() => undefined);
    const aDistribuer: number[] = [];
    for (let m = 1; m <= contexte.membres; m++) aDistribuer.push(m);
    const tache: Tache = {
      numero: this.prochaineTache++,
      lot,
      horizon,
      empreinteContexte: contexte.empreinte,
      total: contexte.membres,
      priorite: options.priorite ?? "fond",
      aDistribuer,
      resultats: new Array<Uint8Array | undefined>(contexte.membres).fill(undefined),
      recus: 0,
      finie: false,
      surMembre: options.surMembre,
      resoudre,
      rejeter,
    };
    if (tache.total === 0) {
      // Ensemble vide : rien à distribuer ; le moteur refusera l'intégration (`PREVISION_INCOHERENTE`).
      tache.finie = true;
      resoudre([]);
    } else {
      this.taches.push(tache);
      this.distribuer();
    }
    return {
      resultat,
      empreinteContexte: tache.empreinteContexte,
      annuler: (motif) => {
        this.terminer(tache, annulee(motif ?? "prévision annulée"));
      },
      prioriser: () => {
        if (!tache.finie && tache.priorite !== "interactive") {
          tache.priorite = "interactive";
          this.distribuer();
        }
      },
    };
  }

  /** Annule toutes les tâches en cours (mois avancé, partie remplacée). */
  annulerTout(motif: string): void {
    for (const t of [...this.taches]) this.terminer(t, annulee(motif));
  }

  /** Annule les tâches et ferme les Workers. */
  async fermer(): Promise<void> {
    if (this.ferme) return;
    this.annulerTout("groupe de prévision fermé");
    this.ferme = true;
    await Promise.all(this.membres.map((w) => w.client.fermer().catch(() => undefined)));
  }

  private exigerOuvert(): void {
    if (this.ferme) throw new ErreurMoteur("MOTEUR_FERME", "groupe de prévision fermé");
  }

  /** Prochaine tâche à servir : interactives d'abord, puis de fond, chacune dans l'ordre de création. */
  private prochaine(): Tache | undefined {
    const ouvertes = this.taches.filter((t) => !t.finie && t.aDistribuer.length > 0);
    return ouvertes.find((t) => t.priorite === "interactive") ?? ouvertes[0];
  }

  private distribuer(): void {
    for (const w of this.membres) {
      if (!w.vivant || w.occupe) continue;
      const tache = this.prochaine();
      const m = tache?.aDistribuer.shift();
      if (tache === undefined || m === undefined) return;
      w.occupe = true;
      w.client.prevoirMembre(tache.empreinteContexte, m, tache.lot, tache.horizon).then(
        (r) => {
          w.occupe = false;
          this.recevoir(tache, m, r);
          this.distribuer();
        },
        (e: unknown) => {
          w.occupe = false;
          this.echecMembre(w, tache, m, e);
          this.distribuer();
        },
      );
    }
  }

  private recevoir(tache: Tache, m: number, r: ResultatMembreTransporte): void {
    // Résultat d'une tâche annulée ou d'un contexte périmé : ignoré.
    if (tache.finie) return;
    const { resume } = r;
    if (resume.m !== m || resume.empreinte_contexte !== tache.empreinteContexte || resume.horizon !== tache.horizon) {
      this.terminer(
        tache,
        new ErreurMoteur(
          "PREVISION_INCOHERENTE",
          `membre ${String(m)} : résumé inattendu (m = ${String(resume.m)}, horizon ${resume.horizon})`,
        ),
      );
      return;
    }
    if (tache.resultats[m - 1] === undefined) {
      tache.resultats[m - 1] = r.octets;
      tache.recus += 1;
    }
    tache.surMembre?.({ m, recus: tache.recus, total: tache.total, resume });
    if (tache.recus === tache.total) {
      const ordonnes = tache.resultats.filter((o): o is Uint8Array => o !== undefined);
      this.retirerTache(tache);
      tache.finie = true;
      tache.resoudre(ordonnes);
    }
  }

  private echecMembre(w: Membre, tache: Tache, m: number, e: unknown): void {
    const erreur = e instanceof ErreurMoteur ? e : new ErreurMoteur("ERREUR_INTERNE", String(e));
    const workerPerdu = erreur.code === "MOTEUR_INDISPONIBLE" || erreur.code === "MOTEUR_FERME";
    if (workerPerdu) {
      this.retirer(w, erreur);
      // Le membre est rendu à la file pour un autre Worker (même calcul pur : même résultat).
      if (!tache.finie && this.taille > 0) {
        tache.aDistribuer.unshift(m);
        tache.aDistribuer.sort((a, b) => a - b);
      }
      return;
    }
    if (!tache.finie) this.terminer(tache, erreur);
  }

  /** Retire un Worker hors d'usage ; sans Worker restant, toutes les tâches échouent. */
  private retirer(w: Membre, cause?: unknown): void {
    if (!w.vivant) return;
    w.vivant = false;
    if (this.taille === 0) {
      const detail = cause instanceof Error ? cause.message : "Workers de prévision hors d'usage";
      for (const t of [...this.taches]) this.terminer(t, new ErreurMoteur("MOTEUR_INDISPONIBLE", detail));
    }
  }

  private retirerTache(tache: Tache): void {
    this.taches = this.taches.filter((t) => t !== tache);
  }

  private terminer(tache: Tache, erreur: ErreurMoteur): void {
    if (tache.finie) return;
    tache.finie = true;
    tache.aDistribuer.length = 0;
    this.retirerTache(tache);
    tache.rejeter(erreur);
  }
}

function annulee(motif: string): ErreurMoteur {
  return new ErreurMoteur("PREVISION_ANNULEE", motif);
}

/** Démarre `k` Workers de prévision (module ES, chacun avec son instance WASM) et renvoie leur groupe. */
export function creerGroupePrevision(k: number): GroupePrevision {
  const clients: ClientPrevision[] = [];
  for (let i = 1; i <= k; i++) {
    const worker = new Worker(new URL("./worker-prevision.ts", import.meta.url), {
      type: "module",
      name: `prevision-${String(i)}`,
    });
    clients.push(new ClientPrevision(canalWorker<RequetePrevision>(worker)));
  }
  return new GroupePrevision(clients);
}
