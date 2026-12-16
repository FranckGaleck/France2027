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

/** Commande de banc du J0 (`FixerParametreLegal`) : fixe directement un paramètre légal. */
export interface CommandeFixerParametreLegal {
  readonly type: "FixerParametreLegal";
  /** Identifiant du paramètre légal dans `params.json`. */
  readonly id: string;
  /** Valeur dans l'unité du registre. */
  readonly valeur: number;
}

/** Dépose un texte : il entre dans la file parlementaire au pas ; son prix est débité au pas. */
export interface CommandeDeposer {
  readonly type: "Deposer";
  readonly lot: Lot;
}

/** Lance une étude au pas (rang et mois de rendu fixés au pas). */
export interface CommandeLancerEtude {
  readonly type: "LancerEtude";
  readonly question: string;
}

/** Clôt la partie (indices 12, 36 ou après une défaite) ; n'ajoute aucune empreinte. */
export interface CommandeTerminer {
  readonly type: "Terminer";
}

/**
 * Commande (forme JSON étiquetée par `type`, champs exacts : le moteur refuse toute clé inconnue, un `prix`
 * compris). L'hôte ne fournit jamais de prix ni de date d'effet.
 */
export type Commande = CommandeFixerParametreLegal | CommandeDeposer | CommandeLancerEtude | CommandeTerminer;

/** Ligne du journal : commande acceptée au mois `mois`, avec le prix rangé au journal et débité au pas. */
export interface EntreeJournal {
  readonly mois: number;
  readonly commande: Commande;
  readonly prix: Prix;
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

// ------------------------------------------------------------------------------------------------------------
// API du moteur (ADR 0003-A4a, points 9, 10, 13 et 17 ; `docs/DATA_CONTRACTS.md`, section « API du moteur »).
// Toutes les clés sont présentes ; une valeur absente vaut `null` (ou `[]` pour une liste). Les ressources de jeu
// sont des entiers ; les autres nombres sont dans l'unité du registre écrite à côté (`unite`).
// ------------------------------------------------------------------------------------------------------------

/** Nature d'un lot (ajouts en fin). `Base` et `Historique` ne servent qu'aux prévisions. */
export type NatureLot =
  | "Base"
  | "TexteBudgetaire"
  | "TexteOrdinaire"
  | "TexteRectificatif"
  | "Retrait"
  | "Decret"
  | "Historique";

export const NATURES_LOT: readonly NatureLot[] = [
  "Base",
  "TexteBudgetaire",
  "TexteOrdinaire",
  "TexteRectificatif",
  "Retrait",
  "Decret",
  "Historique",
];

/** Changement d'un paramètre légal, valeur dans l'unité du registre. */
export interface Changement {
  readonly id: string;
  readonly valeur: number;
}

/**
 * Lot de changements. En entrée, l'ordre et le pas sont libres ; le moteur rend la forme canonique (tri par `id`,
 * valeurs ramenées au pas de la loi) et refuse un doublon (`COMMANDE_INVALIDE`).
 */
export interface Lot {
  readonly nature: NatureLot;
  readonly changements: readonly Changement[];
}

/** Lot de base (référence des prévisions). */
export const LOT_BASE: Lot = { nature: "Base", changements: [] };

/** Horizon d'une prévision : 12 trimestres, 40 trimestres, rejeu de l'année (bilan). */
export type Horizon = "Ans3" | "Ans10" | "BilanAnnee";

export const HORIZONS: readonly Horizon[] = ["Ans3", "Ans10", "BilanAnnee"];

/** Date affichable : mois de jeu. */
export interface DateMois {
  readonly annee: number;
  /** 1 à 12. */
  readonly mois: number;
}

/** Trimestre civil. */
export interface TrimestreCivil {
  readonly annee: number;
  /** 1 à 4. */
  readonly trimestre: number;
}

/** Ressources de jeu (entiers). */
export type Ressource = "capital_politique" | "capacite_administrative" | "places_ordre_du_jour";

/** Prix d'une commande (sortie d'`appliquer`, `prix`, `prixImmediat`, `terminer`). */
export interface Prix {
  readonly capital_politique: {
    readonly base: number;
    /** `null` dans un prix immédiat (sans ensemble). */
    readonly rejet_prevu: number | null;
    readonly ralliement: number;
    readonly total: number;
  };
  readonly capacite: {
    readonly points: number;
    /** Indice de mois, ou `null`. */
    readonly debut: number | null;
    readonly liberation: number | null;
  };
  readonly places: { readonly nombre: number; readonly jusqu_a: number | null };
  readonly depense_euros: number;
  /** `false` pour un prix immédiat (bandeau partiel). */
  readonly complet: boolean;
}

/** Motifs de refus (liste fermée, ajouts en fin). */
export const MOTIFS_REFUS = [
  "HORS_BORNE",
  "INCOHERENCE",
  "PARAMETRE_INCONNU",
  "PARAMETRE_NON_MODIFIABLE",
  "RESSOURCE_INSUFFISANTE",
  "CAPACITE_ETUDES_PLEINE",
  "QUESTION_INCONNUE",
  "HORS_CALENDRIER",
  "LOT_VIDE",
  "PARTIE_TERMINEE",
] as const;

export type MotifRefus = (typeof MOTIFS_REFUS)[number];

/** Intervalle admissible d'un paramètre avec le brouillon. `quantum` vaut `null` pour une unité sans pas. */
export interface Admissible {
  readonly min: number;
  readonly max: number;
  readonly quantum: number | null;
}

/** Refus structuré (erreur `REFUS`). La même forme vaut à la hausse et à la baisse. */
export interface Refus {
  readonly motif: MotifRefus;
  readonly parametre: string | null;
  /** Identifiant stable de la règle (`unite.part`, `quantum`, `coherence.FIS-001`, `calendrier.terminer`…). */
  readonly contrainte: string | null;
  /** Phrase en français pour le débogage (jamais affichée telle quelle au joueur). */
  readonly detail: string;
  readonly valeur_demandee: number | null;
  readonly admissible: Admissible | null;
  readonly unite: string | null;
  readonly parametres: readonly string[];
  readonly ressource: Ressource | null;
  readonly requis: number | null;
  readonly disponible: number | null;
  readonly date_possible: number | null;
  readonly question: string | null;
}

/** Contrainte qui fixe une borne. */
export interface ContrainteBorne {
  readonly id_contrainte: string;
  readonly borne: "min" | "max";
  readonly parametres: readonly string[];
  readonly detail: string;
}

/**
 * Bornes d'un paramètre avec un brouillon : toute valeur quantifiée de `[min, max]` est acceptée ; `min − quantum`
 * et `max + quantum` sont refusées avec la contrainte de la borne.
 */
export interface Bornes {
  readonly id: string;
  readonly unite: string;
  readonly quantum: number | null;
  readonly valeur_courante: number;
  readonly min: number;
  readonly max: number;
  readonly contraintes: readonly ContrainteBorne[];
}

/** Règle modifiée par un brouillon. */
export interface RegleImmediat {
  readonly id: string;
  readonly unite: string;
  readonly avant: number;
  readonly apres: number;
}

/** Effet mécanique d'un brouillon sur un segment de foyers. */
export interface EffetSegment {
  readonly segment: string;
  readonly foyers_representes: number;
  readonly foyers_gagnants: number;
  readonly foyers_perdants: number;
  readonly variation_euros: number;
}

/** Effet mécanique, avant comportements, en euros annuels et en foyers représentés. */
export interface EffetMecanique {
  readonly nature: "mecanique_avant_comportements";
  readonly recettes_ir_avant_euros: number;
  readonly recettes_ir_apres_euros: number;
  readonly variation_recettes_euros: number;
  readonly foyers_gagnants: number;
  readonly foyers_perdants: number;
  readonly par_segment: readonly EffetSegment[];
}

/** Réponse immédiate à un brouillon. Si `refus` n'est pas `null`, `effet_mecanique` vaut `null`. */
export interface Immediat {
  /** Lot sous sa forme canonique. */
  readonly lot: Lot;
  readonly empreinte_lot: string;
  readonly regles: readonly RegleImmediat[];
  readonly refus: Refus | null;
  readonly effet_mecanique: EffetMecanique | null;
  readonly prix: Prix;
}

/** Point d'une série prévue : effet (variante moins référence), médiane et quantiles sur les membres. */
export interface PointPrevision {
  readonly trimestre: TrimestreCivil;
  readonly mediane: number;
  readonly bas: number;
  readonly haut: number;
  /** Niveaux de la référence par membre (A4b, point 24) : médiane et quantiles. */
  readonly reference: { readonly mediane: number; readonly bas: number; readonly haut: number };
}

export interface SeriePrevision {
  readonly variable: string;
  readonly unite: string;
  readonly nature: string;
  readonly points: readonly PointPrevision[];
}

/** Prévision d'ensemble (sortie de `prevoir`, `integrerPrevision`, `previsionEnCache`). */
export interface Prevision {
  readonly empreinte_contexte: string;
  readonly empreinte_lot: string;
  readonly horizon: Horizon;
  readonly membres: number;
  readonly quantile_bas: number;
  readonly quantile_haut: number;
  readonly series: readonly SeriePrevision[];
}

/** Résumé d'un résultat de membre (octets opaques), pour la progression. */
export interface ResumeMembre {
  /** 1 à M. */
  readonly m: number;
  readonly empreinte_contexte: string;
  readonly empreinte_lot: string;
  readonly horizon: Horizon;
}

/** Prévision à préparer (dans l'ordre rendu par le moteur). */
export interface PrevisionAPreparer {
  readonly lot: Lot;
  readonly horizon: Horizon;
}

/** Contexte de prévision : octets opaques (postcard) à diffuser aux Workers de prévision. */
export interface ContextePrevision {
  readonly octets: Uint8Array;
  readonly empreinte: string;
  /** Nombre de membres de l'ensemble (`VueJoueur.conseillers.membres`) ; 0 si l'ensemble est vide. */
  readonly membres: number;
}

/** Texte de la file parlementaire. */
export interface TexteParlement {
  readonly numero: number;
  readonly lot: Lot;
  readonly etape: "Depose";
  readonly depose_a: number;
}

export interface EtudeEnCours {
  readonly question: string;
  readonly rang: number;
  readonly mois_lancement: number;
  readonly mois_rendu: number;
}

export interface EtudeRendue {
  readonly question: string;
  readonly rang: number;
  readonly mois_rendu: number;
  readonly signal: readonly { readonly id: string; readonly valeur: number }[];
  readonly precision: number;
}

/** Valeur publiée et son mois de publication. */
export interface Millesime {
  readonly valeur: number;
  readonly publie_a: number;
}

/** Publication d'une variable pour un trimestre : première publication et publication révisée. */
export interface Publication {
  readonly variable: string;
  readonly trimestre: TrimestreCivil;
  readonly y1: Millesime | null;
  readonly y2: Millesime | null;
}

/** Bande que les conseillers prévoyaient pour un trimestre publié (ADR 0003-A7, point 2). */
export interface BandePrevue {
  readonly mediane: number;
  readonly bas: number;
  readonly haut: number;
}

/** Position du publié en vigueur par rapport à la bande prévue (bornes incluses dans `dans`). */
export type PositionPublie = "dans" | "au_dessus" | "au_dessous";

/** Publication de la partie, avec la bande que les conseillers prévoyaient et la position du publié en vigueur
 * (ADR 0003-A7, point 2 ; `null` sans bande). */
export interface PublicationPubliee extends Publication {
  readonly prevu: BandePrevue | null;
  readonly position: PositionPublie | null;
}

/** Variation « depuis le lancement » (ADR 0003-A7, point 1) : une seule définition, rendue par le moteur. */
export interface VariationDepuisLancement {
  readonly id: string;
  readonly unite: string;
  readonly reference: { readonly valeur: number; readonly trimestre: TrimestreCivil };
  readonly derniere: {
    readonly valeur: number;
    readonly trimestre: TrimestreCivil;
    readonly mois_publication: number;
  } | null;
  readonly variation: number | null;
}

/** Lot préparé (ADR 0003-A7, point 7) : un sens d'un texte préparé, « en vigueur ± delta ». */
export interface LotPrepare {
  readonly texte: string;
  readonly sens: "baisse" | "hausse";
  readonly lot: Lot;
}

/** Étiquette d'un levier exposé (ADR 0003-A4b, point 19). */
export type EtiquetteLevier = "valide" | "calibre_non_valide" | "effet_mecanique" | "simplification_de_jeu";

/** Levier exposé (ADR 0003-A4b, point 19) : un levier fermé est absent de la liste. */
export interface LevierExpose {
  readonly id: string;
  readonly parametres: readonly string[];
  readonly etiquette: EtiquetteLevier;
}

/** Estimation provisoire affichée au `n`-ième mois du trimestre. */
export interface EstimationProvisoire {
  readonly variable: string;
  readonly trimestre: TrimestreCivil;
  readonly n: number;
  readonly valeur: number;
}

/** Vue du joueur : lecture publique (ne dépend pas du monde caché), seule entrée des robots. */
export interface VueJoueur {
  readonly mois: number;
  /** Mois de jeu `mois + 1`. */
  readonly date: DateMois;
  readonly trimestre: TrimestreCivil;
  readonly rang_dans_trimestre: number;
  readonly mois_de_resultats: boolean;
  readonly graine: string;
  readonly terminee: boolean;
  readonly legislation: readonly { readonly id: string; readonly unite: string; readonly valeur: number }[];
  readonly ressources: { readonly [R in Ressource]: number };
  readonly parlement: { readonly textes: readonly TexteParlement[] };
  readonly etudes: { readonly en_cours: readonly EtudeEnCours[]; readonly rendues: readonly EtudeRendue[] };
  readonly publications: {
    readonly historique_initial: readonly Publication[];
    readonly publiees: readonly PublicationPubliee[];
    readonly provisoires: readonly EstimationProvisoire[];
    readonly depuis_lancement: readonly VariationDepuisLancement[];
  };
  readonly conseillers: { readonly membres: number; readonly revision: number };
  readonly agregat_national: AgregatNational;
  /** Leviers exposés (A4b, point 19) ; `null` si le paquet n'a pas de clé `leviers` (aucune liste, aucun filtre). */
  readonly leviers: readonly LevierExpose[] | null;
  /** Le journal contient une commande `FixerParametreLegal` (partie de banc). */
  readonly banc: boolean;
  readonly textes_prepares: readonly LotPrepare[];
}

/** Révélation du monde caché (après `Terminer` seulement). */
export interface Revelation {
  readonly parametres: readonly {
    readonly id: string;
    readonly unite: string;
    readonly theta: number;
    readonly z: number;
    readonly quantile_dans_loi_des_conseillers: number | null;
  }[];
  readonly erreurs_de_prevision: readonly unknown[];
}

/** Écart réel au statu quo (même graine, aucune commande), après `Terminer` seulement. */
export interface EcartStatuQuo {
  readonly mois: number;
  readonly recettes_ir_partie_euros: number | null;
  readonly recettes_ir_statu_quo_euros: number | null;
  readonly ecart_recettes_ir_euros: number | null;
}

/** Résultat du banc mathématique (A4a, point 7). */
export type BancMath = BancLibm;
