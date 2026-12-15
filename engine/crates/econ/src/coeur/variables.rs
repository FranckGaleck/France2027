//! Variables publiées au J1 (ADR 0003-A4b, point 13 ; ADR 0010-A1, point 4) : identifiants stables du tableau
//! de bord, dans l'ordre de `VariablesPubliees`. La liste ne grandit qu'en fin, quand la fiche qui définit une
//! variable est implémentée.

use f27_core::unites::Ratio;
use serde::{Deserialize, Serialize};

/// Variables de `V_C2` admises dans `localisation_c2` (A6, point 2) : les six du point 13 d'A4b.
pub const VARIABLES_C2: [&str; 6] = [
    "pib.croissance_trimestrielle",
    "chomage.taux",
    "prix.inflation",
    "apu.solde_part_pib",
    "apu.dette_part_pib",
    "taux.prime_de_risque",
];

/// Variables publiées, dans l'ordre de `VariablesPubliees` : les six de `V_C2`, puis
/// `pib.croissance_annuelle` (ADR 0010-A1, point 4 ; dérivée de la série trimestrielle, hors de `V_C2`).
pub const VARIABLES_PUBLIEES: [&str; 7] = [
    "pib.croissance_trimestrielle",
    "chomage.taux",
    "prix.inflation",
    "apu.solde_part_pib",
    "apu.dette_part_pib",
    "taux.prime_de_risque",
    "pib.croissance_annuelle",
];

/// Unité de chaque variable publiée (toutes en `part` au J1).
pub const UNITE_VARIABLES: &str = "part";

/// Vecteur des variables publiées d'un trimestre, dans l'ordre de [`VARIABLES_PUBLIEES`]. Le même type sert aux
/// `y*` réels, aux `y⁽¹⁾`, aux `ê` et aux projections des membres (A4b, point 13).
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct VariablesPubliees {
    pub valeurs: Vec<Ratio>,
}

impl VariablesPubliees {
    /// Valeur d'une variable par son identifiant.
    pub fn valeur(&self, id: &str) -> Option<f64> {
        VARIABLES_PUBLIEES
            .iter()
            .position(|v| *v == id)
            .and_then(|i| self.valeurs.get(i))
            .map(|r| r.valeur())
    }
}

/// Rang d'une variable publiée.
pub fn rang(id: &str) -> Option<usize> {
    VARIABLES_PUBLIEES.iter().position(|v| *v == id)
}
