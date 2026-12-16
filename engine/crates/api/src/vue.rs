//! Lectures **publiques** de l'état (ADR 0003-A4a, point 4) : elles ne dépendent pas du monde caché.
//!
//! [`contexte_prevision`] est la **seule** fonction qui construit les entrées des conseillers : elle copie
//! les sections 1, 4, 5, 6, 8, 11, 12, 13 et 16, la partie publique de 14 et 15 et la base législative
//! connue ; de la section 2 (graine), elle ne passe que la clé dérivée des conseillers (A4b, point 8). Elle
//! **ne lit jamais** les sections 7 (`monde_cache`) ni 10 (`economie`). C'est le point de revue
//! unique. Elle prend aussi le paquet de données, public : lois marginales des paramètres incertains et
//! territoires (nécessaires à la microsimulation des membres).

use f27_conseil::contexte::DonneesContexte;
use f27_conseil::ensemble::{LoiJointe, LoiMarginale};
use f27_conseil::{ContextePrevision, Horizon};
use f27_core::calendrier::{est_mois_de_resultats, rang_dans_trimestre};
use f27_core::{CleConseillers, ErreurMoteur};
use f27_econ::parametres::{Distribution, Nature};
use serde_json::json;

use f27_conseil::sections::Publications;
use f27_conseil::{Changement, Lot, NatureLot};
use f27_core::arrondi::Arrondi;
use f27_core::canonique;
use f27_econ::coeur::variables::{UNITE_VARIABLES, VARIABLES_PUBLIEES};
use f27_econ::parametres::quantum;

use crate::donnees::{Donnees, TextePrepare};
use crate::etat::{EtapeTexte, Etat};

/// Lois marginales des paramètres incertains (`nature: monde`, distribution non `fixe`), triées par
/// identifiant : l'ensemble `P` d'A4a, point 6.
pub fn lois_marginales(donnees: &Donnees) -> Vec<LoiMarginale> {
    donnees
        .parametres()
        .iter()
        .filter(|p| p.nature == Nature::Monde && p.distribution != Distribution::Fixe)
        .map(|p| LoiMarginale {
            id: p.id.clone(),
            unite: p.centrale.unite(),
            distribution: p.distribution,
            basse: p.basse.brute(),
            centrale: p.centrale.brute(),
            haute: p.haute.brute(),
        })
        .collect()
}

/// Loi a priori jointe de `P` : lois marginales et contraintes de tirage (A6, point 1).
pub fn loi_jointe(donnees: &Donnees) -> LoiJointe {
    LoiJointe {
        lois: lois_marginales(donnees),
        contraintes: donnees.contraintes().to_vec(),
    }
}

/// Contexte de prévision de l'état (A4a, point 9).
pub fn contexte_prevision(etat: &Etat, donnees: &Donnees) -> Result<ContextePrevision, ErreurMoteur> {
    // Aucune loi adoptée avec date d'effet future tant que la procédure (B3b) n'existe pas.
    contexte_avec_base_connue(etat, donnees, Vec::new())
}

/// Contexte de prévision avec les lois adoptées connues `base_connue` (validation, A4b, point 24).
pub(crate) fn contexte_avec_base_connue(
    etat: &Etat,
    donnees: &Donnees,
    base_connue: Vec<f27_conseil::contexte::ApplicationConnue>,
) -> Result<ContextePrevision, ErreurMoteur> {
    let lois = lois_marginales(donnees);
    let theta_membres = etat
        .conseillers
        .membres
        .iter()
        .map(|z| {
            lois.iter()
                .zip(z)
                .map(|(loi, zj)| loi.theta(zj.valeur()))
                .collect::<Result<Vec<_>, _>>()
        })
        .collect::<Result<Vec<_>, _>>()?;
    ContextePrevision::nouveau(DonneesContexte {
        mois: etat.mois,
        // A4b, point 8 : la clé dérivée, jamais la graine (qui permettrait de recalculer le monde caché et
        // les chocs réels).
        cle_conseillers: CleConseillers::depuis_graine(etat.graine),
        calendrier: etat.calendrier,
        legislation: etat.legislation.clone(),
        historique: etat.historique.clone(),
        base_connue,
        reglages: etat.reglages.clone(),
        territoires: donnees.territoires().to_vec(),
        population: etat.population.clone(),
        publications: etat.publications.clone(),
        conseillers: etat.conseillers.clone(),
        lois,
        theta_membres,
        etudes_rendues: etat.etudes.rendues.clone(),
        contraintes: donnees.contraintes().to_vec(),
        coeur: donnees.coeur().cloned(),
    })
}

/// Lot préparé (A7, point 7) : un sens (`baisse` ou `hausse`) d'un texte préparé.
#[derive(Clone, Debug, PartialEq)]
pub struct LotPrepare {
    pub texte: String,
    pub sens: &'static str,
    pub lot: Lot,
}

/// Lots préparés « en vigueur ± delta », ramenés au pas de la loi, dans l'ordre d'affichage : textes par
/// `cle_ordre` et sens (`baisse`, `hausse`) croissants pour une graine paire, décroissants pour une graine
/// impaire (règle de parité de `content/textes_prepares/`). Mêmes règles dans les deux sens.
pub fn lots_prepares(etat: &Etat, donnees: &Donnees) -> Result<Vec<LotPrepare>, ErreurMoteur> {
    let mut textes: Vec<&TextePrepare> = donnees.textes_prepares().iter().collect();
    textes.sort_by(|a, b| a.cle_ordre.as_bytes().cmp(b.cle_ordre.as_bytes()));
    let mut sens = ["baisse", "hausse"];
    if etat.graine.valeur() % 2 == 1 {
        textes.reverse();
        sens.reverse();
    }
    let mut sortie = Vec::with_capacity(2 * textes.len());
    for t in textes {
        let v = etat.legislation.valeur(&t.parametre).ok_or_else(|| {
            ErreurMoteur::donnees(
                "params.json",
                format!("textes_prepares : {} absent de la législation", t.parametre),
            )
        })?;
        for s in sens {
            let brut = if s == "hausse" {
                v.brute() + t.delta
            } else {
                v.brute() - t.delta
            };
            let valeur = match quantum(v.unite()) {
                Some(q) => canonique(Arrondi::EuroLePlusProche.appliquer(brut * q as f64) as i64, q),
                None => brut,
            };
            sortie.push(LotPrepare {
                texte: t.id.clone(),
                sens: s,
                lot: Lot {
                    nature: NatureLot::TexteRectificatif,
                    changements: vec![Changement {
                        id: t.parametre.clone(),
                        valeur,
                    }],
                },
            });
        }
    }
    Ok(sortie)
}

/// Variation « depuis le lancement » (A7, point 1) : pour chaque variable publiée qui a un historique initial
/// (aucune sans `macro.json`), référence (dernière valeur de
/// l'historique initial), dernière valeur publiée en vigueur (`y⁽²⁾` sinon `y⁽¹⁾`) et leur différence.
fn depuis_lancement(p: &Publications) -> Vec<serde_json::Value> {
    VARIABLES_PUBLIEES
        .iter()
        .filter(|id| p.historique_initial.iter().any(|x| x.variable == **id))
        .map(|id| {
            let reference = p
                .historique_initial
                .iter()
                .filter(|x| x.variable == *id)
                .max_by_key(|x| x.trimestre)
                .and_then(|x| x.y2.as_ref().or(x.y1.as_ref()).map(|m| (x.trimestre, m.valeur.valeur())));
            let derniere = p
                .publiees
                .iter()
                .filter(|x| x.variable == *id)
                .max_by_key(|x| x.trimestre)
                .and_then(|x| x.y2.as_ref().or(x.y1.as_ref()).map(|m| (x.trimestre, m.valeur.valeur(), m.publie_a)));
            let variation = match (reference, derniere) {
                (Some((_, r)), Some((_, d, _))) => Some(d - r),
                _ => None,
            };
            json!({
                "id": id,
                "unite": UNITE_VARIABLES,
                "reference": reference.map(|(t, v)| json!({"valeur": v, "trimestre": {"annee": t.annee, "trimestre": t.trimestre}})),
                "derniere": derniere.map(|(t, v, m)| json!({"valeur": v, "trimestre": {"annee": t.annee, "trimestre": t.trimestre}, "mois_publication": m.valeur()})),
                "variation": variation,
            })
        })
        .collect()
}

/// Publications de la partie, chacune avec la bande prévue (`prevu`) et la position du publié en vigueur
/// (A7, point 2 ; bornes incluses dans `dans`).
fn publiees(p: &Publications) -> Vec<serde_json::Value> {
    p.publiees
        .iter()
        .map(|x| {
            let mut v = serde_json::to_value(x).unwrap_or_default();
            let bande = p
                .ecarts
                .iter()
                .find(|(id, t, _)| *id == x.variable && *t == x.trimestre);
            let valeur = x.y2.as_ref().or(x.y1.as_ref()).map(|m| m.valeur.valeur());
            let (prevu, position) = match (bande, valeur) {
                (Some((_, _, b)), Some(y)) => (
                    json!({"mediane": b.mediane.valeur(), "bas": b.bas.valeur(), "haut": b.haut.valeur()}),
                    json!(if y > b.haut.valeur() {
                        "au_dessus"
                    } else if y < b.bas.valeur() {
                        "au_dessous"
                    } else {
                        "dans"
                    }),
                ),
                _ => (serde_json::Value::Null, serde_json::Value::Null),
            };
            v["prevu"] = prevu;
            v["position"] = position;
            v
        })
        .collect()
}

/// Vue du joueur (JSON, `docs/DATA_CONTRACTS.md`) : seule entrée des robots. `banc` : le journal contient une
/// commande `FixerParametreLegal` (A4b, point 19).
pub fn vue_joueur_json(
    etat: &Etat,
    donnees: &Donnees,
    agregat_national: serde_json::Value,
    terminee: bool,
    banc: bool,
) -> String {
    let k = etat.mois.valeur();
    let d = etat.calendrier.mois_de_l_indice(k);
    let t = etat.calendrier.trimestre_de_l_indice(k);
    let legislation: Vec<serde_json::Value> = etat
        .legislation
        .entrees()
        .iter()
        .map(|e| json!({"id": e.id, "unite": e.valeur.unite().nom(), "valeur": e.valeur.brute()}))
        .collect();
    let textes: Vec<serde_json::Value> = etat
        .parlement
        .textes
        .iter()
        .map(|x| {
            json!({
                "numero": x.numero,
                "lot": serde_json::to_value(&x.lot).unwrap_or_default(),
                "etape": match x.etape { EtapeTexte::Depose => "Depose" },
                "depose_a": x.depose_a.valeur(),
            })
        })
        .collect();
    let occupe = |v: &[crate::etat::Occupation]| -> i64 { v.iter().map(|o| o.points).sum() };
    // A4b, point 19 : seuls les leviers exposés ; un levier fermé est absent. Sans clé `leviers` dans le paquet :
    // `null` (aucune liste, aucun filtre, comportement du J0) ; `[]` : tous les leviers sont fermés.
    let leviers: Option<Vec<serde_json::Value>> = donnees.leviers().map(|l| {
        l.iter()
            .filter(|l| l.expose)
            .map(|l| json!({"id": l.id, "parametres": l.parametres, "etiquette": l.etiquette}))
            .collect()
    });
    let textes_prepares: Vec<serde_json::Value> = lots_prepares(etat, donnees)
        .unwrap_or_default()
        .iter()
        .map(|l| json!({"texte": l.texte, "sens": l.sens, "lot": serde_json::to_value(&l.lot).unwrap_or_default()}))
        .collect();
    json!({
        "mois": k,
        "date": {"annee": d.annee, "mois": d.mois},
        "trimestre": {"annee": t.annee, "trimestre": t.trimestre},
        "rang_dans_trimestre": rang_dans_trimestre(d),
        "mois_de_resultats": est_mois_de_resultats(d),
        "graine": etat.graine.texte(),
        "terminee": terminee,
        "legislation": legislation,
        "ressources": {
            "capital_politique": etat.ressources.capital_politique.valeur(),
            "capacite_administrative": occupe(&etat.ressources.capacite),
            "places_ordre_du_jour": occupe(&etat.ressources.places),
        },
        "parlement": {"textes": textes},
        "etudes": {
            "en_cours": etat.etudes.en_cours.iter().map(|e| json!({
                "question": e.question, "rang": e.rang,
                "mois_lancement": e.mois_lancement.valeur(), "mois_rendu": e.mois_rendu.valeur(),
            })).collect::<Vec<_>>(),
            "rendues": etat.etudes.rendues.iter().map(|e| json!({
                "question": e.question, "rang": e.rang, "mois_rendu": e.mois_rendu.valeur(),
                "signal": e.signal.iter().map(|(id, s)| json!({"id": id, "valeur": s.valeur()})).collect::<Vec<_>>(),
                "precision": e.precision.valeur(),
            })).collect::<Vec<_>>(),
        },
        "publications": {
            "historique_initial": serde_json::to_value(&etat.publications.historique_initial).unwrap_or_default(),
            "publiees": publiees(&etat.publications),
            "provisoires": serde_json::to_value(&etat.publications.provisoires).unwrap_or_default(),
            "depuis_lancement": depuis_lancement(&etat.publications),
        },
        "conseillers": {"membres": etat.conseillers.nb_membres(), "revision": etat.conseillers.revision},
        "agregat_national": agregat_national,
        "leviers": leviers,
        "banc": banc,
        "textes_prepares": textes_prepares,
    })
    .to_string()
}

/// Prévisions à préparer, dans l'ordre (A4a, point 9 ; A7, point 7) : base `Ans3`, puis aux indices 0 et 1 les
/// lots préparés (ordre d'affichage), options des cartes de décret affichées et demandes de groupe (phase D),
/// puis base `Ans10`.
pub fn previsions_a_preparer(etat: &Etat, donnees: &Donnees) -> Vec<(Lot, Horizon)> {
    let mut v = vec![(Lot::base(), Horizon::Ans3)];
    if etat.mois.valeur() <= 1 {
        for l in lots_prepares(etat, donnees).unwrap_or_default() {
            v.push((l.lot, Horizon::Ans3));
        }
    }
    v.push((Lot::base(), Horizon::Ans10));
    v
}
