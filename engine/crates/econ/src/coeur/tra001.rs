//! TRA-001 : taux de cotisations employeurs par tranche de salaire, coût du travail et terme `c^TRA` de la cible
//! d'emploi de MAC-001.
//!
//! Les barèmes `τ^brut(r)`, `a(r)` et `c(r)` sont ceux de FIS-006 : leur code porte `#[mecanisme("FIS-006")]` et ne
//! fusionne que si FIS-006 est `validee` (ADR 0003-A8). **FIS-006 n'est pas `validee`** : aucun barème n'est codé
//! dans le moteur. Les formules de TRA-001 prennent les barèmes par le trait [`BaremesEmployeur`] ; sans barème
//! (`None`), TRA-001 n'est **pas branché** : `τ_{k,m} = τ^pub_{t0}` pour toutes les tranches, `τ^emp = τ^cot =
//! τ^pub_{t0}`, `CICE_t = 0` et `c^TRA ≡ 0` (MAC-001, « Ce qui attend »). Les tests exercent les formules avec un
//! barème de fixture.

use f27_core::ErreurMoteur;
use f27_core::math::{exp, ln};
use f27_core::somme::somme_ordonnee;
use f27_macros::mecanisme;

use super::donnees::{DonneesMacro, Tranche};
use super::parametres::ParametresCoeur;
use crate::parametres::TableParametres;

/// Taux d'une tranche pour une législation mensuelle : `(τ^brut, a, c)` en part du salaire brut.
pub trait BaremesEmployeur {
    /// `a(r)` et `c(r)` en `r_k` ; les indicatrices des marches sont moyennées sur `[borne_basse, borne_haute]`
    /// (évaluées en `r_k` pour la tranche ouverte), TRA-001, section 2.
    fn taux(&self, legislation: &TableParametres, tranche: &Tranche) -> Result<[f64; 3], ErreurMoteur>;
}

/// Moyenne d'une indicatrice `𝟙[r ≤ σ]` sur la tranche sous une densité uniforme (TRA-001, section 2, réserve
/// T3) ; évaluée en `r_k` pour la tranche ouverte. Même formule à la hausse et à la baisse.
#[mecanisme("TRA-001")]
pub fn indicatrice_moyenne(seuil: f64, tranche: &Tranche) -> f64 {
    match tranche.borne_haute {
        Some(h) if h > tranche.borne_basse => {
            ((seuil - tranche.borne_basse) / (h - tranche.borne_basse)).clamp(0.0, 1.0)
        }
        _ => {
            if tranche.r <= seuil {
                1.0
            } else {
                0.0
            }
        }
    }
}

/// Taux employeurs du trimestre (TRA-001, section 2).
#[derive(Clone, Debug, PartialEq)]
pub struct TauxEmployeur {
    /// `ℓ_{k,t}`.
    pub ell: Vec<f64>,
    /// `τ^emp_t` : coût du travail (allègements et crédit déduits).
    pub tau_emp: f64,
    /// `τ^cot_t` : cotisations dues (crédit non déduit).
    pub tau_cot: f64,
    /// `⅓ Σ_m c_m(r_k)` par tranche (coût du crédit sur les salaires).
    pub credit_moyen: Vec<f64>,
}

/// `τ_{k,m} = τ^brut_m(r_k) − a_m(r_k) − c_m(r_k) + δ^cal`, `ℓ_{k,t}`, `τ^emp_t`, `τ^cot_t` (TRA-001, section 2).
/// Une législation identique sur plusieurs mois n'est évaluée qu'une fois.
#[mecanisme("TRA-001")]
pub fn taux_employeur(
    d: &DonneesMacro,
    legislations: [&TableParametres; 3],
    baremes: Option<&dyn BaremesEmployeur>,
) -> Result<TauxEmployeur, ErreurMoteur> {
    let k = d.tranches.len();
    let Some(b) = baremes else {
        // TRA-001 non branché (FIS-006 non validée).
        let tau = d.calage.taux_employeur_publie.valeur();
        return Ok(TauxEmployeur {
            ell: vec![ln(1.0 + tau); k],
            tau_emp: tau,
            tau_cot: tau,
            credit_moyen: vec![0.0; k],
        });
    };
    let delta = d.calage.delta_cal;
    // Évaluation par législation distincte.
    let mut distinctes: Vec<(usize, Vec<[f64; 3]>)> = Vec::with_capacity(3);
    let mut par_mois = [0usize; 3];
    for (m, l) in legislations.iter().enumerate() {
        match distinctes.iter().position(|(j, _)| legislations[*j] == *l) {
            Some(i) => par_mois[m] = i,
            None => {
                let taux = d
                    .tranches
                    .iter()
                    .map(|tr| b.taux(l, tr))
                    .collect::<Result<Vec<_>, _>>()?;
                distinctes.push((m, taux));
                par_mois[m] = distinctes.len() - 1;
            }
        }
    }
    let taux = |m: usize, j: usize| distinctes[par_mois[m]].1[j];
    let ell: Vec<f64> = (0..k)
        .map(|j| {
            somme_ordonnee((0..3).map(|m| {
                let [brut, a, c] = taux(m, j);
                ln(1.0 + brut - a - c + delta)
            })) / 3.0
        })
        .collect();
    let tau_emp = somme_ordonnee(d.tranches.iter().zip(&ell).map(|(tr, l)| tr.m * exp(*l))) - 1.0;
    let tau_cot = somme_ordonnee((0..3).map(|m| {
        somme_ordonnee(d.tranches.iter().enumerate().map(|(j, tr)| {
            let [brut, a, _] = taux(m, j);
            tr.m * (brut - a)
        }))
    })) / 3.0
        + delta;
    let credit_moyen = (0..k)
        .map(|j| somme_ordonnee((0..3).map(|m| taux(m, j)[2])) / 3.0)
        .collect();
    Ok(TauxEmployeur {
        ell,
        tau_emp,
        tau_cot,
        credit_moyen,
    })
}

/// `CICE_t = ⅓ Σ_m Σ_k W_t (r_k / r̄) N^m_t n_k c_m(r_k)` (TRA-001, section 2), calculé avec les flux.
#[mecanisme("TRA-001")]
pub fn credit_salaires(d: &DonneesMacro, salaire: f64, emploi_marchand: f64, credit_moyen: &[f64]) -> f64 {
    somme_ordonnee(
        d.tranches
            .iter()
            .zip(credit_moyen)
            .map(|(tr, c)| salaire * (tr.r / d.r_moyen) * emploi_marchand * tr.n * c),
    )
}

/// `ε_k` : interpolation linéaire entre `ε_bas` (jusqu'à `ρ_bas`) et `ε_haut` (au-delà de `ρ_haut`).
#[mecanisme("TRA-001")]
pub fn elasticite_tranche(p: &ParametresCoeur, r: f64) -> f64 {
    let s = ((r - p.rho_bas) / (p.rho_haut - p.rho_bas)).clamp(0.0, 1.0);
    p.eps_bas + (p.eps_haut - p.eps_bas) * s
}

/// `c^TRA_t = −Σ_k n_k ε_k z_{k,t}`, avec
/// `z_{k,t} = [ln W_{t−1} − ln P^ht_{t−1} − ln A_t] − [ln W_{t0−1} − ln P^ht_{t0−1} − ln A_{t0}] + ℓ_{k,t} − ℓ_{k,t0}`
/// (TRA-001, section 3). `0` si TRA-001 n'est pas branché.
#[mecanisme("TRA-001")]
pub fn terme_cout_travail(
    d: &DonneesMacro,
    p: &ParametresCoeur,
    branche: bool,
    ell: &[f64],
    crochet: f64,
    crochet_reference: f64,
) -> f64 {
    if !branche {
        return 0.0;
    }
    -somme_ordonnee(d.tranches.iter().enumerate().map(|(j, tr)| {
        let z = crochet - crochet_reference + ell[j] - d.ell_depart[j];
        tr.n * elasticite_tranche(p, tr.r) * z
    }))
}
