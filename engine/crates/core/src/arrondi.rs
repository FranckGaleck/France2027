//! Arrondis légaux explicites (ADR 0003, D7). Aucun `round()` implicite dans le moteur.
//!
//! Le mode à appliquer à chaque étape d'un calcul est fixé par la fiche du mécanisme, article de loi à
//! l'appui. D'autres modes s'ajoutent quand une fiche les cite.

use serde::{Deserialize, Serialize};

/// Mode d'arrondi à l'euro.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub enum Arrondi {
    /// Partie entière inférieure (vers −∞).
    EuroInferieur,
    /// Partie entière supérieure (vers +∞).
    EuroSuperieur,
    /// Euro le plus proche, la fraction 0,50 comptant pour 1 (demi vers +∞).
    EuroLePlusProche,
}

impl Arrondi {
    /// Applique l'arrondi à un montant fini exprimé en euros.
    ///
    /// `EuroLePlusProche` compare la fraction `x − ⌊x⌋` (exacte pour |x| < 2^52) à 0,5, ce qui évite
    /// l'erreur de `⌊x + 0,5⌋` sur 0,499 999 999 999 999 94.
    pub fn appliquer(self, x: f64) -> f64 {
        match self {
            Arrondi::EuroInferieur => x.floor(),
            Arrondi::EuroSuperieur => x.ceil(),
            Arrondi::EuroLePlusProche => {
                let plancher = x.floor();
                if x - plancher >= 0.5 {
                    plancher + 1.0
                } else {
                    plancher
                }
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::Arrondi::*;

    #[test]
    fn modes() {
        assert_eq!(EuroInferieur.appliquer(10.99), 10.0);
        assert_eq!(EuroInferieur.appliquer(-10.01), -11.0);
        assert_eq!(EuroSuperieur.appliquer(10.01), 11.0);
        assert_eq!(EuroSuperieur.appliquer(10.0), 10.0);
        assert_eq!(EuroLePlusProche.appliquer(10.5), 11.0);
        assert_eq!(EuroLePlusProche.appliquer(10.49), 10.0);
        assert_eq!(EuroLePlusProche.appliquer(-10.5), -10.0);
        assert_eq!(EuroLePlusProche.appliquer(0.499_999_999_999_999_94), 0.0);
    }
}
