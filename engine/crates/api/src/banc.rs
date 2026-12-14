//! Banc `libm` (ADR 0003, D6) : une divergence de `libm` entre plateformes se voit indépendamment du modèle.
//!
//! 4 096 entrées par fonction tirées du flux `banc.libm` de la graine 0, dans l'ordre `exp`, `ln`, `pow`,
//! `log1p`, `expm1` (pour `pow`, la base puis l'exposant). Domaines : `exp` et `expm1` sur [−50, 50[,
//! `ln` sur ]0, 10^6], `log1p` sur ]−1, 10], `pow` base ]0, 100] et exposant [−10, 10[. Empreinte : BLAKE3
//! (contexte « france2027 2026-12 banc libm ») des sorties en bits petit-boutistes, dans l'ordre.

use f27_core::empreinte::{CONTEXTE_BANC_LIBM, empreinte_octets};
use f27_core::{Empreinte, Graine, flux, math};
use serde::ser::SerializeStruct;
use serde::{Serialize, Serializer};

/// Entrées par fonction.
pub const ENTREES_PAR_FONCTION: usize = 4096;

/// Sorties du banc et leur empreinte.
#[derive(Clone, Debug, PartialEq)]
pub struct BancLibm {
    pub sorties: Vec<f64>,
    pub empreinte: Empreinte,
}

impl Serialize for BancLibm {
    fn serialize<S: Serializer>(&self, s: S) -> Result<S::Ok, S::Error> {
        let mut st = s.serialize_struct("BancLibm", 2)?;
        st.serialize_field("sorties", &self.sorties)?;
        st.serialize_field("empreinte", &self.empreinte.hex())?;
        st.end()
    }
}

impl BancLibm {
    /// JSON `{"sorties": [...], "empreinte": "..."}` pour les hôtes.
    pub fn vers_json(&self) -> Result<String, f27_core::ErreurMoteur> {
        crate::agregats::vers_json(self)
    }
}

/// Calcule le banc.
pub fn banc_libm() -> BancLibm {
    // La graine 0 est toujours valide.
    let graine = Graine::depuis_u64(0).unwrap_or_else(|_| unreachable!());
    let mut g = flux::generateur(graine, flux::BANC_LIBM);
    let mut sorties = Vec::with_capacity(5 * ENTREES_PAR_FONCTION);
    for _ in 0..ENTREES_PAR_FONCTION {
        let x = -50.0 + 100.0 * g.reel();
        sorties.push(math::exp(x));
    }
    for _ in 0..ENTREES_PAR_FONCTION {
        let x = 1e6 * (1.0 - g.reel());
        sorties.push(math::ln(x));
    }
    for _ in 0..ENTREES_PAR_FONCTION {
        let base = 100.0 * (1.0 - g.reel());
        let exposant = -10.0 + 20.0 * g.reel();
        sorties.push(math::pow(base, exposant));
    }
    for _ in 0..ENTREES_PAR_FONCTION {
        let x = -1.0 + 11.0 * (1.0 - g.reel());
        sorties.push(math::log1p(x));
    }
    for _ in 0..ENTREES_PAR_FONCTION {
        let x = -50.0 + 100.0 * g.reel();
        sorties.push(math::expm1(x));
    }
    let mut octets = Vec::with_capacity(8 * sorties.len());
    for s in &sorties {
        octets.extend_from_slice(&s.to_le_bytes());
    }
    BancLibm {
        empreinte: empreinte_octets(CONTEXTE_BANC_LIBM, &octets),
        sorties,
    }
}
