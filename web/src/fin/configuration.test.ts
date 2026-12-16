import { describe, expect, it } from "vitest";
import { configurationFin } from "./configuration";

describe("configuration de l'écran de fin", () => {
  it("lit l'adresse Steam en paramètre de build, https seulement", () => {
    expect(configurationFin({}).adresseSteam).toBeNull();
    expect(configurationFin({ VITE_F2027_ADRESSE_STEAM: "https://exemple.invalid/app/1" }).adresseSteam).toBe("https://exemple.invalid/app/1");
    expect(configurationFin({ VITE_F2027_ADRESSE_STEAM: "javascript:alert(1)" }).adresseSteam).toBeNull();
    expect(configurationFin({ VITE_F2027_ADRESSE_STEAM: "http://exemple.invalid" }).adresseSteam).toBeNull();
  });

  it("n'invente ni domaine ni studio", () => {
    expect(configurationFin({})).toEqual({ adresseSteam: null, domaine: null, studio: null });
  });
});
