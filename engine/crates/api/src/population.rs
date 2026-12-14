//! Population synthétique : ménages et foyers en colonnes (ADR 0003, D3 et D15).

use f27_core::unites::{Euros, Poids, Reel};
use serde::{Deserialize, Serialize};

/// Table des ménages : territoire et poids portés par le ménage.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Menages {
    pub id: Vec<u32>,
    /// Indice (base 0) dans `territoires.json`.
    pub territoire: Vec<u16>,
    pub poids: Vec<Poids>,
}

/// Données d'une colonne variable de foyers ; `None` = pas de donnée (`null`). Ordre des variantes gelé.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub enum DonneesColonne {
    Entier(Vec<Option<i64>>),
    Euros(Vec<Option<Euros>>),
    Reel(Vec<Option<Reel>>),
    Booleen(Vec<Option<bool>>),
    /// Code d'une liste fermée : indice dans `valeurs`.
    Code {
        valeurs: Vec<String>,
        indices: Vec<Option<u16>>,
    },
}

impl DonneesColonne {
    /// Nombre de lignes.
    pub fn len(&self) -> usize {
        match self {
            DonneesColonne::Entier(v) => v.len(),
            DonneesColonne::Euros(v) => v.len(),
            DonneesColonne::Reel(v) => v.len(),
            DonneesColonne::Booleen(v) => v.len(),
            DonneesColonne::Code { indices, .. } => indices.len(),
        }
    }

    /// Vrai si la colonne est vide.
    pub fn is_empty(&self) -> bool {
        self.len() == 0
    }

    /// Nom du type dans `colonnes_foyers`.
    pub fn type_registre(&self) -> &'static str {
        match self {
            DonneesColonne::Entier(_) => "entier",
            DonneesColonne::Euros(_) => "euros_entiers",
            DonneesColonne::Reel(_) => "reel",
            DonneesColonne::Booleen(_) => "booleen",
            DonneesColonne::Code { .. } => "code",
        }
    }
}

/// Colonne variable de foyers.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Colonne {
    pub nom: String,
    pub donnees: DonneesColonne,
}

/// Table des foyers, triée par `(menage, id)`.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Foyers {
    pub id: Vec<u32>,
    /// Indice (base 0) du ménage, non décroissant.
    pub menage: Vec<u32>,
    /// Colonnes variables, triées par nom.
    pub colonnes: Vec<Colonne>,
}

/// Population synthétique.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Population {
    pub menages: Menages,
    pub foyers: Foyers,
}

impl Population {
    /// Nombre de foyers.
    pub fn nb_foyers(&self) -> usize {
        self.foyers.id.len()
    }

    /// Colonne de foyers par nom.
    pub fn colonne(&self, nom: &str) -> Option<&DonneesColonne> {
        self.foyers
            .colonnes
            .iter()
            .find(|c| c.nom == nom)
            .map(|c| &c.donnees)
    }

    /// Indice de territoire du foyer `i` (celui de son ménage).
    pub fn territoire_du_foyer(&self, i: usize) -> usize {
        usize::from(self.menages.territoire[self.foyers.menage[i] as usize])
    }

    /// Poids du foyer `i` (celui de son ménage, convention Insee).
    pub fn poids_du_foyer(&self, i: usize) -> Poids {
        self.menages.poids[self.foyers.menage[i] as usize]
    }
}
