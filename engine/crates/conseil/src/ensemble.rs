//! Ensemble des conseillers (ADR 0003-A4a, point 6) : lois marginales du registre, tirage des membres par
//! hypercube latin dans la loi latente `N(μ, Σ)`. Structure seulement : la fiche JEU-001 (brouillon) fixera
//! les valeurs ; ce module ne lit jamais le monde caché ni le flux `monde`. Ses tirages passent par la clé
//! dérivée des conseillers (A4b, point 8), jamais par la graine de la partie.

use f27_core::algebre::{cholesky, identite, produit_triangle_vecteur};
use f27_core::flux::ENSEMBLE;
use f27_core::lois::{
    quantile_triangulaire, quantile_uniforme, repartition_triangulaire, repartition_uniforme,
};
use f27_core::math::{phi, phi_inv};
use f27_core::numerique::ESSAIS_MAX_CONTRAINTES;
use f27_core::unites::Ratio;
use f27_core::{Cle, CleConseillers, ErreurMoteur, tirage_conseillers};
use f27_econ::contraintes::{Contrainte, tirer_sous_contraintes_plafond};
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

    /// `F(x)`, fonction de répartition de la même loi (A6, point 1 : repli sur les centrales).
    pub fn repartition(&self, x: f64) -> Result<f64, ErreurMoteur> {
        match self.distribution {
            Distribution::Triangulaire => {
                Ok(repartition_triangulaire(x, self.basse, self.centrale, self.haute))
            }
            Distribution::Uniforme => Ok(repartition_uniforme(x, self.basse, self.haute)),
            Distribution::Fixe => Ok(if x < self.centrale { 0.0 } else { 1.0 }),
            Distribution::NormaleTronquee => self.quantile(0.5).map(|_| 0.5),
        }
    }

    /// `z` de la centrale, `Φ⁻¹(F(centrale))`, ramené dans `[2⁻⁵³, 1 − 2⁻⁵³]` (règle fixe, A6, point 1).
    pub fn z_centrale(&self) -> Result<f64, ErreurMoteur> {
        let u = self.repartition(self.centrale)?;
        phi_inv(u.clamp(f64::EPSILON / 2.0, SOUS_UN))
    }
}

/// Vrai si `θ` (dans l'ordre de `ids`) respecte les contraintes de la loi jointe.
pub fn respecte_theta(ids: &[String], theta: &[f64], loi: &LoiJointe) -> bool {
    f27_econ::contraintes::respecte(ids, theta, &loi.contraintes)
}

/// `θ` (nombres bruts) d'un vecteur latent `z`, dans l'ordre de `lois`.
pub fn thetas(lois: &[LoiMarginale], z: &[f64]) -> Result<Vec<f64>, ErreurMoteur> {
    lois.iter().zip(z).map(|(l, &x)| l.quantile(phi(x))).collect()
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

/// Loi a priori des membres : lois marginales du paquet et contraintes de tirage (A6, point 1), dans l'ordre
/// des identifiants de `P`. Données publiques, copiées dans `contexte_prevision`.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct LoiJointe {
    pub lois: Vec<LoiMarginale>,
    pub contraintes: Vec<Contrainte>,
}

/// Tire les `M` membres `z_m = μ + L_Σ n_m` (A4a, point 6), sans Iman-Conover, sous les contraintes de tirage
/// (A6, point 1) : essai 0 = l'hypercube latin (`Membres{r, id}`) ; essais 1 à 63 = `N(MembreEssai{r, m, k,
/// id})` pour tous les paramètres ; repli sur les centrales (`z_j = Φ⁻¹(F_j(centrale_j))`). Les membres sont
/// numérotés de 1 à `M` dans les clés.
pub fn tirer_membres(
    cle: &CleConseillers,
    ids: &[String],
    mu: &[Ratio],
    sigma: &[Ratio],
    revision: u32,
    m: usize,
    loi: &LoiJointe,
) -> Result<Vec<Vec<Ratio>>, ErreurMoteur> {
    tirer_membres_plafond(cle, ids, mu, sigma, revision, m, loi, ESSAIS_MAX_CONTRAINTES)
}

/// [`tirer_membres`] avec un plafond d'essais donné (tests du repli).
#[allow(clippy::too_many_arguments)]
pub fn tirer_membres_plafond(
    cle: &CleConseillers,
    ids: &[String],
    mu: &[Ratio],
    sigma: &[Ratio],
    revision: u32,
    m: usize,
    loi: &LoiJointe,
    plafond: u8,
) -> Result<Vec<Vec<Ratio>>, ErreurMoteur> {
    let p = ids.len();
    let sigma_f: Vec<f64> = sigma.iter().map(|x| x.valeur()).collect();
    let l = cholesky(&sigma_f, p)?;
    let normales: Vec<Vec<f64>> = ids
        .iter()
        .map(|id| normales_hypercube(cle, revision, id, m))
        .collect::<Result<_, _>>()?;
    let contraint = !loi.contraintes.is_empty();
    if contraint && loi.lois.len() != p {
        return Err(ErreurMoteur::calcul(
            "tirer_membres : lois marginales et identifiants de longueurs différentes",
        ));
    }
    let latent = |n: &[f64]| -> Vec<f64> {
        let ln = produit_triangle_vecteur(&l, n);
        mu.iter().zip(ln).map(|(a, b)| a.valeur() + b).collect()
    };
    (0..m)
        .map(|k| {
            let z = if contraint {
                let numero = u16::try_from(k + 1)
                    .map_err(|_| ErreurMoteur::calcul("tirer_membres : plus de 65535 membres"))?;
                let essai = |e: u8| -> Result<(Vec<f64>, Vec<f64>), ErreurMoteur> {
                    let n: Vec<f64> = if e == 0 {
                        (0..p).map(|j| normales[j][k]).collect()
                    } else {
                        ids.iter()
                            .map(|id| {
                                tirage_conseillers(
                                    cle,
                                    ENSEMBLE,
                                    &Cle::MembreEssai {
                                        revision,
                                        m: numero,
                                        essai: e,
                                        parametre: id.clone(),
                                    },
                                )
                                .normale()
                            })
                            .collect()
                    };
                    let z = latent(&n);
                    let theta = thetas(&loi.lois, &z)?;
                    Ok((z, theta))
                };
                match tirer_sous_contraintes_plafond(plafond, ids, &loi.contraintes, essai)? {
                    Some(z) => z,
                    None => loi
                        .lois
                        .iter()
                        .map(LoiMarginale::z_centrale)
                        .collect::<Result<_, _>>()?,
                }
            } else {
                let n: Vec<f64> = (0..p).map(|j| normales[j][k]).collect();
                latent(&n)
            };
            z.into_iter().map(Ratio::depuis_reel).collect()
        })
        .collect()
}

/// Conseillers au lancement : `μ = 0`, `Σ = C` (`C = I` tant qu'A4b n'a pas fixé les corrélations par école),
/// membres tirés à la révision 0.
pub fn conseillers_initiaux(
    cle: &CleConseillers,
    ids: Vec<String>,
    m: usize,
    loi: &LoiJointe,
) -> Result<Conseillers, ErreurMoteur> {
    let p = ids.len();
    let mu = vec![Ratio::ZERO; p];
    let sigma: Vec<Ratio> = identite(p)
        .into_iter()
        .map(Ratio::depuis_reel)
        .collect::<Result<_, _>>()?;
    let membres = tirer_membres(cle, &ids, &mu, &sigma, 0, m, loi)?;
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
        let c = conseillers_initiaux(g, ids.clone(), 30, &LoiJointe::default()).unwrap();
        assert_eq!(c.nb_membres(), 30);
        assert_eq!(c.sigma.len(), 3);
        // Σ = I : z_m = n_m, et le premier paramètre ne dépend pas de la présence du second.
        let seul = conseillers_initiaux(g, vec!["a.x".to_owned()], 30, &LoiJointe::default()).unwrap();
        for k in 0..30 {
            assert_eq!(c.membres[k][0], seul.membres[k][0]);
        }
        assert!(
            conseillers_initiaux(g, ids, 0, &LoiJointe::default())
                .unwrap()
                .membres
                .is_empty()
        );
    }

    fn loi_r1() -> LoiJointe {
        use f27_econ::contraintes::Relation;
        let loi = |id: &str, a: f64, c: f64, b: f64| LoiMarginale {
            id: id.to_owned(),
            unite: Unite::SansDimension,
            distribution: Distribution::Triangulaire,
            basse: a,
            centrale: c,
            haute: b,
        };
        LoiJointe {
            lois: vec![
                loi("a.libre", 0.0, 0.5, 1.0),
                loi("travail.cout.elasticite_emploi_bas_salaires", 0.3, 0.68, 1.0),
                loi("travail.cout.elasticite_emploi_hauts_salaires", 0.15, 0.33, 0.5),
            ],
            contraintes: vec![Contrainte {
                id: "tra001.r1.ordre_elasticites_emploi".to_owned(),
                a: "travail.cout.elasticite_emploi_bas_salaires".to_owned(),
                relation: Relation::SuperieurOuEgal,
                b: "travail.cout.elasticite_emploi_hauts_salaires".to_owned(),
            }],
        }
    }

    fn theta_brut(loi: &LoiJointe, z: &[Ratio]) -> Vec<f64> {
        let z: Vec<f64> = z.iter().map(|x| x.valeur()).collect();
        thetas(&loi.lois, &z).unwrap()
    }

    /// A6, point 6 : contraintes tenues sur 1 000 clés × 30 membres × 3 révisions ; essai 0 neutre (membre
    /// identique au bit près au tirage sans contrainte quand il la respecte) ; aucun autre membre déplacé.
    #[test]
    fn membres_sous_contraintes() {
        let loi = loi_r1();
        let libre = LoiJointe {
            lois: loi.lois.clone(),
            contraintes: Vec::new(),
        };
        let ids: Vec<String> = loi.lois.iter().map(|l| l.id.clone()).collect();
        let mu = vec![Ratio::ZERO; 3];
        let sigma: Vec<Ratio> = identite(3)
            .into_iter()
            .map(|x| Ratio::depuis_reel(x).unwrap())
            .collect();
        let mut rejets = 0;
        for n in 0..1_000u32 {
            let mut octets = [0u8; 32];
            octets[..4].copy_from_slice(&n.to_le_bytes());
            let g = CleConseillers::depuis_octets(octets);
            for r in 0..3 {
                let a = tirer_membres(&g, &ids, &mu, &sigma, r, 30, &libre).unwrap();
                let b = tirer_membres(&g, &ids, &mu, &sigma, r, 30, &loi).unwrap();
                for (za, zb) in a.iter().zip(&b) {
                    assert!(crate::ensemble::respecte_theta(&ids, &theta_brut(&loi, zb), &loi));
                    if crate::ensemble::respecte_theta(&ids, &theta_brut(&loi, za), &loi) {
                        assert_eq!(za, zb);
                    } else {
                        rejets += 1;
                        assert_ne!(za, zb);
                    }
                }
            }
        }
        // 90 000 membres, 1,7 % attendus.
        let taux = f64::from(rejets) / 90_000.0;
        assert!((0.015..=0.019).contains(&taux), "taux de rejet {taux}");
    }

    #[test]
    fn repli_des_membres_sur_les_centrales() {
        let loi = loi_r1();
        let ids: Vec<String> = loi.lois.iter().map(|l| l.id.clone()).collect();
        let mu = vec![Ratio::ZERO; 3];
        let sigma: Vec<Ratio> = identite(3)
            .into_iter()
            .map(|x| Ratio::depuis_reel(x).unwrap())
            .collect();
        let b = tirer_membres_plafond(&cle(3), &ids, &mu, &sigma, 0, 5, &loi, 0).unwrap();
        for z in &b {
            for (t, l) in theta_brut(&loi, z).iter().zip(&loi.lois) {
                assert!((t - l.centrale).abs() < 1e-12, "{} : {t}", l.id);
            }
        }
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
