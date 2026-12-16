// Exécuteur des requêtes du Worker moteur : tient l'unique instance de `Partie` et traduit chaque requête du contrat
// (`messages.ts`) en appel au module WASM. Aucune logique économique : conversion de types et d'erreurs seulement.
//
// Séparé de `worker.ts` pour être testé sans navigateur (module WASM réel chargé par `initSync`, ou module factice).

import { lireMillesime } from "./donnees";
import { ErreurMoteur } from "./erreurs";
import type { Gestionnaires } from "./execution";
import { analyser, ExecuteurContrat } from "./execution";
import type { ContratMoteur, Requete } from "./messages";
import { estRequete } from "./messages";
import type {
  AgregatNational,
  AgregatTerritoire,
  BancLibm,
  BancMath,
  Bornes,
  DonneesBrutes,
  EcartStatuQuo,
  EntreeJournal,
  Immediat,
  InfoPartie,
  Prevision,
  PrevisionAPreparer,
  Prix,
  Revelation,
  SortiesFoyers,
  VueJoueur,
} from "./types";

export type { SortieExecuteur } from "./execution";

/** Instance de partie exposée par le module généré (`pkg/moteur.d.ts`, ADR 0003 D12 et A4a point 17). */
export interface PartieWasm {
  free(): void;
  appliquer(commandeJson: string): string;
  prix(commandeJson: string): string;
  prixImmediat(commandeJson: string): string;
  bornes(id: string, brouillonJson: string): string;
  immediat(lotJson: string): string;
  vueJoueur(): string;
  contextePrevision(): Uint8Array;
  empreinteContexte(): string;
  previsionsAPreparer(): string;
  previsionEnCache(lotJson: string, horizon: string): string | undefined;
  integrerPrevision(lotJson: string, horizon: string, octets: Uint8Array, longueurs: Uint32Array): string;
  prevoir(lotJson: string, horizon: string): string;
  terminer(): string;
  estTerminee(): boolean;
  revelation(): string;
  ecartReelStatuQuo(): string;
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

/** Surface du module WASM utilisée par le Worker de prévision ; `worker-prevision.ts` la vérifie sur `pkg`. */
export interface ModulePrevision {
  prevoirMembre(contexte: Uint8Array, m: number, lotJson: string, horizon: string): Uint8Array;
  resumeMembre(octets: Uint8Array): string;
  versionMoteur(): string;
}

/** Surface du module WASM utilisée par le pont ; `worker.ts` vérifie à la compilation que `pkg` s'y conforme. */
export interface ModuleMoteur extends ModulePrevision {
  Partie: {
    new (menages: Uint8Array, params: Uint8Array, territoires: Uint8Array, graine: string): PartieWasm;
    charger(sauvegarde: Uint8Array, menages: Uint8Array, params: Uint8Array, territoires: Uint8Array): PartieWasm;
    rejouer(sauvegarde: Uint8Array, menages: Uint8Array, params: Uint8Array, territoires: Uint8Array): PartieWasm;
  };
  bancLibm(): string;
  bancMath(): string;
  graineTexte(valeur: number): string;
  normaliserGraine(texte: string): string;
}

/** Chargeur des octets du paquet depuis une URL de base (`donnees.ts` dans le Worker). */
export type ChargeurDonnees = (base: string) => Promise<DonneesBrutes>;

/**
 * Concatène les résultats des membres (déjà dans l'ordre de `m`) et donne leurs longueurs, forme attendue par
 * `integrerPrevision` côté WASM. Copie d'octets seulement : le moteur les relit et les contrôle.
 */
export function concatenerMembres(membres: readonly Uint8Array[]): { octets: Uint8Array; longueurs: Uint32Array } {
  const longueurs = new Uint32Array(membres.length);
  let total = 0;
  membres.forEach((m, i) => {
    longueurs[i] = m.byteLength;
    total += m.byteLength;
  });
  const octets = new Uint8Array(total);
  let debut = 0;
  for (const m of membres) {
    octets.set(m, debut);
    debut += m.byteLength;
  }
  return { octets, longueurs };
}

export class ExecuteurMoteur extends ExecuteurContrat<ContratMoteur> {
  private partie: PartieWasm | null = null;
  /** Paquet en mémoire et son millésime (lu et vérifié au chargement). */
  private donnees: { readonly octets: DonneesBrutes; readonly millesime: number } | null = null;
  /** Millésime du paquet avec lequel la partie courante a été créée, chargée ou rejouée. */
  private millesimePartie = 0;
  private baseDonnees: string | null = null;

  constructor(
    private readonly module: ModuleMoteur,
    private readonly chargeur: ChargeurDonnees,
  ) {
    super();
  }

  protected estRequete(message: unknown): message is Requete {
    return estRequete(message);
  }

  protected oublierInstance(): void {
    this.partie = null;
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

  protected readonly gestionnaires: Gestionnaires<ContratMoteur> = {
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
    appliquer: (r) => analyser<Prix>(this.exigerPartie().appliquer(JSON.stringify(r.commande))),
    prix: (r) => analyser<Prix>(this.exigerPartie().prix(JSON.stringify(r.commande))),
    prixImmediat: (r) => analyser<Prix>(this.exigerPartie().prixImmediat(JSON.stringify(r.commande))),
    bornes: (r) => analyser<Bornes>(this.exigerPartie().bornes(r.parametre, JSON.stringify(r.brouillon))),
    immediat: (r) => analyser<Immediat>(this.exigerPartie().immediat(JSON.stringify(r.lot))),
    vueJoueur: () => analyser<VueJoueur>(this.exigerPartie().vueJoueur()),
    contextePrevision: () => {
      const p = this.exigerPartie();
      const octets = p.contextePrevision();
      // M est lu dans la vue publique (simple lecture d'un champ), pour que le groupe sache combien de membres
      // distribuer sans ouvrir les octets opaques du contexte.
      const membres = analyser<VueJoueur>(p.vueJoueur()).conseillers.membres;
      return { octets, empreinte: p.empreinteContexte(), membres };
    },
    empreinteContexte: () => this.exigerPartie().empreinteContexte(),
    previsionsAPreparer: () => analyser<PrevisionAPreparer[]>(this.exigerPartie().previsionsAPreparer()),
    previsionEnCache: (r) => {
      const json = this.exigerPartie().previsionEnCache(JSON.stringify(r.lot), r.horizon);
      return json === undefined ? null : analyser<Prevision>(json);
    },
    integrerPrevision: (r) => {
      const { octets, longueurs } = concatenerMembres(r.membres);
      return analyser<Prevision>(
        this.exigerPartie().integrerPrevision(JSON.stringify(r.lot), r.horizon, octets, longueurs),
      );
    },
    prevoir: (r) => analyser<Prevision>(this.exigerPartie().prevoir(JSON.stringify(r.lot), r.horizon)),
    terminer: () => analyser<Prix>(this.exigerPartie().terminer()),
    estTerminee: () => this.exigerPartie().estTerminee(),
    revelation: () => analyser<Revelation>(this.exigerPartie().revelation()),
    ecartReelStatuQuo: () => analyser<EcartStatuQuo>(this.exigerPartie().ecartReelStatuQuo()),
    avancerMois: () => this.exigerPartie().avancerMois(),
    infoPartie: () => this.info(this.exigerPartie()),
    empreinte: () => this.exigerPartie().empreinte(),
    empreintes: () => analyser<string[]>(this.exigerPartie().empreintes()),
    journal: () => analyser<EntreeJournal[]>(this.exigerPartie().journal()),
    sauver: () => this.exigerPartie().sauver(),
    charger: async (r) => {
      const { octets: d, millesime } = await this.exigerDonnees();
      return this.remplacer(this.module.Partie.charger(r.sauvegarde, d.menages, d.params, d.territoires), millesime);
    },
    rejouer: async (r) => {
      const { octets: d, millesime } = await this.exigerDonnees();
      return this.remplacer(this.module.Partie.rejouer(r.sauvegarde, d.menages, d.params, d.territoires), millesime);
    },
    agregatsTerritoires: () => analyser<AgregatTerritoire[]>(this.exigerPartie().agregatsTerritoires()),
    agregatNational: () => analyser<AgregatNational>(this.exigerPartie().agregatNational()),
    sortiesFoyers: () => analyser<SortiesFoyers>(this.exigerPartie().sortiesFoyers()),
    bancLibm: () => analyser<BancLibm>(this.module.bancLibm()),
    bancMath: () => analyser<BancMath>(this.module.bancMath()),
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
