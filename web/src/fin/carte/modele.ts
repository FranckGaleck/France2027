// Modèle de la carte de fin partageable (A1 ; docs/ux/j1-carte-de-fin.md ; ADR 0010, point 2.1).
//
// `modeleCarte(entree)` est pure : textes déjà résolus, nombres déjà mis en forme, code de partie. Même partie, même
// modèle, au caractère près. Les entrées forment une LISTE FERMÉE (ADR 0010, point 2.2) : publications publiées
// (`depuis_lancement`), faits publics, nombre de commandes au journal, graine, code de partie, fragments. Ni la
// révélation, ni l'écart à la France tendancielle, ni la famille, ni la voie, ni les mesures : ce module n'importe rien
// de la révélation (test `regle-entrees.test.ts`).

import { t } from "../../i18n/t";
import { type Calendrier, capitale, ecrireMoisAnnee, ecrireNombre, ecrireSigne, ecrireTrimestre, indiceVariante, moisDuJeu, nomDuMois } from "../../ux/format";
import type { DepuisLancement, FaitPublic } from "../types-attendus";
import { type FaitCarte, faitsMarquants, faitsTypes, parPriorite, SORT_DU_BUDGET, type TypeFaitCarte } from "./faits";

/** `BILAN_V1` (j1-perimetre-demo.md §12.2 ; DATA_CONTRACTS.md, « Bilan annoncé ») : ordre de la grille 2 × 2. */
export const BILAN_V1 = ["pib.croissance_annuelle", "chomage.taux", "prix.inflation", "apu.dette_part_pib"] as const;

export type FormatCarte = "carre" | "vertical";

/**
 * Fragments de la carte (`content/textes/fin_carte.yaml`, à écrire par narrative-designer). Chaque méthode rend les
 * variantes écrites, déjà remplies avec les valeurs du fait ; une liste vide veut dire « pas de fragment ».
 */
export interface FragmentsFinCarte {
  /** Libellé d'un événement (45 caractères) et son libellé court (30). */
  evenement(f: FaitCarte): { readonly long: string; readonly court: string } | null;
  /** Forme courte d'assemblage de l'accroche (30 caractères, sans majuscule). */
  assemblage(f: FaitCarte): string | null;
  /** Accroche combinée des deux faits de plus haute priorité. */
  combinaison(a: FaitCarte, b: FaitCarte): readonly string[];
  /** Accroches de défaite, d'année calme. */
  defaite(): readonly string[];
  calme(): readonly string[];
  /** Variante courte (40 caractères) d'une accroche, pour le repli de mise en page. */
  court(accroche: string): string | null;
}

export interface EntreeCarte {
  readonly depuisLancement: readonly DepuisLancement[];
  readonly faits: readonly FaitPublic[];
  /** Longueur du journal des commandes (choix de variante, §6.2). */
  readonly commandes: number;
  readonly graine: string;
  /** Code de partie canonique (`web/src/partage/code.ts`, J1-DIF-2) ; `null` tant qu'il n'existe pas. */
  readonly code: string | null;
  /** Domaine affiché dans « Rejouez ce monde » (constante du build) ; `null` : code seul. */
  readonly domaine: string | null;
  /** Nom du studio (jamais celui de l'humain) ; `null` : pas de signature. */
  readonly studio: string | null;
  readonly calendrier: Calendrier;
  /** Dernier mois de la démo (indice), pour l'en-tête « juin 2027 → mai 2028 ». */
  readonly indiceDernierMois: number;
  /** Mois de la défaite K1 (indice), ou `null` : mois 12 atteint. */
  readonly moisDefaite: number | null;
  readonly fragments: FragmentsFinCarte;
}

export interface IndicateurCarte {
  readonly id: string;
  readonly libelle: string;
  /** « 0,8 » ; `null` : non publié à cette date. */
  readonly valeur: string | null;
  readonly unite: string;
  /** « ▼ −0,4 point en un an » ; `null` si non publié. */
  readonly variation: string | null;
}

export interface EvenementCarte {
  readonly mois: string;
  readonly libelle: string;
  readonly court: string;
}

export interface ModeleCarte {
  readonly titreJeu: string;
  readonly contexte: string;
  readonly accroche: string;
  /** Repli de l'accroche (40 caractères), si le fragment en a un. */
  readonly accrocheCourte: string | null;
  readonly teteBilan: string;
  /** « non publié à cette date », à la place d'une valeur absente. */
  readonly nonPublie: string;
  readonly indicateurs: readonly IndicateurCarte[];
  readonly evenements: readonly EvenementCarte[];
  /** Ligne fixe sous les événements (« Aucun autre événement marquant… », « Partie arrêtée avant… »), ou `null`. */
  readonly ligneFixe: string | null;
  /** « Rejouez ce monde : … » ; `null` sans code de partie. */
  readonly rejouer: string | null;
  readonly code: string | null;
  readonly mention: string;
  readonly studio: string | null;
  readonly alt: string;
  readonly altCourt: string;
}

const FLECHE_HAUSSE = "▲";
const FLECHE_BAISSE = "▼";

function libelleIndicateur(id: string): { libelle: string; unite: string; long: string; uniteAlt: string } {
  switch (id) {
    case "pib.croissance_annuelle":
      return { libelle: t("fin_demo.indicateur.croissance"), unite: t("fin_demo.indicateur.croissance_unite"), long: t("fin_demo.alt.libelle_croissance"), uniteAlt: "%" };
    case "chomage.taux":
      return { libelle: t("fin_demo.indicateur.chomage"), unite: t("fin_demo.indicateur.pourcent"), long: t("fin_demo.alt.libelle_chomage"), uniteAlt: "%" };
    case "prix.inflation":
      return { libelle: t("fin_demo.indicateur.inflation"), unite: t("fin_demo.indicateur.pourcent"), long: t("fin_demo.alt.libelle_inflation"), uniteAlt: "%" };
    default:
      return { libelle: t("fin_demo.indicateur.dette"), unite: t("fin_demo.indicateur.dette_unite"), long: t("fin_demo.alt.libelle_dette"), uniteAlt: `% ${t("fin_demo.alt.unite_dette")}` };
  }
}

/** Variation en points (une `part` × 100), une décimale, signe écrit ; flèche en couleur de texte. */
function variationPoints(v: number): { texte: string; fleche: string; mots: string } {
  const points = v * 100;
  const signe = ecrireSigne(points, 1);
  const nul = !/[+−]/.test(signe);
  const fleche = nul ? "" : points > 0 ? FLECHE_HAUSSE : FLECHE_BAISSE;
  const mots = nul
    ? t("fin_demo.alt.sans_variation")
    : points > 0
      ? t("fin_demo.alt.plus", { n: ecrireNombre(points, 1) })
      : t("fin_demo.alt.moins", { n: ecrireNombre(-points, 1) });
  return { texte: signe, fleche, mots };
}

function choisir(liste: readonly string[], e: EntreeCarte): string | null {
  if (liste.length === 0) return null;
  return liste[indiceVariante(e.graine, e.commandes, liste.length)] ?? null;
}

/** Accroche (§6.1) : défaite, combinaison, assemblage, puis année calme. */
export function accrocheDe(e: EntreeCarte): string {
  const types = faitsTypes(e.faits).sort(parPriorite);
  const f = e.fragments;
  const premier = types[0];
  const second = types[1];
  if (types.some((x) => x.type === "defaite_k1")) {
    const d = choisir(f.defaite(), e);
    if (d !== null) return d;
  }
  if (premier !== undefined && premier.priorite >= 60) {
    if (second !== undefined) {
      const c = choisir(f.combinaison(premier, second), e);
      if (c !== null) return c;
    }
    const a = f.assemblage(premier);
    if (a !== null) {
      const b = second === undefined ? null : f.assemblage(second);
      const assemble = b !== null && a.length + 2 + b.length <= 60 ? `${a}, ${b}` : a;
      return capitale(assemble);
    }
  }
  // Accroches tirées des variations (§6.3) : en attente des seuils de game-designer-equilibrage.
  return choisir(f.calme(), e) ?? "";
}

export function modeleCarte(e: EntreeCarte): ModeleCarte {
  const jeu = t("jeu.nom");
  const debut = ecrireMoisAnnee(0, e.calendrier);
  const fin = ecrireMoisAnnee(e.indiceDernierMois, e.calendrier);
  const moisDefaite = e.moisDefaite === null ? null : ecrireMoisAnnee(e.moisDefaite, e.calendrier);
  const contexte =
    moisDefaite === null ? t("fin_demo.image.contexte_mois_12", { debut, fin }) : t("fin_demo.image.contexte_defaite", { mois: moisDefaite });

  // Bilan : valeurs publiées de BILAN_V1, dates du premier indicateur publié.
  const indicateurs: IndicateurCarte[] = [];
  const morceauxAlt: string[] = [];
  let derniere: DepuisLancement["derniere"] = null;
  let reference: DepuisLancement["reference"] | null = null;
  for (const id of BILAN_V1) {
    const d = e.depuisLancement.find((x) => x.id === id);
    const l = libelleIndicateur(id);
    if (d?.derniere == null) {
      indicateurs.push({ id, libelle: l.libelle, valeur: null, unite: l.unite, variation: null });
      morceauxAlt.push(t("fin_demo.alt.indicateur_non_publie", { libelle: l.long }));
      continue;
    }
    derniere ??= d.derniere;
    reference ??= d.reference;
    const valeur = ecrireNombre(d.derniere.valeur * 100, 1);
    const v = d.variation === null ? null : variationPoints(d.variation);
    indicateurs.push({
      id,
      libelle: l.libelle,
      valeur,
      unite: l.unite,
      variation: v === null ? null : t("fin_demo.image.variation", { fleche: v.fleche, variation: v.texte }).trim(),
    });
    morceauxAlt.push(
      t("fin_demo.alt.indicateur", { libelle: l.long, valeur: `${valeur} ${l.uniteAlt}`, variation: v?.mots ?? t("fin_demo.alt.sans_variation") }),
    );
  }
  const teteBilan =
    derniere !== null && reference !== null
      ? t("fin_demo.image.tete_bilan", {
          trimestre: ecrireTrimestre(derniere.trimestre, true),
          reference: ecrireTrimestre(reference.trimestre, true),
        })
      : t("fin_demo.image.non_publie");

  // Événements (§5.2).
  const retenus = faitsMarquants(e.faits);
  const evenements: EvenementCarte[] = [];
  for (const f of retenus) {
    const lib = e.fragments.evenement(f);
    if (lib === null) continue;
    evenements.push({ mois: capitale(nomDuMois(moisDuJeu(f.fait.mois, e.calendrier).mois)), libelle: lib.long, court: lib.court });
  }
  const typesRetenus = new Set<TypeFaitCarte>(retenus.map((f) => f.type));
  const sortDuBudget = SORT_DU_BUDGET.some((s) => typesRetenus.has(s));
  let ligneFixe: string | null = null;
  if (e.moisDefaite !== null && !sortDuBudget) ligneFixe = t("fin_demo.image.avant_budget");
  else if (evenements.length === 1) ligneFixe = t("fin_demo.image.aucun_autre");

  const accroche = accrocheDe(e);
  const rejouer =
    e.code === null
      ? null
      : e.domaine === null
        ? t("fin_demo.image.rejouer_code", { code: e.code })
        : t("fin_demo.image.rejouer", { domaine: e.domaine, code: e.code });

  const altDebut =
    moisDefaite === null ? t("fin_demo.alt.debut", { jeu, debut, fin }) : t("fin_demo.alt.debut_defaite", { jeu, mois: moisDefaite });
  const altBilan =
    derniere !== null && reference !== null
      ? t("fin_demo.alt.bilan", {
          trimestre: ecrireTrimestre(derniere.trimestre),
          reference: ecrireTrimestre(reference.trimestre),
          liste: morceauxAlt.join(" ; "),
        })
      : "";
  const altEvenements =
    evenements.length > 0
      ? t("fin_demo.alt.evenements", {
          liste: evenements.map((x) => t("fin_demo.alt.evenement", { mois: x.mois.toLocaleLowerCase("fr-FR"), libelle: x.libelle.toLocaleLowerCase("fr-FR") })).join(" ; "),
        })
      : "";
  const altCode = e.code === null ? "" : t("fin_demo.alt.code", { code: e.code });
  const alt = [altDebut, t("fin_demo.alt.accroche", { accroche }), altBilan, altEvenements, altCode, t("fin_demo.alt.mention")]
    .filter((x) => x !== "")
    .join(" ");
  const altCourt = [accroche, indicateurs.map((i) => (i.valeur === null ? `${i.libelle} ${t("fin_demo.image.non_publie")}` : `${i.libelle} ${i.valeur} ${i.unite}`)).join(" ; "), e.code ?? ""]
    .filter((x) => x !== "")
    .join(". ");

  return {
    titreJeu: jeu,
    contexte,
    accroche,
    accrocheCourte: e.fragments.court(accroche),
    teteBilan,
    nonPublie: t("fin_demo.image.non_publie"),
    indicateurs,
    evenements,
    ligneFixe,
    rejouer,
    code: e.code,
    mention: t("fin_demo.image.mention"),
    studio: e.studio,
    alt,
    altCourt,
  };
}

/** Texte prêt à coller (§7.3) : sans « fais mieux que moi », 280 caractères au plus. */
export function texteAColler(m: ModeleCarte, lien: string | null): string {
  if (lien !== null) return t("fin_demo.carte.texte_a_coller", { accroche: m.accroche, jeu: m.titreJeu, lien });
  return t("fin_demo.carte.texte_a_coller_code", { accroche: m.accroche, jeu: m.titreJeu, code: m.code ?? "" });
}

/** Nom du fichier : `budget-2028-<code>-<format>.png`, sans date réelle ni nom (§7.1). */
export function nomDeFichier(m: ModeleCarte, format: FormatCarte): string {
  return `budget-2028-${m.code ?? "carte"}-${format}.png`;
}
