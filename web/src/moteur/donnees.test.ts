import { describe, expect, it } from "vitest";
import { chargerDonnees } from "./donnees";
import type { Recuperer } from "./donnees";
import { ErreurMoteur } from "./erreurs";

const BASE = "http://exemple.invalid/jeu/";

/** Faux `fetch` local : sert les fichiers donnés, 404 sinon (aucun appel réseau). */
function serveur(fichiers: Record<string, string>, typeContenu = "application/json"): Recuperer {
  return (url) => {
    const nom = url.slice(BASE.length);
    const contenu = fichiers[nom];
    if (contenu === undefined) return Promise.resolve(new Response("absent", { status: 404 }));
    return Promise.resolve(new Response(contenu, { status: 200, headers: { "content-type": typeContenu } }));
  };
}

async function erreurDe(p: Promise<unknown>): Promise<ErreurMoteur> {
  try {
    await p;
  } catch (e) {
    if (e instanceof ErreurMoteur) return e;
    throw e;
  }
  throw new Error("aucune erreur levée");
}

describe("chargerDonnees", () => {
  it("charge les trois fichiers en octets", async () => {
    const d = await chargerDonnees(BASE, serveur({ "menages.json": "[1]", "params.json": "[2]", "territoires.json": "[3]" }));
    expect(new TextDecoder().decode(d.menages)).toBe("[1]");
    expect(new TextDecoder().decode(d.params)).toBe("[2]");
    expect(new TextDecoder().decode(d.territoires)).toBe("[3]");
  });

  it("signale menages.json absent par DONNEES_ABSENTES", async () => {
    const e = await erreurDe(chargerDonnees(BASE, serveur({ "params.json": "{}", "territoires.json": "{}" })));
    expect(e.code).toBe("DONNEES_ABSENTES");
    expect(e.detail).toContain("menages.json introuvable");
    expect(e.detail).toContain("HTTP 404");
  });

  it("nomme le premier fichier manquant dans l'ordre menages, params, territoires", async () => {
    const e = await erreurDe(chargerDonnees(BASE, serveur({})));
    expect(e.detail).toContain("menages.json");
  });

  it("refuse une page HTML servie à la place d'un fichier (repli du serveur de développement)", async () => {
    const e = await erreurDe(
      chargerDonnees(BASE, serveur({ "menages.json": "<html>", "params.json": "x", "territoires.json": "x" }, "text/html")),
    );
    expect(e.code).toBe("DONNEES_ABSENTES");
    expect(e.detail).toContain("page HTML");
  });

  it("convertit une panne de fetch en DONNEES_ABSENTES", async () => {
    const e = await erreurDe(chargerDonnees(BASE, () => Promise.reject(new TypeError("Failed to fetch"))));
    expect(e.code).toBe("DONNEES_ABSENTES");
    expect(e.detail).toContain("Failed to fetch");
  });
});
