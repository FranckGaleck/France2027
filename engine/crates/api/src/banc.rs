//! Banc `libm` (ADR 0003, D6) : une divergence de `libm` entre plateformes se voit indépendamment du modèle.
//!
//! 4 096 entrées par fonction tirées du flux `banc.libm` de la graine 0, dans l'ordre `exp`, `ln`, `pow`,
//! `log1p`, `expm1` (pour `pow`, la base puis l'exposant). Domaines : `exp` et `expm1` sur [−50, 50[,
//! `ln` sur ]0, 10^6], `log1p` sur ]−1, 10], `pow` base ]0, 100] et exposant [−10, 10[. Empreinte : BLAKE3
//! (contexte « france2027 2026-12 banc libm ») des sorties en bits petit-boutistes, dans l'ordre.

use f27_core::empreinte::{CONTEXTE_BANC_LIBM, CONTEXTE_BANC_MATH, empreinte_octets};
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

/// Banc mathématique (ADR 0003-A4a, point 7) : une divergence d'`erfc`, de `Φ`, de `Φ⁻¹`, des quantiles, de
/// Cholesky, du quantile de type 7 ou des tirages indexés entre hôtes se voit indépendamment du modèle.
/// `banc_libm` reste inchangé.
#[derive(Clone, Debug, PartialEq)]
pub struct BancMath {
    pub sorties: Vec<f64>,
    pub empreinte: Empreinte,
}

impl Serialize for BancMath {
    fn serialize<S: Serializer>(&self, s: S) -> Result<S::Ok, S::Error> {
        let mut st = s.serialize_struct("BancMath", 2)?;
        st.serialize_field("sorties", &self.sorties)?;
        st.serialize_field("empreinte", &self.empreinte.hex())?;
        st.end()
    }
}

impl BancMath {
    /// JSON `{"sorties": [...], "empreinte": "..."}` pour les hôtes.
    pub fn vers_json(&self) -> Result<String, f27_core::ErreurMoteur> {
        crate::agregats::vers_json(self)
    }
}

/// Calcule le banc mathématique. Entrées fixées (grilles et matrices écrites ici, tirages indexés de la
/// graine 0), sorties dans l'ordre :
/// 1. `erfc` puis `Φ` sur `x = −6 + 12 i / 4096`, i = 0 à 4096 ;
/// 2. `Φ⁻¹` sur `p = (i + 0,5) / 4096`, i = 0 à 4095, puis sur sept valeurs de queue ;
/// 3. quantiles triangulaires (trois lois) et uniforme sur la même grille de `p` ;
/// 4. facteurs de Cholesky (triangle inférieur) de trois familles de matrices définies positives, n = 1 à 12
///    (Hilbert : n = 1 à 8) ;
/// 5. 1 024 normales du tirage des conseillers `Membres{0, "banc.math"}` du flux `ensemble`, avec la clé
///    dérivée de la graine 0 (A4b, point 8) ;
/// 6. quantiles de type 7 (0,1 ; 0,5 ; 0,9) de ces normales par paquets de 30.
pub fn banc_math() -> Result<BancMath, f27_core::ErreurMoteur> {
    use f27_core::algebre::{cholesky, indice, taille_triangle};
    use f27_core::lois::{quantile_triangulaire, quantile_uniforme};
    use f27_core::stats::quantile_type7;

    let mut sorties = Vec::new();
    let xs: Vec<f64> = (0..=4096).map(|i| -6.0 + 12.0 * f64::from(i) / 4096.0).collect();
    sorties.extend(xs.iter().map(|&x| math::erfc(x)));
    sorties.extend(xs.iter().map(|&x| math::phi(x)));
    let ps: Vec<f64> = (0..4096).map(|i| (f64::from(i) + 0.5) / 4096.0).collect();
    for &p in &ps {
        sorties.push(math::phi_inv(p)?);
    }
    let deux_moins_53 = f64::EPSILON / 2.0;
    for p in [
        1e-300,
        1e-100,
        1e-20,
        1e-10,
        deux_moins_53,
        1.0 - deux_moins_53,
        1.0 - 1e-10,
    ] {
        sorties.push(math::phi_inv(p)?);
    }
    for (a, c, b) in [(0.0, 0.2, 0.5), (-2.0, -1.5, -0.4), (0.8, 0.8, 1.4)] {
        sorties.extend(ps.iter().map(|&p| quantile_triangulaire(p, a, c, b)));
    }
    sorties.extend(ps.iter().map(|&p| quantile_uniforme(p, 0.5, 1.5)));
    for n in 1..=12usize {
        let mut brownien = vec![0.0; taille_triangle(n)];
        let mut ar1 = vec![0.0; taille_triangle(n)];
        let mut hilbert = vec![0.0; taille_triangle(n)];
        for i in 0..n {
            for j in 0..=i {
                brownien[indice(i, j)] = (j + 1) as f64;
                let mut r = 1.0;
                for _ in 0..(i - j) {
                    r *= 0.5;
                }
                ar1[indice(i, j)] = r;
                hilbert[indice(i, j)] = 1.0 / (i + j + 1) as f64;
            }
        }
        sorties.extend(cholesky(&brownien, n)?);
        sorties.extend(cholesky(&ar1, n)?);
        if n <= 8 {
            sorties.extend(cholesky(&hilbert, n)?);
        }
    }
    // Tirage des conseillers (A4b, point 8) : la clé dérivée de la graine 0, sur la clé `Membres`.
    let cle = f27_core::CleConseillers::depuis_graine(Graine::depuis_u64(0)?);
    let mut g = f27_core::tirage_conseillers(
        &cle,
        flux::ENSEMBLE,
        &f27_core::Cle::Membres {
            revision: 0,
            parametre: "banc.math".to_owned(),
        },
    );
    let normales: Vec<f64> = (0..1024).map(|_| g.normale()).collect();
    sorties.extend(&normales);
    for paquet in normales.chunks(30) {
        for q in [0.1, 0.5, 0.9] {
            sorties.push(quantile_type7(paquet, q).unwrap_or(f64::NAN));
        }
    }
    if sorties.iter().any(|x| !x.is_finite()) {
        return Err(f27_core::ErreurMoteur::ValeurNonFinie {
            contexte: "banc mathématique".to_owned(),
        });
    }
    let mut octets = Vec::with_capacity(8 * sorties.len());
    for s in &sorties {
        octets.extend_from_slice(&s.to_le_bytes());
    }
    Ok(BancMath {
        empreinte: empreinte_octets(CONTEXTE_BANC_MATH, &octets),
        sorties,
    })
}
