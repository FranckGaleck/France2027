//! Mécanismes économiques de France2027 (ADR 0003, D1).
//!
//! Fonctions pures sur les types de `f27_core`, sans entrée-sortie ni état global. Chaque mécanisme porte
//! l'attribut `#[mecanisme("…")]` (après `use f27_macros::mecanisme;`) et n'est codé qu'après validation de sa
//! fiche dans `docs/mecanismes/`.
//!
//! J0 : FIS-001 (barème de l'impôt sur le revenu, droits simples).
//!
//! Depuis A4a (J1) : les types de données que lisent les mécanismes (`parametres`, `population`, `sorties`,
//! `territoire`) et le branchement de FIS-001 sur ces types (`microsimulation`) vivent ici, sous `f27-conseil`
//! et `f27-api`, qui les réexporte sous leurs chemins du J0.

pub mod coeur;
pub mod contraintes;
pub mod fis001;
pub mod microsimulation;
pub mod parametres;
pub mod population;
pub mod sorties;
pub mod territoire;
