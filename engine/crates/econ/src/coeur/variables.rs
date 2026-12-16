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

/// `pib.croissance_annuelle` (ADR 0010-A1, point 4) : `Π_{k = 3, 2, 1, 0} (1 + g_{t−k}) − 1`, où `g` est
/// `pib.croissance_trimestrielle` de la **même série**, `g[0]` le plus ancien. Produit dans cet ordre fixe : le
/// résultat est le même au bit près dans tous les moteurs. Une seule fonction, réexportée par `f27-conseil`, sert
/// à la série réelle, aux publications, aux estimations, aux projections des membres et à l'historique initial.
pub fn croissance_annuelle(g: [Ratio; 4]) -> Result<Ratio, f27_core::ErreurMoteur> {
    let mut produit = 1.0;
    for x in g {
        produit *= 1.0 + x.valeur();
    }
    Ratio::nouveau(produit - 1.0)
}

/// Vecteur des sept variables publiées : les six de `V_C2` et la croissance annuelle (`g4` : les quatre
/// croissances trimestrielles de la même série, le plus ancien d'abord, la dernière étant celle de `v6[0]`).
pub fn publiees(v6: [Ratio; 6], g4: [Ratio; 4]) -> Result<VariablesPubliees, f27_core::ErreurMoteur> {
    let mut valeurs = v6.to_vec();
    valeurs.push(croissance_annuelle(g4)?);
    Ok(VariablesPubliees { valeurs })
}
