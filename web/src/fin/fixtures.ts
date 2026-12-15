// FIXTURES DE TEST ET DE VITRINE (tâche J1-DX1) : valeurs FICTIVES d'affichage, sans source, à ne jamais reprendre.
//
// Elles remplacent des champs que le moteur ne publie pas encore :
// - `revelation.parametres_determinants`, `revelation.erreurs_de_prevision` (ADR 0003-A7, point 6 ; lot de la
//   révélation, après C1-4) et les champs du besoin D9 (`membres`, `bas`, `haut`, `limites_quarts`, `unite`,
//   `position`, `mois_prevision`) ;
// - `VueJoueur.publications.depuis_lancement` (A7, point 1 ; C1-4) ;
// - `VueJoueur.faits` (A5, point 8 ; EV-M et tâches des procédures).
// Les identifiants de paramètres et de variables sont réels (registre, DATA_CONTRACTS.md) ; les nombres ne le sont pas.

import type { Calendrier } from "../ux/format";
import type { DepuisLancement, FaitPublic, ParametreDeterminant, RevelationA7 } from "./types-attendus";

export const FIXTURE_CALENDRIER: Calendrier = { depart_annee: 2027, depart_mois: 6 };

/** 30 avis fictifs, répartis comme dans la maquette 20. */
const AVIS = [
  0.5, 0.62, 0.68, 0.7, 0.72, 0.74, 0.75, 0.76, 0.77, 0.78, 0.79, 0.795, 0.8, 0.8, 0.8, 0.805, 0.81, 0.82, 0.83, 0.84,
  0.85, 0.86, 0.87, 0.88, 0.9, 0.92, 0.95, 0.99, 1.05, 1.2,
] as const;

export const FIXTURE_PARAMETRES: readonly ParametreDeterminant[] = [
  {
    id: "macro.multiplicateur.depense.an1",
    score: 0.8,
    theta: 1.1,
    mediane_conseillers: 0.8,
    quart: "haut",
    membres: AVIS,
    bas: 0.6,
    haut: 1.0,
    limites_quarts: [0.74, 0.86],
    unite: "sans_dimension",
  },
  {
    id: "macro.prix.repercussion_taxes_produits",
    score: 0.4,
    theta: 0.62,
    mediane_conseillers: 0.7,
    quart: "milieu_bas",
    unite: "part",
    bas: 0.5,
    haut: 0.9,
  },
  {
    id: "travail.cout.elasticite_emploi_bas_salaires",
    score: 0.2,
    theta: -0.9,
    mediane_conseillers: -0.6,
    quart: "bas",
    unite: "sans_dimension",
  },
];

export const FIXTURE_REVELATION: RevelationA7 = {
  parametres_determinants: FIXTURE_PARAMETRES,
  erreurs_de_prevision: [
    {
      variable: "pib.croissance_trimestrielle",
      trimestre: { annee: 2027, trimestre: 3 },
      publie: 0,
      mediane: 0.003,
      bas: 0.001,
      haut: 0.005,
      ecart_normalise: -0.75,
      canal: null,
      position: "au_dessous",
      mois_prevision: 1,
    },
    {
      variable: "chomage.taux",
      trimestre: { annee: 2027, trimestre: 4 },
      publie: 0.074,
      mediane: 0.072,
      bas: 0.07,
      haut: 0.075,
      ecart_normalise: 0.4,
      canal: null,
      position: "dans",
    },
  ],
};

/** Révélation sans les champs D9 : l'axe se replie sur la médiane et la vraie valeur. */
export const FIXTURE_REVELATION_SANS_D9: RevelationA7 = {
  parametres_determinants: [
    { id: "macro.multiplicateur.depense.an1", score: 0.8, theta: 1.1, mediane_conseillers: 0.8, quart: "haut" },
  ],
  erreurs_de_prevision: [],
};

const tr = (annee: number, trimestre: number) => ({ annee, trimestre });

export const FIXTURE_DEPUIS_LANCEMENT: readonly DepuisLancement[] = [
  {
    id: "pib.croissance_annuelle",
    unite: "part",
    reference: { valeur: 0.012, trimestre: tr(2027, 1) },
    derniere: { valeur: 0.008, trimestre: tr(2028, 1), mois_publication: 11 },
    variation: -0.004,
  },
  {
    id: "chomage.taux",
    unite: "part",
    reference: { valeur: 0.075, trimestre: tr(2027, 1) },
    derniere: { valeur: 0.072, trimestre: tr(2028, 1), mois_publication: 11 },
    variation: -0.003,
  },
  {
    id: "prix.inflation",
    unite: "part",
    reference: { valeur: 0.017, trimestre: tr(2027, 1) },
    derniere: { valeur: 0.019, trimestre: tr(2028, 1), mois_publication: 11 },
    variation: 0.002,
  },
  {
    id: "apu.dette_part_pib",
    unite: "part",
    reference: { valeur: 1.132, trimestre: tr(2027, 1) },
    derniere: { valeur: 1.148, trimestre: tr(2028, 1), mois_publication: 11 },
    variation: 0.016,
  },
  {
    id: "pib.croissance_trimestrielle",
    unite: "part",
    reference: { valeur: 0.002, trimestre: tr(2027, 1) },
    derniere: { valeur: 0.001, trimestre: tr(2028, 1), mois_publication: 11 },
    variation: -0.001,
  },
];

const v = (nom: string, type: string, valeur: string | number | null) => ({ nom, type, valeur });

/** Faits d'une année fictive : mobilisation, budget au 49.3, mise en cause, démission. */
export const FIXTURE_FAITS: readonly FaitPublic[] = [
  {
    mois: 2,
    type: "texte.issue",
    objet: "t1",
    valeurs: [v("nature", "variable", "TexteOrdinaire"), v("issue", "variable", "adopte"), v("ecart_voix", "entier", 19)],
  },
  {
    mois: 3,
    type: "carte.choix",
    objet: "e2#1",
    valeurs: [v("categorie", "variable", "evenement"), v("carte", "variable", "e2"), v("option", "variable", "soutenir")],
  },
  {
    mois: 5,
    type: "mobilisation",
    objet: "e4#1",
    valeurs: [v("forme", "variable", "manifestation"), v("base", "entite", null), v("mesure", "variable", "m1"), v("duree", "entier", 1)],
  },
  {
    mois: 6,
    type: "texte.issue",
    objet: "t2",
    valeurs: [v("nature", "variable", "TexteBudgetaire"), v("issue", "variable", "adopte_sans_vote"), v("ecart_voix", "entier", null)],
  },
  {
    mois: 10,
    type: "ministre.depart",
    objet: "vantrenne",
    valeurs: [v("personnage", "entite", "vantrenne"), v("cause", "variable", "affaire")],
  },
];

export const FIXTURE_GRAINE = "7F3A-21C9";
