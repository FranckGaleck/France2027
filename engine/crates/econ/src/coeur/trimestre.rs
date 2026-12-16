//! `trimestre(…)` (MAC-001, sections 0 à 9 ; TRA-001 ; ADR 0003-A4b, point 11) : une fonction pure, la même pour
//! l'économie réelle et pour chaque membre. Résolution **explicite** : chaque variable ne dépend que de variables
//! déjà calculées dans le trimestre ou de retards ; aucune boucle d'itération, aucune branche selon le signe
//! d'une variation.
//!
//! Ordre de calcul (ADR 0003-A8, point 4) : législation et TRA-001 ; `ln A`, `P^w`, écarts de production ; prix,
//! salaire, emploi et chômage ; revenus et consommation, `I^h` ; investissement des entreprises ; demande publique
//! (section 7) **avant** le commerce extérieur (section 6) ; PIB ; flux, EBE, capacités de financement,
//! patrimoines et invariants ; grandeurs rangées pour `t + 1`.
//!
//! Convention : toutes les croissances qui entrent dans un écart de `Δ ln` sont des croissances logarithmiques
//! (`π^e` y vaut `ln(1 + π^e)`, `g_PA,t = ln PA_t − ln PA_{t−1}`), si bien que le sentier de référence est une
//! solution exacte (propriété « Sentier exact »).

use f27_core::ErreurMoteur;
use f27_core::calendrier::TrimestreCivil;
use f27_core::math::{exp, ln};
use f27_core::numerique::TOLERANCE_INVARIANTS;
use f27_core::somme::somme_ordonnee;
use f27_core::unites::{Euros, EurosParTete, EurosVolume, IndicePrix, Personnes, Ratio, Taux};
use f27_macros::mecanisme;
use serde::{Deserialize, Serialize};

use super::donnees::{
    DonneesMacro, DonneesMacroBrutes, Kappas, demande_importee, ecart_trimestres, propension,
    resoudre_exogenes, revenu_pondere, verifier,
};
use super::etat::{EtatMacro, Secteur};
use super::finances::{
    ContexteDepenses, FinancesPubliques, ImpotsDirects, IndicesRevenu, impots_du_trimestre, ln_positif,
};
use super::parametres::{ChocsTrimestre, ParametresCoeur};
use super::tra001::{BaremesEmployeur, credit_salaires, taux_employeur, terme_cout_travail};
use crate::parametres::TableParametres;

/// Opérations de la matrice des flux (MAC-001, section 9). Ordre gelé, ajouts en fin.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub enum Operation {
    Consommation,
    InvestissementLogement,
    AchatsPublics,
    InvestissementPublic,
    Exportations,
    Importations,
    SalairesNetsMarchands,
    CotisationsSalariales,
    CotisationsEmployeurs,
    RevenusDistribues,
    SalairesNetsPublics,
    Pensions,
    Transferts,
    ImpotsDirects,
    ImpotsProduction,
    Subventions,
    CreditSalaires,
    Interets,
    ResiduAdministrations,
    ImpotSocietes,
}

/// Flux entre deux secteurs (invariant I1 : seul chemin qui écrit un flux).
#[derive(Clone, Copy, Debug, PartialEq, Serialize, Deserialize)]
pub struct Flux {
    pub de: Secteur,
    pub vers: Secteur,
    pub operation: Operation,
    pub montant: Euros,
}

/// Entrées législatives et politiques du trimestre (A4b, point 11).
pub struct EntreesTrimestre<'a> {
    pub t: TrimestreCivil,
    /// Législations des mois 1, 2 et 3 de `t`, poids 1/3 chacune.
    pub legislations: [&'a TableParametres; 3],
    /// Indice d'instabilité (POL-, point 21) au début de chaque mois ; 0 tant que POL- n'est pas implémentée.
    pub instabilite: [Ratio; 3],
}

/// Données et fournisseurs partagés par le réel et les membres.
pub struct Cadre<'a> {
    pub donnees: &'a DonneesMacro,
    pub finances: &'a dyn FinancesPubliques,
    pub impots: &'a dyn ImpotsDirects,
    /// Barèmes de FIS-006 ; `None` : TRA-001 non branché.
    pub baremes: Option<&'a dyn BaremesEmployeur>,
}

/// Comptes d'un trimestre : flux, capacités, variables publiées et grandeurs lues par FIN-001, POL- et
/// l'affichage.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct ComptesTrimestre {
    pub t: TrimestreCivil,
    pub flux: Vec<Flux>,
    /// Capacités de financement, dans l'ordre de [`Secteur::TOUS`].
    pub capacites: [Euros; 4],
    /// Les six variables de `V_C2` (A4b, point 13), dans l'ordre de `VARIABLES_C2`.
    pub variables: [Ratio; 6],
    pub excedent_brut_exploitation: Euros,
    pub credit_salaires: Euros,
    pub taux_employeur: Taux,
    pub taux_cotisations: Taux,
    /// `c^TRA_t`.
    pub cout_travail: Ratio,
    /// Consommation par segment, en volume (lecture seule, pour POL-).
    pub consommation_segments: Vec<EurosVolume>,
    /// Revenu disponible par segment, en euros du trimestre (POL-).
    pub revenu_disponible_segments: Vec<Euros>,
    /// Production non marchande `Y^nm` en volume.
    pub production_non_marchande: EurosVolume,
}

fn verifier_invariant(
    invariant: &str,
    t: TrimestreCivil,
    ecart: f64,
    echelle: f64,
) -> Result<(), ErreurMoteur> {
    if ecart.is_nan() || ecart.abs() > TOLERANCE_INVARIANTS * echelle.abs() {
        return Err(ErreurMoteur::InvariantComptable {
            invariant: invariant.to_owned(),
            trimestre: format!("{}T{}", t.annee, t.trimestre),
            ecart,
        });
    }
    Ok(())
}

/// Montants d'un trimestre qui font les flux (section 9).
struct Montants {
    consommation: f64,
    investissement_logement: f64,
    achats: f64,
    investissement_public: f64,
    exportations: f64,
    importations: f64,
    masse_marchande: f64,
    taux_salarie: f64,
    taux_cotisations: f64,
    revenus_distribues: f64,
    salaires_publics_nets: f64,
    pensions: f64,
    transferts: f64,
    impots_directs: f64,
    impots_production: f64,
    subventions: f64,
    credit_salaires: f64,
    interets: [f64; 3],
    residu: f64,
    impot_societes: f64,
}

fn euros(x: f64) -> Result<Euros, ErreurMoteur> {
    Euros::nouveau(x)
}

/// Matrice des flux, dans l'ordre fixe de la table de la section 9.
fn matrice(m: &Montants) -> Result<Vec<Flux>, ErreurMoteur> {
    use Operation::*;
    use Secteur::*;
    let f = |de, vers, operation, montant: f64| -> Result<Flux, ErreurMoteur> {
        Ok(Flux {
            de,
            vers,
            operation,
            montant: euros(montant)?,
        })
    };
    Ok(vec![
        f(Menages, Entreprises, Consommation, m.consommation)?,
        f(
            Menages,
            Entreprises,
            InvestissementLogement,
            m.investissement_logement,
        )?,
        f(Administrations, Entreprises, AchatsPublics, m.achats)?,
        f(
            Administrations,
            Entreprises,
            InvestissementPublic,
            m.investissement_public,
        )?,
        f(ResteDuMonde, Entreprises, Exportations, m.exportations)?,
        f(Entreprises, ResteDuMonde, Importations, m.importations)?,
        f(
            Entreprises,
            Menages,
            SalairesNetsMarchands,
            m.masse_marchande * (1.0 - m.taux_salarie),
        )?,
        f(
            Entreprises,
            Administrations,
            CotisationsSalariales,
            m.masse_marchande * m.taux_salarie,
        )?,
        f(
            Entreprises,
            Administrations,
            CotisationsEmployeurs,
            m.masse_marchande * m.taux_cotisations,
        )?,
        f(Entreprises, Menages, RevenusDistribues, m.revenus_distribues)?,
        f(
            Administrations,
            Menages,
            SalairesNetsPublics,
            m.salaires_publics_nets,
        )?,
        f(Administrations, Menages, Pensions, m.pensions)?,
        f(Administrations, Menages, Transferts, m.transferts)?,
        f(Menages, Administrations, ImpotsDirects, m.impots_directs)?,
        f(
            Entreprises,
            Administrations,
            ImpotsProduction,
            m.impots_production,
        )?,
        f(Administrations, Entreprises, Subventions, m.subventions)?,
        f(Administrations, Entreprises, CreditSalaires, m.credit_salaires)?,
        f(Administrations, Menages, Interets, m.interets[0])?,
        f(Administrations, Entreprises, Interets, m.interets[1])?,
        f(Administrations, ResteDuMonde, Interets, m.interets[2])?,
        f(Administrations, Menages, ResiduAdministrations, m.residu)?,
        f(Entreprises, Administrations, ImpotSocietes, m.impot_societes)?,
    ])
}

/// Capacités de financement `CF_k = Σ reçus − Σ versés`, sommées dans l'ordre des flux (reçus, puis versés).
fn capacites(flux: &[Flux]) -> [f64; 4] {
    let mut cf = [0.0; 4];
    for s in Secteur::TOUS {
        let recus = somme_ordonnee(flux.iter().filter(|f| f.vers == s).map(|f| f.montant.valeur()));
        let verses = somme_ordonnee(flux.iter().filter(|f| f.de == s).map(|f| f.montant.valeur()));
        cf[s.rang()] = recus - verses;
    }
    cf
}

/// Revenus disponibles par segment `YD_s` (section 4).
fn revenus_disponibles(
    d: &DonneesMacro,
    salaires_nets: f64,
    pensions: f64,
    autres: f64,
    transferts: &[f64],
    impots: &[f64],
) -> Vec<f64> {
    d.segments
        .iter()
        .enumerate()
        .map(|(s, seg)| {
            somme_ordonnee([
                seg.omega[0] * salaires_nets,
                seg.omega[1] * pensions,
                seg.omega[2] * autres,
                transferts[s],
                -impots[s],
            ])
        })
        .collect()
}

/// Productivité tendancielle du monde : `ln A_t = ln A_{t−1} + g_A/4 + ε^prod_t`, `ln A_{t0} = 0` (section 0).
/// Trajectoire propre au monde, hors d'`EtatMacro` (ADR 0003-A8, point 1).
#[mecanisme("MAC-001")]
pub fn productivite_suivante(p: &ParametresCoeur, ln_a_precedent: f64, chocs: &ChocsTrimestre) -> f64 {
    ln_a_precedent + p.g_a / 4.0 + chocs.productivite
}

/// Un trimestre de l'économie (MAC-001 et TRA-001). `etat` est l'état de `t − 1` ; `ln_a` porte `ln A_{t−2}`,
/// `ln A_{t−1}` et `ln A_t` du monde (les valeurs antérieures à `t0` ne sont pas lues).
#[mecanisme("MAC-001")]
pub fn trimestre(
    p: &ParametresCoeur,
    etat: &EtatMacro,
    e: &EntreesTrimestre,
    chocs: &ChocsTrimestre,
    ln_a: [f64; 3],
    cadre: &Cadre,
) -> Result<(EtatMacro, ComptesTrimestre), ErreurMoteur> {
    let d = cadre.donnees;
    let t = e.t;
    if etat.trimestre.suivant() != t {
        return Err(ErreurMoteur::calcul(format!(
            "trimestre {t:?} après un état de {:?}",
            etat.trimestre
        )));
    }
    let k = ecart_trimestres(d.t0, t);
    if k < 1 {
        return Err(ErreurMoteur::calcul(format!(
            "trimestre {t:?} antérieur au départ"
        )));
    }
    let exo = d
        .exogenes_de(t)
        .ok_or_else(|| ErreurMoteur::calcul(format!("trimestre {t:?} hors du scénario exogène")))?;
    let lnp = |x: f64, q: &str| ln_positif(x, q);
    let k0 = &d.kappas;
    let depart = &d.etat_depart;
    let w_pub0 = d.calage.remuneration_publique_par_tete.valeur();

    // 1. Législation du trimestre, puis TRA-001 (τ_{k,m}, ℓ_{k,t}, τ^emp_t, τ^cot_t) et taux de FIN-001.
    let tx = taux_employeur(d, e.legislations, cadre.baremes)?;
    let tf = cadre.finances.taux(e.legislations)?;

    // 2. ln A, P^w, écarts de production e_{t−1} et e_{t−2}.
    let [ln_a_tm2, ln_a_tm1, ln_a_t] = ln_a;
    let pa_t = exo.population_active.valeur();
    let [pa_tm2, pa_tm1] = [
        etat.population_active[0].valeur(),
        etat.population_active[1].valeur(),
    ];
    let ln_pa_t0 = lnp(EtatMacro::dernier(&depart.population_active).valeur(), "PA_t0")?;
    let (ln_pa_t, ln_pa_tm1, ln_pa_tm2) =
        (lnp(pa_t, "PA_t")?, lnp(pa_tm1, "PA_t−1")?, lnp(pa_tm2, "PA_t−2")?);
    let y_m = |y: EurosVolume, n_pub: Personnes| y.valeur() - n_pub.valeur() * w_pub0;
    let ln_ym_t0 = lnp(
        y_m(
            EtatMacro::dernier(&depart.pib_volume),
            EtatMacro::dernier(&depart.emploi_public),
        ),
        "Y^m_t0",
    )?;
    let ln_ym_tm1 = lnp(y_m(etat.pib_volume[3], etat.emploi_public[1]), "Y^m_t−1")?;
    let ln_ym_tm2 = lnp(y_m(etat.pib_volume[2], etat.emploi_public[0]), "Y^m_t−2")?;
    // e_s = ln Y^m_s − ln Y^{m*}_s, nul pour s ≤ t0 (règle 3 des termes indicés 0).
    let ecart = |avant_t0: bool, ln_ym: f64, ln_a_s: f64, ln_pa_s: f64| {
        if avant_t0 {
            0.0
        } else {
            ln_ym - (ln_ym_t0 + ln_a_s + ln_pa_s - ln_pa_t0)
        }
    };
    let e_tm1 = ecart(k - 1 <= 0, ln_ym_tm1, ln_a_tm1, ln_pa_tm1);
    let e_tm2 = ecart(k - 2 <= 0, ln_ym_tm2, ln_a_tm2, ln_pa_tm2);
    let ln_pht_0 = lnp(EtatMacro::dernier(&depart.prix_hors_taxes).valeur(), "P^ht_t0")?;
    let ln_pw_0 = lnp(depart.prix_etrangers.valeur(), "P^w_t0")?;
    let ln_pw_t = ln_pw_0 + exo.ln_prix_etrangers + chocs.prix_importes;

    // 3. Prix (section 1).
    let pil = p.ln_1_pi_e();
    let kf = k as f64;
    let ln_w_tm1 = lnp(etat.salaire_moyen[1].valeur(), "W_t−1")?;
    let ln_w_tm2 = lnp(etat.salaire_moyen[0].valeur(), "W_t−2")?;
    let ln_pht_tm1 = lnp(etat.prix_hors_taxes[3].valeur(), "P^ht_t−1")?;
    let ln_pht_tm2 = lnp(etat.prix_hors_taxes[2].valeur(), "P^ht_t−2")?;
    let ln_pc_tm1 = lnp(etat.prix_consommation[3].valeur(), "P^c_t−1")?;
    let ln_pc_tm2 = lnp(etat.prix_consommation[2].valeur(), "P^c_t−2")?;
    let ln_csu = ln_w_tm1 + ln(1.0 + tx.tau_emp) - ln_a_t;
    let ln_csu_ref = d.ln_csu_depart + kf * pil;
    // P^ref_t = P^ht_{t0} (1 + π^e)^{t−t0}.
    let x_cible = (1.0 - d.mu_p) * (ln_csu - ln_csu_ref) + d.mu_p * (ln_pw_t - (ln_pht_0 + kf * pil));
    let x_tm1 = ln_pht_tm1 - (ln_pht_0 + (kf - 1.0) * pil);
    let ln_pht = ln_pht_tm1 + pil + p.lambda_p * (x_cible - x_tm1) + p.delta_d * (e_tm1 - e_tm2);
    let f0 = &d.finances;
    let ln_pc = ln_pht
        + p.phi * (ln(1.0 + tf.tva) - ln(1.0 + f0.taux_tva.valeur()))
        + p.phi * (ln(1.0 + tf.accises) - ln(1.0 + f0.taux_accises.valeur()))
        + (lnp(EtatMacro::dernier(&depart.prix_consommation).valeur(), "P^c_0")? - ln_pht_0);
    let (pht, pc) = (exp(ln_pht), exp(ln_pc));

    // Salaire (section 2).
    let u0 = depart.chomage_taux[0].valeur();
    let [u_tm2, u_tm1] = [etat.chomage_taux[0].valeur(), etat.chomage_taux[1].valeur()];
    let ln_w_cible_tm1 = ln_pht_tm1 + ln_a_tm1 - p.chi_w * 100.0 * (u_tm2 - u0) + k0.w;
    let dln_pc = ln_pc - ln_pc_tm1;
    let dln_pc_tm1 = ln_pc_tm1 - ln_pc_tm2;
    let ln_w = ln_w_tm1 + pil + p.g_a / 4.0 + p.a_w * (dln_pc - pil) + p.b_w * (dln_pc_tm1 - pil)
        - p.lambda_w * (ln_w_tm1 - ln_w_cible_tm1);
    let w = exp(ln_w);

    // Emploi et chômage (section 3), avec c^TRA de TRA-001.
    let g_pa_t = ln_pa_t - ln_pa_tm1;
    let g_pa_tm1 = ln_pa_tm1 - ln_pa_tm2;
    let g_et_t = p.g_a / 4.0 + g_pa_t;
    let g_et_tm1 = p.g_a / 4.0 + g_pa_tm1;
    let dln_ym_tm1 = ln_ym_tm1 - ln_ym_tm2;
    let crochet_ref = lnp(depart.salaire_moyen[0].valeur(), "W_t0−1")?
        - lnp(depart.prix_hors_taxes[2].valeur(), "P^ht_t0−1")?;
    let branche = cadre.baremes.is_some();
    let ell_tm1: Vec<f64> = etat
        .log_taux_employeur_tranches
        .iter()
        .map(|x| x.valeur())
        .collect();
    let c_tra_tm1 = terme_cout_travail(
        d,
        p,
        branche,
        &ell_tm1,
        ln_w_tm2 - ln_pht_tm2 - ln_a_tm1,
        crochet_ref,
    );
    let c_tra = terme_cout_travail(
        d,
        p,
        branche,
        &tx.ell,
        ln_w_tm1 - ln_pht_tm1 - ln_a_t,
        crochet_ref,
    );
    let ln_n_cible_tm1 = ln_ym_tm1 - ln_a_tm1 + k0.n + c_tra_tm1;
    let ln_nm_tm1 = lnp(etat.emploi_salarie_marchand.valeur(), "N^m_t−1")?;
    let ln_nm =
        ln_nm_tm1 + g_pa_t + p.a_n * (dln_ym_tm1 - g_et_tm1) - p.lambda_n * (ln_nm_tm1 - ln_n_cible_tm1);
    let nm = exp(ln_nm);
    let dep = cadre.finances.depenses(
        e.legislations,
        &ContexteDepenses {
            k,
            g_a: p.g_a,
            ln_pa_relatif: ln_pa_t - ln_pa_t0,
            prix_hors_taxes: pht,
            prix_consommation: pc,
            indice_retraites: exo.indice_retraites.valeur(),
        },
    )?;
    let n_pub = dep.emploi_public;
    let n_ns = etat.emploi_non_salarie.valeur() * exp(g_pa_t);
    let emploi = somme_ordonnee([nm, n_pub, n_ns]);
    let chomeurs = pa_t - emploi;
    verifier_invariant("I7", t, chomeurs.min(0.0), pa_t)?;
    let u = chomeurs / pa_t;

    // 4. Revenus et consommation par segment, I^h.
    let masse = (EurosParTete::nouveau(w)? * Personnes::nouveau(nm)?).valeur();
    let brut_public = d.calage.part_salaire_brut_public * dep.remunerations;
    let salaires_nets = masse * (1.0 - tf.salarie_marchand) + brut_public * (1.0 - tf.salarie_public);
    let revenus_distribues = d.part_revenus_distribues * etat.excedent_brut_exploitation.valeur();
    let indices = IndicesRevenu {
        salaires: w / EtatMacro::dernier(&depart.salaire_moyen).valeur(),
        autres: pc / EtatMacro::dernier(&depart.prix_consommation).valeur(),
    };
    let impots = impots_du_trimestre(cadre.impots, e.legislations, indices)?;
    let yd = revenus_disponibles(
        d,
        salaires_nets,
        dep.pensions,
        revenus_distribues,
        &dep.transferts,
        &impots,
    );
    let rdp = revenu_pondere(&d.propensions, &yd);
    let ln_c_cible = lnp(rdp, "Σ θ_s YD_s")? - ln_pc + k0.c;
    let ln_c_cible_tm1 = lnp(etat.revenu_disponible_pondere.valeur(), "Σ θ_s YD_s,t−1")? - ln_pc_tm1 + k0.c;
    let dln_c_cible = ln_c_cible - ln_c_cible_tm1;
    let ln_c_tm1 = lnp(etat.consommation.valeur(), "C_t−1")?;
    let ln_c = ln_c_tm1 + g_et_t + p.a_c * (dln_c_cible - g_et_t)
        - p.chi_c * 100.0 * (u - u_tm1)
        - p.lambda_c * (ln_c_tm1 - ln_c_cible_tm1)
        + chocs.demande;
    let c = exp(ln_c);
    let ln_ih_tm1 = lnp(etat.investissement_menages.valeur(), "I^h_t−1")?;
    let ih = exp(ln_ih_tm1 + g_et_t + p.a_c * (dln_c_cible - g_et_t)
        - p.lambda_c * (ln_ih_tm1 - ln_c_cible_tm1 - k0.h));
    let somme_cibles = somme_ordonnee(d.propensions.iter().zip(&yd).map(|(th, y)| th * y / pc));
    let consommation_segments = d
        .propensions
        .iter()
        .zip(&yd)
        .map(|(th, y)| EurosVolume::nouveau(th * y / pc / somme_cibles * c))
        .collect::<Result<Vec<_>, _>>()?;

    // 5. Investissement des entreprises.
    let ln_if_tm1 = lnp(etat.investissement_entreprises.valeur(), "I^f_t−1")?;
    let i_f =
        exp(ln_if_tm1 + g_et_t + p.a_i * (dln_ym_tm1 - g_et_tm1)
            - p.lambda_i * (ln_if_tm1 - ln_ym_tm1 - k0.i));

    // 6'. Demande publique typée (section 7), avant le commerce extérieur.
    let y_nm = n_pub * w_pub0;
    let g_ach = dep.achats_volume;
    let g_inv = dep.investissement_volume;
    let e_cons = d.calage.ecart_consommation_apu.valeur();
    let e_inv = d.calage.ecart_investissement_apu.valeur();
    let g_cons = y_nm + g_ach + e_cons;
    let g_fbcf = g_inv + e_inv;

    // 7'. Commerce extérieur (section 6).
    let (_, ln_wd_tm1, _) = d.exogene_ou_depart(t.precedent())?;
    let ln_pw_tm1 = lnp(etat.prix_etrangers.valeur(), "P^w_t−1")?;
    let ln_x_tm1 = lnp(etat.exportations.valeur(), "X_t−1")?;
    let x = exp(
        ln_x_tm1 + g_et_t + p.a_x * ((exo.ln_demande_mondiale - ln_wd_tm1) - g_et_t)
            - p.lambda_x * (ln_x_tm1 - ln_wd_tm1 - p.sigma_x * (ln_pw_tm1 - ln_pht_tm1) - k0.x),
    );
    let dm = demande_importee(&d.contenus, c, ih, i_f, g_ach, g_inv, x);
    let dm_tm1 = demande_importee(
        &d.contenus,
        etat.consommation.valeur(),
        etat.investissement_menages.valeur(),
        etat.investissement_entreprises.valeur(),
        etat.achats_publics_volume.valeur(),
        etat.investissement_public_volume.valeur(),
        etat.exportations.valeur(),
    );
    let (ln_dm, ln_dm_tm1) = (lnp(dm, "D^M_t")?, lnp(dm_tm1, "D^M_t−1")?);
    let ln_m_tm1 = lnp(etat.importations.valeur(), "M_t−1")?;
    let m = exp(ln_m_tm1 + g_et_t + p.a_m * (ln_dm - ln_dm_tm1 - g_et_t)
        - p.lambda_m * (ln_m_tm1 - ln_dm_tm1 + p.sigma_m * (ln_pw_tm1 - ln_pht_tm1) - k0.m));

    // 8. PIB en volume (forme fermée) et en valeur, chaque composante à son prix.
    let rho = d.rho_cal;
    let y = somme_ordonnee([c, ih, i_f, g_cons, g_fbcf, x, -m]) / (1.0 - rho);
    let pw = exp(ln_pw_t);
    let val = |v: f64, prix: f64| -> Result<f64, ErreurMoteur> {
        Ok((EurosVolume::nouveau(v)? * IndicePrix::nouveau(prix)?).valeur())
    };
    let composantes = [
        val(c, pc)?,
        val(ih, pht)?,
        val(i_f, pht)?,
        dep.remunerations,
        val(g_ach, pht)?,
        val(e_cons, pht)?,
        val(g_inv, pht)?,
        val(e_inv, pht)?,
        val(x, pht)?,
        -val(m, pw)?,
    ];
    let somme_composantes = somme_ordonnee(composantes);
    let pib_valeur = somme_composantes / (1.0 - rho);
    verifier_invariant(
        "I4",
        t,
        somme_composantes + rho * pib_valeur - pib_valeur,
        pib_valeur,
    )?;

    // 9. Flux, EBE, capacités de financement, patrimoines.
    let cice = credit_salaires(d, w, nm, &tx.credit_moyen);
    let ap = cadre.finances.apres_pib(pib_valeur, etat)?;
    let v_nm = dep.remunerations + val(e_cons, pht)?;
    let ebe = pib_valeur - v_nm - masse * (1.0 + tx.tau_cot) - (ap.impots_production - ap.subventions)
        + cice
        + val(d.calage.ecart_ebe.valeur(), pht)?;
    let is = cadre.finances.impot_societes(ebe)?;
    let montants = Montants {
        consommation: val(c, pc)?,
        investissement_logement: val(ih, pht)?,
        achats: val(g_ach, pht)?,
        investissement_public: val(g_inv, pht)?,
        exportations: val(x, pht)?,
        importations: val(m, pw)?,
        masse_marchande: masse,
        taux_salarie: tf.salarie_marchand,
        taux_cotisations: tx.tau_cot,
        revenus_distribues,
        salaires_publics_nets: brut_public * (1.0 - tf.salarie_public),
        pensions: dep.pensions,
        transferts: somme_ordonnee(dep.transferts.iter().copied()),
        impots_directs: somme_ordonnee(impots.iter().copied()),
        impots_production: ap.impots_production,
        subventions: ap.subventions,
        credit_salaires: cice,
        interets: ap.interets,
        residu: ap.residu,
        impot_societes: is,
    };
    let flux = matrice(&montants)?;
    let cf = capacites(&flux);
    verifier_invariant("I2", t, somme_ordonnee(cf), pib_valeur)?;
    let mut pfn = [Euros::ZERO; 4];
    for s in 0..4 {
        pfn[s] = euros(etat.patrimoine_financier_net[s].valeur() + cf[s])?;
        verifier_invariant(
            "I3",
            t,
            pfn[s].valeur() - etat.patrimoine_financier_net[s].valeur() - cf[s],
            pib_valeur,
        )?;
    }
    let cf_apu = cf[Secteur::Administrations.rang()];
    let dette = etat.dette_apu.valeur() - cf_apu;

    // Grandeurs rangées pour t + 1 et variables publiées.
    let pib_volume = EtatMacro::pousser(&etat.pib_volume, EurosVolume::nouveau(y)?);
    let pib_val = EtatMacro::pousser(&etat.pib_valeur, euros(pib_valeur)?);
    let solde = EtatMacro::pousser(&etat.solde_apu, euros(cf_apu)?);
    let prix_c = EtatMacro::pousser(&etat.prix_consommation, IndicePrix::nouveau(pc)?);
    let pib4 = somme_ordonnee(pib_val.iter().map(|x| x.valeur()));
    let variables = [
        Ratio::nouveau(y / etat.pib_volume[3].valeur() - 1.0)?,
        Ratio::nouveau(u)?,
        Ratio::nouveau(pc / etat.prix_consommation[0].valeur() - 1.0)?,
        Ratio::nouveau(somme_ordonnee(solde.iter().map(|x| x.valeur())) / pib4)?,
        Ratio::nouveau(dette / pib4)?,
        Ratio::nouveau(ap.prime_de_risque)?,
    ];
    let suivant = EtatMacro {
        trimestre: t,
        pib_volume,
        pib_valeur: pib_val,
        consommation: EurosVolume::nouveau(c)?,
        investissement_menages: EurosVolume::nouveau(ih)?,
        investissement_entreprises: EurosVolume::nouveau(i_f)?,
        exportations: EurosVolume::nouveau(x)?,
        importations: EurosVolume::nouveau(m)?,
        prix_hors_taxes: EtatMacro::pousser(&etat.prix_hors_taxes, IndicePrix::nouveau(pht)?),
        prix_consommation: prix_c,
        prix_etrangers: IndicePrix::nouveau(pw)?,
        salaire_moyen: EtatMacro::pousser(&etat.salaire_moyen, EurosParTete::nouveau(w)?),
        chomage_taux: EtatMacro::pousser(&etat.chomage_taux, Taux::nouveau(u)?),
        emploi_salarie_marchand: Personnes::nouveau(nm)?,
        emploi_non_salarie: Personnes::nouveau(n_ns)?,
        emploi_public: EtatMacro::pousser(&etat.emploi_public, Personnes::nouveau(n_pub)?),
        population_active: EtatMacro::pousser(&etat.population_active, exo.population_active),
        achats_publics_volume: EurosVolume::nouveau(g_ach)?,
        investissement_public_volume: EurosVolume::nouveau(g_inv)?,
        revenu_disponible_pondere: euros(rdp)?,
        log_taux_employeur_tranches: tx
            .ell
            .iter()
            .map(|l| Ratio::nouveau(*l))
            .collect::<Result<_, _>>()?,
        excedent_brut_exploitation: euros(ebe)?,
        patrimoine_financier_net: pfn,
        dette_apu: euros(dette)?,
        solde_apu: solde,
        prime_de_risque: Taux::nouveau(ap.prime_de_risque)?,
    };
    let comptes = ComptesTrimestre {
        t,
        flux,
        capacites: [euros(cf[0])?, euros(cf[1])?, euros(cf[2])?, euros(cf[3])?],
        variables,
        excedent_brut_exploitation: euros(ebe)?,
        credit_salaires: euros(cice)?,
        taux_employeur: Taux::nouveau(tx.tau_emp)?,
        taux_cotisations: Taux::nouveau(tx.tau_cot)?,
        cout_travail: Ratio::nouveau(c_tra)?,
        consommation_segments,
        revenu_disponible_segments: yd.iter().map(|v| euros(*v)).collect::<Result<_, _>>()?,
        production_non_marchande: EurosVolume::nouveau(y_nm)?,
    };
    Ok((suivant, comptes))
}

/// Résout les données du cœur une fois (`Donnees`) : exogènes, propensions `θ_s`, termes indicés 0 de TRA-001,
/// `revenu_disponible_pondere` de `t0`, constantes `κ_·`, parts du fournisseur « FIN-001 non branché ».
/// `centrale` : paramètres aux valeurs centrales (exogènes de statut `sentier_reference` ; seuls les paramètres
/// `fixe` servent aux `κ`, qui ne dépendent d'aucun `θ`). Contrôle I4 en `t0` à 1e-9 près du PIB.
#[mecanisme("MAC-001")]
pub fn construire(
    b: DonneesMacroBrutes,
    centrale: &ParametresCoeur,
    legislation_depart: &TableParametres,
    impots: &dyn ImpotsDirects,
    baremes: Option<&dyn BaremesEmployeur>,
) -> Result<DonneesMacro, ErreurMoteur> {
    verifier(&b)?;
    construire_sans_normalisation(b, centrale, legislation_depart, impots, baremes)
}

/// [`construire`] sans le contrôle des indices de prix égaux à 1 en `t0` : sert au test d'homogénéité nominale
/// (tous les prix et montants du départ relevés ensemble). Les autres contrôles de forme restent à l'appelant.
#[mecanisme("MAC-001")]
pub fn construire_sans_normalisation(
    b: DonneesMacroBrutes,
    centrale: &ParametresCoeur,
    legislation_depart: &TableParametres,
    impots: &dyn ImpotsDirects,
    baremes: Option<&dyn BaremesEmployeur>,
) -> Result<DonneesMacro, ErreurMoteur> {
    let inv = |x: &str| ErreurMoteur::donnees("macro.json", x.to_owned());
    let lnp = |x: f64, q: &str| ln_positif(x, q).map_err(|_| inv(&format!("{q} non positif")));
    let e = &b.etat;
    let pa_t0 = EtatMacro::dernier(&e.population_active).valeur();
    let exogenes = resoudre_exogenes(&b.exogenes, b.t0, pa_t0, centrale)?;
    let r_moyen = somme_ordonnee(b.tranches.iter().map(|t| t.n * t.r));
    let propensions: Vec<f64> = b
        .segments
        .iter()
        .map(|s| propension(s, &centrale.s_q, b.taux_epargne_depart, b.taux_epargne_reference))
        .collect();
    let mut d = DonneesMacro {
        t0: b.t0,
        etat_depart: b.etat.clone(),
        ebe_precedent: b.ebe_precedent,
        exogenes,
        contenus: b.contenus.clone(),
        mu_p: b.mu_p,
        part_revenus_distribues: b.part_revenus_distribues,
        rho_cal: b.rho_cal,
        calage: b.calage.clone(),
        finances: b.finances.clone(),
        tranches: b.tranches.clone(),
        r_moyen,
        segments: b.segments.clone(),
        propensions,
        historique: b.historique.clone(),
        branches: b.branches.clone(),
        kappas: Kappas {
            c: 0.0,
            h: 0.0,
            n: 0.0,
            w: 0.0,
            i: 0.0,
            x: 0.0,
            m: 0.0,
        },
        ell_depart: Vec::new(),
        taux_employeur_depart: 0.0,
        ln_csu_depart: 0.0,
        part_impots_production: 0.0,
        part_subventions: 0.0,
        part_residu_apu: 0.0,
    };
    // Termes indicés 0 de TRA-001 : législation des trois mois de t0 (législation initiale).
    let l0 = [legislation_depart; 3];
    let tx = taux_employeur(&d, l0, baremes)?;
    d.ell_depart = tx.ell.clone();
    d.taux_employeur_depart = tx.tau_emp;
    d.ln_csu_depart = lnp(e.salaire_moyen[0].valeur(), "salaire_moyen t0−1")? + ln(1.0 + tx.tau_emp);
    let pht0 = EtatMacro::dernier(&e.prix_hors_taxes).valeur();
    let pc0 = EtatMacro::dernier(&e.prix_consommation).valeur();
    let pw0 = e.prix_etrangers.valeur();

    // Revenu disponible pondéré de t0 (AUT_t0 = α EBE_{t0−1}).
    let w0 = EtatMacro::dernier(&e.salaire_moyen).valeur();
    let nm0 = e.emploi_salarie_marchand.valeur();
    let npub0 = EtatMacro::dernier(&e.emploi_public).valeur();
    let f = &b.finances;
    let masse0 = (EtatMacro::dernier(&e.salaire_moyen) * e.emploi_salarie_marchand).valeur();
    let rem0 = (b.calage.remuneration_publique_par_tete * EtatMacro::dernier(&e.emploi_public)).valeur();
    let brut_public0 = b.calage.part_salaire_brut_public * rem0 * pht0;
    let salaires_nets0 = masse0 * (1.0 - f.taux_salarie_marchand.valeur())
        + brut_public0 * (1.0 - f.taux_salarie_public.valeur());
    let aut0 = b.part_revenus_distribues * b.ebe_precedent.valeur();
    let transferts0: Vec<f64> = b
        .segments
        .iter()
        .map(|s| s.part_transferts * f.transferts.valeur())
        .collect();
    let impots0 = impots.par_segment(
        legislation_depart,
        IndicesRevenu {
            salaires: 1.0,
            autres: 1.0,
        },
    )?;
    if impots0.len() != b.segments.len() {
        return Err(inv("impôts directs : nombre de segments différent de macro.json"));
    }
    let yd0 = revenus_disponibles(
        &d,
        salaires_nets0,
        f.pensions.valeur(),
        aut0,
        &transferts0,
        &impots0,
    );
    let rdp0 = revenu_pondere(&d.propensions, &yd0);
    d.etat_depart.revenu_disponible_pondere = Euros::nouveau(rdp0)?;
    d.etat_depart.log_taux_employeur_tranches = tx
        .ell
        .iter()
        .map(|l| Ratio::nouveau(*l))
        .collect::<Result<_, _>>()?;

    // Constantes de niveau : la cible de t0 égale la valeur observée.
    let y0 = EtatMacro::dernier(&e.pib_volume).valeur();
    let ym0 = y0 - npub0 * b.calage.remuneration_publique_par_tete.valeur();
    let (c0, ih0, if0, x0, m0) = (
        e.consommation.valeur(),
        e.investissement_menages.valeur(),
        e.investissement_entreprises.valeur(),
        e.exportations.valeur(),
        e.importations.valeur(),
    );
    let (gach0, ginv0) = (
        e.achats_publics_volume.valeur(),
        e.investissement_public_volume.valeur(),
    );
    let dm0 = demande_importee(&b.contenus, c0, ih0, if0, gach0, ginv0, x0);
    d.kappas = Kappas {
        c: lnp(c0, "consommation")? + lnp(pc0, "prix_consommation")? - lnp(rdp0, "Σ θ_s YD_s,t0")?,
        h: lnp(ih0, "investissement_menages")? - lnp(c0, "consommation")?,
        n: lnp(nm0, "emploi_salarie_marchand")? - lnp(ym0, "Y^m_t0")?,
        w: lnp(w0, "salaire_moyen")? - lnp(pht0, "prix_hors_taxes")?,
        i: lnp(if0, "investissement_entreprises")? - lnp(ym0, "Y^m_t0")?,
        x: lnp(x0, "exportations")?,
        m: lnp(m0, "importations")? - lnp(dm0, "D^M_t0")?,
    };

    // I4 en t0, écarts de calage compris.
    let somme0 = somme_ordonnee([
        c0,
        ih0,
        if0,
        rem0 + gach0 + b.calage.ecart_consommation_apu.valeur(),
        ginv0 + b.calage.ecart_investissement_apu.valeur(),
        x0,
        -m0,
    ]);
    let y_calcule = somme0 / (1.0 - b.rho_cal);
    if y_calcule.is_nan() || (y_calcule - y0).abs() > TOLERANCE_INVARIANTS * y0 {
        return Err(inv(&format!(
            "I4 en t0 : PIB recalculé {y_calcule} contre {y0} (écart relatif {:e})",
            (y_calcule - y0) / y0
        )));
    }

    // Fournisseur « FIN-001 non branché » : parts du PIB en valeur et résidu des administrations.
    let pib_val0 = EtatMacro::dernier(&e.pib_valeur).valeur();
    d.part_impots_production = f.impots_production.valeur() / pib_val0;
    d.part_subventions = f.subventions.valeur() / pib_val0;
    let cice0 = credit_salaires(&d, w0, nm0, &tx.credit_moyen);
    let interets0 = f.taux_apparent.valeur() / 4.0 * e.dette_apu.valeur();
    let montants0 = Montants {
        consommation: c0 * pc0,
        investissement_logement: ih0 * pht0,
        achats: gach0 * pht0,
        investissement_public: ginv0 * pht0,
        exportations: x0 * pht0,
        importations: m0 * pw0,
        masse_marchande: masse0,
        taux_salarie: f.taux_salarie_marchand.valeur(),
        taux_cotisations: tx.tau_cot,
        revenus_distribues: aut0,
        salaires_publics_nets: brut_public0 * (1.0 - f.taux_salarie_public.valeur()),
        pensions: f.pensions.valeur(),
        transferts: somme_ordonnee(transferts0.iter().copied()),
        impots_directs: somme_ordonnee(impots0.iter().copied()),
        impots_production: f.impots_production.valeur(),
        subventions: f.subventions.valeur(),
        credit_salaires: cice0,
        interets: [
            f.parts_detention[0] * interets0,
            f.parts_detention[1] * interets0,
            f.parts_detention[2] * interets0,
        ],
        residu: 0.0,
        impot_societes: 0.0,
    };
    let cf0 = capacites(&matrice(&montants0)?);
    d.part_residu_apu =
        (cf0[Secteur::Administrations.rang()] - f.capacite_financement_apu.valeur()) / pib_val0;
    Ok(d)
}
