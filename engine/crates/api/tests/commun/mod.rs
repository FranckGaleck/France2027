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

/// Commande de banc validée au prix nul (appels directs de `pas_mensuel`).
pub fn validee(c: f27_api::Commande) -> f27_api::CommandeValidee {
    f27_api::CommandeValidee {
        commande: c,
        prix: f27_api::Prix::nul(true),
    }
}

/// Ajoute à un `params.json` les paramètres de jeu absents (valeurs de repli des tests seulement, A4a point 1,
/// et JEU-001 en brouillon). `extra` : `(id, unité, valeur)`.
pub fn avec_parametres_jeu(params: &[u8], extra: &[(&str, &str, f64)]) -> Vec<u8> {
    let mut v = json(params);
    let ps = v["parametres"].as_array_mut().unwrap();
    for (id, unite, valeur) in extra {
        if ps.iter().any(|p| p["id"] == *id) {
            continue;
        }
        ps.push(serde_json::json!({
            "id": id, "libelle": "repli de test", "unite": unite, "centrale": valeur, "basse": valeur,
            "haute": valeur, "distribution": "fixe", "domaine_validite": "tests", "statut": "hypothese_de_jeu",
            "nature": "jeu", "sources": [], "verifie_par": null, "verifie_le": null, "note": "repli de test",
            "fichier": "tests"
        }));
    }
    ps.sort_by(|a, b| a["id"].as_str().unwrap().cmp(b["id"].as_str().unwrap()));
    octets(&v)
}

/// Comme [`avec_parametres_jeu`], mais remplace aussi la valeur des paramètres déjà présents (tests qui fixent
/// un ensemble réduit ou un calendrier propre sur le paquet de jeu).
#[allow(dead_code)]
pub fn avec_valeurs_jeu(params: &[u8], extra: &[(&str, &str, f64)]) -> Vec<u8> {
    let mut v = json(&avec_parametres_jeu(params, extra));
    for p in v["parametres"].as_array_mut().unwrap() {
        if let Some((_, _, x)) = extra.iter().find(|(id, _, _)| p["id"] == *id) {
            for champ in ["centrale", "basse", "haute"] {
                p[champ] = serde_json::json!(x);
            }
        }
    }
    octets(&v)
}

/// Calendrier de repli (params/jeu/calendrier.yaml) pour les paquets qui ne l'ont pas encore.
pub const CALENDRIER: &[(&str, &str, f64)] = &[
    ("jeu.calendrier.depart_annee", "entier", 2027.0),
    ("jeu.calendrier.depart_mois", "entier", 6.0),
];

/// Ensemble de repli des tests (JEU-001 en brouillon : aucune valeur validée).
pub const CONSEILLERS: &[(&str, &str, f64)] = &[
    ("jeu.conseillers.nb_membres", "entier", 30.0),
    ("jeu.conseillers.quantile_bas", "part", 0.1),
    ("jeu.conseillers.quantile_haut", "part", 0.9),
];

/// Fixtures avec un ensemble de conseillers.
pub fn donnees_avec_ensemble() -> Donnees {
    Donnees::depuis_octets(MENAGES, &avec_parametres_jeu(PARAMS, CONSEILLERS), TERRITOIRES).unwrap()
}
