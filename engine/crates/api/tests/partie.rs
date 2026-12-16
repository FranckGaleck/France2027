//! Partie, commandes, pas mensuel, sauvegarde et rejeu (D9, D10, D12).

mod commun;

use commun::*;
use f27_api::etat::{ColonneSortie, ValeursSortie};
use f27_api::{Empreinte, Graine, Mois, Partie, empreinte_etat, pas_mensuel};
use f27_core::unites::Euros;
use serde_json::{Value, json};

const TAUX_2: &str = "fiscal.ir.bareme.tranche_2.taux";
const SEUIL_2: &str = "fiscal.ir.bareme.tranche_2.seuil";

/// Partie jouée : 5 mois, commandes aux mois 1 et 3.
fn partie_jouee(graine: u64) -> Partie {
    let mut p = partie(graine);
    for k in 0..5 {
        if k == 1 {
            p.appliquer(fixer(TAUX_2, 0.12)).unwrap();
        }
        if k == 3 {
            p.appliquer(fixer(SEUIL_2, 12_000.0)).unwrap();
            p.appliquer(fixer(TAUX_2, 0.08)).unwrap();
        }
        p.avancer_mois().unwrap();
    }
    p
}

#[test]
fn deux_parties_identiques_memes_empreintes() {
    let a = partie_jouee(2027);
    let b = partie_jouee(2027);
    assert_eq!(a.empreintes(), b.empreintes());
    assert_eq!(a.empreintes().len(), 6);
    let distinctes: std::collections::BTreeSet<_> = a.empreintes().iter().collect();
    assert_eq!(distinctes.len(), 6, "chaque mois a sa propre empreinte");
}

#[test]
fn graine_differente_empreinte_differente() {
    // Mêmes commandes, graines différentes : les empreintes diffèrent à chacun des 6 mois (0 à 5), et chaque
    // partie reste reproductible avec sa graine.
    let a = partie_jouee(1);
    let b = partie_jouee(2);
    assert_eq!(a.empreintes().len(), 6);
    assert_eq!(b.empreintes().len(), 6);
    for (k, (ea, eb)) in a.empreintes().iter().zip(b.empreintes()).enumerate() {
        assert_ne!(ea, eb, "mois {k}");
    }
    assert_eq!(a.journal(), b.journal());
    assert_eq!(partie_jouee(1).empreintes(), a.empreintes());
    assert_eq!(partie_jouee(2).empreintes(), b.empreintes());
}

#[test]
fn pas_mensuel_pur() {
    let p = partie(7);
    let avant = p.etat().clone();
    let cmds = [validee(fixer(TAUX_2, 0.2))];
    let s1 = pas_mensuel(p.etat(), &cmds, p.donnees()).unwrap();
    let s2 = pas_mensuel(p.etat(), &cmds, p.donnees()).unwrap();
    assert_eq!(p.etat(), &avant, "l'état d'entrée n'est pas modifié");
    assert_eq!(empreinte_etat(&s1).unwrap(), empreinte_etat(&s2).unwrap());
    assert_eq!(s1.mois, Mois(1));
    assert_eq!(s1.legislation.taux(TAUX_2).unwrap().valeur(), 0.2);
    // La dernière commande l'emporte pour un même identifiant.
    let s3 = pas_mensuel(
        p.etat(),
        &[validee(fixer(TAUX_2, 0.2)), validee(fixer(TAUX_2, 0.3))],
        p.donnees(),
    )
    .unwrap();
    assert_eq!(s3.legislation.taux(TAUX_2).unwrap().valeur(), 0.3);
    // pas_mensuel revalide les commandes qu'on lui passe directement.
    assert_eq!(
        pas_mensuel(p.etat(), &[validee(fixer(TAUX_2, f64::NAN))], p.donnees())
            .unwrap_err()
            .code(),
        "VALEUR_NON_FINIE"
    );
}

#[test]
fn empreinte_ne_change_qu_au_pas() {
    let mut p = partie(7);
    let e0 = p.empreinte().unwrap();
    p.appliquer(fixer(TAUX_2, 0.2)).unwrap();
    assert_eq!(p.empreinte().unwrap(), e0);
    assert_eq!(p.en_attente().len(), 1);
    let e1 = p.avancer_mois().unwrap();
    assert_ne!(e1, e0);
    assert!(p.en_attente().is_empty());
    assert_eq!(p.journal(), &[(Mois(0), validee(fixer(TAUX_2, 0.2)))]);
}

#[test]
fn commandes_refusees_hors_journal() {
    let mut p = partie(7);
    let code = |p: &mut Partie, c| p.appliquer(c).unwrap_err().code();
    assert_eq!(code(&mut p, fixer("test.inconnu.x", 1.0)), "PARAMETRE_INCONNU");
    assert_eq!(
        code(&mut p, fixer("test.comportement.elasticite", 0.3)),
        "PARAMETRE_NON_LEGAL"
    );
    assert_eq!(code(&mut p, fixer("test.jeu.rythme", 4.0)), "PARAMETRE_NON_LEGAL");
    assert_eq!(code(&mut p, fixer(TAUX_2, f64::NAN)), "VALEUR_NON_FINIE");
    assert_eq!(code(&mut p, fixer(TAUX_2, f64::INFINITY)), "VALEUR_NON_FINIE");
    assert_eq!(
        code(&mut p, fixer(SEUIL_2, f64::NEG_INFINITY)),
        "VALEUR_NON_FINIE"
    );
    assert!(p.journal().is_empty());
    assert!(p.en_attente().is_empty());
}

#[test]
fn fixer_parametre_legal_symetrique() {
    // Mêmes contrôles à la hausse et à la baisse (neutralité, D10).
    let mut p = partie(7);
    p.appliquer(fixer(TAUX_2, 0.1 + 0.05)).unwrap();
    p.appliquer(fixer(TAUX_2, 0.1 - 0.05)).unwrap();
    p.appliquer(fixer(TAUX_2, 1.0)).unwrap();
    p.appliquer(fixer(TAUX_2, 0.0)).unwrap();
    assert_eq!(
        p.appliquer(fixer(TAUX_2, 1.0 + 1e-9)).unwrap_err().code(),
        "VALEUR_HORS_DOMAINE"
    );
    assert_eq!(
        p.appliquer(fixer(TAUX_2, -1e-9)).unwrap_err().code(),
        "VALEUR_HORS_DOMAINE"
    );
    p.appliquer(fixer(SEUIL_2, 10_000.0 + 2_000.0)).unwrap();
    p.appliquer(fixer(SEUIL_2, 10_000.0 - 2_000.0)).unwrap();
    assert_eq!(p.journal().len(), 6);
}

#[test]
fn etat_non_fini_refuse() {
    let p = partie(7);
    let mut etat = p.etat().clone();
    let infini = Euros::nouveau(f64::MAX).unwrap() + Euros::nouveau(f64::MAX).unwrap();
    etat.sorties.colonnes.push(ColonneSortie {
        nom: "essai_euros".into(),
        valeurs: ValeursSortie::Euros(vec![infini]),
    });
    assert_eq!(empreinte_etat(&etat).unwrap_err().code(), "VALEUR_NON_FINIE");
}

#[test]
fn sauver_charger_rejouer() {
    let mut p = partie_jouee(2027);
    // Une commande en attente au mois courant est conservée par la sauvegarde.
    p.appliquer(fixer(TAUX_2, 0.2)).unwrap();
    let octets_sav = p.sauver().unwrap();
    assert_eq!(&octets_sav[..8], b"F2027SAV");
    assert_eq!(&octets_sav[8..10], &2u16.to_le_bytes());

    let c = Partie::charger(&octets_sav, donnees()).unwrap();
    assert_eq!(c.empreintes(), p.empreintes());
    assert_eq!(c.journal(), p.journal());
    assert_eq!(c.en_attente(), p.en_attente());
    assert_eq!(c.etat(), p.etat());

    let r = Partie::rejouer(&octets_sav, donnees()).unwrap();
    assert_eq!(r.empreintes(), p.empreintes());
    assert_eq!(r.en_attente(), p.en_attente());

    // Les trois parties continuent à l'identique.
    let mut suites: Vec<Partie> = vec![p, c, r];
    let e: Vec<Empreinte> = suites.iter_mut().map(|x| x.avancer_mois().unwrap()).collect();
    assert!(e.windows(2).all(|w| w[0] == w[1]));
    // Sauver est déterministe.
    assert_eq!(suites[0].sauver().unwrap(), suites[1].sauver().unwrap());
}

/// Décompresse, applique `f` au corps postcard brut, recompresse.
fn alterer_corps(sav: &[u8], f: impl FnOnce(&mut Vec<u8>)) -> Vec<u8> {
    let mut brut = miniz_oxide::inflate::decompress_to_vec_zlib(&sav[10..]).unwrap();
    f(&mut brut);
    let mut sortie = sav[..10].to_vec();
    sortie.extend(miniz_oxide::deflate::compress_to_vec_zlib(&brut, 6));
    sortie
}

#[test]
fn rejeu_divergent_detecte() {
    let p = partie_jouee(2027);
    let sav = p.sauver().unwrap();
    // Les empreintes sont en fin de corps : 6 × 32 octets. On altère celle du mois 2.
    let alteree = alterer_corps(&sav, |b| {
        let n = b.len();
        b[n - 6 * 32 + 2 * 32] ^= 1;
    });
    // charger ne relit que l'instantané : il accepte.
    assert!(Partie::charger(&alteree, donnees()).is_ok());
    match Partie::rejouer(&alteree, donnees()).unwrap_err() {
        f27_api::ErreurMoteur::RejeuDivergent {
            mois,
            attendue,
            obtenue,
        } => {
            assert_eq!(mois, 2);
            assert_eq!(obtenue, p.empreintes()[2]);
            assert_ne!(attendue, obtenue);
        }
        autre => panic!("erreur inattendue : {autre}"),
    }
}

#[test]
fn sauvegardes_refusees() {
    let p = partie_jouee(2027);
    let sav = p.sauver().unwrap();
    let code = |o: &[u8]| Partie::charger(o, donnees()).unwrap_err().code();
    let code_rejeu = |o: &[u8]| Partie::rejouer(o, donnees()).unwrap_err().code();

    for version in [0u16, 1, 3, 65535] {
        let mut v = sav.clone();
        v[8..10].copy_from_slice(&version.to_le_bytes());
        assert_eq!(code(&v), "VERSION_INCOMPATIBLE");
        assert_eq!(code_rejeu(&v), "VERSION_INCOMPATIBLE");
    }
    let mut magique = sav.clone();
    magique[0] = b'X';
    assert_eq!(code(&magique), "SAUVEGARDE_INVALIDE");
    assert_eq!(code(&sav[..9]), "SAUVEGARDE_INVALIDE");
    assert_eq!(code(&sav[..sav.len() - 5]), "SAUVEGARDE_INVALIDE");
    let mut zlib = sav.clone();
    let n = zlib.len();
    zlib[n / 2] ^= 0xFF;
    assert_eq!(code(&zlib), "SAUVEGARDE_INVALIDE");
    // Instantané incohérent avec son empreinte : un bit du dernier poids de ménage.
    let instantane = alterer_corps(&sav, |b| {
        let cible = 10.0f64.to_le_bytes();
        let i = b.windows(8).rposition(|w| w == cible).unwrap();
        b[i] ^= 1;
    });
    assert_eq!(code(&instantane), "SAUVEGARDE_INVALIDE");
    let trop = alterer_corps(&sav, |b| b.push(0));
    assert_eq!(code(&trop), "SAUVEGARDE_INVALIDE");

    // Paquet de données différent.
    let mut m: Value = json(MENAGES);
    m["foyers"]["revenu_activite_euros"][0] = json!(21001);
    let autre = f27_api::Donnees::depuis_octets(&octets(&m), PARAMS, TERRITOIRES).unwrap();
    assert_eq!(
        Partie::charger(&sav, autre.clone()).unwrap_err().code(),
        "PAQUET_DIFFERENT"
    );
    assert_eq!(
        Partie::rejouer(&sav, autre).unwrap_err().code(),
        "PAQUET_DIFFERENT"
    );
}

#[test]
fn agregats_fis001() {
    let p = partie(2027);
    let t = p.agregats_territoires();
    let ids: Vec<&str> = t.iter().map(|a| a.id.as_str()).collect();
    assert_eq!(ids, ["FR1", "FRK", "FRY"]);
    let nombres: Vec<u32> = t.iter().map(|a| a.foyers_synthetiques).collect();
    assert_eq!(nombres, [3, 3, 1]);
    // Un foyer prend le poids de son ménage : le ménage 3 (95,25) a deux foyers.
    let poids: Vec<f64> = t.iter().map(|a| a.foyers_representes.valeur()).collect();
    assert_eq!(poids, [812.5 + 1204.0 + 10.0, 95.25 + 95.25 + 300.0, 50.0]);

    // Foyers de la fixture = cas types C1, C3, C8, C4, C9, C10, C7 (2024) de la fiche FIS-001.
    let sf: Value = serde_json::from_str(&p.sorties_foyers_json().unwrap()).unwrap();
    assert_eq!(sf["id"], json!([1, 2, 3, 4, 5, 6, 7]));
    assert_eq!(sf["poids"][3], json!(95.25));
    assert_eq!(sf.as_object().unwrap().len(), 2 + 9);
    assert_eq!(
        sf["ir_droits_simples_euros"],
        json!([1588.0, 3085.0, 3799.0, 2441.0, 1996.0, 4665.0, 646.0])
    );
    assert_eq!(sf["parts_fiscales"], json!([1.0, 3.0, 2.5, 2.0, 1.5, 1.0, 1.0]));
    assert_eq!(sf["tranche_marginale"], json!([2, 2, 2, 2, 2, 3, 2]));
    assert_eq!(
        sf["revenu_apres_ir_euros"],
        json!([28412.0, 66915.0, 62868.0, 47559.0, 34671.0, 45335.0, 24354.0])
    );
    assert_eq!(sf["revenu_fiscal_reference_euros"][1], json!(63_000.0 + 1_200.0));

    // Totaux : somme pondérée dans l'ordre des foyers (D7) ; national = somme des territoires dans l'ordre.
    let fr1 = ((0.0 + 1588.0 * 812.5) + 3085.0 * 1204.0) + 646.0 * 10.0;
    let frk = ((0.0 + 3799.0 * 95.25) + 2441.0 * 95.25) + 1996.0 * 300.0;
    let fry = 0.0 + 4665.0 * 50.0;
    let totaux: Vec<f64> = t
        .iter()
        .map(|a| a.ir_droits_simples_total_euros.unwrap().valeur())
        .collect();
    assert_eq!(totaux, [fr1, frk, fry]);
    let medianes: Vec<f64> = t
        .iter()
        .map(|a| a.revenu_apres_ir_median_euros.unwrap().valeur())
        .collect();
    assert_eq!(medianes, [66915.0, 34671.0, 45335.0]);

    let n = p.agregat_national();
    assert_eq!(n.foyers_synthetiques, 7);
    assert_eq!(n.foyers_representes.valeur(), poids[0] + poids[1] + poids[2]);
    assert_eq!(
        n.ir_droits_simples_total_euros.unwrap().valeur().to_bits(),
        ((0.0 + fr1) + frk + fry).to_bits()
    );
    assert_eq!(n.revenu_apres_ir_median_euros.unwrap().valeur(), 62868.0);

    let jt: Value = serde_json::from_str(&p.agregats_territoires_json().unwrap()).unwrap();
    assert_eq!(
        jt[2],
        json!({"id": "FRY", "foyers_synthetiques": 1, "foyers_representes": 50.0,
               "revenu_apres_ir_median_euros": 45335.0, "ir_droits_simples_total_euros": fry})
    );
    let jn: Value = serde_json::from_str(&p.agregat_national_json().unwrap()).unwrap();
    assert!(jn.get("id").is_none());
}

#[test]
fn json_des_hotes() {
    let p = partie_jouee(2027);
    let e: Vec<String> = serde_json::from_str(&p.empreintes_json()).unwrap();
    assert_eq!(e.len(), 6);
    assert_eq!(e[5], p.empreinte().unwrap().hex());
    let j: Value = serde_json::from_str(&p.journal_json()).unwrap();
    assert_eq!(
        j[0],
        json!({"mois": 1, "commande": {"type": "FixerParametreLegal", "id": TAUX_2, "valeur": 0.12},
               "prix": {"capital_politique": {"base": 0, "rejet_prevu": 0, "ralliement": 0, "total": 0},
                        "capacite": {"points": 0, "debut": null, "liberation": null},
                        "places": {"nombre": 0, "jusqu_a": null}, "depense_euros": 0.0, "complet": true}})
    );
    assert_eq!(j.as_array().unwrap().len(), 3);
    assert_eq!(Graine::depuis_u64(2027).unwrap().texte(), p.graine().texte());
}
