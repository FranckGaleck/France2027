// Paire de textes de juillet (`content/textes_prepares/juillet_2027.yaml`, design.md §11.5) : deux cartes, chacune
// avec ses deux sens au même rang, et « Ne rien préparer ». L'interface ne construit pas les lots (ADR 0003-A7,
// point 7) : tant que le moteur ne rend pas `textes_prepares` (D4), les sens sont affichés sans être jouables.
//
// Ordre : la règle U3/N2 (parité de la graine) attend le moteur ; repli du fichier, « ordre croissant pour toutes
// les graines » de `cle_ordre`, qui est l'ordre du fichier lui-même (vérifié par le test) : l'écran ne trie rien.

import paireBrut from "../../../content/textes_prepares/juillet_2027.yaml?raw";

export interface CartePaire {
  readonly id: string;
  readonly cleOrdre: string;
  readonly levier: string;
}

export interface Paire {
  readonly cartes: readonly CartePaire[];
  readonly sens: readonly string[];
  readonly repli: string;
}

export function lirePaire(texte: string): Paire {
  const cartes: CartePaire[] = [];
  const sens: string[] = [];
  let repli = "";
  let section: "sens" | "textes" | "autre" = "autre";
  let courante: { id?: string; cleOrdre?: string; levier?: string } | null = null;
  const fermer = () => {
    if (courante?.id !== undefined && courante.cleOrdre !== undefined && courante.levier !== undefined) {
      cartes.push({ id: courante.id, cleOrdre: courante.cleOrdre, levier: courante.levier });
    }
    courante = null;
  };
  for (const ligne of texte.split("\n")) {
    if (/^[a-z_]+:/.test(ligne)) {
      fermer();
      section = ligne.startsWith("sens:") ? "sens" : ligne.startsWith("textes:") ? "textes" : "autre";
      continue;
    }
    const r = /^ {2}repli: (\S+)/.exec(ligne);
    if (r?.[1] !== undefined) repli = r[1];
    if (section === "sens") {
      const s = /^ {2}- \{id: (\w+),/.exec(ligne);
      if (s?.[1] !== undefined) sens.push(s[1]);
    } else if (section === "textes") {
      const id = /^ {2}- id: (\S+)/.exec(ligne);
      if (id?.[1] !== undefined) {
        fermer();
        courante = { id: id[1] };
        continue;
      }
      const cle = /^ {4}cle_ordre: (\S+)/.exec(ligne);
      if (cle?.[1] !== undefined && courante !== null) courante.cleOrdre = cle[1];
      const levier = /^ {4}levier_affiche: (.+)$/.exec(ligne);
      if (levier?.[1] !== undefined && courante !== null) courante.levier = levier[1].trim();
    }
  }
  fermer();
  return { cartes, sens, repli };
}

export const PAIRE_JUILLET = lirePaire(paireBrut);
