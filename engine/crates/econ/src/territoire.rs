//! Territoire du paquet sous forme canonique (ADR 0003, D15). Déplacé de `f27-api` (où le type reste exporté
//! sous `f27_api::donnees::Territoire`) pour la microsimulation de `f27-conseil` (ADR 0003-A4a, point 4).

use serde::{Deserialize, Serialize};

/// Territoire sous forme canonique : identifiant de jeu (code NUTS 2024) et drapeau outre-mer.
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct Territoire {
    pub id: String,
    pub outre_mer: bool,
}
