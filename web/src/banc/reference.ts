// Partie de référence du J0 (`engine/tests/reference/partie_j0.json`, ADR 0003 D4) jouée à travers le client du
// moteur. Sert au test d'intégration Node et au banc de déterminisme dans le navigateur (Playwright).

import type { ClientMoteur } from "../moteur/client";
import type { Commande, EntreeJournal, InfoPartie } from "../moteur/types";

/** Forme du fichier `partie_j0.json` (champs lus ici). */
export interface PartieReference {
  readonly graine: string;
  readonly mois_final: number;
  readonly empreinte_donnees: string;
  readonly journal: readonly { readonly mois: number; readonly commande: Commande }[];
  readonly empreintes: readonly string[];
  readonly banc_libm: { readonly empreinte: string };
}

export interface ResultatReference {
  readonly info: InfoPartie;
  readonly empreintes: string[];
  readonly journal: EntreeJournal[];
}

/**
 * Crée la partie de la graine de référence puis, pour chaque mois k de 0 à `mois_final − 1`, applique les commandes
 * du journal datées k et avance d'un mois. Les données doivent déjà être fournies au client.
 */
export async function jouerPartieReference(client: ClientMoteur, ref: PartieReference): Promise<ResultatReference> {
  await client.creerPartie(ref.graine);
  for (let mois = 0; mois < ref.mois_final; mois++) {
    for (const entree of ref.journal) {
      if (entree.mois === mois) await client.appliquer(entree.commande);
    }
    await client.avancerMois();
  }
  const [info, empreintes, journal] = await Promise.all([client.infoPartie(), client.empreintes(), client.journal()]);
  return { info, empreintes, journal };
}
