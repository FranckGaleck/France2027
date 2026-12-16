//! Sommes à ordre fixé et médiane pondérée (ADR 0003, D7).
//!
//! Somme séquentielle de gauche à droite à partir de zéro, en `f64`, sans compensation, dans l'ordre
//! fourni par l'appelant (ordre croissant des indices de foyers, puis ordre de `territoires.json`).

use core::ops::Add;

use crate::unites::{Euros, Personnes, Poids, Ratio};

/// Grandeur additive dont le zéro est connu.
pub trait Sommable: Copy + Add<Output = Self> {
    /// Élément neutre de l'addition.
    const ZERO_SOMME: Self;
}

impl Sommable for Euros {
    const ZERO_SOMME: Self = Euros::ZERO;
}
impl Sommable for Poids {
    const ZERO_SOMME: Self = Poids::ZERO;
}
impl Sommable for Personnes {
    const ZERO_SOMME: Self = Personnes::ZERO;
}
impl Sommable for Ratio {
    const ZERO_SOMME: Self = Ratio::ZERO;
}
impl Sommable for f64 {
    const ZERO_SOMME: Self = 0.0;
}

/// Somme séquentielle dans l'ordre de l'itérateur, à partir de zéro. Seule façon de sommer dans le moteur.
pub fn somme_ordonnee<T: Sommable>(termes: impl IntoIterator<Item = T>) -> T {
    let mut total = T::ZERO_SOMME;
    for t in termes {
        total = total + t;
    }
    total
}

/// Médiane pondérée (D7) : éléments triés par `(valeur, indice)` avec `total_cmp` ; médiane = première
/// valeur pour laquelle le poids cumulé atteint la moitié du poids total. Le poids total est sommé dans
/// l'ordre de l'entrée (indices croissants). `None` si l'entrée est vide.
pub fn mediane_ponderee(elements: &[(u32, Euros, Poids)]) -> Option<Euros> {
    if elements.is_empty() {
        return None;
    }
    let total = somme_ordonnee(elements.iter().map(|e| e.2));
    let moitie = total.valeur() * 0.5;
    let mut tries: Vec<&(u32, Euros, Poids)> = elements.iter().collect();
    tries.sort_by(|a, b| a.1.total_cmp(&b.1).then(a.0.cmp(&b.0)));
    let mut cumul = Poids::ZERO;
    for e in &tries {
        cumul += e.2;
        if cumul.valeur() >= moitie {
            return Some(e.1);
        }
    }
    tries.last().map(|e| e.1)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn e(v: f64) -> Euros {
        Euros::nouveau(v).unwrap()
    }
    fn p(v: f64) -> Poids {
        Poids::nouveau(v).unwrap()
    }

    #[test]
    fn somme_gauche_a_droite() {
        // (1e16 + 1) + 1 = 1e16 en f64, alors que 1e16 + (1 + 1) = 1e16 + 2 : l'ordre compte.
        let s = somme_ordonnee([e(1e16), e(1.0), e(1.0)]);
        assert_eq!(s.valeur(), 1e16);
        let s2 = somme_ordonnee([e(1.0), e(1.0), e(1e16)]);
        assert_eq!(s2.valeur(), 1e16 + 2.0);
        assert_eq!(somme_ordonnee(Vec::<Euros>::new()), Euros::ZERO);
    }

    #[test]
    fn mediane() {
        assert_eq!(mediane_ponderee(&[]), None);
        let el = [(0, e(30.0), p(1.0)), (1, e(10.0), p(1.0)), (2, e(20.0), p(1.0))];
        assert_eq!(mediane_ponderee(&el), Some(e(20.0)));
        let el = [(0, e(30.0), p(10.0)), (1, e(10.0), p(1.0)), (2, e(20.0), p(1.0))];
        assert_eq!(mediane_ponderee(&el), Some(e(30.0)));
        // Poids cumulé exactement à la moitié : première valeur qui l'atteint.
        let el = [(0, e(10.0), p(1.0)), (1, e(20.0), p(1.0))];
        assert_eq!(mediane_ponderee(&el), Some(e(10.0)));
    }
}
