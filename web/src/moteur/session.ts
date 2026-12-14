// Client de haut niveau pour les écrans : une partie ouverte, son brouillon, ses prévisions et le passage du mois.
//
// Orchestration seulement (ADR 0003-A4a, point 9) : la session décide **quand** demander, jamais **quoi** calculer.
// Les prévisions à préparer viennent du moteur (`previsionsAPreparer`), l'agrégation des membres est faite par le
// moteur (`integrerPrevision`), les prix, bornes et refus aussi. Aucun résultat économique n'est calculé ici.
//
// - Le Worker moteur sert l'immédiat (`brouillon`) ; il ne calcule une prévision que sans groupe (repli séquentiel).
// - Le groupe de prévision calcule les membres ; une variante attend la base de son horizon (préparée en fond après
//   chaque mois, priorisée si un écran en a besoin).
// - Toute nouvelle variante demandée annule la précédente (brouillon modifié) ; passer le mois annule tout. Une
//   prévision annulée rejette avec `PREVISION_ANNULEE`, que l'écran ignore.

import type { ClientMoteur, OptionsClient } from "./client";
import { creerClientMoteur } from "./client";
import { ErreurMoteur } from "./erreurs";
import type { GroupePrevision, ProgressionMembre, TachePrevision } from "./groupe-prevision";
import { creerGroupePrevision, nombreWorkersPrevision } from "./groupe-prevision";
import type { Bornes, DonneesBrutes, Horizon, Immediat, InfoPartie, Lot, Prevision, Prix, VueJoueur } from "./types";
import { LOT_BASE } from "./types";

export type { ProgressionMembre } from "./groupe-prevision";

/** Réponse immédiate à un brouillon : effet mécanique, prix partiel ou refus, et bornes des paramètres. */
export interface Brouillon {
  readonly immediat: Immediat;
  /** Bornes de chaque paramètre demandé, avec ce brouillon. */
  readonly bornes: ReadonlyMap<string, Bornes>;
  /** Paramètres dont les bornes n'ont pas pu être lues (identifiant inconnu, par exemple), avec l'erreur. */
  readonly erreursBornes: ReadonlyMap<string, ErreurMoteur>;
}

export interface OptionsPrevoir {
  readonly surMembre?: (progression: ProgressionMembre) => void;
}

/** Résultat du passage d'un mois. */
export interface MoisPasse {
  readonly empreinte: string;
  readonly vue: VueJoueur;
}

/** Ouverture d'une partie : nouvelle (graine) ou restaurée (sauvegarde). */
export type Ouverture = { readonly graine: string } | { readonly sauvegarde: Uint8Array };

/** Ordre des calculs d'arrière-plan (ADR 0010, point 1.5) : il ne change aucun résultat. */
export interface OptionsSession {
  /**
   * Horizons préparés d'avance, en fond, après chaque mois (par défaut : tous ceux que le moteur propose). Un horizon
   * exclu est calculé à la demande, à l'identique (profil `mobile` : `Ans10` à la demande seulement).
   */
  readonly horizonsDeFond?: readonly Horizon[];
}

function cle(lot: Lot, horizon: Horizon): string {
  return JSON.stringify([horizon, lot.nature, lot.changements.map((c) => [c.id, c.valeur])]);
}

function estBase(lot: Lot): boolean {
  return lot.nature === "Base" && lot.changements.length === 0;
}

/** Prévision suivie pour la génération courante : sa promesse, sa tâche dans le groupe une fois lancée. */
class Preparation {
  promesse: Promise<Prevision> = Promise.reject(new ErreurMoteur("ERREUR_INTERNE", "préparation non lancée"));
  tache: TachePrevision | null = null;
  annulee = false;

  constructor() {
    this.promesse.catch(() => undefined);
  }

  /** Abandon : la tâche lancée retire ses membres en attente ; une tâche pas encore lancée ne le sera pas. */
  annuler(motif: string): void {
    this.annulee = true;
    this.tache?.annuler(motif);
  }

  exigerActive(): void {
    if (this.annulee) throw new ErreurMoteur("PREVISION_ANNULEE", "brouillon modifié");
  }
}

export class SessionPartie {
  private generation = 0;
  private preparations = new Map<string, Preparation>();
  /** Variante interactive en cours (la dernière demandée). */
  private variante: string | null = null;
  private vueCourante: VueJoueur;
  private infoCourante: InfoPartie;
  /** Préparation en fond des prévisions du mois (résolue quand tout est en cache, ou annulé). */
  preparation: Promise<void> = Promise.resolve();
  /** Horizons préparés en fond ; `null` : tous. */
  private readonly horizonsDeFond: ReadonlySet<Horizon> | null;

  private constructor(
    readonly moteur: ClientMoteur,
    readonly groupe: GroupePrevision | null,
    info: InfoPartie,
    vue: VueJoueur,
    options: OptionsSession,
  ) {
    this.infoCourante = info;
    this.vueCourante = vue;
    this.horizonsDeFond = options.horizonsDeFond === undefined ? null : new Set(options.horizonsDeFond);
  }

  /**
   * Ouvre une partie sur des clients déjà créés (tests, robots, hôtes sans Worker). `groupe` à `null` : prévisions
   * séquentielles dans le Worker moteur.
   */
  static async ouvrir(
    moteur: ClientMoteur,
    groupe: GroupePrevision | null,
    ouverture: Ouverture,
    donnees?: DonneesBrutes,
    options: OptionsSession = {},
  ): Promise<SessionPartie> {
    if (donnees !== undefined) await moteur.fournirDonnees(donnees);
    const info =
      "graine" in ouverture ? await moteur.creerPartie(ouverture.graine) : await moteur.charger(ouverture.sauvegarde);
    const session = new SessionPartie(moteur, groupe, info, await moteur.vueJoueur(), options);
    await session.nouveauContexte();
    return session;
  }

  /** Vue publique à jour (après ouverture, mois passé, dépôt ou clôture). */
  get vue(): VueJoueur {
    return this.vueCourante;
  }

  get info(): InfoPartie {
    return this.infoCourante;
  }

  /**
   * Réponse immédiate à un brouillon et bornes de ses paramètres (ou de `ids`). Une seule passe sur le Worker moteur
   * (budget de 0,1 s du design §6.4.3).
   */
  async brouillon(lot: Lot, ids?: readonly string[]): Promise<Brouillon> {
    const parametres = ids ?? lot.changements.map((c) => c.id);
    const [immediat, ...lectures] = await Promise.all([
      this.moteur.immediat(lot),
      ...parametres.map((id) =>
        this.moteur.bornes(id, lot).then(
          (b) => ({ id, b, e: null }),
          (e: unknown) => ({ id, b: null, e: e instanceof ErreurMoteur ? e : new ErreurMoteur("ERREUR_INTERNE", String(e)) }),
        ),
      ),
    ]);
    const bornes = new Map<string, Bornes>();
    const erreursBornes = new Map<string, ErreurMoteur>();
    for (const l of lectures) {
      if (l.b !== null) bornes.set(l.id, l.b);
      else erreursBornes.set(l.id, l.e);
    }
    return { immediat, bornes, erreursBornes };
  }

  /** Prix complet du dépôt d'un lot, sans le déposer. */
  prix(lot: Lot): Promise<Prix> {
    return this.moteur.prix({ type: "Deposer", lot });
  }

  /**
   * Prévision d'un lot à un horizon. Rendue tout de suite si elle est en cache ; sinon calculée par le groupe, membre
   * par membre (`surMembre`), après la base de son horizon. Une nouvelle variante annule la précédente.
   */
  async prevoir(lot: Lot, horizon: Horizon, options: OptionsPrevoir = {}): Promise<Prevision> {
    const generation = this.generation;
    const enCache = await this.moteur.previsionEnCache(lot, horizon);
    if (enCache !== null) return enCache;
    this.exigerGeneration(generation);
    if (this.groupe?.disponible !== true) return this.prevoirSequentiel(lot, horizon, generation);
    const c = cle(lot, horizon);
    if (!estBase(lot)) {
      // Brouillon modifié : la variante précédente est abandonnée (ses membres en attente sont retirés).
      if (this.variante !== null && this.variante !== c) this.preparations.get(this.variante)?.annuler("brouillon modifié");
      this.variante = c;
    }
    return this.assurer(lot, horizon, "interactive", options.surMembre);
  }

  /** Dépose un texte (commande `Deposer`) ; renvoie le prix rangé au journal, débité au pas. */
  async deposer(lot: Lot): Promise<Prix> {
    const prix = await this.moteur.appliquer({ type: "Deposer", lot });
    this.vueCourante = await this.moteur.vueJoueur();
    return prix;
  }

  /** Lance une étude (commande `LancerEtude`) ; renvoie son prix. */
  async lancerEtude(question: string): Promise<Prix> {
    const prix = await this.moteur.appliquer({ type: "LancerEtude", question });
    this.vueCourante = await this.moteur.vueJoueur();
    return prix;
  }

  /**
   * Passe le mois : annule les prévisions en cours, avance le moteur, diffuse le nouveau contexte au groupe et lance
   * la préparation des prévisions du nouveau mois (en fond, dans l'ordre du moteur).
   */
  async passerMois(): Promise<MoisPasse> {
    this.invalider("mois avancé");
    let empreinte: string;
    try {
      empreinte = await this.moteur.avancerMois();
    } catch (e) {
      // État inchangé (partie terminée, par exemple) : le contexte du groupe reste valable.
      this.preparation = this.preparer(this.generation);
      throw e;
    }
    this.vueCourante = await this.moteur.vueJoueur();
    this.infoCourante = await this.moteur.infoPartie();
    await this.nouveauContexte();
    return { empreinte, vue: this.vueCourante };
  }

  /** Clôt la partie (`Terminer`) ; renvoie le prix. La révélation devient lisible. */
  async terminer(): Promise<Prix> {
    const prix = await this.moteur.terminer();
    this.invalider("partie terminée");
    this.vueCourante = await this.moteur.vueJoueur();
    return prix;
  }

  revelation(): ReturnType<ClientMoteur["revelation"]> {
    return this.moteur.revelation();
  }

  ecartReelStatuQuo(): ReturnType<ClientMoteur["ecartReelStatuQuo"]> {
    return this.moteur.ecartReelStatuQuo();
  }

  sauver(): Promise<Uint8Array> {
    return this.moteur.sauver();
  }

  /** Ferme le groupe puis le Worker moteur. */
  async fermer(): Promise<void> {
    this.invalider("session fermée");
    await this.groupe?.fermer();
    await this.moteur.fermer();
  }

  // ------------------------------------------------------------------------------------------------ interne

  private exigerGeneration(generation: number): void {
    if (generation !== this.generation) throw new ErreurMoteur("PREVISION_ANNULEE", "l'état a changé");
  }

  private invalider(motif: string): void {
    this.generation += 1;
    this.variante = null;
    this.preparations = new Map();
    this.groupe?.annulerTout(motif);
  }

  /** Diffuse le contexte de l'état courant au groupe et lance la préparation. */
  private async nouveauContexte(): Promise<void> {
    if (this.groupe?.disponible !== true) return;
    const generation = this.generation;
    const contexte = await this.moteur.contextePrevision();
    this.exigerGeneration(generation);
    await this.groupe.diffuserContexte(contexte);
    this.preparation = this.preparer(generation);
  }

  /** Prépare en fond, dans l'ordre du moteur, les prévisions du mois (base `Ans3` en premier). */
  private async preparer(generation: number): Promise<void> {
    if (this.groupe?.disponible !== true) return;
    let plan;
    try {
      plan = await this.moteur.previsionsAPreparer();
    } catch {
      return;
    }
    for (const { lot, horizon } of plan) {
      if (generation !== this.generation) return;
      // Horizon exclu du fond (profil mobile) : calculé seulement quand un écran le demande.
      if (this.horizonsDeFond !== null && !this.horizonsDeFond.has(horizon)) continue;
      try {
        await this.assurer(lot, horizon, "fond");
      } catch (e) {
        // Une prévision annulée (variante abandonnée) laisse continuer la préparation ; un mois avancé l'arrête
        // (test de génération ci-dessus). Les autres erreurs arrêtent la préparation : l'écran les recevra par la
        // prévision qu'il demande.
        if (!(e instanceof ErreurMoteur && e.code === "PREVISION_ANNULEE")) return;
      }
    }
  }

  /**
   * Prévision `(lot, horizon)` de la génération courante : en cache, en cours (priorisée si besoin), ou lancée
   * (après la base de son horizon pour une variante).
   */
  private assurer(
    lot: Lot,
    horizon: Horizon,
    priorite: "interactive" | "fond",
    surMembre?: (p: ProgressionMembre) => void,
  ): Promise<Prevision> {
    const c = cle(lot, horizon);
    const existante = this.preparations.get(c);
    if (existante !== undefined) {
      if (priorite === "interactive") existante.tache?.prioriser();
      return existante.promesse;
    }
    const generation = this.generation;
    const suivie = new Preparation();
    suivie.promesse = (async (): Promise<Prevision> => {
      const enCache = await this.moteur.previsionEnCache(lot, horizon);
      if (enCache !== null) return enCache;
      this.exigerGeneration(generation);
      suivie.exigerActive();
      if (!estBase(lot)) await this.assurer(LOT_BASE, horizon, priorite);
      this.exigerGeneration(generation);
      suivie.exigerActive();
      const groupe = this.groupe;
      if (groupe?.disponible !== true) return this.prevoirSequentiel(lot, horizon, generation);
      suivie.tache = groupe.calculer(lot, horizon, { priorite, surMembre });
      const membres = await suivie.tache.resultat;
      this.exigerGeneration(generation);
      const prevision = await this.moteur.integrerPrevision(lot, horizon, membres);
      this.exigerGeneration(generation);
      return prevision;
    })();
    this.preparations.set(c, suivie);
    // Une prévision qui échoue ou est annulée sort du suivi : une nouvelle demande la relancera.
    suivie.promesse.catch(() => {
      if (this.preparations.get(c) === suivie) this.preparations.delete(c);
    });
    return suivie.promesse;
  }

  private async prevoirSequentiel(lot: Lot, horizon: Horizon, generation: number): Promise<Prevision> {
    const prevision = await this.moteur.prevoir(lot, horizon);
    this.exigerGeneration(generation);
    return prevision;
  }
}

export interface OptionsOuverture extends OptionsClient, OptionsSession {
  /**
   * Nombre de Workers de prévision : 2 par défaut ; `"auto"` applique la règle de l'ADR 0003-A4a (point 18,
   * `min(4, max(2, ⌊processeurs / 2⌋))`) ; 0 : aucun groupe, prévisions séquentielles dans le Worker moteur.
   */
  readonly workersPrevision?: number | "auto";
  /** Octets du paquet, à la place des fichiers servis. */
  readonly donnees?: DonneesBrutes;
}

/** Démarre le Worker moteur et le groupe de prévision, puis ouvre une partie. */
export async function ouvrirPartie(ouverture: Ouverture, options: OptionsOuverture = {}): Promise<SessionPartie> {
  const moteur = creerClientMoteur(options);
  const demande = options.workersPrevision ?? 2;
  const k = demande === "auto" ? nombreWorkersPrevision(globalThis.navigator.hardwareConcurrency) : demande;
  let groupe: GroupePrevision | null = null;
  if (k > 0 && typeof Worker !== "undefined") {
    try {
      groupe = creerGroupePrevision(k);
    } catch {
      groupe = null;
    }
  }
  try {
    return await SessionPartie.ouvrir(moteur, groupe, ouverture, options.donnees, options);
  } catch (e) {
    await groupe?.fermer();
    await moteur.fermer().catch(() => undefined);
    throw e;
  }
}
