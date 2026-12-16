// État de l'application de jeu et pont vers la session du moteur : écran titre (« Nouvelle partie », « Reprendre »),
// lancement en deux écrans (parcours B, `docs/experience/cinq-premieres-minutes.md`), mois de jeu, avance du temps et
// pauses, sauvegarde automatique par l'hôte, clôture.
//
// Orchestration seulement : la vue, les prix, les refus et les prévisions viennent du moteur ; l'hôte écrit les
// octets de `sauver()` sans les lire. Aucun résultat économique n'est calculé ici.

import { batch, signal } from "@preact/signals";
import type { EnteteSauvegarde, Hote } from "../hote";
import { ecrireSauvegarde, plusRecente } from "../hote/rotation";
import type { EcartStatuQuo, VueJoueur } from "../moteur/client";
import { ErreurMoteur } from "../moteur/client";
import type { Ouverture, SessionPartie } from "../moteur/session";
import { Atelier, type Minuterie, MINUTERIE_NAVIGATEUR } from "./atelier";
import type { IdIndicateur } from "./indicateurs";
import { leviersAtelier } from "./leviers";
import type { MotifPause } from "./pauses";
import { pausesDuMois } from "./pauses";

export type Phase = "titre" | "lancement" | "jeu" | "close";
export type Ecran = "tableau" | "atelier" | "carte";
export type EtapeLancement = "famille" | "cap";
export type ModeAvance = "mois_suivant" | "prochain_evenement";

/** Bulles de première rencontre (parcours B) : une seule fois chacune, une seule visible à la fois. */
export type IdBulle = "tableau" | "bandeau" | "publication" | "brouillon";

/** Ordre du script (docs/ux/j1-tutoriel.md §2) : la seconde bulle d'un écran attend la fermeture de la première. */
export const ORDRE_BULLES: readonly IdBulle[] = ["tableau", "brouillon", "bandeau", "publication"];

/** Message court affiché sous la barre (sauvegarde, refus, erreur). */
export type Message =
  | { readonly nature: "sauvegarde"; readonly mois: number }
  | { readonly nature: "sauvegarde_echec" }
  | { readonly nature: "terminer_refus" }
  | { readonly nature: "erreur"; readonly code: string };

export interface DependancesJeu {
  readonly hote: Hote;
  /** Ouvre une partie (nouvelle ou restaurée) ; par défaut `ouvrirPartie` (Worker et groupe de prévision). */
  readonly ouvrir: (o: Ouverture) => Promise<SessionPartie>;
  readonly minuterie?: Minuterie;
}

/** Nombre maximal de mois passés par « Jusqu'au prochain événement » sans pause rencontrée (garde-fou). */
const AVANCE_MAX = 12;

export class Jeu {
  readonly phase = signal<Phase>("titre");
  readonly chargement = signal(false);
  readonly erreurOuverture = signal<string | null>(null);
  readonly sauvegardeDisponible = signal<EnteteSauvegarde | null>(null);

  readonly etape = signal<EtapeLancement>("famille");
  readonly famille = signal<string | null>(null);
  readonly graine = signal("");
  readonly graineInvalide = signal(false);

  readonly vue = signal<VueJoueur | null>(null);
  readonly ecran = signal<Ecran>("tableau");
  readonly avance = signal(false);
  readonly pauses = signal<readonly MotifPause[]>([]);
  readonly enPause = signal(false);
  readonly menuOuvert = signal(false);
  readonly pourquoi = signal<IdIndicateur | null>(null);
  readonly message = signal<Message | null>(null);
  /** Capital politique avant et après le dernier mois passé (ligne de fin de mois, lue dans les vues). */
  readonly finDeMois = signal<{ readonly avant: number; readonly apres: number } | null>(null);
  readonly guide = signal(true);
  readonly bullesVues = signal<ReadonlySet<IdBulle>>(new Set());
  readonly ecart = signal<EcartStatuQuo | null>(null);
  /** « Ne rien déposer cette session » choisi ce mois-ci (session extraordinaire) ; remis à zéro à chaque mois. */
  readonly rienDepose = signal(false);
  /** Réponse à `persist()` (ADR 0007, point 2.4) ; hors « accordé », le menu le dit. */
  readonly persistance = signal<"accorde" | "refuse" | "indisponible" | null>(null);

  atelier: Atelier | null = null;
  private session: SessionPartie | null = null;
  private persistanceDemandee = false;

  constructor(private readonly dep: DependancesJeu) {}

  get sessionOuverte(): SessionPartie | null {
    return this.session;
  }

  /** Écran titre : cherche la sauvegarde la plus récente. */
  async initialiser(): Promise<void> {
    try {
      this.sauvegardeDisponible.value = plusRecente(await this.dep.hote.stockage.lister());
    } catch {
      this.sauvegardeDisponible.value = null;
    }
  }

  /**
   * « Nouvelle partie » : ouvre le lancement et crée la partie tout de suite (ADR 0003-A7, point 7, condition 1),
   * pour que les prévisions se préparent pendant les écrans de lancement. La graine par défaut est tirée de
   * l'instant lu par l'hôte ; elle entre dans le moteur comme une graine saisie, et reste modifiable.
   */
  async nouvellePartie(): Promise<void> {
    batch(() => {
      this.phase.value = "lancement";
      this.etape.value = "famille";
      this.famille.value = null;
      this.graineInvalide.value = false;
    });
    await this.fermerSession();
    const graine = await this.ouvrirSession({ graine: graineDepuisInstant(this.dep.hote.horloge.instantMs()) });
    if (graine !== null) this.graine.value = graine;
  }

  choisirFamille(id: string): void {
    this.famille.value = id;
  }

  allerAuCap(): void {
    if (this.famille.value !== null) this.etape.value = "cap";
  }

  /** « Commencer » : si la graine a changé, la partie est recréée sur cette graine. */
  async commencer(): Promise<void> {
    let voulue = this.graine.value.trim();
    if (this.session !== null) {
      try {
        voulue = await this.session.moteur.normaliserGraine(voulue);
      } catch {
        this.graineInvalide.value = true;
        return;
      }
    }
    if (this.session === null || voulue !== this.session.info.graine) {
      await this.fermerSession();
      if ((await this.ouvrirSession({ graine: voulue })) === null) return;
    }
    batch(() => {
      this.graineInvalide.value = false;
      this.phase.value = "jeu";
      this.ecran.value = "tableau";
      this.pauses.value = this.vue.value === null ? [] : pausesDuMois(this.vue.value);
    });
  }

  /** « Reprendre » : charge la sauvegarde la plus récente. */
  async reprendre(): Promise<void> {
    const entete = this.sauvegardeDisponible.value;
    if (entete === null) return;
    let octets: Uint8Array;
    try {
      octets = await this.dep.hote.stockage.lire(entete.id);
    } catch {
      this.erreurOuverture.value = "SAUVEGARDE_INVALIDE";
      return;
    }
    await this.fermerSession();
    if ((await this.ouvrirSession({ sauvegarde: octets })) === null) return;
    batch(() => {
      this.phase.value = this.vue.value?.terminee === true ? "close" : "jeu";
      this.ecran.value = "tableau";
      this.pauses.value = [];
    });
  }

  /** Avance d'un mois, ou jusqu'à la prochaine pause automatique. Sauvegarde automatique après chaque mois. */
  async passerMois(mode: ModeAvance): Promise<void> {
    const session = this.session;
    if (session === null || this.avance.value) return;
    const avant = session.vue.ressources.capital_politique;
    batch(() => {
      this.avance.value = true;
      this.pauses.value = [];
      this.message.value = null;
      this.rienDepose.value = false;
      if (this.atelier !== null) this.atelier.suspendu.value = true;
    });
    try {
      for (let i = 0; i < AVANCE_MAX; i++) {
        const { vue } = await session.passerMois();
        this.vue.value = vue;
        await this.sauvegarder("auto");
        const pauses = pausesDuMois(vue);
        if (mode === "mois_suivant" || pauses.length > 0 || vue.terminee) {
          this.pauses.value = pauses;
          break;
        }
      }
    } catch (e) {
      this.message.value = { nature: "erreur", code: e instanceof ErreurMoteur ? e.code : "ERREUR_INTERNE" };
    } finally {
      batch(() => {
        this.avance.value = false;
        this.finDeMois.value = { avant, apres: session.vue.ressources.capital_politique };
        if (this.atelier !== null) this.atelier.suspendu.value = false;
      });
      this.atelier?.nouveauMois(session);
    }
    if (!this.persistanceDemandee) {
      // ADR 0007, point 2.4 : une seule demande, après le premier mois avancé.
      this.persistanceDemandee = true;
      this.persistance.value = await this.dep.hote.stockage.persister();
    }
  }

  fermerPause(): void {
    this.pauses.value = [];
  }

  /** Menu › Pause. */
  basculerPause(): void {
    batch(() => {
      this.enPause.value = !this.enPause.value;
      this.menuOuvert.value = false;
    });
  }

  /** « Sauvegarder et quitter » : sauvegarde manuelle, puis écran titre. */
  async sauvegarderEtQuitter(): Promise<void> {
    if (this.session === null) return;
    const entete = await this.sauvegarder("manuelle");
    await this.fermerSession();
    batch(() => {
      this.phase.value = "titre";
      this.menuOuvert.value = false;
      this.enPause.value = false;
      if (entete !== null) this.sauvegardeDisponible.value = entete;
    });
  }

  /** Clôt la partie (`Terminer`) ; le moteur refuse hors des mois prévus par le calendrier. */
  async terminer(): Promise<void> {
    const session = this.session;
    if (session === null) return;
    this.menuOuvert.value = false;
    try {
      await session.terminer();
    } catch (e) {
      const refus = e instanceof ErreurMoteur ? e.refus : null;
      this.message.value = refus?.motif === "HORS_CALENDRIER" ? { nature: "terminer_refus" } : { nature: "erreur", code: e instanceof ErreurMoteur ? e.code : "ERREUR_INTERNE" };
      return;
    }
    this.vue.value = session.vue;
    await this.sauvegarder("auto");
    try {
      this.ecart.value = await session.ecartReelStatuQuo();
    } catch {
      this.ecart.value = null;
    }
    this.phase.value = "close";
  }

  ouvrirPourquoi(id: IdIndicateur): void {
    this.pourquoi.value = id;
  }

  fermerPourquoi(): void {
    this.pourquoi.value = null;
  }

  /** Une bulle de première rencontre est-elle à montrer ? */
  bulleAMontrer(id: IdBulle): boolean {
    return this.guide.value && !this.bullesVues.value.has(id);
  }

  /** La bulle à montrer parmi celles dont l'élément est à l'écran : la première du script pas encore vue. */
  premiereBulle(presentes: readonly IdBulle[]): IdBulle | null {
    return ORDRE_BULLES.find((id) => presentes.includes(id) && this.bulleAMontrer(id)) ?? null;
  }

  /** « Ne rien déposer cette session » : aucune commande au moteur ; le brouillon reste dans l'atelier. */
  neRienDeposer(): void {
    this.rienDepose.value = true;
  }

  bulleVue(id: IdBulle): void {
    this.bullesVues.value = new Set([...this.bullesVues.value, id]);
  }

  basculerGuide(): void {
    batch(() => {
      this.guide.value = !this.guide.value;
      if (this.guide.value) this.bullesVues.value = new Set();
      this.menuOuvert.value = false;
    });
  }

  async revenirAuTitre(): Promise<void> {
    await this.fermerSession();
    this.phase.value = "titre";
    await this.initialiser();
  }

  // ------------------------------------------------------------------------------------------------ interne

  /** Ouvre une session ; rend la graine canonique, ou `null` en cas d'échec (message d'ouverture). */
  private async ouvrirSession(ouverture: Ouverture): Promise<string | null> {
    batch(() => {
      this.chargement.value = true;
      this.erreurOuverture.value = null;
    });
    try {
      const session = await this.dep.ouvrir(ouverture);
      this.session = session;
      this.atelier?.fermer();
      const atelier = new Atelier(
        session,
        () => leviersAtelier(session.vue).flatMap((l) => l.parametres),
        this.dep.minuterie ?? MINUTERIE_NAVIGATEUR,
      );
      this.atelier = atelier;
      batch(() => {
        this.vue.value = session.vue;
        this.finDeMois.value = null;
        this.message.value = null;
        this.ecart.value = null;
      });
      return session.info.graine;
    } catch (e) {
      this.erreurOuverture.value = e instanceof ErreurMoteur ? e.code : "ERREUR_INTERNE";
      if (this.phase.value === "lancement") this.phase.value = "titre";
      return null;
    } finally {
      this.chargement.value = false;
    }
  }

  private async fermerSession(): Promise<void> {
    const s = this.session;
    this.session = null;
    this.atelier?.fermer();
    this.atelier = null;
    if (s !== null) await s.fermer().catch(() => undefined);
  }

  /** Sauvegarde par l'hôte (rotation automatique ou manuelle) ; un échec n'interrompt pas la partie. */
  private async sauvegarder(type: "auto" | "manuelle"): Promise<EnteteSauvegarde | null> {
    const session = this.session;
    if (session === null) return null;
    try {
      const [octets, version] = await Promise.all([session.sauver(), session.moteur.pret]);
      const info = session.info;
      const entete = await ecrireSauvegarde(
        this.dep.hote.stockage,
        type,
        {
          nom: info.graine,
          version_jeu: version.versionMoteur,
          empreinte_donnees: info.empreinteDonnees,
          graine: info.graine,
          mois: session.vue.mois,
        },
        octets,
        this.dep.hote.horloge.instantMs(),
      );
      this.message.value = { nature: "sauvegarde", mois: entete.mois };
      return entete;
    } catch {
      this.message.value = { nature: "sauvegarde_echec" };
      return null;
    }
  }
}

/** Graine par défaut d'une nouvelle partie : l'instant réduit à 40 bits, mis en forme par le moteur. */
export function graineDepuisInstant(instantMs: number): string {
  const valeur = Math.floor(Math.abs(instantMs)) % 2 ** 40;
  // Forme `XXXX-XXXX` attendue par le moteur : 8 chiffres en base 32 de Crockford (normalisés par le moteur).
  const alphabet = "0123456789ABCDEFGHJKMNPQRSTVWXYZ";
  let reste = valeur;
  let texte = "";
  for (let i = 0; i < 8; i++) {
    texte = (alphabet[reste % 32] ?? "0") + texte;
    reste = Math.floor(reste / 32);
  }
  return `${texte.slice(0, 4)}-${texte.slice(4)}`;
}
