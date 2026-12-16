//! Quantiles des lois marginales du registre (ADR 0003-A4a, point 6) : `θ_j = F_j⁻¹(u)`, `u ∈ ]0, 1[`.
//!
//! Formes fermées avec `sqrt` seulement (exact en IEEE 754). La loi normale tronquée attend la convention de
//! son écart-type (A4b) : un paramètre de cette loi dans le monde caché est refusé au chargement.

/// Quantile de la loi triangulaire de minimum `a`, mode `c` et maximum `b` (`a ≤ c ≤ b`). Loi dégénérée
/// (`a = b`) : `a`.
pub fn quantile_triangulaire(u: f64, a: f64, c: f64, b: f64) -> f64 {
    let largeur = b - a;
    if largeur <= 0.0 {
        return a;
    }
    let f_mode = (c - a) / largeur;
    if u < f_mode {
        a + (u * largeur * (c - a)).sqrt()
    } else {
        b - ((1.0 - u) * largeur * (b - c)).sqrt()
    }
}

/// Quantile de la loi uniforme sur `[a, b]`.
pub fn quantile_uniforme(u: f64, a: f64, b: f64) -> f64 {
    a + u * (b - a)
}

/// Fonction de répartition de la loi triangulaire (`a ≤ c ≤ b`) ; loi dégénérée : 1 à partir de `a`.
pub fn repartition_triangulaire(x: f64, a: f64, c: f64, b: f64) -> f64 {
    let largeur = b - a;
    if largeur <= 0.0 {
        return if x >= a { 1.0 } else { 0.0 };
    }
    if x <= a {
        0.0
    } else if x >= b {
        1.0
    } else if x <= c {
        (x - a) * (x - a) / (largeur * (c - a))
    } else {
        1.0 - (b - x) * (b - x) / (largeur * (b - c))
    }
}

/// Fonction de répartition de la loi uniforme sur `[a, b]` ; loi dégénérée : 1 à partir de `a`.
pub fn repartition_uniforme(x: f64, a: f64, b: f64) -> f64 {
    if b <= a {
        return if x >= a { 1.0 } else { 0.0 };
    }
    ((x - a) / (b - a)).clamp(0.0, 1.0)
}

#[cfg(test)]
mod tests {
    #[test]
    fn repartitions_inverses_des_quantiles() {
        for u in [0.05, 0.3, 0.5, 0.77, 0.95] {
            let x = quantile_triangulaire(u, 0.3, 0.68, 1.0);
            assert!((repartition_triangulaire(x, 0.3, 0.68, 1.0) - u).abs() < 1e-12);
            let y = quantile_uniforme(u, 2.0, 4.0);
            assert!((repartition_uniforme(y, 2.0, 4.0) - u).abs() < 1e-15);
        }
        assert_eq!(repartition_triangulaire(0.2, 0.3, 0.68, 1.0), 0.0);
        assert_eq!(repartition_triangulaire(1.2, 0.3, 0.68, 1.0), 1.0);
    }

    use super::*;

    #[test]
    fn triangulaire() {
        // Mode au milieu : médiane au mode, symétrie.
        assert_eq!(quantile_triangulaire(0.5, 0.0, 1.0, 2.0), 1.0);
        let a = quantile_triangulaire(0.1, 0.0, 1.0, 2.0);
        let b = quantile_triangulaire(0.9, 0.0, 1.0, 2.0);
        assert!((a + b - 2.0).abs() < 1e-15);
        // Bornes et mode en bord.
        assert_eq!(quantile_triangulaire(0.0, 0.8, 0.8, 1.4), 0.8);
        assert!(quantile_triangulaire(1e-12, 0.0, 0.2, 0.5) > 0.0);
        assert!(quantile_triangulaire(1.0 - 1e-12, 0.0, 0.2, 0.5) < 0.5);
        assert_eq!(quantile_triangulaire(0.3, 3.0, 3.0, 3.0), 3.0);
        // Monotone.
        let mut prec = f64::NEG_INFINITY;
        for i in 1..1000 {
            let x = quantile_triangulaire(i as f64 / 1000.0, -2.0, -1.5, -0.4);
            assert!(x >= prec);
            prec = x;
        }
    }

    #[test]
    fn uniforme() {
        assert_eq!(quantile_uniforme(0.0, 2.0, 4.0), 2.0);
        assert_eq!(quantile_uniforme(0.5, 2.0, 4.0), 3.0);
    }
}
