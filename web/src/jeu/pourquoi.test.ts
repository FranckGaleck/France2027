// « Pourquoi ce chiffre ? » sur chaque chiffre affiché : chaque identifiant porté par un bouton a son explication,
// avec un titre connu ; les agrégats du modèle renvoient à la fiche FIS-001 servie avec le build.

import { describe, expect, it } from "vitest";
import type { VueJoueur } from "../moteur/client";
import type { IdIndicateur } from "./indicateurs";
import { chiffresAnnee, tuilesModele, tuilesNationales } from "./indicateurs";
import { expliquer, FICHES } from "./pourquoi";

const vue = {
  mois: 0,
  date: { annee: 2027, mois: 6 },
  trimestre: { annee: 2027, trimestre: 2 },
  rang_dans_trimestre: 3,
  mois_de_resultats: false,
  graine: "0000-0001",
  terminee: false,
  legislation: [],
  ressources: { capital_politique: 0, capacite_administrative: 0, places_ordre_du_jour: 0 },
  parlement: { textes: [] },
  etudes: { en_cours: [], rendues: [] },
  publications: { historique_initial: [], publiees: [], provisoires: [], depuis_lancement: [] },
  conseillers: { membres: 0, revision: 0 },
  agregat_national: { foyers_synthetiques: 5000, foyers_representes: 41e6, revenu_apres_ir_median_euros: 1, ir_droits_simples_total_euros: 1 },
  leviers: null,
  banc: false,
  textes_prepares: [],
} satisfies VueJoueur;

describe("« Pourquoi ce chiffre ? »", () => {
  const ids: IdIndicateur[] = [
    ...tuilesNationales(vue).map((x) => x.id),
    ...chiffresAnnee(vue).map((x) => x.id),
    ...tuilesModele(vue).map((x) => x.id),
    "ressource:capital_politique",
    "ressource:capacite_administrative",
    "ressource:places_ordre_du_jour",
    "atelier:effet_mecanique",
    "atelier:prix",
  ];

  it.each(ids)("%s a son explication (titre, définition, provenance)", (id) => {
    const x = expliquer(id, vue);
    expect(x.titre.cle).not.toBe("indicateur.inconnu");
    expect(x.definition.cle).toMatch(/^pourquoi\./);
    expect(x.provenance.cle).toMatch(/^pourquoi\./);
  });

  it("les agrégats du modèle et l'effet mécanique renvoient à FIS-001, servie avec le build", () => {
    for (const id of ["modele:recettes_ir", "modele:revenu_median", "atelier:effet_mecanique"] as const) {
      expect(expliquer(id, vue).fiche).toBe("FIS-001");
    }
    expect(FICHES["FIS-001"]).toBe("fiches/FIS-001.html");
  });
});
