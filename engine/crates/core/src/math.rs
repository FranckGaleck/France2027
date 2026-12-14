//! Fonctions transcendantes déterministes (ADR 0003, D6) : `libm` uniquement.
//!
//! Les méthodes `f64::exp`, `f64::ln`, `f64::powf`… sont interdites ailleurs par `clippy.toml` : leurs
//! résultats peuvent différer d'une plateforme ou d'un moteur WebAssembly à l'autre. Ce module est le seul
//! point d'entrée. `+ − × ÷`, `sqrt`, `abs`, `floor`, `ceil`, `trunc`, `min`, `max`, `clamp` et `total_cmp`
//! restent permis partout (exacts en IEEE 754).

/// e^x.
#[inline]
pub fn exp(x: f64) -> f64 {
    libm::exp(x)
}

/// Logarithme népérien.
#[inline]
pub fn ln(x: f64) -> f64 {
    libm::log(x)
}

/// x^y.
#[inline]
pub fn pow(x: f64, y: f64) -> f64 {
    libm::pow(x, y)
}

/// ln(1 + x), précis près de 0.
#[inline]
pub fn log1p(x: f64) -> f64 {
    libm::log1p(x)
}

/// e^x − 1, précis près de 0.
#[inline]
pub fn expm1(x: f64) -> f64 {
    libm::expm1(x)
}

/// Fonction d'erreur complémentaire (`libm`, A4a point 7).
#[inline]
pub fn erfc(x: f64) -> f64 {
    libm::erfc(x)
}

/// Fonction de répartition de la loi normale centrée réduite : `Φ(x) = 0,5 × erfc(−x / √2)`.
#[inline]
pub fn phi(x: f64) -> f64 {
    0.5 * erfc(-x / core::f64::consts::SQRT_2)
}

/// Quantile de la loi normale centrée réduite, `Φ⁻¹(p)` : algorithme AS 241 de Wichura (1988), PPND16
/// (polynômes rationnels, précision relative d'environ 1e-16). N'emploie que `+ − × ÷`, `sqrt` et `ln` de
/// `libm`. Refuse `p ∉ ]0, 1[` avec `CalculNumerique` (A4a, point 7). Coefficients publiés (Applied
/// Statistics 37(3), 1988), recopiés à pleine précision : le compilateur les arrondit au `f64` le plus proche.
#[allow(clippy::excessive_precision)]
pub fn phi_inv(p: f64) -> Result<f64, crate::ErreurMoteur> {
    if !(p > 0.0 && p < 1.0) {
        return Err(crate::ErreurMoteur::calcul(format!(
            "phi_inv : probabilité {p} hors de ]0, 1["
        )));
    }
    let q = p - 0.5;
    if q.abs() <= 0.425 {
        let r = 0.180625 - q * q;
        let num = ((((((r * 2509.0809287301226727 + 33430.575583588128105) * r + 67265.770927008700853)
            * r
            + 45921.953931549871457)
            * r
            + 13731.693765509461125)
            * r
            + 1971.5909503065514427)
            * r
            + 133.14166789178437745)
            * r
            + 3.387132872796366608;
        let den = ((((((r * 5226.495278852545925 + 28729.085735721942674) * r + 39307.89580009271061) * r
            + 21213.794301586595867)
            * r
            + 5394.1960214247511077)
            * r
            + 687.1870074920579083)
            * r
            + 42.313330701600911252)
            * r
            + 1.0;
        return Ok(q * num / den);
    }
    let mut r = if q < 0.0 { p } else { 1.0 - p };
    r = (-ln(r)).sqrt();
    let val = if r <= 5.0 {
        r -= 1.6;
        let num = ((((((r * 7.7454501427834140764e-4 + 0.0227238449892691845833) * r
            + 0.24178072517745061177)
            * r
            + 1.27045825245236838258)
            * r
            + 3.64784832476320460504)
            * r
            + 5.7694972214606914055)
            * r
            + 4.6303378461565452959)
            * r
            + 1.42343711074968357734;
        let den = ((((((r * 1.05075007164441684324e-9 + 5.475938084995344946e-4) * r
            + 0.0151986665636164571966)
            * r
            + 0.14810397642748007459)
            * r
            + 0.68976733498510000455)
            * r
            + 1.6763848301838038494)
            * r
            + 2.05319162663775882187)
            * r
            + 1.0;
        num / den
    } else {
        r -= 5.0;
        let num = ((((((r * 2.01033439929228813265e-7 + 2.71155556874348757815e-5) * r
            + 0.0012426609473880784386)
            * r
            + 0.026532189526576123093)
            * r
            + 0.29656057182850489123)
            * r
            + 1.7848265399172913358)
            * r
            + 5.4637849111641143699)
            * r
            + 6.6579046435011037772;
        let den = ((((((r * 2.04426310338993978564e-15 + 1.4215117583164458887e-7) * r
            + 1.8463183175100546818e-5)
            * r
            + 7.868691311456132591e-4)
            * r
            + 0.0148753612908506148525)
            * r
            + 0.13692988092273580531)
            * r
            + 0.59983220655588793769)
            * r
            + 1.0;
        num / den
    };
    Ok(if q < 0.0 { -val } else { val })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn normale_valeurs_connues() {
        assert_eq!(phi(0.0), 0.5);
        assert_eq!(phi_inv(0.5).unwrap(), 0.0);
        assert!((phi(1.959_963_984_540_054) - 0.975).abs() < 1e-15);
        assert!((phi_inv(0.975).unwrap() - 1.959_963_984_540_054).abs() < 1e-14);
        assert!((phi_inv(1e-10).unwrap() + 6.361_340_902_404_056).abs() < 1e-12);
        for p in [0.0, 1.0, -0.1, 1.5, f64::NAN] {
            assert_eq!(phi_inv(p).unwrap_err().code(), "CALCUL_NUMERIQUE", "{p}");
        }
        // Symétrie exacte : Φ⁻¹(1 − p) = −Φ⁻¹(p) quand 1 − p et 1 − (1 − p) sont exacts (p dyadique).
        for p in [0.375, 0.25, 0.125, 0.0625, 1.0 / 1_048_576.0] {
            assert_eq!(phi_inv(1.0 - p).unwrap(), -phi_inv(p).unwrap());
        }
    }

    #[test]
    fn valeurs_exactes_connues() {
        assert_eq!(exp(0.0), 1.0);
        assert_eq!(ln(1.0), 0.0);
        assert_eq!(pow(2.0, 10.0), 1024.0);
        assert_eq!(log1p(0.0), 0.0);
        assert_eq!(expm1(0.0), 0.0);
    }
}
