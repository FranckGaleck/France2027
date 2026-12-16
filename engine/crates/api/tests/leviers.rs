//! Leviers exposés (ADR 0003-A4b, point 19), dépôt du texte budgétaire hors de son mois, textes préparés et clé du
//! cache des prévisions (A7, point 7) : J1-C1-4.

mod commun;

use commun::{CONSEILLERS, MENAGES, PARAMS, TERRITOIRES, avec_parametres_jeu, json, octets};
use f27_api::{Commande, Donnees, ErreurMoteur, Graine, Lot, Partie};
use f27_conseil::{Changement, Horizon, NatureLot};
use serde_json::Value;

const TAUX_2: &str = "fiscal.ir.bareme.tranche_2.taux";
const TAUX_3: &str = "fiscal.ir.bareme.tranche_3.taux";

/// Paquet de fixture, avec en plus les clés `leviers` et `textes_prepares` données.
fn donnees_avec(leviers: Option<Value>, textes: Option<Value>, extra: &[(&str, &str, f64)]) -> Donnees {
    let mut v = json(&avec_parametres_jeu(
        &avec_parametres_jeu(PARAMS, CONSEILLERS),
        extra,
    ));
    if let Some(l) = leviers {
        v["leviers"] = l;
    }
    if let Some(t) = textes {
        v["textes_prepares"] = t;
    }
    Donnees::depuis_octets(MENAGES, &octets(&v), TERRITOIRES).unwrap()
}

fn levier(id: &str, parametres: &[&str], expose: bool) -> Value {
    serde_json::json!({"id": id, "parametres": parametres, "fiche": "FIS-001", "episode": null, "biais": null,
                       "etiquette": "effet_mecanique", "expose": expose})
}

fn texte(id: &str, valeur: f64) -> Lot {
    Lot {
        nature: NatureLot::TexteOrdinaire,
        changements: vec![Changement {
            id: id.to_owned(),
            valeur,
        }],
    }
}

fn refus(e: ErreurMoteur) -> f27_api::Refus {
    match e {
        ErreurMoteur::Refus { refus } => *refus,
        autre => panic!("refus attendu : {autre:?}"),
    }
}

fn vue(p: &Partie) -> Value {
    serde_json::from_str(&p.vue_joueur().unwrap()).unwrap()
}

#[test]
fn sans_cle_leviers_aucun_filtre() {
    let d = donnees_avec(None, None, &[]);
    assert!(d.leviers().is_none());
    let mut p = Partie::creer(d, Graine::depuis_u64(3).unwrap()).unwrap();
    p.appliquer(Commande::Deposer {
        lot: texte(TAUX_2, 0.12),
    })
    .unwrap();
    let v = vue(&p);
    assert_eq!(
        v["leviers"],
        Value::Null,
        "clé absente : aucune liste, aucun filtre"
    );
    assert_eq!(v["banc"], false);
}

#[test]
fn levier_ferme_refuse_dans_les_deux_sens_et_absent_de_la_vue() {
    let d = donnees_avec(
        Some(serde_json::json!([
            levier("bareme_haut", &[TAUX_3], false),
            levier("bareme_bas", &[TAUX_2], true)
        ])),
        None,
        &[],
    );
    let mut p = Partie::creer(d, Graine::depuis_u64(3).unwrap()).unwrap();
    let base = p.etat().legislation.valeur(TAUX_3).unwrap().brute();
    let mut details = Vec::new();
    for valeur in [base + 0.01, base - 0.01] {
        let r = refus(
            p.appliquer(Commande::Deposer {
                lot: texte(TAUX_3, valeur),
            })
            .unwrap_err(),
        );
        assert_eq!(r.code_motif(), "PARAMETRE_NON_MODIFIABLE");
        assert_eq!(r.contrainte.as_deref(), Some("levier.ferme"));
        details.push(r.detail.clone());
    }
    assert_eq!(details[0], details[1], "même texte à la hausse et à la baisse");
    // `bornes` rend le même refus.
    let r = refus(p.bornes(TAUX_3, &Lot::base()).unwrap_err());
    assert_eq!(r.contrainte.as_deref(), Some("levier.ferme"));
    assert_eq!(r.detail, details[0]);
    // Le levier exposé passe ; la vue ne liste que lui.
    p.appliquer(Commande::Deposer {
        lot: texte(TAUX_2, 0.12),
    })
    .unwrap();
    let v = vue(&p);
    assert_eq!(
        v["leviers"],
        serde_json::json!([{"id": "bareme_bas", "parametres": [TAUX_2], "etiquette": "effet_mecanique"}])
    );
    // `FixerParametreLegal` (banc) n'est pas soumis aux leviers ; la partie porte alors `banc: true`.
    p.appliquer(Commande::FixerParametreLegal {
        id: TAUX_3.to_owned(),
        valeur: base + 0.01,
    })
    .unwrap();
    p.avancer_mois().unwrap();
    assert_eq!(vue(&p)["banc"], true);
}

#[test]
fn leviers_invalides_refuses() {
    let essai = |l: Value| {
        let mut v = json(&avec_parametres_jeu(PARAMS, CONSEILLERS));
        v["leviers"] = l;
        Donnees::depuis_octets(MENAGES, &octets(&v), TERRITOIRES)
            .unwrap_err()
            .code()
    };
    assert_eq!(
        essai(serde_json::json!([
            levier("a", &[TAUX_2], true),
            levier("b", &[TAUX_2], false)
        ])),
        "DONNEES_INVALIDES"
    );
    assert_eq!(
        essai(serde_json::json!([levier(
            "a",
            &["jeu.conseillers.nb_membres"],
            true
        )])),
        "DONNEES_INVALIDES"
    );
}

#[test]
fn texte_budgetaire_hors_de_son_mois() {
    // Départ en juin (fixtures) : dépôt du budgétaire en octobre seulement.
    let d = donnees_avec(
        None,
        None,
        &[("jeu.calendrier.texte_budgetaire_mois_depot", "entier", 10.0)],
    );
    let mut p = Partie::creer(d, Graine::depuis_u64(3).unwrap()).unwrap();
    let budgetaire = Lot {
        nature: NatureLot::TexteBudgetaire,
        ..texte(TAUX_2, 0.12)
    };
    let r = refus(
        p.appliquer(Commande::Deposer {
            lot: budgetaire.clone(),
        })
        .unwrap_err(),
    );
    assert_eq!(r.code_motif(), "HORS_CALENDRIER");
    assert_eq!(r.contrainte.as_deref(), Some("calendrier.texte_budgetaire"));
    // Un texte ordinaire se dépose en juin ; le budgétaire passe en octobre (indice 4).
    p.appliquer(Commande::Deposer {
        lot: texte(TAUX_2, 0.12),
    })
    .unwrap();
    for _ in 0..4 {
        p.avancer_mois().unwrap();
    }
    p.appliquer(Commande::Deposer { lot: budgetaire }).unwrap();
}

#[test]
fn textes_prepares_ordre_de_parite_et_previsions_a_preparer() {
    let textes = serde_json::json!([
        {"id": "t_a", "cle_ordre": "zeta", "parametre": TAUX_2, "delta": 0.01},
        {"id": "t_b", "cle_ordre": "alpha", "parametre": TAUX_3, "delta": 0.02}
    ]);
    let ordre = |graine: u64| {
        let d = donnees_avec(None, Some(textes.clone()), &[]);
        let p = Partie::creer(d, Graine::depuis_u64(graine).unwrap()).unwrap();
        let v = vue(&p);
        let lots: Vec<(String, String, f64)> = v["textes_prepares"]
            .as_array()
            .unwrap()
            .iter()
            .map(|x| {
                (
                    x["texte"].as_str().unwrap().to_owned(),
                    x["sens"].as_str().unwrap().to_owned(),
                    x["lot"]["changements"][0]["valeur"].as_f64().unwrap(),
                )
            })
            .collect();
        (lots, p.previsions_a_preparer())
    };
    let (pair, a_preparer) = ordre(4);
    let noms: Vec<(&str, &str)> = pair.iter().map(|(t, s, _)| (t.as_str(), s.as_str())).collect();
    assert_eq!(
        noms,
        [
            ("t_b", "baisse"),
            ("t_b", "hausse"),
            ("t_a", "baisse"),
            ("t_a", "hausse")
        ]
    );
    let (impair, _) = ordre(5);
    let noms: Vec<(&str, &str)> = impair.iter().map(|(t, s, _)| (t.as_str(), s.as_str())).collect();
    assert_eq!(
        noms,
        [
            ("t_a", "hausse"),
            ("t_a", "baisse"),
            ("t_b", "hausse"),
            ("t_b", "baisse")
        ]
    );
    // Lots « en vigueur ± delta », symétriques.
    let (_, _, bas) = &pair[2];
    let (_, _, haut) = &pair[3];
    assert!(((haut - bas) - 0.02).abs() < 1e-12);
    // Base Ans3, les quatre lots dans l'ordre d'affichage, puis base Ans10.
    assert_eq!(a_preparer.len(), 6);
    assert_eq!(a_preparer[0], (Lot::base(), Horizon::Ans3));
    assert_eq!(a_preparer[5], (Lot::base(), Horizon::Ans10));
    assert_eq!(a_preparer[1].0.changements[0].id, TAUX_3);
}

#[test]
fn cle_de_cache_par_contexte() {
    let d = donnees_avec(None, None, &[]);
    let mut p = Partie::creer(d, Graine::depuis_u64(3).unwrap()).unwrap();
    assert!(
        p.prevision_en_cache(&Lot::base(), Horizon::Ans3)
            .unwrap()
            .is_none()
    );
    let avant = p.empreinte_contexte().unwrap();
    let prevue = p.prevoir(&Lot::base(), Horizon::Ans3).unwrap();
    // Une commande en attente ne change aucune section copiée dans le contexte : la prévision reste servie.
    p.appliquer(Commande::Deposer {
        lot: texte(TAUX_2, 0.12),
    })
    .unwrap();
    assert_eq!(p.empreinte_contexte().unwrap(), avant);
    assert_eq!(
        p.prevision_en_cache(&Lot::base(), Horizon::Ans3).unwrap(),
        Some(prevue)
    );
    p.avancer_mois().unwrap();
    assert!(
        p.prevision_en_cache(&Lot::base(), Horizon::Ans3)
            .unwrap()
            .is_none()
    );
}

/// Indices du calendrier en paramètres (A4b, point 5) : lus dans `jeu.calendrier.indice_bilan` et `indice_fin`,
/// contrôle `0 < indice_bilan ≤ indice_fin` à la création ; absents, 12 et 36 (écart toléré jusqu'à leur
/// inscription).
#[test]
fn indices_du_calendrier_en_parametres() {
    let d = donnees_avec(
        None,
        None,
        &[
            ("jeu.calendrier.indice_bilan", "entier", 2.0),
            ("jeu.calendrier.indice_fin", "entier", 4.0),
        ],
    );
    let mut p = Partie::creer(d, Graine::depuis_u64(3).unwrap()).unwrap();
    p.avancer_mois().unwrap();
    assert_eq!(
        refus(p.appliquer(Commande::Terminer).unwrap_err()).code_motif(),
        "HORS_CALENDRIER"
    );
    for _ in 0..3 {
        p.avancer_mois().unwrap();
    }
    assert_eq!(
        refus(p.avancer_mois().unwrap_err()).contrainte.as_deref(),
        Some("calendrier.fin")
    );
    p.appliquer(Commande::Terminer).unwrap();

    let v = json(&avec_parametres_jeu(
        &avec_parametres_jeu(PARAMS, CONSEILLERS),
        &[
            ("jeu.calendrier.indice_bilan", "entier", 5.0),
            ("jeu.calendrier.indice_fin", "entier", 4.0),
        ],
    ));
    let d = Donnees::depuis_octets(MENAGES, &octets(&v), TERRITOIRES).unwrap();
    assert_eq!(
        Partie::creer(d, Graine::depuis_u64(3).unwrap())
            .unwrap_err()
            .code(),
        "DONNEES_INVALIDES"
    );
}
