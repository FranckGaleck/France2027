//! Paquet de données (D11, D15) : lecture, contrôles, empreinte canonique.

mod commun;

use commun::*;
use f27_api::Donnees;
use serde_json::{Value, json};

fn refus(menages: &Value, params: &Value, territoires: &Value) -> String {
    let e = Donnees::depuis_octets(&octets(menages), &octets(params), &octets(territoires)).unwrap_err();
    assert_eq!(e.code(), "DONNEES_INVALIDES", "{e}");
    e.to_string()
}

fn refus_menages(f: impl FnOnce(&mut Value)) -> String {
    let mut m = json(MENAGES);
    f(&mut m);
    refus(&m, &json(PARAMS), &json(TERRITOIRES))
}

fn refus_params(f: impl FnOnce(&mut Value)) -> String {
    let mut p = json(PARAMS);
    f(&mut p);
    refus(&json(MENAGES), &p, &json(TERRITOIRES))
}

#[test]
fn fixtures_lues() {
    let d = donnees();
    assert_eq!(d.millesime(), 2024);
    assert_eq!(d.territoires().len(), 3);
    assert_eq!(d.parametres().len(), 6);
    assert_eq!(d.population().nb_foyers(), 7);
    let noms: Vec<&str> = d
        .population()
        .foyers
        .colonnes
        .iter()
        .map(|c| c.nom.as_str())
        .collect();
    assert_eq!(
        noms,
        [
            "invalidite",
            "personnes_a_charge",
            "quotite_travail",
            "revenu_activite_euros",
            "revenu_patrimoine_euros",
            "situation_familiale"
        ]
    );
}

#[test]
fn empreinte_independante_de_la_mise_en_forme_et_des_libelles() {
    let reference = donnees().empreinte();
    let mut p = json(PARAMS);
    p["parametres"][0]["libelle"] = json!("Autre libellé sans effet");
    p["parametres"][0]["note"] = json!("Autre note");
    let mut t = json(TERRITOIRES);
    t["territoires"][0]["nom"] = json!("Autre nom");
    let mut m = json(MENAGES);
    m["methode"] = json!("autre texte");
    // Ordre de description des colonnes indifférent : la forme canonique les trie par nom.
    m["colonnes_foyers"].as_array_mut().unwrap().reverse();
    let compact = Donnees::depuis_octets(&octets(&m), &octets(&p), &octets(&t)).unwrap();
    assert_eq!(compact.empreinte(), reference);
}

#[test]
fn empreinte_sensible_aux_valeurs() {
    let reference = donnees().empreinte();
    let mut m = json(MENAGES);
    m["foyers"]["revenu_activite_euros"][0] = json!(21001);
    let d = Donnees::depuis_octets(&octets(&m), PARAMS, TERRITOIRES).unwrap();
    assert_ne!(d.empreinte(), reference);
    let mut p = json(PARAMS);
    p["parametres"][3]["centrale"] = json!(0.11);
    p["parametres"][3]["basse"] = json!(0.11);
    p["parametres"][3]["haute"] = json!(0.11);
    let d = Donnees::depuis_octets(MENAGES, &octets(&p), TERRITOIRES).unwrap();
    assert_ne!(d.empreinte(), reference);
}

#[test]
fn menages_refuses() {
    refus_menages(|m| m["format"] = json!("autre"));
    refus_menages(|m| m["version_format"] = json!(2));
    refus_menages(|m| m["menages"]["id"] = json!([1, 3, 2, 4, 5, 6]));
    refus_menages(|m| m["menages"]["territoire"][0] = json!("XX9"));
    refus_menages(|m| m["menages"]["poids"][0] = json!(0.0));
    refus_menages(|m| m["menages"]["poids"][0] = json!(-1.0));
    refus_menages(|m| {
        m["menages"]["poids"]
            .as_array_mut()
            .unwrap()
            .pop()
            .map(|_| ())
            .unwrap()
    });
    refus_menages(|m| m["foyers"]["id"] = json!([1, 2, 3, 3, 5, 6, 7]));
    refus_menages(|m| m["foyers"]["menage"] = json!([0, 2, 1, 2, 3, 4, 5]));
    refus_menages(|m| m["foyers"]["menage"] = json!([0, 0, 2, 2, 3, 4, 5]));
    refus_menages(|m| m["foyers"]["menage"][0] = Value::Null);
    refus_menages(|m| m["foyers"]["revenu_activite_euros"][0] = json!(21000.5));
    refus_menages(|m| m["foyers"]["revenu_activite_euros"][0] = json!(9_007_199_254_740_993i64));
    refus_menages(|m| m["foyers"]["situation_familiale"][0] = json!("inconnue"));
    refus_menages(|m| m["foyers"]["personnes_a_charge"][0] = json!(1.5));
    refus_menages(|m| m["foyers"]["invalidite"][0] = json!(0));
    refus_menages(|m| m["foyers"]["colonne_non_decrite"] = json!([0, 0, 0, 0, 0, 0, 0]));
    refus_menages(|m| {
        m["foyers"].as_object_mut().unwrap().remove("quotite_travail");
    });
    refus_menages(|m| m["foyers"]["quotite_travail"] = json!([1.0]));
    refus_menages(|m| m["colonnes_foyers"][1]["type"] = json!("euros_entiers"));
    refus_menages(|m| m["colonnes_foyers"][2]["type"] = json!("entier"));
    refus_menages(|m| m["colonnes_foyers"][0]["valeurs"] = json!(["a", "a"]));
    refus_menages(|m| m["colonnes_foyers"][1]["type"] = json!("inconnu"));
    refus_menages(|m| m["colonnes_foyers"][1]["nom"] = json!("id"));
}

#[test]
fn null_accepte_dans_une_colonne_generique() {
    // FIS-001 fixera les colonnes exigées, où `null` sera refusé (D15).
    let d = donnees();
    let col = d.population().colonne("revenu_patrimoine_euros").unwrap();
    match col {
        f27_api::population::DonneesColonne::Euros(v) => assert_eq!(v[3], None),
        autre => panic!("type inattendu {}", autre.type_registre()),
    }
}

#[test]
fn params_refuses() {
    refus_params(|p| p["format"] = json!("autre"));
    refus_params(|p| p["parametres"].as_array_mut().unwrap().swap(0, 1));
    refus_params(|p| {
        let a = p["parametres"][0].clone();
        p["parametres"].as_array_mut().unwrap().insert(0, a);
    });
    refus_params(|p| p["parametres"][0]["unite"] = json!("dollars"));
    refus_params(|p| p["parametres"][0]["nature"] = json!("autre"));
    refus_params(|p| {
        p["parametres"][0].as_object_mut().unwrap().remove("nature");
    });
    refus_params(|p| p["parametres"][0]["id"] = json!("Sans.Point.Majuscule"));
    refus_params(|p| p["parametres"][1]["statut"] = json!("hypothese_de_jeu"));
    refus_params(|p| p["parametres"][1]["distribution"] = json!("triangulaire"));
    refus_params(|p| p["parametres"][1]["haute"] = json!(0.5));
    refus_params(|p| p["parametres"][1]["millesime"] = json!(2023));
    refus_params(|p| p["parametres"][4]["basse"] = json!(0.9));
    refus_params(|p| {
        for k in ["centrale", "basse", "haute"] {
            p["parametres"][3][k] = json!(1.5);
        }
    });
}

#[test]
fn territoires_refuses() {
    let mut t = json(TERRITOIRES);
    t["territoires"][1]["id"] = json!("FR1");
    refus(&json(MENAGES), &json(PARAMS), &t);
    let mut t = json(TERRITOIRES);
    t["territoires"] = json!([]);
    refus(&json(MENAGES), &json(PARAMS), &t);
    refus(
        &json(MENAGES),
        &json(PARAMS),
        &json!({"format": "france2027.territoires"}),
    );
    let e = Donnees::depuis_octets(b"{", PARAMS, TERRITOIRES).unwrap_err();
    assert_eq!(e.code(), "DONNEES_INVALIDES");
}
