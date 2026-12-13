//! Façade du moteur de France2027 (ADR 0003, D1 et D12).
//!
//! Lecture du paquet de données (D11, D15), état (D3), commandes et pas mensuel (D10), partie, sauvegarde
//! et rejeu (D9), agrégats et banc `libm` (D6). Le moteur n'ouvre aucun fichier : l'hôte fournit les octets.

pub mod agregats;
pub mod banc;
pub mod commande;
pub mod donnees;
pub mod etat;
pub mod moteur;
pub mod parametres;
pub mod partie;
pub mod population;
pub mod sauvegarde;

// Mécanismes économiques (D1) : appelés par `moteur::calculer_sorties` à partir de FIS-001 (T12).
use f27_econ as _;

pub use agregats::{AgregatNational, AgregatTerritoire, SortiesFoyers};
pub use banc::{BancLibm, banc_libm};
pub use commande::Commande;
pub use donnees::Donnees;
pub use etat::{Etat, Sorties, empreinte_etat};
pub use f27_core::unites::Mois;
pub use f27_core::{Empreinte, ErreurMoteur, Graine};
pub use moteur::{etat_initial, pas_mensuel};
pub use partie::Partie;

/// Version du moteur (version du paquet `f27-api`), inscrite dans les sauvegardes.
pub fn version_moteur() -> &'static str {
    env!("CARGO_PKG_VERSION")
}
