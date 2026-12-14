//! État du moteur (ADR 0003, D3) : sérialisable, canonique, sans `HashMap` ni `f64` nu.

use f27_core::empreinte::{CONTEXTE_ETAT, empreinte_de};
use f27_core::unites::{Euros, Mois, PartsFiscales};
use f27_core::{Empreinte, ErreurMoteur, FluxAleatoires, Graine};
use serde::{Deserialize, Serialize};

use crate::parametres::TableParametres;
use crate::population::Population;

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
pub(crate) struct ColonneSortieJson<'a>(pub &'a ValeursSortie);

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
