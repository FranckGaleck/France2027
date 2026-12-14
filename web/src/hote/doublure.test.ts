import { describe, expect, it } from "vitest";
import { creerHoteDeTest, INSTANT_DE_TEST } from "./doublure";

describe("doublure de Hote", () => {
  it("horloge injectée et réglable", () => {
    const hote = creerHoteDeTest();
    expect(hote.horloge.semaineIsoUtc()).toBe("2027-W19");
    expect(INSTANT_DE_TEST).toBe(Date.parse("2027-05-10T12:00:00Z"));
    hote.regler(Date.parse("2027-01-01T08:00:00Z"));
    expect(hote.horloge.semaineIsoUtc()).toBe("2026-W53");
  });

  it("profil choisi, large par défaut", () => {
    expect(creerHoteDeTest().profil).toBe("large");
    expect(creerHoteDeTest({ profil: "mobile" }).profil).toBe("mobile");
  });

  it("capacités simulées et journal des appels", async () => {
    const sans = creerHoteDeTest();
    expect(await sans.partage.partager({ url: "u" })).toBe("indisponible");
    expect(await sans.partage.copierTexte("u")).toBe("indisponible");
    const avec = creerHoteDeTest({ capacites: { partagerLien: true, copierTexte: true }, reponsePartage: "annule" });
    expect(await avec.partage.partager({ url: "u" })).toBe("annule");
    expect(await avec.partage.copierTexte("u")).toBe("fait");
    expect(avec.appels).toEqual([
      { methode: "partager", contenu: { url: "u" } },
      { methode: "copierTexte", texte: "u" },
    ]);
  });
});
