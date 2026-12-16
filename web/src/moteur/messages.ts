// Contrats de messages entre le fil principal et les Workers du moteur (ADR 0003-A4a, points 9 et 17).
//
// Deux sortes de Workers :
// - le Worker **moteur**, unique, tient la `Partie` et sert l'immédiat (règles, bornes, effet mécanique, prix) ; il
//   ne calcule jamais de prévision quand le groupe existe (`prevoir` n'est qu'un repli séquentiel) ;
// - le **groupe** de K Workers de prévision, chacun avec sa propre instance WASM, qui calcule un membre à la fois
//   (`prevoirMembre`, fonction pure) à partir du contexte diffusé après chaque mois.
//
// Chaque requête porte un identifiant entier choisi par le client ; le Worker répond une fois, avec le même
// identifiant, soit `{ ok: true, resultat }`, soit `{ ok: false, erreur: { code, message } }`. Un Worker traite ses
// requêtes une à une, dans l'ordre d'arrivée. Ce fichier est le contrat que consomment l'interface, dev-carte et qa.

import type { ErreurSerialisee } from "./erreurs";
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
  ResumeMembre,
  Revelation,
  SortiesFoyers,
  VueJoueur,
} from "./types";

/** Requête sans paramètre (propriété optionnelle jamais renseignée, pour ne pas définir le type vide `{}`). */
export interface Vide {
  readonly _sansParametre?: never;
}

/**
 * Forme commune d'un contrat : pour chaque type de requête, ses paramètres et son résultat. Les paramètres sont
 * aplatis dans le message à côté de `id` et `type` : ces deux noms leur sont interdits (`SansCollision`).
 */
export type Contrat<C> = { readonly [K in keyof C]: { readonly parametres: object; readonly resultat: unknown } };

/** Noms de paramètres qui écraseraient l'en-tête du message (`id`, `type`) ; doit valoir `never`. */
type Collisions<C> = {
  [K in keyof C]: C[K] extends { parametres: infer P } ? Extract<keyof P, "id" | "type"> : never;
}[keyof C];

/** Vaut `true` si aucun paramètre du contrat ne s'appelle `id` ni `type` ; sinon la compilation échoue. */
export type SansCollision<C> = [Collisions<C>] extends [never] ? true : never;

/** Contrat du Worker moteur. */
export interface ContratMoteur {
  /** Premier message envoyé par le client : URL de base des fichiers du paquet (`null` : pas de chargement). */
  initialiser: { parametres: { baseDonnees: string | null }; resultat: { versionMoteur: string } };
  /**
   * Fournit les octets du paquet (tests, banc) ; ils remplacent ceux déjà chargés pour les parties créées,
   * chargées ou rejouées ensuite. Le pont y lit le millésime de `menages.json` (`DONNEES_INVALIDES` s'il manque) ;
   * le moteur valide le reste à la création de la partie.
   */
  fournirDonnees: { parametres: { donnees: DonneesBrutes }; resultat: null };
  /**
   * Charge les trois fichiers depuis `baseDonnees` s'ils ne sont pas déjà en mémoire (sinon le chargement a lieu
   * à la première création de partie). Échecs : `DONNEES_ABSENTES`, `DONNEES_INVALIDES` (millésime absent).
   */
  chargerDonnees: { parametres: Vide; resultat: null };
  /** Crée une partie (remplace et libère la précédente en cas de succès seulement). */
  creerPartie: { parametres: { graine: string }; resultat: InfoPartie };
  /** Met en attente une commande pour le mois courant ; renvoie le prix rangé au journal (`REFUS` sinon). */
  appliquer: { parametres: { commande: Commande }; resultat: Prix };
  /** Prix complet d'une commande, sans l'appliquer. */
  prix: { parametres: { commande: Commande }; resultat: Prix };
  /** Prix immédiat (`complet: false`, sans ensemble). */
  prixImmediat: { parametres: { commande: Commande }; resultat: Prix };
  /** Bornes du paramètre `parametre` avec un brouillon. */
  bornes: { parametres: { parametre: string; brouillon: Lot }; resultat: Bornes };
  /** Réponse immédiate à un brouillon (règles, effet mécanique, prix partiel). */
  immediat: { parametres: { lot: Lot }; resultat: Immediat };
  /** Vue publique du joueur. */
  vueJoueur: { parametres: Vide; resultat: VueJoueur };
  /** Contexte de prévision de l'état courant (octets transférés au client), son empreinte et M. */
  contextePrevision: { parametres: Vide; resultat: ContextePrevision };
  empreinteContexte: { parametres: Vide; resultat: string };
  /** Prévisions à préparer, dans l'ordre du moteur. */
  previsionsAPreparer: { parametres: Vide; resultat: PrevisionAPreparer[] };
  /** Prévision en cache, ou `null`. */
  previsionEnCache: { parametres: { lot: Lot; horizon: Horizon }; resultat: Prevision | null };
  /**
   * Intègre les résultats des membres 1 à M, **dans l'ordre de `m`** (le pont les concatène sans les lire ; le
   * moteur refuse un ensemble incomplet, désordonné ou mélangé : `PREVISION_INCOHERENTE`).
   */
  integrerPrevision: {
    parametres: { lot: Lot; horizon: Horizon; membres: readonly Uint8Array[] };
    resultat: Prevision;
  };
  /** Prévision séquentielle dans le Worker moteur : repli quand le groupe n'existe pas. */
  prevoir: { parametres: { lot: Lot; horizon: Horizon }; resultat: Prevision };
  /** Clôt la partie (`Terminer`) ; renvoie le prix. */
  terminer: { parametres: Vide; resultat: Prix };
  estTerminee: { parametres: Vide; resultat: boolean };
  /** Révélation du monde caché (`PARTIE_EN_COURS` avant `Terminer`). */
  revelation: { parametres: Vide; resultat: Revelation };
  /** Écart réel au statu quo (`PARTIE_EN_COURS` avant `Terminer`). */
  ecartReelStatuQuo: { parametres: Vide; resultat: EcartStatuQuo };
  /** Avance d'un mois ; renvoie l'empreinte hexadécimale du nouvel état. */
  avancerMois: { parametres: Vide; resultat: string };
  infoPartie: { parametres: Vide; resultat: InfoPartie };
  empreinte: { parametres: Vide; resultat: string };
  empreintes: { parametres: Vide; resultat: string[] };
  journal: { parametres: Vide; resultat: EntreeJournal[] };
  /** Sauvegarde binaire ; son tampon est transféré au client. */
  sauver: { parametres: Vide; resultat: Uint8Array };
  charger: { parametres: { sauvegarde: Uint8Array }; resultat: InfoPartie };
  rejouer: { parametres: { sauvegarde: Uint8Array }; resultat: InfoPartie };
  agregatsTerritoires: { parametres: Vide; resultat: AgregatTerritoire[] };
  agregatNational: { parametres: Vide; resultat: AgregatNational };
  sortiesFoyers: { parametres: Vide; resultat: SortiesFoyers };
  bancLibm: { parametres: Vide; resultat: BancLibm };
  bancMath: { parametres: Vide; resultat: BancMath };
  versionMoteur: { parametres: Vide; resultat: string };
  normaliserGraine: { parametres: { texte: string }; resultat: string };
  graineTexte: { parametres: { valeur: number }; resultat: string };
  /** Libère la partie (`free()`) ; le client termine ensuite le Worker. */
  fermer: { parametres: Vide; resultat: null };
}

/** Résultat d'un membre : octets opaques (transférés) et leur résumé. */
export interface ResultatMembreTransporte {
  readonly octets: Uint8Array;
  readonly resume: ResumeMembre;
}

/** Contrat d'un Worker de prévision. */
export interface ContratPrevision {
  initialiser: { parametres: Vide; resultat: { versionMoteur: string } };
  /** Remplace le contexte tenu par le Worker (diffusé après chaque mois, `charger` ou création). */
  fournirContexte: { parametres: { octets: Uint8Array; empreinte: string }; resultat: null };
  /**
   * Prévision d'un membre `m` (1 à M) pour un lot et un horizon, sur le contexte d'empreinte `empreinteContexte`
   * (`PREVISION_INCOHERENTE` si le Worker n'a pas ce contexte).
   */
  prevoirMembre: {
    parametres: { empreinteContexte: string; m: number; lot: Lot; horizon: Horizon };
    resultat: ResultatMembreTransporte;
  };
  fermer: { parametres: Vide; resultat: null };
}

/** Contrôles à la compilation : un paramètre `id` a déjà envoyé un nombre au WASM à la place d'une chaîne. */
export const CONTRATS_SANS_COLLISION: readonly [SansCollision<ContratMoteur>, SansCollision<ContratPrevision>] = [
  true,
  true,
];

export type TypeDe<C> = keyof C & string;
export type ParametresDe<C extends Contrat<C>, K extends keyof C> = C[K]["parametres"];
export type ResultatDe<C extends Contrat<C>, K extends keyof C> = C[K]["resultat"];

/** Requête d'un type donné d'un contrat. */
export type RequeteContrat<C extends Contrat<C>, K extends TypeDe<C>> = {
  readonly id: number;
  readonly type: K;
} & ParametresDe<C, K>;

/** Toute requête d'un contrat (union discriminée par `type`). */
export type RequeteDeContrat<C extends Contrat<C>> = { [K in TypeDe<C>]: RequeteContrat<C, K> }[TypeDe<C>];

export type TypeRequete = TypeDe<ContratMoteur>;
export type Parametres<K extends TypeRequete> = ParametresDe<ContratMoteur, K>;
export type Resultat<K extends TypeRequete> = ResultatDe<ContratMoteur, K>;
export type RequeteDe<K extends TypeRequete> = RequeteContrat<ContratMoteur, K>;
export type Requete = RequeteDeContrat<ContratMoteur>;

export type TypeRequetePrevision = TypeDe<ContratPrevision>;
export type RequetePrevision = RequeteDeContrat<ContratPrevision>;

export interface ReponseSucces {
  readonly id: number;
  readonly ok: true;
  readonly resultat: unknown;
}

export interface ReponseEchec {
  readonly id: number;
  readonly ok: false;
  readonly erreur: ErreurSerialisee;
}

/** Réponse d'un Worker. `id` vaut -1 si la requête était illisible au point de ne pas porter d'identifiant. */
export type Reponse = ReponseSucces | ReponseEchec;

/** Table exhaustive des types de requêtes du Worker moteur (le compilateur signale un oubli). */
const TABLE_TYPES: { readonly [K in TypeRequete]: true } = {
  initialiser: true,
  fournirDonnees: true,
  chargerDonnees: true,
  creerPartie: true,
  appliquer: true,
  prix: true,
  prixImmediat: true,
  bornes: true,
  immediat: true,
  vueJoueur: true,
  contextePrevision: true,
  empreinteContexte: true,
  previsionsAPreparer: true,
  previsionEnCache: true,
  integrerPrevision: true,
  prevoir: true,
  terminer: true,
  estTerminee: true,
  revelation: true,
  ecartReelStatuQuo: true,
  avancerMois: true,
  infoPartie: true,
  empreinte: true,
  empreintes: true,
  journal: true,
  sauver: true,
  charger: true,
  rejouer: true,
  agregatsTerritoires: true,
  agregatNational: true,
  sortiesFoyers: true,
  bancLibm: true,
  bancMath: true,
  versionMoteur: true,
  normaliserGraine: true,
  graineTexte: true,
  fermer: true,
};

const TABLE_TYPES_PREVISION: { readonly [K in TypeRequetePrevision]: true } = {
  initialiser: true,
  fournirContexte: true,
  prevoirMembre: true,
  fermer: true,
};

/** Liste des types de requêtes du Worker moteur, pour valider ce qu'il reçoit. */
export const TYPES_REQUETES = Object.keys(TABLE_TYPES) as readonly TypeRequete[];

/** Liste des types de requêtes d'un Worker de prévision. */
export const TYPES_REQUETES_PREVISION = Object.keys(TABLE_TYPES_PREVISION) as readonly TypeRequetePrevision[];

const TYPES_CONNUS: ReadonlySet<string> = new Set<string>(TYPES_REQUETES);
const TYPES_CONNUS_PREVISION: ReadonlySet<string> = new Set<string>(TYPES_REQUETES_PREVISION);

function formeRequete(message: unknown, types: ReadonlySet<string>): boolean {
  if (typeof message !== "object" || message === null) return false;
  const { id, type } = message as { id?: unknown; type?: unknown };
  return Number.isInteger(id) && typeof type === "string" && types.has(type);
}

/** Vérifie la forme minimale d'un message reçu par le Worker moteur (objet, `id` entier, `type` connu). */
export function estRequete(message: unknown): message is Requete {
  return formeRequete(message, TYPES_CONNUS);
}

/** Vérifie la forme minimale d'un message reçu par un Worker de prévision. */
export function estRequetePrevision(message: unknown): message is RequetePrevision {
  return formeRequete(message, TYPES_CONNUS_PREVISION);
}

/** Identifiant d'un message illisible, ou -1. */
export function identifiantDe(message: unknown): number {
  const id = typeof message === "object" && message !== null ? (message as { id?: unknown }).id : undefined;
  return typeof id === "number" && Number.isInteger(id) ? id : -1;
}
