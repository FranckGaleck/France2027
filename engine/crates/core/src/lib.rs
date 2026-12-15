//! Socle du moteur de France2027 (ADR 0003, D1).
//!
//! Unités typées (D7), arrondis légaux, mathématiques `libm` (D6), graine et flux aléatoires (D5),
//! empreinte et sérialisation canonique (D4), erreurs de base (D12). Aucune entrée-sortie, aucune
//! horloge, aucun état global.

pub mod alea;
pub mod algebre;
pub mod arrondi;
pub mod calendrier;
pub mod empreinte;
pub mod erreur;
pub mod flux;
pub mod lois;
pub mod math;
pub mod numerique;
pub mod refus;
pub mod somme;
pub mod stats;
pub mod unites;

pub use alea::{Cle, CleConseillers, Graine, Xoshiro256pp, tirage_conseillers, tirage_indexe};
pub use arrondi::{Arrondi, canonique, quantifier};
pub use calendrier::{Calendrier, MoisCivil, TrimestreCivil};
pub use empreinte::Empreinte;
pub use erreur::ErreurMoteur;
pub use flux::FluxAleatoires;
pub use refus::{Admissible, MotifRefus, Refus};
