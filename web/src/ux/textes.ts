// Textes de jeu (fragments `textes.*`, libellés des paramètres, noms des entités) pour les écrans de `dev-ux`.
//
// PROVISOIRE (tâche J1-DX1). Le socle de `t()` (J1-DIF-1) ne lit que `interface.yaml` et refuse `select` et `plural`.
// La tâche J1-I18N-2 (`dev-interface`) apporte le rendu d'un `FragmentChoisi`, les pluriels et le chargement par
// langue. En attendant, ce module lit les fichiers `fr` du dépôt et rend le seul sous-ensemble employé par les
// fragments de la révélation, de la « une » et de la ministre : `{x}`, `{x, select, …}`, `{x, plural, …}` avec `#`.
// Les composants reçoivent un `TextesJeu` : J1-I18N-2 n'aura qu'à fournir le sien, sans changer les composants.

import brutEntites from "../../../content/i18n/fr/entites.yaml?raw";
import brutParametres from "../../../content/i18n/fr/parametres.yaml?raw";
import brutPresse from "../../../content/i18n/fr/textes/presse_une.yaml?raw";
import brutRejeu from "../../../content/i18n/fr/textes/rejeu.yaml?raw";
import brutMinistre from "../../../content/i18n/fr/textes/voix_ministre.yaml?raw";
import { lireCatalogue } from "../i18n/catalogue";

export type ArgsTexte = Readonly<Record<string, string | number>>;

/** Accès aux textes de jeu, injecté dans les composants. */
export interface TextesJeu {
  /** Fragment `textes.<domaine>.<id>` rendu ; lève une erreur si la clé manque. */
  fragment(cle: string, args?: ArgsTexte): string;
  /** Le fragment existe-t-il ? (choix d'une variante parmi celles écrites). */
  existe(cle: string): boolean;
  /** Libellé d'un paramètre du registre (`parametres.<id>`). */
  parametre(id: string): string;
  /** Nom d'une entité (`institutions`, `personnages`…), par identifiant. */
  entite(id: string): string;
  /** Genre grammatical d'une entité (`m`, `f`), pour l'argument dérivé `<x>_genre` (ADR 0008, point 4.3). */
  genre(id: string): string;
}

// ------------------------------------------------------------------------------------------------------------
// Rendu du sous-ensemble ICU employé par les fragments.

interface Curseur {
  readonly s: string;
  i: number;
}

function formaterNombreSimple(n: number): string {
  return new Intl.NumberFormat("fr-FR", { maximumFractionDigits: 2 }).format(n);
}

function lireJusqua(c: Curseur, fin: string): string {
  const debut = c.i;
  while (c.i < c.s.length && !fin.includes(c.s.charAt(c.i))) c.i += 1;
  return c.s.slice(debut, c.i);
}

/** Lit un message jusqu'à `}` non appariée (ou la fin) ; `diese` remplace `#` dans un `plural`. */
function lireMessage(c: Curseur, args: ArgsTexte, diese: string | null): string {
  let sortie = "";
  while (c.i < c.s.length) {
    const car = c.s.charAt(c.i);
    if (car === "}") return sortie;
    if (car === "{") {
      c.i += 1;
      sortie += lireArgument(c, args);
      continue;
    }
    if (car === "#" && diese !== null) {
      sortie += diese;
      c.i += 1;
      continue;
    }
    sortie += car;
    c.i += 1;
  }
  return sortie;
}

function sauterBlanc(c: Curseur): void {
  while (c.i < c.s.length && /\s/.test(c.s.charAt(c.i))) c.i += 1;
}

function lireArgument(c: Curseur, args: ArgsTexte): string {
  const nom = lireJusqua(c, ",}").trim();
  if (!/^[a-z][a-z0-9_]*$/.test(nom)) throw new Error(`fragment : emplacement invalide « ${nom} »`);
  const valeur = args[nom];
  if (valeur === undefined) throw new Error(`fragment : argument manquant ${nom}`);
  if (c.s.charAt(c.i) === "}") {
    c.i += 1;
    return typeof valeur === "number" ? formaterNombreSimple(valeur) : valeur;
  }
  c.i += 1; // virgule
  const genre = lireJusqua(c, ",").trim();
  c.i += 1;
  if (genre !== "select" && genre !== "plural") throw new Error(`fragment : forme non prise en charge ${genre}`);
  const cas = new Map<string, string>();
  const diese = genre === "plural" ? formaterNombreSimple(Number(valeur)) : null;
  for (;;) {
    sauterBlanc(c);
    if (c.s.charAt(c.i) === "}") {
      c.i += 1;
      break;
    }
    const cle = lireJusqua(c, "{").trim();
    c.i += 1;
    const texte = lireMessage(c, args, diese);
    c.i += 1;
    cas.set(cle, texte);
  }
  let choisi: string | undefined;
  if (genre === "select") choisi = cas.get(String(valeur));
  else {
    const n = Number(valeur);
    choisi = cas.get(`=${String(n)}`) ?? cas.get(n === 1 || n === 0 ? "one" : "other");
  }
  choisi ??= cas.get("other");
  if (choisi === undefined) throw new Error(`fragment : aucun cas pour ${nom}`);
  return choisi;
}

/** Rend un message du sous-ensemble ICU employé par les fragments. */
export function rendreMessage(message: string, args: ArgsTexte = {}): string {
  const c: Curseur = { s: message, i: 0 };
  const sortie = lireMessage(c, args, null);
  if (c.i < c.s.length) throw new Error("fragment : accolade fermante en trop");
  return sortie;
}

// ------------------------------------------------------------------------------------------------------------
// Lecture des fichiers fr (provisoire).

/** Libellés de `parametres.yaml` : dictionnaires imbriqués et valeurs nues, éventuellement repliées sur la ligne suivante. */
export function lireParametres(texte: string): ReadonlyMap<string, string> {
  const sortie = new Map<string, string>();
  const pile: { indentation: number; segment: string }[] = [];
  let derniere: { cle: string; indentation: number } | null = null;
  for (const ligne of texte.split(/\r?\n/)) {
    if (ligne.trim() === "" || ligne.trimStart().startsWith("#")) continue;
    const indentation = ligne.length - ligne.trimStart().length;
    const m = /^( *)([A-Za-z0-9_]+):(?: (.*))?$/.exec(ligne);
    if (m === null || (derniere !== null && indentation > derniere.indentation)) {
      if (derniere === null) throw new Error("parametres.yaml : ligne de suite sans clé");
      sortie.set(derniere.cle, `${sortie.get(derniere.cle) ?? ""} ${ligne.trim()}`);
      continue;
    }
    while (pile.length > 0 && (pile[pile.length - 1]?.indentation ?? 0) >= indentation) pile.pop();
    const segment = m[2] ?? "";
    const valeur = m[3];
    const chemin = [...pile.map((p) => p.segment), segment].join(".");
    if (valeur === undefined || valeur.trim() === "") {
      pile.push({ indentation, segment });
      derniere = null;
      continue;
    }
    sortie.set(chemin, valeur.trim().replace(/^"(.*)"$/, "$1"));
    derniere = { cle: chemin, indentation };
  }
  return sortie;
}

/** Noms et genres des entités (`id: {nom: "…", genre: x, …}`) de `entites.yaml`. */
export function lireNomsEntites(texte: string): ReadonlyMap<string, { readonly nom: string; readonly genre: string }> {
  const sortie = new Map<string, { nom: string; genre: string }>();
  for (const m of texte.matchAll(/^ {2}([a-z0-9_]+): \{nom: "([^"]+)"(?:, genre: ([a-z]+))?/gm)) {
    if (m[1] !== undefined && m[2] !== undefined) sortie.set(m[1], { nom: m[2], genre: m[3] ?? "m" });
  }
  return sortie;
}

function prefixer(prefixe: string, catalogue: ReadonlyMap<string, string | null>): [string, string][] {
  const sortie: [string, string][] = [];
  for (const [cle, valeur] of catalogue) if (valeur !== null) sortie.push([`${prefixe}.${cle}`, valeur]);
  return sortie;
}

let textesFr: TextesJeu | null = null;

/** Textes `fr` provisoires (remplacés par le rendu de J1-I18N-2). */
export function textesProvisoires(): TextesJeu {
  if (textesFr !== null) return textesFr;
  const fragments = new Map<string, string>([
    ...prefixer("textes.rejeu", lireCatalogue(brutRejeu)),
    ...prefixer("textes.presse_une", lireCatalogue(brutPresse)),
    ...prefixer("textes.voix_ministre", lireCatalogue(brutMinistre)),
  ]);
  const parametres = lireParametres(brutParametres);
  const entites = lireNomsEntites(brutEntites);
  textesFr = {
    fragment(cle, args) {
      const message = fragments.get(cle);
      if (message === undefined) throw new Error(`fragment absent : ${cle}`);
      return rendreMessage(message, args);
    },
    existe: (cle) => fragments.has(cle),
    parametre: (id) => parametres.get(`parametres.${id}`) ?? id,
    entite: (id) => entites.get(id)?.nom ?? id,
    genre: (id) => entites.get(id)?.genre ?? "m",
  };
  return textesFr;
}
