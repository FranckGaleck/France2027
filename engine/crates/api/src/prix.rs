//! Prix d'une commande (ADR 0003-A4a, point 10) : `Partie::prix` est la **seule** fonction de coût. Le prix
//! est calculé par le moteur, rangé dans `CommandeValidee` et débité exactement au pas. L'hôte n'en fournit
//! jamais.
//!
//! B3a : aucune fiche `POL-` (rejet prévu, ralliement) ni valeur de B2 (coûts de base, capacité, places)
//! n'est validée. Toutes les composantes valent 0 ; la forme et le circuit (calcul, rangement, débit,
//! contrôle des ressources projetées) sont en place.

use f27_core::unites::{CapitalPolitique, Euros, Mois};
use serde::{Deserialize, Serialize};

use crate::commande::Commande;
use crate::etat::Etat;

/// Capital politique : base, rejet prévu (`None` pour un prix immédiat), ralliement, total.
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct PrixCapital {
    pub base: i64,
    pub rejet_prevu: Option<i64>,
    pub ralliement: i64,
    pub total: i64,
}

/// Capacité administrative : points occupés, de `debut` à `liberation` (indices de mois).
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct PrixCapacite {
    pub points: i64,
    pub debut: Option<u32>,
    pub liberation: Option<u32>,
}

/// Places à l'ordre du jour occupées jusqu'à un indice de mois.
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct PrixPlaces {
    pub nombre: i64,
    pub jusqu_a: Option<u32>,
}

/// Prix d'une commande, en unités de jeu entières (A4a, point 14).
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Prix {
    pub capital_politique: PrixCapital,
    pub capacite: PrixCapacite,
    pub places: PrixPlaces,
    pub depense_euros: Euros,
    pub complet: bool,
}

impl Prix {
    /// Prix nul (complet ou immédiat).
    pub fn nul(complet: bool) -> Prix {
        Prix {
            capital_politique: PrixCapital {
                base: 0,
                rejet_prevu: if complet { Some(0) } else { None },
                ralliement: 0,
                total: 0,
            },
            capacite: PrixCapacite {
                points: 0,
                debut: None,
                liberation: None,
            },
            places: PrixPlaces {
                nombre: 0,
                jusqu_a: None,
            },
            depense_euros: Euros::ZERO,
            complet,
        }
    }

    /// JSON d'hôte.
    pub fn vers_json(&self) -> String {
        serde_json::to_string(self).unwrap_or_default()
    }

    /// Capital politique total, typé.
    pub fn capital(&self) -> CapitalPolitique {
        CapitalPolitique::nouveau(self.capital_politique.total)
    }
}

/// Prix d'une commande dans l'état courant (B3a : nul pour toute commande, voir l'en-tête du module).
/// `complet = false` : prix immédiat, sans la part « rejet prévu » qui demande l'ensemble.
pub(crate) fn calculer(_etat: &Etat, _commande: &Commande, _mois: Mois, complet: bool) -> Prix {
    Prix::nul(complet)
}
