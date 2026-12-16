//! Cœur macroéconomique trimestriel (MAC-001, TRA-001 ; ADR 0003-A4b, points 11 à 25, et A8).
//!
//! Une seule fonction pure [`trimestre::trimestre`] sert à l'économie réelle et à chaque membre de l'ensemble
//! (A4a, point 2) : l'écart entre réalité et prévision ne vient que des paramètres et des chocs.

pub mod donnees;
pub mod etat;
pub mod finances;
pub mod menages;
pub mod parametres;
pub mod tra001;
pub mod trimestre;
pub mod variables;

pub use donnees::{DonneesMacro, DonneesMacroBrutes};
pub use etat::{EtatMacro, Secteur};
pub use parametres::{ChocsTrimestre, ParametresCoeur};
pub use trimestre::{Cadre, ComptesTrimestre, EntreesTrimestre, Flux, Operation, construire, trimestre};
