// État de l'atelier de loi (docs/ux/j1-parcours.md §4.6 ; parcours B, `docs/experience/cinq-premieres-minutes.md`) :
// brouillons des textes, réponse immédiate du moteur, prévision des conseillers, bandeau de coût, dépôt.
//
// Orchestration seulement : les effets, bornes, refus, prix et prévisions viennent du moteur (`SessionPartie`).
// L'atelier décide **quand** demander et ce qu'un écran peut afficher ; il ne calcule aucun résultat.
//
// - Chaque modification crée une version du brouillon ; une réponse d'une version dépassée est ignorée.
// - La prévision part seule une seconde après la dernière modification, ou sur « Prévoir maintenant ».
// - Un brouillon préparé n'engage rien ; il est gardé d'un mois à l'autre. Au mois suivant, sa prévision devient la
//   « prévision d'une version précédente » (objet du moteur gardé tel quel, en gris, avec sa date) et elle est refaite.
// - « Déposer » n'est montré que dans le mois de dépôt du texte (paramètres du calendrier, repli D2/D5 de
//   docs/ux/j1-parcours.md §8.1) ; le texte budgétaire demande en plus une hypothèse de croissance, sans présélection.
// - « Déposer » n'est actif qu'avec le prix complet de la version affichée et, si l'ensemble des conseillers existe,
//   sa prévision complète.
// - Le moteur peut refuser le prix d'un texte (par exemple le texte budgétaire hors de son mois de dépôt,
//   `HORS_CALENDRIER`) : c'est un refus du prix, pas un échec de la prévision, qui reste affichée. Hors du mois de
//   dépôt, l'écran dit que le prix sera chiffré au mois d'ouverture (F7 : aucun écran figé).

import { batch, computed, signal, type Signal } from "@preact/signals";
import type { CleInterface } from "../i18n/t";
import type { Bornes, Changement, Lot, Prevision, Prix, Refus, VueJoueur } from "../moteur/client";
import { ErreurMoteur } from "../moteur/client";
import type { Brouillon } from "../moteur/session";
import type { ProgressionMembre } from "../moteur/session";
import { MOIS_DEPOT } from "./calendrier";
import type { IdTexte } from "./leviers";
import { natureTexte } from "./leviers";

/** Ce que l'atelier demande à la session (sous-ensemble de `SessionPartie`). */
export interface SessionAtelier {
  readonly vue: VueJoueur;
  brouillon(lot: Lot, ids?: readonly string[]): Promise<Brouillon>;
  prevoir(lot: Lot, horizon: "Ans3", options: { surMembre?: (p: ProgressionMembre) => void }): Promise<Prevision>;
  prix(lot: Lot): Promise<Prix>;
  deposer(lot: Lot): Promise<Prix>;
}

/** Minuterie injectable (tests) : `programmer` rend une fonction d'annulation. */
export interface Minuterie {
  programmer(rappel: () => void, ms: number): () => void;
}

export const MINUTERIE_NAVIGATEUR: Minuterie = {
  programmer(rappel, ms) {
    const id = setTimeout(rappel, ms);
    return () => {
      clearTimeout(id);
    };
  },
};

/** Délai de la prévision automatique après la dernière modification (design.md §6.4.2). */
export const DELAI_PREVISION_MS = 1000;

export type EtatPrevision =
  | { readonly etat: "aucune" }
  | { readonly etat: "attente" }
  | { readonly etat: "en_cours"; readonly recus: number; readonly total: number }
  | { readonly etat: "faite"; readonly prevision: Prevision }
  | { readonly etat: "sans_ensemble" }
  | { readonly etat: "erreur"; readonly code: string };

interface Versionne<T> {
  readonly version: number;
  readonly valeur: T;
}

/** Brouillon d'un texte : changements voulus par le joueur (paramètre → valeur dans l'unité du registre). */
export interface BrouillonTexte {
  readonly changements: ReadonlyMap<string, number>;
  /** Rangé par « Préparer pour plus tard ». */
  readonly prepare: boolean;
}

const VIDE: BrouillonTexte = { changements: new Map(), prepare: false };

export interface EtatDepot {
  readonly actif: boolean;
  readonly raison: CleInterface | null;
  /** Fenêtre de dépôt fermée ce mois-ci : mois civil où elle s'ouvre (« Déposer » n'est pas montré). */
  readonly moisOuverture?: number;
  /** Prévision en cours : progression citée dans la raison (« 12 sur 30 »). */
  readonly progression?: { readonly recus: number; readonly total: number };
}

/** Hypothèse de croissance du texte budgétaire (design §17.6) ; choisie sans présélection. */
export type Hypothese = "basse" | "centrale" | "haute";
export const HYPOTHESES: readonly Hypothese[] = ["basse", "centrale", "haute"];

/** Prévision complète rendue un mois précédent, gardée telle quelle et affichée en gris. */
export interface PrevisionPrecedente {
  readonly prevision: Prevision;
  readonly date: VueJoueur["date"];
}

export class Atelier {
  /** Texte affiché ; `null` : « Ne rien préparer ». */
  readonly texte = signal<IdTexte | null>(null);
  readonly brouillons = signal<ReadonlyMap<IdTexte, BrouillonTexte>>(new Map());
  readonly version = signal(0);
  readonly reponse = signal<Versionne<Brouillon> | null>(null);
  readonly erreurReponse = signal<ErreurMoteur | null>(null);
  readonly prixComplet = signal<Versionne<Prix> | null>(null);
  readonly prevision = signal<EtatPrevision>({ etat: "aucune" });
  /** Dernière prévision complète d'une version ou d'un mois précédent, gardée en gris. */
  readonly previsionPerimee = signal<Prevision | null>(null);
  /** Refus du prix complet de la version affichée (le moteur ne chiffre pas ce dépôt ce mois-ci). */
  readonly refusPrix = signal<Versionne<Refus> | null>(null);
  /** Refus du dépôt (ressource manquante, calendrier…). */
  readonly refusDepot = signal<Refus | null>(null);
  /** Prix du dernier dépôt accepté. */
  readonly depose = signal<Prix | null>(null);
  /** Vrai pendant l'avance du mois : les commandes vers le moteur sont suspendues. */
  readonly suspendu = signal(false);
  /** Prévision du mois précédent (brouillon gardé d'un mois à l'autre), en gris. */
  readonly previsionPrecedente = signal<PrevisionPrecedente | null>(null);
  /** Mois civil de la vue (fenêtres de dépôt). */
  readonly moisCivil: Signal<number>;
  /** Hypothèse de croissance choisie (texte budgétaire) ; aucune par défaut. */
  readonly hypothese = signal<Hypothese | null>(null);

  /** Dernières bornes lues, gardées affichées pendant le calcul d'une nouvelle version. */
  dernieresBornes: ReadonlyMap<string, Bornes> = new Map();

  private annulerMinuterie: (() => void) | null = null;

  constructor(
    private session: SessionAtelier,
    /** Paramètres dont l'atelier affiche les bornes. */
    private readonly parametres: () => readonly string[],
    private readonly minuterie: Minuterie = MINUTERIE_NAVIGATEUR,
  ) {
    this.moisCivil = signal(session.vue.date.mois);
    this.dateVue = { ...session.vue.date };
  }

  /** Date de la vue sur laquelle la prévision affichée a été demandée (la session garde une vue qui change). */
  private dateVue: VueJoueur["date"];

  /** Fenêtre de dépôt du texte affiché ouverte ce mois-ci (paramètres du calendrier). */
  readonly fenetreOuverte = computed(() => {
    const id = this.texte.value;
    return id !== null && MOIS_DEPOT[id] === this.moisCivil.value;
  });

  /**
   * Prix complet refusé par le calendrier du moteur alors que la fenêtre de dépôt du texte affiché est fermée : le
   * prix sera chiffré au mois d'ouverture (mois civil). `null` sinon.
   */
  readonly prixEnAttente = computed<{ readonly mois: number } | null>(() => {
    const r = this.refusPrix.value;
    const texte = this.texte.value;
    if (r?.version !== this.version.value || texte === null || this.fenetreOuverte.value) return null;
    return r.valeur.motif === "HORS_CALENDRIER" ? { mois: MOIS_DEPOT[texte] } : null;
  });

  /** Brouillon du texte affiché. */
  readonly courant = computed<BrouillonTexte>(() => {
    const id = this.texte.value;
    return id === null ? VIDE : (this.brouillons.value.get(id) ?? VIDE);
  });

  /** Lot du texte affiché, sous la forme envoyée au moteur. */
  lot(): Lot | null {
    const id = this.texte.value;
    if (id === null) return null;
    const changements: Changement[] = [...this.courant.value.changements].map(([pid, valeur]) => ({ id: pid, valeur }));
    return { nature: natureTexte(id), changements };
  }

  /** Valeur en vigueur d'un paramètre (législation de la vue). */
  enVigueur(id: string): number | null {
    return this.session.vue.legislation.find((x) => x.id === id)?.valeur ?? null;
  }

  /** Valeur affichée : celle du brouillon, sinon celle en vigueur. */
  valeur(id: string): number | null {
    return this.courant.value.changements.get(id) ?? this.enVigueur(id);
  }

  /** Choisit le texte affiché (`null` : ne rien préparer). */
  choisirTexte(id: IdTexte | null): void {
    if (id === this.texte.value) return;
    batch(() => {
      this.texte.value = id;
      this.refusDepot.value = null;
      this.depose.value = null;
      this.previsionPrecedente.value = null;
      this.previsionPerimee.value = null;
      this.prevision.value = { etat: "aucune" };
    });
    this.relancer();
  }

  /** Modifie un paramètre ; revenir à la valeur en vigueur retire le changement. */
  modifier(id: string, valeur: number): void {
    const texte = this.texte.value;
    if (texte === null || !Number.isFinite(valeur)) return;
    const changements = new Map(this.courant.value.changements);
    if (valeur === this.enVigueur(id)) changements.delete(id);
    else changements.set(id, valeur);
    const brouillons = new Map(this.brouillons.value);
    brouillons.set(texte, { changements, prepare: this.courant.value.prepare });
    batch(() => {
      this.brouillons.value = brouillons;
      this.refusDepot.value = null;
      this.depose.value = null;
    });
    this.relancer();
  }

  /** Retire un changement (retour à la règle en vigueur). */
  retirer(id: string): void {
    const v = this.enVigueur(id);
    if (v !== null) this.modifier(id, v);
  }

  /** « Préparer pour plus tard » : range le brouillon (rien n'est envoyé ni payé). */
  preparer(): void {
    const texte = this.texte.value;
    if (texte === null) return;
    const brouillons = new Map(this.brouillons.value);
    brouillons.set(texte, { changements: this.courant.value.changements, prepare: true });
    this.brouillons.value = brouillons;
  }

  /** Brouillons rangés, non vides, dans l'ordre des textes. */
  readonly prepares = computed(() =>
    [...this.brouillons.value].filter(([, b]) => b.prepare && b.changements.size > 0).map(([id, b]) => ({ id, b })),
  );

  /** « Prévoir maintenant ». */
  prevoirMaintenant(): void {
    this.annulerMinuterie?.();
    this.annulerMinuterie = null;
    void this.lancerPrevision(this.version.value);
  }

  /** Ce que le bouton « Déposer » permet, et sinon pourquoi (raison écrite sous le bouton). */
  readonly depot = computed<EtatDepot>(() => {
    const v = this.version.value;
    if (this.suspendu.value) return { actif: false, raison: "atelier.raison.avance" };
    const texte = this.texte.value;
    if (texte === null || this.courant.value.changements.size === 0) return { actif: false, raison: "atelier.raison.vide" };
    if (!this.fenetreOuverte.value) return { actif: false, raison: "atelier.raison.fenetre", moisOuverture: MOIS_DEPOT[texte] };
    const r = this.reponse.value;
    if (r?.version === v && r.valeur.immediat.refus !== null) return { actif: false, raison: "atelier.raison.refus" };
    const p = this.prevision.value;
    if (p.etat === "en_cours") {
      return { actif: false, raison: "atelier.raison.en_cours", progression: { recus: p.recus, total: p.total } };
    }
    if (p.etat === "attente" || p.etat === "aucune") return { actif: false, raison: "atelier.raison.attente_prevision" };
    if (this.refusPrix.value?.version === v) return { actif: false, raison: "atelier.raison.prix_refuse" };
    if (this.prixComplet.value?.version !== v) return { actif: false, raison: "atelier.raison.attente_prix" };
    if (texte === "budget" && this.hypothese.value === null) return { actif: false, raison: "atelier.raison.hypothese" };
    return { actif: true, raison: null };
  });

  /** Dépose le texte affiché (commande `Deposer`) ; le brouillon est vidé si le moteur l'accepte. */
  async deposer(): Promise<void> {
    const lot = this.lot();
    const texte = this.texte.value;
    if (lot === null || texte === null || !this.depot.value.actif) return;
    try {
      const prix = await this.session.deposer(lot);
      const brouillons = new Map(this.brouillons.value);
      brouillons.delete(texte);
      batch(() => {
        this.brouillons.value = brouillons;
        this.depose.value = prix;
        this.refusDepot.value = null;
        this.version.value += 1;
        this.reponse.value = null;
        this.prixComplet.value = null;
        this.refusPrix.value = null;
        this.prevision.value = { etat: "aucune" };
        this.previsionPerimee.value = null;
        this.previsionPrecedente.value = null;
        if (texte === "budget") this.hypothese.value = null;
      });
    } catch (e) {
      if (e instanceof ErreurMoteur && e.refus !== null) this.refusDepot.value = e.refus;
      else throw e;
    }
  }

  /**
   * Nouveau mois (ou partie restaurée) : la session a changé d'état. La prévision faite passe en « mois précédent »,
   * gardée en gris, et le brouillon affiché est recalculé.
   */
  nouveauMois(session: SessionAtelier): void {
    const p = this.prevision.value;
    const faite = p.etat === "faite" ? p.prevision : this.previsionPerimee.value;
    batch(() => {
      if (faite !== null) this.previsionPrecedente.value = { prevision: faite, date: this.dateVue };
      this.previsionPerimee.value = null;
      this.prevision.value = { etat: "aucune" };
      this.moisCivil.value = session.vue.date.mois;
    });
    this.session = session;
    this.dateVue = { ...session.vue.date };
    this.relancer();
  }

  fermer(): void {
    this.annulerMinuterie?.();
    this.annulerMinuterie = null;
    this.version.value += 1;
  }

  // ------------------------------------------------------------------------------------------------ interne

  /** Nouvelle version : réponse immédiate, puis prévision programmée. */
  private relancer(): void {
    this.annulerMinuterie?.();
    this.annulerMinuterie = null;
    const p = this.prevision.value;
    const version = this.version.value + 1;
    batch(() => {
      if (p.etat === "faite") this.previsionPerimee.value = p.prevision;
      this.version.value = version;
      this.prixComplet.value = null;
      this.refusPrix.value = null;
      this.erreurReponse.value = null;
      this.prevision.value = { etat: "aucune" };
    });
    const lot = this.lot();
    if (lot === null) {
      this.reponse.value = null;
      return;
    }
    void this.demanderImmediat(lot, version);
  }

  private async demanderImmediat(lot: Lot, version: number): Promise<void> {
    let reponse: Brouillon;
    try {
      reponse = await this.session.brouillon(lot, this.parametres());
    } catch (e) {
      if (version === this.version.value) this.erreurReponse.value = e instanceof ErreurMoteur ? e : new ErreurMoteur("ERREUR_INTERNE", String(e));
      return;
    }
    if (version !== this.version.value) return;
    this.dernieresBornes = new Map([...this.dernieresBornes, ...reponse.bornes]);
    this.reponse.value = { version, valeur: reponse };
    if (reponse.immediat.refus !== null || lot.changements.length === 0) return;
    this.prevision.value = { etat: "attente" };
    this.annulerMinuterie = this.minuterie.programmer(() => {
      this.annulerMinuterie = null;
      void this.lancerPrevision(version);
    }, DELAI_PREVISION_MS);
  }

  /** Prix complet de la version ; un refus du moteur est rangé à part (la prévision faite reste affichée). */
  private async demanderPrix(lot: Lot, version: number): Promise<void> {
    let prix: Prix;
    try {
      prix = await this.session.prix(lot);
    } catch (e) {
      if (e instanceof ErreurMoteur && e.refus !== null) {
        if (version === this.version.value) this.refusPrix.value = { version, valeur: e.refus };
        return;
      }
      throw e;
    }
    if (version === this.version.value) this.prixComplet.value = { version, valeur: prix };
  }

  private async lancerPrevision(version: number): Promise<void> {
    const lot = this.lot();
    if (lot === null || version !== this.version.value || lot.changements.length === 0) return;
    const r = this.reponse.value;
    if (r?.version !== version || r.valeur.immediat.refus !== null) return;
    const membres = this.session.vue.conseillers.membres;
    try {
      if (membres === 0) {
        // Ensemble vide (données de cette version) : pas de prévision ; le prix complet est celui du moteur.
        this.prevision.value = { etat: "sans_ensemble" };
      } else {
        this.prevision.value = { etat: "en_cours", recus: 0, total: membres };
        const prevision = await this.session.prevoir(lot, "Ans3", {
          surMembre: (p) => {
            if (version === this.version.value) this.prevision.value = { etat: "en_cours", recus: p.recus, total: p.total };
          },
        });
        if (version !== this.version.value) return;
        batch(() => {
          this.prevision.value = { etat: "faite", prevision };
          this.previsionPerimee.value = null;
        });
      }
      await this.demanderPrix(lot, version);
    } catch (e) {
      if (e instanceof ErreurMoteur && e.code === "PREVISION_ANNULEE") return;
      if (version === this.version.value) {
        this.prevision.value = { etat: "erreur", code: e instanceof ErreurMoteur ? e.code : "ERREUR_INTERNE" };
      }
    }
  }
}
