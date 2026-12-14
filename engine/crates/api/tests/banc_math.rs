//! Banc mathématique (ADR 0003-A4a, point 7) : `erfc`, `Φ`, `Φ⁻¹`, quantiles, Cholesky, quantile de type 7 et
//! tirages indexés. Référence partagée avec pytest et vitest (WASM) : `engine/tests/reference/banc_math.json`.
//! Une divergence entre hôtes se voit ici indépendamment du modèle.

use f27_api::banc_math;
use serde_json::Value;

const REFERENCE: &str = include_str!("../../../tests/reference/banc_math.json");

#[test]
fn banc_math_stable_et_conforme() {
    let r: Value = serde_json::from_str(REFERENCE).unwrap();
    let b = banc_math().unwrap();
    assert_eq!(banc_math().unwrap(), b, "deux appels, mêmes sorties");
    assert!(b.sorties.iter().all(|x| x.is_finite()));
    assert_eq!(b.sorties.len() as u64, r["taille"].as_u64().unwrap());
    assert_eq!(
        b.empreinte.hex(),
        r["empreinte"].as_str().unwrap(),
        "empreinte du banc mathématique différente : {}",
        b.empreinte.hex()
    );
    // Quelques valeurs témoins (bits exacts), pour localiser un écart.
    for t in r["temoins"].as_array().unwrap() {
        let i = t["indice"].as_u64().unwrap() as usize;
        let bits = u64::from_str_radix(t["bits"].as_str().unwrap(), 16).unwrap();
        assert_eq!(b.sorties[i].to_bits(), bits, "sortie {i} ({})", t["nature"]);
    }
}

/// Indices témoins : début et fin de chaque bloc du banc (voir la documentation de `banc_math`).
fn temoins(taille: usize) -> Vec<(usize, &'static str)> {
    let t = |n: usize| n * (n + 1) / 2;
    let cholesky: usize = (1..=12).map(|n| 2 * t(n) + if n <= 8 { t(n) } else { 0 }).sum();
    let debut_chol = 2 * 4097 + 4096 + 7 + 4 * 4096;
    let debut_norm = debut_chol + cholesky;
    let debut_q = debut_norm + 1024;
    assert_eq!(debut_q + 3 * 1024usize.div_ceil(30), taille);
    vec![
        (0, "erfc(-6)"),
        (2048, "erfc(0)"),
        (4096, "erfc(6)"),
        (4097 + 1024, "phi(-3)"),
        (2 * 4097 + 4096 - 1, "phi_inv(1 - 1/8192)"),
        (2 * 4097 + 4096, "phi_inv(1e-300)"),
        (2 * 4097 + 4096 + 6, "phi_inv(1 - 1e-10)"),
        (2 * 4097 + 4096 + 7 + 100, "quantile triangulaire"),
        (debut_chol - 1, "quantile uniforme"),
        (debut_norm - 1, "Cholesky (dernier coefficient)"),
        (debut_norm, "première normale indexée"),
        (debut_q - 1, "dernière normale indexée"),
        (taille - 1, "dernier quantile de type 7"),
    ]
}

#[test]
fn temoins_de_reference() {
    let r: Value = serde_json::from_str(REFERENCE).unwrap();
    let attendus: Vec<usize> = temoins(banc_math().unwrap().sorties.len())
        .iter()
        .map(|t| t.0)
        .collect();
    let lus: Vec<usize> = r["temoins"]
        .as_array()
        .unwrap()
        .iter()
        .map(|t| t["indice"].as_u64().unwrap() as usize)
        .collect();
    assert_eq!(lus, attendus);
}

/// Régénération de la référence (après une décision d'architecture seulement) :
/// `cargo test -p f27-api --test banc_math -- --ignored --nocapture`.
#[test]
#[ignore]
fn ecrire_reference() {
    let b = banc_math().unwrap();
    let t: Vec<Value> = temoins(b.sorties.len())
        .into_iter()
        .map(|(i, nature)| {
            serde_json::json!({"indice": i, "nature": nature, "bits": format!("{:016x}", b.sorties[i].to_bits()),
                               "valeur": b.sorties[i]})
        })
        .collect();
    let v = serde_json::json!({
        "note": "Banc mathématique (ADR 0003-A4a, point 7), identique sur les hôtes natif, WASM et Python. Régénération : voir engine/crates/api/tests/banc_math.rs.",
        "taille": b.sorties.len(),
        "empreinte": b.empreinte.hex(),
        "temoins": t,
    });
    println!("{}", serde_json::to_string_pretty(&v).unwrap());
}
