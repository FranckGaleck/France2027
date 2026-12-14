//! Agrégats lisibles par les hôtes (ADR 0003, D12), recalculés à la demande depuis les sorties (D3).
//!
//! Ordre de sommation fixé (D7) : un seul passage dans l'ordre croissant des foyers remplit les
//! accumulateurs par territoire ; les totaux nationaux sont la somme des totaux territoriaux dans l'ordre
//! de `territoires.json`. Une médiane est `null` pour un territoire sans foyer synthétique.

use f27_core::somme::{mediane_ponderee, somme_ordonnee};
use f27_core::unites::{Euros, Poids};
use serde::ser::SerializeMap;
use serde::{Serialize, Serializer};

use crate::donnees::Donnees;
use crate::etat::{ColonneSortie, ColonneSortieJson, Etat};

/// Colonne de sortie : droits simples d'impôt sur le revenu (définie par la fiche FIS-001).
pub const SORTIE_IR_DROITS_SIMPLES: &str = f27_econ::fis001::colonnes::IR_DROITS_SIMPLES;
/// Colonne de sortie : revenu après impôt sur le revenu (définie par la fiche FIS-001).
pub const SORTIE_REVENU_APRES_IR: &str = f27_econ::fis001::colonnes::REVENU_APRES_IR;

/// Agrégat d'un territoire.
#[derive(Clone, Debug, PartialEq, Serialize)]
pub struct AgregatTerritoire {
    pub id: String,
    pub foyers_synthetiques: u32,
    pub foyers_representes: Poids,
    pub revenu_apres_ir_median_euros: Option<Euros>,
    pub ir_droits_simples_total_euros: Option<Euros>,
}

/// Agrégat national : mêmes champs sans identifiant.
#[derive(Clone, Debug, PartialEq, Serialize)]
pub struct AgregatNational {
    pub foyers_synthetiques: u32,
    pub foyers_representes: Poids,
    pub revenu_apres_ir_median_euros: Option<Euros>,
    pub ir_droits_simples_total_euros: Option<Euros>,
}

pub(crate) fn calculer(etat: &Etat, donnees: &Donnees) -> (Vec<AgregatTerritoire>, AgregatNational) {
    let pop = &etat.population;
    let nt = donnees.territoires().len();
    let ir = etat.sorties.colonne_euros(SORTIE_IR_DROITS_SIMPLES);
    let revenu = etat.sorties.colonne_euros(SORTIE_REVENU_APRES_IR);

    let mut nombre = vec![0u32; nt];
    let mut poids = vec![Poids::ZERO; nt];
    let mut ir_total = vec![Euros::ZERO; nt];
    let mut pour_mediane: Vec<Vec<(u32, Euros, Poids)>> = vec![Vec::new(); nt];
    let mut pour_mediane_nationale: Vec<(u32, Euros, Poids)> = Vec::new();
    for i in 0..pop.nb_foyers() {
        let t = pop.territoire_du_foyer(i);
        let p = pop.poids_du_foyer(i);
        nombre[t] += 1;
        poids[t] += p;
        if let Some(ir) = ir {
            ir_total[t] += ir[i].fois_poids(p);
        }
        if let Some(r) = revenu {
            pour_mediane[t].push((i as u32, r[i], p));
            pour_mediane_nationale.push((i as u32, r[i], p));
        }
    }

    let territoires = donnees
        .territoires()
        .iter()
        .enumerate()
        .map(|(t, terr)| AgregatTerritoire {
            id: terr.id.clone(),
            foyers_synthetiques: nombre[t],
            foyers_representes: poids[t],
            revenu_apres_ir_median_euros: revenu.and_then(|_| mediane_ponderee(&pour_mediane[t])),
            ir_droits_simples_total_euros: ir.map(|_| ir_total[t]),
        })
        .collect();
    let national = AgregatNational {
        foyers_synthetiques: nombre.iter().sum(),
        foyers_representes: somme_ordonnee(poids.iter().copied()),
        revenu_apres_ir_median_euros: revenu.and_then(|_| mediane_ponderee(&pour_mediane_nationale)),
        ir_droits_simples_total_euros: ir.map(|_| somme_ordonnee(ir_total.iter().copied())),
    };
    (territoires, national)
}

/// Sorties par foyer, en colonnes de même longueur, dans l'ordre des foyers du paquet.
#[derive(Clone, Debug, PartialEq)]
pub struct SortiesFoyers {
    pub id: Vec<u32>,
    pub poids: Vec<Poids>,
    pub colonnes: Vec<ColonneSortie>,
}

impl SortiesFoyers {
    pub(crate) fn depuis_etat(etat: &Etat) -> SortiesFoyers {
        let pop = &etat.population;
        SortiesFoyers {
            id: pop.foyers.id.clone(),
            poids: (0..pop.nb_foyers()).map(|i| pop.poids_du_foyer(i)).collect(),
            colonnes: etat.sorties.colonnes.clone(),
        }
    }
}

impl Serialize for SortiesFoyers {
    fn serialize<S: Serializer>(&self, s: S) -> Result<S::Ok, S::Error> {
        let mut m = s.serialize_map(Some(2 + self.colonnes.len()))?;
        m.serialize_entry("id", &self.id)?;
        m.serialize_entry("poids", &self.poids)?;
        for c in &self.colonnes {
            m.serialize_entry(&c.nom, &ColonneSortieJson(&c.valeurs))?;
        }
        m.end()
    }
}

/// JSON d'une valeur sérialisable ; une valeur non finie donne `ValeurNonFinie`.
pub fn vers_json<T: Serialize + ?Sized>(valeur: &T) -> Result<String, f27_core::ErreurMoteur> {
    serde_json::to_string(valeur).map_err(|e| f27_core::ErreurMoteur::ValeurNonFinie {
        contexte: format!("export JSON : {e}"),
    })
}
