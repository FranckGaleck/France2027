// Boucle jouable sur le moteur réel (WASM dans Node, sans Worker ni réseau) : lancement, mois, sauvegarde
// automatique par l'hôte et « Reprendre », atelier (réponse immédiate, prévision, prix complet, dépôt), étiquette
// mécanique à la hausse et à la baisse, ensemble vide.

import { beforeAll, describe, expect, it } from "vitest";
import { creerHoteDeTest, type HoteDeTest } from "../hote/doublure";
import type { DonneesBrutes } from "../moteur/client";
import type { ModuleMoteur } from "../moteur/executeur";
import { avecParametresJeu, chargerModule, clientMoteur, FIXTURES, FIXTURES_ENSEMBLE, groupeEnMemoire, moteurConstruit } from "../moteur/outils-test";
import { SessionPartie, type Ouverture } from "../moteur/session";
import type { Minuterie } from "./atelier";
import { ETIQUETTE_MECANIQUE } from "./chiffre";
import { graineDepuisInstant, Jeu } from "./partie";
import { lignesEffet, termesBandeau } from "./vues";

/** Minuterie manuelle : les rappels programmés partent sur `toutLancer()`. */
function minuterieManuelle(): Minuterie & { toutLancer(): void } {
  let rappels: (() => void)[] = [];
  return {
    programmer(rappel) {
      rappels.push(rappel);
      return () => {
        rappels = rappels.filter((r) => r !== rappel);
      };
    },
    toutLancer() {
      const a = rappels;
      rappels = [];
      for (const r of a) r();
    },
  };
}

/** Attend que les promesses en cours se règlent (le moteur en mémoire répond en microtâches). */
async function attendre(condition: () => boolean, essais = 200): Promise<void> {
  for (let i = 0; i < essais && !condition(); i++) await new Promise((r) => setTimeout(r, 5));
  expect(condition()).toBe(true);
}

let module: ModuleMoteur;

function jeu(donnees: DonneesBrutes, hote: HoteDeTest, minuterie: Minuterie): Jeu {
  const ouvrir = async (o: Ouverture) => SessionPartie.ouvrir(await clientMoteur(module, donnees), null, o);
  return new Jeu({ hote, ouvrir, minuterie });
}

describe("graine d'une nouvelle partie", () => {
  it("est au format XXXX-XXXX, de 40 bits", () => {
    expect(graineDepuisInstant(0)).toBe("0000-0000");
    expect(graineDepuisInstant(2 ** 40 - 1)).toBe("ZZZZ-ZZZZ");
    expect(graineDepuisInstant(1_809_950_400_000)).toMatch(/^[0-9A-HJKMNP-TV-Z]{4}-[0-9A-HJKMNP-TV-Z]{4}$/);
  });
});

describe.runIf(moteurConstruit)("boucle jouable sur le moteur réel", () => {
  beforeAll(async () => {
    module = await chargerModule("boucle");
  });

  it("lancement en deux écrans, puis le mois 1", async () => {
    const j = jeu(FIXTURES_ENSEMBLE, creerHoteDeTest(), minuterieManuelle());
    await j.initialiser();
    expect(j.sauvegardeDisponible.value).toBeNull();
    await j.nouvellePartie();
    expect(j.phase.value).toBe("lancement");
    expect(j.vue.value?.mois).toBe(0);
    j.allerAuCap();
    expect(j.etape.value).toBe("famille");
    j.choisirFamille("ecologistes");
    j.allerAuCap();
    expect(j.etape.value).toBe("cap");
    j.graine.value = "0000-0001";
    await j.commencer();
    expect(j.phase.value).toBe("jeu");
    expect(j.sessionOuverte?.info.graine).toBe("0000-0001");
  });

  it("refuse une graine illisible sans quitter le lancement", async () => {
    const j = jeu(FIXTURES_ENSEMBLE, creerHoteDeTest(), minuterieManuelle());
    await j.nouvellePartie();
    j.graine.value = "pas une graine !";
    await j.commencer();
    expect(j.graineInvalide.value).toBe(true);
    expect(j.phase.value).toBe("lancement");
  });

  it("sauvegarde chaque mois et reprend la partie au même état", async () => {
    const hote = creerHoteDeTest();
    const j = jeu(FIXTURES_ENSEMBLE, hote, minuterieManuelle());
    await j.nouvellePartie();
    j.graine.value = "0000-0002";
    await j.commencer();
    await j.passerMois("mois_suivant");
    await j.passerMois("mois_suivant");
    expect(j.vue.value?.mois).toBe(2);
    expect(hote.stockage.taille).toBe(2);
    expect(j.message.value).toEqual({ nature: "sauvegarde", mois: 2 });
    expect(j.persistance.value).toBe("indisponible");
    const empreinte = await j.sessionOuverte?.moteur.empreinte();

    const reprise = jeu(FIXTURES_ENSEMBLE, hote, minuterieManuelle());
    await reprise.initialiser();
    expect(reprise.sauvegardeDisponible.value).toMatchObject({ type: "auto", mois: 2, graine: "0000-0002" });
    await reprise.reprendre();
    expect(reprise.phase.value).toBe("jeu");
    expect(reprise.vue.value?.mois).toBe(2);
    expect(await reprise.sessionOuverte?.moteur.empreinte()).toBe(empreinte);
  });

  it("« Jusqu'au prochain événement » s'arrête au mois de résultats, avec sa pause", async () => {
    const j = jeu(FIXTURES_ENSEMBLE, creerHoteDeTest(), minuterieManuelle());
    await j.nouvellePartie();
    await j.commencer();
    await j.passerMois("prochain_evenement");
    expect(j.vue.value?.mois_de_resultats).toBe(true);
    expect(j.pauses.value).toContain("publication");
    expect(j.avance.value).toBe(false);
  });

  it("« Sauvegarder et quitter » écrit une sauvegarde manuelle et revient au titre", async () => {
    const hote = creerHoteDeTest();
    const j = jeu(FIXTURES_ENSEMBLE, hote, minuterieManuelle());
    await j.nouvellePartie();
    await j.commencer();
    await j.sauvegarderEtQuitter();
    expect(j.phase.value).toBe("titre");
    expect(j.sauvegardeDisponible.value?.type).toBe("manuelle");
  });

  it("« Clore la partie » au mois 0 : refus du calendrier, la partie continue", async () => {
    const j = jeu(FIXTURES_ENSEMBLE, creerHoteDeTest(), minuterieManuelle());
    await j.nouvellePartie();
    await j.commencer();
    await j.terminer();
    expect(j.message.value).toEqual({ nature: "terminer_refus" });
    expect(j.phase.value).toBe("jeu");
  });

  it("atelier, en juillet : réponse immédiate, prévision des 30 conseillers, prix complet, dépôt", async () => {
    const minuterie = minuterieManuelle();
    const j = jeu(FIXTURES_ENSEMBLE, creerHoteDeTest(), minuterie);
    await j.nouvellePartie();
    await j.commencer();
    await j.passerMois("mois_suivant");
    expect(j.pauses.value).toContain("session_extraordinaire");
    const a = j.atelier;
    if (a === null) throw new Error("atelier absent");
    expect(a.depot.value).toEqual({ actif: false, raison: "atelier.raison.vide" });
    a.choisirTexte("juillet");
    const id = "fiscal.ir.bareme.tranche_3.taux";
    a.modifier(id, (a.valeur(id) ?? 0) + 0.01);
    await attendre(() => a.reponse.value?.version === a.version.value);
    expect(a.reponse.value?.valeur.immediat.effet_mecanique).not.toBeNull();
    expect(a.prevision.value.etat).toBe("attente");
    expect(a.depot.value.raison).toBe("atelier.raison.attente_prevision");
    minuterie.toutLancer();
    await attendre(() => a.prevision.value.etat !== "attente");
    // Pendant le calcul, la raison cite la progression (« 12 sur 30 »).
    expect(a.depot.value.raison).toBe("atelier.raison.en_cours");
    expect(a.depot.value.progression?.total).toBe(30);
    await attendre(() => a.depot.value.actif);
    expect(a.prevision.value.etat).toBe("faite");
    expect(a.prixComplet.value?.valeur.complet).toBe(true);
    // Préparer ne paie rien ; le brouillon reste.
    a.preparer();
    expect(a.prepares.value).toHaveLength(1);
    await a.deposer();
    expect(a.depose.value?.complet).toBe(true);
    expect(a.prepares.value).toHaveLength(0);
    // Le texte entre dans la file parlementaire au pas.
    await j.passerMois("mois_suivant");
    expect(j.vue.value?.parlement.textes).toHaveLength(1);
  });

  it("juin : le brouillon de juillet n'a pas de dépôt ; en juillet, la prévision de juin reste en gris pendant qu'elle est refaite", async () => {
    const minuterie = minuterieManuelle();
    const j = jeu(FIXTURES_ENSEMBLE, creerHoteDeTest(), minuterie);
    await j.nouvellePartie();
    await j.commencer();
    const a = j.atelier;
    if (a === null) throw new Error("atelier absent");
    a.choisirTexte("juillet");
    const id = "fiscal.ir.bareme.tranche_2.taux";
    a.modifier(id, (a.valeur(id) ?? 0) - 0.01);
    await attendre(() => a.prevision.value.etat === "attente");
    minuterie.toutLancer();
    await attendre(() => a.prixComplet.value !== null);
    // Juin : la fenêtre de dépôt du texte de juillet est fermée ; le mois d'ouverture vient du calendrier.
    expect(a.depot.value).toEqual({ actif: false, raison: "atelier.raison.fenetre", moisOuverture: 7 });
    const juin = a.prevision.value;
    if (juin.etat !== "faite") throw new Error("prévision de juin absente");
    a.preparer();
    await j.passerMois("mois_suivant");
    expect(a.prepares.value).toHaveLength(1);
    // L'objet du moteur est gardé tel quel, avec la date de juin.
    expect(a.previsionPrecedente.value?.prevision).toBe(juin.prevision);
    expect(a.previsionPrecedente.value?.date).toEqual({ annee: 2027, mois: 6 });
    await attendre(() => a.prevision.value.etat === "attente");
    minuterie.toutLancer();
    await attendre(() => a.depot.value.actif);
    expect(a.previsionPrecedente.value?.prevision).toBe(juin.prevision);
  });

  it("ensemble vide (données sans conseillers) : pas de prévision, le dépôt suit le prix complet du moteur", async () => {
    const minuterie = minuterieManuelle();
    const j = jeu(FIXTURES, creerHoteDeTest(), minuterie);
    await j.nouvellePartie();
    await j.commencer();
    const a = j.atelier;
    if (a === null) throw new Error("atelier absent");
    expect(j.vue.value?.conseillers.membres).toBe(0);
    // Septembre : brouillon du budget ; « Déposer » s'ouvre en octobre.
    for (let i = 0; i < 3; i++) await j.passerMois("mois_suivant");
    expect(j.vue.value?.date).toEqual({ annee: 2027, mois: 9 });
    a.choisirTexte("budget");
    const id = "fiscal.ir.bareme.tranche_4.taux";
    a.modifier(id, (a.valeur(id) ?? 0) + 0.02);
    await attendre(() => a.prevision.value.etat === "attente");
    minuterie.toutLancer();
    await attendre(() => a.prixComplet.value !== null);
    expect(a.prevision.value.etat).toBe("sans_ensemble");
    expect(a.depot.value).toEqual({ actif: false, raison: "atelier.raison.fenetre", moisOuverture: 10 });
    a.preparer();
    // Octobre : le dépôt attend une hypothèse de croissance, sans présélection.
    await j.passerMois("mois_suivant");
    expect(a.hypothese.value).toBeNull();
    await attendre(() => a.prevision.value.etat === "attente");
    minuterie.toutLancer();
    await attendre(() => a.depot.value.raison === "atelier.raison.hypothese");
    a.hypothese.value = "centrale";
    expect(a.depot.value.actif).toBe(true);
    await a.deposer();
    expect(a.hypothese.value).toBeNull();
  });

  it("septembre, mois de dépôt du budget au paquet : le prix attend octobre (refus du moteur), la prévision reste faite ; octobre : prix complet et dépôt", async () => {
    const minuterie = minuterieManuelle();
    // Paquet qui porte le mois de dépôt du texte budgétaire : le moteur refuse alors `prix` hors de ce mois.
    const donnees = { ...FIXTURES_ENSEMBLE, params: avecParametresJeu(FIXTURES_ENSEMBLE.params, [["jeu.calendrier.texte_budgetaire_mois_depot", "entier", 10]]) };
    const j = jeu(donnees, creerHoteDeTest(), minuterie);
    await j.nouvellePartie();
    await j.commencer();
    const a = j.atelier;
    if (a === null) throw new Error("atelier absent");
    for (let i = 0; i < 3; i++) await j.passerMois("mois_suivant");
    expect(j.vue.value?.date).toEqual({ annee: 2027, mois: 9 });
    a.choisirTexte("budget");
    const id = "fiscal.ir.bareme.tranche_4.taux";
    a.modifier(id, (a.valeur(id) ?? 0) + 0.01);
    await attendre(() => a.prevision.value.etat === "attente");
    minuterie.toutLancer();
    await attendre(() => a.prixEnAttente.value !== null);
    // La prévision n'est pas perdue : seul le prix attend le mois de dépôt, et l'écran le dit.
    expect(a.prevision.value.etat).toBe("faite");
    expect(a.prixComplet.value).toBeNull();
    expect(a.prixEnAttente.value).toEqual({ mois: 10 });
    expect(a.depot.value).toEqual({ actif: false, raison: "atelier.raison.fenetre", moisOuverture: 10 });
    a.preparer();
    await j.passerMois("mois_suivant");
    expect(a.prixEnAttente.value).toBeNull();
    await attendre(() => a.prevision.value.etat === "attente");
    minuterie.toutLancer();
    await attendre(() => a.depot.value.raison === "atelier.raison.hypothese");
    expect(a.prixComplet.value?.valeur.complet).toBe(true);
    a.hypothese.value = "centrale";
    expect(a.depot.value.actif).toBe(true);
    await a.deposer();
    expect(a.depose.value?.complet).toBe(true);
  });

  it("une modification relance : la réponse d'une version dépassée est ignorée", async () => {
    const minuterie = minuterieManuelle();
    const j = jeu(FIXTURES_ENSEMBLE, creerHoteDeTest(), minuterie);
    await j.nouvellePartie();
    await j.commencer();
    const a = j.atelier;
    if (a === null) throw new Error("atelier absent");
    a.choisirTexte("juillet");
    const id = "fiscal.ir.bareme.tranche_3.taux";
    const v0 = a.valeur(id) ?? 0;
    a.modifier(id, v0 + 0.01);
    a.modifier(id, v0 + 0.02);
    await attendre(() => a.reponse.value?.version === a.version.value);
    expect(a.reponse.value?.valeur.immediat.lot.changements[0]?.valeur).toBeCloseTo(v0 + 0.02, 6);
    // Revenir à la règle en vigueur vide le brouillon.
    a.retirer(id);
    expect(a.courant.value.changements.size).toBe(0);
  });
});

describe.runIf(moteurConstruit)("étiquette mécanique (R2), hausse et baisse", () => {
  beforeAll(async () => {
    module = await chargerModule("etiquette");
  });

  it.each([
    ["fiscal.ir.bareme.tranche_3.taux", 0.01],
    ["fiscal.ir.bareme.tranche_3.taux", -0.01],
    ["fiscal.ir.bareme.tranche_2.seuil", 500],
    ["fiscal.ir.bareme.tranche_2.seuil", -500],
  ])("%s, δ = %s : chaque chiffre mécanique porte la même étiquette, au même endroit", async (id, delta) => {
    const session = await SessionPartie.ouvrir(await clientMoteur(module, FIXTURES_ENSEMBLE), null, { graine: "0000-0001" });
    const enVigueur = session.vue.legislation.find((x) => x.id === id)?.valeur ?? 0;
    const lot = { nature: "TexteRectificatif" as const, changements: [{ id, valeur: enVigueur + delta }] };
    const { immediat } = await session.brouillon(lot);
    const lignes = lignesEffet(immediat);
    expect(lignes.map((l) => l.libelle)).toEqual(["atelier.effet.recettes", "atelier.effet.gagnants", "atelier.effet.perdants"]);
    for (const l of lignes) expect(l.chiffre).toMatchObject({ etat: "mecanique", etiquette: ETIQUETTE_MECANIQUE });
    const termes = termesBandeau(immediat.prix, immediat);
    expect(termes.map((t) => t.libelle)).toEqual([
      "atelier.bandeau.capital",
      "atelier.bandeau.capacite",
      "atelier.bandeau.places",
      "atelier.bandeau.solde",
    ]);
    const solde = termes[3]?.contenu;
    expect(solde?.nature === "chiffre" && solde.chiffre).toMatchObject({ etat: "mecanique", etiquette: ETIQUETTE_MECANIQUE });
    // Bandeau partiel : aucun total de capital avant le prix complet.
    expect(immediat.prix.complet).toBe(false);
    expect(termes[0]?.contenu).toMatchObject({ cle: "atelier.bandeau.capital_partiel" });
    await session.fermer();
  });
});

describe.runIf(moteurConstruit)("prévision en cours (F7) : un état d'attente lisible, membre par membre", () => {
  it("passe par « en cours (n sur 30) » avec n croissant, puis « faite »", async () => {
    const modules = await Promise.all([chargerModule("f7-moteur"), chargerModule("f7-a"), chargerModule("f7-b")]);
    const [moteur, a1, a2] = modules;
    const minuterie = minuterieManuelle();
    const ouvrir = async (o: Ouverture) =>
      SessionPartie.ouvrir(await clientMoteur(moteur, FIXTURES_ENSEMBLE), groupeEnMemoire([a1, a2], 7), o);
    const j = new Jeu({ hote: creerHoteDeTest(), ouvrir, minuterie });
    await j.nouvellePartie();
    await j.commencer();
    const a = j.atelier;
    if (a === null) throw new Error("atelier absent");
    const recus: number[] = [];
    const fin = a.prevision.subscribe((p) => {
      if (p.etat === "en_cours") {
        expect(p.total).toBe(30);
        recus.push(p.recus);
      }
    });
    a.choisirTexte("juillet");
    const id = "fiscal.ir.bareme.tranche_3.taux";
    a.modifier(id, (a.valeur(id) ?? 0) + 0.01);
    await attendre(() => a.prevision.value.etat === "attente");
    minuterie.toutLancer();
    await attendre(() => a.prevision.value.etat === "faite", 2000);
    fin();
    expect(recus[0]).toBe(0);
    expect(recus.length).toBeGreaterThan(2);
    expect([...recus].sort((x, y) => x - y)).toEqual(recus);
    await attendre(() => a.prixComplet.value !== null);
    await j.sessionOuverte?.fermer();
  });
});
