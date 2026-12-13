// Chargement des trois fichiers du paquet de données (ADR 0003, D15), servis par Vite depuis `data/jeu/`
// (`publicDir`). Le chargement se fait dans le Worker ; une absence devient l'erreur `DONNEES_ABSENTES`.

import { convertirErreur, ErreurMoteur } from "./erreurs";
import type { DonneesBrutes } from "./types";

/** Noms des fichiers du paquet, relatifs à l'URL de base. */
export const FICHIERS_DONNEES = {
  menages: "menages.json",
  params: "params.json",
  territoires: "territoires.json",
} as const satisfies Record<keyof DonneesBrutes, string>;

/** Sous-ensemble de `fetch` utilisé ici (injectable dans les tests). */
export type Recuperer = (url: string, init: RequestInit) => Promise<Response>;

async function chargerFichier(base: string, nom: string, recuperer: Recuperer): Promise<Uint8Array> {
  const url = new URL(nom, base).href;
  let reponse: Response;
  try {
    reponse = await recuperer(url, { headers: { Accept: "application/json" } });
  } catch (e) {
    const cause = e instanceof Error ? e.message : String(e);
    throw new ErreurMoteur("DONNEES_ABSENTES", `${nom} illisible (${url}) : ${cause}`);
  }
  if (!reponse.ok) {
    throw new ErreurMoteur("DONNEES_ABSENTES", `${nom} introuvable (${url}, HTTP ${String(reponse.status)})`);
  }
  // Un serveur de développement peut renvoyer la page d'accueil à la place d'un fichier absent.
  const type = reponse.headers.get("content-type") ?? "";
  if (type.includes("text/html")) {
    throw new ErreurMoteur("DONNEES_ABSENTES", `${nom} introuvable (${url} renvoie une page HTML)`);
  }
  try {
    return new Uint8Array(await reponse.arrayBuffer());
  } catch (e) {
    const cause = e instanceof Error ? e.message : String(e);
    throw new ErreurMoteur("DONNEES_ABSENTES", `${nom} illisible (${url}) : ${cause}`);
  }
}

/**
 * Lit le millésime des revenus dans l'en-tête de `menages.json` (champ `millesime`, ADR 0003 D15). Simple lecture
 * de métadonnée pour l'affichage : aucun calcul. Champ absent ou non entier : `DONNEES_INVALIDES`.
 */
export function lireMillesime(menages: Uint8Array): number {
  let racine: unknown;
  try {
    racine = JSON.parse(new TextDecoder().decode(menages));
  } catch (e) {
    const cause = e instanceof Error ? e.message : String(e);
    throw new ErreurMoteur("DONNEES_INVALIDES", `menages.json n'est pas du JSON lisible : ${cause}`);
  }
  const millesime =
    typeof racine === "object" && racine !== null ? (racine as { millesime?: unknown }).millesime : undefined;
  if (typeof millesime !== "number" || !Number.isInteger(millesime)) {
    throw new ErreurMoteur("DONNEES_INVALIDES", "menages.json : champ `millesime` absent ou non entier (D15)");
  }
  return millesime;
}

/**
 * Charge `menages.json`, `params.json` et `territoires.json` depuis `base` (URL absolue de dossier, terminée par
 * `/`). Le premier fichier manquant lève `DONNEES_ABSENTES` avec son nom.
 */
export async function chargerDonnees(base: string, recuperer: Recuperer): Promise<DonneesBrutes> {
  const resultats = await Promise.allSettled([
    chargerFichier(base, FICHIERS_DONNEES.menages, recuperer),
    chargerFichier(base, FICHIERS_DONNEES.params, recuperer),
    chargerFichier(base, FICHIERS_DONNEES.territoires, recuperer),
  ]);
  // L'erreur signalée est celle du premier fichier dans l'ordre ci-dessus, quel que soit l'ordre des réponses.
  const octets: Uint8Array[] = [];
  for (const r of resultats) {
    if (r.status === "rejected") throw convertirErreur(r.reason);
    octets.push(r.value);
  }
  const [menages, params, territoires] = octets;
  if (menages === undefined || params === undefined || territoires === undefined) {
    throw new ErreurMoteur("ERREUR_INTERNE", "chargement incomplet du paquet de données");
  }
  return { menages, params, territoires };
}
