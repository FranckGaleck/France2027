// « Pourquoi ce chiffre ? » (docs/ux/j1-parcours.md §4.3) : pour chaque chiffre affiché, ce qu'il dit (niveau 1),
// d'où il vient (niveau 2) et la fiche du mécanisme (niveau 3, servie avec le build). Les textes sont des clés de
// traduction ; les seuls nombres cités sont ceux que rend le moteur. Ce qui attend le moteur est écrit, jamais
// remplacé par un chiffre.

import type { CleInterface } from "../i18n/t";
import type { VueJoueur } from "../moteur/client";
import { foyers } from "./format";
import type { IdIndicateur } from "./indicateurs";

/** Fiches servies avec le build (chemin relatif, sans compte externe). */
export const FICHES = { "FIS-001": "fiches/FIS-001.html" } as const;
export type IdFiche = keyof typeof FICHES;

export interface Texte {
  readonly cle: CleInterface;
  readonly args?: Readonly<Record<string, string | number>>;
}

export interface Explication {
  readonly titre: Texte;
  readonly definition: Texte;
  readonly provenance: Texte;
  /** Ce qui manque encore au moteur pour la cascade ou le détail ; `null` si rien. */
  readonly attente: Texte | null;
  readonly fiche: IdFiche | null;
}

const CLES_VARIABLES: Readonly<Record<string, CleInterface>> = {
  "pib.croissance_trimestrielle": "indicateur.pib.croissance_trimestrielle",
  "pib.croissance_annuelle": "indicateur.pib.croissance_annuelle",
  "chomage.taux": "indicateur.chomage.taux",
  "prix.inflation": "indicateur.prix.inflation",
  "apu.solde_part_pib": "indicateur.apu.solde_part_pib",
  "apu.dette_part_pib": "indicateur.apu.dette_part_pib",
  "taux.prime_de_risque": "indicateur.taux.prime_de_risque",
  recettes_ir: "indicateur.recettes_ir",
  revenu_median: "indicateur.revenu_median",
};

/** Nom affiché d'une variable publiée ou d'un agrégat du modèle. */
export function nomVariable(variable: string): Texte {
  const cle = CLES_VARIABLES[variable];
  return cle === undefined ? { cle: "indicateur.inconnu", args: { id: variable } } : { cle };
}

function population(vue: VueJoueur): Readonly<Record<string, string>> {
  return {
    foyers: foyers(vue.agregat_national.foyers_synthetiques),
    representes: foyers(vue.agregat_national.foyers_representes),
  };
}

export function expliquer(id: IdIndicateur, vue: VueJoueur): Explication {
  if (id.startsWith("publication:")) {
    return {
      titre: nomVariable(id.slice("publication:".length)),
      definition: { cle: "pourquoi.publication.definition" },
      provenance: { cle: "pourquoi.publication.provenance" },
      attente: { cle: "pourquoi.publication.attente" },
      fiche: null,
    };
  }
  switch (id) {
    case "modele:recettes_ir":
      return {
        titre: nomVariable("recettes_ir"),
        definition: { cle: "pourquoi.recettes_ir.definition" },
        provenance: { cle: "pourquoi.recettes_ir.provenance", args: population(vue) },
        attente: { cle: "pourquoi.modele_attente" },
        fiche: "FIS-001",
      };
    case "modele:revenu_median":
      return {
        titre: nomVariable("revenu_median"),
        definition: { cle: "pourquoi.revenu_median.definition" },
        provenance: { cle: "pourquoi.revenu_median.provenance", args: population(vue) },
        attente: { cle: "pourquoi.modele_attente" },
        fiche: "FIS-001",
      };
    case "ressource:capital_politique":
      return {
        titre: { cle: "ressource.capital_politique" },
        definition: { cle: "pourquoi.capital_politique.definition" },
        provenance: { cle: "pourquoi.capital_politique.provenance" },
        attente: { cle: "pourquoi.capital_politique.attente" },
        fiche: null,
      };
    case "ressource:capacite_administrative":
      return {
        titre: { cle: "ressource.capacite_administrative" },
        definition: { cle: "pourquoi.capacite_administrative.definition" },
        provenance: { cle: "pourquoi.capacite_administrative.provenance" },
        attente: { cle: "pourquoi.capacite_administrative.attente" },
        fiche: null,
      };
    case "ressource:places_ordre_du_jour":
      return {
        titre: { cle: "ressource.places_ordre_du_jour" },
        definition: { cle: "pourquoi.places_ordre_du_jour.definition" },
        provenance: { cle: "pourquoi.places_ordre_du_jour.provenance" },
        attente: { cle: "pourquoi.places_ordre_du_jour.attente" },
        fiche: null,
      };
    case "atelier:effet_mecanique":
      return {
        titre: { cle: "atelier.effet.titre" },
        definition: { cle: "pourquoi.effet_mecanique.definition" },
        provenance: { cle: "pourquoi.effet_mecanique.provenance" },
        attente: { cle: "pourquoi.effet_mecanique.attente" },
        fiche: "FIS-001",
      };
    case "atelier:prix":
      return {
        titre: { cle: "atelier.bandeau.titre" },
        definition: { cle: "pourquoi.prix.definition" },
        provenance: { cle: "pourquoi.prix.provenance" },
        attente: { cle: "pourquoi.prix.attente" },
        fiche: null,
      };
  }
  return {
    titre: { cle: "indicateur.inconnu", args: { id } },
    definition: { cle: "pourquoi.publication.definition" },
    provenance: { cle: "pourquoi.publication.provenance" },
    attente: null,
    fiche: null,
  };
}
