//! Cœur macro de bout en bout (J1-C1-4) : paquet de jeu avec la fixture `macro.json` v2
//! (`engine/tests/fixtures/macro_v2.py`), trimestre réel au 3e mois, publication de `y⁽¹⁾` et `y⁽²⁾`, recalage
//! de l'état publié de départ, déterminisme, sauvegarde et rejeu.

use std::sync::OnceLock;

use f27_api::{Donnees, Graine, Partie};
use f27_econ::coeur::variables::VARIABLES_PUBLIEES;

const MENAGES: &[u8] = include_bytes!("../../../../data/jeu/menages.json");
const PARAMS: &[u8] = include_bytes!("../../../../data/jeu/params.json");
const TERRITOIRES: &[u8] = include_bytes!("../../../../data/jeu/territoires.json");
const MACRO_V2: &[u8] = include_bytes!("../../../tests/fixtures/macro_v2.json");
const MACRO_V1: &[u8] = include_bytes!("../../../../data/jeu/macro.json");

fn donnees() -> Donnees {
    static PAQUET: OnceLock<Donnees> = OnceLock::new();
    PAQUET
        .get_or_init(|| {
            Donnees::depuis_octets_paquet(MENAGES, PARAMS, TERRITOIRES, Some(MACRO_V2))
                .expect("paquet avec cœur valide")
        })
        .clone()
}

#[test]
fn macro_v1_refusee_et_paquet_sans_macro_inchange() {
    let err = Donnees::depuis_octets_paquet(MENAGES, PARAMS, TERRITOIRES, Some(MACRO_V1)).unwrap_err();
    assert_eq!(err.code(), "DONNEES_INVALIDES");
    assert!(err.to_string().contains("version_format 2 attendu"), "{err}");
    let sans = Donnees::depuis_octets(MENAGES, PARAMS, TERRITOIRES).unwrap();
    let avec = donnees();
    assert!(sans.coeur().is_none());
    assert!(avec.coeur().is_some());
    assert_ne!(sans.empreinte(), avec.empreinte());
}

#[test]
fn trimestres_reels_et_publications() {
    let mut partie = Partie::creer(donnees(), Graine::depuis_u64(7).unwrap()).unwrap();
    let pubs = &partie.etat().publications;
    let (t0, _) = pubs.etat_publie_depart.clone().expect("état publié de départ");
    assert_eq!((t0.annee, t0.trimestre), (2027, 1));
    // 8 trimestres d'historique × 6 variables, plus 5 croissances annuelles.
    assert_eq!(pubs.historique_initial.len(), 8 * 6 + 5);
    for _ in 0..12 {
        partie.avancer_mois().unwrap();
    }
    let pubs = &partie.etat().publications;
    // Départ en juin 2027 : trimestres 2027T2 (juin), T3, T4, 2028T1 (mars), soit 4 trimestres publiés.
    let trimestres: Vec<_> = pubs.publiees.iter().map(|p| p.trimestre).collect();
    assert_eq!(
        pubs.publiees.len(),
        4 * VARIABLES_PUBLIEES.len(),
        "{trimestres:?}"
    );
    for p in &pubs.publiees {
        let v = p.y1.as_ref().unwrap().valeur.valeur();
        assert!(v.is_finite(), "{} {:?}", p.variable, p.trimestre);
        if p.variable == "chomage.taux" {
            assert!((0.02..0.2).contains(&v), "chômage {v}");
        }
        if p.variable == "pib.croissance_trimestrielle" {
            assert!(v.abs() < 0.05, "croissance {v}");
        }
    }
    // y⁽²⁾ = y* du trimestre précédent, publié avec le suivant.
    let avec_y2 = pubs.publiees.iter().filter(|p| p.y2.is_some()).count();
    assert_eq!(avec_y2, 3 * VARIABLES_PUBLIEES.len());
    let (td, _) = pubs.etat_publie_depart.clone().unwrap();
    assert_eq!((td.annee, td.trimestre), (2028, 1));
}

#[test]
fn deterministe_et_rejouable() {
    let jouer = || {
        let mut p = Partie::creer(donnees(), Graine::depuis_u64(11).unwrap()).unwrap();
        for _ in 0..7 {
            p.avancer_mois().unwrap();
        }
        p
    };
    let a = jouer();
    let b = jouer();
    assert_eq!(a.empreintes(), b.empreintes());
    let sauvee = a.sauver().unwrap();
    let rejouee = Partie::rejouer(&sauvee, donnees()).unwrap();
    assert_eq!(rejouee.empreintes(), a.empreintes());
    // Deux graines : mondes et chocs différents, publications différentes.
    let mut c = Partie::creer(donnees(), Graine::depuis_u64(12).unwrap()).unwrap();
    for _ in 0..7 {
        c.avancer_mois().unwrap();
    }
    assert_ne!(a.etat().publications.publiees, c.etat().publications.publiees);
}
