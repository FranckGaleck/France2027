// Sauvegarde automatique mensuelle (ADR 0007, point 2.3) : rotation de trois emplacements automatiques, pour
// qu'une écriture interrompue ne détruise jamais la dernière sauvegarde lisible. Les sauvegardes manuelles sont
// illimitées et hors rotation. L'ordre de rotation suit `numero` (rang d'écriture), jamais l'horloge.
//
// Les octets sont ceux du moteur (`sauver()`), non lus, sauf la magique et `version_format` (point 2.5).

import type { EnteteSauvegarde, StockageSauvegardes, TypeSauvegarde } from "./hote";

/** Nombre d'emplacements automatiques (ADR 0007, point 2.3). */
export const EMPLACEMENTS_AUTO = 3;

const MAGIQUE = "F2027SAV";

/** Identifiants des emplacements automatiques, dans l'ordre. */
export const IDS_AUTO: readonly string[] = Array.from({ length: EMPLACEMENTS_AUTO }, (_, i) => `auto-${String(i + 1)}`);

/** Ce que l'appelant fournit ; l'hôte complète `id`, `type`, `version_format`, `ecrite_le` et `numero`. */
export interface DescriptionSauvegarde {
  readonly nom: string;
  readonly version_jeu: string;
  readonly empreinte_donnees: string;
  readonly graine: string;
  readonly mois: number;
}

/** Contrôle de la magique et lecture de `version_format` (u16 petit-boutiste, octets 8 et 9) ; `null` si illisible. */
export function versionFormat(octets: Uint8Array): number | null {
  if (octets.length < 10) return null;
  for (let i = 0; i < MAGIQUE.length; i++) if (octets[i] !== MAGIQUE.charCodeAt(i)) return null;
  return (octets[8] ?? 0) | ((octets[9] ?? 0) << 8);
}

const parNumero = (a: EnteteSauvegarde, b: EnteteSauvegarde): number => a.numero - b.numero || (a.id < b.id ? -1 : 1);

/** Emplacement automatique à écrire : un emplacement libre, sinon le plus ancien. */
export function emplacementAuto(existantes: readonly EnteteSauvegarde[]): string {
  const auto = existantes.filter((e) => e.type === "auto" && IDS_AUTO.includes(e.id));
  const libre = IDS_AUTO.find((id) => !auto.some((e) => e.id === id));
  if (libre !== undefined) return libre;
  const plusAncienne = [...auto].sort(parNumero)[0];
  return plusAncienne?.id ?? IDS_AUTO[0] ?? "auto-1";
}

/** Sauvegarde la plus récente (auto ou manuelle), ou `null`. */
export function plusRecente(existantes: readonly EnteteSauvegarde[]): EnteteSauvegarde | null {
  const triees = [...existantes].sort(parNumero);
  return triees[triees.length - 1] ?? null;
}

/**
 * Écrit une sauvegarde. Automatique : dans l'emplacement de rotation ; manuelle : sous un nouvel identifiant.
 * Refuse des octets sans la magique du moteur (jamais rien d'autre n'est écrit).
 */
export async function ecrireSauvegarde(
  stockage: StockageSauvegardes,
  type: TypeSauvegarde,
  description: DescriptionSauvegarde,
  octets: Uint8Array,
  instantMs: number,
): Promise<EnteteSauvegarde> {
  const version = versionFormat(octets);
  if (version === null) throw new Error("octets de sauvegarde sans la magique F2027SAV");
  const existantes = await stockage.lister();
  const numero = existantes.reduce((m, e) => Math.max(m, e.numero), 0) + 1;
  const id = type === "auto" ? emplacementAuto(existantes) : `manuelle-${String(numero)}`;
  const entete: EnteteSauvegarde = {
    ...description,
    id,
    type,
    version_format: version,
    ecrite_le: instantMs,
    numero,
  };
  await stockage.ecrire(entete, octets);
  return entete;
}
