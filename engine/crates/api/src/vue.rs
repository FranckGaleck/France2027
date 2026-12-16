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

use crate::donnees::Donnees;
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
        // Aucune loi adoptée avec date d'effet future tant que la procédure (B3b) n'existe pas.
        base_connue: Vec::new(),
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

/// Vue du joueur (JSON, `docs/DATA_CONTRACTS.md`) : seule entrée des robots.
pub fn vue_joueur_json(etat: &Etat, agregat_national: serde_json::Value, terminee: bool) -> String {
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
            "publiees": serde_json::to_value(&etat.publications.publiees).unwrap_or_default(),
            "provisoires": serde_json::to_value(&etat.publications.provisoires).unwrap_or_default(),
        },
        "conseillers": {"membres": etat.conseillers.nb_membres(), "revision": etat.conseillers.revision},
        "agregat_national": agregat_national,
    })
    .to_string()
}

/// Prévisions à préparer, dans l'ordre (A4a, point 9) : base `Ans3`, options des cartes de décret affichées
/// et demandes de groupe (phase D, aucune en B3a), puis base `Ans10`.
pub fn previsions_a_preparer(_etat: &Etat) -> Vec<(f27_conseil::Lot, Horizon)> {
    vec![
        (f27_conseil::Lot::base(), Horizon::Ans3),
        (f27_conseil::Lot::base(), Horizon::Ans10),
    ]
}
