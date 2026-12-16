//! Φ et Φ⁻¹ contre une référence en haute précision (ADR 0003-A4a, points 7 et 19).

#[path = "donnees/reference_normale.rs"]
mod reference;

use f27_core::math::{phi, phi_inv};

#[test]
fn phi_inv_contre_reference() {
    let mut pire = 0.0f64;
    for &(p, x) in reference::PHI_INV {
        let obtenu = phi_inv(p).unwrap();
        let ecart = (obtenu - x).abs() / x.abs().max(1.0);
        pire = pire.max(ecart);
        assert!(
            ecart <= 2e-15,
            "Φ⁻¹({p}) = {obtenu}, référence {x}, écart relatif {ecart:e}"
        );
    }
    eprintln!("Φ⁻¹ : pire écart relatif {pire:e}");
}

#[test]
fn phi_contre_reference() {
    let mut pire = 0.0f64;
    for &(x, p) in reference::PHI {
        let obtenu = phi(x);
        let ecart = (obtenu - p).abs() / p;
        pire = pire.max(ecart);
        assert!(
            ecart <= 1e-14,
            "Φ({x}) = {obtenu}, référence {p}, écart relatif {ecart:e}"
        );
    }
    eprintln!("Φ : pire écart relatif {pire:e}");
}

/// `Φ⁻¹(Φ(x))` revient sur `x` à l'erreur de représentation de `Φ(x)` près : un écart d'un ulp sur `Φ(x)` se
/// traduit par `ulp / φ(x)` sur `x` (conditionnement, grand dans la queue droite où `Φ(x)` est proche de 1).
#[test]
fn aller_retour_sur_la_grille() {
    for &(x, p) in reference::PHI {
        let retour = phi_inv(phi(x)).unwrap();
        let densite = f27_core::math::exp(-0.5 * x * x) / (2.0 * core::f64::consts::PI).sqrt();
        let tolerance = 1e-14 * x.abs().max(1.0) + 4.0 * f64::EPSILON * p / densite;
        assert!(
            (retour - x).abs() <= tolerance,
            "{x} → {retour} (tolérance {tolerance:e})"
        );
    }
}
