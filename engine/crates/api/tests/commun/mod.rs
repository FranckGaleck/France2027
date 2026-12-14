//! Outils partagés des tests d'intégration : fixtures incluses à la compilation (aucune lecture de fichier).

#![allow(dead_code)]

use f27_api::{Donnees, Graine, Partie};
use serde_json::Value;

pub const MENAGES: &[u8] = include_bytes!("../../../../tests/fixtures/menages.json");
pub const PARAMS: &[u8] = include_bytes!("../../../../tests/fixtures/params.json");
pub const TERRITOIRES: &[u8] = include_bytes!("../../../../tests/fixtures/territoires.json");
pub const REFERENCE: &str = include_str!("../../../../tests/reference/partie_j0.json");
pub const SAUVEGARDE_V1: &[u8] = include_bytes!("../../../../tests/sauvegardes/partie_j0_v1.sav");

pub fn donnees() -> Donnees {
    Donnees::depuis_octets(MENAGES, PARAMS, TERRITOIRES).expect("fixtures valides")
}

pub fn partie(graine: u64) -> Partie {
    Partie::creer(donnees(), Graine::depuis_u64(graine).unwrap()).unwrap()
}

/// JSON d'une fixture, à modifier dans un test.
pub fn json(octets: &[u8]) -> Value {
    serde_json::from_slice(octets).unwrap()
}

pub fn octets(v: &Value) -> Vec<u8> {
    serde_json::to_vec(v).unwrap()
}

/// Commande de banc.
pub fn fixer(id: &str, valeur: f64) -> f27_api::Commande {
    f27_api::Commande::FixerParametreLegal {
        id: id.to_owned(),
        valeur,
    }
}
