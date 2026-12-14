//! Ensemble des conseillers (ADR 0003-A4a, point 6) : lois marginales du registre, tirage des membres par
//! hypercube latin dans la loi latente `N(μ, Σ)`. Structure seulement : la fiche JEU-001 (brouillon) fixera
//! les valeurs ; ce module ne lit jamais le monde caché ni le flux `monde`. Ses tirages passent par la clé
//! dérivée des conseillers (A4b, point 8), jamais par la graine de la partie.

use f27_core::algebre::{cholesky, identite, produit_triangle_vecteur};
use f27_core::flux::ENSEMBLE;
use f27_core::lois::{quantile_triangulaire, quantile_uniforme};
use f27_core::math::{phi, phi_inv};
use f27_core::unites::Ratio;
use f27_core::{Cle, CleConseillers, ErreurMoteur, tirage_conseillers};
use f27_econ::parametres::{Distribution, Unite, Valeur};
use serde::{Deserialize, Serialize};

use crate::sections::Conseillers;

/// Loi marginale d'un paramètre incertain du monde (`nature: monde`, distribution non fixe), connue de tous.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct LoiMarginale {
    pub id: String,
    pub unite: Unite,
    pub distribution: Distribution,
    pub basse: f64,
    pub centrale: f64,
    pub haute: f64,
}

impl LoiMarginale {
    /// `F⁻¹(u)` : triangulaire (min = basse, mode = centrale, max = haute) ou uniforme sur [basse, haute].
    /// La loi normale tronquée est refusée tant qu'A4b n'a pas fixé la convention de son écart-type.
    pub fn quantile(&self, u: f64) -> Result<f64, ErreurMoteur> {
        match self.distribution {
            Distribution::Triangulaire => Ok(quantile_triangulaire(u, self.basse, self.centrale, self.haute)),
            Distribution::Uniforme => Ok(quantile_uniforme(u, self.basse, self.haute)),
            Distribution::Fixe => Ok(self.centrale),
            Distribution::NormaleTronquee => Err(ErreurMoteur::donnees(
                "params.json",
                format!(
                    "{} : loi normale tronquée dans le monde caché, refusée tant que la convention de son \
                     écart-type n'est pas fixée (ADR 0003-A4a, point 6)",
                    self.id
                ),
            )),
        }
    }

    /// `θ = F⁻¹(Φ(z))`, typé par l'unité du registre.
    pub fn theta(&self, z: f64) -> Result<Valeur, ErreurMoteur> {
        Valeur::nouvelle(self.unite, self.quantile(phi(z))?)
    }
}

/// Plus grand réel strictement inférieur à 1 (`1 − 2⁻⁵³`).
const SOUS_UN: f64 = 1.0 - f64::EPSILON / 2.0;

/// Normales de l'hypercube latin pour le paramètre `id` : permutation `π` de 1..M (Fisher-Yates) puis `M`
/// uniformes ouvertes, toutes tirées de la clé `Membres{revision, id}` du flux `ensemble` (tirage des
/// conseillers, A4b, point 8), dans cet ordre ;
/// `n_m = Φ⁻¹((π(m) − 1 + U_m) / M)`. Le quotient est ramené sous 1 s'il l'atteint par arrondi (règle fixe,
/// pour toute valeur de `M`).
pub fn normales_hypercube(
    cle: &CleConseillers,
    revision: u32,
    id: &str,
    m: usize,
) -> Result<Vec<f64>, ErreurMoteur> {
    let mut g = tirage_conseillers(
        cle,
        ENSEMBLE,
        &Cle::Membres {
            revision,
            parametre: id.to_owned(),
        },
    );
    let mut pi: Vec<u64> = (1..=m as u64).collect();
    for i in (1..m).rev() {
        let j = g.entier_borne(i as u64 + 1) as usize;
        pi.swap(i, j);
    }
    let taille = m as f64;
    pi.iter()
        .map(|&p| {
            let u = g.uniforme_ouverte();
            let x = ((p - 1) as f64 + u) / taille;
            phi_inv(x.min(SOUS_UN))
        })
        .collect()
}

/// Tire les `M` membres `z_m = μ + L_Σ n_m` (A4a, point 6), sans Iman-Conover.
pub fn tirer_membres(
    cle: &CleConseillers,
    ids: &[String],
    mu: &[Ratio],
    sigma: &[Ratio],
    revision: u32,
    m: usize,
) -> Result<Vec<Vec<Ratio>>, ErreurMoteur> {
    let p = ids.len();
    let sigma_f: Vec<f64> = sigma.iter().map(|x| x.valeur()).collect();
    let l = cholesky(&sigma_f, p)?;
    let normales: Vec<Vec<f64>> = ids
        .iter()
        .map(|id| normales_hypercube(cle, revision, id, m))
        .collect::<Result<_, _>>()?;
    (0..m)
        .map(|k| {
            let n: Vec<f64> = (0..p).map(|j| normales[j][k]).collect();
            let ln = produit_triangle_vecteur(&l, &n);
            mu.iter()
                .zip(ln)
                .map(|(a, b)| Ratio::depuis_reel(a.valeur() + b))
                .collect()
        })
        .collect()
}

/// Conseillers au lancement : `μ = 0`, `Σ = C` (`C = I` tant qu'A4b n'a pas fixé les corrélations par école),
/// membres tirés à la révision 0.
pub fn conseillers_initiaux(
    cle: &CleConseillers,
    ids: Vec<String>,
    m: usize,
) -> Result<Conseillers, ErreurMoteur> {
    let p = ids.len();
    let mu = vec![Ratio::ZERO; p];
    let sigma: Vec<Ratio> = identite(p)
        .into_iter()
        .map(Ratio::depuis_reel)
        .collect::<Result<_, _>>()?;
    let membres = tirer_membres(cle, &ids, &mu, &sigma, 0, m)?;
    Ok(Conseillers {
        ids,
        mu,
        sigma,
        membres,
        revision: 0,
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Clé de test : 32 octets fixés (la dérivation relève de `f27-api`).
    fn cle(n: u8) -> CleConseillers {
        CleConseillers::depuis_octets([n; 32])
    }

    #[test]
    fn hypercube_une_normale_par_strate() {
        let g = &cle(27);
        let n = normales_hypercube(g, 0, "a.b", 30).unwrap();
        assert_eq!(n.len(), 30);
        // Chaque strate ](k − 1)/M, k/M[ contient exactement une valeur.
        let mut strates: Vec<usize> = n.iter().map(|x| (phi(*x) * 30.0).floor() as usize).collect();
        strates.sort();
        assert_eq!(strates, (0..30).collect::<Vec<_>>());
        assert_eq!(n, normales_hypercube(g, 0, "a.b", 30).unwrap());
        assert_ne!(n, normales_hypercube(g, 1, "a.b", 30).unwrap());
    }

    #[test]
    fn membres_initiaux() {
        let g = &cle(1);
        let ids = vec!["a.x".to_owned(), "b.y".to_owned()];
        let c = conseillers_initiaux(g, ids.clone(), 30).unwrap();
        assert_eq!(c.nb_membres(), 30);
        assert_eq!(c.sigma.len(), 3);
        // Σ = I : z_m = n_m, et le premier paramètre ne dépend pas de la présence du second.
        let seul = conseillers_initiaux(g, vec!["a.x".to_owned()], 30).unwrap();
        for k in 0..30 {
            assert_eq!(c.membres[k][0], seul.membres[k][0]);
        }
        assert!(conseillers_initiaux(g, ids, 0).unwrap().membres.is_empty());
    }

    #[test]
    fn lois() {
        let t = LoiMarginale {
            id: "x".into(),
            unite: Unite::SansDimension,
            distribution: Distribution::Triangulaire,
            basse: 0.0,
            centrale: 0.2,
            haute: 0.5,
        };
        assert!((t.quantile(0.4).unwrap() - 0.2).abs() < 1e-15);
        assert_eq!(t.theta(-40.0).unwrap().brute(), 0.0);
        let n = LoiMarginale {
            distribution: Distribution::NormaleTronquee,
            ..t
        };
        assert_eq!(n.quantile(0.5).unwrap_err().code(), "DONNEES_INVALIDES");
    }
}
