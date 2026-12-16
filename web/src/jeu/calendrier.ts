// Mois de dépôt des textes de la démo, lus dans `params/jeu/calendrier.yaml` (aucune date écrite dans web/) :
// session extraordinaire de juillet pour le texte rectificatif, mois de dépôt du texte budgétaire.
//
// Repli d'interface (docs/ux/j1-parcours.md §8.1, D2 et D5) : tant que le moteur ne rend ni l'agenda ni le mois où
// un dépôt est possible, l'écran compare le mois civil de la vue à ces paramètres pour montrer ou cacher
// « Déposer ». Le moteur du J0 n'en fait pas un refus : c'est une règle d'affichage, notée dans le rapport.

import calendrierBrut from "../../../params/jeu/calendrier.yaml?raw";
import type { IdTexte } from "./leviers";

/** Valeur `centrale` de chaque paramètre entier du fichier (format de `schemas/parametre.schema.json`). */
export function lireCalendrier(texte: string): ReadonlyMap<string, number> {
  const valeurs = new Map<string, number>();
  let id: string | null = null;
  for (const ligne of texte.split("\n")) {
    const debut = /^- id: (\S+)/.exec(ligne);
    if (debut?.[1] !== undefined) {
      id = debut[1];
      continue;
    }
    const centrale = /^ {2}centrale: (-?\d+)\s*$/.exec(ligne);
    if (centrale?.[1] !== undefined && id !== null) valeurs.set(id, Number(centrale[1]));
  }
  return valeurs;
}

const CALENDRIER = lireCalendrier(calendrierBrut);

function mois(id: string): number {
  const v = CALENDRIER.get(id);
  if (v === undefined) throw new Error(`paramètre de calendrier absent : ${id}`);
  return v;
}

/** Mois civil de la session extraordinaire (texte de juillet). */
export const MOIS_SESSION_EXTRAORDINAIRE = mois("jeu.calendrier.mois_session_extraordinaire");

/** Mois civil où chaque texte de la démo peut être déposé. */
export const MOIS_DEPOT: Readonly<Record<IdTexte, number>> = {
  juillet: MOIS_SESSION_EXTRAORDINAIRE,
  budget: mois("jeu.calendrier.texte_budgetaire_mois_depot"),
};
