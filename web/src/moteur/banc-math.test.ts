// Banc mathématique (ADR 0003-A4a, point 7) sur le vrai module WASM sous Node : mêmes sorties, bit à bit, que
// l'hôte natif et Python (`engine/tests/reference/banc_math.json`). Sauté si le module n'est pas construit,
// sauf avec F2027_EXIGER_MOTEUR=1.

import { existsSync, readFileSync } from "node:fs";
import { beforeAll, describe, expect, it } from "vitest";

const urlWasm = new URL("./pkg/moteur_bg.wasm", import.meta.url);
const urlGlue = new URL("./pkg/moteur.js", import.meta.url);
const moteurConstruit = existsSync(urlWasm) && existsSync(urlGlue);

interface Temoin {
  indice: number;
  nature: string;
  bits: string;
  valeur: number;
}
interface ReferenceBancMath {
  taille: number;
  empreinte: string;
  temoins: Temoin[];
}

const reference = JSON.parse(
  readFileSync(new URL("../../../engine/tests/reference/banc_math.json", import.meta.url), "utf8"),
) as ReferenceBancMath;

function bits(x: number): string {
  const vue = new DataView(new ArrayBuffer(8));
  vue.setFloat64(0, x);
  return vue.getBigUint64(0).toString(16).padStart(16, "0");
}

describe.runIf(moteurConstruit)("banc mathématique WASM", () => {
  let bancMath: () => string;

  beforeAll(async () => {
    const pkg = (await import(/* @vite-ignore */ urlGlue.href)) as {
      initSync: (o: { module: Uint8Array }) => unknown;
      bancMath: () => string;
    };
    pkg.initSync({ module: new Uint8Array(readFileSync(urlWasm)) });
    bancMath = pkg.bancMath;
  });

  it("a la taille, l'empreinte et les témoins de l'hôte natif", () => {
    const banc = JSON.parse(bancMath()) as { sorties: number[]; empreinte: string };
    expect(banc.sorties.length).toBe(reference.taille);
    expect(banc.empreinte).toBe(reference.empreinte);
    for (const t of reference.temoins) {
      expect(bits(banc.sorties[t.indice] ?? Number.NaN), t.nature).toBe(t.bits);
    }
  });
});
