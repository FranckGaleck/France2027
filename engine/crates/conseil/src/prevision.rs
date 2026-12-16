//! Prévision d'ensemble pure par membre et agrégation dans l'ordre des membres (ADR 0003-A4a, point 9).
//!
//! `prevoir_membre` simule **un** scénario pour **un** membre ; `agreger` calcule, membre par membre, l'effet
//! « variante moins référence » (mêmes chocs : nombres aléatoires communs), puis la médiane et les quantiles
//! de type 7 sur les membres 1 à M, dans l'ordre. Le calcul est le même, que les membres aient été calculés
//! en séquence ou dans des Workers, dans n'importe quel ordre.
//!
//! **Phase B** : aucune fiche macro, d'opinion ni de comportement n'est validée. La seule grandeur prévue
//! est l'**effet mécanique** de FIS-001 (recettes de l'IR en année pleine, avant comportements), identique
//! pour tous les membres : les bandes sont dégénérées et étiquetées `mecanique_avant_comportements`.

use f27_core::calendrier::{TrimestreCivil, mois_civil, trimestre_de};
use f27_core::empreinte::{depuis_octets_canoniques, octets_canoniques};
use f27_core::somme::somme_ordonnee;
use f27_core::stats::quantile_type7;
use f27_core::unites::Euros;
use f27_core::{Empreinte, ErreurMoteur};
use f27_econ::fis001;
use f27_econ::microsimulation;
use f27_econ::parametres::TableParametres;
use serde::{Deserialize, Serialize};
use serde_json::json;

use f27_econ::coeur::menages::PopulationCoeur;
use f27_econ::coeur::variables::{UNITE_VARIABLES, VARIABLES_PUBLIEES};

use crate::contexte::{ContextePrevision, Horizon};
use crate::lot::{Lot, NatureLot};
use crate::projection::projeter;

/// Variable prévue en phase B.
pub const VARIABLE_RECETTES_IR: &str = "recettes_ir_euros";
/// Étiquette des grandeurs mécaniques (sans comportements).
pub const NATURE_MECANIQUE: &str = "mecanique_avant_comportements";
/// Étiquette des variables publiées prévues par l'ensemble (cœur macro, J1-C1-4).
pub const NATURE_ENSEMBLE: &str = "prevision_ensemble";
/// Paramètres de jeu des quantiles de bande (JEU-001).
pub const QUANTILE_BAS: &str = "jeu.conseillers.quantile_bas";
/// Paramètres de jeu des quantiles de bande (JEU-001).
pub const QUANTILE_HAUT: &str = "jeu.conseillers.quantile_haut";

/// Série d'un membre : une valeur par trimestre de l'horizon.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct SerieMembre {
    pub variable: String,
    pub unite: String,
    pub nature: String,
    pub valeurs: Vec<f64>,
}

/// Résultat d'un membre pour un lot et un horizon.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct ResultatMembre {
    pub m: u16,
    pub empreinte_contexte: Empreinte,
    pub empreinte_lot: Empreinte,
    pub horizon: Horizon,
    pub trimestres: Vec<TrimestreCivil>,
    pub series: Vec<SerieMembre>,
}

impl ResultatMembre {
    /// Octets postcard (transport entre Workers).
    pub fn octets(&self) -> Result<Vec<u8>, ErreurMoteur> {
        octets_canoniques(self)
    }

    /// Décodage strict.
    pub fn depuis_octets(octets: &[u8]) -> Result<ResultatMembre, ErreurMoteur> {
        depuis_octets_canoniques(octets).map_err(|e| ErreurMoteur::PrevisionIncoherente {
            detail: format!("résultat de membre illisible : {e}"),
        })
    }

    /// Résumé JSON `{m, empreinte_contexte, empreinte_lot, horizon}` pour le pont.
    pub fn resume_json(&self) -> String {
        json!({
            "m": self.m,
            "empreinte_contexte": self.empreinte_contexte.hex(),
            "empreinte_lot": self.empreinte_lot.hex(),
            "horizon": self.horizon.nom(),
        })
        .to_string()
    }
}

/// Niveaux de la référence (lot de base) sur les membres : médiane et quantiles de bande (A7, J1-C1-4).
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct NiveauxReference {
    pub mediane: f64,
    pub bas: f64,
    pub haut: f64,
}

/// Point d'une série prévue : effet (variante moins référence), et niveaux de la référence.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct PointPrevision {
    pub trimestre: TrimestreCivil,
    pub mediane: f64,
    pub bas: f64,
    pub haut: f64,
    pub reference: NiveauxReference,
}

/// Série prévue : effet (variante moins référence) par trimestre.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct SeriePrevision {
    pub variable: String,
    pub unite: String,
    pub nature: String,
    pub points: Vec<PointPrevision>,
}

/// Prévision agrégée.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Prevision {
    pub empreinte_contexte: Empreinte,
    pub empreinte_lot: Empreinte,
    pub horizon: Horizon,
    pub membres: u16,
    pub quantile_bas: f64,
    pub quantile_haut: f64,
    pub series: Vec<SeriePrevision>,
}

impl Prevision {
    /// Octets postcard (comparaison au bit près).
    pub fn octets(&self) -> Result<Vec<u8>, ErreurMoteur> {
        octets_canoniques(self)
    }

    /// JSON d'hôte (`docs/DATA_CONTRACTS.md`, section « API du moteur »).
    pub fn vers_json(&self) -> String {
        let series: Vec<serde_json::Value> = self
            .series
            .iter()
            .map(|s| {
                json!({
                    "variable": s.variable,
                    "unite": s.unite,
                    "nature": s.nature,
                    "points": s.points.iter().map(|p| json!({
                        "trimestre": {"annee": p.trimestre.annee, "trimestre": p.trimestre.trimestre},
                        "mediane": p.mediane, "bas": p.bas, "haut": p.haut,
                        "reference": {"mediane": p.reference.mediane, "bas": p.reference.bas,
                                      "haut": p.reference.haut},
                    })).collect::<Vec<_>>(),
                })
            })
            .collect();
        json!({
            "empreinte_contexte": self.empreinte_contexte.hex(),
            "empreinte_lot": self.empreinte_lot.hex(),
            "horizon": self.horizon.nom(),
            "membres": self.membres,
            "quantile_bas": self.quantile_bas,
            "quantile_haut": self.quantile_haut,
            "series": series,
        })
        .to_string()
    }
}

fn incoherente(detail: impl Into<String>) -> ErreurMoteur {
    ErreurMoteur::PrevisionIncoherente {
        detail: detail.into(),
    }
}

/// Recettes nationales de l'IR (droits simples, euros par an) pour une législation : somme par territoire
/// dans l'ordre des foyers, puis somme des territoires dans l'ordre de `territoires.json` (ADR 0003-D7), comme
/// `agregat_national`.
pub fn recettes_ir(ctx: &ContextePrevision, legislation: &TableParametres) -> Result<Euros, ErreurMoteur> {
    let d = ctx.donnees();
    let leg = microsimulation::legislation(legislation)?;
    let foyers = microsimulation::foyers(&d.population, &d.territoires)
        .map_err(|e| ErreurMoteur::donnees("menages.json", e))?;
    let mut par_territoire = vec![Euros::ZERO; d.territoires.len()];
    for (i, f) in foyers.iter().enumerate() {
        let l = fis001::liquider(f, &leg);
        let ir = i64::try_from(l.ir_droits_simples)
            .map_err(|_| ErreurMoteur::calcul("FIS-001 : impôt hors des entiers 64 bits"))
            .and_then(Euros::depuis_entier)?;
        par_territoire[d.population.territoire_du_foyer(i)] += ir.fois_poids(d.population.poids_du_foyer(i));
    }
    Ok(somme_ordonnee(par_territoire))
}

/// Législation en vigueur au mois de jeu `j` (1 = départ ; `j ≤ 0` : avant le départ, législation initiale),
/// d'après l'historique public.
pub fn legislation_au_mois(ctx: &ContextePrevision, j: i64) -> Result<TableParametres, ErreurMoteur> {
    let d = ctx.donnees();
    let mut l = d.legislation.clone();
    for v in &d.historique.initiale {
        l.fixer(&v.id, v.valeur)?;
    }
    for (mois, changements) in &d.historique.changements {
        if i64::from(mois.valeur()) <= j {
            for v in changements {
                l.fixer(&v.id, v.valeur)?;
            }
        }
    }
    Ok(l)
}

/// Simule un scénario pour le membre `m` (1 à M). Fonction pure de `(ctx, m, lot, horizon)`.
///
/// - `Ans3`, `Ans10` : le lot (`Base` : aucun changement) s'applique à la législation en vigueur sur tout
///   l'horizon (B3a : la date d'effet selon la nature et le calendrier parlementaire viendra avec la file
///   parlementaire de B3b).
/// - `BilanAnnee` : lot `Historique` = législation effective mois par mois (section 16) ; lot `Base` =
///   législation initiale constante. Chaque trimestre est la moyenne de ses mois dans l'ordre (A4a, point 2),
///   les mois antérieurs au départ comptant avec la législation initiale.
pub fn prevoir_membre(
    ctx: &ContextePrevision,
    m: u16,
    lot: &Lot,
    horizon: Horizon,
) -> Result<ResultatMembre, ErreurMoteur> {
    let nb = ctx.nb_membres();
    if nb == 0 {
        return Err(incoherente(
            "aucun membre dans l'ensemble (paramètre jeu.conseillers.nb_membres absent du paquet)",
        ));
    }
    if m == 0 || usize::from(m) > nb {
        return Err(incoherente(format!("membre {m} hors de 1..{nb}")));
    }
    let d = ctx.donnees();
    let lot = lot.canonique(&d.legislation)?;
    let trimestres = ctx.trimestres(horizon);
    let mut macro_series = Vec::new();
    let valeurs = match horizon {
        Horizon::Ans3 | Horizon::Ans10 => {
            if lot.nature == NatureLot::Historique {
                return Err(incoherente(
                    "un lot Historique ne se prévoit qu'à l'horizon BilanAnnee",
                ));
            }
            let legislation = lot.appliquer_a(&d.legislation)?;
            let r = recettes_ir(ctx, &legislation)?.valeur();
            if let Some(coeur) = &d.coeur {
                let population = PopulationCoeur::depuis(&d.population, &d.territoires)
                    .map_err(|e| ErreurMoteur::donnees("menages.json", e))?;
                // Législation de chaque mois : en vigueur, plus les lois adoptées connues à leur date d'effet
                // (`base_connue` : programme daté de la validation, A4b, point 24), puis le lot.
                let par_mois = |t: TrimestreCivil| -> Result<[TableParametres; 3], ErreurMoteur> {
                    let k = |j: i64| -> Result<TableParametres, ErreurMoteur> {
                        let mut l = d.legislation.clone();
                        for a in &d.base_connue {
                            if i64::from(a.mois_effet.valeur()) <= j {
                                for v in &a.changements {
                                    l.fixer(&v.id, v.valeur)?;
                                }
                            }
                        }
                        lot.appliquer_a(&l)
                    };
                    let [a, b, c] = crate::projection::mois_de_jeu(ctx, t);
                    Ok([k(a)?, k(b)?, k(c)?])
                };
                let projection = projeter(ctx, coeur, &population, m, &trimestres, &par_mois)?;
                for (j, id) in VARIABLES_PUBLIEES.iter().enumerate() {
                    macro_series.push(SerieMembre {
                        variable: (*id).to_owned(),
                        unite: UNITE_VARIABLES.to_owned(),
                        nature: NATURE_ENSEMBLE.to_owned(),
                        valeurs: projection.iter().map(|v| v.valeurs[j].valeur()).collect(),
                    });
                }
            }
            vec![r; trimestres.len()]
        }
        Horizon::BilanAnnee => {
            let historique = match lot.nature {
                NatureLot::Historique if lot.changements.is_empty() => true,
                NatureLot::Base if lot.changements.is_empty() => false,
                _ => {
                    return Err(incoherente(
                        "l'horizon BilanAnnee n'admet que le lot Base ou le lot Historique, sans changement",
                    ));
                }
            };
            bilan(ctx, &trimestres, historique)?
        }
    };
    Ok(ResultatMembre {
        m,
        empreinte_contexte: ctx.empreinte(),
        empreinte_lot: lot.empreinte()?,
        horizon,
        trimestres,
        series: core::iter::once(SerieMembre {
            variable: VARIABLE_RECETTES_IR.to_owned(),
            unite: "euros".to_owned(),
            nature: NATURE_MECANIQUE.to_owned(),
            valeurs,
        })
        .chain(macro_series)
        .collect(),
    })
}

fn bilan(
    ctx: &ContextePrevision,
    trimestres: &[TrimestreCivil],
    historique: bool,
) -> Result<Vec<f64>, ErreurMoteur> {
    let d = ctx.donnees();
    let k = i64::from(d.mois.valeur());
    let depart = d.calendrier.depart;
    // Mémorisation par législation distincte (pure : même résultat sans elle).
    let mut memo: Vec<(TableParametres, f64)> = Vec::new();
    let mut valeur = |leg: TableParametres| -> Result<f64, ErreurMoteur> {
        if let Some((_, v)) = memo.iter().find(|(l, _)| *l == leg) {
            return Ok(*v);
        }
        let v = recettes_ir(ctx, &leg)?.valeur();
        memo.push((leg, v));
        Ok(v)
    };
    let mut sortie = Vec::with_capacity(trimestres.len());
    for t in trimestres {
        let mut termes = Vec::with_capacity(3);
        // Les trois mois civils du trimestre ; mois de jeu j relatif au départ (j ≤ 0 : avant le départ).
        for rang in 0..3u8 {
            let mois = 3 * (t.trimestre - 1) + 1 + rang;
            let j = (i64::from(t.annee) * 12 + i64::from(mois))
                - (i64::from(depart.annee) * 12 + i64::from(depart.mois))
                + 1;
            if j > k {
                continue;
            }
            debug_assert!(j < 1 || trimestre_de(mois_civil(depart, j as u32)) == *t);
            let leg = if historique {
                legislation_au_mois(ctx, j)?
            } else {
                legislation_au_mois(ctx, 0)?
            };
            termes.push(valeur(leg)?);
        }
        if termes.is_empty() {
            return Err(incoherente(format!("trimestre {t:?} sans mois simulé")));
        }
        sortie.push(somme_ordonnee(termes.iter().copied()) / termes.len() as f64);
    }
    Ok(sortie)
}

fn quantile_reglage(ctx: &ContextePrevision, id: &str) -> Result<f64, ErreurMoteur> {
    ctx.donnees()
        .reglages
        .taux(id)
        .map(|t| t.valeur())
        .map_err(|_| incoherente(format!("paramètre de jeu {id} absent du paquet")))
}

/// Agrège les résultats des membres 1 à M, dans l'ordre. Refuse un ensemble incomplet, désordonné ou mélangé
/// (autre contexte, autre lot, autre horizon) : `PrevisionIncoherente`.
pub fn agreger(
    ctx: &ContextePrevision,
    lot: &Lot,
    horizon: Horizon,
    variantes: &[ResultatMembre],
    references: &[ResultatMembre],
) -> Result<Prevision, ErreurMoteur> {
    let nb = ctx.nb_membres();
    let lot = lot.canonique(&ctx.donnees().legislation)?;
    let empreinte_lot = lot.empreinte()?;
    // La référence est toujours le lot de base (pour `BilanAnnee`, la législation initiale constante).
    let empreinte_base = Lot::base().empreinte()?;
    let trimestres = ctx.trimestres(horizon);
    for (nom, resultats, attendue) in [
        ("variante", variantes, empreinte_lot),
        ("référence", references, empreinte_base),
    ] {
        if nb == 0 || resultats.len() != nb {
            return Err(incoherente(format!(
                "{nom} : {} résultats pour {nb} membres",
                resultats.len()
            )));
        }
        for (i, r) in resultats.iter().enumerate() {
            if usize::from(r.m) != i + 1 {
                return Err(incoherente(format!("{nom} : membre {} au rang {}", r.m, i + 1)));
            }
            if r.empreinte_contexte != ctx.empreinte() || r.horizon != horizon || r.trimestres != trimestres {
                return Err(incoherente(format!(
                    "{nom} : membre {} d'un autre contexte ou horizon",
                    r.m
                )));
            }
            if r.empreinte_lot != attendue {
                return Err(incoherente(format!("{nom} : membre {} d'un autre lot", r.m)));
            }
            if r.series.len() != variantes[0].series.len() {
                return Err(incoherente(format!(
                    "{nom} : membre {} aux séries différentes",
                    r.m
                )));
            }
        }
    }
    let q_bas = quantile_reglage(ctx, QUANTILE_BAS)?;
    let q_haut = quantile_reglage(ctx, QUANTILE_HAUT)?;
    let mut series = Vec::with_capacity(variantes[0].series.len());
    for (s, modele) in variantes[0].series.iter().enumerate() {
        let mut points = Vec::with_capacity(trimestres.len());
        for (t, trimestre) in trimestres.iter().enumerate() {
            let effets: Vec<f64> = variantes
                .iter()
                .zip(references)
                .map(|(v, r)| {
                    let (sv, sr) = (&v.series[s], &r.series[s]);
                    if sv.variable != modele.variable || sr.variable != modele.variable {
                        return Err(incoherente("séries dans un ordre différent selon les membres"));
                    }
                    Ok(sv.valeurs[t] - sr.valeurs[t])
                })
                .collect::<Result<_, _>>()?;
            let niveaux: Vec<f64> = references.iter().map(|r| r.series[s].valeurs[t]).collect();
            let q = |p: f64| quantile_type7(&effets, p).ok_or_else(|| incoherente("quantile impossible"));
            let qr = |p: f64| quantile_type7(&niveaux, p).ok_or_else(|| incoherente("quantile impossible"));
            points.push(PointPrevision {
                trimestre: *trimestre,
                mediane: q(0.5)?,
                bas: q(q_bas)?,
                haut: q(q_haut)?,
                reference: NiveauxReference {
                    mediane: qr(0.5)?,
                    bas: qr(q_bas)?,
                    haut: qr(q_haut)?,
                },
            });
        }
        series.push(SeriePrevision {
            variable: modele.variable.clone(),
            unite: modele.unite.clone(),
            nature: modele.nature.clone(),
            points,
        });
    }
    Ok(Prevision {
        empreinte_contexte: ctx.empreinte(),
        empreinte_lot,
        horizon,
        membres: nb as u16,
        quantile_bas: q_bas,
        quantile_haut: q_haut,
        series,
    })
}

/// Prévision séquentielle : référence puis variante pour les membres 1 à M, dans l'ordre, puis agrégation.
pub fn prevoir_sequentiel(
    ctx: &ContextePrevision,
    lot: &Lot,
    horizon: Horizon,
) -> Result<Prevision, ErreurMoteur> {
    let (variantes, references) = membres_sequentiels(ctx, lot, horizon)?;
    agreger(ctx, lot, horizon, &variantes, &references)
}

/// Résultats séquentiels des membres 1 à M : (variantes, références).
pub fn membres_sequentiels(
    ctx: &ContextePrevision,
    lot: &Lot,
    horizon: Horizon,
) -> Result<(Vec<ResultatMembre>, Vec<ResultatMembre>), ErreurMoteur> {
    let nb = ctx.nb_membres() as u16;
    let base = Lot::base();
    let mut references = Vec::with_capacity(usize::from(nb));
    let mut variantes = Vec::with_capacity(usize::from(nb));
    for m in 1..=nb {
        references.push(prevoir_membre(ctx, m, &base, horizon)?);
        variantes.push(prevoir_membre(ctx, m, lot, horizon)?);
    }
    Ok((variantes, references))
}
