// Contrat de messages entre le client (fil principal) et le Worker du moteur.
//
// Chaque requête porte un identifiant entier choisi par le client ; le Worker répond une fois, avec le même
// identifiant, soit `{ ok: true, resultat }`, soit `{ ok: false, erreur: { code, message } }`. Le Worker traite
// les requêtes une à une, dans l'ordre d'arrivée. Ce fichier est le contrat que consomment dev-carte et qa.

import type { ErreurSerialisee } from "./erreurs";
import type {
  AgregatNational,
  AgregatTerritoire,
  BancLibm,
  Commande,
  DonneesBrutes,
  EntreeJournal,
  InfoPartie,
  SortiesFoyers,
} from "./types";

/** Requête sans paramètre (propriété optionnelle jamais renseignée, pour ne pas définir le type vide `{}`). */
interface Vide {
  readonly _sansParametre?: never;
}

/** Pour chaque type de requête : ses paramètres et son résultat. */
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
  appliquer: { parametres: { commande: Commande }; resultat: null };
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
  versionMoteur: { parametres: Vide; resultat: string };
  normaliserGraine: { parametres: { texte: string }; resultat: string };
  graineTexte: { parametres: { valeur: number }; resultat: string };
  /** Libère la partie (`free()`) ; le client termine ensuite le Worker. */
  fermer: { parametres: Vide; resultat: null };
}

export type TypeRequete = keyof ContratMoteur;
export type Parametres<K extends TypeRequete> = ContratMoteur[K]["parametres"];
export type Resultat<K extends TypeRequete> = ContratMoteur[K]["resultat"];

/** Requête d'un type donné. */
export type RequeteDe<K extends TypeRequete> = { readonly id: number; readonly type: K } & Parametres<K>;

/** Toute requête du contrat (union discriminée par `type`). */
export type Requete = { [K in TypeRequete]: RequeteDe<K> }[TypeRequete];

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

/** Réponse du Worker. `id` vaut -1 si la requête était illisible au point de ne pas porter d'identifiant. */
export type Reponse = ReponseSucces | ReponseEchec;

/** Table exhaustive des types de requêtes (le compilateur signale un oubli). */
const TABLE_TYPES: { readonly [K in TypeRequete]: true } = {
  initialiser: true,
  fournirDonnees: true,
  chargerDonnees: true,
  creerPartie: true,
  appliquer: true,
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
  versionMoteur: true,
  normaliserGraine: true,
  graineTexte: true,
  fermer: true,
};

/** Liste des types de requêtes, pour valider ce que reçoit le Worker. */
export const TYPES_REQUETES = Object.keys(TABLE_TYPES) as readonly TypeRequete[];

const TYPES_CONNUS: ReadonlySet<string> = new Set<string>(TYPES_REQUETES);

/** Vérifie la forme minimale d'un message reçu (objet, `id` entier, `type` connu). */
export function estRequete(message: unknown): message is Requete {
  if (typeof message !== "object" || message === null) return false;
  const { id, type } = message as { id?: unknown; type?: unknown };
  return Number.isInteger(id) && typeof type === "string" && TYPES_CONNUS.has(type);
}
