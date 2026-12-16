// Conformité des formes JSON du moteur aux types TypeScript du pont (`types.ts`, tirés de `docs/DATA_CONTRACTS.md`,
// section « API du moteur ») sur une partie réelle : clés exactes (toujours présentes, aucune de plus) à chaque
// niveau, entiers pour les ressources de jeu. Les listes de clés sont liées aux types par `satisfies` : un champ
// ajouté au type sans être ajouté ici (ou l'inverse) ne compile pas.
//
// Jouée sur les fixtures du moteur (avec un ensemble de repli), et sur le paquet du jeu `data/jeu` dès qu'il porte
// le calendrier et l'ensemble (reconstruction de `params.json` par qa, J1-Q2).

import { beforeAll, describe, expect, it } from "vitest";
import type { ClientMoteur } from "./client";
import type { ModuleMoteur } from "./executeur";
import { chargerModule, clientMoteur, erreurDe, FIXTURES_ENSEMBLE, groupeEnMemoire, moteurConstruit, paquetDuJeu } from "./outils-test";
import type {
  Admissible,
  BandePrevue,
  Bornes,
  ContextePrevision,
  ContrainteBorne,
  DateMois,
  EcartStatuQuo,
  EffetMecanique,
  EntreeJournal,
  EstimationProvisoire,
  Immediat,
  LevierExpose,
  Lot,
  LotPrepare,
  Millesime,
  PointPrevision,
  Prevision,
  PrevisionAPreparer,
  Prix,
  Publication,
  PublicationPubliee,
  Refus,
  RegleImmediat,
  ResumeMembre,
  Revelation,
  SeriePrevision,
  TexteParlement,
  TrimestreCivil,
  VariationDepuisLancement,
  VueJoueur,
} from "./types";
import { HORIZONS, LOT_BASE, NATURES_LOT, MOTIFS_REFUS } from "./types";
import type { EtiquetteLevier, PositionPublie } from "./types";

type Cles<T> = { readonly [K in keyof T]-?: true };

const PRIX = {
  capital_politique: true,
  capacite: true,
  places: true,
  depense_euros: true,
  complet: true,
} as const satisfies Cles<Prix>;
const PRIX_CAPITAL = { base: true, rejet_prevu: true, ralliement: true, total: true } as const satisfies Cles<
  Prix["capital_politique"]
>;
const PRIX_CAPACITE = { points: true, debut: true, liberation: true } as const satisfies Cles<Prix["capacite"]>;
const PRIX_PLACES = { nombre: true, jusqu_a: true } as const satisfies Cles<Prix["places"]>;
const LOT = { nature: true, changements: true } as const satisfies Cles<Lot>;
const BORNES = {
  id: true,
  unite: true,
  quantum: true,
  valeur_courante: true,
  min: true,
  max: true,
  contraintes: true,
} as const satisfies Cles<Bornes>;
const CONTRAINTE = { id_contrainte: true, borne: true, parametres: true, detail: true } as const satisfies Cles<ContrainteBorne>;
const IMMEDIAT = {
  lot: true,
  empreinte_lot: true,
  regles: true,
  refus: true,
  effet_mecanique: true,
  prix: true,
} as const satisfies Cles<Immediat>;
const REGLE = { id: true, unite: true, avant: true, apres: true } as const satisfies Cles<RegleImmediat>;
const EFFET = {
  nature: true,
  recettes_ir_avant_euros: true,
  recettes_ir_apres_euros: true,
  variation_recettes_euros: true,
  foyers_gagnants: true,
  foyers_perdants: true,
  par_segment: true,
} as const satisfies Cles<EffetMecanique>;
const REFUS = {
  motif: true,
  parametre: true,
  contrainte: true,
  detail: true,
  valeur_demandee: true,
  admissible: true,
  unite: true,
  parametres: true,
  ressource: true,
  requis: true,
  disponible: true,
  date_possible: true,
  question: true,
} as const satisfies Cles<Refus>;
const ADMISSIBLE = { min: true, max: true, quantum: true } as const satisfies Cles<Admissible>;
const PREVISION = {
  empreinte_contexte: true,
  empreinte_lot: true,
  horizon: true,
  membres: true,
  quantile_bas: true,
  quantile_haut: true,
  series: true,
} as const satisfies Cles<Prevision>;
const SERIE = { variable: true, unite: true, nature: true, points: true } as const satisfies Cles<SeriePrevision>;
const POINT = { trimestre: true, mediane: true, bas: true, haut: true, reference: true } as const satisfies Cles<PointPrevision>;
const TRIMESTRE = { annee: true, trimestre: true } as const satisfies Cles<TrimestreCivil>;
const DATE = { annee: true, mois: true } as const satisfies Cles<DateMois>;
const RESUME = { m: true, empreinte_contexte: true, empreinte_lot: true, horizon: true } as const satisfies Cles<ResumeMembre>;
const A_PREPARER = { lot: true, horizon: true } as const satisfies Cles<PrevisionAPreparer>;
const CONTEXTE = { octets: true, empreinte: true, membres: true } as const satisfies Cles<ContextePrevision>;
const VUE = {
  mois: true,
  date: true,
  trimestre: true,
  rang_dans_trimestre: true,
  mois_de_resultats: true,
  graine: true,
  terminee: true,
  legislation: true,
  ressources: true,
  parlement: true,
  etudes: true,
  publications: true,
  conseillers: true,
  agregat_national: true,
  leviers: true,
  banc: true,
  textes_prepares: true,
} as const satisfies Cles<VueJoueur>;
const LEGISLATION = { id: true, unite: true, valeur: true } as const satisfies Cles<VueJoueur["legislation"][number]>;
const RESSOURCES = {
  capital_politique: true,
  capacite_administrative: true,
  places_ordre_du_jour: true,
} as const satisfies Cles<VueJoueur["ressources"]>;
const TEXTE = { numero: true, lot: true, etape: true, depose_a: true } as const satisfies Cles<TexteParlement>;
const ETUDES = { en_cours: true, rendues: true } as const satisfies Cles<VueJoueur["etudes"]>;
const PUBLICATIONS = { historique_initial: true, publiees: true, provisoires: true, depuis_lancement: true } as const satisfies Cles<
  VueJoueur["publications"]
>;
const CONSEILLERS = { membres: true, revision: true } as const satisfies Cles<VueJoueur["conseillers"]>;
const PUBLICATION = { variable: true, trimestre: true, y1: true, y2: true } as const satisfies Cles<Publication>;
const PUBLICATION_PUBLIEE = { ...PUBLICATION, prevu: true, position: true } as const satisfies Cles<PublicationPubliee>;
const MILLESIME = { valeur: true, publie_a: true } as const satisfies Cles<Millesime>;
const BANDE = { mediane: true, bas: true, haut: true } as const satisfies Cles<BandePrevue>;
const PROVISOIRE = { variable: true, trimestre: true, n: true, valeur: true } as const satisfies Cles<EstimationProvisoire>;
const DEPUIS = { id: true, unite: true, reference: true, derniere: true, variation: true } as const satisfies Cles<VariationDepuisLancement>;
const DEPUIS_REFERENCE = { valeur: true, trimestre: true } as const satisfies Cles<VariationDepuisLancement["reference"]>;
const DEPUIS_DERNIERE = { valeur: true, trimestre: true, mois_publication: true } as const satisfies Cles<
  NonNullable<VariationDepuisLancement["derniere"]>
>;
const LEVIER = { id: true, parametres: true, etiquette: true } as const satisfies Cles<LevierExpose>;
const ETIQUETTES = ["valide", "calibre_non_valide", "effet_mecanique", "simplification_de_jeu"] as const satisfies readonly EtiquetteLevier[];
const POSITIONS = ["dans", "au_dessus", "au_dessous"] as const satisfies readonly PositionPublie[];
const LOT_PREPARE = { texte: true, sens: true, lot: true } as const satisfies Cles<LotPrepare>;
const AGREGAT = {
  foyers_synthetiques: true,
  foyers_representes: true,
  revenu_apres_ir_median_euros: true,
  ir_droits_simples_total_euros: true,
} as const satisfies Cles<VueJoueur["agregat_national"]>;
const JOURNAL = { mois: true, commande: true, prix: true } as const satisfies Cles<EntreeJournal>;
const REVELATION = { parametres: true, erreurs_de_prevision: true } as const satisfies Cles<Revelation>;
const REVELATION_PARAMETRE = {
  id: true,
  unite: true,
  theta: true,
  z: true,
  quantile_dans_loi_des_conseillers: true,
} as const satisfies Cles<Revelation["parametres"][number]>;
const ECART = {
  mois: true,
  recettes_ir_partie_euros: true,
  recettes_ir_statu_quo_euros: true,
  ecart_recettes_ir_euros: true,
} as const satisfies Cles<EcartStatuQuo>;

/** Vérifie les clés exactes d'un objet du moteur. */
function forme(valeur: unknown, cles: object, ou: string): void {
  expect(typeof valeur === "object" && valeur !== null && !Array.isArray(valeur), `${ou} : objet attendu`).toBe(true);
  expect(Object.keys(valeur as object).sort(), ou).toEqual(Object.keys(cles).sort());
}

function entier(v: unknown, ou: string): void {
  expect(Number.isInteger(v), `${ou} : entier attendu, obtenu ${String(v)}`).toBe(true);
}

function entierOuNul(v: unknown, ou: string): void {
  if (v !== null) entier(v, ou);
}

function verifierPrix(p: Prix, ou: string): void {
  forme(p, PRIX, ou);
  forme(p.capital_politique, PRIX_CAPITAL, `${ou}.capital_politique`);
  forme(p.capacite, PRIX_CAPACITE, `${ou}.capacite`);
  forme(p.places, PRIX_PLACES, `${ou}.places`);
  for (const [k, v] of Object.entries(p.capital_politique)) entierOuNul(v, `${ou}.capital_politique.${k}`);
  entier(p.capacite.points, `${ou}.capacite.points`);
  entierOuNul(p.capacite.debut, `${ou}.capacite.debut`);
  entierOuNul(p.capacite.liberation, `${ou}.capacite.liberation`);
  entier(p.places.nombre, `${ou}.places.nombre`);
  entierOuNul(p.places.jusqu_a, `${ou}.places.jusqu_a`);
  expect(typeof p.depense_euros).toBe("number");
}

function verifierLot(l: Lot, ou: string): void {
  forme(l, LOT, ou);
  expect(NATURES_LOT).toContain(l.nature);
  l.changements.forEach((c, i) => {
    forme(c, { id: true, valeur: true }, `${ou}.changements[${String(i)}]`);
  });
}

function verifierRefus(r: Refus, ou: string): void {
  forme(r, REFUS, ou);
  expect(MOTIFS_REFUS).toContain(r.motif);
  if (r.admissible !== null) forme(r.admissible, ADMISSIBLE, `${ou}.admissible`);
}

function verifierPrevision(p: Prevision, ou: string): void {
  forme(p, PREVISION, ou);
  expect(HORIZONS).toContain(p.horizon);
  entier(p.membres, `${ou}.membres`);
  expect(p.series.length).toBeGreaterThan(0);
  for (const s of p.series) {
    forme(s, SERIE, `${ou}.series`);
    expect(s.points.length).toBeGreaterThan(0);
    for (const pt of s.points) {
      forme(pt, POINT, `${ou}.points`);
      forme(pt.trimestre, TRIMESTRE, `${ou}.points.trimestre`);
    }
  }
}

function verifierVue(v: VueJoueur, ou: string): void {
  forme(v, VUE, ou);
  forme(v.date, DATE, `${ou}.date`);
  forme(v.trimestre, TRIMESTRE, `${ou}.trimestre`);
  expect(v.legislation.length).toBeGreaterThan(0);
  for (const l of v.legislation) forme(l, LEGISLATION, `${ou}.legislation`);
  forme(v.ressources, RESSOURCES, `${ou}.ressources`);
  for (const [k, n] of Object.entries(v.ressources)) entier(n, `${ou}.ressources.${k}`);
  forme(v.parlement, { textes: true }, `${ou}.parlement`);
  for (const t of v.parlement.textes) {
    forme(t, TEXTE, `${ou}.parlement.textes`);
    verifierLot(t.lot, `${ou}.parlement.textes.lot`);
  }
  forme(v.etudes, ETUDES, `${ou}.etudes`);
  forme(v.publications, PUBLICATIONS, `${ou}.publications`);
  const millesimes = (p: Publication, o: string): void => {
    forme(p.trimestre, TRIMESTRE, `${o}.trimestre`);
    if (p.y1 !== null) forme(p.y1, MILLESIME, `${o}.y1`);
    if (p.y2 !== null) forme(p.y2, MILLESIME, `${o}.y2`);
  };
  for (const p of v.publications.historique_initial) {
    forme(p, PUBLICATION, `${ou}.publications.historique_initial`);
    millesimes(p, `${ou}.publications.historique_initial`);
  }
  for (const p of v.publications.publiees) {
    forme(p, PUBLICATION_PUBLIEE, `${ou}.publications.publiees`);
    millesimes(p, `${ou}.publications.publiees`);
    if (p.prevu !== null) forme(p.prevu, BANDE, `${ou}.publications.publiees.prevu`);
    if (p.position !== null) expect(POSITIONS).toContain(p.position);
  }
  for (const e of v.publications.provisoires) {
    forme(e, PROVISOIRE, `${ou}.publications.provisoires`);
    forme(e.trimestre, TRIMESTRE, `${ou}.publications.provisoires.trimestre`);
  }
  for (const d of v.publications.depuis_lancement) {
    forme(d, DEPUIS, `${ou}.publications.depuis_lancement`);
    forme(d.reference, DEPUIS_REFERENCE, `${ou}.publications.depuis_lancement.reference`);
    if (d.derniere !== null) forme(d.derniere, DEPUIS_DERNIERE, `${ou}.publications.depuis_lancement.derniere`);
  }
  forme(v.conseillers, CONSEILLERS, `${ou}.conseillers`);
  forme(v.agregat_national, AGREGAT, `${ou}.agregat_national`);
  if (v.leviers !== null) {
    for (const l of v.leviers) {
      forme(l, LEVIER, `${ou}.leviers`);
      expect(ETIQUETTES).toContain(l.etiquette);
    }
  }
  expect(typeof v.banc).toBe("boolean");
  for (const t of v.textes_prepares) {
    forme(t, LOT_PREPARE, `${ou}.textes_prepares`);
    expect(["baisse", "hausse"]).toContain(t.sens);
    verifierLot(t.lot, `${ou}.textes_prepares.lot`);
  }
}

/** Parcourt une partie de 12 mois et vérifie chaque forme du contrat. */
async function verifierFormes(module: ModuleMoteur, client: ClientMoteur, graine: string): Promise<void> {
  await client.creerPartie(graine);
  const vue0 = await client.vueJoueur();
  verifierVue(vue0, "vueJoueur");
  // Un paramètre exposé : le premier taux du barème présent dans la législation.
  const taux = vue0.legislation.find((l) => l.unite === "part" && l.id.includes("bareme"))?.id;
  expect(taux, "aucun taux de barème dans la législation").toBeDefined();
  const id = taux ?? "";
  const brouillon: Lot = { nature: "TexteOrdinaire", changements: [{ id, valeur: 0.12 }] };

  const b = await client.bornes(id, brouillon);
  forme(b, BORNES, "bornes");
  for (const c of b.contraintes) forme(c, CONTRAINTE, "bornes.contraintes");

  const im = await client.immediat(brouillon);
  forme(im, IMMEDIAT, "immediat");
  verifierLot(im.lot, "immediat.lot");
  for (const r of im.regles) forme(r, REGLE, "immediat.regles");
  expect(im.refus).toBeNull();
  forme(im.effet_mecanique, EFFET, "immediat.effet_mecanique");
  verifierPrix(im.prix, "immediat.prix");
  expect(im.prix.complet).toBe(false);
  const imRefus = await client.immediat({ nature: "TexteOrdinaire", changements: [{ id, valeur: 2 }] });
  verifierRefus(imRefus.refus as Refus, "immediat.refus");
  expect(imRefus.effet_mecanique).toBeNull();

  // Refus à la hausse et à la baisse : même forme.
  for (const valeur of [1.5, -0.5]) {
    const e = await erreurDe(client.prix({ type: "Deposer", lot: { nature: "TexteOrdinaire", changements: [{ id, valeur }] } }));
    expect(e.code).toBe("REFUS");
    verifierRefus(e.refus as Refus, `refus ${String(valeur)}`);
  }

  const aPreparer = await client.previsionsAPreparer();
  expect(aPreparer.length).toBeGreaterThan(0);
  for (const a of aPreparer) {
    forme(a, A_PREPARER, "previsionsAPreparer");
    verifierLot(a.lot, "previsionsAPreparer.lot");
  }

  const ctx = await client.contextePrevision();
  forme(ctx, CONTEXTE, "contextePrevision");
  expect(ctx.octets).toBeInstanceOf(Uint8Array);
  const octetsMembre = module.prevoirMembre(ctx.octets, 1, JSON.stringify(LOT_BASE), "Ans3");
  forme(JSON.parse(module.resumeMembre(octetsMembre)), RESUME, "resumeMembre");

  // Prévision par le groupe, puis lecture du cache.
  const groupe = groupeEnMemoire([module, module], 3);
  await groupe.diffuserContexte(ctx);
  for (const lot of [LOT_BASE, brouillon]) {
    const p = await client.integrerPrevision(lot, "Ans3", await groupe.calculer(lot, "Ans3").resultat);
    verifierPrevision(p, "integrerPrevision");
    expect(await client.previsionEnCache(lot, "Ans3")).toEqual(p);
  }
  expect(await client.previsionEnCache(brouillon, "Ans10")).toBeNull();
  await groupe.fermer();

  verifierPrix(await client.prix({ type: "Deposer", lot: brouillon }), "prix");
  verifierPrix(await client.prixImmediat({ type: "Deposer", lot: brouillon }), "prixImmediat");
  verifierPrix(await client.appliquer({ type: "Deposer", lot: brouillon }), "appliquer");
  await client.avancerMois();
  const journal = await client.journal();
  expect(journal.length).toBe(1);
  for (const e of journal) {
    forme(e, JOURNAL, "journal");
    verifierPrix(e.prix, "journal.prix");
  }
  const vue1 = await client.vueJoueur();
  verifierVue(vue1, "vueJoueur (texte déposé)");
  expect(vue1.parlement.textes.length).toBe(1);

  expect((await erreurDe(client.revelation())).code).toBe("PARTIE_EN_COURS");
  for (let k = 1; k < 12; k++) await client.avancerMois();
  verifierPrix(await client.terminer(), "terminer");
  expect(await client.estTerminee()).toBe(true);
  const rev = await client.revelation();
  forme(rev, REVELATION, "revelation");
  for (const p of rev.parametres) forme(p, REVELATION_PARAMETRE, "revelation.parametres");
  forme(await client.ecartReelStatuQuo(), ECART, "ecartReelStatuQuo");
  verifierVue(await client.vueJoueur(), "vueJoueur (terminée)");
}

describe.runIf(moteurConstruit)("formes JSON du moteur (WASM réel)", () => {
  let module: ModuleMoteur;

  beforeAll(async () => {
    module = await chargerModule("formes");
  });

  it("sur les fixtures du moteur (ensemble de repli des tests)", async () => {
    await verifierFormes(module, await clientMoteur(module, FIXTURES_ENSEMBLE), "0000-01ZB");
  });

  const paquet = paquetDuJeu();
  it.runIf(paquet !== null)("sur le paquet du jeu data/jeu", async () => {
    if (paquet === null) return;
    await verifierFormes(module, await clientMoteur(module, paquet), "0000-01ZB");
  });
}, 120_000);
