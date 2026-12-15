// Textes et leviers proposés dans l'atelier.
//
// - Leviers : `VueJoueur.leviers` (ADR 0003-A4b, point 19) dès que le moteur les rend. Le moteur du J0 ne les rend
//   pas : repli de la tranche de test, le barème de l'impôt sur le revenu (ADR 0004, phase B, B4 : « atelier de loi
//   du barème »), seul levier dont le moteur calcule l'effet mécanique au J0 (FIS-001), affiché avec son biais connu
//   (condition R1 : barème exposé avec le biais du sommet affiché, `levier.biais.sommet_ir`). Ce repli ne porte que
//   des identifiants de paramètres légaux, aucune valeur ; il disparaît quand le moteur rend la liste.
// - Textes : la paire de juillet (`VueJoueur.textes_prepares`, ADR 0003-A7, point 7) n'est pas encore au paquet. Le
//   brouillon porte donc sur deux textes génériques, de même rang : le texte de la session de juillet (loi de
//   finances rectificative) et le budget 2028 (texte budgétaire). Le moteur dit, au dépôt, s'il les accepte ce mois-ci.

import type { NatureLot } from "../moteur/client";
import type { EtiquetteLevier, LevierExpose, VueEtendue } from "./vue-a-venir";

export interface LevierAtelier {
  readonly id: string;
  readonly parametres: readonly string[];
  readonly etiquette: EtiquetteLevier;
  /** Clé du texte de biais (`levier.biais.<id>`), ou `null`. */
  readonly biais: "sommet_ir" | null;
  /** Vrai si la liste vient du repli de la tranche de test, pas du moteur. */
  readonly provisoire: boolean;
}

const BAREME_IR: readonly string[] = [1, 2, 3, 4, 5].flatMap((k) => [
  `fiscal.ir.bareme.tranche_${String(k)}.seuil`,
  `fiscal.ir.bareme.tranche_${String(k)}.taux`,
]);

const REPLI_TRANCHE_B: readonly LevierAtelier[] = [
  { id: "bareme_ir", parametres: BAREME_IR, etiquette: "effet_mecanique", biais: "sommet_ir", provisoire: true },
];

export function leviersAtelier(vue: VueEtendue): readonly LevierAtelier[] {
  const leviers: readonly LevierExpose[] | undefined = vue.leviers;
  if (leviers === undefined) return REPLI_TRANCHE_B.filter((l) => l.parametres.every((p) => vue.legislation.some((x) => x.id === p)));
  return leviers.map((l) => ({
    id: l.id,
    parametres: l.parametres,
    etiquette: l.etiquette,
    biais: l.id === "bareme_ir" ? "sommet_ir" : null,
    provisoire: false,
  }));
}

export type IdTexte = "juillet" | "budget";

/** Textes que le joueur peut préparer, de même rang, dans cet ordre. */
export const TEXTES: readonly { readonly id: IdTexte; readonly nature: NatureLot }[] = [
  { id: "juillet", nature: "TexteRectificatif" },
  { id: "budget", nature: "TexteBudgetaire" },
];

export function natureTexte(id: IdTexte): NatureLot {
  return TEXTES.find((x) => x.id === id)?.nature ?? "TexteOrdinaire";
}
