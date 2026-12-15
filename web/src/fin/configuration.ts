// Paramètres de configuration de l'écran de fin, fixés au build (jamais écrits en dur dans le code) :
// - `VITE_F2027_ADRESSE_STEAM` : page Steam du jeu (j1-perimetre-demo.md §7.2, point 5). Absente : le bloc
//   « Suivre le développement » n'a pas de bouton. Le lien ne transmet rien de la partie (§7.3).
// - `VITE_F2027_DOMAINE` : domaine affiché sur la carte (« Rejouez ce monde : ⟨domaine⟩ »). Absent : code seul.
// - `VITE_F2027_STUDIO` : nom du studio en signature de la carte (jamais le nom de l'humain). Absent : pas de signature.
// Ce sont des constantes du build, comme les autres adresses de l'hôte (ADR 0010, point 3.2) ; le bureau pourra
// passer les siennes par l'hôte.

export interface ConfigurationFin {
  readonly adresseSteam: string | null;
  readonly domaine: string | null;
  readonly studio: string | null;
}

function lire(v: unknown): string | null {
  return typeof v === "string" && v.trim() !== "" ? v.trim() : null;
}

/** Adresse https seulement : toute autre forme est ignorée (aucun `javascript:` ni lien relatif). */
function adresseSure(v: string | null): string | null {
  return v !== null && /^https:\/\/[^\s"'<>]+$/.test(v) ? v : null;
}

export function configurationFin(env: Readonly<Record<string, unknown>> = import.meta.env): ConfigurationFin {
  return {
    adresseSteam: adresseSure(lire(env["VITE_F2027_ADRESSE_STEAM"])),
    domaine: lire(env["VITE_F2027_DOMAINE"]),
    studio: lire(env["VITE_F2027_STUDIO"]),
  };
}
