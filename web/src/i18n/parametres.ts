// Libellés des paramètres (`content/i18n/fr/parametres.yaml`, généré par `make i18n` depuis le registre). Le fichier
// généré replie les longs libellés sur plusieurs lignes (scalaires simples ou entre apostrophes) : ce lecteur suit
// le repli de YAML (un saut de ligne devient une espace) pour ce seul fichier. Socle provisoire, remplacé avec le
// catalogue compilé (tâche J1-I18N-2) sans changer `libelleParametre`.

import brut from "../../../content/i18n/fr/parametres.yaml?raw";

const LIGNE_CLE = /^( *)([A-Za-z][A-Za-z0-9_]*):(?: +(.*))?$/;

function valeur(texte: string): string {
  const v = texte.trim();
  if (v.startsWith("'")) return v.slice(1, v.endsWith("'") ? -1 : undefined).replace(/''/g, "'");
  if (v.startsWith('"')) return v.slice(1, v.endsWith('"') ? -1 : undefined).replace(/\\(["\\])/g, "$1");
  return v;
}

/** Identifiant du paramètre → libellé. */
export function lireLibelles(texte: string): ReadonlyMap<string, string> {
  const libelles = new Map<string, string>();
  const pile: { indentation: number; segment: string }[] = [];
  const lignes = texte.split(/\r?\n/);
  let i = 0;
  while (i < lignes.length) {
    const ligne = lignes[i] ?? "";
    i += 1;
    if (ligne.trim() === "" || ligne.trimStart().startsWith("#")) continue;
    const m = LIGNE_CLE.exec(ligne);
    if (m === null) throw new Error(`parametres.yaml : ligne ${String(i)} illisible`);
    const indentation = (m[1] ?? "").length;
    while (pile.length > 0 && (pile[pile.length - 1]?.indentation ?? 0) >= indentation) pile.pop();
    const debut = m[3];
    if (debut === undefined || debut.trim() === "") {
      pile.push({ indentation, segment: m[2] ?? "" });
      continue;
    }
    // Lignes de continuation : plus indentées que la clé (repli d'un scalaire, ou chaîne entre apostrophes ouverte).
    let corps = debut.trim();
    const ouverte = (): boolean => corps.startsWith("'") && !/[^']'$|^''$/.test(corps.replace(/''/g, ""));
    while (i < lignes.length) {
      const suite = lignes[i] ?? "";
      const retrait = suite.length - suite.trimStart().length;
      if (suite.trim() === "" || (retrait <= indentation && !ouverte())) break;
      corps += ` ${suite.trim()}`;
      i += 1;
    }
    const chemin = [...pile.map((p) => p.segment), m[2] ?? ""];
    // Racine `parametres` : retirée de l'identifiant.
    libelles.set(chemin.slice(1).join("."), valeur(corps));
  }
  return libelles;
}

let cache: ReadonlyMap<string, string> | null = null;

/** Libellé d'un paramètre légal ; son identifiant s'il n'a pas de libellé. */
export function libelleParametre(id: string): string {
  cache ??= lireLibelles(brut);
  return cache.get(id) ?? id;
}
