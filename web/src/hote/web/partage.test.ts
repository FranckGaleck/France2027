// `Hote.partage` du web sur un navigateur simulé : capacités détectées, réponses de la feuille de partage et du
// presse-papiers, repli. Aucun réseau.

import { describe, expect, it } from "vitest";
import type { EnvironnementPartage, NavigateurPartage } from "./partage";
import { creerPartageWeb } from "./partage";

class ErreurNommee extends Error {
  constructor(override readonly name: string) {
    super(name);
  }
}

class FauxClipboardItem {
  constructor(readonly elements: Record<string, Promise<Blob> | Blob>) {}
}

class FauxFichier {
  constructor(
    readonly morceaux: unknown[],
    readonly name: string,
    readonly options?: { type?: string },
  ) {}
}

function env(navigateur: NavigateurPartage, complet = true): EnvironnementPartage {
  return complet
    ? {
        navigateur,
        ClipboardItem: FauxClipboardItem as unknown as EnvironnementPartage["ClipboardItem"],
        File: FauxFichier as unknown as EnvironnementPartage["File"],
      }
    : { navigateur };
}

describe("capacités", () => {
  it("navigateur sans rien : aucune capacité", () => {
    expect(creerPartageWeb(env({}, false)).capacites()).toEqual({
      copierImage: false,
      copierTexte: false,
      partagerFichiers: false,
      partagerLien: false,
    });
  });

  it("téléphone : partage de lien et de fichiers, copie de texte et d'image", () => {
    const p = creerPartageWeb(
      env({
        share: () => Promise.resolve(),
        canShare: (d) => (d.files?.length ?? 0) > 0,
        clipboard: { writeText: () => Promise.resolve(), write: () => Promise.resolve() },
      }),
    );
    expect(p.capacites()).toEqual({ copierImage: true, copierTexte: true, partagerFichiers: true, partagerLien: true });
  });

  it("canShare qui refuse les fichiers : pas de partage de fichiers", () => {
    const p = creerPartageWeb(env({ share: () => Promise.resolve(), canShare: () => false }));
    expect(p.capacites().partagerFichiers).toBe(false);
    expect(p.capacites().partagerLien).toBe(true);
  });
});

describe("partager", () => {
  it("transmet titre, texte et adresse à la feuille du système, et rien d'autre", async () => {
    const recus: ShareData[] = [];
    const p = creerPartageWeb(env({ share: (d) => (recus.push(d), Promise.resolve()) }));
    expect(await p.partager({ titre: "T", texte: "X", url: "https://exemple.invalid/v/7/#/defi/B28-7-0000-01ZB" })).toBe(
      "fait",
    );
    expect(recus).toEqual([{ title: "T", text: "X", url: "https://exemple.invalid/v/7/#/defi/B28-7-0000-01ZB" }]);
  });

  it.each([
    ["AbortError", "annule"],
    ["NotAllowedError", "indisponible"],
    ["TypeError", "indisponible"],
  ] as const)("%s → %s", async (nom, attendu) => {
    const p = creerPartageWeb(env({ share: () => Promise.reject(new ErreurNommee(nom)) }));
    expect(await p.partager({ url: "https://exemple.invalid/" })).toBe(attendu);
  });

  it("sans navigator.share : indisponible", async () => {
    expect(await creerPartageWeb(env({})).partager({ url: "https://exemple.invalid/" })).toBe("indisponible");
  });

  it("fichiers refusés par canShare : indisponible, sans ouvrir la feuille", async () => {
    let ouverte = false;
    const p = creerPartageWeb(
      env({
        share: () => {
          ouverte = true;
          return Promise.resolve();
        },
        canShare: () => false,
      }),
    );
    const fichier = new FauxFichier([], "carte.png") as unknown as File;
    expect(await p.partager({ fichiers: [fichier] })).toBe("indisponible");
    expect(ouverte).toBe(false);
  });
});

describe("presse-papiers", () => {
  it("copierTexte : fait, refusé, indisponible", async () => {
    const ecrits: string[] = [];
    const ok = creerPartageWeb(env({ clipboard: { writeText: (t) => (ecrits.push(t), Promise.resolve()) } }));
    expect(await ok.copierTexte("https://exemple.invalid/")).toBe("fait");
    expect(ecrits).toEqual(["https://exemple.invalid/"]);
    const refuse = creerPartageWeb(
      env({ clipboard: { writeText: () => Promise.reject(new ErreurNommee("NotAllowedError")) } }),
    );
    expect(await refuse.copierTexte("x")).toBe("refuse");
    expect(await creerPartageWeb(env({})).copierTexte("x")).toBe("indisponible");
  });

  it("copierImage : un ClipboardItem construit avec la promesse du PNG", async () => {
    const elements: unknown[] = [];
    const p = creerPartageWeb(env({ clipboard: { write: (e) => (elements.push(...e), Promise.resolve()) } }));
    const png = Promise.resolve(new Blob([]));
    expect(await p.copierImage(png)).toBe("fait");
    expect(elements).toHaveLength(1);
    expect((elements[0] as FauxClipboardItem).elements["image/png"]).toBe(png);
    expect(await creerPartageWeb(env({ clipboard: { write: () => Promise.resolve() } }, false)).copierImage(png)).toBe(
      "indisponible",
    );
  });
});
