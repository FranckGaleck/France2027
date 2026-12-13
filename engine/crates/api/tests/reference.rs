//! Partie de référence (D4) : `engine/tests/reference/partie_j0.json`, lue aussi par pytest et Playwright.
//!
//! En cas d'écart, le test affiche le contenu recalculé du fichier. Toute modification du fichier est
//! justifiée dans le message de commit.

mod commun;

use commun::*;
use f27_api::{Commande, Graine, Partie, banc_libm};
use serde_json::{Value, json};

struct Reference {
    graine: String,
    mois_final: u32,
    journal: Vec<(u32, Commande)>,
}

fn lire_reference() -> (Value, Reference) {
    let v: Value = serde_json::from_str(REFERENCE).unwrap();
    let journal = v["journal"]
        .as_array()
        .unwrap()
        .iter()
        .map(|l| {
            let mois = l["mois"].as_u64().unwrap() as u32;
            (mois, Commande::depuis_json(&l["commande"].to_string()).unwrap())
        })
        .collect();
    let r = Reference {
        graine: v["graine"].as_str().unwrap().to_owned(),
        mois_final: v["mois_final"].as_u64().unwrap() as u32,
        journal,
    };
    (v, r)
}

/// Joue la partie de référence : au mois k, applique les commandes datées k, puis avance.
fn jouer(r: &Reference) -> Partie {
    let mut p = Partie::creer(donnees(), Graine::depuis_texte(&r.graine).unwrap()).unwrap();
    for k in 0..r.mois_final {
        for (m, c) in &r.journal {
            if *m == k {
                p.appliquer(c.clone()).unwrap();
            }
        }
        p.avancer_mois().unwrap();
    }
    p
}

fn recalcule(attendu: &Value, p: &Partie) -> Value {
    let mut v = attendu.clone();
    v["empreinte_donnees"] = json!(p.donnees().empreinte().hex());
    v["empreintes"] = json!(p.empreintes().iter().map(|e| e.hex()).collect::<Vec<_>>());
    v["banc_libm"]["empreinte"] = json!(banc_libm().empreinte.hex());
    v
}

#[test]
fn partie_de_reference() {
    let (attendu, r) = lire_reference();
    assert!(r.journal.len() >= 2, "journal de référence non vide");
    let p = jouer(&r);
    let obtenu = recalcule(&attendu, &p);
    assert!(
        obtenu == attendu,
        "empreintes de référence différentes ; contenu recalculé :\n{}",
        serde_json::to_string_pretty(&obtenu).unwrap()
    );
}

#[test]
fn banc_libm_stable() {
    let (attendu, _) = lire_reference();
    let b = banc_libm();
    assert_eq!(b.sorties.len(), 5 * 4096);
    assert!(b.sorties.iter().all(|x| x.is_finite()));
    assert_eq!(
        b.empreinte.hex(),
        attendu["banc_libm"]["empreinte"].as_str().unwrap()
    );
    assert_eq!(banc_libm(), b);
}

#[test]
fn sauvegarde_de_reference_v1() {
    // Sauvegarde conservée de la version de format 1 (D9) : elle doit se charger et se rejouer.
    let (attendu, r) = lire_reference();
    let empreintes: Vec<&str> = attendu["empreintes"]
        .as_array()
        .unwrap()
        .iter()
        .map(|e| e.as_str().unwrap())
        .collect();
    for p in [
        Partie::charger(SAUVEGARDE_V1, donnees()).unwrap(),
        Partie::rejouer(SAUVEGARDE_V1, donnees()).unwrap(),
    ] {
        assert_eq!(p.mois().valeur(), r.mois_final);
        let hex: Vec<String> = p.empreintes().iter().map(|e| e.hex()).collect();
        assert_eq!(hex, empreintes);
        assert_eq!(p.journal().len(), r.journal.len());
    }
}
