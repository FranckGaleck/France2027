// Modèles d'affichage de l'atelier, tirés des réponses du moteur sans rien calculer : lignes de l'effet mécanique,
// termes du bandeau de coût (partiel avant la prévision, complet ensuite). Chaque chiffre a son état
// (`chiffre.ts`) : un chiffre mécanique porte toujours l'étiquette R2, la même à la hausse et à la baisse.

import type { CleInterface } from "../i18n/t";
import type { Immediat, Prix, SeriePrevision } from "../moteur/client";
import type { Chiffre, ChiffreMecanique } from "./chiffre";
import { mecanique } from "./chiffre";

export interface LigneEffet {
  readonly libelle: CleInterface;
  readonly chiffre: ChiffreMecanique;
}

/** Lignes « Ce que change le texte, tout de suite » ; vide si le moteur refuse le brouillon. */
export function lignesEffet(immediat: Immediat): LigneEffet[] {
  const e = immediat.effet_mecanique;
  if (e === null) return [];
  return [
    { libelle: "atelier.effet.recettes", chiffre: mecanique(e.variation_recettes_euros, "euros", true) },
    { libelle: "atelier.effet.gagnants", chiffre: mecanique(e.foyers_gagnants, "foyers") },
    { libelle: "atelier.effet.perdants", chiffre: mecanique(e.foyers_perdants, "foyers") },
  ];
}

export type ContenuTerme =
  | { readonly nature: "texte"; readonly cle: CleInterface; readonly args: Readonly<Record<string, string | number>> }
  | { readonly nature: "chiffre"; readonly chiffre: Chiffre };

export interface TermeBandeau {
  readonly libelle: CleInterface;
  readonly contenu: ContenuTerme;
}

/**
 * Termes du bandeau. `prix` : le prix complet du moteur (`complet: true`) s'il est connu pour la version affichée,
 * sinon le prix immédiat (partiel). Le capital politique n'apparaît en total qu'avec le prix complet. `attente` : le
 * moteur ne chiffre le prix complet qu'au mois de dépôt (nom du mois), écrit à la place de « après la prévision ».
 */
export function termesBandeau(prix: Prix, immediat: Immediat | null, attente: { readonly mois: string } | null = null): TermeBandeau[] {
  const capital: ContenuTerme = prix.complet
    ? {
        nature: "texte",
        cle: "atelier.bandeau.capital_complet",
        args: { total: prix.capital_politique.total, rejet: prix.capital_politique.rejet_prevu ?? 0 },
      }
    : attente !== null
      ? { nature: "texte", cle: "atelier.bandeau.capital_attente", args: { base: prix.capital_politique.base, mois: attente.mois } }
      : { nature: "texte", cle: "atelier.bandeau.capital_partiel", args: { base: prix.capital_politique.base } };
  const termes: TermeBandeau[] = [
    { libelle: "atelier.bandeau.capital", contenu: capital },
    {
      libelle: "atelier.bandeau.capacite",
      contenu: { nature: "texte", cle: "atelier.bandeau.capacite_valeur", args: { n: prix.capacite.points } },
    },
    {
      libelle: "atelier.bandeau.places",
      contenu: { nature: "texte", cle: "atelier.bandeau.places_valeur", args: { n: prix.places.nombre } },
    },
  ];
  const effet = immediat?.effet_mecanique ?? null;
  if (effet !== null) {
    termes.push({
      libelle: "atelier.bandeau.solde",
      contenu: { nature: "chiffre", chiffre: mecanique(effet.variation_recettes_euros, "euros", true) },
    });
  }
  return termes;
}

/** Chiffre d'un point de prévision : mécanique si la série l'est (bande nulle par nature), prévu avec bande sinon. */
export function chiffreSerie(serie: SeriePrevision, indice: number): Chiffre | null {
  const p = serie.points[indice];
  if (p === undefined) return null;
  const unite = serie.unite === "euros" ? "euros" : "part";
  if (serie.nature === "mecanique_avant_comportements") return mecanique(p.mediane, unite, true);
  return { etat: "prevu", mediane: p.mediane, bas: p.bas, haut: p.haut, unite, signe: true };
}

/** Vrai si toutes les bandes de la série sont de largeur nulle (ensemble dégénéré, j1-chiffres.md §4.4). */
export function serieDegeneree(serie: SeriePrevision): boolean {
  return serie.points.every((p) => p.bas === p.haut);
}

