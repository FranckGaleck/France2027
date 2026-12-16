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

mod commun;

/// Paquet de jeu avec cœur et un petit ensemble (valeurs de repli des tests, JEU-001 en brouillon).
fn donnees_ensemble() -> Donnees {
    static PAQUET: OnceLock<Donnees> = OnceLock::new();
    PAQUET
        .get_or_init(|| {
            let params = commun::avec_parametres_jeu(
                PARAMS,
                &[
                    ("jeu.conseillers.nb_membres", "entier", 4.0),
                    ("jeu.conseillers.quantile_bas", "part", 0.1),
                    ("jeu.conseillers.quantile_haut", "part", 0.9),
                ],
            );
            Donnees::depuis_octets_paquet(MENAGES, &params, TERRITOIRES, Some(MACRO_V2)).unwrap()
        })
        .clone()
}

/// Prévision d'ensemble des variables publiées (Ans3) : même fonction `trimestre` par membre, niveaux de la
/// référence, effet nul du lot de base, effet d'une hausse de l'IR de même signe pour tous les membres.
#[test]
fn prevision_macro_par_membre() {
    use f27_api::{Horizon, Lot};
    use f27_conseil::{Changement, NatureLot};
    let mut p = Partie::creer(donnees_ensemble(), Graine::depuis_u64(5).unwrap()).unwrap();
    let base = p.prevoir(&Lot::base(), Horizon::Ans3).unwrap();
    let ids: Vec<&str> = base.series.iter().map(|s| s.variable.as_str()).collect();
    assert_eq!(ids[0], "recettes_ir_euros");
    assert_eq!(&ids[1..], VARIABLES_PUBLIEES);
    for s in &base.series[1..] {
        assert_eq!(s.nature, "prevision_ensemble");
        assert_eq!(s.points.len(), 12);
        for pt in &s.points {
            assert_eq!((pt.mediane, pt.bas, pt.haut), (0.0, 0.0, 0.0));
            assert!(pt.reference.bas <= pt.reference.mediane && pt.reference.mediane <= pt.reference.haut);
        }
    }
    let chomage = &base.series[2].points;
    assert!(
        (0.02..0.2).contains(&chomage[0].reference.mediane),
        "{:?}",
        chomage[0]
    );
    let hausse = Lot {
        nature: NatureLot::TexteOrdinaire,
        changements: vec![Changement {
            id: "fiscal.ir.bareme.tranche_2.taux".to_owned(),
            valeur: 0.13,
        }],
    };
    let v = p.prevoir(&hausse, Horizon::Ans3).unwrap();
    // Plus d'impôt direct : revenu disponible et consommation plus bas, donc PIB plus bas au bout d'un an.
    let pib = &v.series[1].points;
    assert!(pib[0].mediane < 0.0, "{:?}", pib[0]);
    assert!(pib[0].haut < 0.0, "{:?}", pib[0]);
    // Après un trimestre réel, la projection part du nouvel état publié.
    for _ in 0..1 {
        p.avancer_mois().unwrap();
    }
    let apres = p.prevoir(&Lot::base(), Horizon::Ans3).unwrap();
    assert_eq!(apres.series[1].points[0].trimestre.trimestre, 3);
}

/// Variation « depuis le lancement » et bande prévue de chaque publication (A7, points 1 et 2).
#[test]
fn depuis_lancement_et_bande_prevue() {
    let mut p = Partie::creer(donnees_ensemble(), Graine::depuis_u64(5).unwrap()).unwrap();
    let v: serde_json::Value = serde_json::from_str(&p.vue_joueur().unwrap()).unwrap();
    let dl = v["publications"]["depuis_lancement"].as_array().unwrap();
    assert_eq!(dl.len(), VARIABLES_PUBLIEES.len());
    assert!(
        dl.iter()
            .all(|x| x["derniere"].is_null() && x["variation"].is_null())
    );
    assert_eq!(
        dl[0]["reference"]["trimestre"],
        serde_json::json!({"annee": 2027, "trimestre": 1})
    );
    // Le premier mois (juin) clôt 2027T2 : publication, bande prévue par les 4 membres, position.
    p.avancer_mois().unwrap();
    let v: serde_json::Value = serde_json::from_str(&p.vue_joueur().unwrap()).unwrap();
    for x in v["publications"]["depuis_lancement"].as_array().unwrap() {
        let r = x["reference"]["valeur"].as_f64().unwrap();
        let d = x["derniere"]["valeur"].as_f64().unwrap();
        assert_eq!(x["variation"].as_f64().unwrap(), d - r);
        assert_eq!(x["derniere"]["mois_publication"], 1);
    }
    for x in v["publications"]["publiees"].as_array().unwrap() {
        let b = &x["prevu"];
        assert!(b["bas"].as_f64().unwrap() <= b["mediane"].as_f64().unwrap());
        assert!(b["mediane"].as_f64().unwrap() <= b["haut"].as_f64().unwrap());
        let pos = x["position"].as_str().unwrap();
        assert!(["dans", "au_dessus", "au_dessous"].contains(&pos), "{pos}");
    }
    assert_eq!(p.etat().publications.ecarts.len(), VARIABLES_PUBLIEES.len());
}

/// Aveuglement étendu au cœur (A4a, point 4 ; A8, point 1) : à l'indice 0, changer le monde caché (dont les
/// paramètres du cœur) ne change ni le contexte, ni la prévision macro des membres, ni la vue du joueur. Après le
/// premier trimestre réel, seules les publications (et ce qui en découle) peuvent différer.
#[test]
fn aveuglement_du_coeur() {
    let mut a = Partie::creer(donnees_ensemble(), Graine::depuis_u64(9).unwrap()).unwrap();
    let mut b = Partie::creer(donnees_ensemble(), Graine::depuis_u64(9).unwrap()).unwrap();
    let mc: serde_json::Value = serde_json::from_str(&a.acces_test_monde_cache()).unwrap();
    let z: Vec<f64> = mc["z"]
        .as_array()
        .unwrap()
        .iter()
        .map(|x| x.as_f64().unwrap() + 1.5)
        .collect();
    b.acces_test_remplacer_monde_cache(&z).unwrap();
    assert_eq!(a.empreinte_contexte().unwrap(), b.empreinte_contexte().unwrap());
    let pa = a.prevoir(&f27_api::Lot::base(), f27_api::Horizon::Ans3).unwrap();
    let pb = b.prevoir(&f27_api::Lot::base(), f27_api::Horizon::Ans3).unwrap();
    assert_eq!(pa.octets().unwrap(), pb.octets().unwrap());
    assert_eq!(a.vue_joueur().unwrap(), b.vue_joueur().unwrap());
    a.avancer_mois().unwrap();
    b.avancer_mois().unwrap();
    // Les bandes prévues sont calculées avant la publication : elles ne dépendent pas du monde caché.
    assert_eq!(a.etat().publications.ecarts, b.etat().publications.ecarts);
    assert_ne!(a.etat().publications.publiees, b.etat().publications.publiees);
}
