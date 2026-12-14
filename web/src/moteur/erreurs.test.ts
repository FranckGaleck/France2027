import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { CODES_MOTEUR, convertirErreur, ErreurMoteur } from "./erreurs";

describe("convertirErreur", () => {
  it("lit le code stable en tête du message du moteur", () => {
    const e = convertirErreur(new Error("PAQUET_DIFFERENT: le paquet de la sauvegarde diffère : a ≠ b"));
    expect(e).toBeInstanceOf(ErreurMoteur);
    expect(e.code).toBe("PAQUET_DIFFERENT");
    expect(e.detail).toBe("le paquet de la sauvegarde diffère : a ≠ b");
    expect(e.message).toBe("PAQUET_DIFFERENT: le paquet de la sauvegarde diffère : a ≠ b");
  });

  it("garde un message sur plusieurs lignes", () => {
    expect(convertirErreur(new Error("DONNEES_INVALIDES: ligne 1\nligne 2")).detail).toBe("ligne 1\nligne 2");
  });

  it("classe un code inconnu ou absent en ERREUR_INTERNE sans perdre le texte", () => {
    const inconnu = convertirErreur(new Error("CODE_FUTUR: quelque chose"));
    expect(inconnu.code).toBe("ERREUR_INTERNE");
    expect(inconnu.detail).toContain("CODE_FUTUR: quelque chose");
    const sansCode = convertirErreur(new TypeError("x is undefined"));
    expect(sansCode.code).toBe("ERREUR_INTERNE");
    expect(sansCode.detail).toBe("TypeError : x is undefined");
    expect(convertirErreur("texte brut").detail).toBe("texte brut");
  });

  it("laisse passer une ErreurMoteur telle quelle", () => {
    const e = new ErreurMoteur("AUCUNE_PARTIE", "rien");
    expect(convertirErreur(e)).toBe(e);
  });

  it("fait l'aller-retour par la forme sérialisée", () => {
    const e = ErreurMoteur.depuisSerialisee(new ErreurMoteur("REJEU_DIVERGENT", "mois 3").versSerialisee());
    expect(e.code).toBe("REJEU_DIVERGENT");
    expect(e.detail).toBe("mois 3");
    expect(e.name).toBe("ErreurMoteur");
  });
});

describe("refus structuré", () => {
  it("lit le JSON du refus après « REFUS: »", () => {
    const e = convertirErreur(new Error('REFUS: {"motif":"HORS_BORNE","contrainte":"unite.part"}'));
    expect(e.code).toBe("REFUS");
    expect(e.refus).toEqual({ motif: "HORS_BORNE", contrainte: "unite.part" });
    expect(convertirErreur(new Error("PARTIE_TERMINEE: fin")).refus).toBeNull();
  });
});

describe("codes du moteur", () => {
  it("couvrent exactement ceux de ErreurMoteur::code() (engine/crates/core/src/erreur.rs)", () => {
    const source = readFileSync(new URL("../../../engine/crates/core/src/erreur.rs", import.meta.url), "utf8");
    const codes = [...source.matchAll(/ErreurMoteur::\w+(?: \{ \.\. \})? => "([A-Z_]+)"/g)].map((m) => m[1]);
    expect(codes.length).toBeGreaterThan(0);
    expect([...codes].sort()).toEqual([...CODES_MOTEUR].sort());
  });
});
