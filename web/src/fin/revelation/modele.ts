// Modèle pur de la révélation en temps successifs (docs/ux/j1-parcours.md §4.14, étape 6 ; maquettes 20 et 40 ;
// docs/experience/retours-par-decision.md A7 ; ADR 0003-A7, point 6).
//
// Le modèle ne fait que choisir et mettre en forme ce que le moteur a rendu : le paramètre qui a le plus pesé, la
// prévision la plus éloignée et le quart viennent de la révélation, triés par le moteur. Le seul calcul est celui de
// la mise en page de l'axe (positions entre 0 et 1), comme la longueur d'une barre. Même entrée, même modèle.

import { t } from "../../i18n/t";
import type { TrimestreCivil } from "../../moteur/types";
import {
  type Calendrier,
  ecrireMoisAnnee,
  ecrireSelonUnite,
  ecrireTrimestre,
  indiceVariante,
  nomDuMois,
  moisDuJeu,
} from "../../ux/format";
import type { TextesJeu } from "../../ux/textes";
import type { DepuisLancement, ErreurDePrevision, ParametreDeterminant, Quart, RevelationA7 } from "../types-attendus";
import { libelleVariable } from "../variables";

/** Fin de la partie : terme (mois 12) ou crise (défaite K1, au mois indiqué). */
export type FinDePartie = { readonly nature: "terme" } | { readonly nature: "crise"; readonly mois: number };

/** Trait de la ministre : il choisit sa réplique de clôture, il n'est jamais affiché. */
export type Trait = "prudente" | "volontariste";

export interface EntreeRevelation {
  readonly revelation: RevelationA7;
  /** `VueJoueur.publications.depuis_lancement` (A7, point 1) : unités des variables. */
  readonly depuisLancement: readonly DepuisLancement[];
  readonly calendrier: Calendrier;
  readonly graine: string;
  /** Longueur du journal des commandes (choix de variante, j1-carte-de-fin.md §6.2). */
  readonly commandes: number;
  readonly fin: FinDePartie;
  /** Trait de la ministre (ou de qui lui a succédé) ; `null` : pas de réplique de clôture. */
  readonly trait: Trait | null;
}

/** Un point de l'axe, entre 0 et 1 ; `rangee` sépare visuellement des points voisins (0, 1 ou 2). */
export interface PointAxe {
  readonly x: number;
  readonly rangee: number;
}

export interface ModeleAxe {
  readonly points: readonly PointAxe[];
  readonly mediane: number;
  readonly bas: number | null;
  readonly haut: number | null;
  readonly limites: readonly number[];
  readonly valeur: number;
}

export interface ModeleParametre {
  readonly id: string;
  readonly libelle: string;
  readonly quart: Quart;
  /** « quart haut », en mots (textes.rejeu.quart.*). */
  readonly quartMots: string;
  readonly texteValeur: string;
  readonly texteConseillers: string;
  readonly texteQuart: string;
  readonly texteLegendePoints: string;
  /** Les avis un par un, mis en forme, dans l'ordre des membres (vide sans D9). */
  readonly avis: readonly string[];
  readonly axe: ModeleAxe;
}

export interface ModeleErreur {
  readonly prevision: string;
  readonly prevu: string;
  readonly publie: string;
  /** « hors de la bande prévue, au-dessous » ; `null` sans la position du moteur (D9). */
  readonly position: string | null;
}

export interface ModeleRevelation {
  /** « Votre plus gros écart : … » ; `null` sans erreur de prévision. */
  readonly ecart: string | null;
  readonly parametres: readonly ModeleParametre[];
  readonly manque: ModeleErreur | null;
  readonly autres: readonly ModeleErreur[];
  /** Crochet de rejeu (`textes.rejeu.crochet.*`) ; `null` sans paramètre déterminant. */
  readonly crochet: string | null;
  /** Réplique de clôture (`textes.voix_ministre.cloture.*`) ; `null` sans trait. */
  readonly cloture: string | null;
}

const MARGE_AXE = 0.06;

/** Positions de l'axe : domaine de toutes les valeurs montrées, avec une marge ; aucune valeur n'est déduite. */
export function modeleAxe(p: ParametreDeterminant): ModeleAxe {
  const valeurs = [p.theta, p.mediane_conseillers, ...(p.membres ?? [])];
  if (p.bas !== undefined) valeurs.push(p.bas);
  if (p.haut !== undefined) valeurs.push(p.haut);
  if (p.limites_quarts) valeurs.push(...p.limites_quarts);
  let min = Math.min(...valeurs);
  let max = Math.max(...valeurs);
  if (max === min) {
    min -= 1;
    max += 1;
  }
  const marge = (max - min) * MARGE_AXE;
  const a = min - marge;
  const etendue = max + marge - a;
  const x = (v: number): number => (v - a) / etendue;
  return {
    points: (p.membres ?? []).map((v, i) => ({ x: x(v), rangee: i % 3 })),
    mediane: x(p.mediane_conseillers),
    bas: p.bas === undefined ? null : x(p.bas),
    haut: p.haut === undefined ? null : x(p.haut),
    limites: (p.limites_quarts ?? []).map(x),
    valeur: x(p.theta),
  };
}

function quartEnMots(textes: TextesJeu, q: Quart): string {
  return textes.fragment(`textes.rejeu.quart.${q}`);
}

function modeleParametre(p: ParametreDeterminant, textes: TextesJeu): ModeleParametre {
  const v = (x: number): string => ecrireSelonUnite(x, p.unite);
  const quartMots = quartEnMots(textes, p.quart);
  const avis = (p.membres ?? []).map(v);
  return {
    id: p.id,
    libelle: textes.parametre(p.id),
    quart: p.quart,
    quartMots,
    texteValeur: t("revelation.temps1.valeur", { theta: v(p.theta) }),
    texteConseillers:
      p.bas !== undefined && p.haut !== undefined
        ? t("revelation.temps1.conseillers", { mediane: v(p.mediane_conseillers), bas: v(p.bas), haut: v(p.haut) })
        : t("revelation.temps1.conseillers_mediane", { mediane: v(p.mediane_conseillers) }),
    texteQuart: t("revelation.temps1.quart", { quart: quartMots }),
    texteLegendePoints:
      avis.length > 0 ? t("revelation.temps1.points", { n: avis.length }) : t("revelation.temps1.sans_points"),
    avis,
    axe: modeleAxe(p),
  };
}

function uniteDe(variable: string, e: ErreurDePrevision, depuis: readonly DepuisLancement[]): string | undefined {
  return e.unite ?? depuis.find((d) => d.id === variable)?.unite;
}

function texteTrimestre(tr: TrimestreCivil): string {
  return ecrireTrimestre(tr);
}

function modeleErreur(e: ErreurDePrevision, entree: EntreeRevelation): ModeleErreur {
  const unite = uniteDe(e.variable, e, entree.depuisLancement);
  const v = (x: number): string => ecrireSelonUnite(x, unite, true);
  const variable = libelleVariable(e.variable);
  const trimestre = texteTrimestre(e.trimestre);
  const prevision =
    e.mois_prevision === undefined
      ? t("revelation.temps2.prevision", { variable, trimestre })
      : t("revelation.temps2.prevision_datee", {
          variable,
          trimestre,
          mois: nomDuMois(moisDuJeu(e.mois_prevision, entree.calendrier).mois),
        });
  return {
    prevision,
    prevu: t("revelation.temps2.prevu", { mediane: v(e.mediane), bas: v(e.bas), haut: v(e.haut) }),
    publie: v(e.publie),
    position: e.position === undefined ? null : texteposition(e.position),
  };
}

function texteposition(p: "dans" | "au_dessus" | "au_dessous"): string {
  switch (p) {
    case "dans":
      return t("publication.position.dans");
    case "au_dessus":
      return t("publication.position.au_dessus");
    case "au_dessous":
      return t("publication.position.au_dessous");
  }
}

/** Variantes écrites d'un fragment, dans l'ordre des suffixes donnés ; on garde celles qui existent. */
function variantes(textes: TextesJeu, cles: readonly string[]): string[] {
  return cles.filter((c) => textes.existe(c));
}

function choisir(textes: TextesJeu, cles: readonly string[], entree: EntreeRevelation): string | null {
  const ecrites = variantes(textes, cles);
  if (ecrites.length === 0) return null;
  return ecrites[indiceVariante(entree.graine, entree.commandes, ecrites.length)] ?? null;
}

export function modeleRevelation(entree: EntreeRevelation, textes: TextesJeu): ModeleRevelation {
  const r = entree.revelation;
  const premiere = r.erreurs_de_prevision[0];
  const parametres = r.parametres_determinants.slice(0, 3).map((p) => modeleParametre(p, textes));
  const premier = r.parametres_determinants[0];
  const crise = entree.fin.nature === "crise" ? entree.fin : null;
  const moisFin = crise === null ? null : ecrireMoisAnnee(crise.mois, entree.calendrier);

  let crochet: string | null = null;
  if (premier !== undefined) {
    const base = "textes.rejeu.crochet";
    const cle = choisir(
      textes,
      crise === null ? [`${base}.a`, `${base}.b`] : [`${base}.crise_a`, `${base}.crise_b`],
      entree,
    );
    if (cle !== null) {
      crochet = textes.fragment(cle, {
        parametre: textes.parametre(premier.id),
        quart: premier.quart,
        ...(moisFin === null ? {} : { mois_fin: moisFin }),
      });
    }
  }

  let cloture: string | null = null;
  if (entree.trait !== null) {
    const base = "textes.voix_ministre.cloture";
    const familles = crise === null ? ["terme", "terme_b"] : ["crise", "crise_b"];
    const cle = choisir(
      textes,
      familles.map((f) => `${base}.${f}.${entree.trait ?? ""}`),
      entree,
    );
    if (cle !== null) cloture = textes.fragment(cle, moisFin === null ? {} : { mois_fin: moisFin });
  }

  return {
    ecart:
      premiere === undefined
        ? null
        : t("revelation.temps1.ecart", {
            variable: libelleVariable(premiere.variable),
            trimestre: texteTrimestre(premiere.trimestre),
          }),
    parametres,
    manque: premiere === undefined ? null : modeleErreur(premiere, entree),
    autres: r.erreurs_de_prevision.slice(1).map((e) => modeleErreur(e, entree)),
    crochet,
    cloture,
  };
}
