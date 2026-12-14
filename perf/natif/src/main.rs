//! Banc natif : temps de création d'une partie, d'un pas mensuel et des agrégats, sur le paquet réel.
//!
//! Usage : `f27-perf-natif <dossier data/jeu> <graine> <mois> <répétitions agrégats> <commande A> <commande B>`.
//! Chaque mois, la commande A (mois pairs) ou B (mois impairs) est appliquée, puis le pas est chronométré
//! (`Partie::avancer_mois`, empreinte comprise). Sortie : un objet JSON sur la sortie standard, durées en ns.
//! L'horloge sert au banc seulement : le moteur n'en lit aucune.

use std::fs;
use std::path::Path;
use std::time::Instant;

use f27_api::{Commande, Donnees, Graine, Partie, empreinte_etat, pas_mensuel};

fn lire(dossier: &Path, nom: &str) -> Vec<u8> {
    fs::read(dossier.join(nom)).unwrap_or_else(|e| panic!("lecture de {nom} : {e}"))
}

fn liste(v: &[u128]) -> String {
    let morceaux: Vec<String> = v.iter().map(|x| x.to_string()).collect();
    format!("[{}]", morceaux.join(","))
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    assert!(
        args.len() == 7,
        "usage : dossier graine mois repetitions commandeA commandeB"
    );
    let dossier = Path::new(&args[1]);
    let graine = Graine::depuis_texte(&args[2]).expect("graine");
    let mois: usize = args[3].parse().expect("mois");
    let reps: usize = args[4].parse().expect("répétitions");
    let commandes = [
        Commande::depuis_json(&args[5]).expect("commande A"),
        Commande::depuis_json(&args[6]).expect("commande B"),
    ];
    let (menages, params, territoires) = (
        lire(dossier, "menages.json"),
        lire(dossier, "params.json"),
        lire(dossier, "territoires.json"),
    );

    // Création : lecture du paquet (contrôles, empreinte) puis état initial.
    let mut creation = Vec::with_capacity(reps);
    let mut partie = None;
    for _ in 0..reps {
        let t = Instant::now();
        let d = Donnees::depuis_octets(&menages, &params, &territoires).expect("paquet");
        let p = Partie::creer(d, graine).expect("partie");
        creation.push(t.elapsed().as_nanos());
        partie = Some(p);
    }
    let mut partie = partie.expect("au moins une répétition");

    let mut pas = Vec::with_capacity(mois);
    let mut empreinte = String::new();
    for k in 0..mois {
        partie.appliquer(commandes[k % 2].clone()).expect("commande");
        let t = Instant::now();
        let e = partie.avancer_mois().expect("pas");
        pas.push(t.elapsed().as_nanos());
        empreinte = e.hex();
    }

    // Décomposition d'un pas (sans commande) : copie de l'état, pas complet (copie et calcul des sorties),
    // empreinte de l'état. Mesurée sur l'état final, sans modifier la partie.
    let mut copie = Vec::with_capacity(reps);
    let mut pas_seul = Vec::with_capacity(reps);
    let mut empreinte_seule = Vec::with_capacity(reps);
    for _ in 0..reps {
        let t = Instant::now();
        std::hint::black_box(partie.etat().clone());
        copie.push(t.elapsed().as_nanos());
        let t = Instant::now();
        let suivant = pas_mensuel(partie.etat(), &[], partie.donnees()).expect("pas");
        pas_seul.push(t.elapsed().as_nanos());
        let t = Instant::now();
        std::hint::black_box(empreinte_etat(&suivant).expect("empreinte"));
        empreinte_seule.push(t.elapsed().as_nanos());
    }
    let taille_sauvegarde = partie.sauver().expect("sauvegarde").len();

    let chrono = |f: &dyn Fn() -> usize| -> Vec<u128> {
        (0..reps)
            .map(|_| {
                let t = Instant::now();
                std::hint::black_box(f());
                t.elapsed().as_nanos()
            })
            .collect()
    };
    let territoires_json = chrono(&|| partie.agregats_territoires_json().expect("agrégats").len());
    let national_json = chrono(&|| partie.agregat_national_json().expect("agrégat").len());
    let foyers_json = chrono(&|| partie.sorties_foyers_json().expect("foyers").len());

    println!(
        "{{\"creation_ns\":{},\"pas_ns\":{},\"agregats_territoires_ns\":{},\"agregat_national_ns\":{},\"sorties_foyers_ns\":{},\"copie_etat_ns\":{},\"pas_sans_empreinte_ns\":{},\"empreinte_etat_ns\":{},\"taille_sauvegarde_octets\":{},\"empreinte_finale\":\"{}\",\"mois\":{}}}",
        liste(&creation),
        liste(&pas),
        liste(&territoires_json),
        liste(&national_json),
        liste(&foyers_json),
        liste(&copie),
        liste(&pas_seul),
        liste(&empreinte_seule),
        taille_sauvegarde,
        empreinte,
        partie.mois().valeur()
    );
}
