//! Statistiques d'ensemble déterministes (ADR 0003-A4a, point 7).

use crate::somme::somme_ordonnee;

/// Quantile empirique de type 7 (interpolation linéaire des statistiques d'ordre, convention de R par
/// défaut) des valeurs `x_m`, `m = 0..M−1`, pour `q ∈ [0, 1]`. Tri par `(valeur.total_cmp, m)` : les clés sont
/// toutes distinctes, donc le résultat ne dépend pas de l'algorithme de tri. `None` si l'entrée est vide.
pub fn quantile_type7(valeurs: &[f64], q: f64) -> Option<f64> {
    let n = valeurs.len();
    if n == 0 || !(0.0..=1.0).contains(&q) {
        return None;
    }
    let mut tries: Vec<(f64, usize)> = valeurs.iter().copied().zip(0..).collect();
    tries.sort_by(|a, b| a.0.total_cmp(&b.0).then(a.1.cmp(&b.1)));
    let h = (n - 1) as f64 * q;
    let bas = h.floor();
    let i = bas as usize;
    let x_bas = tries[i].0;
    if i + 1 >= n {
        return Some(x_bas);
    }
    let x_haut = tries[i + 1].0;
    Some(x_bas + (h - bas) * (x_haut - x_bas))
}

/// Moyenne dans l'ordre des membres.
pub fn moyenne(valeurs: &[f64]) -> Option<f64> {
    if valeurs.is_empty() {
        return None;
    }
    Some(somme_ordonnee(valeurs.iter().copied()) / valeurs.len() as f64)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn type7_comme_r() {
        // R : quantile(c(1, 2, 3, 4), c(0, 0.1, 0.5, 0.9, 1)) = 1.0 1.3 2.5 3.7 4.0
        let x = [3.0, 1.0, 4.0, 2.0];
        for (q, attendu) in [(0.0, 1.0), (0.1, 1.3), (0.5, 2.5), (0.9, 3.7), (1.0, 4.0)] {
            let v = quantile_type7(&x, q).unwrap();
            assert!((v - attendu).abs() < 1e-15, "{q} : {v}");
        }
        assert_eq!(quantile_type7(&[], 0.5), None);
        assert_eq!(quantile_type7(&[7.0], 0.9), Some(7.0));
        // Valeurs égales : bande dégénérée.
        assert_eq!(quantile_type7(&[5.0; 30], 0.1), Some(5.0));
        assert_eq!(moyenne(&[1.0, 2.0, 6.0]), Some(3.0));
    }
}
