//! Projection macro d'un membre (ADR 0003-A4b, points 11 et 16 ; A8, point 1) : la **même** fonction
//! `trimestre` que le monde réel, avec `θ_m`, les chocs propres du membre (`ChocMembre{m, t, type}`, flux
//! `ensemble`, clé des conseillers) et l'état publié de départ. La productivité tendancielle `ln A` est latente :
//! chaque membre la reconstruit depuis `t0` avec ses propres `g_A` et chocs de productivité.
//!
//! N'utilise ni la graine ni `tirage_indexe` (aveuglement, A4a, point 4).

use f27_core::calendrier::TrimestreCivil;
use f27_core::flux::ENSEMBLE;
use f27_core::unites::Ratio;
use f27_core::{Cle, ErreurMoteur, tirage_conseillers};
use f27_econ::coeur::donnees::ecart_trimestres;
use f27_econ::coeur::finances::FinancesNonBranchees;
use f27_econ::coeur::menages::PopulationCoeur;
use f27_econ::coeur::parametres::ids;
use f27_econ::coeur::trimestre::productivite_suivante;
use f27_econ::coeur::variables::{VariablesPubliees, publiees};
use f27_econ::coeur::{Cadre, ChocsTrimestre, DonneesMacro, EntreesTrimestre, ParametresCoeur, trimestre};
use f27_econ::parametres::TableParametres;

use crate::contexte::ContextePrevision;
use crate::sections::Publications;

/// `pib.croissance_annuelle` (ADR 0010-A1, point 4) : la fonction unique, réexportée pour les conseillers.
pub use f27_econ::coeur::variables::croissance_annuelle;

fn incoherente(detail: impl Into<String>) -> ErreurMoteur {
    ErreurMoteur::PrevisionIncoherente {
        detail: detail.into(),
    }
}

/// Paramètres du cœur du membre `m` (1 à M) : `θ_m` pour les paramètres incertains, réglages sinon.
pub fn parametres_membre(ctx: &ContextePrevision, m: u16) -> Result<ParametresCoeur, ErreurMoteur> {
    let d = ctx.donnees();
    let theta = d
        .theta_membres
        .get(usize::from(m).wrapping_sub(1))
        .ok_or_else(|| incoherente(format!("membre {m} sans θ")))?;
    ParametresCoeur::depuis(|id| {
        if let Some(j) = d.conseillers.ids.iter().position(|x| x == id) {
            return Ok(theta[j].brute());
        }
        d.reglages
            .valeur(id)
            .map(|v| v.brute())
            .ok_or_else(|| incoherente(format!("paramètre du cœur {id} ni incertain ni réglé")))
    })
}

/// Chocs du membre `m` pour `t` : `N(ChocMembre{m, t, type})`, multipliés par les écarts-types du membre.
pub fn chocs_membre(
    ctx: &ContextePrevision,
    m: u16,
    t: TrimestreCivil,
    p: &ParametresCoeur,
) -> ChocsTrimestre {
    let cle = &ctx.donnees().cle_conseillers;
    let n = |type_choc: &str| {
        tirage_conseillers(
            cle,
            ENSEMBLE,
            &Cle::ChocMembre {
                m,
                t,
                type_choc: type_choc.to_owned(),
            },
        )
        .normale()
    };
    ChocsTrimestre::depuis_normales(
        p,
        [
            n(ids::CHOC_DEMANDE),
            n(ids::CHOC_PRODUCTIVITE),
            n(ids::CHOC_PRIX_IMPORTES),
        ],
    )
}

/// Croissance trimestrielle du PIB publiée pour `s` : version en vigueur (`y⁽²⁾` si publiée, sinon `y⁽¹⁾`),
/// publications de la partie puis historique initial.
pub fn croissance_publiee(p: &Publications, s: TrimestreCivil) -> Option<Ratio> {
    let id = f27_econ::coeur::variables::VARIABLES_PUBLIEES[0];
    p.publiees
        .iter()
        .chain(&p.historique_initial)
        .find(|x| x.trimestre == s && x.variable == id)
        .and_then(|x| x.y2.as_ref().or(x.y1.as_ref()))
        .map(|m| m.valeur)
}

/// Projette les variables publiées du membre `m` sur `trimestres` (consécutifs, le premier suit le dernier
/// trimestre publié), la législation de chaque trimestre étant donnée par `legislation(t)`.
pub fn projeter(
    ctx: &ContextePrevision,
    d: &DonneesMacro,
    population: &PopulationCoeur,
    m: u16,
    trimestres: &[TrimestreCivil],
    legislation: &dyn Fn(TrimestreCivil) -> Result<TableParametres, ErreurMoteur>,
) -> Result<Vec<VariablesPubliees>, ErreurMoteur> {
    let c = ctx.donnees();
    let (t_pub, depart) = c
        .publications
        .etat_publie_depart
        .clone()
        .ok_or_else(|| incoherente("aucun état publié de départ"))?;
    let p = parametres_membre(ctx, m)?;
    // ln A du membre reconstruit depuis t0 jusqu'à t_pub (A8, point 1) : la même suite de chocs servira ensuite.
    let mut ln_a = [0.0f64; 3];
    let mut s = d.t0;
    for _ in 0..ecart_trimestres(d.t0, t_pub) {
        s = s.suivant();
        let ch = chocs_membre(ctx, m, s, &p);
        ln_a = [ln_a[1], ln_a[2], productivite_suivante(&p, ln_a[2], &ch)];
    }
    let finances = FinancesNonBranchees { donnees: d };
    let cadre = Cadre {
        donnees: d,
        finances: &finances,
        impots: population,
        baremes: None,
    };
    let mut etat = depart;
    let mut croissances: Vec<Ratio> = Vec::new();
    for k in 1..=3 {
        let mut q = t_pub;
        for _ in 0..(3 - k) {
            q = q.precedent();
        }
        croissances.push(
            croissance_publiee(&c.publications, q)
                .ok_or_else(|| incoherente(format!("croissance publiée de {q:?} introuvable")))?,
        );
    }
    if trimestres.first().is_some_and(|t| *t != t_pub.suivant()) {
        return Err(incoherente(format!(
            "projection depuis {:?} alors que le dernier trimestre publié est {t_pub:?}",
            trimestres[0]
        )));
    }
    let mut sortie = Vec::with_capacity(trimestres.len());
    for &t in trimestres {
        let ch = chocs_membre(ctx, m, t, &p);
        ln_a = [ln_a[1], ln_a[2], productivite_suivante(&p, ln_a[2], &ch)];
        let l = legislation(t)?;
        let e = EntreesTrimestre {
            t,
            legislations: [&l, &l, &l],
            instabilite: [Ratio::ZERO; 3],
        };
        let (suivant, comptes) = trimestre(&p, &etat, &e, &ch, ln_a, &cadre)?;
        let n = croissances.len();
        let g4 = [
            croissances[n - 3],
            croissances[n - 2],
            croissances[n - 1],
            comptes.variables[0],
        ];
        croissances.push(comptes.variables[0]);
        sortie.push(publiees(comptes.variables, g4)?);
        etat = suivant;
    }
    Ok(sortie)
}
