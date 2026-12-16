//! Projection macro d'un membre (ADR 0003-A4b, points 11 et 16 ; A8, point 1) : la **même** fonction
//! `trimestre` que le monde réel, avec `θ_m`, les chocs propres du membre (`ChocMembre{m, t, type}`, flux
//! `ensemble`, clé des conseillers) et l'état publié de départ. La productivité tendancielle `ln A` est latente :
//! chaque membre la reconstruit depuis `t0` avec ses propres `g_A` et chocs de productivité.
//!
//! Seule source d'aléa : `tirage_conseillers` sur la clé des conseillers (aveuglement, A4a, point 4).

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
/// trimestre publié), les législations des trois mois de chaque trimestre étant données par `legislations(t)`.
pub fn projeter(
    ctx: &ContextePrevision,
    d: &DonneesMacro,
    population: &PopulationCoeur,
    m: u16,
    trimestres: &[TrimestreCivil],
    legislations: &dyn Fn(TrimestreCivil) -> Result<[TableParametres; 3], ErreurMoteur>,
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
        let l = legislations(t)?;
        let e = EntreesTrimestre {
            t,
            legislations: [&l[0], &l[1], &l[2]],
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

/// Législations publiques des trois mois de `t` (historique législatif ; mois antérieurs au départ : législation
/// initiale).
pub fn legislations_du_trimestre(
    ctx: &ContextePrevision,
    t: TrimestreCivil,
) -> Result<[TableParametres; 3], ErreurMoteur> {
    let [a, b, c] = mois_de_jeu(ctx, t);
    let l = |j: i64| crate::prevision::legislation_au_mois(ctx, j.max(0));
    Ok([l(a)?, l(b)?, l(c)?])
}

/// Numéros de mois de jeu des trois mois de `t` (1 = mois de départ ; ≤ 0 : avant le départ).
pub fn mois_de_jeu(ctx: &ContextePrevision, t: TrimestreCivil) -> [i64; 3] {
    let depart = ctx.donnees().calendrier.depart;
    let debut = i64::from(t.annee) * 12 + 3 * (i64::from(t.trimestre) - 1) + 1;
    let zero = i64::from(depart.annee) * 12 + i64::from(depart.mois) - 1;
    [debut - zero, debut + 1 - zero, debut + 2 - zero]
}

/// Bande prévue par les conseillers pour `t` (A7, point 2 ; A4a, point 8, étape 5) : chaque membre projette `t`
/// depuis l'état publié de départ avec les législations des trois mois ; médiane et quantiles `q_b`, `q_h` des
/// sept variables publiées. `None` sans cœur, sans membre ou sans quantiles de bande dans les réglages.
pub fn bandes_prevues(
    ctx: &ContextePrevision,
    t: TrimestreCivil,
) -> Result<Option<Vec<crate::sections::BandePrevue>>, ErreurMoteur> {
    let c = ctx.donnees();
    let nb = ctx.nb_membres();
    let (Some(d), true) = (&c.coeur, nb > 0) else {
        return Ok(None);
    };
    let q = |id: &str| c.reglages.taux(id).ok().map(|x| x.valeur());
    let (Some(q_b), Some(q_h)) = (
        q(crate::prevision::QUANTILE_BAS),
        q(crate::prevision::QUANTILE_HAUT),
    ) else {
        return Ok(None);
    };
    let population = PopulationCoeur::depuis(&c.population, &c.territoires)
        .map_err(|e| ErreurMoteur::donnees("menages.json", e))?;
    let l = legislations_du_trimestre(ctx, t)?;
    let mut projections = Vec::with_capacity(nb);
    for m in 1..=nb as u16 {
        let v = projeter(ctx, d, &population, m, &[t], &|_| Ok(l.clone()))?;
        projections.push(v[0].clone());
    }
    let nb_var = projections[0].valeurs.len();
    (0..nb_var)
        .map(|j| {
            let x: Vec<f64> = projections.iter().map(|p| p.valeurs[j].valeur()).collect();
            let quantile = |p: f64| {
                f27_core::stats::quantile_type7(&x, p)
                    .ok_or_else(|| incoherente("quantile impossible"))
                    .and_then(Ratio::nouveau)
            };
            Ok(crate::sections::BandePrevue {
                mediane: quantile(0.5)?,
                bas: quantile(q_b)?,
                haut: quantile(q_h)?,
            })
        })
        .collect::<Result<Vec<_>, _>>()
        .map(Some)
}
