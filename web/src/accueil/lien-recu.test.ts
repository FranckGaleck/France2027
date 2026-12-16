// Lien reçu par l'accueil mobile : grammaire exacte du fragment de défi, rejet en bloc, adresse partagée qui garde
// le fragment accepté et rien d'autre de l'URL (ADR 0010, points 1.9, 3.2 et 3.5).

import { describe, expect, it } from "vitest";
import { generateur } from "../moteur/outils-test";
import { adresseAPartager, lireLienRecu } from "./lien-recu";

const VERSION = { origin: "https://exemple.invalid", pathname: "/v/7/" };

describe("lecture du fragment", () => {
  it.each(["", "#", "#/", "#/jeu", "#defi/B28-7-0000-01ZB"])("« %s » : aucun défi", (f) => {
    expect(lireLienRecu(f)).toEqual({ nature: "aucun" });
  });

  it.each(["#/defi/B28-7-0000-01ZB", "#/defi/B28-7-0000-01ZB/1ABCDEFGHJKMNPQRSTVWXYZ01"])("accepte %s", (f) => {
    expect(lireLienRecu(f)).toEqual({ nature: "defi", code: "B28-7-0000-01ZB", fragment: f });
  });

  it.each([
    ["casse", "#/defi/b28-7-0000-01zb"],
    ["scénario inconnu", "#/defi/X99-7-0000-01ZB"],
    ["lettre U (Crockford)", "#/defi/B28-7-0000-01ZU"],
    ["version nulle", "#/defi/B28-0-0000-01ZB"],
    ["champ en trop", "#/defi/B28-7-0000-01ZB/1AB/CD"],
    ["bilan d'une autre version", "#/defi/B28-7-0000-01ZB/2AB"],
    ["HTML", "#/defi/<img src=x onerror=alert(1)>"],
    ["espace", "#/defi/B28-7-0000-01ZB%20"],
    ["trop long", `#/defi/B28-7-0000-01ZB/1${"A".repeat(60)}`],
  ])("rejette en bloc : %s", (_nom, f) => {
    expect(lireLienRecu(f)).toEqual({ nature: "illisible" });
  });

  it("ne renvoie jamais un texte de l'URL hors de la forme canonique (10 000 fragments mutés)", () => {
    const tirer = generateur(2027);
    const alphabet = Array.from("#/defiB28-70ZUz1<>\"' %&?=.ÀÉ\n");
    const base = "#/defi/B28-7-0000-01ZB/1ABCD";
    for (let i = 0; i < 10_000; i++) {
      const car = Array.from(base);
      const n = 1 + (tirer() % 4);
      for (let j = 0; j < n; j++) {
        const pos = tirer() % (car.length + 1);
        const c = alphabet[tirer() % alphabet.length] ?? "#";
        if (tirer() % 2 === 0) car.splice(pos, 1, c);
        else car.splice(pos, 0, c);
      }
      const f = car.join("");
      const lien = lireLienRecu(f);
      if (lien.nature === "defi") {
        expect(lien.code).toMatch(/^B28-[1-9][0-9]{0,5}-[0-9A-HJKMNP-TV-Z]{4}-[0-9A-HJKMNP-TV-Z]{4}$/);
        expect(lien.fragment).toMatch(/^#\/defi\/[A-Z0-9-]+(?:\/1[0-9A-HJKMNP-TV-Z]+)?$/);
        expect(lien.fragment.length).toBeLessThanOrEqual(80);
      }
    }
  });
});

describe("adresse partagée", () => {
  it("adresse de la version, fragment du défi compris", () => {
    expect(adresseAPartager(VERSION, lireLienRecu("#/defi/B28-7-0000-01ZB"))).toBe(
      "https://exemple.invalid/v/7/#/defi/B28-7-0000-01ZB",
    );
  });

  it("sans défi reconnu : l'adresse de la version seule", () => {
    expect(adresseAPartager(VERSION, lireLienRecu("#/defi/<b>"))).toBe("https://exemple.invalid/v/7/");
    expect(adresseAPartager(VERSION, lireLienRecu("#autre"))).toBe("https://exemple.invalid/v/7/");
  });
});
