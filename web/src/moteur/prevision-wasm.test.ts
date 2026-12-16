// Pont A4a sur le vrai module WASM sous Node (ADR 0003-A4a, point 19) : parallèle = séquentiel au bit près avec un
// groupe de K = 1, 2 et 4 Workers (chacun sa propre instance WASM, ordre d'arrivée mélangé), session de haut niveau,
// refus structurés dans les deux sens. Fixtures du moteur avec un ensemble de 30 conseillers (repli des tests,
// comme `engine/crates/api/tests/commun`). Sauté si le module n'est pas construit, sauf avec F2027_EXIGER_MOTEUR=1
// (le test de présence est dans `integration.test.ts`).

import { beforeAll, describe, expect, it } from "vitest";
import type { ClientMoteur } from "./client";
import type { ModuleMoteur } from "./executeur";
import { concatenerMembres } from "./executeur";
import type { ProgressionMembre } from "./groupe-prevision";
import {
  chargerModule,
  clientMoteur,
  erreurDe,
  FIXTURES,
  FIXTURES_ENSEMBLE,
  groupeEnMemoire,
  moteurConstruit,
} from "./outils-test";
import { SessionPartie } from "./session";
import type { Horizon, Lot } from "./types";
import { LOT_BASE } from "./types";

const GRAINE = "0000-01ZB";
const TAUX_2 = "fiscal.ir.bareme.tranche_2.taux";
const SEUIL_2 = "fiscal.ir.bareme.tranche_2.seuil";
const texte = (changements: [string, number][]): Lot => ({
  nature: "TexteOrdinaire",
  changements: changements.map(([id, valeur]) => ({ id, valeur })),
});
const VARIANTE = texte([
  [TAUX_2, 0.15],
  [SEUIL_2, 12500],
]);
const BAISSE = texte([[TAUX_2, 0.1]]);

const SCENARIOS: readonly (readonly [Lot, Horizon])[] = [
  [LOT_BASE, "Ans3"],
  [LOT_BASE, "Ans10"],
  [VARIANTE, "Ans3"],
  [BAISSE, "Ans3"],
  [VARIANTE, "Ans10"],
];

describe.runIf(moteurConstruit)("prévision d'ensemble par le groupe de Workers (WASM réel)", () => {
  let moduleMoteur: ModuleMoteur;
  const instances = new Map<string, ModuleMoteur>();

  async function modules(k: number): Promise<ModuleMoteur[]> {
    const liste: ModuleMoteur[] = [];
    for (let i = 1; i <= k; i++) {
      const nom = `prevision-${String(k)}-${String(i)}`;
      let m = instances.get(nom);
      if (m === undefined) {
        m = await chargerModule(nom);
        instances.set(nom, m);
      }
      liste.push(m);
    }
    return liste;
  }

  beforeAll(async () => {
    moduleMoteur = await chargerModule("moteur-prevision");
  });

  it.each([1, 2, 4])("parallèle = séquentiel au bit près (K = %s, ordre d'arrivée mélangé)", async (k) => {
    const sequentiel = await clientMoteur(moduleMoteur, FIXTURES_ENSEMBLE);
    const parallele = await clientMoteur(moduleMoteur, FIXTURES_ENSEMBLE);
    await sequentiel.creerPartie(GRAINE);
    await parallele.creerPartie(GRAINE);
    const groupe = groupeEnMemoire(await modules(k), 1000 + k);
    for (const mois of [0, 1]) {
      if (mois === 1) {
        // Un texte déposé puis un mois passé : nouveau contexte, nouvelles prévisions.
        for (const c of [sequentiel, parallele]) {
          await c.appliquer({ type: "Deposer", lot: BAISSE });
          await c.avancerMois();
        }
      }
      const contexte = await parallele.contextePrevision();
      expect(contexte.membres).toBe(30);
      expect(contexte.empreinte).toBe(await sequentiel.empreinteContexte());
      expect(contexte.octets.byteLength).toBeGreaterThan(0);
      await groupe.diffuserContexte(contexte);
      for (const [lot, horizon] of SCENARIOS) {
        const progression: ProgressionMembre[] = [];
        const membres = await groupe.calculer(lot, horizon, { surMembre: (p) => progression.push(p) }).resultat;
        expect(progression.map((p) => p.recus)).toEqual(Array.from({ length: 30 }, (_, i) => i + 1));
        const integree = await parallele.integrerPrevision(lot, horizon, membres);
        const seq = await sequentiel.prevoir(lot, horizon);
        expect(JSON.stringify(integree), `${horizon} ${JSON.stringify(lot)}`).toBe(JSON.stringify(seq));
        expect(integree.membres).toBe(30);
        expect(integree.empreinte_contexte).toBe(contexte.empreinte);
        expect(await parallele.previsionEnCache(lot, horizon)).toEqual(integree);
      }
    }
    await groupe.fermer();
  });

  it("refuse un ensemble incomplet, désordonné, ou une variante avant sa base (PREVISION_INCOHERENTE)", async () => {
    const client = await clientMoteur(moduleMoteur, FIXTURES_ENSEMBLE);
    await client.creerPartie(GRAINE);
    const groupe = groupeEnMemoire(await modules(2), 5);
    await groupe.diffuserContexte(await client.contextePrevision());
    const variante = await groupe.calculer(VARIANTE, "Ans3").resultat;
    expect((await erreurDe(client.integrerPrevision(VARIANTE, "Ans3", variante))).code).toBe("PREVISION_INCOHERENTE");
    const base = await groupe.calculer(LOT_BASE, "Ans3").resultat;
    const desordre = [...base];
    [desordre[0], desordre[1]] = [base[1] ?? new Uint8Array(), base[0] ?? new Uint8Array()];
    expect((await erreurDe(client.integrerPrevision(LOT_BASE, "Ans3", desordre))).code).toBe("PREVISION_INCOHERENTE");
    expect((await erreurDe(client.integrerPrevision(LOT_BASE, "Ans3", base.slice(1)))).code).toBe(
      "PREVISION_INCOHERENTE",
    );
    await client.integrerPrevision(LOT_BASE, "Ans3", base);
    expect((await client.integrerPrevision(VARIANTE, "Ans3", variante)).membres).toBe(30);
    await groupe.fermer();
  });

  it("concatène les membres dans l'ordre avec leurs longueurs", () => {
    const { octets, longueurs } = concatenerMembres([new Uint8Array([1, 2]), new Uint8Array([]), new Uint8Array([3])]);
    expect([...octets]).toEqual([1, 2, 3]);
    expect([...longueurs]).toEqual([2, 0, 1]);
  });

  it("refuse une prévision sans ensemble (paquet sans conseillers)", async () => {
    const client = await clientMoteur(moduleMoteur, FIXTURES);
    await client.creerPartie(GRAINE);
    expect((await client.contextePrevision()).membres).toBe(0);
    const session = await SessionPartie.ouvrir(client, groupeEnMemoire(await modules(2), 3), { graine: GRAINE });
    await session.preparation;
    expect((await erreurDe(session.prevoir(VARIANTE, "Ans3"))).code).toBe("PREVISION_INCOHERENTE");
    await session.fermer();
  });

  describe("session de haut niveau", () => {
    async function ouvrir(avecGroupe: boolean): Promise<SessionPartie> {
      const moteur = await clientMoteur(moduleMoteur, FIXTURES_ENSEMBLE);
      const groupe = avecGroupe ? groupeEnMemoire(await modules(2), 77) : null;
      return SessionPartie.ouvrir(moteur, groupe, { graine: GRAINE });
    }

    it("prépare les bases, sert le brouillon, prévoit, dépose et passe le mois comme le repli séquentiel", async () => {
      const session = await ouvrir(true);
      const repli = await ouvrir(false);
      expect(session.vue.mois).toBe(0);
      expect(session.info.graine).toBe(GRAINE);
      // Préparation en fond, dans l'ordre du moteur : bases Ans3 puis Ans10 en cache.
      await session.preparation;
      for (const { lot, horizon } of await session.moteur.previsionsAPreparer()) {
        expect(await session.moteur.previsionEnCache(lot, horizon), horizon).not.toBeNull();
      }
      // Brouillon : immédiat et bornes en une passe.
      const b = await session.brouillon(VARIANTE);
      expect(b.immediat.refus).toBeNull();
      expect(b.immediat.effet_mecanique?.nature).toBe("mecanique_avant_comportements");
      expect([...b.bornes.keys()].sort()).toEqual([SEUIL_2, TAUX_2]);
      expect(b.erreursBornes.size).toBe(0);
      const inconnu = await session.brouillon(texte([["inconnu.x", 1]]));
      expect(inconnu.immediat.refus?.motif).toBe("PARAMETRE_INCONNU");
      expect(inconnu.erreursBornes.size + inconnu.bornes.size).toBe(1);
      // Prévision : progression par membre, même résultat que le repli séquentiel.
      const progression: ProgressionMembre[] = [];
      const p = await session.prevoir(VARIANTE, "Ans3", { surMembre: (x) => progression.push(x) });
      expect(progression).toHaveLength(30);
      expect(JSON.stringify(p)).toBe(JSON.stringify(await repli.prevoir(VARIANTE, "Ans3")));
      // Version déjà prévue : servie par le cache, sans membre.
      const encore: ProgressionMembre[] = [];
      expect(await session.prevoir(VARIANTE, "Ans3", { surMembre: (x) => encore.push(x) })).toEqual(p);
      expect(encore).toHaveLength(0);
      // Coût affiché = coût payé = prix rangé au journal.
      const affiche = await session.prix(VARIANTE);
      expect(await session.deposer(VARIANTE)).toEqual(affiche);
      expect((await session.moteur.journal()).at(-1)?.prix).toEqual(affiche);
      await repli.deposer(VARIANTE);
      // Mois suivant : nouveau contexte, préparation relancée, même état que le repli.
      const passe = await session.passerMois();
      const passeRepli = await repli.passerMois();
      expect(passe.empreinte).toBe(passeRepli.empreinte);
      expect(passe.vue.mois).toBe(1);
      expect(passe.vue.parlement.textes).toHaveLength(1);
      expect(await session.moteur.previsionEnCache(VARIANTE, "Ans3")).toBeNull();
      await session.preparation;
      expect(await session.moteur.previsionEnCache(LOT_BASE, "Ans3")).not.toBeNull();
      expect(JSON.stringify(await session.prevoir(BAISSE, "Ans10"))).toBe(
        JSON.stringify(await repli.prevoir(BAISSE, "Ans10")),
      );
      await session.fermer();
      await repli.fermer();
    });

    it("annule la variante précédente quand le brouillon change", async () => {
      const session = await ouvrir(true);
      await session.preparation;
      const premiere = erreurDe(session.prevoir(VARIANTE, "Ans3"));
      const seconde = session.prevoir(BAISSE, "Ans3");
      expect((await premiere).code).toBe("PREVISION_ANNULEE");
      expect((await seconde).membres).toBe(30);
      expect(await session.moteur.previsionEnCache(VARIANTE, "Ans3")).toBeNull();
      await session.fermer();
    });

    it("annule les prévisions en cours au passage du mois", async () => {
      const session = await ouvrir(true);
      const enCours = erreurDe(session.prevoir(VARIANTE, "Ans10"));
      await session.passerMois();
      expect((await enCours).code).toBe("PREVISION_ANNULEE");
      expect((await session.prevoir(VARIANTE, "Ans3")).membres).toBe(30);
      await session.fermer();
    });

    it("clôt la partie au mois 12 et ouvre la révélation", async () => {
      const session = await ouvrir(true);
      expect((await erreurDe(session.revelation())).code).toBe("PARTIE_EN_COURS");
      const avant = await erreurDe(session.terminer());
      expect(avant.code).toBe("REFUS");
      expect(avant.refus?.motif).toBe("HORS_CALENDRIER");
      for (let i = 0; i < 12; i++) await session.passerMois();
      const prix = await session.terminer();
      expect(prix.complet).toBe(true);
      expect(session.vue.terminee).toBe(true);
      expect((await session.revelation()).parametres.length).toBeGreaterThan(0);
      expect((await session.ecartReelStatuQuo()).mois).toBe(12);
      expect((await erreurDe(session.passerMois())).code).toBe("PARTIE_TERMINEE");
      const refus = await erreurDe(session.deposer(BAISSE));
      expect(refus.refus?.motif).toBe("PARTIE_TERMINEE");
      await session.fermer();
    });
  });

  describe("coût affiché = coût débité (ADR 0003-A4a, point 19)", () => {
    it.each([
      [TAUX_2, 0.12, "hausse"],
      [TAUX_2, 0.1, "baisse"],
      [SEUIL_2, 12000, "hausse"],
      [SEUIL_2, 11000, "baisse"],
    ] as const)("%s = %s (%s) : prix affiché = prix payé = prix au journal = ressources débitées", async (id, valeur, sens) => {
      expect(["hausse", "baisse"]).toContain(sens);
      for (const avecGroupe of [true, false]) {
        const moteur = await clientMoteur(moduleMoteur, FIXTURES_ENSEMBLE);
        const groupe = avecGroupe ? groupeEnMemoire(await modules(2), 41) : null;
        const session = await SessionPartie.ouvrir(moteur, groupe, { graine: GRAINE });
        const lot = texte([[id, valeur]]);
        // Avec groupe : le cache des prévisions est rempli avant de lire le prix (le moteur peut s'en servir) ;
        // sans groupe : cache vide. Les deux prix doivent être égaux au prix payé.
        if (avecGroupe) {
          await session.preparation;
          await session.prevoir(lot, "Ans3");
        }
        const affiche = await session.prix(lot);
        const immediat = await moteur.prixImmediat({ type: "Deposer", lot });
        expect(affiche.complet).toBe(true);
        expect(immediat.complet).toBe(false);
        expect(immediat.capital_politique.rejet_prevu).toBeNull();
        const avant = session.vue.ressources;
        const paye = await session.deposer(lot);
        expect(paye).toEqual(affiche);
        expect((await moteur.journal()).at(-1)).toEqual({ mois: 0, commande: { type: "Deposer", lot }, prix: affiche });
        const apres = (await session.passerMois()).vue.ressources;
        // Variation lue dans la vue du moteur, comparée en entiers au prix affiché (aucun calcul de prix ici).
        expect(avant.capital_politique - apres.capital_politique).toBe(affiche.capital_politique.total);
        await session.fermer();
      }
    });
  });

  describe("refus structurés dans les deux sens", () => {
    let client: ClientMoteur;

    beforeAll(async () => {
      client = await clientMoteur(moduleMoteur, FIXTURES_ENSEMBLE);
      await client.creerPartie(GRAINE);
    });

    it("accepte min et max de bornes et refuse un pas au-delà avec la contrainte de la borne", async () => {
      const vue = await client.vueJoueur();
      let verifies = 0;
      for (const { id } of vue.legislation) {
        const brouillon = texte([]);
        let b;
        try {
          b = await client.bornes(id, brouillon);
        } catch (e) {
          // Paramètre légal non exposé au joueur : refus structuré, pas de bornes.
          const refus = (e as { refus?: { motif: string } | null }).refus;
          expect(refus?.motif, id).toBe("PARAMETRE_NON_MODIFIABLE");
          continue;
        }
        expect(b.min <= b.valeur_courante && b.valeur_courante <= b.max, id).toBe(true);
        for (const v of [b.min, b.max]) {
          await client.prix({ type: "Deposer", lot: texte([[id, v]]) });
        }
        const q = b.quantum;
        if (q === null) continue;
        for (const [v, borne, limite] of [
          [b.min - q, "min", b.min],
          [b.max + q, "max", b.max],
        ] as const) {
          const rapport = limite / q;
          // Bord de la grille du pas (|k| = 2^53, ADR 0003-A1) : pas de valeur au-delà, pas de contrainte.
          if ((rapport < 0 ? -rapport : rapport) >= 9007199254740992) {
            expect(b.contraintes.some((c) => c.borne === borne)).toBe(false);
            continue;
          }
          const e = await erreurDe(client.prix({ type: "Deposer", lot: texte([[id, v]]) }));
          const refus = e.refus;
          expect(refus, `${id} ${borne}`).not.toBeNull();
          expect(["HORS_BORNE", "INCOHERENCE"]).toContain(refus?.motif);
          const contrainte = b.contraintes.find((c) => c.borne === borne);
          expect(refus?.contrainte, `${id} ${borne}`).toBe(contrainte?.id_contrainte);
          expect(refus?.admissible?.min).toBe(b.min);
          expect(refus?.admissible?.max).toBe(b.max);
          expect(refus?.valeur_demandee).toBe(v);
        }
        verifies += 1;
      }
      expect(verifies).toBeGreaterThan(10);
    });

    it("n'inscrit pas une commande refusée et ne change pas l'état", async () => {
      const journal = await client.journal();
      const empreinte = await client.empreinte();
      for (const valeur of [1.5, -0.5]) {
        const e = await erreurDe(client.appliquer({ type: "Deposer", lot: texte([[TAUX_2, valeur]]) }));
        expect(e.code).toBe("REFUS");
        expect(e.refus?.motif).toBe("HORS_BORNE");
        expect(e.refus?.contrainte).toBe("unite.part");
      }
      expect(await client.journal()).toEqual(journal);
      expect(await client.empreinte()).toBe(empreinte);
    });
  });
}, 120_000);
