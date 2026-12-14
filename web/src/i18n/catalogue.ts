// Lecture du catalogue d'interface `fr` (content/i18n/fr/interface.yaml) pour le socle provisoire de `t()`.
//
// Socle de la tâche J1-DIF-1, en attendant le chargement des catalogues compilés par langue (tâche J1-I18N-2,
// ADR 0008, point 7.3) : le fichier source est embarqué tel quel par Vite, puis lu par un analyseur du seul
// sous-ensemble de YAML qu'emploient les catalogues (dictionnaires imbriqués, indentation de deux espaces, feuilles
// entre guillemets doubles ou simples mots, commentaires en ligne entière). Tout le reste est refusé : une
// construction inattendue échoue au chargement au lieu d'afficher un texte faux. Les tests comparent les clés lues
// à `cles.gen.ts`, produit par l'outil Python de référence.

const LIGNE_CLE = /^( *)([A-Za-z][A-Za-z0-9_]*):(?: +(.*))?$/;

function lireValeur(brute: string, numero: number): string | null {
  const v = brute.trim();
  if (v === "null" || v === "~") return null;
  if (v.startsWith('"')) {
    const m = /^"((?:[^"\\]|\\["\\])*)"$/.exec(v);
    if (m?.[1] === undefined) throw new Error(`catalogue : chaîne mal fermée à la ligne ${String(numero)}`);
    return m[1].replace(/\\(["\\])/g, "$1");
  }
  if (/^['{[|>&*!%@`]/.test(v) || v.includes(": ") || v.includes(" #")) {
    throw new Error(`catalogue : valeur hors du sous-ensemble lu à la ligne ${String(numero)}`);
  }
  return v;
}

/** Clé pointée → message (ou `null` : à traduire). */
export function lireCatalogue(texte: string): ReadonlyMap<string, string | null> {
  const messages = new Map<string, string | null>();
  const pile: { indentation: number; segment: string }[] = [];
  /** Indentation exigée de la ligne suivante, juste après l'ouverture d'un dictionnaire. */
  let enfantAttendu: number | null = null;
  const lignes = texte.split(/\r?\n/);
  for (const [i, ligne] of lignes.entries()) {
    const numero = i + 1;
    if (ligne.trim() === "" || ligne.trimStart().startsWith("#")) continue;
    const m = LIGNE_CLE.exec(ligne);
    if (m === null) throw new Error(`catalogue : ligne ${String(numero)} hors du sous-ensemble lu`);
    const indentation = (m[1] ?? "").length;
    const segment = m[2] ?? "";
    if (enfantAttendu !== null && indentation !== enfantAttendu) {
      throw new Error(`catalogue : dictionnaire vide ou indentation inattendue à la ligne ${String(numero)}`);
    }
    while (pile.length > 0 && (pile[pile.length - 1]?.indentation ?? 0) >= indentation) pile.pop();
    const parent = pile[pile.length - 1];
    if (indentation !== (parent === undefined ? 0 : parent.indentation + 2)) {
      throw new Error(`catalogue : indentation inattendue à la ligne ${String(numero)}`);
    }
    const chemin = [...pile.map((p) => p.segment), segment].join(".");
    const valeur = m[3];
    if (valeur === undefined || valeur.trim() === "") {
      pile.push({ indentation, segment });
      enfantAttendu = indentation + 2;
      continue;
    }
    enfantAttendu = null;
    if (messages.has(chemin)) throw new Error(`catalogue : clé en double ${chemin}`);
    messages.set(chemin, lireValeur(valeur, numero));
  }
  if (enfantAttendu !== null) throw new Error("catalogue : dictionnaire vide en fin de fichier");
  return messages;
}
