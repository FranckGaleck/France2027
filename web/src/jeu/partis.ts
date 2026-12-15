// Familles du lancement (parcours B, écran « Votre famille ») : identifiants et familles de `content/partis.yaml`,
// noms et sigles des partis fictifs de `content/i18n/fr/entites.yaml`. Lecture de ces deux seuls fichiers, par des
// motifs fixes ; un fichier qui change de forme fait échouer `partis.test.ts`, jamais l'affichage en silence.
// Ordre d'affichage : alphabétique de la famille (cinq-premieres-minutes.md §1), le même pour toutes les graines.

import partisBrut from "../../../content/partis.yaml?raw";
import entitesBrut from "../../../content/i18n/fr/entites.yaml?raw";

export interface Famille {
  readonly id: string;
  readonly famille: string;
  readonly nom: string;
  readonly sigle: string;
}

export function lireFamilles(partis: string, entites: string): Famille[] {
  const debut = entites.indexOf("\npartis:\n");
  const section = debut < 0 ? "" : (entites.slice(debut + 1).split(/\n(?=[a-z])/)[0] ?? "");
  const noms = new Map<string, { nom: string; sigle: string }>();
  let courant: string | null = null;
  for (const ligne of section.split("\n")) {
    const id = /^ {2}([a-z_]+):$/.exec(ligne);
    if (id?.[1] !== undefined) {
      courant = id[1];
      noms.set(courant, { nom: "", sigle: "" });
      continue;
    }
    const champ = /^ {4}(nom|sigle): (.+)$/.exec(ligne);
    const e = courant === null ? undefined : noms.get(courant);
    if (champ?.[1] !== undefined && champ[2] !== undefined && e !== undefined) e[champ[1] as "nom" | "sigle"] = champ[2].trim();
  }
  const familles: Famille[] = [];
  for (const m of partis.matchAll(/\{id: ([a-z_]+), famille: ([^,]+),/g)) {
    const id = m[1] ?? "";
    const n = noms.get(id);
    if (n !== undefined && n.nom !== "") familles.push({ id, famille: (m[2] ?? "").trim(), nom: n.nom, sigle: n.sigle });
  }
  return familles.sort((a, b) => a.famille.localeCompare(b.famille, "fr"));
}

export const FAMILLES: readonly Famille[] = lireFamilles(partisBrut, entitesBrut);
