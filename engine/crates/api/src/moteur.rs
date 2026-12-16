//! Fonction de transition (ADR 0003, D10 ; A4a, point 8) : `état suivant = f(état, commandes, paramètres,
//! graine)`.

use f27_conseil::contexte::ValeurLegale;
use f27_conseil::ensemble::conseillers_initiaux;
use f27_core::calendrier::{
    Calendrier, INDICE_BILAN, INDICE_FIN, MoisCivil, rang_dans_trimestre, trimestre_de,
};
use f27_core::unites::Mois;
use f27_core::{CleConseillers, ErreurMoteur, FluxAleatoires, Graine, MotifRefus, Refus};
use f27_econ::coeur::variables::VARIABLES_PUBLIEES;
use f27_econ::parametres::Distribution;

use crate::commande::{Commande, CommandeValidee};
use crate::donnees::Donnees;
use crate::etat::{
    Arbres, Crises, Decrets, EtapeTexte, Etat, Historique, Lancement, Occupation, Opinion, Parlement,
    Ressources, Sorties, Texte,
};
use crate::fis001;
use crate::parametres::{EntreeParametre, Nature, TableParametres};
use crate::reel;
use crate::vue::loi_jointe;

/// Paramètres de jeu de la date de départ (A4a, point 1).
pub const DEPART_ANNEE: &str = "jeu.calendrier.depart_annee";
/// Paramètres de jeu de la date de départ (A4a, point 1).
pub const DEPART_MOIS: &str = "jeu.calendrier.depart_mois";
/// Nombre de membres de l'ensemble (JEU-001).
pub const NB_MEMBRES: &str = "jeu.conseillers.nb_membres";
/// Délai de publication en trimestres : 1 et seulement 1 au J1 (A4a, point 1).
pub const DELAI_TRIMESTRES: &str = "jeu.publication.delai_trimestres";

/// Indice du bilan (A4b, point 5).
pub const INDICE_BILAN_ID: &str = "jeu.calendrier.indice_bilan";
/// Indice de fin (A4b, point 5).
pub const INDICE_FIN_ID: &str = "jeu.calendrier.indice_fin";

/// Indices du bilan et de la fin (A4b, point 5) : lus dans `jeu.calendrier.indice_bilan` et `indice_fin` quand le
/// paquet les porte, avec le contrôle `0 < indice_bilan ≤ indice_fin` ; sinon, écart toléré jusqu'à leur
/// inscription dans `params/jeu/` (point 5) : valeurs de `f27_core::calendrier` (12 et 36).
pub fn indices_calendrier(reglages: &TableParametres) -> Result<(u32, u32), ErreurMoteur> {
    let lire = |id: &str, defaut: u32| -> Result<i64, ErreurMoteur> {
        match reglages.entier(id) {
            Ok(v) => Ok(v.valeur()),
            Err(ErreurMoteur::ParametreInconnu { .. }) => Ok(i64::from(defaut)),
            Err(e) => Err(e),
        }
    };
    let bilan = lire(INDICE_BILAN_ID, INDICE_BILAN)?;
    let fin = lire(INDICE_FIN_ID, INDICE_FIN)?;
    if bilan <= 0 || bilan > fin || fin > i64::from(u32::MAX) {
        return Err(ErreurMoteur::donnees(
            "params.json",
            format!("indices du calendrier : 0 < indice_bilan ({bilan}) ≤ indice_fin ({fin}) attendu"),
        ));
    }
    Ok((bilan as u32, fin as u32))
}

fn requis(reglages: &TableParametres, id: &str) -> Result<i64, ErreurMoteur> {
    match reglages.entier(id) {
        Ok(v) => Ok(v.valeur()),
        Err(ErreurMoteur::ParametreInconnu { .. }) => Err(ErreurMoteur::donnees(
            "params.json",
            format!("paramètre de jeu {id} absent (unité entier, ADR 0003-A4a point 1)"),
        )),
        Err(e) => Err(e),
    }
}

/// Calendrier lu dans les réglages : `jeu.calendrier.depart_annee` (2000 à 2100) et `depart_mois` (1 à 12).
pub fn calendrier(reglages: &TableParametres) -> Result<Calendrier, ErreurMoteur> {
    let annee = requis(reglages, DEPART_ANNEE)?;
    let mois = requis(reglages, DEPART_MOIS)?;
    Ok(Calendrier {
        depart: MoisCivil::nouveau(annee, mois)?,
    })
}

/// État à l'indice 0 : législation à sa valeur légale, réglages (nature `jeu`, et `monde` à distribution
/// fixe), calendrier, monde caché tiré par la graine (tirages indexés), conseillers au lancement, population
/// copiée du paquet, sorties du mois calculées, historique initial.
pub fn etat_initial(donnees: &Donnees, graine: Graine) -> Result<Etat, ErreurMoteur> {
    let mut legislation = Vec::new();
    let mut reglages = Vec::new();
    for p in donnees.parametres() {
        let e = EntreeParametre {
            id: p.id.clone(),
            valeur: p.centrale,
        };
        match (p.nature, p.distribution) {
            (Nature::Legal, _) => legislation.push(e),
            (Nature::Jeu, _) | (Nature::Monde, Distribution::Fixe) => reglages.push(e),
            (Nature::Monde, _) => {}
        }
    }
    let legislation = TableParametres::nouvelle(legislation);
    let reglages = TableParametres::nouvelle(reglages);
    let calendrier = calendrier(&reglages)?;
    indices_calendrier(&reglages)?;
    if let Ok(d) = reglages.entier(DELAI_TRIMESTRES)
        && d.valeur() != 1
    {
        return Err(ErreurMoteur::donnees(
            "params.json",
            format!(
                "{DELAI_TRIMESTRES} vaut {} ; seule la valeur 1 est admise au J1",
                d.valeur()
            ),
        ));
    }
    let nb_membres = match reglages.entier(NB_MEMBRES) {
        Ok(v) if (0..=i64::from(u16::MAX)).contains(&v.valeur()) => v.valeur() as usize,
        Ok(v) => {
            return Err(ErreurMoteur::donnees(
                "params.json",
                format!("{NB_MEMBRES} = {} hors de 0 à 65535", v.valeur()),
            ));
        }
        // JEU-001 n'est pas encore validée : sans ce paramètre, l'ensemble est vide et les prévisions
        // sont refusées (`PrevisionIncoherente`), sans valeur de repli.
        Err(ErreurMoteur::ParametreInconnu { .. }) => 0,
        Err(e) => return Err(e),
    };
    let loi = loi_jointe(donnees);
    let ids: Vec<String> = loi.lois.iter().map(|l| l.id.clone()).collect();
    let historique = Historique {
        changements: Vec::new(),
        initiale: Etat::valeurs_legales(&legislation),
    };
    let mut etat = Etat {
        mois: Mois(0),
        graine,
        flux: FluxAleatoires::depuis_graine(graine),
        legislation,
        reglages,
        calendrier,
        monde_cache: reel::tirer_monde_cache(graine, &loi)?,
        population: donnees.population().clone(),
        sorties: Sorties::default(),
        economie: reel::economie_initiale(donnees),
        publications: reel::publications_initiales(donnees)?,
        conseillers: conseillers_initiaux(&CleConseillers::depuis_graine(graine), ids, nb_membres, &loi)?,
        etudes: Default::default(),
        ressources: Ressources::default(),
        parlement: Parlement::default(),
        historique,
        opinion: Opinion::default(),
        arbres: Arbres::default(),
        decrets: Decrets::default(),
        crises: Crises::default(),
        lancement: Lancement::default(),
    };
    etat.sorties = calculer_sorties(&etat, donnees)?;
    Ok(etat)
}

/// Identifiant connu du paquet hors législation (réglages ou monde caché) : `PARAMETRE_NON_LEGAL` au J0.
pub(crate) fn connu_hors_legislation(etat: &Etat, id: &str) -> bool {
    etat.reglages.valeur(id).is_some() || etat.conseillers.ids.iter().any(|x| x == id)
}

/// Pas mensuel `k → k + 1`, pur, dans l'ordre d'A4a, point 8. Étapes sans fiche validée : vides en B3a.
pub fn pas_mensuel(
    etat: &Etat,
    commandes: &[CommandeValidee],
    donnees: &Donnees,
) -> Result<Etat, ErreurMoteur> {
    // 1. Partie terminée ; à l'indice de fin, le mois suivant n'est jamais simulé (A4b, point 9).
    if commandes.iter().any(|c| c.commande == Commande::Terminer) {
        return Err(ErreurMoteur::PartieTerminee);
    }
    let (_, indice_fin) = indices_calendrier(&etat.reglages)?;
    if etat.mois.valeur() >= indice_fin {
        let mut r = Refus::nouveau(
            MotifRefus::HorsCalendrier,
            format!("indice de fin ({indice_fin}) atteint : le mois suivant n'est pas simulé"),
        );
        r.contrainte = Some("calendrier.fin".to_owned());
        return Err(ErreurMoteur::refus(r));
    }
    let mut suivant = etat.clone();
    let k = etat.mois;
    let k1 = k.suivant();
    // 2. Commandes validées, dans l'ordre du journal : débit exact des prix, dépôts, études, effets immédiats.
    for c in commandes {
        debiter(&mut suivant, c, k)?;
        match &c.commande {
            Commande::FixerParametreLegal { id, valeur } => {
                Commande::valider_banc(id, *valeur, &suivant.legislation, |x| {
                    connu_hors_legislation(etat, x)
                })?;
                suivant.legislation.fixer(id, *valeur)?;
            }
            Commande::Deposer { lot } => {
                let numero = suivant.parlement.textes.len() as u32 + 1;
                suivant.parlement.textes.push(Texte {
                    numero,
                    lot: lot.clone(),
                    etape: EtapeTexte::Depose,
                    depose_a: k,
                });
            }
            Commande::LancerEtude { question } => {
                // Aucune question n'est encore définie (liste au format d'A4b) : `appliquer` l'a refusée.
                let mut r = Refus::nouveau(
                    MotifRefus::QuestionInconnue,
                    format!("question inconnue : {question}"),
                );
                r.question = Some(question.clone());
                return Err(ErreurMoteur::refus(r));
            }
            Commande::Terminer => unreachable!("refusé à l'étape 1"),
        }
    }
    // `Partie::appliquer` a déjà refusé toute commande incohérente (législation projetée, A1) ; ce contrôle
    // protège les appels directs de cette fonction publique.
    verifier_legislation(&suivant.legislation)?;
    // 3. Calendrier et Parlement : procédure (B3b) ; changements en vigueur inscrits dans l'historique.
    let changements: Vec<ValeurLegale> = suivant
        .legislation
        .entrees()
        .iter()
        .zip(etat.legislation.entrees())
        .filter(|(n, a)| n.valeur != a.valeur)
        .map(|(n, _)| ValeurLegale {
            id: n.id.clone(),
            valeur: n.valeur.brute(),
        })
        .collect();
    if !changements.is_empty() {
        suivant.historique.changements.push((k1, changements));
    }
    // 4. Mois réel : sorties de FIS-001 pour la législation du mois.
    suivant.sorties = calculer_sorties(&suivant, donnees)?;
    // 5 à 7. Trimestre réel, publication et recalage de l'état publié (MAC-001, TRA-001 ; A4a, point 8).
    // Étape 5 (côté conseillers) : avant la publication et le recalage, chaque membre projette le trimestre qui
    // se clôt depuis l'état publié de départ ; la bande est rangée à la publication (A7, point 2).
    let mois_simule = suivant.calendrier.mois_de_l_indice(k.valeur());
    let bandes = if donnees.coeur().is_some() && rang_dans_trimestre(mois_simule) == 3 {
        let ctx = crate::vue::contexte_prevision(&suivant, donnees)?;
        f27_conseil::projection::bandes_prevues(&ctx, trimestre_de(mois_simule))?
    } else {
        None
    };
    reel::pas_reel(&mut suivant, donnees)?;
    if let Some(bandes) = bandes {
        let t = trimestre_de(mois_simule);
        for (id, b) in VARIABLES_PUBLIEES.iter().zip(bandes) {
            if !suivant
                .publications
                .ecarts
                .iter()
                .any(|(v, tt, _)| v == id && *tt == t)
            {
                suivant.publications.ecarts.push(((*id).to_owned(), t, b));
            }
        }
    }
    // 7 à 11. Recalage, apprentissage C2, études rendues, retirage, estimations provisoires : JEU-001
    // (brouillon), sans effet en B3a.
    // 12. Opinion (`POL-`), puis ressources du mois : libération des occupations échues.
    suivant.ressources.capacite.retain(|o| o.jusqu_a > k1);
    suivant.ressources.places.retain(|o| o.jusqu_a > k1);
    // 13. Mois suivant.
    suivant.mois = k1;
    Ok(suivant)
}

/// Débit exact du prix rangé au journal (A4a, point 10).
fn debiter(etat: &mut Etat, c: &CommandeValidee, k: Mois) -> Result<(), ErreurMoteur> {
    let p = &c.prix;
    etat.ressources.capital_politique = etat
        .ressources
        .capital_politique
        .moins(p.capital())
        .ok_or_else(|| ErreurMoteur::calcul("débit du capital politique hors des entiers 64 bits"))?;
    if p.capacite.points != 0 {
        etat.ressources.capacite.push(Occupation {
            points: p.capacite.points,
            jusqu_a: Mois(p.capacite.liberation.unwrap_or(u32::MAX)),
        });
    }
    if p.places.nombre != 0 {
        etat.ressources.places.push(Occupation {
            points: p.places.nombre,
            jusqu_a: Mois(p.places.jusqu_a.unwrap_or(k.valeur() + 1)),
        });
    }
    Ok(())
}

/// Cohérence de la législation entre paramètres (ADR 0003-A1, point 4) : contraintes de chaque mécanisme
/// (FIS-001). Erreur : `ValeurHorsDomaine`.
pub fn verifier_legislation(legislation: &TableParametres) -> Result<(), ErreurMoteur> {
    fis001::legislation(legislation).map(|_| ())
}

/// Sorties des mécanismes pour l'état courant, avec sa législation : FIS-001 (droits simples de l'IR).
pub fn calculer_sorties(etat: &Etat, donnees: &Donnees) -> Result<Sorties, ErreurMoteur> {
    let legislation = fis001::legislation(&etat.legislation)?;
    let foyers = fis001::foyers(&etat.population, donnees.territoires())
        .map_err(|d| ErreurMoteur::donnees("menages.json", d))?;
    fis001::sorties(&foyers, &legislation)
}
