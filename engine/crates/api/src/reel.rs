//! Monde caché et économie réelle (ADR 0003-A4a, points 4, 6 et 13) : **seul module** qui lit les sections 7
//! (`monde_cache`) et 10 (`economie`) de l'état. Liste fermée de ses lecteurs (JEU-001, règle d'aveuglement) :
//! le pas réel de l'économie, le signal des études, la publication, la révélation après `Terminer` et l'écart
//! réel au statu quo après `Terminer`. Les champs sont privés au module ; leur `Debug` ne montre rien.

use core::fmt;

use f27_conseil::ensemble::{LoiJointe, LoiMarginale, thetas};
use f27_core::flux::MONDE;
use f27_core::math::phi;
use f27_core::numerique::ESSAIS_MAX_CONTRAINTES;
use f27_core::unites::Ratio;
use f27_core::{Cle, ErreurMoteur, Graine, tirage_indexe};
use f27_econ::contraintes::tirer_sous_contraintes_plafond;
use f27_econ::parametres::Valeur;
use serde::{Deserialize, Serialize};
use serde_json::json;

use f27_conseil::sections::{Millesime, Publication, Publications};
use f27_core::calendrier::{TrimestreCivil, rang_dans_trimestre, trimestre_de};
use f27_core::flux::CHOCS;
use f27_core::unites::Mois;
use f27_econ::coeur::finances::FinancesNonBranchees;
use f27_econ::coeur::parametres::ids;
use f27_econ::coeur::trimestre::productivite_suivante;
use f27_econ::coeur::variables::{VARIABLES_PUBLIEES, VariablesPubliees, croissance_annuelle, publiees};
use f27_econ::coeur::{
    Cadre, ChocsTrimestre, DonneesMacro, EntreesTrimestre, EtatMacro, ParametresCoeur, trimestre,
};
use f27_econ::parametres::TableParametres;

use crate::donnees::Donnees;
use crate::etat::Etat;

/// Section 7 : `ids`, `z*` et `θ*` des paramètres `monde` tirés (A4a, point 6).
#[derive(Clone, PartialEq, Default, Serialize, Deserialize)]
pub struct MondeCache {
    ids: Vec<String>,
    z: Vec<Ratio>,
    theta: Vec<Valeur>,
}

impl fmt::Debug for MondeCache {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(
            f,
            "MondeCache {{ {} paramètre(s), contenu masqué }}",
            self.ids.len()
        )
    }
}

/// Section 10 : économie réelle non publiée (B3 : liste vide ; A4b, point 14 : contenu macro, en fin).
#[derive(Clone, PartialEq, Default, Serialize, Deserialize)]
pub struct EconomieReelle {
    valeurs: Vec<(String, Ratio)>,
    /// `EtatMacro` réel du dernier trimestre simulé (`None` sans cœur macro).
    etat: Option<EtatMacro>,
    /// `y*` réels de chaque trimestre simulé : servent à `y⁽²⁾`, à la révélation et à l'écart au statu quo.
    trimestres: Vec<(TrimestreCivil, VariablesPubliees)>,
    /// `ln A_{t−2}`, `ln A_{t−1}`, `ln A_t` du monde réel (A8, point 1 : hors d'`EtatMacro`).
    ln_productivite: Vec<Ratio>,
    /// Législations des mois déjà simulés du trimestre en cours.
    legislations: Vec<TableParametres>,
}

impl fmt::Debug for EconomieReelle {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "EconomieReelle {{ contenu masqué }}")
    }
}

/// Tire le monde caché à la création : `ε_j = N(Epsilon{id_j})` (flux `monde`, tirage indexé),
/// `z* = L ε` avec `L Lᵀ = C` (`C = I` tant qu'A4b n'a pas fixé les corrélations, donc `z* = ε`), puis
/// `θ*_j = F_j⁻¹(Φ(z*_j))`. Sous les contraintes de tirage (A6, point 1) : si l'essai 0 en viole une, essais
/// `k = 1 … 63` avec `ε_j = N(EpsilonEssai{k, id_j})` pour tous les `j`, puis repli sur les centrales.
pub(crate) fn tirer_monde_cache(graine: Graine, loi: &LoiJointe) -> Result<MondeCache, ErreurMoteur> {
    tirer_monde_cache_plafond(graine, loi, ESSAIS_MAX_CONTRAINTES)
}

/// [`tirer_monde_cache`] avec un plafond d'essais donné (tests du repli).
pub(crate) fn tirer_monde_cache_plafond(
    graine: Graine,
    loi: &LoiJointe,
    plafond: u8,
) -> Result<MondeCache, ErreurMoteur> {
    let ids: Vec<String> = loi.lois.iter().map(|l| l.id.clone()).collect();
    let essai = |k: u8| -> Result<(Vec<f64>, Vec<f64>), ErreurMoteur> {
        let z: Vec<f64> = loi
            .lois
            .iter()
            .map(|l| {
                let cle = if k == 0 {
                    Cle::Epsilon {
                        parametre: l.id.clone(),
                    }
                } else {
                    Cle::EpsilonEssai {
                        essai: k,
                        parametre: l.id.clone(),
                    }
                };
                tirage_indexe(graine, MONDE, &cle).normale()
            })
            .collect();
        let theta = thetas(&loi.lois, &z)?;
        Ok((z, theta))
    };
    let z = match tirer_sous_contraintes_plafond(plafond, &ids, &loi.contraintes, essai)? {
        Some(z) => z,
        None => loi
            .lois
            .iter()
            .map(LoiMarginale::z_centrale)
            .collect::<Result<_, _>>()?,
    };
    let mut m = MondeCache::default();
    for (l, z) in loi.lois.iter().zip(z) {
        m.ids.push(l.id.clone());
        m.z.push(Ratio::depuis_reel(z)?);
        m.theta.push(l.theta(z)?);
    }
    Ok(m)
}

/// Économie réelle de départ : `economie.etat = macro.json.etat_depart` (A4b, point 12), `ln A_{t0} = 0`.
pub(crate) fn economie_initiale(donnees: &Donnees) -> EconomieReelle {
    match donnees.coeur() {
        None => EconomieReelle::default(),
        Some(d) => EconomieReelle {
            valeurs: Vec::new(),
            etat: Some(d.etat_depart.clone()),
            trimestres: Vec::new(),
            ln_productivite: vec![Ratio::ZERO; 3],
            legislations: Vec::new(),
        },
    }
}

/// Paramètres du cœur du monde réel : `θ*` pour les paramètres tirés, réglages pour les paramètres `fixe`.
fn parametres_reels(etat: &Etat) -> Result<ParametresCoeur, ErreurMoteur> {
    ParametresCoeur::depuis(|id| {
        if let Some(j) = etat.monde_cache.ids.iter().position(|x| x == id) {
            return Ok(etat.monde_cache.theta[j].brute());
        }
        etat.reglages.valeur(id).map(|v| v.brute()).ok_or_else(|| {
            ErreurMoteur::calcul(format!("paramètre du cœur {id} absent du monde et des réglages"))
        })
    })
}

/// Chocs réels de `t` : `N(Choc{t, type})` sur le flux `chocs`, multipliés par les écarts-types du monde.
fn chocs_reels(graine: Graine, t: TrimestreCivil, p: &ParametresCoeur) -> ChocsTrimestre {
    let n = |type_choc: &str| {
        tirage_indexe(
            graine,
            CHOCS,
            &Cle::Choc {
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

/// Croissance trimestrielle du PIB publiée en `s` dans la série réelle : `y*` après le départ, historique
/// initial avant.
fn croissance_reelle(etat: &Etat, d: &DonneesMacro, s: TrimestreCivil) -> Result<Ratio, ErreurMoteur> {
    if let Some((_, v)) = etat.economie.trimestres.iter().find(|(t, _)| *t == s) {
        return Ok(v.valeurs[0]);
    }
    d.historique
        .iter()
        .find(|p| p.t == s)
        .map(|p| p.valeurs[0])
        .ok_or_else(|| ErreurMoteur::calcul(format!("croissance du PIB de {s:?} introuvable")))
}

/// Étapes réelles du pas mensuel (A4a, point 8, étapes 4 à 7) : au 3e mois du trimestre `t`, trimestre réel
/// `y*_t = trimestre(θ*, chocs réels, législations des trois mois, état réel)`, puis publication de `y⁽¹⁾_t`
/// (= `y*_t` tant que `jeu.publication.revisions_actives` vaut 0) et de `y⁽²⁾_{t−1} = y*_{t−1}`, et recalage de
/// l'état publié de départ. Sans cœur macro, rien ne change.
pub(crate) fn pas_reel(etat: &mut Etat, donnees: &Donnees) -> Result<(), ErreurMoteur> {
    let (Some(d), Some(population)) = (donnees.coeur(), donnees.population_coeur()) else {
        return Ok(());
    };
    let k = etat.mois.valeur();
    let mois = etat.calendrier.mois_de_l_indice(k);
    let t = trimestre_de(mois);
    etat.economie.legislations.push(etat.legislation.clone());
    if rang_dans_trimestre(mois) != 3 {
        return Ok(());
    }
    // Un départ en cours de trimestre complète les premiers mois par la première législation connue.
    let mut l = core::mem::take(&mut etat.economie.legislations);
    while l.len() < 3 {
        l.insert(0, l[0].clone());
    }
    let p = parametres_reels(etat)?;
    let chocs = chocs_reels(etat.graine, t, &p);
    let precedent = etat
        .economie
        .etat
        .clone()
        .ok_or_else(|| ErreurMoteur::calcul("économie réelle sans état macro"))?;
    let la: Vec<f64> = etat.economie.ln_productivite.iter().map(|x| x.valeur()).collect();
    let ln_a = [la[1], la[2], productivite_suivante(&p, la[2], &chocs)];
    let finances = FinancesNonBranchees { donnees: d };
    let cadre = Cadre {
        donnees: d,
        finances: &finances,
        impots: population,
        baremes: None,
    };
    let entrees = EntreesTrimestre {
        t,
        legislations: [&l[0], &l[1], &l[2]],
        instabilite: [Ratio::ZERO; 3],
    };
    let (nouvel, comptes) = trimestre(&p, &precedent, &entrees, &chocs, ln_a, &cadre)?;
    let g4 = [
        croissance_reelle(etat, d, t.precedent().precedent().precedent())?,
        croissance_reelle(etat, d, t.precedent().precedent())?,
        croissance_reelle(etat, d, t.precedent())?,
        comptes.variables[0],
    ];
    let y = publiees(comptes.variables, g4)?;
    let e = &mut etat.economie;
    e.ln_productivite = ln_a
        .iter()
        .map(|x| Ratio::nouveau(*x))
        .collect::<Result<_, _>>()?;
    e.etat = Some(nouvel.clone());
    let y_precedent = e.trimestres.last().cloned();
    e.trimestres.push((t, y.clone()));
    // 6. Publication : y⁽¹⁾_t, puis y⁽²⁾_{t−1} = y*_{t−1}.
    let publie_a = Mois(k + 1);
    for (j, id) in VARIABLES_PUBLIEES.iter().enumerate() {
        etat.publications.publiees.push(Publication {
            variable: (*id).to_owned(),
            trimestre: t,
            y1: Some(Millesime {
                valeur: y.valeurs[j],
                publie_a,
            }),
            y2: None,
        });
    }
    if let Some((tp, yp)) = y_precedent {
        for (j, id) in VARIABLES_PUBLIEES.iter().enumerate() {
            if let Some(pubp) = etat
                .publications
                .publiees
                .iter_mut()
                .find(|x| x.trimestre == tp && x.variable == *id)
            {
                pubp.y2 = Some(Millesime {
                    valeur: yp.valeurs[j],
                    publie_a,
                });
            }
        }
    }
    // 7. Recalage : l'état publié de départ des conseillers devient celui de t.
    etat.publications.etat_publie_depart = Some((t, nouvel));
    Ok(())
}

/// Publications de l'indice 0 : historique initial de `macro.json` (`y⁽¹⁾ = y⁽²⁾`, non révisé), avec
/// `pib.croissance_annuelle` pour chaque trimestre précédé de trois autres, et état publié de départ.
pub(crate) fn publications_initiales(donnees: &Donnees) -> Result<Publications, ErreurMoteur> {
    let Some(d) = donnees.coeur() else {
        return Ok(Publications::default());
    };
    let mut historique_initial = Vec::new();
    for (i, p) in d.historique.iter().enumerate() {
        let mut valeurs: Vec<Ratio> = p.valeurs.to_vec();
        if i >= 3 {
            let g = [
                d.historique[i - 3].valeurs[0],
                d.historique[i - 2].valeurs[0],
                d.historique[i - 1].valeurs[0],
                p.valeurs[0],
            ];
            valeurs.push(croissance_annuelle(g)?);
        }
        for (j, v) in valeurs.iter().enumerate() {
            let m = Millesime {
                valeur: *v,
                publie_a: Mois(0),
            };
            historique_initial.push(Publication {
                variable: VARIABLES_PUBLIEES[j].to_owned(),
                trimestre: p.t,
                y1: Some(m.clone()),
                y2: Some(m),
            });
        }
    }
    Ok(Publications {
        historique_initial,
        publiees: Vec::new(),
        provisoires: Vec::new(),
        etat_publie_depart: Some((d.t0, d.etat_depart.clone())),
        ecarts: Vec::new(),
    })
}

/// Révélation après `Terminer` (A4a, point 13) : `θ*` et la position de chaque `z*_j` dans la loi
/// marginale courante des conseillers, `Φ((z*_j − μ_j) / √Σ_jj)`. JSON.
pub(crate) fn revelation_json(etat: &Etat) -> String {
    let c = &etat.conseillers;
    let parametres: Vec<serde_json::Value> = etat
        .monde_cache
        .ids
        .iter()
        .enumerate()
        .map(|(j, id)| {
            let position = c.ids.iter().position(|x| x == id).map(|k| {
                let mu = c.mu[k].valeur();
                let var = c.sigma[f27_core::algebre::indice(k, k)].valeur();
                phi((etat.monde_cache.z[j].valeur() - mu) / var.sqrt())
            });
            json!({
                "id": id,
                "unite": etat.monde_cache.theta[j].unite().nom(),
                "theta": etat.monde_cache.theta[j].brute(),
                "z": etat.monde_cache.z[j].valeur(),
                "quantile_dans_loi_des_conseillers": position,
            })
        })
        .collect();
    json!({"parametres": parametres, "erreurs_de_prevision": []}).to_string()
}

/// Accès de test (A4a, point 4) : jamais dans la liaison WASM. Réservé aux tests et à l'analyse après partie.
#[cfg(any(test, feature = "acces-test"))]
pub mod test {
    use super::*;

    /// Remplace `z*` (et `θ*`, qui s'en déduit) ; `z` dans l'ordre des identifiants du monde caché.
    pub fn remplacer_monde_cache(
        etat: &mut Etat,
        lois: &[LoiMarginale],
        z: &[f64],
    ) -> Result<(), ErreurMoteur> {
        if z.len() != etat.monde_cache.ids.len() || lois.len() != z.len() {
            return Err(ErreurMoteur::calcul(
                "remplacer_monde_cache : longueurs différentes",
            ));
        }
        for (j, (x, loi)) in z.iter().zip(lois).enumerate() {
            etat.monde_cache.z[j] = Ratio::depuis_reel(*x)?;
            etat.monde_cache.theta[j] = loi.theta(*x)?;
        }
        Ok(())
    }

    /// Remplace les valeurs de l'économie réelle.
    pub fn remplacer_economie(etat: &mut Etat, valeurs: &[(String, f64)]) -> Result<(), ErreurMoteur> {
        etat.economie.valeurs = valeurs
            .iter()
            .map(|(n, v)| Ok((n.clone(), Ratio::depuis_reel(*v)?)))
            .collect::<Result<_, ErreurMoteur>>()?;
        Ok(())
    }

    /// Lecture du monde caché : `(ids, z*, θ*)` en JSON.
    pub fn monde_cache_json(etat: &Etat) -> String {
        json!({
            "ids": etat.monde_cache.ids,
            "z": etat.monde_cache.z.iter().map(|x| x.valeur()).collect::<Vec<_>>(),
            "theta": etat.monde_cache.theta.iter().map(Valeur::brute).collect::<Vec<_>>(),
        })
        .to_string()
    }

    /// `z*` dans l'ordre des identifiants.
    pub fn z(etat: &Etat) -> Vec<f64> {
        etat.monde_cache.z.iter().map(|x| x.valeur()).collect()
    }
}

/// Tirage conditionné du monde caché (ADR 0003-A6, points 1 et 6).
#[cfg(test)]
mod tests_contraintes {
    use super::*;
    use f27_econ::contraintes::{Contrainte, Relation, respecte};
    use f27_econ::parametres::{Distribution, Unite};

    /// La paire de TRA-001 (R1) aux lois du registre, et un troisième paramètre libre.
    pub(crate) fn loi_r1(avec_contrainte: bool) -> LoiJointe {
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
            contraintes: if avec_contrainte {
                vec![Contrainte {
                    id: "tra001.r1.ordre_elasticites_emploi".to_owned(),
                    a: "travail.cout.elasticite_emploi_bas_salaires".to_owned(),
                    relation: Relation::SuperieurOuEgal,
                    b: "travail.cout.elasticite_emploi_hauts_salaires".to_owned(),
                }]
            } else {
                Vec::new()
            },
        }
    }

    fn bruts(m: &MondeCache) -> Vec<f64> {
        m.theta.iter().map(|v| v.brute()).collect()
    }

    #[test]
    fn essai_zero_neutre_et_contraintes_tenues() {
        let (libre, contrainte) = (loi_r1(false), loi_r1(true));
        let mut rejets = 0;
        for g in 0..1_000u64 {
            let graine = Graine::depuis_u64(g).unwrap();
            let a = tirer_monde_cache(graine, &libre).unwrap();
            let b = tirer_monde_cache(graine, &contrainte).unwrap();
            assert!(
                respecte(&b.ids, &bruts(&b), &contrainte.contraintes),
                "graine {g}"
            );
            if respecte(&a.ids, &bruts(&a), &contrainte.contraintes) {
                // Essai 0 accepté : identique au bit près au tirage sans contrainte.
                assert_eq!(a, b, "graine {g}");
            } else {
                rejets += 1;
                assert_ne!(a.z, b.z);
            }
        }
        assert!(rejets > 0, "aucun rejet sur 1 000 graines");
    }

    #[test]
    fn taux_de_rejet_de_l_essai_zero() {
        // 100 000 tirages de l'essai 0 (clés `Epsilon`) : 1,7 % de rejets attendus (A6, point 1).
        let loi = loi_r1(true);
        let mut rejets = 0u32;
        let n = 100_000u64;
        for g in 0..n {
            let a = tirer_monde_cache_plafond(Graine::depuis_u64(g).unwrap(), &loi_r1(false), 1).unwrap();
            if !respecte(&a.ids, &bruts(&a), &loi.contraintes) {
                rejets += 1;
            }
        }
        let taux = f64::from(rejets) / n as f64;
        assert!((0.015..=0.019).contains(&taux), "taux de rejet {taux}");
    }

    #[test]
    fn repli_sur_les_centrales() {
        let loi = loi_r1(true);
        let m = tirer_monde_cache_plafond(Graine::depuis_u64(7).unwrap(), &loi, 0).unwrap();
        for (t, l) in bruts(&m).iter().zip(&loi.lois) {
            assert!(
                (t - l.centrale).abs() < 1e-12,
                "{} : {t} au lieu de {}",
                l.id,
                l.centrale
            );
        }
        // Le repli ne dépend pas de la graine.
        assert_eq!(
            m,
            tirer_monde_cache_plafond(Graine::depuis_u64(8).unwrap(), &loi, 0).unwrap()
        );
    }
}
