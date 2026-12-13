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

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn valeurs_exactes_connues() {
        assert_eq!(exp(0.0), 1.0);
        assert_eq!(ln(1.0), 0.0);
        assert_eq!(pow(2.0, 10.0), 1024.0);
        assert_eq!(log1p(0.0), 0.0);
        assert_eq!(expm1(0.0), 0.0);
    }
}
