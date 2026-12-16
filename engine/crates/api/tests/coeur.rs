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

/// Stabilité sur le paquet de jeu (fixture v2) : 50 graines, 36 mois, mondes tirés dans les lois du registre
/// (`cargo test --release -- --ignored stabilite_paquet`).
#[test]
#[ignore]
fn stabilite_paquet() {
    let mut extremes = (f64::MAX, f64::MIN, f64::MAX, f64::MIN);
    for graine in 0..50u64 {
        let mut p = Partie::creer(donnees(), Graine::depuis_u64(graine).unwrap()).unwrap();
        for _ in 0..36 {
            p.avancer_mois().unwrap();
        }
        for x in &p.etat().publications.publiees {
            let v = x.y1.as_ref().unwrap().valeur.valeur();
            match x.variable.as_str() {
                "chomage.taux" => {
                    extremes.0 = extremes.0.min(v);
                    extremes.1 = extremes.1.max(v);
                    assert!((0.02..0.2).contains(&v), "graine {graine} : chômage {v}");
                }
                "pib.croissance_trimestrielle" => {
                    extremes.2 = extremes.2.min(v);
                    extremes.3 = extremes.3.max(v);
                    assert!(v.abs() < 0.05, "graine {graine} : croissance {v}");
                }
                _ => assert!(v.is_finite()),
            }
        }
    }
    eprintln!(
        "chômage dans [{:.4} ; {:.4}], croissance trimestrielle dans [{:.4} ; {:.4}]",
        extremes.0, extremes.1, extremes.2, extremes.3
    );
}

/// Paquet à 4 membres où les seuils 2 et 3 du barème sont indexés « prix » (champ `indexation`, A4b, point 22).
fn donnees_indexees() -> Donnees {
    let params = commun::avec_parametres_jeu(
        PARAMS,
        &[
            ("jeu.conseillers.nb_membres", "entier", 4.0),
            ("jeu.conseillers.quantile_bas", "part", 0.1),
            ("jeu.conseillers.quantile_haut", "part", 0.9),
        ],
    );
    let mut v: serde_json::Value = serde_json::from_slice(&params).unwrap();
    for p in v["parametres"].as_array_mut().unwrap() {
        if [
            "fiscal.ir.bareme.tranche_2.seuil",
            "fiscal.ir.bareme.tranche_3.seuil",
        ]
        .contains(&p["id"].as_str().unwrap())
        {
            p["indexation"] = "prix".into();
        }
    }
    Donnees::depuis_octets_paquet(
        MENAGES,
        &serde_json::to_vec(&v).unwrap(),
        TERRITOIRES,
        Some(MACRO_V2),
    )
    .unwrap()
}

/// Base de référence indexée (A4b, point 22) : seuls les paramètres indexés « prix » bougent, du facteur `1 + π̂`
/// (médiane de l'inflation de référence), ramenés à l'euro ; fonction pure de l'état ; vide sans paramètre indexé.
#[test]
fn base_de_reference_indexee() {
    let mut p = Partie::creer(donnees_indexees(), Graine::depuis_u64(3).unwrap()).unwrap();
    let lot = p.base_de_reference().unwrap();
    assert_eq!(lot.nature, f27_api::NatureLot::TexteBudgetaire);
    let ids: Vec<&str> = lot.changements.iter().map(|c| c.id.as_str()).collect();
    assert_eq!(
        ids,
        [
            "fiscal.ir.bareme.tranche_2.seuil",
            "fiscal.ir.bareme.tranche_3.seuil"
        ]
    );
    let prevision = p.prevoir(&f27_api::Lot::base(), f27_api::Horizon::Ans3).unwrap();
    let inflation = prevision
        .series
        .iter()
        .find(|s| s.variable == "prix.inflation")
        .unwrap();
    let pi = inflation
        .points
        .iter()
        .find(|x| x.trimestre.annee == 2028 && x.trimestre.trimestre == 4)
        .unwrap()
        .reference
        .mediane;
    assert!(pi > 0.0 && pi < 0.05, "{pi}");
    let base = p
        .etat()
        .legislation
        .valeur("fiscal.ir.bareme.tranche_2.seuil")
        .unwrap()
        .brute();
    assert!((lot.changements[0].valeur - base * (1.0 + pi)).abs() <= 0.5);
    assert_eq!(lot.changements[0].valeur, lot.changements[0].valeur.trunc());
    // Fonction pure : même résultat au second appel et sur une autre partie de même graine.
    assert_eq!(p.base_de_reference().unwrap(), lot);
    let mut q = Partie::creer(donnees_indexees(), Graine::depuis_u64(3).unwrap()).unwrap();
    assert_eq!(q.base_de_reference().unwrap(), lot);
    // Sans paramètre indexé : lot vide.
    let mut r = Partie::creer(donnees_ensemble(), Graine::depuis_u64(3).unwrap()).unwrap();
    assert!(r.base_de_reference().unwrap().changements.is_empty());
}

/// Chemin de la validation (A4b, point 24) : contexte de l'état de création, programme daté dans `base_connue` ;
/// programme vide = contexte du jeu ; un programme à effet futur ne change pas les trimestres antérieurs.
#[test]
fn contexte_programme_de_validation() {
    use f27_api::validation::contexte_programme_json;
    let d = donnees_ensemble();
    let g = Graine::depuis_u64(3).unwrap();
    let vide = contexte_programme_json(&d, g, "[]").unwrap();
    let mut p = Partie::creer(d.clone(), g).unwrap();
    assert_eq!(vide.octets().unwrap(), p.contexte_prevision().unwrap());
    let programme =
        r#"[{"mois_effet": 8, "changements": [{"id": "fiscal.ir.bareme.tranche_2.taux", "valeur": 0.14}]}]"#;
    let avec = contexte_programme_json(&d, g, programme).unwrap();
    let base = f27_api::Lot::base();
    for m in 1..=4u16 {
        let a = f27_api::prevoir_membre(&avec, m, &base, f27_api::Horizon::Ans3).unwrap();
        let s = f27_api::prevoir_membre(&vide, m, &base, f27_api::Horizon::Ans3).unwrap();
        let pib = |r: &f27_api::ResultatMembre| {
            r.series
                .iter()
                .find(|x| x.variable == "pib.croissance_trimestrielle")
                .unwrap()
                .valeurs
                .clone()
        };
        let (pa, ps) = (pib(&a), pib(&s));
        // Mois 8 = janvier 2028 : 2027T2 à T4 identiques (nombres aléatoires communs), écart dès 2028T1.
        assert_eq!(a.trimestres[3].annee, 2028);
        assert_eq!(pa[..3], ps[..3], "membre {m}");
        assert_ne!(pa[3], ps[3], "membre {m}");
    }
    assert!(contexte_programme_json(&d, g, "{").is_err());
}

/// Symétrie (A4b, point 25) : pour chaque paramètre légal du paquet, `+δ` et `−δ` passent par le même code et
/// la réponse de premier ordre est opposée (`|e⁺ + e⁻| ≤ 15 % · max |e|`, plus un plancher de 1e-6, relatif
/// ou absolu, pour les marches de la microsimulation), sur chaque
/// variable publiée et sur les recettes de l'IR, au dernier trimestre de `Ans3`, pour deux membres. `δ` : 0,5 point
/// pour une part, 1 % pour un montant ou un coefficient, une unité pour un entier ou une année. Un paramètre
/// dont l'un des deux sens est refusé par une borne de domaine est sauté (la borne vaut dans les deux sens).
/// Paramètres en euros ou sans dimension (seuils, plafonds, coefficients) : signe opposé seulement, la réponse
/// de la microsimulation y étant en marches.
#[test]
fn symetrie_premier_ordre() {
    let d = donnees_ensemble();
    let mut p = Partie::creer(d.clone(), Graine::depuis_u64(13).unwrap()).unwrap();
    let ctx = f27_api::ContextePrevision::depuis_octets(&p.contexte_prevision().unwrap()).unwrap();
    let legaux: Vec<_> = d
        .parametres()
        .iter()
        .filter(|x| x.nature == f27_api::parametres::Nature::Legal)
        .map(|x| (x.id.clone(), x.centrale.unite()))
        .collect();
    let derniere = |r: &f27_api::ResultatMembre| -> Vec<f64> {
        r.series.iter().map(|s| *s.valeurs.last().unwrap()).collect()
    };
    let references: Vec<_> = [1u16, 2]
        .iter()
        .map(|&m| f27_api::prevoir_membre(&ctx, m, &f27_api::Lot::base(), f27_api::Horizon::Ans3).unwrap())
        .collect();
    let noms: Vec<String> = references[0].series.iter().map(|x| x.variable.clone()).collect();
    let bases: Vec<Vec<f64>> = references.iter().map(derniere).collect();
    let mut testes = 0;
    let mut sautes = Vec::new();
    let mut ecarts: Vec<String> = Vec::new();
    for (id, unite) in legaux {
        let v = p.etat().legislation.valeur(&id).unwrap().brute();
        // Sans pas de la loi (sans dimension, années) : `bornes` ne s'applique pas, domaine de l'unité seulement.
        let bornes = p.bornes(&id, &f27_api::Lot::base()).ok();
        let brut = match unite {
            f27_api::parametres::Unite::Part => 0.005_f64.min(v / 2.0),
            f27_api::parametres::Unite::Entier | f27_api::parametres::Unite::Annees => 1.0,
            _ => (v * 0.01).abs(),
        };
        // Écart ramené au pas de la loi (au moins un pas).
        let delta = match bornes.as_ref().and_then(|b| b.quantum) {
            Some(q) => {
                f27_core::arrondi::Arrondi::EuroLePlusProche
                    .appliquer(brut / q)
                    .max(1.0)
                    * q
            }
            None => brut,
        };
        let lot = |x: f64| f27_api::Lot {
            nature: f27_api::NatureLot::TexteOrdinaire,
            changements: vec![f27_conseil::Changement {
                id: id.clone(),
                valeur: x,
            }],
        };
        let (haut, bas) = (lot(v + delta), lot(v - delta));
        let dans_bornes = bornes
            .as_ref()
            .is_none_or(|b| b.min <= v - delta && v + delta <= b.max);
        if delta <= 0.0 || !dans_bornes || v - delta < 0.0 {
            sautes.push(id.clone());
            continue;
        }
        testes += 1;
        for m in [1u16, 2] {
            let base = &bases[usize::from(m) - 1];
            let h = derniere(&f27_api::prevoir_membre(&ctx, m, &haut, f27_api::Horizon::Ans3).unwrap());
            let b = derniere(&f27_api::prevoir_membre(&ctx, m, &bas, f27_api::Horizon::Ans3).unwrap());
            for j in 0..base.len() {
                let (eh, eb) = (h[j] - base[j], b[j] - base[j]);
                let echelle = eh.abs().max(eb.abs());
                // Plancher : marches de la microsimulation (5 000 foyers, euros entiers), 1e-6 relatif ou absolu.
                let plancher = 1e-6 * base[j].abs().max(1.0);
                // Seuils, montants et coefficients : la population est discrète (des foyers franchissent le
                // seuil), la réponse est en marches ; seul le signe opposé est exigé (non-linéarité de FIS-001).
                // Non-linéarité déclarée : minimum et plafond de l'abattement de 10 % sur les pensions (FIS-001,
                // CGI art. 158 5-a) ; une hausse du taux fait passer plus de foyers au plafond qu'une baisse n'en
                // fait sortir. Sur les recettes de l'IR seulement ; les variables macro restent à 15 %.
                let declaree = id == "fiscal.ir.abattement_pensions.taux"
                    && noms[j] == f27_conseil::prevision::VARIABLE_RECETTES_IR;
                let continu = unite == f27_api::parametres::Unite::Part && !declaree;
                let symetrique = if continu {
                    (eh + eb).abs() <= 0.15 * echelle + plancher
                } else {
                    eh * eb <= plancher * plancher
                };
                if !symetrique {
                    ecarts.push(format!("{id} m{m} s{j} : {eh:e} / {eb:e}"));
                }
            }
        }
    }
    eprintln!("symétrie : {testes} paramètres testés, sautés : {sautes:?}");
    assert!(ecarts.is_empty(), "{}", ecarts.join("\n"));
    assert!(testes > 0);
}

/// Invariants (A4b, point 25) : `trimestre` vérifie `I2` à `I7` à chaque appel et rend une erreur sinon. Le réel
/// et les 30 membres (bandes prévues de chaque trimestre, prévisions `Ans3` et `Ans10` d'une mesure) tournent
/// sans erreur sur 36 mois et 20 graines, avec une mesure à la hausse (graines paires) et à la baisse (impaires).
/// Long en profil de test : `cargo test --release -- --ignored invariants_reel_et_membres`.
#[test]
#[ignore]
fn invariants_reel_et_membres() {
    let params = commun::avec_parametres_jeu(
        PARAMS,
        &[
            ("jeu.conseillers.nb_membres", "entier", 30.0),
            ("jeu.conseillers.quantile_bas", "part", 0.1),
            ("jeu.conseillers.quantile_haut", "part", 0.9),
        ],
    );
    let d = Donnees::depuis_octets_paquet(MENAGES, &params, TERRITOIRES, Some(MACRO_V2)).unwrap();
    for graine in 0..20u64 {
        let mut p = Partie::creer(d.clone(), Graine::depuis_u64(graine).unwrap()).unwrap();
        let v = p
            .etat()
            .legislation
            .valeur("fiscal.ir.bareme.tranche_2.taux")
            .unwrap()
            .brute();
        let sens = if graine % 2 == 0 { 1.0 } else { -1.0 };
        let lot = f27_api::Lot {
            nature: f27_api::NatureLot::TexteOrdinaire,
            changements: vec![f27_conseil::Changement {
                id: "fiscal.ir.bareme.tranche_2.taux".to_owned(),
                valeur: v + sens * 0.01,
            }],
        };
        for h in [f27_api::Horizon::Ans3, f27_api::Horizon::Ans10] {
            p.prevoir(&lot, h).unwrap();
        }
        p.appliquer(f27_api::Commande::Deposer { lot }).unwrap();
        for _ in 0..36 {
            p.avancer_mois().unwrap();
        }
        assert_eq!(
            p.etat().publications.ecarts.len(),
            12 * VARIABLES_PUBLIEES.len(),
            "graine {graine}"
        );
    }
}

/// Parallèle = séquentiel avec les séries macro (A4b, point 25) : un fil par membre, dans le désordre, chacun avec
/// sa copie des octets du contexte, après un trimestre réel ; même `Prevision` au bit près que `prevoir`.
#[test]
fn parallele_egal_sequentiel_avec_coeur() {
    use f27_api::{ContextePrevision, Horizon, Lot, prevoir_membre};
    let mut p = Partie::creer(donnees_ensemble(), Graine::depuis_u64(21).unwrap()).unwrap();
    p.avancer_mois().unwrap();
    let octets_ctx = p.contexte_prevision().unwrap();
    let nb = ContextePrevision::depuis_octets(&octets_ctx)
        .unwrap()
        .nb_membres() as u16;
    let v = p
        .etat()
        .legislation
        .valeur("fiscal.ir.bareme.tranche_2.taux")
        .unwrap()
        .brute();
    let lot = Lot {
        nature: f27_api::NatureLot::TexteOrdinaire,
        changements: vec![f27_conseil::Changement {
            id: "fiscal.ir.bareme.tranche_2.taux".to_owned(),
            valeur: v + 0.01,
        }],
    };
    let h = Horizon::Ans3;
    let en_fils = |lot: &Lot| -> Vec<Vec<u8>> {
        let fils: Vec<_> = (1..=nb)
            .rev()
            .map(|m| {
                let (ctx, lot) = (octets_ctx.clone(), lot.clone());
                std::thread::spawn(move || {
                    let c = ContextePrevision::depuis_octets(&ctx).unwrap();
                    (m, prevoir_membre(&c, m, &lot, h).unwrap().octets().unwrap())
                })
            })
            .collect();
        let mut r: Vec<(u16, Vec<u8>)> = fils.into_iter().map(|f| f.join().unwrap()).collect();
        r.sort_by_key(|(m, _)| *m);
        r.into_iter().map(|(_, o)| o).collect()
    };
    let mut parallele = p.clone();
    parallele
        .integrer_prevision(&Lot::base(), h, &en_fils(&Lot::base()))
        .unwrap();
    let a = parallele.integrer_prevision(&lot, h, &en_fils(&lot)).unwrap();
    let b = p.clone().prevoir(&lot, h).unwrap();
    assert!(
        b.series
            .iter()
            .any(|s| s.variable == "pib.croissance_trimestrielle")
    );
    assert_eq!(a.octets().unwrap(), b.octets().unwrap());
}
