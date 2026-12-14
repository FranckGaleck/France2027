//! Flux aléatoires nommés (ADR 0003, D5) : un générateur par sous-système, dérivé de la graine de
//! partie et du nom du flux. Ajouter un tirage dans un flux ne décale aucun autre flux.

use serde::{Deserialize, Serialize};

use crate::alea::{Graine, Xoshiro256pp};
use crate::empreinte::CONTEXTE_FLUX;

/// Liste unique des flux, dans l'ordre de l'état. Renommer un flux change le jeu (nouvelle version de
/// format) ; on n'en ajoute qu'à la fin.
/// Les trois derniers (A4a, point 5) servent aux tirages indexés ; leurs états séquentiels existent dans
/// `Etat.flux` mais ne servent pas.
pub const NOMS: &[&str] = &[
    "monde",
    "evenements",
    "banc.libm",
    "chocs",
    "estimation",
    "ensemble",
];

/// Flux du tirage du monde caché (utilisé à partir du J1).
pub const MONDE: &str = "monde";
/// Flux des événements (réservé).
pub const EVENEMENTS: &str = "evenements";
/// Flux du banc `libm`.
pub const BANC_LIBM: &str = "banc.libm";
/// Flux des chocs de l'économie réelle (tirages indexés).
pub const CHOCS: &str = "chocs";
/// Flux des bruits d'estimation, de révision et d'étude (tirages indexés).
pub const ESTIMATION: &str = "estimation";
/// Flux de l'ensemble des conseillers (tirages indexés).
pub const ENSEMBLE: &str = "ensemble";

/// Vrai si le nom respecte `[a-z0-9_.]+`.
pub fn nom_valide(nom: &str) -> bool {
    !nom.is_empty()
        && nom
            .bytes()
            .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit() || b == b'_' || b == b'.')
}

/// Générateur d'un flux : BLAKE3 en dérivation de clé sur `graine.to_le_bytes()` suivi du nom en UTF-8.
pub fn generateur(graine: Graine, nom: &str) -> Xoshiro256pp {
    assert!(nom_valide(nom), "nom de flux invalide : {nom}");
    let mut h = blake3::Hasher::new_derive_key(CONTEXTE_FLUX);
    h.update(&graine.valeur().to_le_bytes());
    h.update(nom.as_bytes());
    Xoshiro256pp::depuis_octets(h.finalize().as_bytes())
}

/// Un flux et son générateur.
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct FluxNomme {
    pub nom: String,
    pub generateur: Xoshiro256pp,
}

/// États de tous les flux d'une partie, dans l'ordre de [`NOMS`].
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct FluxAleatoires {
    flux: Vec<FluxNomme>,
}

impl FluxAleatoires {
    /// Tous les flux de [`NOMS`] pour une graine.
    pub fn depuis_graine(graine: Graine) -> FluxAleatoires {
        FluxAleatoires {
            flux: NOMS
                .iter()
                .map(|nom| FluxNomme {
                    nom: (*nom).to_owned(),
                    generateur: generateur(graine, nom),
                })
                .collect(),
        }
    }

    /// Générateur d'un flux, `None` si le nom n'est pas déclaré dans [`NOMS`].
    pub fn flux(&mut self, nom: &str) -> Option<&mut Xoshiro256pp> {
        self.flux
            .iter_mut()
            .find(|f| f.nom == nom)
            .map(|f| &mut f.generateur)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn noms_valides_et_uniques() {
        for (i, n) in NOMS.iter().enumerate() {
            assert!(nom_valide(n), "{n}");
            assert!(!NOMS[..i].contains(n), "{n} en double");
        }
        assert!(!nom_valide("Monde"));
        assert!(!nom_valide(""));
    }

    #[test]
    fn flux_independants() {
        let graine = Graine::depuis_u64(2027).unwrap();
        let tirages = |extra: usize| {
            let mut f = FluxAleatoires::depuis_graine(graine);
            for _ in 0..extra {
                f.flux(EVENEMENTS).unwrap().suivant_u64();
            }
            let m: Vec<u64> = (0..100).map(|_| f.flux(MONDE).unwrap().suivant_u64()).collect();
            let b: Vec<u64> = (0..100)
                .map(|_| f.flux(BANC_LIBM).unwrap().suivant_u64())
                .collect();
            (m, b)
        };
        let (m0, b0) = tirages(0);
        let (m1, b1) = tirages(57);
        assert_eq!(m0, m1);
        assert_eq!(b0, b1);
        assert_ne!(m0, b0);
    }

    #[test]
    fn flux_dependent_de_la_graine() {
        let a = generateur(Graine::depuis_u64(1).unwrap(), MONDE);
        let b = generateur(Graine::depuis_u64(2).unwrap(), MONDE);
        assert_ne!(a, b);
        assert_eq!(a, generateur(Graine::depuis_u64(1).unwrap(), MONDE));
    }
}
