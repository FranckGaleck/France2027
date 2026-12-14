// `Hote.partage` du web (ADR 0010, points 2.5 et 4.1) : feuille de partage du système (`navigator.share`) et
// presse-papiers (`navigator.clipboard`). Aucune requête réseau ; le jeu ne reçoit rien en retour de la feuille de
// partage, ni l'application choisie, ni une adresse.

import type { CapacitesPartage, ContenuPartage, Partage, ResultatCopie, ResultatPartage } from "../hote";

/** Ce que le partage lit du navigateur (injectable dans les tests). */
export interface NavigateurPartage {
  readonly share?: (donnees: ShareData) => Promise<void>;
  readonly canShare?: (donnees: ShareData) => boolean;
  readonly clipboard?: {
    readonly writeText?: (texte: string) => Promise<void>;
    readonly write?: (elements: ClipboardItem[]) => Promise<void>;
  };
}

export interface EnvironnementPartage {
  readonly navigateur: NavigateurPartage;
  /** Constructeur `ClipboardItem`, s'il existe. */
  readonly ClipboardItem?: new (elements: Record<string, Promise<Blob> | Blob>) => ClipboardItem;
  /** Constructeur `File`, s'il existe (sonde de `canShare({files})`). */
  readonly File?: new (morceaux: BlobPart[], nom: string, options?: FilePropertyBag) => File;
}

function nomErreur(e: unknown): string {
  return typeof e === "object" && e !== null && "name" in e && typeof e.name === "string" ? e.name : "";
}

/** Environnement du navigateur courant. */
export function environnementPartageNavigateur(): EnvironnementPartage {
  const g = globalThis as Partial<typeof globalThis>;
  return {
    navigateur: g.navigator ?? {},
    ...(g.ClipboardItem === undefined ? {} : { ClipboardItem: g.ClipboardItem }),
    ...(g.File === undefined ? {} : { File: g.File }),
  };
}

export function creerPartageWeb(env: EnvironnementPartage = environnementPartageNavigateur()): Partage {
  const nav = env.navigateur;

  const peutPartagerFichiers = (fichiers: File[]): boolean => {
    if (typeof nav.share !== "function" || typeof nav.canShare !== "function") return false;
    try {
      return nav.canShare({ files: fichiers });
    } catch {
      return false;
    }
  };

  return {
    capacites(): CapacitesPartage {
      const sonde = env.File === undefined ? null : new env.File([], "carte.png", { type: "image/png" });
      return {
        copierImage: typeof nav.clipboard?.write === "function" && env.ClipboardItem !== undefined,
        copierTexte: typeof nav.clipboard?.writeText === "function",
        partagerFichiers: sonde !== null && peutPartagerFichiers([sonde]),
        partagerLien: typeof nav.share === "function",
      };
    },

    async copierImage(png: Promise<Blob>): Promise<ResultatCopie> {
      const ecrire = nav.clipboard?.write;
      if (typeof ecrire !== "function" || env.ClipboardItem === undefined) return "indisponible";
      try {
        // Forme exigée par Safari : l'élément est construit dans le geste, avec la promesse du PNG.
        await ecrire.call(nav.clipboard, [new env.ClipboardItem({ "image/png": png })]);
        return "fait";
      } catch (e) {
        return nomErreur(e) === "NotAllowedError" ? "refuse" : "indisponible";
      }
    },

    async copierTexte(texte: string): Promise<ResultatCopie> {
      const ecrire = nav.clipboard?.writeText;
      if (typeof ecrire !== "function") return "indisponible";
      try {
        await ecrire.call(nav.clipboard, texte);
        return "fait";
      } catch (e) {
        return nomErreur(e) === "NotAllowedError" ? "refuse" : "indisponible";
      }
    },

    async partager(contenu: ContenuPartage): Promise<ResultatPartage> {
      const partager = nav.share;
      if (typeof partager !== "function") return "indisponible";
      const donnees: ShareData = {};
      if (contenu.titre !== undefined) donnees.title = contenu.titre;
      if (contenu.texte !== undefined) donnees.text = contenu.texte;
      if (contenu.url !== undefined) donnees.url = contenu.url;
      if (contenu.fichiers !== undefined && contenu.fichiers.length > 0) {
        if (!peutPartagerFichiers(contenu.fichiers)) return "indisponible";
        donnees.files = contenu.fichiers;
      }
      try {
        await partager.call(nav, donnees);
        return "fait";
      } catch (e) {
        // AbortError : le joueur a fermé la feuille. Le reste (geste manquant, type refusé) : repli sur la copie.
        return nomErreur(e) === "AbortError" ? "annule" : "indisponible";
      }
    },
  };
}
