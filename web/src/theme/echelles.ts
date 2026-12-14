// Échelles de couleur des calques (docs/ux/palette.md). Deux échelles, toutes deux à 7 classes et à domaine fixe
// fourni par le calque : jamais recalculées sur les valeurs affichées. Fonctions pures, sans état.
//  - séquentielle (ocre, clair vers sombre) pour les niveaux : luminance strictement décroissante ;
//  - divergente (violet, neutre, ambre) pour les variations centrées sur zéro : arêtes symétriques en luminance,
//    hausse et baisse de même poids visuel, aucune des deux teintes ne signifie « bien » ou « mal ».

export const NB_CLASSES = 7;

export const SEQUENTIELLE = ["#fbedd5", "#e9cd9d", "#d6ad68", "#ba8d37", "#976b03", "#724e00", "#483000"] as const;

/** Ordre : de la baisse la plus forte (violet sombre) à la hausse la plus forte (ambre sombre), centre neutre au rang 3. */
export const DIVERGENTE = ["#4c276e", "#825ea9", "#b5a0cf", "#eeeeee", "#c2a678", "#966800", "#5d3200"] as const;

export const CENTRE_DIVERGENTE = 3;

export interface Domaine {
  readonly min: number;
  readonly max: number;
}

function verifierDomaine(d: Domaine): void {
  if (!Number.isFinite(d.min) || !Number.isFinite(d.max) || d.max <= d.min) {
    throw new RangeError(`domaine invalide : [${String(d.min)}, ${String(d.max)}]`);
  }
}

/** Rang de classe (0 à 6) d'une valeur sur le domaine fixe, valeurs hors domaine ramenées aux classes extrêmes ; null si non finie. */
export function classeSequentielle(v: number, domaine: Domaine): number | null {
  verifierDomaine(domaine);
  if (!Number.isFinite(v)) return null;
  const largeur = (domaine.max - domaine.min) / NB_CLASSES;
  let rang = 0;
  for (let i = 1; i < NB_CLASSES; i++) if (v >= domaine.min + largeur * i) rang = i;
  return rang;
}

/**
 * Rang de classe (0 à 6) d'une variation sur [-demiLargeur, +demiLargeur] : classe centrale pour |v| < demiLargeur/7,
 * puis trois classes de chaque côté. classeDivergente(-v) = 6 - classeDivergente(v) pour tout v.
 */
export function classeDivergente(v: number, demiLargeur: number): number | null {
  if (!Number.isFinite(demiLargeur) || demiLargeur <= 0) throw new RangeError(`demi-largeur invalide : ${String(demiLargeur)}`);
  if (!Number.isFinite(v)) return null;
  const a = v < 0 ? -v : v;
  const pas = demiLargeur / NB_CLASSES;
  let bande = 0;
  if (a >= pas) bande = 1;
  if (a >= 3 * pas) bande = 2;
  if (a >= 5 * pas) bande = 3;
  return v < 0 ? CENTRE_DIVERGENTE - bande : CENTRE_DIVERGENTE + bande;
}

/** Bornes (NB_CLASSES + 1 valeurs) des classes séquentielles, pour la légende. */
export function bornesSequentielle(domaine: Domaine): number[] {
  verifierDomaine(domaine);
  const largeur = (domaine.max - domaine.min) / NB_CLASSES;
  return Array.from({ length: NB_CLASSES + 1 }, (_, i) => (i === NB_CLASSES ? domaine.max : domaine.min + largeur * i));
}

/** Bornes (NB_CLASSES + 1 valeurs) des classes divergentes, pour la légende. */
export function bornesDivergente(demiLargeur: number): number[] {
  const pas = demiLargeur / NB_CLASSES;
  return [-7, -5, -3, -1, 1, 3, 5, 7].map((k) => k * pas);
}

export const couleurSequentielle = (v: number, domaine: Domaine): string | null => {
  const r = classeSequentielle(v, domaine);
  return r === null ? null : (SEQUENTIELLE[r] ?? null);
};

export const couleurDivergente = (v: number, demiLargeur: number): string | null => {
  const r = classeDivergente(v, demiLargeur);
  return r === null ? null : (DIVERGENTE[r] ?? null);
};
