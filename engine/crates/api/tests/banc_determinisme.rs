//! Banc de déterminisme multi-hôtes du J0 (qa, T16), hôte Rust natif.
//!
//! Protocole et résultats attendus : `tests/determinisme/banc_j0.json`, rejoué à l'identique par pytest, vitest
//! (WASM sous Node) et Playwright (Chromium, Firefox, WebKit). Partie de 24 mois sur le paquet de jeu réel
//! (`data/jeu`, 5 000 foyers), journal de commandes `FixerParametreLegal` sur `fiscal.ir.*`, refus typés,
//! sauver → charger ou rejouer → poursuivre. En cas d'écart, le test affiche la section `attendu` recalculée.
//! Régénération : `uv run --no-sync python tests/determinisme/banc_determinisme.py --ecrire`.

mod commun;

use commun::{CALENDRIER, avec_parametres_jeu};
use f27_api::{Commande, Donnees, Graine, Partie, banc_libm};
use f27_core::ErreurMoteur;
use serde_json::{Map, Value, json};
use std::sync::OnceLock;

const BANC: &str = include_str!("../../../../tests/determinisme/banc_j0.json");
const MENAGES: &[u8] = include_bytes!("../../../../data/jeu/menages.json");
const PARAMS: &[u8] = include_bytes!("../../../../data/jeu/params.json");
const TERRITOIRES: &[u8] = include_bytes!("../../../../data/jeu/territoires.json");
const AUTRES_MENAGES: &[u8] = include_bytes!("../../../tests/fixtures/menages.json");
const AUTRES_PARAMS: &[u8] = include_bytes!("../../../tests/fixtures/params.json");
const AUTRES_TERRITOIRES: &[u8] = include_bytes!("../../../tests/fixtures/territoires.json");
const TAILLE_EMPREINTE: usize = 32;

/// Paquet de jeu, décodé une seule fois (le décodage JSON de 5 000 foyers domine en mode debug).
fn donnees() -> Donnees {
    static PAQUET: OnceLock<Donnees> = OnceLock::new();
    PAQUET
        .get_or_init(|| {
            // Calendrier de repli tant que `data/jeu` ne l'a pas (A4a, point 1).
            let params = avec_parametres_jeu(PARAMS, CALENDRIER);
            Donnees::depuis_octets(MENAGES, &params, TERRITOIRES).expect("paquet de jeu valide")
        })
        .clone()
}

fn autres_donnees() -> Donnees {
    Donnees::depuis_octets(AUTRES_MENAGES, AUTRES_PARAMS, AUTRES_TERRITOIRES).expect("fixtures valides")
}

/// « OK » ou le code de l'erreur typée.
fn issue<T>(r: Result<T, ErreurMoteur>) -> String {
    match r {
        Ok(_) => "OK".to_owned(),
        Err(e) => e.code().to_owned(),
    }
}

/// La commande passe par sa forme JSON d'hôte, comme dans les autres hôtes (une commande illisible y est refusée).
fn appliquer(p: &mut Partie, commande: &Value) -> Result<(), ErreurMoteur> {
    p.appliquer(Commande::depuis_json(&commande.to_string())?)
        .map(|_| ())
}

fn actions(banc: &Value, mois: u64, acceptees_seulement: bool) -> Vec<&Value> {
    banc["actions"]
        .as_array()
        .unwrap()
        .iter()
        .filter(|a| a["mois"].as_u64() == Some(mois) && !(acceptees_seulement && a.get("refus").is_some()))
        .collect()
}

fn entier(banc: &Value, cle: &str) -> u64 {
    banc[cle].as_u64().unwrap()
}

fn texte(banc: &Value, cle: &str) -> String {
    banc[cle].as_str().unwrap().to_owned()
}

fn hex(p: &Partie) -> Vec<String> {
    p.empreintes().iter().map(|e| e.hex()).collect()
}

fn json_de(texte: &str) -> Value {
    serde_json::from_str(texte).unwrap()
}

/// Poursuit une partie reprise au mois `depuis` (commandes de ce mois déjà en attente) jusqu'au mois final + 1.
fn poursuivre(mut p: Partie, banc: &Value, depuis: u64) -> Vec<String> {
    for k in depuis..=entier(banc, "mois_final") {
        if k > depuis {
            for a in actions(banc, k, true) {
                appliquer(&mut p, &a["commande"]).unwrap();
            }
        }
        p.avancer_mois().unwrap();
    }
    hex(&p)
}

/// Empreinte du mois `mois` altérée dans le corps postcard (qui finit par `empreintes: Vec<[u8; 32]>`, D9).
fn historique_altere(sauvegarde: &[u8], mois: u64, mois_final: u64) -> Vec<u8> {
    let mut corps = miniz_oxide::inflate::decompress_to_vec_zlib(&sauvegarde[10..]).unwrap();
    let i = corps.len() - (mois_final + 1 - mois) as usize * TAILLE_EMPREINTE;
    corps[i] ^= 0x01;
    let mut sortie = sauvegarde[..10].to_vec();
    sortie.extend(miniz_oxide::deflate::compress_to_vec_zlib(&corps, 6));
    sortie
}

fn jouer_banc(banc: &Value) -> (Value, Vec<(&'static str, Vec<String>)>) {
    let mois_final = entier(banc, "mois_final");
    let mois_inter = entier(banc, "mois_sauvegarde_intermediaire");
    let graine = Graine::depuis_texte(&texte(banc, "graine_saisie")).unwrap();
    let mut p = Partie::creer(donnees(), graine).unwrap();
    let mut issues = Vec::new();
    let mut sauvegarde_inter = Vec::new();
    for k in 0..=mois_final {
        for a in actions(banc, k, false) {
            issues.push(issue(appliquer(&mut p, &a["commande"])));
        }
        if k == mois_inter {
            sauvegarde_inter = p.sauver().unwrap();
        }
        if k < mois_final {
            p.avancer_mois().unwrap();
        }
    }
    let empreintes = hex(&p);
    let journal = json_de(&p.journal_json());
    let national = json_de(&p.agregat_national_json().unwrap());
    let territoires = json_de(&p.agregats_territoires_json().unwrap());
    let sauvegarde_fin = p.sauver().unwrap();
    let empreinte_suite = p.avancer_mois().unwrap().hex();

    let mut autre = Partie::creer(
        donnees(),
        Graine::depuis_texte(&texte(banc, "graine_autre")).unwrap(),
    )
    .unwrap();
    for k in 0..mois_final {
        for a in actions(banc, k, true) {
            appliquer(&mut autre, &a["commande"]).unwrap();
        }
        autre.avancer_mois().unwrap();
    }

    let reprises = vec![
        (
            "charger_fin",
            poursuivre(
                Partie::charger(&sauvegarde_fin, donnees()).unwrap(),
                banc,
                mois_final,
            ),
        ),
        (
            "rejouer_fin",
            poursuivre(
                Partie::rejouer(&sauvegarde_fin, donnees()).unwrap(),
                banc,
                mois_final,
            ),
        ),
        (
            "charger_intermediaire",
            poursuivre(
                Partie::charger(&sauvegarde_inter, donnees()).unwrap(),
                banc,
                mois_inter,
            ),
        ),
        (
            "rejouer_intermediaire",
            poursuivre(
                Partie::rejouer(&sauvegarde_inter, donnees()).unwrap(),
                banc,
                mois_inter,
            ),
        ),
    ];

    // Version de format inconnue : la suivante (2 est la version courante depuis l'ADR 0003-A4a). Les hôtes
    // Python et web du banc doivent faire de même (qa, à la régénération de banc_j0.json).
    let mut version_2 = sauvegarde_fin.clone();
    version_2[8..10].copy_from_slice(&(f27_api::sauvegarde::VERSION_FORMAT + 1).to_le_bytes());
    let mut magique = sauvegarde_fin.clone();
    magique[0] = b'X';
    let tronquee = &sauvegarde_fin[..sauvegarde_fin.len() / 2];
    let alteree = historique_altere(&sauvegarde_fin, mois_inter, mois_final);
    let mut refus = Map::new();
    for (cas, code) in [
        ("graine_invalide", issue(Graine::depuis_texte("0000-000U"))),
        (
            "paquet_different_charger",
            issue(Partie::charger(&sauvegarde_fin, autres_donnees())),
        ),
        (
            "paquet_different_rejouer",
            issue(Partie::rejouer(&sauvegarde_fin, autres_donnees())),
        ),
        (
            "version_incompatible",
            issue(Partie::charger(&version_2, donnees())),
        ),
        ("magique_alteree", issue(Partie::charger(&magique, donnees()))),
        ("sauvegarde_tronquee", issue(Partie::charger(tronquee, donnees()))),
        (
            "historique_altere_rejouer",
            issue(Partie::rejouer(&alteree, donnees())),
        ),
    ] {
        refus.insert(cas.to_owned(), json!(code));
    }

    let resultat = json!({
        "graine": p.graine().texte(),
        "empreinte_donnees": p.donnees().empreinte().hex(),
        "issues": issues,
        "journal": journal,
        "empreintes": empreintes,
        "empreinte_suite": empreinte_suite,
        "agregat_national_final": national,
        "agregats_territoires_final": territoires,
        "empreintes_graine_autre": hex(&autre),
        "banc_libm": banc_libm().empreinte.hex(),
        "refus_sauvegarde": refus,
    });
    (resultat, reprises)
}

#[test]
fn banc_identique_a_la_reference() {
    let banc: Value = serde_json::from_str(BANC).unwrap();
    let (resultat, reprises) = jouer_banc(&banc);
    assert!(
        resultat == banc["attendu"],
        "banc de déterminisme différent de tests/determinisme/banc_j0.json ; attendu recalculé :\n{}",
        serde_json::to_string_pretty(&resultat).unwrap()
    );
    let mut attendues: Vec<Value> = banc["attendu"]["empreintes"].as_array().unwrap().clone();
    attendues.push(banc["attendu"]["empreinte_suite"].clone());
    for (cas, liste) in reprises {
        assert_eq!(json!(liste), json!(attendues), "reprise {cas}");
    }
}
