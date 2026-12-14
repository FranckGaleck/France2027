// Client du Worker moteur, côté fil principal : API typée et asynchrone pour le reste de l'interface (carte, banc de
// déterminisme, session de jeu). Chaque méthode envoie une requête au Worker (contrat `ContratMoteur` de
// `messages.ts`) et résout la réponse ; une erreur du moteur ou du pont rejette la promesse avec une `ErreurMoteur`
// typée (un refus structuré se lit par `erreur.refus`).

import { ErreurMoteur } from "./erreurs";
import type { ContratMoteur, Requete } from "./messages";
import type { Canal } from "./rpc";
import { canalWorker, ClientRpc } from "./rpc";
import type {
  AgregatNational,
  AgregatTerritoire,
  BancLibm,
  BancMath,
  Bornes,
  Commande,
  ContextePrevision,
  DonneesBrutes,
  EcartStatuQuo,
  EntreeJournal,
  Horizon,
  Immediat,
  InfoPartie,
  Lot,
  Prevision,
  PrevisionAPreparer,
  Prix,
  Revelation,
  SortiesFoyers,
  VueJoueur,
} from "./types";

export type { CodeErreur, CodeErreurMoteur, CodeErreurPont } from "./erreurs";
export { ErreurMoteur } from "./erreurs";
export type { Canal } from "./rpc";
export { canalWorker } from "./rpc";
export type * from "./types";

/** Canal vers le Worker moteur. */
export type CanalMoteur = Canal<Requete>;

export interface OptionsClient {
  /**
   * URL absolue du dossier qui contient `menages.json`, `params.json` et `territoires.json` ; `null` pour n'utiliser
   * que `fournirDonnees`. Par défaut : la racine servie par Vite (`publicDir` = `data/jeu`).
   */
  readonly baseDonnees?: string | null;
}

export class ClientMoteur extends ClientRpc<ContratMoteur> {
  /** Version du moteur, connue après l'initialisation du Worker. */
  readonly pret: Promise<{ versionMoteur: string }>;

  constructor(canal: CanalMoteur, options: OptionsClient = {}) {
    super(canal);
    this.pret = this.envoyer("initialiser", { baseDonnees: options.baseDonnees ?? null });
    // L'échec éventuel est aussi relayé par chaque requête suivante : pas de rejet non traité si nul n'attend `pret`.
    this.pret.catch(() => undefined);
  }

  /** Fournit les octets du paquet (tests, banc) à la place des fichiers servis. */
  fournirDonnees(donnees: DonneesBrutes): Promise<null> {
    return this.envoyer("fournirDonnees", { donnees });
  }

  /** Charge les fichiers du paquet sans créer de partie (pour signaler tôt `DONNEES_ABSENTES`). */
  chargerDonnees(): Promise<null> {
    return this.envoyer("chargerDonnees", {});
  }

  /** Crée une partie ; la graine est saisie libre (normalisée par le moteur). */
  creerPartie(graine: string): Promise<InfoPartie> {
    return this.envoyer("creerPartie", { graine });
  }

  /** Met en attente une commande pour le mois courant ; renvoie le prix rangé au journal (`REFUS` sinon). */
  appliquer(commande: Commande): Promise<Prix> {
    return this.envoyer("appliquer", { commande });
  }

  /** Prix complet d'une commande, sans l'appliquer (le moteur peut lire le cache des prévisions). */
  prix(commande: Commande): Promise<Prix> {
    return this.envoyer("prix", { commande });
  }

  /** Prix immédiat d'une commande (`complet: false`, sans ensemble). */
  prixImmediat(commande: Commande): Promise<Prix> {
    return this.envoyer("prixImmediat", { commande });
  }

  /** Bornes d'un paramètre avec un brouillon (`min`, `max`, `quantum`, contraintes de chaque borne). */
  bornes(id: string, brouillon: Lot): Promise<Bornes> {
    return this.envoyer("bornes", { parametre: id, brouillon });
  }

  /** Réponse immédiate à un brouillon : règles, effet mécanique, prix partiel ou refus. */
  immediat(lot: Lot): Promise<Immediat> {
    return this.envoyer("immediat", { lot });
  }

  /** Vue publique du joueur (ne dépend pas du monde caché). */
  vueJoueur(): Promise<VueJoueur> {
    return this.envoyer("vueJoueur", {});
  }

  /** Contexte de prévision de l'état courant (octets opaques à diffuser au groupe), son empreinte et M. */
  contextePrevision(): Promise<ContextePrevision> {
    return this.envoyer("contextePrevision", {});
  }

  empreinteContexte(): Promise<string> {
    return this.envoyer("empreinteContexte", {});
  }

  /** Prévisions à préparer, dans l'ordre du moteur (base `Ans3` en premier). */
  previsionsAPreparer(): Promise<PrevisionAPreparer[]> {
    return this.envoyer("previsionsAPreparer", {});
  }

  /** Prévision déjà calculée pour ce lot et cet horizon, ou `null`. */
  previsionEnCache(lot: Lot, horizon: Horizon): Promise<Prevision | null> {
    return this.envoyer("previsionEnCache", { lot, horizon });
  }

  /** Intègre les résultats des membres 1 à M, dans l'ordre de `m` ; le moteur agrège. */
  integrerPrevision(lot: Lot, horizon: Horizon, membres: readonly Uint8Array[]): Promise<Prevision> {
    return this.envoyer("integrerPrevision", { lot, horizon, membres });
  }

  /** Prévision séquentielle dans le Worker moteur : repli sans groupe de Workers de prévision. */
  prevoir(lot: Lot, horizon: Horizon): Promise<Prevision> {
    return this.envoyer("prevoir", { lot, horizon });
  }

  /** Clôt la partie (`Terminer`) ; renvoie le prix. Refus `HORS_CALENDRIER` hors des mois de clôture. */
  terminer(): Promise<Prix> {
    return this.envoyer("terminer", {});
  }

  estTerminee(): Promise<boolean> {
    return this.envoyer("estTerminee", {});
  }

  /** Révélation du monde caché, après `Terminer` seulement (`PARTIE_EN_COURS` sinon). */
  revelation(): Promise<Revelation> {
    return this.envoyer("revelation", {});
  }

  /** Écart réel au statu quo, après `Terminer` seulement (`PARTIE_EN_COURS` sinon). */
  ecartReelStatuQuo(): Promise<EcartStatuQuo> {
    return this.envoyer("ecartReelStatuQuo", {});
  }

  /** Avance d'un mois ; renvoie l'empreinte hexadécimale du nouvel état. */
  avancerMois(): Promise<string> {
    return this.envoyer("avancerMois", {});
  }

  infoPartie(): Promise<InfoPartie> {
    return this.envoyer("infoPartie", {});
  }

  empreinte(): Promise<string> {
    return this.envoyer("empreinte", {});
  }

  /** Empreintes par mois, de l'état initial (indice 0) au mois courant. */
  empreintes(): Promise<string[]> {
    return this.envoyer("empreintes", {});
  }

  journal(): Promise<EntreeJournal[]> {
    return this.envoyer("journal", {});
  }

  sauver(): Promise<Uint8Array> {
    return this.envoyer("sauver", {});
  }

  /** Restaure l'instantané d'une sauvegarde (même paquet de données exigé : sinon `PAQUET_DIFFERENT`). */
  charger(sauvegarde: Uint8Array): Promise<InfoPartie> {
    return this.envoyer("charger", { sauvegarde });
  }

  /** Rejoue une sauvegarde depuis l'état initial en contrôlant les empreintes (`REJEU_DIVERGENT` sinon). */
  rejouer(sauvegarde: Uint8Array): Promise<InfoPartie> {
    return this.envoyer("rejouer", { sauvegarde });
  }

  agregatsTerritoires(): Promise<AgregatTerritoire[]> {
    return this.envoyer("agregatsTerritoires", {});
  }

  agregatNational(): Promise<AgregatNational> {
    return this.envoyer("agregatNational", {});
  }

  sortiesFoyers(): Promise<SortiesFoyers> {
    return this.envoyer("sortiesFoyers", {});
  }

  bancLibm(): Promise<BancLibm> {
    return this.envoyer("bancLibm", {});
  }

  /** Banc mathématique (A4a, point 7) : même empreinte sur tous les hôtes. */
  bancMath(): Promise<BancMath> {
    return this.envoyer("bancMath", {});
  }

  versionMoteur(): Promise<string> {
    return this.envoyer("versionMoteur", {});
  }

  /** Graine saisie → forme canonique `XXXX-XXXX` (`GRAINE_INVALIDE` sinon). */
  normaliserGraine(texte: string): Promise<string> {
    return this.envoyer("normaliserGraine", { texte });
  }

  /** Entier de 0 à 2^40 − 1 → graine `XXXX-XXXX`. */
  graineTexte(valeur: number): Promise<string> {
    return this.envoyer("graineTexte", { valeur });
  }

  /**
   * Libère la partie (`free()` dans le Worker) puis termine le Worker. Les requêtes encore en attente et toutes les
   * suivantes sont rejetées avec `MOTEUR_FERME`.
   */
  async fermer(): Promise<void> {
    if (this.cloture !== null) return;
    try {
      await this.envoyer("fermer", {});
    } finally {
      this.cloturer(new ErreurMoteur("MOTEUR_FERME", "le client du moteur a été fermé"));
    }
  }
}

/** URL de base par défaut des fichiers du paquet : la racine servie par Vite. */
function baseParDefaut(): string {
  return new URL(import.meta.env.BASE_URL, globalThis.location.href).href;
}

/** Démarre le Worker du moteur et renvoie son client. */
export function creerClientMoteur(options: OptionsClient = {}): ClientMoteur {
  const worker = new Worker(new URL("./worker.ts", import.meta.url), { type: "module", name: "moteur" });
  const baseDonnees = options.baseDonnees === undefined ? baseParDefaut() : options.baseDonnees;
  return new ClientMoteur(canalWorker(worker), { baseDonnees });
}
