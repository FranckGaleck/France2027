//! Tests imposés par l'ADR 0003-A4b, partie 1 (tâche J1-C1-0) : clé dérivée des conseillers (point 8) et
//! clôture avec des commandes en attente (point 9).

mod commun;

use commun::*;
use f27_api::vue::contexte_prevision;
use f27_api::{
    Commande, ContextePrevision, Graine, Horizon, Lot, Mois, Partie, empreinte_etat, prevoir_membre,
};
use f27_conseil::ensemble::conseillers_initiaux;
use f27_core::CleConseillers;
use f27_core::calendrier::{INDICE_BILAN, INDICE_FIN};
use serde_json::Value;

const TAUX_2: &str = "fiscal.ir.bareme.tranche_2.taux";

fn partie_ensemble(graine: u64) -> Partie {
    Partie::creer(donnees_avec_ensemble(), Graine::depuis_u64(graine).unwrap()).unwrap()
}

fn refus_de(e: f27_api::ErreurMoteur) -> f27_api::Refus {
    match e {
        f27_api::ErreurMoteur::Refus { refus } => *refus,
        autre => panic!("refus structuré attendu, obtenu : {autre}"),
    }
}

fn avancer_jusqu_a(p: &mut Partie, k: u32) {
    while p.mois().valeur() < k {
        p.avancer_mois().unwrap();
    }
}

// ------------------------------------------------------------------------------ clé des conseillers (point 8)

/// La graine n'entre dans ce que voit le conseiller que par la clé dérivée : on change la graine d'un état
/// sans rien changer d'autre, et le contexte de prévision ne diffère que par sa clé.
#[test]
fn graine_vue_seulement_par_la_cle() {
    let d = donnees_avec_ensemble();
    let a = partie_ensemble(41);
    let mut etat = a.etat().clone();
    let ctx_a = contexte_prevision(&etat, &d).unwrap();
    let g = Graine::depuis_u64(42).unwrap();
    etat.graine = g;
    let ctx_b = contexte_prevision(&etat, &d).unwrap();

    // Le contexte porte la clé dérivée, jamais la graine.
    assert_eq!(
        ctx_a.donnees().cle_conseillers,
        CleConseillers::depuis_graine(Graine::depuis_u64(41).unwrap())
    );
    assert_eq!(ctx_b.donnees().cle_conseillers, CleConseillers::depuis_graine(g));
    assert_ne!(ctx_a.donnees().cle_conseillers, ctx_b.donnees().cle_conseillers);
    assert_ne!(ctx_a.empreinte(), ctx_b.empreinte());
    // Hors de la clé, rien ne change.
    let mut b = ctx_b.donnees().clone();
    b.cle_conseillers = ctx_a.donnees().cle_conseillers;
    assert_eq!(&b, ctx_a.donnees());
    assert_eq!(
        ContextePrevision::nouveau(b).unwrap().empreinte(),
        ctx_a.empreinte()
    );
    // Les octets transportés ne contiennent pas la graine non plus : la clé n'est pas son encodage.
    let octets = ctx_a.octets().unwrap();
    assert_eq!(&octets[1..33], ctx_a.donnees().cle_conseillers.octets());
}

/// Les membres sont une fonction de la clé seule : le code des conseillers les recalcule depuis son contexte,
/// et deux graines donnent deux ensembles.
#[test]
fn membres_fonction_de_la_cle() {
    let mut a = partie_ensemble(43);
    let b = partie_ensemble(44);
    let ctx = ContextePrevision::depuis_octets(&a.contexte_prevision().unwrap()).unwrap();
    let c = &ctx.donnees().conseillers;
    let recalcules = conseillers_initiaux(
        &ctx.donnees().cle_conseillers,
        c.ids.clone(),
        c.nb_membres(),
        &ctx.donnees().loi_jointe(),
    )
    .unwrap();
    assert_eq!(&recalcules, c);
    assert_ne!(a.etat().conseillers, b.etat().conseillers);
    assert_eq!(c, &a.etat().conseillers);
}

/// Même clé, même contexte : les prévisions par membre ne dépendent ni de la graine ni du monde caché, au-delà
/// de la clé. Changer la graine (donc la clé) change les tirages de l'ensemble.
#[test]
fn prevision_ne_voit_que_la_cle() {
    let mut a = partie_ensemble(45);
    let mut b = partie_ensemble(45);
    let z: Value = serde_json::from_str(&a.acces_test_monde_cache()).unwrap();
    let z = z["z"][0].as_f64().unwrap();
    b.acces_test_remplacer_monde_cache(&[z - 2.5]).unwrap();
    let ca = ContextePrevision::depuis_octets(&a.contexte_prevision().unwrap()).unwrap();
    let cb = ContextePrevision::depuis_octets(&b.contexte_prevision().unwrap()).unwrap();
    assert_eq!(ca, cb);
    let lot = Lot::base();
    for m in [1u16, 15, 30] {
        let ra = prevoir_membre(&ca, m, &lot, Horizon::Ans3).unwrap();
        let rb = prevoir_membre(&cb, m, &lot, Horizon::Ans3).unwrap();
        assert_eq!(ra.octets().unwrap(), rb.octets().unwrap(), "membre {m}");
    }
    let mut c = partie_ensemble(46);
    assert_ne!(
        a.contexte_prevision().unwrap(),
        c.contexte_prevision().unwrap(),
        "autre graine, autre clé, autres membres"
    );
}

/// Le monde caché reste tiré de la graine, avec les mêmes octets qu'avant la clé dérivée : la clé ne touche que
/// les tirages des conseillers.
#[test]
fn monde_cache_inchange_par_la_cle() {
    let p = partie(9);
    let m: Value = serde_json::from_str(&p.acces_test_monde_cache()).unwrap();
    let attendu = f27_core::tirage_indexe(
        Graine::depuis_u64(9).unwrap(),
        f27_core::flux::MONDE,
        &f27_core::Cle::Epsilon {
            parametre: "test.comportement.elasticite".to_owned(),
        },
    )
    .normale();
    assert_eq!(m["z"][0].as_f64().unwrap().to_bits(), attendu.to_bits());
}

// ----------------------------------------------------------------------------------------- clôture (point 9)

/// `Terminer` est refusé tant que la file n'est pas vide (`COMMANDES_EN_ATTENTE`), et accepté quand elle l'est.
#[test]
fn terminer_exige_une_file_vide() {
    let mut p = partie(47);
    avancer_jusqu_a(&mut p, INDICE_BILAN);
    // Dans les deux sens : une hausse et une baisse en attente bloquent la clôture de la même façon.
    for valeur in [0.12, 0.10] {
        let mut q = p.clone();
        q.appliquer(fixer(TAUX_2, valeur)).unwrap();
        let journal = q.journal().len();
        for e in [
            q.prix(&Commande::Terminer).unwrap_err(),
            q.terminer().unwrap_err(),
        ] {
            let r = refus_de(e);
            assert_eq!(r.code_motif(), "COMMANDES_EN_ATTENTE");
            assert_eq!(r.contrainte.as_deref(), Some("calendrier.terminer"));
        }
        assert!(!q.est_terminee());
        assert_eq!(q.journal().len(), journal, "un refus n'entre pas au journal");
        assert_eq!(q.en_attente().len(), 1);
        // Refus structuré côté hôte.
        let m = f27_api::message_hote(&q.terminer().unwrap_err());
        let j: Value = serde_json::from_str(m.strip_prefix("REFUS: ").unwrap()).unwrap();
        assert_eq!(j["motif"], "COMMANDES_EN_ATTENTE");
    }
    // File vide : `Terminer` passe, à l'indice de bilan.
    assert!(p.en_attente().is_empty());
    p.terminer().unwrap();
    assert!(p.est_terminee());
}

/// Invariant d'A4b, point 9 : toute commande du journal autre que `Terminer` est appliquée et son prix débité,
/// donc rangée à un mois antérieur à celui de `Terminer`.
#[test]
fn journal_sans_commande_orpheline() {
    let mut p = partie(48);
    avancer_jusqu_a(&mut p, INDICE_BILAN - 1);
    p.appliquer(fixer(TAUX_2, 0.12)).unwrap();
    p.avancer_mois().unwrap();
    p.terminer().unwrap();
    let (mois_fin, fin) = p.journal().last().unwrap();
    assert_eq!(fin.commande, Commande::Terminer);
    for (m, c) in &p.journal()[..p.journal().len() - 1] {
        assert_ne!(c.commande, Commande::Terminer);
        assert!(
            m < mois_fin,
            "commande au mois {m:?} non appliquée avant Terminer"
        );
    }
    assert_eq!(p.etat().legislation.valeur(TAUX_2).unwrap().brute(), 0.12);
    // La clôture survit à la sauvegarde, au chargement et au rejeu.
    let sav = p.sauver().unwrap();
    for c in [
        Partie::charger(&sav, donnees()).unwrap(),
        Partie::rejouer(&sav, donnees()).unwrap(),
    ] {
        assert!(c.est_terminee());
        assert_eq!(c.empreintes(), p.empreintes());
    }
}

/// À l'indice de fin, seul `Terminer` passe ; `avancer_mois` est refusé par le même motif et le mois suivant
/// n'est jamais simulé. Juste avant, les commandes passent (autre sens).
#[test]
fn fin_de_partie_seul_terminer() {
    let mut p = partie(49);
    avancer_jusqu_a(&mut p, INDICE_FIN - 1);
    // Indice de fin − 1 : commandes acceptées (hausse et baisse), appliquées par le dernier pas.
    let mut q = p.clone();
    q.appliquer(fixer(TAUX_2, 0.10)).unwrap();
    p.appliquer(fixer(TAUX_2, 0.12)).unwrap();
    p.avancer_mois().unwrap();
    q.avancer_mois().unwrap();
    assert_eq!(p.mois(), Mois(INDICE_FIN));
    assert_eq!(p.etat().legislation.valeur(TAUX_2).unwrap().brute(), 0.12);
    assert_eq!(q.etat().legislation.valeur(TAUX_2).unwrap().brute(), 0.10);

    // Indice de fin : toute autre commande est refusée, dans les deux sens.
    let empreinte = p.empreinte().unwrap();
    let journal = p.journal().len();
    for c in [
        fixer(TAUX_2, 0.13),
        fixer(TAUX_2, 0.11),
        Commande::Deposer {
            lot: Lot {
                nature: f27_api::NatureLot::TexteOrdinaire,
                changements: vec![f27_conseil::Changement {
                    id: TAUX_2.to_owned(),
                    valeur: 0.13,
                }],
            },
        },
        Commande::LancerEtude { question: "q".into() },
    ] {
        for e in [
            p.prix(&c).unwrap_err(),
            p.prix_immediat(&c).unwrap_err(),
            p.appliquer(c.clone()).unwrap_err(),
        ] {
            let r = refus_de(e);
            assert_eq!(r.code_motif(), "HORS_CALENDRIER", "{c:?}");
            assert_eq!(r.contrainte.as_deref(), Some("calendrier.fin"), "{c:?}");
        }
    }
    assert_eq!(p.journal().len(), journal);
    let r = refus_de(p.avancer_mois().unwrap_err());
    assert_eq!(r.code_motif(), "HORS_CALENDRIER");
    assert_eq!(r.contrainte.as_deref(), Some("calendrier.fin"));
    assert_eq!(p.mois(), Mois(INDICE_FIN), "le mois suivant n'est pas simulé");
    assert_eq!(p.empreinte().unwrap(), empreinte);
    assert_eq!(empreinte_etat(p.etat()).unwrap(), empreinte);
    // Appel direct de la fonction de transition : même refus.
    let r = refus_de(f27_api::pas_mensuel(p.etat(), &[], p.donnees()).unwrap_err());
    assert_eq!(r.contrainte.as_deref(), Some("calendrier.fin"));

    // `Terminer` passe.
    p.terminer().unwrap();
    assert!(p.est_terminee());
    assert_eq!(p.avancer_mois().unwrap_err().code(), "PARTIE_TERMINEE");
    let sav = p.sauver().unwrap();
    assert!(Partie::rejouer(&sav, donnees()).unwrap().est_terminee());
}
