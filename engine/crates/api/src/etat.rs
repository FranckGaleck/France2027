//! État du moteur (ADR 0003, D3) : sérialisable, canonique, sans `HashMap` ni `f64` nu.

use f27_core::empreinte::{CONTEXTE_ETAT, empreinte_de};
use f27_core::unites::{Euros, Mois};
use f27_core::{Empreinte, ErreurMoteur, FluxAleatoires, Graine};
use serde::{Deserialize, Serialize};

use crate::parametres::TableParametres;
use crate::population::Population;

/// Colonne de sortie par foyer (montants annuels en euros), dans l'ordre des foyers.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct ColonneSortie {
    pub nom: String,
    pub valeurs: Vec<Euros>,
}

/// Résultats par foyer des mécanismes ; vides au J0 avant FIS-001.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Sorties {
    pub colonnes: Vec<ColonneSortie>,
}

impl Sorties {
    /// Colonne de sortie par nom.
    pub fn colonne(&self, nom: &str) -> Option<&[Euros]> {
        self.colonnes
            .iter()
            .find(|c| c.nom == nom)
            .map(|c| c.valeurs.as_slice())
    }
}

/// État complet d'une partie. L'ordre des champs est gelé par version de format (D3, D9).
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Etat {
    pub mois: Mois,
    pub graine: Graine,
    pub flux: FluxAleatoires,
    /// Paramètres de nature `legal`, modifiables par commande.
    pub legislation: TableParametres,
    /// Paramètres de nature `monde` et `jeu`, fixés à la création.
    pub monde: TableParametres,
    pub population: Population,
    pub sorties: Sorties,
}

/// Empreinte de l'état : BLAKE3 (contexte « france2027 2026-12 empreinte etat ») de ses octets postcard.
pub fn empreinte_etat(etat: &Etat) -> Result<Empreinte, ErreurMoteur> {
    empreinte_de(CONTEXTE_ETAT, etat)
}
