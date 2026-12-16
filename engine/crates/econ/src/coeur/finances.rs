//! Interface du cœur avec FIN-001 (MAC-001, section « Interface avec FIN-001 ») et avec l'impôt direct par segment
//! (FIS-001 par l'indice de revenu nominal, A4b, point 18).
//!
//! **FIN-001 n'est pas `validee`** (statut `brouillon`) : C1-4 livre l'interface typée et un fournisseur « FIN-001
//! non branché » (décision du manager, J1-C1-4) :
//! - taux apparents (cotisations salariales et CSG, TVA, accises) fixés à leur valeur de départ (`macro.json`) ;
//! - dépenses sur le sentier de référence : achats et investissement publics en volume au rythme `g*` du monde,
//!   valorisés à `P^ht` ; emploi public au rythme de la population active, rémunéré à `P^ht · w^pub_0` ;
//!   pensions et transferts indexés sur `P^c` (et sur les effectifs de retraités ou la population active) ;
//! - impôts sur la production, subventions et résidu des administrations en part fixe du PIB en valeur du départ ;
//! - intérêts au taux apparent de départ ; prime de risque constante ; **IS non calculé**.
//!
//! Conséquences, écrites aussi dans `DATA_CONTRACTS.md` et le rapport : les invariants I5 et I6 ne sont pas
//! testés, l'IS n'est pas calculé, et les leviers fiscaux n'ont pas d'effet macro tant que FIN-001 n'est pas
//! `validee`. Le fournisseur réel se branchera par le trait [`FinancesPubliques`], sans changer l'interface.

use crate::parametres::TableParametres;
use f27_core::ErreurMoteur;
use f27_core::math::{exp, ln};
use f27_core::somme::somme_ordonnee;

use super::donnees::DonneesMacro;
use super::etat::EtatMacro;

/// Taux apparents du trimestre lus par MAC-001 (moyenne des trois législations mensuelles).
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct TauxFinances {
    pub salarie_marchand: f64,
    pub salarie_public: f64,
    pub tva: f64,
    pub accises: f64,
}

/// Contexte des dépenses : grandeurs déjà calculées dans le trimestre.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct ContexteDepenses {
    /// Trimestres écoulés depuis `t0` (≥ 1).
    pub k: i64,
    /// Croissance annuelle de la productivité tendancielle du monde.
    pub g_a: f64,
    /// `ln PA_t − ln PA_{t0}`.
    pub ln_pa_relatif: f64,
    pub prix_hors_taxes: f64,
    pub prix_consommation: f64,
    pub indice_retraites: f64,
}

/// Dépenses typées du trimestre (euros courants, volumes en euros de base).
#[derive(Clone, Debug, PartialEq)]
pub struct DepensesFinances {
    pub emploi_public: f64,
    /// `G_rem,t` : rémunérations publiques (salaires bruts et cotisations des employeurs publics).
    pub remunerations: f64,
    /// `G^ach_t`, `G^inv_t` en volume.
    pub achats_volume: f64,
    pub investissement_volume: f64,
    pub pensions: f64,
    /// Transferts aux actifs, par segment.
    pub transferts: Vec<f64>,
}

/// Prélèvements et dépenses calculés après le PIB (section 9).
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct ApresPib {
    /// `T^D2_t` : impôts sur la production et les importations.
    pub impots_production: f64,
    /// `S^D3_t` : subventions, hors crédit sur les salaires.
    pub subventions: f64,
    /// Résidu des administrations (écart de définition du départ, versé aux ménages ; signé).
    pub residu: f64,
    /// Intérêts de la dette publique, payés aux ménages, aux entreprises et au reste du monde.
    pub interets: [f64; 3],
    pub prime_de_risque: f64,
}

/// Fournisseur des finances publiques (FIN-001). Une seule interface pour le réel et pour chaque membre.
pub trait FinancesPubliques {
    /// Taux apparents du trimestre (législations des trois mois).
    fn taux(&self, legislations: [&TableParametres; 3]) -> Result<TauxFinances, ErreurMoteur>;
    /// Dépenses typées du trimestre.
    fn depenses(
        &self,
        legislations: [&TableParametres; 3],
        c: &ContexteDepenses,
    ) -> Result<DepensesFinances, ErreurMoteur>;
    /// Montants calculés sur le PIB en valeur du trimestre et l'état précédent.
    fn apres_pib(&self, pib_valeur: f64, precedent: &EtatMacro) -> Result<ApresPib, ErreurMoteur>;
    /// Impôt sur les sociétés sur l'EBE avant IS du trimestre (0 tant que FIN-001 n'est pas branché).
    fn impot_societes(&self, _ebe: f64) -> Result<f64, ErreurMoteur> {
        Ok(0.0)
    }
}

/// Fournisseur « FIN-001 non branché » (voir l'en-tête du module).
pub struct FinancesNonBranchees<'a> {
    pub donnees: &'a DonneesMacro,
}

impl FinancesPubliques for FinancesNonBranchees<'_> {
    fn taux(&self, _legislations: [&TableParametres; 3]) -> Result<TauxFinances, ErreurMoteur> {
        let f = &self.donnees.finances;
        Ok(TauxFinances {
            salarie_marchand: f.taux_salarie_marchand.valeur(),
            salarie_public: f.taux_salarie_public.valeur(),
            tva: f.taux_tva.valeur(),
            accises: f.taux_accises.valeur(),
        })
    }

    fn depenses(
        &self,
        _legislations: [&TableParametres; 3],
        c: &ContexteDepenses,
    ) -> Result<DepensesFinances, ErreurMoteur> {
        let d = self.donnees;
        let e = &d.etat_depart;
        let pa = exp(c.ln_pa_relatif);
        // Volume au rythme g* du monde : exp(k g_A/4 + ln PA_t − ln PA_t0).
        let croissance = exp(c.k as f64 * c.g_a / 4.0 + c.ln_pa_relatif);
        let emploi_public = EtatMacro::dernier(&e.emploi_public).valeur() * pa;
        let w_pub0 = d.calage.remuneration_publique_par_tete.valeur();
        let transferts_total = d.finances.transferts.valeur() * c.prix_consommation * pa;
        Ok(DepensesFinances {
            emploi_public,
            remunerations: c.prix_hors_taxes * w_pub0 * emploi_public,
            achats_volume: e.achats_publics_volume.valeur() * croissance,
            investissement_volume: e.investissement_public_volume.valeur() * croissance,
            pensions: d.finances.pensions.valeur() * c.prix_consommation * c.indice_retraites,
            transferts: d
                .segments
                .iter()
                .map(|s| s.part_transferts * transferts_total)
                .collect(),
        })
    }

    fn apres_pib(&self, pib_valeur: f64, precedent: &EtatMacro) -> Result<ApresPib, ErreurMoteur> {
        let d = self.donnees;
        let f = &d.finances;
        let interets_total = f.taux_apparent.valeur() / 4.0 * precedent.dette_apu.valeur();
        Ok(ApresPib {
            impots_production: d.part_impots_production * pib_valeur,
            subventions: d.part_subventions * pib_valeur,
            residu: d.part_residu_apu * pib_valeur,
            interets: [
                f.parts_detention[0] * interets_total,
                f.parts_detention[1] * interets_total,
                f.parts_detention[2] * interets_total,
            ],
            prime_de_risque: precedent.prime_de_risque.valeur(),
        })
    }
}

/// Indices de revenu nominal depuis le départ (A4b, point 18).
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct IndicesRevenu {
    /// Salaires : `W_t / W_{t0}`.
    pub salaires: f64,
    /// Pensions et autres revenus : `P^c_t / P^c_{t0}`.
    pub autres: f64,
}

/// Impôts directs des ménages par segment (FIS-001 sur la population dont les revenus sont multipliés par les
/// indices, A4b, point 18), en euros **du trimestre**, dans l'ordre des segments.
pub trait ImpotsDirects {
    fn par_segment(
        &self,
        legislation: &TableParametres,
        indices: IndicesRevenu,
    ) -> Result<Vec<f64>, ErreurMoteur>;
}

/// Moyenne des impôts par segment sur les trois législations mensuelles (effet non linéaire : moyenne des trois
/// évaluations ; une législation identique n'est évaluée qu'une fois, A4b, point 11).
pub fn impots_du_trimestre(
    impots: &dyn ImpotsDirects,
    legislations: [&TableParametres; 3],
    indices: IndicesRevenu,
) -> Result<Vec<f64>, ErreurMoteur> {
    let mut evaluees: Vec<(usize, Vec<f64>)> = Vec::with_capacity(3);
    let mut par_mois: Vec<usize> = Vec::with_capacity(3);
    for (m, l) in legislations.iter().enumerate() {
        match evaluees.iter().position(|(j, _)| legislations[*j] == *l) {
            Some(i) => par_mois.push(i),
            None => {
                evaluees.push((m, impots.par_segment(l, indices)?));
                par_mois.push(evaluees.len() - 1);
            }
        }
    }
    let n = evaluees[0].1.len();
    Ok((0..n)
        .map(|s| somme_ordonnee(par_mois.iter().map(|&i| evaluees[i].1[s])) / 3.0)
        .collect())
}

/// `ln` d'un nombre strictement positif, sinon erreur de calcul (garde des logarithmes du cœur).
pub fn ln_positif(x: f64, quoi: &str) -> Result<f64, ErreurMoteur> {
    if x > 0.0 && x.is_finite() {
        Ok(ln(x))
    } else {
        Err(ErreurMoteur::calcul(format!(
            "cœur macro : {quoi} = {x}, logarithme impossible"
        )))
    }
}
