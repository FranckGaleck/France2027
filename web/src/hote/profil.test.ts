import { readdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";
import { HORIZONS } from "../moteur/types";
import { detecterProfil, K_MOBILE, LARGEUR_MOBILE, reglagesProfil, REQUETE_TACTILE } from "./profil";

const env = (tactile: boolean, largeur: number) => ({
  correspond: (requete: string) => requete === REQUETE_TACTILE && tactile,
  largeur,
});

describe("détection du profil (ADR 0010, point 1.1)", () => {
  it.each([
    ["pointeur fin, fenêtre large", false, 1280, "large"],
    ["pointeur fin, fenêtre de 1 024 px tout juste", false, LARGEUR_MOBILE, "large"],
    ["pointeur fin, fenêtre étroite", false, LARGEUR_MOBILE - 1, "mobile"],
    ["pointeur grossier sans survol, fenêtre large (tablette)", true, 1366, "mobile"],
    ["téléphone", true, 390, "mobile"],
  ] as const)("%s → %s", (_nom, tactile, largeur, attendu) => {
    expect(detecterProfil(env(tactile, largeur))).toBe(attendu);
  });

  it("ne lit jamais le user agent dans src/", () => {
    const racine = fileURLToPath(new URL("..", import.meta.url));
    const fautifs: string[] = [];
    const parcourir = (dossier: string): void => {
      for (const nom of readdirSync(dossier)) {
        const chemin = join(dossier, nom);
        if (statSync(chemin).isDirectory()) {
          if (nom !== "pkg") parcourir(chemin);
        } else if (/\.tsx?$/.test(nom) && !nom.endsWith(".test.ts") && readFileSync(chemin, "utf8").includes("userAgent")) {
          fautifs.push(chemin);
        }
      }
    };
    parcourir(racine);
    expect(fautifs).toEqual([]);
  });
});

describe("réglages du profil (ADR 0010, points 1.4 et 1.5)", () => {
  it("mobile : K = 2 et Ans10 à la demande seulement", () => {
    const r = reglagesProfil("mobile");
    expect(K_MOBILE).toBe(2);
    expect(r.workersPrevision).toBe(2);
    expect(r.horizonsDeFond).not.toContain("Ans10");
    expect(r.horizonsDeFond).toContain("Ans3");
  });

  it("large : formule de l'ADR 0003 et tous les horizons en fond", () => {
    const r = reglagesProfil("large");
    expect(r.workersPrevision).toBe("auto");
    expect(r.horizonsDeFond).toEqual(HORIZONS);
  });
});
