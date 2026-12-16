//! Façade du moteur de France2027 (ADR 0003, D1 et D12 ; amendement A4a).
//!
//! Lecture du paquet de données (D11, D15), état (D3, A4a point 3), commandes et pas mensuel (D10, A4a
//! points 8 et 10), partie, sauvegarde et rejeu (D9, A4a point 15), agrégats et bancs (D6, A4a point 7). Le
//! moteur n'ouvre aucun fichier : l'hôte fournit les octets.
//!
//! **Aveuglement (A4a, point 4).** Le monde caché (`Etat.monde_cache`) et l'économie réelle
//! (`Etat.economie`) ne se lisent que dans le module [`reel`]. Hors de cette crate, les nommer ne compile
//! pas :
//!
//! ```compile_fail
//! fn lire(etat: &f27_api::Etat) {
//!     let _ = &etat.monde_cache;
//! }
//! ```
//!
//! ```compile_fail
//! fn lire(etat: &f27_api::Etat) {
//!     let _ = &etat.economie;
//! }
//! ```

pub mod agregats;
pub mod banc;
pub mod bornes;
pub mod commande;
pub mod donnees;
pub mod etat;
pub mod immediat;
pub mod macro_json;
pub mod moteur;
pub mod partie;
pub mod prix;
pub mod reel;
pub mod sauvegarde;
#[cfg(feature = "acces-test")]
pub mod validation;
pub mod vue;

/// Branchement de FIS-001 sur l'état (déplacé dans `f27_econ::microsimulation` ; chemin du J0 conservé).
pub use f27_econ::microsimulation as fis001;
/// Paramètres du paquet (déplacés dans `f27-econ`, A4a point 4 ; chemin du J0 conservé).
pub use f27_econ::parametres;
/// Population synthétique (déplacée dans `f27-econ` ; chemin du J0 conservé).
pub use f27_econ::population;

pub use agregats::{AgregatNational, AgregatTerritoire, SortiesFoyers};
pub use banc::{BancLibm, BancMath, banc_libm, banc_math};
pub use commande::{Commande, CommandeValidee};
pub use donnees::Donnees;
pub use etat::{Etat, Sorties, ValeursSortie, empreinte_etat};
pub use f27_conseil::{
    ContextePrevision, Horizon, Lot, NatureLot, Prevision, ResultatMembre, prevoir_membre,
};
pub use f27_core::unites::Mois;
pub use f27_core::{Empreinte, ErreurMoteur, Graine, MotifRefus, Refus};
pub use moteur::{etat_initial, pas_mensuel, verifier_legislation};
pub use partie::Partie;
pub use prix::Prix;

/// Version du moteur (version du paquet `f27-api`), inscrite dans les sauvegardes.
pub fn version_moteur() -> &'static str {
    env!("CARGO_PKG_VERSION")
}

/// Message d'erreur des hôtes : `"CODE: message"`, et pour un refus `"REFUS: "` suivi du JSON du refus
/// (A4a, point 10).
pub fn message_hote(e: &ErreurMoteur) -> String {
    match e {
        ErreurMoteur::Refus { refus } => format!("REFUS: {}", refus_json(refus)),
        autre => format!("{}: {}", autre.code(), autre),
    }
}

/// JSON d'un refus (toutes les clés présentes).
pub fn refus_json(refus: &Refus) -> String {
    serde_json::to_string(refus).unwrap_or_default()
}
