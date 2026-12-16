//! Constantes numériques du moteur (pas des constantes économiques) : plafonds d'essais et tolérances.

/// Nombre d'essais du tirage conditionné par les contraintes entre paramètres (essais 0 à 63 ; ADR 0003-A6,
/// point 1). Au-delà, le vecteur prend les centrales.
pub const ESSAIS_MAX_CONTRAINTES: u8 = 64;

/// Tolérance relative des invariants comptables : `|écart| ≤ 1e-9 ×` PIB nominal du trimestre (ADR 0003-A4b,
/// point 17).
pub const TOLERANCE_INVARIANTS: f64 = 1e-9;
