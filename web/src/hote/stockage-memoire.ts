// Stockage des sauvegardes en mémoire : doublure des tests, et repli du web quand IndexedDB est indisponible
// (navigation privée de certains navigateurs). Même contrat que l'implémentation IndexedDB : écriture atomique,
// octets copiés à l'entrée et à la sortie (l'appelant ne partage jamais un tampon avec le stockage).

import type { EnteteSauvegarde, StockageSauvegardes } from "./hote";

export interface StockageMemoire extends StockageSauvegardes {
  /** Nombre d'enregistrements (tests). */
  readonly taille: number;
}

export function creerStockageMemoire(
  persistance: "accorde" | "refuse" | "indisponible" = "indisponible",
): StockageMemoire {
  const enregistrements = new Map<string, { entete: EnteteSauvegarde; octets: Uint8Array }>();
  return {
    get taille() {
      return enregistrements.size;
    },
    lister: () => Promise.resolve([...enregistrements.values()].map((e) => e.entete)),
    lire(id: string): Promise<Uint8Array> {
      const e = enregistrements.get(id);
      if (e === undefined) return Promise.reject(new Error(`sauvegarde absente : ${id}`));
      return Promise.resolve(e.octets.slice());
    },
    ecrire(entete: EnteteSauvegarde, octets: Uint8Array): Promise<void> {
      enregistrements.set(entete.id, { entete: { ...entete }, octets: octets.slice() });
      return Promise.resolve();
    },
    supprimer(id: string): Promise<void> {
      enregistrements.delete(id);
      return Promise.resolve();
    },
    persister: () => Promise.resolve(persistance),
  };
}
