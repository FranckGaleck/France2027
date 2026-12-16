//! Tests imposés par l'ADR 0003-A4a, point 19 (socle B3a) : aveuglement, parallèle = séquentiel, coût
//! affiché = coût payé, refus structurés dans les deux sens, tirages indexés, calendrier, sauvegarde v2 et
//! clôture par `Terminer`. Le banc mathématique est dans `banc_math.rs`.

mod commun;

use commun::*;
use f27_api::{
    Commande, ContextePrevision, Donnees, Graine, Horizon, Lot, Mois, NatureLot, Partie, ResultatMembre,
    empreinte_etat, prevoir_membre,
};
use f27_conseil::Changement;
use f27_core::{Cle, tirage_indexe};
use serde_json::{Value, json};

const TAUX_2: &str = "fiscal.ir.bareme.tranche_2.taux";
const TAUX_3: &str = "fiscal.ir.bareme.tranche_3.taux";
const SEUIL_2: &str = "fiscal.ir.bareme.tranche_2.seuil";
const SEUIL_3: &str = "fiscal.ir.bareme.tranche_3.seuil";
const PARTS_COUPLE: &str = "fiscal.ir.qf.parts_base_couple";
const ELASTICITE: &str = "test.comportement.elasticite";

fn partie_ensemble(graine: u64) -> Partie {
    Partie::creer(donnees_avec_ensemble(), Graine::depuis_u64(graine).unwrap()).unwrap()
}

fn texte(changements: &[(&str, f64)]) -> Lot {
    Lot {
        nature: NatureLot::TexteOrdinaire,
        changements: changements
            .iter()
            .map(|(id, valeur)| Changement {
                id: (*id).to_owned(),
                valeur: *valeur,
            })
            .collect(),
    }
}

fn deposer(changements: &[(&str, f64)]) -> Commande {
    Commande::Deposer {
        lot: texte(changements),
    }
}

fn refus_de(e: f27_api::ErreurMoteur) -> f27_api::Refus {
    match e {
        f27_api::ErreurMoteur::Refus { refus } => *refus,
        autre => panic!("refus structuré attendu, obtenu : {autre}"),
    }
}

fn monde_cache(p: &Partie) -> Value {
    serde_json::from_str(&p.acces_test_monde_cache()).unwrap()
}

// ------------------------------------------------------------------------------------------- calendrier

#[test]
fn calendrier_depuis_les_parametres() {
    let mut p = partie(1);
    let v: Value = serde_json::from_str(&p.vue_joueur().unwrap()).unwrap();
    // Indice 0 : début du mois de jeu 1, juin 2027 (params/jeu/calendrier.yaml, copié dans la fixture).
    assert_eq!(v["mois"], 0);
    assert_eq!(v["date"], json!({"annee": 2027, "mois": 6}));
    assert_eq!(v["trimestre"], json!({"annee": 2027, "trimestre": 2}));
    assert_eq!(v["rang_dans_trimestre"], 3);
    assert_eq!(v["mois_de_resultats"], false);
    p.avancer_mois().unwrap();
    let v: Value = serde_json::from_str(&p.vue_joueur().unwrap()).unwrap();
    assert_eq!(v["date"], json!({"annee": 2027, "mois": 7}));
    assert_eq!(v["rang_dans_trimestre"], 1);
    assert_eq!(v["mois_de_resultats"], true);

    // Sans les paramètres de départ : refus à la création, sans valeur de repli.
    let mut params = json(PARAMS);
    params["parametres"]
        .as_array_mut()
        .unwrap()
        .retain(|x| x["id"] != "jeu.calendrier.depart_mois");
    let d = Donnees::depuis_octets(MENAGES, &octets(&params), TERRITOIRES).unwrap();
    let e = Partie::creer(d, Graine::depuis_u64(1).unwrap()).unwrap_err();
    assert_eq!(e.code(), "DONNEES_INVALIDES");
    // Mois hors de 1 à 12.
    for (id, v) in [
        ("jeu.calendrier.depart_mois", 13),
        ("jeu.calendrier.depart_annee", 1999),
    ] {
        let mut params = json(PARAMS);
        for x in params["parametres"].as_array_mut().unwrap() {
            if x["id"] == id {
                for k in ["centrale", "basse", "haute"] {
                    x[k] = json!(v);
                }
            }
        }
        let d = Donnees::depuis_octets(MENAGES, &octets(&params), TERRITOIRES).unwrap();
        assert_eq!(
            Partie::creer(d, Graine::depuis_u64(1).unwrap())
                .unwrap_err()
                .code(),
            "DONNEES_INVALIDES",
            "{id} = {v}"
        );
    }
}

// ----------------------------------------------------------------------------------------- aveuglement

/// Niveau 1 (compilation) : les doctests `compile_fail` de `f27_api` (lecture de `etat.monde_cache` et de
/// `etat.economie` hors de la crate). Niveau 2 (comportement) : changer le monde caché ne change ni le
/// contexte de prévision, ni la prévision, ni la vue du joueur, ni les prix, ni les bornes, ni l'immédiat.
/// Niveau 3 (structure) : `f27-conseil` ne dépend pas de `f27-api` (Cargo) et ne nomme aucun flux réel
/// (test `aucun_flux_reel` de la crate).
#[test]
fn aveuglement_comportemental() {
    let mut a = partie_ensemble(11);
    let mut b = partie_ensemble(11);
    let z = monde_cache(&a)["z"][0].as_f64().unwrap();
    b.acces_test_remplacer_monde_cache(&[z + 3.0]).unwrap();
    assert_ne!(monde_cache(&a), monde_cache(&b), "le monde caché a bien changé");

    assert_eq!(a.contexte_prevision().unwrap(), b.contexte_prevision().unwrap());
    assert_eq!(a.empreinte_contexte().unwrap(), b.empreinte_contexte().unwrap());
    for h in [Horizon::Ans3, Horizon::Ans10] {
        let pa = a.prevoir(&Lot::base(), h).unwrap();
        let pb = b.prevoir(&Lot::base(), h).unwrap();
        assert_eq!(pa.octets().unwrap(), pb.octets().unwrap(), "{h:?}");
        let lot = texte(&[(TAUX_2, 0.12)]);
        let va = a.prevoir(&lot, h).unwrap();
        let vb = b.prevoir(&lot, h).unwrap();
        assert_eq!(va.octets().unwrap(), vb.octets().unwrap(), "{h:?}");
    }
    assert_eq!(a.vue_joueur().unwrap(), b.vue_joueur().unwrap());
    let c = deposer(&[(TAUX_2, 0.12)]);
    assert_eq!(a.prix(&c).unwrap(), b.prix(&c).unwrap());
    assert_eq!(
        a.bornes_json(TAUX_2, &texte(&[])).unwrap(),
        b.bornes_json(TAUX_2, &texte(&[])).unwrap()
    );
    let lot = texte(&[(TAUX_2, 0.12), (SEUIL_2, 12_000.0)]);
    assert_eq!(a.immediat(&lot).unwrap(), b.immediat(&lot).unwrap());

    // Après un pas, le contexte ne dépend toujours pas du monde caché.
    a.avancer_mois().unwrap();
    b.avancer_mois().unwrap();
    assert_eq!(a.contexte_prevision().unwrap(), b.contexte_prevision().unwrap());
}

#[test]
fn revelation_apres_terminer_seulement() {
    let mut p = partie_ensemble(5);
    assert_eq!(p.revelation().unwrap_err().code(), "PARTIE_EN_COURS");
    assert_eq!(p.ecart_reel_statu_quo().unwrap_err().code(), "PARTIE_EN_COURS");
    for _ in 0..12 {
        p.avancer_mois().unwrap();
    }
    p.terminer().unwrap();
    let r: Value = serde_json::from_str(&p.revelation().unwrap()).unwrap();
    let m = monde_cache(&p);
    assert_eq!(r["parametres"][0]["id"], ELASTICITE);
    assert_eq!(r["parametres"][0]["z"], m["z"][0]);
    assert_eq!(r["parametres"][0]["theta"], m["theta"][0]);
    let q = r["parametres"][0]["quantile_dans_loi_des_conseillers"]
        .as_f64()
        .unwrap();
    assert!(q > 0.0 && q < 1.0);
    let e: Value = serde_json::from_str(&p.ecart_reel_statu_quo().unwrap()).unwrap();
    assert_eq!(e["ecart_recettes_ir_euros"], 0.0, "aucune commande : écart nul");
}

// ----------------------------------------------------------------------------------------- tirages indexés

#[test]
fn monde_cache_par_tirage_indexe() {
    let p = partie(9);
    let m = monde_cache(&p);
    let attendu = tirage_indexe(
        Graine::depuis_u64(9).unwrap(),
        f27_core::flux::MONDE,
        &Cle::Epsilon {
            parametre: ELASTICITE.to_owned(),
        },
    )
    .normale();
    assert_eq!(m["ids"], json!([ELASTICITE]));
    assert_eq!(m["z"][0].as_f64().unwrap().to_bits(), attendu.to_bits());
    // θ* = F⁻¹(Φ(z*)) dans le support de la loi triangulaire [0 ; 0,5].
    let theta = m["theta"][0].as_f64().unwrap();
    assert!((0.0..=0.5).contains(&theta));

    // Ajouter un paramètre incertain ne déplace pas le tirage des autres (indexation par identifiant).
    let mut params = json(PARAMS);
    let mut autre = params["parametres"]
        .as_array()
        .unwrap()
        .iter()
        .find(|x| x["id"] == ELASTICITE)
        .unwrap()
        .clone();
    autre["id"] = json!("test.comportement.autre");
    params["parametres"].as_array_mut().unwrap().push(autre);
    params["parametres"]
        .as_array_mut()
        .unwrap()
        .sort_by(|a, b| a["id"].as_str().unwrap().cmp(b["id"].as_str().unwrap()));
    let d = Donnees::depuis_octets(MENAGES, &octets(&params), TERRITOIRES).unwrap();
    let q = Partie::creer(d, Graine::depuis_u64(9).unwrap()).unwrap();
    let m2 = monde_cache(&q);
    assert_eq!(m2["ids"], json!(["test.comportement.autre", ELASTICITE]));
    assert_eq!(m2["z"][1], m["z"][0]);
    assert_ne!(m2["z"][0], m["z"][0]);

    // Les flux séquentiels ne sont pas consommés par les tirages indexés.
    let r = partie(9);
    assert_eq!(p.etat().flux, r.etat().flux);
}

// ------------------------------------------------------------------------------- parallèle = séquentiel

#[test]
fn parallele_egal_sequentiel() {
    let mut p = partie_ensemble(21);
    p.appliquer(fixer(TAUX_2, 0.12)).unwrap();
    p.avancer_mois().unwrap();
    let octets_ctx = p.contexte_prevision().unwrap();
    let m_total = ContextePrevision::depuis_octets(&octets_ctx)
        .unwrap()
        .nb_membres() as u16;
    assert_eq!(m_total, 30);
    for (lot, h) in [
        (Lot::base(), Horizon::Ans3),
        (Lot::base(), Horizon::Ans10),
        (texte(&[(TAUX_2, 0.15), (SEUIL_2, 12_500.0)]), Horizon::Ans3),
    ] {
        // « Workers » : un fil par membre, dans le désordre, chacun avec sa copie des octets du contexte.
        let fils: Vec<_> = (1..=m_total)
            .rev()
            .map(|m| {
                let ctx = octets_ctx.clone();
                let lot = lot.clone();
                std::thread::spawn(move || {
                    let c = ContextePrevision::depuis_octets(&ctx).unwrap();
                    (m, prevoir_membre(&c, m, &lot, h).unwrap().octets().unwrap())
                })
            })
            .collect();
        let mut resultats: Vec<(u16, Vec<u8>)> = fils.into_iter().map(|f| f.join().unwrap()).collect();
        resultats.sort_by_key(|(m, _)| *m);
        let octets: Vec<Vec<u8>> = resultats.into_iter().map(|(_, o)| o).collect();

        let mut parallele = p.clone();
        if lot.nature != NatureLot::Base {
            let base: Vec<Vec<u8>> = (1..=m_total)
                .map(|m| {
                    let c = ContextePrevision::depuis_octets(&octets_ctx).unwrap();
                    prevoir_membre(&c, m, &Lot::base(), h).unwrap().octets().unwrap()
                })
                .collect();
            parallele.integrer_prevision(&Lot::base(), h, &base).unwrap();
        }
        let a = parallele.integrer_prevision(&lot, h, &octets).unwrap();
        let mut sequentiel = p.clone();
        let b = sequentiel.prevoir(&lot, h).unwrap();
        assert_eq!(a.octets().unwrap(), b.octets().unwrap(), "{h:?}");
        assert_eq!(a.vers_json(), b.vers_json());
        assert_eq!(
            parallele
                .prevision_en_cache(&lot, h)
                .unwrap()
                .unwrap()
                .octets()
                .unwrap(),
            b.octets().unwrap()
        );
        // Résumé d'un membre et contrôle d'ordre : un résultat déplacé est refusé.
        let r = ResultatMembre::depuis_octets(&octets[0]).unwrap();
        let resume: Value = serde_json::from_str(&r.resume_json()).unwrap();
        assert_eq!(resume["m"], 1);
        let mut desordre = octets.clone();
        desordre.swap(0, 1);
        let mut q = p.clone();
        q.integrer_prevision(&Lot::base(), h, &octets_base(&octets_ctx, m_total, h))
            .unwrap();
        assert_eq!(
            q.integrer_prevision(&lot, h, &desordre).unwrap_err().code(),
            "PREVISION_INCOHERENTE"
        );
    }
}

fn octets_base(ctx: &[u8], m_total: u16, h: Horizon) -> Vec<Vec<u8>> {
    let c = ContextePrevision::depuis_octets(ctx).unwrap();
    (1..=m_total)
        .map(|m| prevoir_membre(&c, m, &Lot::base(), h).unwrap().octets().unwrap())
        .collect()
}

#[test]
fn prevision_sans_ensemble_refusee() {
    // Sans `jeu.conseillers.nb_membres` (JEU-001 en brouillon), l'ensemble est vide : refus explicite.
    let mut p = partie(3);
    assert_eq!(
        p.prevoir(&Lot::base(), Horizon::Ans3).unwrap_err().code(),
        "PREVISION_INCOHERENTE"
    );
}

#[test]
fn bandes_degenerees_effet_mecanique() {
    // B3a : aucun comportement ; tous les membres voient la même microsimulation, la bande est dégénérée.
    let mut p = partie_ensemble(8);
    let base = p.prevoir(&Lot::base(), Horizon::Ans3).unwrap();
    let j: Value = serde_json::from_str(&base.vers_json()).unwrap();
    let pts = j["series"][0]["points"].as_array().unwrap();
    assert_eq!(pts.len(), 12);
    for pt in pts {
        assert_eq!(pt["bas"], pt["mediane"]);
        assert_eq!(pt["haut"], pt["mediane"]);
    }
    // Bilan : aucun trimestre joué à l'indice 0.
    assert!(
        p.prevoir(&Lot::base(), Horizon::BilanAnnee)
            .map(
                |x| serde_json::from_str::<Value>(&x.vers_json()).unwrap()["series"][0]["points"]
                    .as_array()
                    .unwrap()
                    .is_empty()
            )
            .unwrap_or(true)
    );
}

// --------------------------------------------------------------------------- coût affiché = coût payé

#[test]
fn cout_affiche_egal_cout_paye() {
    for (id, hausse, baisse) in [(TAUX_2, 0.12, 0.10), (SEUIL_2, 12_000.0, 11_000.0)] {
        for v in [hausse, baisse] {
            let mut p = partie(13);
            let c = deposer(&[(id, v)]);
            let affiche = p.prix(&c).unwrap();
            let immediat = p.prix_immediat(&c).unwrap();
            assert!(affiche.complet && !immediat.complet);
            assert_eq!(immediat.capital_politique.rejet_prevu, None);
            let capital_avant = p.etat().ressources.capital_politique;
            let paye = p.appliquer(c.clone()).unwrap();
            assert_eq!(paye, affiche, "{id} = {v}");
            assert_eq!(p.journal()[0].1.prix, affiche);
            assert_eq!(p.en_attente()[0].prix, affiche);
            p.avancer_mois().unwrap();
            let debite = capital_avant.valeur() - p.etat().ressources.capital_politique.valeur();
            assert_eq!(debite, affiche.capital_politique.total, "{id} = {v}");
            // Le texte est dans la file parlementaire.
            assert_eq!(p.etat().parlement.textes.len(), 1);
            assert_eq!(p.etat().parlement.textes[0].depose_a, Mois(0));
        }
    }
    // Un hôte ne fournit jamais de prix.
    assert_eq!(
        Commande::depuis_json(r#"{"type":"Terminer","prix":{}}"#)
            .unwrap_err()
            .code(),
        "COMMANDE_INVALIDE"
    );
}

// ------------------------------------------------------------------------- refus structurés, deux sens

#[test]
fn bornes_et_refus_dans_les_deux_sens() {
    let p = partie(17);
    for (id, brouillon) in [
        (TAUX_2, vec![]),
        (TAUX_3, vec![]),
        (SEUIL_2, vec![]),
        (SEUIL_3, vec![(SEUIL_2, 12_000.0)]),
        (PARTS_COUPLE, vec![]),
        (TAUX_2, vec![(TAUX_3, 0.25)]),
    ] {
        let lot = texte(&brouillon);
        let b = p.bornes(id, &lot).unwrap();
        let q = b.quantum.unwrap();
        assert!(b.min <= b.valeur_courante && b.valeur_courante <= b.max, "{id}");
        let avec = |v: f64| {
            let mut c = brouillon.clone();
            c.retain(|(x, _)| *x != id);
            c.push((id, v));
            deposer(&c)
        };
        // Bornes acceptées.
        for v in [b.min, b.max] {
            p.prix(&avec(v))
                .unwrap_or_else(|e| panic!("{id} = {v} refusé : {e}"));
        }
        // Au-delà d'un pas : refus qui cite la contrainte de la borne et l'intervalle admissible.
        for (v, borne, limite) in [(b.min - q, "min", b.min), (b.max + q, "max", b.max)] {
            // Bord de la grille du pas (|k| = 2^53, ADR 0003-A1) : pas de valeur au-delà, pas de contrainte.
            if (limite / q).abs() >= 9_007_199_254_740_992.0 {
                assert!(b.contraintes.iter().all(|c| c.borne != borne), "{id} {borne}");
                continue;
            }
            let r = refus_de(p.prix(&avec(v)).unwrap_err());
            assert!(
                matches!(
                    r.motif,
                    f27_api::MotifRefus::HorsBorne | f27_api::MotifRefus::Incoherence
                ),
                "{id} {borne}"
            );
            let contrainte = b.contraintes.iter().find(|c| c.borne == borne).unwrap();
            assert_eq!(
                r.contrainte.as_deref(),
                Some(contrainte.id_contrainte.as_str()),
                "{id} {borne}"
            );
            let adm = r.admissible.unwrap();
            assert_eq!((adm.min, adm.max), (b.min, b.max), "{id} {borne}");
            assert_eq!(r.valeur_demandee, Some(v));
        }
    }
    // Hausse et baisse : un taux de part a les bornes de son unité si rien d'autre ne le contraint.
    let b = p.bornes(TAUX_2, &texte(&[])).unwrap();
    assert!(b.min >= 0.0 && b.max <= 1.0);
}

#[test]
fn refus_structures_codes() {
    let mut p = partie(19);
    let code = |p: &Partie, c: &Commande| refus_de(p.prix(c).unwrap_err()).code_motif();
    assert_eq!(code(&p, &deposer(&[("inconnu.x", 1.0)])), "PARAMETRE_INCONNU");
    assert_eq!(
        code(&p, &deposer(&[("test.jeu.rythme", 1.0)])),
        "PARAMETRE_NON_MODIFIABLE"
    );
    assert_eq!(
        code(&p, &deposer(&[(ELASTICITE, 1.0)])),
        "PARAMETRE_NON_MODIFIABLE"
    );
    assert_eq!(code(&p, &deposer(&[])), "LOT_VIDE");
    assert_eq!(code(&p, &deposer(&[(TAUX_2, 0.123_45)])), "HORS_BORNE");
    assert_eq!(code(&p, &deposer(&[(TAUX_2, 1.5)])), "HORS_BORNE");
    assert_eq!(
        code(&p, &Commande::LancerEtude { question: "q".into() }),
        "QUESTION_INCONNUE"
    );
    assert_eq!(code(&p, &Commande::Terminer), "HORS_CALENDRIER");
    // Lot de prévision dans une commande, doublon : commande invalide.
    let base = Commande::Deposer { lot: Lot::base() };
    assert_eq!(p.prix(&base).unwrap_err().code(), "COMMANDE_INVALIDE");
    assert_eq!(
        p.prix(&deposer(&[(TAUX_2, 0.12), (TAUX_2, 0.13)]))
            .unwrap_err()
            .code(),
        "COMMANDE_INVALIDE"
    );
    // Message d'hôte : « REFUS: » suivi du JSON, toutes les clés présentes.
    let e = p.appliquer(deposer(&[(TAUX_2, 1.5)])).unwrap_err();
    let m = f27_api::message_hote(&e);
    let j: Value = serde_json::from_str(m.strip_prefix("REFUS: ").unwrap()).unwrap();
    for cle in [
        "motif",
        "parametre",
        "contrainte",
        "detail",
        "valeur_demandee",
        "admissible",
        "unite",
        "parametres",
        "ressource",
        "requis",
        "disponible",
        "date_possible",
        "question",
    ] {
        assert!(j.get(cle).is_some(), "clé {cle} absente");
    }
    assert_eq!(j["motif"], "HORS_BORNE");
    assert_eq!(j["contrainte"], "unite.part");
    assert!(p.journal().is_empty(), "un refus n'entre pas au journal");
}

#[test]
fn immediat_effet_mecanique() {
    let p = partie(23);
    let j: Value = serde_json::from_str(&p.immediat(&texte(&[(TAUX_2, 0.12)])).unwrap()).unwrap();
    assert_eq!(j["refus"], Value::Null);
    assert_eq!(
        j["regles"][0],
        json!({"id": TAUX_2, "unite": "part", "avant": 0.11, "apres": 0.12})
    );
    let e = &j["effet_mecanique"];
    assert_eq!(e["nature"], "mecanique_avant_comportements");
    assert!(e["variation_recettes_euros"].as_f64().unwrap() > 0.0);
    assert_eq!(e["foyers_gagnants"], 0.0);
    // Symétrique : la baisse donne une variation de signe opposé et aucun perdant.
    let j: Value = serde_json::from_str(&p.immediat(&texte(&[(TAUX_2, 0.10)])).unwrap()).unwrap();
    assert!(j["effet_mecanique"]["variation_recettes_euros"].as_f64().unwrap() < 0.0);
    assert_eq!(j["effet_mecanique"]["foyers_perdants"], 0.0);
    // Brouillon refusé : refus rempli, pas d'effet.
    let j: Value = serde_json::from_str(&p.immediat(&texte(&[(TAUX_2, 2.0)])).unwrap()).unwrap();
    assert_eq!(j["refus"]["motif"], "HORS_BORNE");
    assert_eq!(j["effet_mecanique"], Value::Null);
}

// ------------------------------------------------------------------------------- clôture et sauvegarde

#[test]
fn cloture_par_terminer() {
    let mut p = partie(29);
    for _ in 0..11 {
        p.avancer_mois().unwrap();
    }
    // Une commande au mois 11, appliquée et payée au pas ; `Terminer` à l'indice 12, file vide (A4b, point 9).
    p.appliquer(fixer(TAUX_2, 0.12)).unwrap();
    p.avancer_mois().unwrap();
    p.terminer().unwrap();
    assert!(p.est_terminee());
    let empreinte = p.empreinte().unwrap();
    assert_eq!(p.avancer_mois().unwrap_err().code(), "PARTIE_TERMINEE");
    assert_eq!(
        refus_de(p.appliquer(fixer(TAUX_2, 0.13)).unwrap_err()).code_motif(),
        "PARTIE_TERMINEE"
    );
    assert_eq!(p.empreinte().unwrap(), empreinte);
    // La clôture survit à la sauvegarde ; le journal garde `Terminer`.
    let sav = p.sauver().unwrap();
    for c in [
        Partie::charger(&sav, donnees()).unwrap(),
        Partie::rejouer(&sav, donnees()).unwrap(),
    ] {
        assert!(c.est_terminee());
        assert_eq!(c.empreinte().unwrap(), empreinte);
        assert_eq!(c.journal().last().unwrap().1.commande, Commande::Terminer);
    }
    // Un pas avec `Terminer` dans les commandes est refusé.
    let q = partie(29);
    let e = f27_api::pas_mensuel(q.etat(), &[validee(Commande::Terminer)], q.donnees()).unwrap_err();
    assert_eq!(e.code(), "PARTIE_TERMINEE");
}

#[test]
fn sauvegarde_v2_avec_textes() {
    let mut p = partie_ensemble(31);
    p.appliquer(deposer(&[(TAUX_2, 0.12)])).unwrap();
    p.avancer_mois().unwrap();
    p.appliquer(deposer(&[(SEUIL_2, 12_000.0), (TAUX_2, 0.1)]))
        .unwrap();
    let sav = p.sauver().unwrap();
    assert_eq!(&sav[8..10], &2u16.to_le_bytes());
    let c = Partie::charger(&sav, donnees_avec_ensemble()).unwrap();
    assert_eq!(c.etat(), p.etat());
    assert_eq!(c.en_attente(), p.en_attente());
    let r = Partie::rejouer(&sav, donnees_avec_ensemble()).unwrap();
    assert_eq!(r.empreintes(), p.empreintes());
    assert_eq!(empreinte_etat(r.etat()).unwrap(), p.empreinte().unwrap());
    // Un prix altéré dans le journal est un rejeu divergent.
    let mut brut = miniz_oxide::inflate::decompress_to_vec_zlib(&sav[10..]).unwrap();
    let journal = r#"[{"mois":0,"commande":{"type":"Deposer","lot":{"nature":"TexteOrdinaire","changements":[{"id":"fiscal.ir.bareme.tranche_2.taux","valeur":0.12}]}}"#;
    assert!(p.journal_json().starts_with(journal), "{}", p.journal_json());
    // Fin du corps : … dernier prix (`complet` = 1) | nombre d'empreintes (1 octet) | 2 × 32 octets.
    let n = brut.len();
    let i = n - 2 * 32 - 1 - 1;
    assert_eq!((brut[i], brut[i + 1]), (1, 2));
    brut[i] = 0;
    let mut alteree = sav[..10].to_vec();
    alteree.extend(miniz_oxide::deflate::compress_to_vec_zlib(&brut, 6));
    match Partie::rejouer(&alteree, donnees_avec_ensemble())
        .map(|_| ())
        .unwrap_err()
    {
        f27_api::ErreurMoteur::RejeuDivergent { mois, .. } => assert_eq!(mois, 1),
        autre => panic!("erreur inattendue : {autre}"),
    }
}
