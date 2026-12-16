// Sauvegarde automatique (ADR 0007, points 2.2, 2.3 et 2.5) : rotation de trois emplacements, sauvegardes
// manuelles hors rotation, magique et version lues dans les octets, entête à côté des octets.

import { describe, expect, it } from "vitest";
import { ecrireSauvegarde, emplacementAuto, IDS_AUTO, plusRecente, versionFormat } from "./rotation";
import { creerStockageMemoire } from "./stockage-memoire";

const octets = (version: number, corps = 0): Uint8Array =>
  new Uint8Array([...new TextEncoder().encode("F2027SAV"), version & 0xff, version >> 8, corps]);

const description = (mois: number) => ({
  nom: `mois ${String(mois)}`,
  version_jeu: "0.1.0",
  empreinte_donnees: "abc",
  graine: "0000-0001",
  mois,
});

describe("versionFormat", () => {
  it("lit la magique et la version u16 petit-boutiste", () => {
    expect(versionFormat(octets(2))).toBe(2);
    expect(versionFormat(octets(258))).toBe(258);
  });
  it("refuse des octets sans magique ou trop courts", () => {
    expect(versionFormat(new Uint8Array([1, 2, 3]))).toBeNull();
    expect(versionFormat(new TextEncoder().encode("PASUNESAVEGARDE"))).toBeNull();
  });
});

describe("rotation des sauvegardes automatiques", () => {
  it("remplit les trois emplacements, puis remplace toujours le plus ancien", async () => {
    const stockage = creerStockageMemoire();
    const ecrits: string[] = [];
    for (let mois = 1; mois <= 7; mois++) {
      const e = await ecrireSauvegarde(stockage, "auto", description(mois), octets(2, mois), 1000 + mois);
      ecrits.push(e.id);
    }
    expect(ecrits).toEqual(["auto-1", "auto-2", "auto-3", "auto-1", "auto-2", "auto-3", "auto-1"]);
    expect(stockage.taille).toBe(3);
    const liste = await stockage.lister();
    expect(liste.map((e) => e.mois).sort((a, b) => a - b)).toEqual([5, 6, 7]);
    expect(plusRecente(liste)?.mois).toBe(7);
    expect(await stockage.lire(plusRecente(liste)?.id ?? "")).toEqual(octets(2, 7));
  });

  it("ne dépend pas de l'horloge : un instant qui recule ne change ni l'ordre ni la plus récente", async () => {
    const stockage = creerStockageMemoire();
    await ecrireSauvegarde(stockage, "auto", description(1), octets(2), 5000);
    await ecrireSauvegarde(stockage, "auto", description(2), octets(2), 10);
    expect(plusRecente(await stockage.lister())?.mois).toBe(2);
  });

  it("garde les sauvegardes manuelles hors rotation", async () => {
    const stockage = creerStockageMemoire();
    const manuelle = await ecrireSauvegarde(stockage, "manuelle", description(1), octets(2), 1);
    for (let mois = 2; mois <= 6; mois++) await ecrireSauvegarde(stockage, "auto", description(mois), octets(2), mois);
    const liste = await stockage.lister();
    expect(liste.some((e) => e.id === manuelle.id && e.type === "manuelle")).toBe(true);
    expect(liste.filter((e) => e.type === "auto")).toHaveLength(3);
  });

  it("range l'entête à côté des octets, version lue dans les octets", async () => {
    const stockage = creerStockageMemoire();
    const e = await ecrireSauvegarde(stockage, "auto", description(3), octets(7), 42);
    expect(e).toMatchObject({ type: "auto", version_format: 7, ecrite_le: 42, graine: "0000-0001", mois: 3 });
    expect(await stockage.lire(e.id)).toEqual(octets(7));
  });

  it("refuse d'écrire des octets qui ne sont pas une sauvegarde du moteur", async () => {
    const stockage = creerStockageMemoire();
    await expect(ecrireSauvegarde(stockage, "auto", description(1), new Uint8Array(12), 1)).rejects.toThrow();
    expect(stockage.taille).toBe(0);
  });

  it("choisit un emplacement libre avant de remplacer", () => {
    expect(emplacementAuto([])).toBe(IDS_AUTO[0]);
  });
});
