//! Socle du moteur de France2027 (ADR 0003, D1).
//!
//! Unités typées (D7), arrondis légaux, mathématiques `libm` (D6), graine et flux aléatoires (D5),
//! empreinte et sérialisation canonique (D4), erreurs de base (D12). Aucune entrée-sortie, aucune
//! horloge, aucun état global.

pub mod alea;
pub mod arrondi;
pub mod empreinte;
pub mod erreur;
pub mod flux;
pub mod math;
pub mod somme;
pub mod unites;

pub use alea::{Graine, Xoshiro256pp};
pub use arrondi::{Arrondi, canonique, quantifier};
pub use empreinte::Empreinte;
pub use erreur::ErreurMoteur;
pub use flux::FluxAleatoires;
