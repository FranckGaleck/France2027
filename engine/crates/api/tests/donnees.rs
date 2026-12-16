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

/// Indice d'un paramètre de la fixture par identifiant.
fn indice(p: &Value, id: &str) -> usize {
    p["parametres"]
        .as_array()
        .unwrap()
        .iter()
        .position(|x| x["id"] == id)
        .unwrap()
}

/// Fixe centrale, basse et haute d'un paramètre de la fixture.
fn poser(p: &mut Value, id: &str, v: Value) {
    let i = indice(p, id);
    for k in ["centrale", "basse", "haute"] {
        p["parametres"][i][k] = v.clone();
    }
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
    assert_eq!(d.parametres().len(), 41);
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
            "ancien_parent_isole",
            "autres_revenus_nets_euros",
            "charges_deductibles_euros",
            "complement_rfr_euros",
            "invalidite",
            "nb_declarants_65_ans_ou_plus",
            "nb_enfants_charge",
            "parent_isole",
            "pensions_declarant1_euros",
            "pensions_declarant2_euros",
            "personnes_a_charge",
            "quotite_travail",
            "revenu_activite_euros",
            "revenu_patrimoine_euros",
            "salaires_declarant1_euros",
            "salaires_declarant2_euros",
            "situation_familiale",
            "zone_outre_mer"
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
    poser(&mut p, "fiscal.ir.bareme.tranche_2.taux", json!(0.12));
    let d = Donnees::depuis_octets(MENAGES, &octets(&p), TERRITOIRES).unwrap();
    assert_ne!(d.empreinte(), reference);
    // Valeur légale ramenée à sa forme canonique (A1) : même empreinte pour 0,11 écrit autrement.
    let mut p = json(PARAMS);
    poser(
        &mut p,
        "fiscal.ir.bareme.tranche_2.taux",
        json!(0.11000000000000001),
    );
    let d = Donnees::depuis_octets(MENAGES, &octets(&p), TERRITOIRES).unwrap();
    assert_eq!(d.empreinte(), reference);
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
    // Colonne hors des entrées de FIS-001 : `null` y reste admis (D15).
    let d = donnees();
    let col = d.population().colonne("revenu_patrimoine_euros").unwrap();
    match col {
        f27_api::population::DonneesColonne::Euros(v) => assert_eq!(v[3], None),
        autre => panic!("type inattendu {}", autre.type_registre()),
    }
}

#[test]
fn params_refuses() {
    const TAUX_2: &str = "fiscal.ir.bareme.tranche_2.taux";
    const SEUIL_2: &str = "fiscal.ir.bareme.tranche_2.seuil";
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
    refus_params(|p| {
        let i = indice(p, TAUX_2);
        p["parametres"][i]["statut"] = json!("hypothese_de_jeu");
    });
    refus_params(|p| {
        let i = indice(p, TAUX_2);
        p["parametres"][i]["distribution"] = json!("triangulaire");
    });
    refus_params(|p| {
        let i = indice(p, TAUX_2);
        p["parametres"][i]["haute"] = json!(0.5);
    });
    refus_params(|p| {
        let i = indice(p, TAUX_2);
        p["parametres"][i]["millesime"] = json!(2023);
    });
    refus_params(|p| {
        let i = indice(p, "test.comportement.elasticite");
        p["parametres"][i]["basse"] = json!(0.9);
    });
    refus_params(|p| poser(p, TAUX_2, json!(1.5)));
    // Pas de la loi (A1).
    refus_params(|p| poser(p, TAUX_2, json!(0.11005)));
    refus_params(|p| poser(p, SEUIL_2, json!(11497.5)));
    refus_params(|p| poser(p, "fiscal.ir.qf.majoration_parent_isole", json!(0.3)));
    // Cohérence de la législation de FIS-001.
    refus_params(|p| poser(p, SEUIL_2, json!(0)));
    refus_params(|p| poser(p, "fiscal.ir.bareme.tranche_1.seuil", json!(1)));
    refus_params(|p| poser(p, "fiscal.ir.abattement_pensions.minimum", json!(5000)));
    refus_params(|p| poser(p, "fiscal.ir.abattement_age.montant_2", json!(3000)));
    refus_params(|p| poser(p, "fiscal.ir.qf.parts_base_personne_seule", json!(2.25)));
    refus_params(|p| poser(p, "fiscal.ir.qf.plafond_demi_part", json!(-1)));
    // Séries du barème de même longueur : un taux sans seuil.
    let message = refus_params(|p| {
        let i = indice(p, SEUIL_2);
        p["parametres"].as_array_mut().unwrap().remove(i);
    });
    assert!(
        message.contains("FIS-001") || message.contains("série"),
        "{message}"
    );
    // Paramètre de FIS-001 absent.
    refus_params(|p| {
        let i = indice(p, "fiscal.ir.decote.taux");
        p["parametres"].as_array_mut().unwrap().remove(i);
    });
}

#[test]
fn colonnes_fis001_exigees_et_coherentes() {
    refus_menages(|m| m["foyers"]["salaires_declarant1_euros"][0] = Value::Null);
    refus_menages(|m| m["foyers"]["nb_enfants_charge"][2] = Value::Null);
    refus_menages(|m| m["foyers"]["zone_outre_mer"][0] = Value::Null);
    refus_menages(|m| {
        m["foyers"]
            .as_object_mut()
            .unwrap()
            .remove("complement_rfr_euros");
        let cf = m["colonnes_foyers"].as_array_mut().unwrap();
        cf.retain(|c| c["nom"] != "complement_rfr_euros");
    });
    // Type différent de celui de la fiche.
    refus_menages(|m| {
        for c in m["colonnes_foyers"].as_array_mut().unwrap() {
            if c["nom"] == "parent_isole" {
                c["type"] = json!("entier");
            }
        }
        m["foyers"]["parent_isole"] = json!([0, 0, 0, 1, 0, 0, 0]);
    });
    // Code déclaré hors de la liste de la fiche, même inutilisé.
    refus_menages(|m| {
        m["colonnes_foyers"][0]["valeurs"]
            .as_array_mut()
            .unwrap()
            .push(json!("divorce"));
    });
    // Contraintes de cohérence des foyers.
    refus_menages(|m| m["foyers"]["parent_isole"][1] = json!(true)); // couple
    refus_menages(|m| m["foyers"]["ancien_parent_isole"][3] = json!(true)); // avec T
    refus_menages(|m| m["foyers"]["ancien_parent_isole"][2] = json!(true)); // veuf avec enfant
    refus_menages(|m| m["foyers"]["nb_enfants_charge"][0] = json!(13));
    refus_menages(|m| m["foyers"]["nb_declarants_65_ans_ou_plus"][0] = json!(2));
    refus_menages(|m| m["foyers"]["salaires_declarant2_euros"][0] = json!(100));
    refus_menages(|m| m["foyers"]["pensions_declarant1_euros"][0] = json!(-1));
    refus_menages(|m| m["foyers"]["zone_outre_mer"][0] = json!("guyane_mayotte")); // métropole
    refus_menages(|m| m["foyers"]["zone_outre_mer"][5] = json!("metropole")); // FRY
    // Autres revenus : signe quelconque admis.
    let mut m = json(MENAGES);
    m["foyers"]["autres_revenus_nets_euros"][0] = json!(-4000);
    assert!(Donnees::depuis_octets(&octets(&m), PARAMS, TERRITOIRES).is_ok());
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

/// Ajoute deux paramètres de `P` (`test.a.haut`, `test.a.bas`) et une contrainte `haut ≥ bas` (A6, point 1).
fn avec_contrainte(p: &mut Value) {
    let modele = p["parametres"][indice(p, "test.comportement.elasticite")].clone();
    let ps = p["parametres"].as_array_mut().unwrap();
    for (id, a, c, b) in [("test.a.bas", 0.1, 0.3, 0.5), ("test.a.haut", 0.2, 0.6, 1.0)] {
        let mut x = modele.clone();
        x["id"] = json!(id);
        x["basse"] = json!(a);
        x["centrale"] = json!(c);
        x["haute"] = json!(b);
        ps.push(x);
    }
    ps.sort_by(|x, y| x["id"].as_str().unwrap().cmp(y["id"].as_str().unwrap()));
    p["contraintes_tirage"] = json!([
        {"id": "test.r1", "a": "test.a.haut", "relation": "superieur_ou_egal", "b": "test.a.bas"}
    ]);
}

fn donnees_de(p: &Value) -> Donnees {
    Donnees::depuis_octets(MENAGES, &octets(p), TERRITOIRES).unwrap()
}

/// A6, points 1, 2 et 6 : lecture de `contraintes_tirage` et des champs d'étude ; refus au chargement.
#[test]
fn contraintes_et_champs_d_etude() {
    let mut p = json(PARAMS);
    avec_contrainte(&mut p);
    let d = donnees_de(&p);
    assert_eq!(d.contraintes().len(), 1);
    assert_eq!(d.contraintes()[0].a, "test.a.haut");
    // Les contraintes entrent dans la forme canonique hachée.
    assert_ne!(d.empreinte(), donnees().empreinte());

    // Refus : relation inconnue, identifiant hors de P, paramètre légal, centrales qui violent, a = b, tri.
    for (champ, valeur) in [
        ("relation", json!("inferieur")),
        ("a", json!("test.absent")),
        ("b", json!("fiscal.ir.decote.taux")),
        ("b", json!("test.a.haut")),
    ] {
        let mut q = p.clone();
        q["contraintes_tirage"][0][champ] = valeur;
        let m = refus(&json(MENAGES), &q, &json(TERRITOIRES));
        assert!(m.contains("contraintes_tirage"), "{m}");
    }
    let mut q = p.clone();
    q["contraintes_tirage"][0]["a"] = json!("test.a.bas");
    q["contraintes_tirage"][0]["b"] = json!("test.a.haut");
    assert!(refus(&json(MENAGES), &q, &json(TERRITOIRES)).contains("centrales"));
    let mut q = p.clone();
    let c = q["contraintes_tirage"][0].clone();
    q["contraintes_tirage"] = json!([c.clone(), c]);
    assert!(refus(&json(MENAGES), &q, &json(TERRITOIRES)).contains("triées"));

    // Champs d'étude : lus sur P, triés ; refusés ailleurs ou mal formés.
    let i = indice(&p, "test.a.bas");
    let mut q = p.clone();
    q["parametres"][i]["question_etude"] = json!("elasticites_emploi");
    q["parametres"][i]["localisation_c2"] = json!(["prix.inflation", "chomage.taux"]);
    let d = donnees_de(&q);
    let x = d.parametres().iter().find(|x| x.id == "test.a.bas").unwrap();
    assert_eq!(x.question_etude.as_deref(), Some("elasticites_emploi"));
    assert_eq!(x.localisation_c2, vec!["chomage.taux", "prix.inflation"]);
    assert_ne!(d.empreinte(), donnees_de(&p).empreinte());
    for (champ, valeur) in [
        ("question_etude", json!("Q")),
        ("question_etude", json!("1abc")),
        ("localisation_c2", json!([])),
        ("localisation_c2", json!(["pib.croissance_annuelle"])),
        ("localisation_c2", json!(["chomage.taux", "chomage.taux"])),
        ("indexation", json!("prix")),
    ] {
        let mut q = p.clone();
        q["parametres"][i][champ] = valeur;
        refus(&json(MENAGES), &q, &json(TERRITOIRES));
    }
    let legal = indice(&p, "fiscal.ir.decote.taux");
    for (champ, valeur) in [
        ("question_etude", json!("decote")),
        ("localisation_c2", json!(["chomage.taux"])),
        ("indexation", json!("smic")),
        ("indexation", json!("salaires")),
    ] {
        let mut q = p.clone();
        q["parametres"][legal][champ] = valeur;
        refus(&json(MENAGES), &q, &json(TERRITOIRES));
    }
    let mut q = p.clone();
    q["parametres"][legal]["indexation"] = json!("prix");
    let d = donnees_de(&q);
    let x = d
        .parametres()
        .iter()
        .find(|x| x.id == "fiscal.ir.decote.taux")
        .unwrap();
    assert_eq!(x.indexation, f27_api::parametres::Indexation::Prix);
}
