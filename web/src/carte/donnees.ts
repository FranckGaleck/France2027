// Chargement et validation de carte.json et territoires.json (contrats : docs/DATA_CONTRACTS.md).
// Servis depuis data/jeu par Vite (publicDir). carte.json n'est lu que par l'interface (jamais par le moteur).

export interface PaysCarte {
  code: string;
  nom: string;
}

export interface Encart {
  id: string;
  nom: string;
  territoire: string;
  /** [x0, y0, x1, y1] en unités de carte. */
  cadre: readonly [number, number, number, number];
}

export interface Contour {
  cogRegion: string;
  nom: string;
  territoire: string;
  /** Anneaux à plat [x0, y0, x1, y1, …] en unités de carte, règle pair-impair. */
  anneaux: readonly (readonly number[])[];
}

export interface Territoire {
  id: string;
  nom: string;
  outreMer: boolean;
}

export interface CarteDonnees {
  grille: { rayon: number; colonnes: number; lignes: number; largeur: number; hauteur: number };
  pays: readonly PaysCarte[];
  /** Identifiants de territoires, dans l'ordre de territoires.json. */
  territoires: readonly Territoire[];
  casesPays: Int16Array;
  casesTerritoire: Int16Array;
  encarts: readonly Encart[];
  contours: readonly Contour[];
}

type Objet = Record<string, unknown>;

function objet(x: unknown, chemin: string): Objet {
  if (typeof x !== "object" || x === null || Array.isArray(x)) throw new Error(`${chemin} : objet attendu`);
  return x as Objet;
}

function liste(x: unknown, chemin: string): unknown[] {
  if (!Array.isArray(x)) throw new Error(`${chemin} : liste attendue`);
  return x as unknown[];
}

function texte(x: unknown, chemin: string): string {
  if (typeof x !== "string") throw new Error(`${chemin} : texte attendu`);
  return x;
}

function nombre(x: unknown, chemin: string): number {
  if (typeof x !== "number" || !Number.isFinite(x)) throw new Error(`${chemin} : nombre attendu`);
  return x;
}

function nombres(x: unknown, chemin: string): number[] {
  return liste(x, chemin).map((v, i) => nombre(v, `${chemin}[${String(i)}]`));
}

export function parserTerritoires(brut: unknown): Territoire[] {
  const racine = objet(brut, "territoires.json");
  if (racine["format"] !== "france2027.territoires") throw new Error("territoires.json : format inattendu");
  return liste(racine["territoires"], "territoires").map((t, i) => {
    const o = objet(t, `territoires[${String(i)}]`);
    return {
      id: texte(o["id"], "id"),
      nom: texte(o["nom"], "nom"),
      outreMer: o["outre_mer"] === true,
    };
  });
}

export function parserCarte(brut: unknown, territoires: readonly Territoire[]): CarteDonnees {
  const racine = objet(brut, "carte.json");
  if (racine["format"] !== "france2027.carte") throw new Error("carte.json : format inattendu");
  const g = objet(racine["grille"], "grille");
  const grille = {
    rayon: nombre(g["rayon"], "grille.rayon"),
    colonnes: nombre(g["colonnes"], "grille.colonnes"),
    lignes: nombre(g["lignes"], "grille.lignes"),
    largeur: nombre(g["largeur"], "grille.largeur"),
    hauteur: nombre(g["hauteur"], "grille.hauteur"),
  };
  const pays = liste(racine["pays"], "pays").map((p, i) => {
    const o = objet(p, `pays[${String(i)}]`);
    return { code: texte(o["code"], "code"), nom: texte(o["nom"], "nom") };
  });
  const ids = liste(racine["territoires"], "territoires").map((t) => texte(t, "territoires[]"));
  if (ids.length !== territoires.length || ids.some((id, i) => id !== territoires[i]?.id)) {
    throw new Error("carte.json et territoires.json ne portent pas les mêmes territoires, dans le même ordre");
  }
  const cases = objet(racine["cases"], "cases");
  const casesPays = Int16Array.from(nombres(cases["pays"], "cases.pays"));
  const casesTerritoire = Int16Array.from(nombres(cases["territoire"], "cases.territoire"));
  const taille = grille.colonnes * grille.lignes;
  if (casesPays.length !== taille || casesTerritoire.length !== taille) {
    throw new Error("carte.json : nombre de cases incohérent avec la grille");
  }
  const encarts = liste(racine["encarts"], "encarts").map((e, i): Encart => {
    const o = objet(e, `encarts[${String(i)}]`);
    const c = nombres(o["cadre"], "cadre");
    const [x0, y0, x1, y1] = c;
    if (x0 === undefined || y0 === undefined || x1 === undefined || y1 === undefined) throw new Error("cadre : 4 nombres attendus");
    return { id: texte(o["id"], "id"), nom: texte(o["nom"], "nom"), territoire: texte(o["territoire"], "territoire"), cadre: [x0, y0, x1, y1] };
  });
  const contours = liste(racine["contours"], "contours").map((c, i): Contour => {
    const o = objet(c, `contours[${String(i)}]`);
    return {
      cogRegion: texte(o["cog_region"], "cog_region"),
      nom: texte(o["nom"], "nom"),
      territoire: texte(o["territoire"], "territoire"),
      anneaux: liste(o["anneaux"], "anneaux").map((a) => nombres(a, "anneau")),
    };
  });
  return { grille, pays, territoires, casesPays, casesTerritoire, encarts, contours };
}

async function lireJson(url: string): Promise<unknown> {
  const reponse = await fetch(url);
  if (!reponse.ok) throw new Error(`${url} : HTTP ${String(reponse.status)}`);
  return (await reponse.json()) as unknown;
}

export async function chargerCarte(base: string = import.meta.env.BASE_URL): Promise<CarteDonnees> {
  const [territoiresBruts, carteBrute] = await Promise.all([lireJson(`${base}territoires.json`), lireJson(`${base}carte.json`)]);
  return parserCarte(carteBrute, parserTerritoires(territoiresBruts));
}
