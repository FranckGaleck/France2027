// Contrat de messages client ↔ Worker et conversion des erreurs, sans navigateur ni WASM : l'exécuteur tourne sur
// un module factice, derrière un canal en mémoire (clonage structuré comme postMessage).

import { describe, expect, it } from "vitest";
import { canalMemoire } from "./canal-memoire";
import type { CanalMoteur } from "./client";
import { ClientMoteur } from "./client";
import { ErreurMoteur } from "./erreurs";
import type { ModuleMoteur, PartieWasm } from "./executeur";
import { ExecuteurMoteur } from "./executeur";
import type { Reponse, Requete } from "./messages";
import { estRequete, TYPES_REQUETES } from "./messages";
import type { DonneesBrutes } from "./types";

const PRIX_NUL = {
  capital_politique: { base: 0, rejet_prevu: 0, ralliement: 0, total: 0 },
  capacite: { points: 0, debut: null, liberation: null },
  places: { nombre: 0, jusqu_a: null },
  depense_euros: 0,
  complet: true,
};

const REFUS_LOT_VIDE = {
  motif: "LOT_VIDE",
  parametre: null,
  contrainte: null,
  detail: "lot vide",
  valeur_demandee: null,
  admissible: null,
  unite: null,
  parametres: [],
  ressource: null,
  requis: null,
  disponible: null,
  date_possible: null,
  question: null,
};

const OCTETS: DonneesBrutes = {
  menages: new TextEncoder().encode('{"format":"france2027.menages","millesime":2024}'),
  params: new Uint8Array([2]),
  territoires: new Uint8Array([3]),
};

/** Module factice : reproduit la surface du WASM et la forme de ses erreurs (`CODE: message`). */
function moduleFactice() {
  const journalFree: string[] = [];
  class Partie implements PartieWasm {
    private moisCourant = 0;
    private readonly commandes: string[] = [];
    readonly integrations: { lot: string; horizon: string; octets: number[]; longueurs: number[] }[] = [];
    constructor(
      _m: Uint8Array,
      _p: Uint8Array,
      _t: Uint8Array,
      private readonly g: string,
    ) {
      if (g === "panique") throw new WebAssembly.RuntimeError("unreachable");
      if (g.includes("!")) throw new Error(`GRAINE_INVALIDE: caractère « ! » hors de l'alphabet`);
    }
    static charger(s: Uint8Array): Partie {
      if (s[0] !== 7) throw new Error("PAQUET_DIFFERENT: paquet différent");
      return new Partie(OCTETS.menages, OCTETS.params, OCTETS.territoires, "0000-0007");
    }
    static rejouer(s: Uint8Array): Partie {
      if (s[0] !== 7) throw new Error("REJEU_DIVERGENT: divergence au mois 1");
      return Partie.charger(s);
    }
    free(): void {
      journalFree.push(this.g);
    }
    appliquer(json: string): string {
      const prix = this.prix(json);
      this.commandes.push(json);
      return prix;
    }
    prix(json: string): string {
      const c = JSON.parse(json) as { type?: string; lot?: { changements?: unknown[] } };
      if (c.type === "Deposer" && c.lot?.changements?.length === 0) {
        throw new Error(`REFUS: ${JSON.stringify({ ...REFUS_LOT_VIDE })}`);
      }
      if (c.type !== "FixerParametreLegal" && c.type !== "Deposer") throw new Error("COMMANDE_INVALIDE: type inconnu");
      return JSON.stringify(PRIX_NUL);
    }
    prixImmediat(json: string): string {
      JSON.parse(this.prix(json));
      return JSON.stringify({ ...PRIX_NUL, capital_politique: { ...PRIX_NUL.capital_politique, rejet_prevu: null }, complet: false });
    }
    bornes(id: string): string {
      return JSON.stringify({ id, unite: "part", quantum: 0.0001, valeur_courante: 0.11, min: 0, max: 1, contraintes: [] });
    }
    immediat(lot: string): string {
      return JSON.stringify({ lot: JSON.parse(lot) as unknown, empreinte_lot: "l0", regles: [], refus: null, effet_mecanique: null, prix: PRIX_NUL });
    }
    vueJoueur(): string {
      return JSON.stringify({ mois: this.moisCourant, conseillers: { membres: 3, revision: 0 } });
    }
    contextePrevision(): Uint8Array {
      return new Uint8Array([this.moisCourant, 1, 2]);
    }
    empreinteContexte(): string {
      return `c${String(this.moisCourant)}`;
    }
    previsionsAPreparer(): string {
      return '[{"lot":{"nature":"Base","changements":[]},"horizon":"Ans3"}]';
    }
    previsionEnCache(): string | undefined {
      return undefined;
    }
    integrerPrevision(lot: string, horizon: string, octets: Uint8Array, longueurs: Uint32Array): string {
      this.integrations.push({ lot, horizon, octets: [...octets], longueurs: [...longueurs] });
      return '{"membres":3}';
    }
    prevoir(): string {
      return '{"membres":3}';
    }
    terminer(): string {
      throw new Error(`REFUS: ${JSON.stringify({ ...REFUS_LOT_VIDE, motif: "HORS_CALENDRIER", contrainte: "calendrier.terminer" })}`);
    }
    estTerminee(): boolean {
      return false;
    }
    revelation(): string {
      throw new Error("PARTIE_EN_COURS: la partie n'est pas terminée");
    }
    ecartReelStatuQuo(): string {
      throw new Error("PARTIE_EN_COURS: la partie n'est pas terminée");
    }
    avancerMois(): string {
      this.moisCourant += 1;
      return `e${String(this.moisCourant)}`;
    }
    mois(): number {
      return this.moisCourant;
    }
    graine(): string {
      return this.g.toUpperCase();
    }
    empreinte(): string {
      return `e${String(this.moisCourant)}`;
    }
    empreinteDonnees(): string {
      return "d0";
    }
    empreintes(): string {
      return JSON.stringify(["e0"]);
    }
    journal(): string {
      return `[${this.commandes.map((c) => `{"mois":0,"commande":${c},"prix":${JSON.stringify(PRIX_NUL)}}`).join(",")}]`;
    }
    sauver(): Uint8Array {
      return new Uint8Array([7, 7, 7]);
    }
    agregatsTerritoires(): string {
      return '[{"id":"FR1","foyers_synthetiques":1,"foyers_representes":2.5,"revenu_apres_ir_median_euros":null,"ir_droits_simples_total_euros":null}]';
    }
    agregatNational(): string {
      return '{"foyers_synthetiques":1,"foyers_representes":2.5,"revenu_apres_ir_median_euros":null,"ir_droits_simples_total_euros":null}';
    }
    sortiesFoyers(): string {
      return '{"id":[1],"poids":[2.5]}';
    }
  }
  const module: ModuleMoteur = {
    Partie,
    bancLibm: () => '{"sorties":[1.5],"empreinte":"b0"}',
    bancMath: () => '{"sorties":[2.5],"empreinte":"m0"}',
    prevoirMembre: (_c, m) => new Uint8Array([m]),
    resumeMembre: (o) => JSON.stringify({ m: o[0], empreinte_contexte: "c0", empreinte_lot: "l0", horizon: "Ans3" }),
    graineTexte: (v) => (v < 0 ? (() => { throw new Error("GRAINE_INVALIDE: négatif"); })() : "0000-0000"),
    normaliserGraine: (t) => t.toUpperCase(),
    versionMoteur: () => "0.0.0-factice",
  };
  return { module, journalFree };
}

function monter(options: { donnees?: boolean } = {}) {
  const { module, journalFree } = moduleFactice();
  const chargements: string[] = [];
  const executeur = new ExecuteurMoteur(module, (base) => {
    chargements.push(base);
    return Promise.resolve(OCTETS);
  });
  const client = new ClientMoteur(canalMemoire(executeur), {
    baseDonnees: options.donnees === false ? null : "http://exemple.invalid/",
  });
  return { client, executeur, journalFree, chargements };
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

describe("contrat de messages", () => {
  it("initialise le Worker et renvoie la version du moteur", async () => {
    const { client } = monter();
    expect(await client.pret).toEqual({ versionMoteur: "0.0.0-factice" });
  });

  it("couvre chaque type de requête une fois", () => {
    expect(new Set(TYPES_REQUETES).size).toBe(TYPES_REQUETES.length);
    expect(TYPES_REQUETES).toContain("creerPartie");
    expect(TYPES_REQUETES).toContain("fermer");
  });

  it("reconnaît la forme d'une requête", () => {
    expect(estRequete({ id: 1, type: "avancerMois" })).toBe(true);
    expect(estRequete({ id: 1.5, type: "avancerMois" })).toBe(false);
    expect(estRequete({ id: 1, type: "inconnu" })).toBe(false);
    expect(estRequete(null)).toBe(false);
  });

  it("déroule une partie : création, commande, mois, journal, agrégats", async () => {
    const { client } = monter();
    const info = await client.creerPartie("ab12-cd34");
    expect(info).toEqual({
      graine: "AB12-CD34",
      mois: 0,
      empreinte: "e0",
      empreinteDonnees: "d0",
      millesimeDonnees: 2024,
    });
    expect(await client.appliquer({ type: "FixerParametreLegal", id: "x.y", valeur: 0.1 })).toEqual(PRIX_NUL);
    expect(await client.avancerMois()).toBe("e1");
    expect(await client.journal()).toEqual([
      { mois: 0, commande: { type: "FixerParametreLegal", id: "x.y", valeur: 0.1 }, prix: PRIX_NUL },
    ]);
    expect(await client.empreintes()).toEqual(["e0"]);
    expect((await client.agregatsTerritoires())[0]?.id).toBe("FR1");
    expect((await client.agregatNational()).revenu_apres_ir_median_euros).toBeNull();
    expect((await client.sortiesFoyers()).poids).toEqual([2.5]);
    expect(await client.bancLibm()).toEqual({ sorties: [1.5], empreinte: "b0" });
    expect(await client.normaliserGraine("ab")).toBe("AB");
  });

  it("charge les fichiers une seule fois, à la première partie", async () => {
    const { client, chargements } = monter();
    await client.creerPartie("0000-0001");
    await client.creerPartie("0000-0002");
    expect(chargements).toEqual(["http://exemple.invalid/"]);
  });

  it("préfère les octets fournis au chargement par URL", async () => {
    const { client, chargements } = monter();
    await client.fournirDonnees(OCTETS);
    await client.creerPartie("0000-0001");
    expect(chargements).toEqual([]);
  });

  it("associe chaque réponse à sa requête quand plusieurs sont en vol", async () => {
    const { client } = monter();
    const [a, b, c] = await Promise.all([client.normaliserGraine("a"), client.versionMoteur(), client.normaliserGraine("c")]);
    expect([a, b, c]).toEqual(["A", "0.0.0-factice", "C"]);
    expect(client.requetesEnAttente).toBe(0);
  });

  it("transfère la sauvegarde et la recharge", async () => {
    const { client } = monter();
    await client.creerPartie("0000-0001");
    const s = await client.sauver();
    expect([...s]).toEqual([7, 7, 7]);
    expect((await client.charger(s)).graine).toBe("0000-0007");
    expect((await client.rejouer(s)).graine).toBe("0000-0007");
  });
});

describe("erreurs relayées", () => {
  it("convertit l'erreur du moteur en ErreurMoteur typée", async () => {
    const { client } = monter();
    const e = await erreurDe(client.creerPartie("00!0"));
    expect(e.code).toBe("GRAINE_INVALIDE");
    expect(e.detail).toContain("hors de l'alphabet");
  });

  it("relaie les codes de commande, de sauvegarde et de rejeu", async () => {
    const { client } = monter();
    await client.creerPartie("0000-0001");
    const commande = { type: "Autre", id: "x", valeur: 1 } as unknown as Parameters<ClientMoteur["appliquer"]>[0];
    expect((await erreurDe(client.appliquer(commande))).code).toBe("COMMANDE_INVALIDE");
    expect((await erreurDe(client.charger(new Uint8Array([1])))).code).toBe("PAQUET_DIFFERENT");
    expect((await erreurDe(client.rejouer(new Uint8Array([1])))).code).toBe("REJEU_DIVERGENT");
    expect((await erreurDe(client.graineTexte(-1))).code).toBe("GRAINE_INVALIDE");
  });

  it("refuse un menages.json sans millésime (DONNEES_INVALIDES) et garde le paquet précédent", async () => {
    const { client } = monter();
    await client.fournirDonnees(OCTETS);
    const sansMillesime = { ...OCTETS, menages: new TextEncoder().encode('{"format":"france2027.menages"}') };
    const e = await erreurDe(client.fournirDonnees(sansMillesime));
    expect(e.code).toBe("DONNEES_INVALIDES");
    expect(e.detail).toContain("millesime");
    expect((await client.creerPartie("0000-0001")).millesimeDonnees).toBe(2024);
  });

  it("lit le millésime aussi au chargement par URL", async () => {
    const { module } = moduleFactice();
    const executeur = new ExecuteurMoteur(module, () =>
      Promise.resolve({ ...OCTETS, menages: new TextEncoder().encode('{"millesime":"2024"}') }),
    );
    const client = new ClientMoteur(canalMemoire(executeur), { baseDonnees: "http://exemple.invalid/" });
    expect((await erreurDe(client.chargerDonnees())).code).toBe("DONNEES_INVALIDES");
  });

  it("refuse une opération sans partie (AUCUNE_PARTIE)", async () => {
    const { client } = monter();
    expect((await erreurDe(client.avancerMois())).code).toBe("AUCUNE_PARTIE");
  });

  it("signale l'absence de données (DONNEES_ABSENTES) et laisse le client utilisable", async () => {
    const { client } = monter({ donnees: false });
    expect((await erreurDe(client.creerPartie("0000-0001"))).code).toBe("DONNEES_ABSENTES");
    expect(await client.versionMoteur()).toBe("0.0.0-factice");
  });

  it("garde la partie précédente si la nouvelle échoue", async () => {
    const { client, journalFree } = monter();
    await client.creerPartie("0000-0001");
    await erreurDe(client.creerPartie("0!"));
    expect((await client.infoPartie()).graine).toBe("0000-0001");
    expect(journalFree).toEqual([]);
  });

  it("répond REQUETE_INVALIDE à un message hors contrat", async () => {
    const { executeur } = monter();
    const { reponse } = await executeur.traiter({ id: 9, type: "pirater" });
    expect(reponse).toEqual({ id: 9, ok: false, erreur: { code: "REQUETE_INVALIDE", message: "message hors contrat" } });
    expect((await executeur.traiter("n'importe quoi")).reponse.id).toBe(-1);
  });

  it("met le moteur hors service après une panique WASM", async () => {
    const { client } = monter();
    expect((await erreurDe(client.creerPartie("panique"))).code).toBe("MOTEUR_INDISPONIBLE");
    expect((await erreurDe(client.versionMoteur())).code).toBe("MOTEUR_INDISPONIBLE");
  });
});

describe("cycle de vie", () => {
  it("libère la partie remplacée et la partie courante à la fermeture", async () => {
    const { client, journalFree } = monter();
    await client.creerPartie("0000-0001");
    await client.creerPartie("0000-0002");
    expect(journalFree).toEqual(["0000-0001"]);
    await client.fermer();
    expect(journalFree).toEqual(["0000-0001", "0000-0002"]);
    expect((await erreurDe(client.empreinte())).code).toBe("MOTEUR_FERME");
  });

  it("rejette les requêtes en vol si le Worker tombe", async () => {
    let panne: ((detail: string) => void) | null = null;
    const envoyees: Requete[] = [];
    const canal: CanalMoteur = {
      envoyer: (r) => envoyees.push(r),
      ecouter: (_surReponse: (r: Reponse) => void, surPanne) => {
        panne = surPanne;
      },
      fermer: () => undefined,
    };
    const client = new ClientMoteur(canal, { baseDonnees: null });
    const enVol = client.avancerMois();
    expect(envoyees.map((r) => r.type)).toEqual(["initialiser", "avancerMois"]);
    expect(envoyees.map((r) => r.id)).toEqual([1, 2]);
    (panne as unknown as (d: string) => void)("Worker du moteur en erreur : boum");
    const e = await erreurDe(enVol);
    expect(e.code).toBe("MOTEUR_INDISPONIBLE");
    expect(e.detail).toContain("boum");
    expect((await erreurDe(client.pret)).code).toBe("MOTEUR_INDISPONIBLE");
    expect(client.requetesEnAttente).toBe(0);
  });
});
