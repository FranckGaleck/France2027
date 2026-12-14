// Types des entrées et sorties du moteur, côté interface (ADR 0003, D12).
//
// Les noms de champs sont ceux du JSON produit par le moteur (snake_case) : c'est le contrat. Les montants sont
// en euros par an, non arrondis ; l'arrondi d'affichage relève de l'interface. Une valeur `null` signifie que le
// moteur ne calcule pas encore la grandeur (avant FIS-001, par exemple).

/** Octets bruts des trois fichiers du paquet de données (D15). */
export interface DonneesBrutes {
  readonly menages: Uint8Array;
  readonly params: Uint8Array;
  readonly territoires: Uint8Array;
}

/** Commande mise en attente pour le mois courant (forme JSON étiquetée par `type`). */
export interface CommandeFixerParametreLegal {
  readonly type: "FixerParametreLegal";
  /** Identifiant du paramètre légal dans `params.json`. */
  readonly id: string;
  /** Valeur dans l'unité du registre. */
  readonly valeur: number;
}

export type Commande = CommandeFixerParametreLegal;

/** Ligne du journal : commande appliquée au mois `mois`. */
export interface EntreeJournal {
  readonly mois: number;
  readonly commande: Commande;
}

/** Agrégat national : mêmes champs que l'agrégat territorial, sans identifiant. */
export interface AgregatNational {
  readonly foyers_synthetiques: number;
  readonly foyers_representes: number;
  readonly revenu_apres_ir_median_euros: number | null;
  readonly ir_droits_simples_total_euros: number | null;
}

/** Agrégat d'un territoire ; la liste suit l'ordre de `territoires.json`. */
export interface AgregatTerritoire extends AgregatNational {
  /** Code NUTS 2024 du territoire. */
  readonly id: string;
}

/**
 * Sorties par foyer, en colonnes de même longueur (ordre des foyers du paquet). `id` et `poids` sont toujours
 * présents ; les autres colonnes sont celles que déclare FIS-001 (`ir_droits_simples_euros`, …).
 */
export interface SortiesFoyers {
  readonly id: readonly number[];
  readonly poids: readonly number[];
  readonly [colonne: string]: readonly number[];
}

/** Résultat du banc `libm` (D6). */
export interface BancLibm {
  readonly sorties: readonly number[];
  readonly empreinte: string;
}

/** État résumé d'une partie. */
export interface InfoPartie {
  /** Graine canonique `XXXX-XXXX`. */
  readonly graine: string;
  /** Indice du mois courant (0 à la création). */
  readonly mois: number;
  /** Empreinte hexadécimale de l'état courant. */
  readonly empreinte: string;
  /** Empreinte hexadécimale du paquet de données. */
  readonly empreinteDonnees: string;
  /** Millésime des revenus de la population (champ `millesime` de l'en-tête de `menages.json`, D15). */
  readonly millesimeDonnees: number;
}
