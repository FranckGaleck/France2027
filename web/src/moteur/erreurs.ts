// Erreurs relayées par le pont du moteur.
//
// Le moteur WASM lève des `Error` dont le message commence par un code stable : `"PAQUET_DIFFERENT: …"`
// (ADR 0003, D12). Le pont les convertit en `ErreurMoteur` typée ; il ajoute ses propres codes pour ce qui ne
// vient pas du moteur (fichier absent, Worker en panne, partie non créée).

import type { Refus } from "./types";
import { MOTIFS_REFUS } from "./types";

/** Codes stables du moteur (`ErreurMoteur::code()` dans `engine/crates/core/src/erreur.rs`). */
export const CODES_MOTEUR = [
  "DONNEES_INVALIDES",
  "GRAINE_INVALIDE",
  "PARAMETRE_INCONNU",
  "PARAMETRE_NON_LEGAL",
  "VALEUR_HORS_DOMAINE",
  "VALEUR_NON_FINIE",
  "SAUVEGARDE_INVALIDE",
  "VERSION_INCOMPATIBLE",
  "PAQUET_DIFFERENT",
  "REJEU_DIVERGENT",
  "COMMANDE_INVALIDE",
  /** Refus structuré (ADR 0003-A4a, point 10) : le détail est le JSON du refus (`docs/DATA_CONTRACTS.md`). */
  "REFUS",
  "PARTIE_TERMINEE",
  "PARTIE_EN_COURS",
  "PREVISION_INCOHERENTE",
  "CALCUL_NUMERIQUE",
  /** Invariant comptable du cœur macro violé (J1-C1-4) : `{invariant, trimestre, ecart}`. */
  "INVARIANT_COMPTABLE",
] as const;

/** Codes propres au pont. */
export const CODES_PONT = [
  /** Un fichier du paquet (`menages.json`, `params.json`, `territoires.json`) est introuvable ou illisible. */
  "DONNEES_ABSENTES",
  /** Opération sur la partie alors qu'aucune partie n'a été créée ou chargée. */
  "AUCUNE_PARTIE",
  /** Le client a été fermé. */
  "MOTEUR_FERME",
  /** Le moteur n'a pas pu se charger, le Worker est tombé, ou le WASM a paniqué (instance inutilisable). */
  "MOTEUR_INDISPONIBLE",
  /** Message reçu par le Worker hors contrat. */
  "REQUETE_INVALIDE",
  /** Erreur sans code reconnu. */
  "ERREUR_INTERNE",
  /**
   * Prévision abandonnée par l'hôte : brouillon modifié, mois avancé, partie remplacée ou groupe fermé (ADR 0003-A4a,
   * point 9). Ce n'est pas une erreur du moteur : l'écran l'ignore.
   */
  "PREVISION_ANNULEE",
] as const;

export type CodeErreurMoteur = (typeof CODES_MOTEUR)[number];
export type CodeErreurPont = (typeof CODES_PONT)[number];
export type CodeErreur = CodeErreurMoteur | CodeErreurPont;

const CODES_CONNUS: ReadonlySet<string> = new Set<string>([...CODES_MOTEUR, ...CODES_PONT]);

export function estCodeErreur(code: string): code is CodeErreur {
  return CODES_CONNUS.has(code);
}

/** Forme sérialisable d'une erreur, telle qu'elle traverse `postMessage`. */
export interface ErreurSerialisee {
  readonly code: CodeErreur;
  readonly message: string;
}

/** Erreur typée remontée au reste de l'interface. */
export class ErreurMoteur extends Error {
  override readonly name = "ErreurMoteur";
  readonly code: CodeErreur;
  /** Message du moteur sans le préfixe de code (en français). */
  readonly detail: string;

  constructor(code: CodeErreur, detail: string) {
    super(`${code}: ${detail}`);
    this.code = code;
    this.detail = detail;
  }

  /**
   * Refus structuré (`docs/DATA_CONTRACTS.md`, forme `Refus`) si `code === "REFUS"` et que le détail est le JSON
   * d'un refus, sinon `null`. Simple lecture du JSON du moteur : aucune règle n'est évaluée ici.
   */
  get refus(): Refus | null {
    if (this.code !== "REFUS") return null;
    try {
      const v: unknown = JSON.parse(this.detail);
      return estRefus(v) ? v : null;
    } catch {
      return null;
    }
  }

  versSerialisee(): ErreurSerialisee {
    return { code: this.code, message: this.detail };
  }

  static depuisSerialisee(e: ErreurSerialisee): ErreurMoteur {
    return new ErreurMoteur(e.code, e.message);
  }
}

const MOTIF_CODE = /^([A-Z][A-Z0-9_]*): ([\s\S]*)$/;

/**
 * Convertit ce qu'a levé le moteur (ou le pont) en `ErreurMoteur`. Un message `CODE: texte` dont le code est
 * connu garde son code ; tout le reste devient `ERREUR_INTERNE` avec le texte d'origine, pour ne rien perdre.
 */
export function convertirErreur(e: unknown): ErreurMoteur {
  if (e instanceof ErreurMoteur) return e;
  const texte = e instanceof Error ? e.message : String(e);
  const correspondance = MOTIF_CODE.exec(texte);
  if (correspondance) {
    const [, code, detail] = correspondance;
    if (code !== undefined && detail !== undefined && estCodeErreur(code)) {
      return new ErreurMoteur(code, detail);
    }
  }
  const nom = e instanceof Error ? `${e.name} : ` : "";
  return new ErreurMoteur("ERREUR_INTERNE", `${nom}${texte}`);
}

const MOTIFS: ReadonlySet<string> = new Set<string>(MOTIFS_REFUS);

/** Vérifie la forme d'un refus (motif connu, `detail` textuel, `parametres` en liste). */
export function estRefus(v: unknown): v is Refus {
  if (typeof v !== "object" || v === null) return false;
  const r = v as { motif?: unknown; detail?: unknown; parametres?: unknown };
  return typeof r.motif === "string" && MOTIFS.has(r.motif) && typeof r.detail === "string" && Array.isArray(r.parametres);
}
