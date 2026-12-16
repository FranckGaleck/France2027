//! Données du cœur (`macro.json`, ADR 0003-A4b, point 15, et A8) résolues **une fois** : exogènes du scénario
//! (dont ceux de statut `sentier_reference`, aux valeurs centrales), contenus en importations, tranches de
//! salaire, segments, écarts de calage, constantes `κ_·` (règle des termes indicés 0, MAC-001). Rien ici ne
//! dépend du `θ` d'un monde : ce sont les mêmes données pour le réel et pour tous les membres.

use f27_core::ErreurMoteur;
use f27_core::calendrier::TrimestreCivil;
use f27_core::math::ln;
use f27_core::somme::somme_ordonnee;
use f27_core::unites::{Euros, EurosParTete, EurosVolume, Personnes, Ratio, Taux};
use serde::{Deserialize, Serialize};

use super::etat::EtatMacro;
use super::parametres::ParametresCoeur;

const MACRO: &str = "macro.json";

fn invalide(detail: impl Into<String>) -> ErreurMoteur {
    ErreurMoteur::donnees(MACRO, detail)
}

/// Nombre de trimestres de `a` à `b` (`b − a`).
pub fn ecart_trimestres(a: TrimestreCivil, b: TrimestreCivil) -> i64 {
    (i64::from(b.annee) * 4 + i64::from(b.trimestre)) - (i64::from(a.annee) * 4 + i64::from(a.trimestre))
}

/// Exogène brut d'un trimestre de `scenario_exogene` ; `None` = statut `sentier_reference`.
#[derive(Clone, Debug, PartialEq)]
pub struct ExogeneBrut {
    pub t: TrimestreCivil,
    /// Croissance trimestrielle de la demande mondiale (part), ou `None`.
    pub demande_mondiale_croissance: Option<f64>,
    /// Croissance trimestrielle des prix étrangers (part), ou `None`.
    pub prix_etrangers_croissance: Option<f64>,
    pub population_active: Personnes,
    pub taux_allemand_10_ans: Taux,
    /// Indice des effectifs de retraités (1 en `t0`), 1 s'il manque.
    pub indice_retraites: Ratio,
}

/// Exogènes résolus d'un trimestre (`ExogenesTrimestre` d'A4b, point 11).
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct ExogenesTrimestre {
    pub t: TrimestreCivil,
    /// `ln WD_t` (0 en `t0`).
    pub ln_demande_mondiale: f64,
    /// `ln P^{w,scen}_t` (0 en `t0`).
    pub ln_prix_etrangers: f64,
    pub population_active: Personnes,
    pub taux_allemand_10_ans: Taux,
    pub indice_retraites: Ratio,
}

/// Tranche de salaire de TRA-001 (section 1), en multiples du SMIC du trimestre de base.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Tranche {
    pub borne_basse: f64,
    /// `None` pour la tranche ouverte.
    pub borne_haute: Option<f64>,
    /// `r_k`, salaire moyen de la tranche.
    pub r: f64,
    /// `n_k`, part dans l'emploi.
    pub n: f64,
    /// `m_k`, part dans la masse salariale.
    pub m: f64,
}

/// Segment de ménages (ordre de `menages.json`).
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct SegmentMacro {
    pub id: String,
    /// Parts du segment dans les cinq cinquièmes de niveau de vie (somme 1).
    pub cinquiemes: [f64; 5],
    /// Part du segment dans les transferts aux actifs (somme 1 sur les segments).
    pub part_transferts: f64,
    /// `ω^sal_s`, `ω^pen_s`, `ω^aut_s` : parts du segment dans les salaires, pensions et autres revenus de la
    /// population du paquet (calculées dans l'ordre des foyers, D7).
    pub omega: [f64; 3],
}

/// Contenus en importations `μ_k` (MAC-001, section 6) ; `mu_g` est sur la base des achats publics.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Contenus {
    pub mu_c: f64,
    pub mu_h: f64,
    pub mu_i: f64,
    pub mu_g: f64,
    pub mu_gi: f64,
    pub mu_x: f64,
}

/// Écarts de calage constants et grandeurs du départ (ADR 0003-A8, points 6 et 8).
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Calage {
    pub ecart_consommation_apu: EurosVolume,
    pub ecart_investissement_apu: EurosVolume,
    pub ecart_ebe: EurosVolume,
    /// `δ^cal` de TRA-001 (avec les barèmes de FIS-006).
    pub delta_cal: f64,
    /// `τ^pub_{t0}` : taux apparent publié des cotisations employeurs des branches marchandes.
    pub taux_employeur_publie: Taux,
    /// `w^pub_0` : rémunération publique par tête (euros par trimestre).
    pub remuneration_publique_par_tete: EurosParTete,
    /// `b^pub` : part du salaire brut dans la rémunération publique.
    pub part_salaire_brut_public: f64,
}

/// Grandeurs de départ des finances publiques, pour le fournisseur « FIN-001 non branché » (voir `finances`).
/// Montants trimestriels.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct FinancesDepart {
    /// Taux apparent des cotisations salariales et de la CSG, salariés marchands.
    pub taux_salarie_marchand: Taux,
    /// Même taux, agents publics.
    pub taux_salarie_public: Taux,
    /// Taux apparent de TVA sur la consommation des ménages.
    pub taux_tva: Taux,
    /// Rapport des accises (composante carbone comprise) à la consommation hors taxes.
    pub taux_accises: Taux,
    pub impots_production: Euros,
    pub subventions: Euros,
    pub pensions: Euros,
    pub transferts: Euros,
    /// Taux apparent annuel de la dette.
    pub taux_apparent: Taux,
    /// Parts de détention de la dette : ménages, entreprises, reste du monde.
    pub parts_detention: [f64; 3],
    /// Capacité de financement publiée des administrations au trimestre de départ.
    pub capacite_financement_apu: Euros,
}

/// Point de l'historique initial (ADR 0004, partie 3, point 3) : six variables de `V_C2`, chacune marquée.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct PointHistorique {
    pub t: TrimestreCivil,
    pub observe: bool,
    pub valeurs: [Ratio; 6],
    pub observees: [bool; 6],
}

/// Branche (affichage seulement, `simplification_de_jeu`, A4b, point 10).
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Branche {
    pub id: String,
    /// Part de la branche dans la valeur ajoutée marchande et dans l'emploi salarié marchand du départ.
    pub part_valeur_ajoutee: f64,
    pub part_emploi: f64,
}

/// Données brutes, lues par `f27-api` dans `macro.json` et la population, avant résolution.
#[derive(Clone, Debug, PartialEq)]
pub struct DonneesMacroBrutes {
    pub t0: TrimestreCivil,
    /// `EtatMacro` de `t0`, listes de retards comprises ; `revenu_disponible_pondere` et
    /// `log_taux_employeur_tranches` sont calculés ici et ignorés en entrée.
    pub etat: EtatMacro,
    /// `EBE_{t0−1}` (dénominateur de `α_AUT`).
    pub ebe_precedent: Euros,
    pub exogenes: Vec<ExogeneBrut>,
    pub contenus: Contenus,
    /// `μ_P` : part des consommations intermédiaires importées dans les coûts de production marchande.
    pub mu_p: f64,
    /// `α_AUT`.
    pub part_revenus_distribues: f64,
    pub rho_cal: f64,
    /// `s̄_0` : taux d'épargne agrégé des ménages au départ.
    pub taux_epargne_depart: f64,
    /// `s̄^{2017}` : taux d'épargne de l'ensemble des ménages de la source des cinquièmes.
    pub taux_epargne_reference: f64,
    pub calage: Calage,
    pub finances: FinancesDepart,
    pub tranches: Vec<Tranche>,
    pub segments: Vec<SegmentMacro>,
    pub historique: Vec<PointHistorique>,
    pub branches: Vec<Branche>,
}

/// Constantes de niveau `κ_·` (règle 2 des termes indicés 0) : calculées une fois, jamais au recalage.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Kappas {
    pub c: f64,
    pub h: f64,
    pub n: f64,
    pub w: f64,
    pub i: f64,
    pub x: f64,
    pub m: f64,
}

/// Données résolues du cœur.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct DonneesMacro {
    pub t0: TrimestreCivil,
    pub etat_depart: EtatMacro,
    pub ebe_precedent: Euros,
    /// Exogènes de `t0 + 1` à la fin du scénario.
    pub exogenes: Vec<ExogenesTrimestre>,
    pub contenus: Contenus,
    pub mu_p: f64,
    pub part_revenus_distribues: f64,
    pub rho_cal: f64,
    pub calage: Calage,
    pub finances: FinancesDepart,
    pub tranches: Vec<Tranche>,
    /// `r̄ = Σ_k n_k r_k`.
    pub r_moyen: f64,
    pub segments: Vec<SegmentMacro>,
    /// `θ_s` de chaque segment (paramètres `fixe` et données seulement).
    pub propensions: Vec<f64>,
    pub historique: Vec<PointHistorique>,
    pub branches: Vec<Branche>,
    pub kappas: Kappas,
    /// `ℓ_{k,t0}`, `τ^emp_{t0}` et `ln CSU_0` (termes indicés 0).
    pub ell_depart: Vec<f64>,
    pub taux_employeur_depart: f64,
    pub ln_csu_depart: f64,
    /// Part du PIB en valeur des impôts sur la production, des subventions et du résidu des administrations
    /// (fournisseur « FIN-001 non branché »).
    pub part_impots_production: f64,
    pub part_subventions: f64,
    pub part_residu_apu: f64,
}

/// `θ_s = 1 − (Σ_q p_{s,q} s_q + s̄_0 − s̄^{2017})` (MAC-001, section 4).
pub fn propension(segment: &SegmentMacro, s_q: &[f64; 5], s_bar_0: f64, s_bar_ref: f64) -> f64 {
    let s = somme_ordonnee((0..5).map(|q| segment.cinquiemes[q] * s_q[q]));
    1.0 - (s + s_bar_0 - s_bar_ref)
}

impl DonneesMacro {
    /// Exogènes du trimestre `t` (`t0 < t`), ou `None` au-delà du scénario.
    pub fn exogenes_de(&self, t: TrimestreCivil) -> Option<&ExogenesTrimestre> {
        let k = ecart_trimestres(self.t0, t);
        if k < 1 {
            return None;
        }
        self.exogenes.get(usize::try_from(k - 1).ok()?)
    }

    /// Population active et `ln WD`, `ln P^{w,scen}` de `t`, `t0` compris (valeurs de départ en `t0`).
    pub fn exogene_ou_depart(&self, t: TrimestreCivil) -> Result<(f64, f64, f64), ErreurMoteur> {
        if t == self.t0 {
            return Ok((
                EtatMacro::dernier(&self.etat_depart.population_active).valeur(),
                0.0,
                0.0,
            ));
        }
        let e = self
            .exogenes_de(t)
            .ok_or_else(|| ErreurMoteur::calcul(format!("trimestre {t:?} hors du scénario exogène")))?;
        Ok((
            e.population_active.valeur(),
            e.ln_demande_mondiale,
            e.ln_prix_etrangers,
        ))
    }
}

/// Exogènes résolus : `Δ ln WD_t = g_A^{centrale}/4 + g_PA,t` et `Δ ln P^{w,scen}_t = ln(1 + π^e)` pour les
/// valeurs de statut `sentier_reference` (MAC-001, section 0 ; A8, point 5), aux valeurs **centrales**.
pub fn resoudre_exogenes(
    exogenes: &[ExogeneBrut],
    t0: TrimestreCivil,
    pa_t0: f64,
    centrale: &ParametresCoeur,
) -> Result<Vec<ExogenesTrimestre>, ErreurMoteur> {
    let mut sortie = Vec::with_capacity(exogenes.len());
    let (mut ln_wd, mut ln_pw, mut pa_prec) = (0.0, 0.0, pa_t0);
    let mut attendu = t0.suivant();
    for e in exogenes {
        if e.t != attendu {
            return Err(invalide(format!(
                "scenario_exogene : trimestre {:?} au lieu de {attendu:?}",
                e.t
            )));
        }
        let pa = e.population_active.valeur();
        if pa.is_nan() || pa <= 0.0 {
            return Err(invalide("scenario_exogene : population active non positive"));
        }
        let g_pa = ln(pa) - ln(pa_prec);
        ln_wd += match e.demande_mondiale_croissance {
            Some(g) => ln(1.0 + g),
            None => centrale.g_a / 4.0 + g_pa,
        };
        ln_pw += match e.prix_etrangers_croissance {
            Some(g) => ln(1.0 + g),
            None => centrale.ln_1_pi_e(),
        };
        sortie.push(ExogenesTrimestre {
            t: e.t,
            ln_demande_mondiale: ln_wd,
            ln_prix_etrangers: ln_pw,
            population_active: e.population_active,
            taux_allemand_10_ans: e.taux_allemand_10_ans,
            indice_retraites: e.indice_retraites,
        });
        pa_prec = pa;
        attendu = attendu.suivant();
    }
    Ok(sortie)
}

/// Contrôles de forme des données brutes (refus `DonneesInvalides`, fichier `macro.json`).
pub fn verifier(b: &DonneesMacroBrutes) -> Result<(), ErreurMoteur> {
    let e = &b.etat;
    if e.trimestre != b.t0 {
        return Err(invalide("etat_depart : trimestre différent de trimestre_depart"));
    }
    for (nom, p) in [
        ("prix_hors_taxes", EtatMacro::dernier(&e.prix_hors_taxes).valeur()),
        (
            "prix_consommation",
            EtatMacro::dernier(&e.prix_consommation).valeur(),
        ),
        ("prix_etrangers", e.prix_etrangers.valeur()),
    ] {
        if p != 1.0 {
            return Err(invalide(format!(
                "{nom} vaut {p} en t0 au lieu de 1 (normalisation)"
            )));
        }
    }
    if b.tranches.is_empty() {
        return Err(invalide("tranches_salaires vide"));
    }
    let sn = somme_ordonnee(b.tranches.iter().map(|t| t.n));
    let sm = somme_ordonnee(b.tranches.iter().map(|t| t.m));
    if (sn - 1.0).abs() > 1e-6 || (sm - 1.0).abs() > 1e-6 {
        return Err(invalide(format!(
            "tranches_salaires : Σ n_k = {sn}, Σ m_k = {sm} au lieu de 1"
        )));
    }
    if b.segments.is_empty() {
        return Err(invalide("segments vide"));
    }
    for s in &b.segments {
        let p = somme_ordonnee(s.cinquiemes.iter().copied());
        if (p - 1.0).abs() > 1e-6 {
            return Err(invalide(format!(
                "segment {} : parts des cinquièmes de somme {p}",
                s.id
            )));
        }
    }
    if b.rho_cal.is_nan() || b.rho_cal >= 1.0 {
        return Err(invalide("rho_cal doit être inférieur à 1"));
    }
    if b.historique.is_empty() {
        return Err(invalide("historique_initial vide"));
    }
    if b.historique.last().map(|h| h.t) != Some(b.t0) {
        return Err(invalide("historique_initial doit finir au trimestre de départ"));
    }
    Ok(())
}

/// `D^M` (MAC-001, section 6).
pub fn demande_importee(
    c: &Contenus,
    conso: f64,
    inv_menages: f64,
    inv_entreprises: f64,
    achats: f64,
    inv_public: f64,
    export: f64,
) -> f64 {
    somme_ordonnee([
        c.mu_c * conso,
        c.mu_h * inv_menages,
        c.mu_i * inv_entreprises,
        c.mu_g * achats,
        c.mu_gi * inv_public,
        c.mu_x * export,
    ])
}

/// Somme pondérée `Σ_s θ_s YD_s`, dans l'ordre des segments.
pub fn revenu_pondere(propensions: &[f64], yd: &[f64]) -> f64 {
    somme_ordonnee(propensions.iter().zip(yd).map(|(t, y)| t * y))
}

/// Volume d'un montant `Euros` au prix `1` : sert aux contrôles en `t0`.
pub fn volume_depart(x: Euros) -> EurosVolume {
    EurosVolume::nouveau(x.valeur()).unwrap_or(EurosVolume::ZERO)
}
