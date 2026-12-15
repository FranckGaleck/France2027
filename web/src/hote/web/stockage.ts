// Sauvegardes du web dans IndexedDB (ADR 0007, point 2.1) : base `france2027`, version 1, magasins `sauvegardes`
// (clé `id`, valeur `{entete, octets}`) et `meta`. Une écriture est une seule transaction : l'entête et les octets
// sont écrits ensemble ou pas du tout. La rotation des emplacements automatiques est faite par `rotation.ts`, au-dessus
// de cette interface ; `meta` est créé pour l'index des versions suivantes.

import type { EnteteSauvegarde, StockageSauvegardes } from "../hote";

const BASE = "france2027";
const VERSION = 1;
const SAUVEGARDES = "sauvegardes";
const META = "meta";

interface Enregistrement {
  readonly id: string;
  readonly entete: EnteteSauvegarde;
  readonly octets: Uint8Array;
}

function requete<T>(r: IDBRequest<T>): Promise<T> {
  return new Promise((resoudre, rejeter) => {
    r.onsuccess = () => {
      resoudre(r.result);
    };
    r.onerror = () => {
      rejeter(r.error ?? new Error("IndexedDB : requête en échec"));
    };
  });
}

function fin(tx: IDBTransaction): Promise<void> {
  return new Promise((resoudre, rejeter) => {
    tx.oncomplete = () => {
      resoudre();
    };
    tx.onabort = () => {
      rejeter(tx.error ?? new Error("IndexedDB : transaction annulée"));
    };
    tx.onerror = () => {
      rejeter(tx.error ?? new Error("IndexedDB : transaction en échec"));
    };
  });
}

function ouvrir(fabrique: IDBFactory): Promise<IDBDatabase> {
  const r = fabrique.open(BASE, VERSION);
  r.onupgradeneeded = () => {
    const base = r.result;
    if (!base.objectStoreNames.contains(SAUVEGARDES)) base.createObjectStore(SAUVEGARDES, { keyPath: "id" });
    if (!base.objectStoreNames.contains(META)) base.createObjectStore(META);
  };
  return requete(r);
}

/** Stockage IndexedDB ; `null` si l'API est absente (l'appelant choisit alors le stockage en mémoire). */
export function creerStockageIndexedDb(
  fabrique: IDBFactory | undefined = (globalThis as { indexedDB?: IDBFactory }).indexedDB,
  stockageNavigateur: StorageManager | undefined = (globalThis as { navigator?: { storage?: StorageManager } }).navigator
    ?.storage,
): StockageSauvegardes | null {
  if (fabrique === undefined) return null;
  let base: Promise<IDBDatabase> | null = null;
  const db = (): Promise<IDBDatabase> => {
    base ??= ouvrir(fabrique);
    base.catch(() => {
      base = null;
    });
    return base;
  };
  return {
    async lister(): Promise<EnteteSauvegarde[]> {
      const tx = (await db()).transaction(SAUVEGARDES, "readonly");
      const tous = (await requete(tx.objectStore(SAUVEGARDES).getAll())) as Enregistrement[];
      return tous.map((e) => e.entete);
    },
    async lire(id: string): Promise<Uint8Array> {
      const tx = (await db()).transaction(SAUVEGARDES, "readonly");
      const e = (await requete(tx.objectStore(SAUVEGARDES).get(id))) as Enregistrement | undefined;
      if (e === undefined) throw new Error(`sauvegarde absente : ${id}`);
      return new Uint8Array(e.octets);
    },
    async ecrire(entete: EnteteSauvegarde, octets: Uint8Array): Promise<void> {
      const tx = (await db()).transaction(SAUVEGARDES, "readwrite");
      const termine = fin(tx);
      const valeur: Enregistrement = { id: entete.id, entete: { ...entete }, octets: octets.slice() };
      tx.objectStore(SAUVEGARDES).put(valeur);
      await termine;
    },
    async supprimer(id: string): Promise<void> {
      const tx = (await db()).transaction(SAUVEGARDES, "readwrite");
      const termine = fin(tx);
      tx.objectStore(SAUVEGARDES).delete(id);
      await termine;
    },
    async persister(): Promise<"accorde" | "refuse" | "indisponible"> {
      if (stockageNavigateur === undefined || !("persist" in stockageNavigateur)) return "indisponible";
      try {
        return (await stockageNavigateur.persist()) ? "accorde" : "refuse";
      } catch {
        return "indisponible";
      }
    },
  };
}
