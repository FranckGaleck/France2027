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

    /// Applique l'arrondi à la valeur rationnelle exacte `numerateur / denominateur` (ADR 0003-A1).
    ///
    /// Division euclidienne sur des entiers `i128` : aucun flottant n'intervient. `EuroLePlusProche` vaut
    /// ⌊(2n + d) / 2d⌋ (la fraction 0,50 compte pour 1). Le dénominateur doit être strictement positif.
    pub fn appliquer_rationnel(self, numerateur: i128, denominateur: i128) -> i128 {
        assert!(denominateur > 0, "dénominateur d'arrondi non positif");
        match self {
            Arrondi::EuroInferieur => numerateur.div_euclid(denominateur),
            Arrondi::EuroSuperieur => -((-numerateur).div_euclid(denominateur)),
            Arrondi::EuroLePlusProche => (2 * numerateur + denominateur).div_euclid(2 * denominateur),
        }
    }
}

/// Quantification d'une valeur légale au pas de la loi (ADR 0003-A1, point 1) : renvoie l'entier `k` le
/// plus proche de `x × q` si `|x × q − k| ≤ 1e-9` et `|k| ≤ 2^53`, sinon `None` (valeur non finie, hors du
/// pas ou trop grande). La valeur canonique est alors [`canonique`]`(k, q)`.
pub fn quantifier(x: f64, q: i64) -> Option<i64> {
    if !x.is_finite() || q <= 0 {
        return None;
    }
    let y = x * q as f64;
    let plancher = y.floor();
    let k = if y - plancher >= 0.5 {
        plancher + 1.0
    } else {
        plancher
    };
    let limite = crate::unites::ENTIER_EXACT_MAX as f64;
    if (y - k).abs() <= 1e-9 && k.abs() <= limite {
        Some(k as i64)
    } else {
        None
    }
}

/// Valeur canonique `k / q` (division `f64` correctement arrondie), identique sur tous les hôtes.
pub fn canonique(k: i64, q: i64) -> f64 {
    k as f64 / q as f64
}

/// Conversion d'un réel en unité de jeu entière (ADR 0003-A4a, point 14) : au plus proche, la demie
/// s'éloignant de zéro (symétrique autour de 0), écrite avec `trunc` et `abs`, sans `round`. Une seule fois par
/// conversion. `None` pour une valeur non finie ou au-delà de 2^53.
pub fn entier_le_plus_proche(x: f64) -> Option<i64> {
    if !x.is_finite() || x.abs() > crate::unites::ENTIER_EXACT_MAX as f64 {
        return None;
    }
    let t = x.trunc();
    let reste = (x - t).abs();
    let k = if reste >= 0.5 {
        if x < 0.0 { t - 1.0 } else { t + 1.0 }
    } else {
        t
    };
    Some(k as i64)
}

#[cfg(test)]
mod tests {
    use super::Arrondi::*;

    #[test]
    fn entier_le_plus_proche_symetrique() {
        use super::entier_le_plus_proche as e;
        for (x, k) in [
            (0.0, 0),
            (0.49, 0),
            (0.5, 1),
            (1.5, 2),
            (2.4999, 2),
            (-0.5, -1),
            (-1.5, -2),
            (-0.49, 0),
        ] {
            assert_eq!(e(x), Some(k), "{x}");
            assert_eq!(e(-x), Some(-k), "{x}");
        }
        assert_eq!(e(f64::NAN), None);
        assert_eq!(e(1e300), None);
    }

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

    #[test]
    fn rationnel_exact() {
        // 37 668,50 € (cas C15 de FIS-001) : la fraction 0,50 compte pour 1.
        assert_eq!(EuroLePlusProche.appliquer_rationnel(3_766_850, 100), 37_669);
        assert_eq!(EuroLePlusProche.appliquer_rationnel(3_766_849, 100), 37_668);
        assert_eq!(EuroLePlusProche.appliquer_rationnel(-21, 2), -10);
        assert_eq!(EuroLePlusProche.appliquer_rationnel(-23, 2), -11);
        assert_eq!(EuroLePlusProche.appliquer_rationnel(7, 1), 7);
        assert_eq!(EuroInferieur.appliquer_rationnel(-1, 3), -1);
        assert_eq!(EuroInferieur.appliquer_rationnel(5, 3), 1);
        assert_eq!(EuroSuperieur.appliquer_rationnel(5, 3), 2);
        assert_eq!(EuroSuperieur.appliquer_rationnel(-5, 3), -1);
        assert_eq!(EuroSuperieur.appliquer_rationnel(6, 3), 2);
    }

    #[test]
    #[should_panic(expected = "dénominateur")]
    fn rationnel_denominateur_nul() {
        EuroLePlusProche.appliquer_rationnel(1, 0);
    }

    #[test]
    fn quantification() {
        use super::{canonique, quantifier};
        assert_eq!(quantifier(0.12, 10_000), Some(1_200));
        assert_eq!(quantifier(0.12000000000000001, 10_000), Some(1_200));
        assert_eq!(quantifier(0.1 + 0.05, 10_000), Some(1_500));
        assert_eq!(quantifier(0.4525, 10_000), Some(4_525));
        assert_eq!(quantifier(0.12345, 10_000), None);
        assert_eq!(quantifier(1.0 + 1e-9, 10_000), None);
        assert_eq!(quantifier(-1e-9, 10_000), None);
        assert_eq!(quantifier(1791.0, 1), Some(1_791));
        assert_eq!(quantifier(1791.5, 1), None);
        assert_eq!(quantifier(2.5, 4), Some(10));
        assert_eq!(quantifier(0.3, 4), None);
        assert_eq!(quantifier(-0.75, 4), Some(-3));
        assert_eq!(quantifier(f64::NAN, 1), None);
        assert_eq!(quantifier(1e300, 1), None);
        assert_eq!(canonique(1_200, 10_000), 0.12);
        assert_eq!(canonique(4_525, 10_000), 0.4525);
    }
}
