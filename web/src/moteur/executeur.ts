// Exécuteur des requêtes du Worker : tient l'unique instance de `Partie` et traduit chaque requête du contrat
// (`messages.ts`) en appel au module WASM. Aucune logique économique : conversion de types et d'erreurs seulement.
//
// Séparé de `worker.ts` pour être testé sans navigateur (module WASM réel chargé par `initSync`, ou module factice).

import { lireMillesime } from "./donnees";
import { convertirErreur, ErreurMoteur } from "./erreurs";
import type { Requete, RequeteDe, Reponse, Resultat, TypeRequete } from "./messages";
import { estRequete } from "./messages";
import type {
  AgregatNational,
  AgregatTerritoire,
  BancLibm,
  DonneesBrutes,
  EntreeJournal,
  InfoPartie,
  SortiesFoyers,
} from "./types";

/** Instance de partie exposée par le module généré (`pkg/moteur.d.ts`, ADR 0003 D12). */
export interface PartieWasm {
  free(): void;
  appliquer(commandeJson: string): void;
  avancerMois(): string;
  mois(): number;
  graine(): string;
  empreinte(): string;
  empreinteDonnees(): string;
  empreintes(): string;
  journal(): string;
  sauver(): Uint8Array;
  agregatsTerritoires(): string;
  agregatNational(): string;
  sortiesFoyers(): string;
}

/** Surface du module WASM utilisée par le pont ; `worker.ts` vérifie à la compilation que `pkg` s'y conforme. */
export interface ModuleMoteur {
  Partie: {
    new (menages: Uint8Array, params: Uint8Array, territoires: Uint8Array, graine: string): PartieWasm;
    charger(sauvegarde: Uint8Array, menages: Uint8Array, params: Uint8Array, territoires: Uint8Array): PartieWasm;
    rejouer(sauvegarde: Uint8Array, menages: Uint8Array, params: Uint8Array, territoires: Uint8Array): PartieWasm;
  };
  bancLibm(): string;
  graineTexte(valeur: number): string;
  normaliserGraine(texte: string): string;
  versionMoteur(): string;
}

/** Chargeur des octets du paquet depuis une URL de base (`donnees.ts` dans le Worker). */
export type ChargeurDonnees = (base: string) => Promise<DonneesBrutes>;

/** Réponse et tampons à transférer avec elle. */
export interface SortieExecuteur {
  readonly reponse: Reponse;
  readonly transfert: Transferable[];
}

type Gestionnaires = {
  readonly [K in TypeRequete]: (requete: RequeteDe<K>) => Promise<Resultat<K>> | Resultat<K>;
};

/** JSON produit par le moteur ; son type (contrat D12) est donné à l'endroit de l'appel. */
function analyser(json: string): unknown {
  return JSON.parse(json);
}

/** Une panique Rust apparaît en JavaScript comme une `WebAssembly.RuntimeError` : l'instance n'est plus sûre. */
function estPanique(e: unknown): boolean {
  return typeof WebAssembly !== "undefined" && e instanceof WebAssembly.RuntimeError;
}

export class ExecuteurMoteur {
  private partie: PartieWasm | null = null;
  /** Paquet en mémoire et son millésime (lu et vérifié au chargement). */
  private donnees: { readonly octets: DonneesBrutes; readonly millesime: number } | null = null;
  /** Millésime du paquet avec lequel la partie courante a été créée, chargée ou rejouée. */
  private millesimePartie = 0;
  private baseDonnees: string | null = null;
  private horsService: string | null = null;
  private file: Promise<unknown> = Promise.resolve();

  constructor(
    private readonly module: ModuleMoteur,
    private readonly chargeur: ChargeurDonnees,
  ) {}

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
    if (!estRequete(message)) {
      const id = typeof message === "object" && message !== null ? (message as { id?: unknown }).id : undefined;
      const erreur = new ErreurMoteur("REQUETE_INVALIDE", "message hors contrat");
      return this.echec(typeof id === "number" && Number.isInteger(id) ? id : -1, erreur);
    }
    if (this.horsService !== null && message.type !== "fermer") {
      return this.echec(message.id, new ErreurMoteur("MOTEUR_INDISPONIBLE", this.horsService));
    }
    try {
      const gestionnaire = this.gestionnaires[message.type] as (r: Requete) => unknown;
      const resultat = await gestionnaire(message);
      // On ne transfère que des tampons possédés en entier (jamais une vue sur la mémoire du WASM).
      const possede =
        resultat instanceof Uint8Array && resultat.byteOffset === 0 && resultat.byteLength === resultat.buffer.byteLength;
      const transfert: Transferable[] = possede ? [resultat.buffer as ArrayBuffer] : [];
      return { reponse: { id: message.id, ok: true, resultat }, transfert };
    } catch (e) {
      if (estPanique(e)) {
        this.horsService = `le moteur a paniqué et doit être rechargé (${e instanceof Error ? e.message : String(e)})`;
        this.partie = null;
        return this.echec(message.id, new ErreurMoteur("MOTEUR_INDISPONIBLE", this.horsService));
      }
      return this.echec(message.id, convertirErreur(e));
    }
  }

  private echec(id: number, erreur: ErreurMoteur): SortieExecuteur {
    return { reponse: { id, ok: false, erreur: erreur.versSerialisee() }, transfert: [] };
  }

  private exigerPartie(): PartieWasm {
    if (this.partie === null) {
      throw new ErreurMoteur("AUCUNE_PARTIE", "aucune partie créée ou chargée");
    }
    return this.partie;
  }

  private async exigerDonnees(): Promise<{ readonly octets: DonneesBrutes; readonly millesime: number }> {
    if (this.donnees !== null) return this.donnees;
    if (this.baseDonnees === null) {
      throw new ErreurMoteur("DONNEES_ABSENTES", "aucune donnée fournie et aucune URL de base configurée");
    }
    const octets = await this.chargeur(this.baseDonnees);
    this.donnees = { octets, millesime: lireMillesime(octets.menages) };
    return this.donnees;
  }

  /** Remplace la partie courante ; l'ancienne n'est libérée qu'une fois la nouvelle construite. */
  private remplacer(nouvelle: PartieWasm, millesime: number): InfoPartie {
    const ancienne = this.partie;
    this.partie = nouvelle;
    this.millesimePartie = millesime;
    ancienne?.free();
    return this.info(nouvelle);
  }

  private info(p: PartieWasm): InfoPartie {
    return {
      graine: p.graine(),
      mois: p.mois(),
      empreinte: p.empreinte(),
      empreinteDonnees: p.empreinteDonnees(),
      millesimeDonnees: this.millesimePartie,
    };
  }

  private readonly gestionnaires: Gestionnaires = {
    initialiser: (r) => {
      this.baseDonnees = r.baseDonnees;
      return { versionMoteur: this.module.versionMoteur() };
    },
    fournirDonnees: (r) => {
      this.donnees = { octets: r.donnees, millesime: lireMillesime(r.donnees.menages) };
      return null;
    },
    chargerDonnees: async () => {
      await this.exigerDonnees();
      return null;
    },
    creerPartie: async (r) => {
      const { octets: d, millesime } = await this.exigerDonnees();
      return this.remplacer(new this.module.Partie(d.menages, d.params, d.territoires, r.graine), millesime);
    },
    appliquer: (r) => {
      this.exigerPartie().appliquer(JSON.stringify(r.commande));
      return null;
    },
    avancerMois: () => this.exigerPartie().avancerMois(),
    infoPartie: () => this.info(this.exigerPartie()),
    empreinte: () => this.exigerPartie().empreinte(),
    empreintes: () => analyser(this.exigerPartie().empreintes()) as string[],
    journal: () => analyser(this.exigerPartie().journal()) as EntreeJournal[],
    sauver: () => this.exigerPartie().sauver(),
    charger: async (r) => {
      const { octets: d, millesime } = await this.exigerDonnees();
      return this.remplacer(this.module.Partie.charger(r.sauvegarde, d.menages, d.params, d.territoires), millesime);
    },
    rejouer: async (r) => {
      const { octets: d, millesime } = await this.exigerDonnees();
      return this.remplacer(this.module.Partie.rejouer(r.sauvegarde, d.menages, d.params, d.territoires), millesime);
    },
    agregatsTerritoires: () => analyser(this.exigerPartie().agregatsTerritoires()) as AgregatTerritoire[],
    agregatNational: () => analyser(this.exigerPartie().agregatNational()) as AgregatNational,
    sortiesFoyers: () => analyser(this.exigerPartie().sortiesFoyers()) as SortiesFoyers,
    bancLibm: () => analyser(this.module.bancLibm()) as BancLibm,
    versionMoteur: () => this.module.versionMoteur(),
    normaliserGraine: (r) => this.module.normaliserGraine(r.texte),
    graineTexte: (r) => this.module.graineTexte(r.valeur),
    fermer: () => {
      this.partie?.free();
      this.partie = null;
      return null;
    },
  };
}
