// Doublure de `Hote` pour les tests : profil choisi, capacités de partage simulées, horloge injectée, et journal des
// appels. Jamais importée par le code de l'interface.

import type {
  CapacitesPartage,
  ContenuPartage,
  Hote,
  Profil,
  ResultatCopie,
  ResultatPartage,
  SemaineIso,
} from "./hote";
import { semaineIsoDepuisMs } from "./semaine";
import type { StockageMemoire } from "./stockage-memoire";
import { creerStockageMemoire } from "./stockage-memoire";

export type AppelPartage =
  | { readonly methode: "copierImage" }
  | { readonly methode: "copierTexte"; readonly texte: string }
  | { readonly methode: "partager"; readonly contenu: ContenuPartage };

export interface OptionsDoublure {
  readonly profil?: Profil;
  readonly capacites?: Partial<CapacitesPartage>;
  /** Réponse de la feuille de partage simulée, quand `partagerLien` est vrai. */
  readonly reponsePartage?: ResultatPartage;
  /** Stockage des sauvegardes (par défaut : en mémoire, vide). */
  readonly stockage?: StockageMemoire;
  /** Réponse du presse-papiers simulé, quand la capacité est vraie. */
  readonly reponseCopie?: ResultatCopie;
  /** Instant lu par l'horloge (ms depuis 1970-01-01T00:00:00Z), modifiable par `regler`. */
  readonly instantMs?: number;
}

export interface HoteDeTest extends Hote {
  /** Appels reçus par `partage`, dans l'ordre. */
  readonly appels: AppelPartage[];
  /** Règle l'instant lu par l'horloge. */
  regler(instantMs: number): void;
  readonly stockage: StockageMemoire;
}

const AUCUNE_CAPACITE: CapacitesPartage = {
  copierImage: false,
  copierTexte: false,
  partagerFichiers: false,
  partagerLien: false,
};

/** 2027-05-10T12:00:00Z : semaine `2027-W19` (vecteur de l'ADR 0010, point 4.2). */
export const INSTANT_DE_TEST = 1_809_950_400_000;

export function creerHoteDeTest(options: OptionsDoublure = {}): HoteDeTest {
  const capacites: CapacitesPartage = { ...AUCUNE_CAPACITE, ...options.capacites };
  const appels: AppelPartage[] = [];
  let instant = options.instantMs ?? INSTANT_DE_TEST;
  return {
    profil: options.profil ?? "large",
    appels,
    regler(instantMs: number) {
      instant = instantMs;
    },
    horloge: { semaineIsoUtc: (): SemaineIso => semaineIsoDepuisMs(instant), instantMs: () => instant },
    stockage: options.stockage ?? creerStockageMemoire(),
    partage: {
      capacites: () => capacites,
      copierImage(png: Promise<Blob>): Promise<ResultatCopie> {
        png.catch(() => undefined);
        appels.push({ methode: "copierImage" });
        return Promise.resolve(capacites.copierImage ? (options.reponseCopie ?? "fait") : "indisponible");
      },
      copierTexte(texte: string): Promise<ResultatCopie> {
        appels.push({ methode: "copierTexte", texte });
        return Promise.resolve(capacites.copierTexte ? (options.reponseCopie ?? "fait") : "indisponible");
      },
      partager(contenu: ContenuPartage): Promise<ResultatPartage> {
        appels.push({ methode: "partager", contenu });
        const possible = contenu.fichiers === undefined ? capacites.partagerLien : capacites.partagerFichiers;
        return Promise.resolve(possible ? (options.reponsePartage ?? "fait") : "indisponible");
      },
    },
  };
}
