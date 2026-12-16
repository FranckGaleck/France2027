//! Sorties par foyer des mécanismes (ADR 0003, D3 et A3-1), en colonnes typées. Déplacé de `f27-api`
//! (où le type reste exporté) pour que `f27-conseil` en dispose (ADR 0003-A4a, point 4).

use f27_core::unites::{Euros, PartsFiscales};
use serde::{Deserialize, Serialize};

/// Valeurs d'une colonne de sortie, portées par leur type. Ordre des variantes gelé (ajout en fin seulement).
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub enum ValeursSortie {
    /// Montants annuels en euros.
    Euros(Vec<Euros>),
    /// Nombres de parts de quotient familial.
    PartsFiscales(Vec<PartsFiscales>),
    /// Entiers (indices, comptes).
    Entier(Vec<u32>),
}

impl ValeursSortie {
    /// Nombre de lignes.
    pub fn len(&self) -> usize {
        match self {
            ValeursSortie::Euros(v) => v.len(),
            ValeursSortie::PartsFiscales(v) => v.len(),
            ValeursSortie::Entier(v) => v.len(),
        }
    }

    /// Vrai si la colonne est vide.
    pub fn is_empty(&self) -> bool {
        self.len() == 0
    }
}

impl Serialize for ColonneSortieJson<'_> {
    fn serialize<S: serde::Serializer>(&self, s: S) -> Result<S::Ok, S::Error> {
        match self.0 {
            ValeursSortie::Euros(v) => v.serialize(s),
            ValeursSortie::PartsFiscales(v) => v.serialize(s),
            ValeursSortie::Entier(v) => v.serialize(s),
        }
    }
}

/// Valeurs d'une colonne de sortie sous leur forme JSON d'hôte : un tableau de nombres.
pub struct ColonneSortieJson<'a>(pub &'a ValeursSortie);

/// Colonne de sortie par foyer, dans l'ordre des foyers.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct ColonneSortie {
    pub nom: String,
    pub valeurs: ValeursSortie,
}

/// Résultats par foyer des mécanismes (FIS-001 au J0), dans l'ordre de leurs `variables_sortie`.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Sorties {
    pub colonnes: Vec<ColonneSortie>,
}

impl Sorties {
    /// Colonne de sortie par nom.
    pub fn colonne(&self, nom: &str) -> Option<&ValeursSortie> {
        self.colonnes.iter().find(|c| c.nom == nom).map(|c| &c.valeurs)
    }

    /// Colonne de sortie en euros par nom (`None` si absente ou d'un autre type).
    pub fn colonne_euros(&self, nom: &str) -> Option<&[Euros]> {
        match self.colonne(nom) {
            Some(ValeursSortie::Euros(v)) => Some(v),
            _ => None,
        }
    }
}
