//! `ParametresCoeur` (ADR 0003-A4b, point 11) : paramètres de MAC-001 et TRA-001 résolus **une fois**, à la
//! construction, depuis `θ` (paramètres de `P`) et `reglages` (paramètres `monde` fixes). Un identifiant manquant
//! donne une erreur à la construction, jamais dans `trimestre` : aucune recherche par chaîne dans la boucle.

use f27_core::ErreurMoteur;
use f27_core::math::pow;
use serde::{Deserialize, Serialize};

/// Identifiants des paramètres lus par le cœur (MAC-001 et TRA-001, sections « Paramètres »).
pub mod ids {
    pub const A_C: &str = "macro.conso.elasticite_revenu_impact";
    pub const LAMBDA_C: &str = "macro.conso.vitesse_ajustement";
    pub const CHI_C: &str = "macro.conso.effet_chomage_impact";
    pub const S_Q: [&str; 5] = [
        "macro.conso.taux_epargne.quintile_1",
        "macro.conso.taux_epargne.quintile_2",
        "macro.conso.taux_epargne.quintile_3",
        "macro.conso.taux_epargne.quintile_4",
        "macro.conso.taux_epargne.quintile_5",
    ];
    pub const A_N: &str = "macro.emploi.elasticite_va_retardee";
    pub const LAMBDA_N: &str = "macro.emploi.vitesse_ajustement";
    pub const G_A: &str = "macro.productivite.croissance_tendancielle";
    pub const A_I: &str = "macro.investissement.accelerateur";
    pub const LAMBDA_I: &str = "macro.investissement.vitesse_ajustement";
    pub const A_X: &str = "macro.exportations.elasticite_demande_impact";
    pub const LAMBDA_X: &str = "macro.exportations.vitesse_ajustement";
    pub const SIGMA_X: &str = "macro.exportations.elasticite_prix";
    pub const A_M: &str = "macro.importations.elasticite_demande_impact";
    pub const LAMBDA_M: &str = "macro.importations.vitesse_ajustement";
    pub const SIGMA_M: &str = "macro.importations.elasticite_prix";
    pub const LAMBDA_P: &str = "macro.prix.vitesse_ajustement";
    pub const DELTA_D: &str = "macro.prix.tension_demande";
    pub const PHI: &str = "macro.prix.repercussion_taxes_produits";
    pub const A_W: &str = "macro.salaires.indexation_prix_impact";
    pub const B_W: &str = "macro.salaires.indexation_prix_retardee";
    pub const LAMBDA_W: &str = "macro.salaires.vitesse_ajustement";
    pub const CHI_W: &str = "macro.salaires.semi_elasticite_chomage";
    pub const PI_EXT: &str = "macro.inflation.ancrage_annuel";
    pub const SIGMA_DEM: &str = "macro.chocs.demande.ecart_type";
    pub const SIGMA_PROD: &str = "macro.chocs.productivite.ecart_type";
    pub const SIGMA_PM: &str = "macro.chocs.prix_importes.ecart_type";
    pub const EPS_BAS: &str = "travail.cout.elasticite_emploi_bas_salaires";
    pub const EPS_HAUT: &str = "travail.cout.elasticite_emploi_hauts_salaires";
    pub const RHO_BAS: &str = "travail.cout.seuil_bas_salaires";
    pub const RHO_HAUT: &str = "travail.cout.seuil_hauts_salaires";

    /// Types de chocs (A4b, point 16), dans l'ordre de `ChocsTrimestre`.
    pub const CHOC_DEMANDE: &str = "macro.demande";
    pub const CHOC_PRODUCTIVITE: &str = "macro.productivite";
    pub const CHOC_PRIX_IMPORTES: &str = "macro.prix_importes";

    /// Tous les identifiants lus, dans l'ordre de la structure (contrôle au chargement).
    pub fn tous() -> Vec<&'static str> {
        let mut v = vec![A_C, LAMBDA_C, CHI_C];
        v.extend(S_Q);
        v.extend([
            A_N, LAMBDA_N, G_A, A_I, LAMBDA_I, A_X, LAMBDA_X, SIGMA_X, A_M, LAMBDA_M, SIGMA_M, LAMBDA_P,
            DELTA_D, PHI, A_W, B_W, LAMBDA_W, CHI_W, PI_EXT, SIGMA_DEM, SIGMA_PROD, SIGMA_PM, EPS_BAS,
            EPS_HAUT, RHO_BAS, RHO_HAUT,
        ]);
        v
    }
}

/// Paramètres du cœur pour un monde (réel ou membre), en nombres bruts dans l'unité du registre.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct ParametresCoeur {
    pub a_c: f64,
    pub lambda_c: f64,
    /// Par point de chômage.
    pub chi_c: f64,
    pub s_q: [f64; 5],
    pub a_n: f64,
    pub lambda_n: f64,
    /// Croissance annuelle de la productivité tendancielle.
    pub g_a: f64,
    pub a_i: f64,
    pub lambda_i: f64,
    pub a_x: f64,
    pub lambda_x: f64,
    pub sigma_x: f64,
    pub a_m: f64,
    pub lambda_m: f64,
    pub sigma_m: f64,
    pub lambda_p: f64,
    pub delta_d: f64,
    pub phi: f64,
    pub a_w: f64,
    pub b_w: f64,
    pub lambda_w: f64,
    /// Par point de chômage.
    pub chi_w: f64,
    /// Inflation annuelle d'ancrage `π^ext`.
    pub pi_ext: f64,
    pub sigma_dem: f64,
    pub sigma_prod: f64,
    pub sigma_pm: f64,
    pub eps_bas: f64,
    pub eps_haut: f64,
    pub rho_bas: f64,
    pub rho_haut: f64,
}

impl ParametresCoeur {
    /// Résout chaque identifiant par `valeur(id)` (θ du monde, puis réglages). Une erreur de `valeur` remonte
    /// telle quelle (identifiant inconnu : `DonneesInvalides` au chargement).
    pub fn depuis(
        valeur: impl Fn(&str) -> Result<f64, ErreurMoteur>,
    ) -> Result<ParametresCoeur, ErreurMoteur> {
        use ids::*;
        let v = |id: &str| valeur(id);
        let p = ParametresCoeur {
            a_c: v(A_C)?,
            lambda_c: v(LAMBDA_C)?,
            chi_c: v(CHI_C)?,
            s_q: [v(S_Q[0])?, v(S_Q[1])?, v(S_Q[2])?, v(S_Q[3])?, v(S_Q[4])?],
            a_n: v(A_N)?,
            lambda_n: v(LAMBDA_N)?,
            g_a: v(G_A)?,
            a_i: v(A_I)?,
            lambda_i: v(LAMBDA_I)?,
            a_x: v(A_X)?,
            lambda_x: v(LAMBDA_X)?,
            sigma_x: v(SIGMA_X)?,
            a_m: v(A_M)?,
            lambda_m: v(LAMBDA_M)?,
            sigma_m: v(SIGMA_M)?,
            lambda_p: v(LAMBDA_P)?,
            delta_d: v(DELTA_D)?,
            phi: v(PHI)?,
            a_w: v(A_W)?,
            b_w: v(B_W)?,
            lambda_w: v(LAMBDA_W)?,
            chi_w: v(CHI_W)?,
            pi_ext: v(PI_EXT)?,
            sigma_dem: v(SIGMA_DEM)?,
            sigma_prod: v(SIGMA_PROD)?,
            sigma_pm: v(SIGMA_PM)?,
            eps_bas: v(EPS_BAS)?,
            eps_haut: v(EPS_HAUT)?,
            rho_bas: v(RHO_BAS)?,
            rho_haut: v(RHO_HAUT)?,
        };
        if p.rho_haut <= p.rho_bas {
            return Err(ErreurMoteur::donnees(
                "params.json",
                format!("{RHO_HAUT} doit dépasser {RHO_BAS} (TRA-001, équation 3)"),
            ));
        }
        Ok(p)
    }

    /// `π^e = (1 + π^ext)^{1/4} − 1` (MAC-001, notations).
    pub fn pi_e(&self) -> f64 {
        pow(1.0 + self.pi_ext, 0.25) - 1.0
    }

    /// `ln(1 + π^e) = ¼ ln(1 + π^ext)`, calculé par la même voie que [`Self::pi_e`].
    pub fn ln_1_pi_e(&self) -> f64 {
        f27_core::math::ln(1.0 + self.pi_e())
    }
}

/// Chocs d'un trimestre (A4b, point 16), déjà multipliés par leur écart-type.
#[derive(Clone, Copy, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct ChocsTrimestre {
    pub demande: f64,
    pub productivite: f64,
    pub prix_importes: f64,
}

impl ChocsTrimestre {
    /// Chocs depuis trois normales centrées réduites, dans l'ordre demande, productivité, prix importés.
    pub fn depuis_normales(p: &ParametresCoeur, n: [f64; 3]) -> ChocsTrimestre {
        ChocsTrimestre {
            demande: p.sigma_dem * n[0],
            productivite: p.sigma_prod * n[1],
            prix_importes: p.sigma_pm * n[2],
        }
    }
}
