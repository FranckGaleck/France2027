//! FIS-001 (barème de l'IR, droits simples) : cas types C1 à C16 bis de la fiche, en 2024 et en variante 2025,
//! propriétés attendues, contraintes de cohérence de la législation (projetée) et commandes de banc.
//!
//! Les paramètres 2024 viennent de `data/jeu/params.json` (registre `params/registre/fiscalite_ir.yaml`) ;
//! la variante 2025 applique les valeurs de la colonne « Variante 2025 » de la fiche. Aucune valeur n'est
//! recalculée ici : les attendus sont ceux de la fiche (cas types chiffrés, seuils publiés).

mod commun;

use commun::*;
use f27_api::parametres::TableParametres;
use f27_api::{Donnees, Mois, Partie, empreinte_etat, etat_initial, fis001 as branchement, pas_mensuel};
use f27_core::{Graine, Xoshiro256pp};
use f27_econ::fis001::{
    Abattement, AbattementAge, Decote, Foyer, Legislation, Liquidation, QuotientFamilial, Refaction,
    Situation, Tranche, Zone, impot_bareme, liquider,
};

const PARAMS_JEU_BRUT: &[u8] = include_bytes!("../../../../data/jeu/params.json");

/// Valeurs de la variante 2025 (colonne « Variante 2025 » de la fiche FIS-001, section « Paramètres »).
const VARIANTE_2025: [(&str, f64); 18] = [
    ("fiscal.ir.bareme.tranche_5.seuil", 181_917.0),
    ("fiscal.ir.bareme.tranche_4.seuil", 84_577.0),
    ("fiscal.ir.bareme.tranche_3.seuil", 29_579.0),
    ("fiscal.ir.bareme.tranche_2.seuil", 11_600.0),
    ("fiscal.ir.qf.plafond_demi_part", 1_807.0),
    ("fiscal.ir.qf.plafond_parent_isole", 4_262.0),
    ("fiscal.ir.qf.plafond_ancien_parent_isole", 1_079.0),
    ("fiscal.ir.qf.reduction_complementaire_veuf", 2_011.0),
    ("fiscal.ir.decote.plafond_personne_seule", 897.0),
    ("fiscal.ir.decote.plafond_couple", 1_483.0),
    ("fiscal.ir.abattement_salaires.plafond", 14_555.0),
    ("fiscal.ir.abattement_salaires.minimum", 509.0),
    ("fiscal.ir.abattement_pensions.plafond", 4_439.0),
    ("fiscal.ir.abattement_pensions.minimum", 454.0),
    ("fiscal.ir.abattement_age.seuil_2", 28_430.0),
    ("fiscal.ir.abattement_age.seuil_1", 17_670.0),
    ("fiscal.ir.abattement_age.montant_1", 2_822.0),
    ("fiscal.ir.abattement_age.montant_2", 1_411.0),
];

const TAUX_2: &str = "fiscal.ir.bareme.tranche_2.taux";
const SEUIL_2: &str = "fiscal.ir.bareme.tranche_2.seuil";
const SEUIL_3: &str = "fiscal.ir.bareme.tranche_3.seuil";

/// Paramètres du paquet de jeu, avec le calendrier de repli tant que `data/jeu` ne l'a pas (A4a, point 1).
fn params_jeu() -> Vec<u8> {
    avec_parametres_jeu(PARAMS_JEU_BRUT, CALENDRIER)
}

/// Législation légale 2024 du paquet de jeu (table de l'état initial).
fn table_2024() -> TableParametres {
    let d = Donnees::depuis_octets(MENAGES, &params_jeu(), TERRITOIRES).expect("paquet de jeu valide");
    etat_initial(&d, Graine::depuis_u64(0).unwrap())
        .unwrap()
        .legislation
}

fn table_2025() -> TableParametres {
    let mut t = table_2024();
    for (id, v) in VARIANTE_2025 {
        t.fixer(id, v).unwrap();
    }
    t
}

fn leg(t: &TableParametres) -> Legislation {
    branchement::legislation(t).unwrap()
}

// --------------------------------------------------------------------------------------------- foyers types

fn celibataire() -> Foyer {
    Foyer::default()
}

fn couple(enfants: i64) -> Foyer {
    Foyer {
        situation: Situation::MariePacse,
        nb_enfants_charge: enfants,
        ..Foyer::default()
    }
}

fn salaires(mut f: Foyer, s1: i64, s2: i64) -> Foyer {
    f.salaires = [s1, s2];
    f
}

/// Foyer dont le revenu imposable vaut `r` : autres revenus nets seulement.
fn avec_r(mut f: Foyer, r: i64) -> Foyer {
    f.autres_revenus_nets = r;
    f
}

/// Un cas type : foyer, N attendu, puis (R, DS) en 2024 et en 2025 (`None` quand la fiche ne donne pas R).
struct Cas {
    nom: &'static str,
    foyer: Foyer,
    parts: f64,
    r_2024: i128,
    ds_2024: i128,
    r_2025: Option<i128>,
    ds_2025: i128,
}

fn cas_types() -> Vec<Cas> {
    let c = |nom, foyer, parts, r_2024, ds_2024, r_2025, ds_2025| Cas {
        nom,
        foyer,
        parts,
        r_2024,
        ds_2024,
        r_2025,
        ds_2025,
    };
    vec![
        c(
            "C1",
            salaires(celibataire(), 30_000, 0),
            1.0,
            27_000,
            1_588,
            Some(27_000),
            1_564,
        ),
        c(
            "C2",
            salaires(couple(0), 35_000, 25_000),
            2.0,
            54_000,
            3_411,
            None,
            3_388,
        ),
        c(
            "C3",
            salaires(couple(2), 40_000, 30_000),
            3.0,
            63_000,
            3_085,
            None,
            3_023,
        ),
        c(
            "C4",
            Foyer {
                nb_enfants_charge: 1,
                parent_isole: true,
                salaires: [50_000, 0],
                ..Foyer::default()
            },
            2.0,
            45_000,
            2_441,
            None,
            2_398,
        ),
        c(
            "C5",
            salaires(couple(3), 200_000, 49_362),
            4.0,
            230_000,
            55_026,
            Some(229_871),
            54_620,
        ),
        c(
            "C6",
            salaires(celibataire(), 22_222, 0),
            1.0,
            20_000,
            469,
            None,
            445,
        ),
        c(
            "C7",
            Foyer {
                pensions: [25_000, 0],
                nb_declarants_65_ans_ou_plus: 1,
                ..Foyer::default()
            },
            1.0,
            21_102,
            646,
            Some(21_089),
            619,
        ),
        c(
            "C8",
            Foyer {
                situation: Situation::Veuf,
                nb_enfants_charge: 1,
                salaires: [66_667, 0],
                ..Foyer::default()
            },
            2.5,
            60_000,
            3_799,
            None,
            3_672,
        ),
        c(
            "C9",
            Foyer {
                situation: Situation::DivorceSepare,
                ancien_parent_isole: true,
                salaires: [36_667, 0],
                ..Foyer::default()
            },
            1.5,
            33_000,
            1_996,
            None,
            1_899,
        ),
        c(
            "C10",
            Foyer {
                salaires: [50_000, 0],
                zone: Zone::GuadeloupeMartiniqueReunion,
                ..Foyer::default()
            },
            1.0,
            45_000,
            4_665,
            None,
            4_623,
        ),
        c(
            "C11",
            salaires(celibataire(), 500_000, 0),
            1.0,
            485_574,
            195_241,
            Some(485_445),
            194_974,
        ),
        c(
            "C12",
            Foyer {
                situation: Situation::MariePacse,
                pensions: [40_000, 30_000],
                nb_declarants_65_ans_ou_plus: 2,
                ..Foyer::default()
            },
            2.0,
            65_601,
            6_011,
            Some(65_561),
            5_876,
        ),
        c(
            "C13",
            Foyer {
                nb_enfants_charge: 1,
                parent_isole: true,
                salaires: [100_000, 0],
                ..Foyer::default()
            },
            2.0,
            90_000,
            16_621,
            None,
            16_439,
        ),
        c(
            "C14",
            Foyer {
                zone: Zone::GuyaneMayotte,
                ..salaires(couple(1), 30_000, 20_000)
            },
            2.5,
            45_000,
            89,
            None,
            51,
        ),
    ]
}

fn verifier_sorties(l: &Liquidation) {
    assert_eq!(l.revenu_apres_ir, l.revenu_declare - l.ir_droits_simples);
    assert!(l.revenu_fiscal_reference >= l.revenu_imposable);
    assert_eq!(l.ir_droits_simples, l.ir_avant_decote - l.decote);
}

#[test]
fn cas_types_2024() {
    let l = leg(&table_2024());
    for c in cas_types() {
        let r = liquider(&c.foyer, &l);
        assert_eq!(r.parts_quarts as f64 / 4.0, c.parts, "{} : parts", c.nom);
        assert_eq!(r.revenu_imposable, c.r_2024, "{} : R 2024", c.nom);
        assert_eq!(r.ir_droits_simples, c.ds_2024, "{} : DS 2024", c.nom);
        verifier_sorties(&r);
    }
    // Revenu après IR (fiche : C1 2024, 30 000 − 1 588 = 28 412 €).
    let c1 = liquider(&salaires(celibataire(), 30_000, 0), &l);
    assert_eq!((c1.revenu_declare, c1.revenu_apres_ir), (30_000, 28_412));
}

#[test]
fn cas_types_2025() {
    let l = leg(&table_2025());
    for c in cas_types() {
        let r = liquider(&c.foyer, &l);
        if let Some(r_2025) = c.r_2025 {
            assert_eq!(r.revenu_imposable, r_2025, "{} : R 2025", c.nom);
        }
        assert_eq!(r.ir_droits_simples, c.ds_2025, "{} : DS 2025", c.nom);
        verifier_sorties(&r);
    }
}

#[test]
fn etapes_intermediaires_des_cas_types_2024() {
    let l = leg(&table_2024());
    // C4 : I = 2 421 ; A − B = 6 665 − 4 224 = 2 441 (plafonné).
    let c4 = liquider(&cas_types()[3].foyer, &l);
    assert_eq!(
        (
            c4.impot_bareme,
            c4.impot_reference,
            c4.plafond_avantage,
            c4.impot_plafonne
        ),
        (2_421, 6_665, 4_224, 2_441)
    );
    // C5 : I = 41 662 ; A − B = 62 190 − 4 × 1 791 = 55 026.
    let c5 = liquider(&cas_types()[4].foyer, &l);
    assert_eq!(c5.abattement_salaires, [14_426, 4_936]);
    assert_eq!(
        (c5.impot_bareme, c5.impot_reference, c5.plafond_avantage),
        (41_662, 62_190, 7_164)
    );
    // C6 : I = 935 ; décote arr(889 − 423,0875) = 466.
    let c6 = liquider(&cas_types()[5].foyer, &l);
    assert_eq!((c6.ir_avant_decote, c6.decote), (935, 466));
    // C7 : AP = 2 500 ; AA = 1 398 ; I = 1 057 ; décote 411.
    let c7 = liquider(&cas_types()[6].foyer, &l);
    assert_eq!(
        (
            c7.abattement_pensions,
            c7.abattement_age,
            c7.impot_bareme,
            c7.decote
        ),
        (2_500, 1_398, 1_057, 411)
    );
    // C8 : I = 3 438 ; A − B = 11 165 − 5 373 ; H = 1 993 ; I₂ = 3 799.
    let c8 = liquider(&cas_types()[7].foyer, &l);
    assert_eq!(
        (
            c8.impot_bareme,
            c8.impot_reference,
            c8.plafond_avantage,
            c8.reduction_veuf,
            c8.impot_apres_reduction
        ),
        (3_438, 11_165, 5_373, 1_993, 3_799)
    );
    // C10 : RD = min(2 450 ; arr(1 999,5) = 2 000).
    let c10 = liquider(&cas_types()[9].foyer, &l);
    assert_eq!((c10.impot_bareme, c10.refaction), (6_665, 2_000));
    // C12 : AP = min(4 399 ; 7 000) ; AA = 0 ; I = 6 011.
    let c12 = liquider(&cas_types()[11].foyer, &l);
    assert_eq!(
        (c12.abattement_pensions, c12.abattement_age, c12.impot_bareme),
        (4_399, 0, 6_011)
    );
    // C14 : I = 1 788 ; RD = 715 ; I₃ = 1 073 ; décote 984.
    let c14 = liquider(&cas_types()[13].foyer, &l);
    assert_eq!(
        (c14.impot_bareme, c14.refaction, c14.ir_avant_decote, c14.decote),
        (1_788, 715, 1_073, 984)
    );
}

#[test]
fn egalites_a_cinquante_centimes() {
    let l24 = leg(&table_2024());
    // C15 : N = 2,5, R = 182 516 € : 37 668,50 → I = 37 669 (un f64 donne 37 668).
    assert_eq!(impot_bareme(182_516, 10, &l24.bareme), 37_669);
    let c15 = liquider(&avec_r(couple(1), 182_516), &l24);
    assert_eq!(c15.parts_quarts, 10);
    assert_eq!(
        (
            c15.impot_bareme,
            c15.impot_reference,
            c15.plafond_avantage,
            c15.impot_plafonne,
            c15.decote
        ),
        (37_669, 42_721, 1_791, 40_930, 0)
    );
    assert_eq!(c15.ir_droits_simples, 40_930);
    // C16 : célibataire, R = 11 547 € en 2024 : 5,50 → I = 6 ; décote 6 ; DS = 0.
    let c16 = liquider(&avec_r(celibataire(), 11_547), &l24);
    assert_eq!(
        (c16.ir_avant_decote, c16.decote, c16.ir_droits_simples),
        (6, 6, 0)
    );
    // C16 bis : R = 11 650 € en 2025 : I = 6, DS = 0 ; et R = 11 547 € est sous le seuil 2025.
    let l25 = leg(&table_2025());
    let c16b = liquider(&avec_r(celibataire(), 11_650), &l25);
    assert_eq!(
        (c16b.ir_avant_decote, c16b.decote, c16b.ir_droits_simples),
        (6, 6, 0)
    );
    assert_eq!(liquider(&avec_r(celibataire(), 11_547), &l25).ir_avant_decote, 0);
}

#[test]
fn seuils_d_imposition_publies_2024() {
    let l = leg(&table_2024());
    let ds = |f: Foyer| liquider(&f, &l).ir_droits_simples;
    assert_eq!(ds(avec_r(celibataire(), 17_065)), 0);
    assert_eq!(ds(avec_r(celibataire(), 17_066)), 1);
    assert_eq!(ds(avec_r(couple(0), 32_198)), 0);
    assert_eq!(ds(avec_r(couple(0), 32_199)), 1);
}

// --------------------------------------------------------------------------------------------- propriétés

/// Situations types de la grille des propriétés (âge à part : marche légale de l'art. 157 bis).
fn situations() -> Vec<Foyer> {
    vec![
        celibataire(),
        couple(0),
        couple(1),
        couple(3),
        Foyer {
            nb_enfants_charge: 2,
            parent_isole: true,
            ..Foyer::default()
        },
        Foyer {
            situation: Situation::Veuf,
            nb_enfants_charge: 1,
            ..Foyer::default()
        },
        Foyer {
            situation: Situation::DivorceSepare,
            ancien_parent_isole: true,
            ..Foyer::default()
        },
        Foyer {
            zone: Zone::GuadeloupeMartiniqueReunion,
            ..couple(2)
        },
        Foyer {
            zone: Zone::GuyaneMayotte,
            ..celibataire()
        },
    ]
}

fn taux_max(l: &Legislation) -> i128 {
    l.bareme.iter().map(|t| t.taux).max().unwrap()
}

/// Bornes de la fiche : 0 ≤ DS ≤ A ≤ max t × R + 0,5 ; 0 ≤ DEC ≤ I₃ ; N ≥ N₀ ; I ≤ I₂ ≤ I₁ ≤ A ;
/// 0 ≤ RD ≤ Λ_z ; tranche marginale dans [1, K].
fn verifier_bornes(f: &Foyer, l: &Legislation, r: &Liquidation) {
    // `DS ≤ A` et `I₁ ≤ A` supposent des taux de tranche non décroissants (fiche, « Bornes »).
    let progressif = l.bareme.windows(2).all(|w| w[0].taux <= w[1].taux);
    assert!(0 <= r.ir_droits_simples, "{f:?} {r:?}");
    assert!(
        !progressif || r.ir_droits_simples <= r.impot_reference,
        "{f:?} {r:?}"
    );
    assert!(
        20_000 * r.impot_reference <= 2 * taux_max(l) * r.revenu_imposable + 10_000,
        "{f:?} {r:?}"
    );
    assert!(0 <= r.decote && r.decote <= r.ir_avant_decote, "{f:?} {r:?}");
    assert!(r.parts_quarts >= r.parts_reference_quarts);
    assert!(r.impot_bareme <= r.impot_apres_reduction, "{f:?} {r:?}");
    assert!(r.impot_apres_reduction <= r.impot_plafonne, "{f:?} {r:?}");
    assert!(
        !progressif || r.impot_plafonne <= r.impot_reference,
        "{f:?} {r:?}"
    );
    let plafond = match f.zone {
        Zone::Metropole => 0,
        Zone::GuadeloupeMartiniqueReunion => l.outre_mer_gmr.plafond,
        Zone::GuyaneMayotte => l.outre_mer_guyane_mayotte.plafond,
    };
    assert!(0 <= r.refaction && r.refaction <= plafond, "{f:?} {r:?}");
    assert!((1..=l.bareme.len() as u32).contains(&r.tranche_marginale));
    verifier_sorties(r);
}

/// R de 0 à 400 000 € par pas de 1 € : DS non décroissant, |DS(R + 1) − DS(R)| ≤ 2 € (continuité aux
/// bornes du barème, du plafonnement et de la décote), bornes et cohérence des sorties.
#[test]
fn monotonie_continuite_et_bornes_sur_la_grille() {
    for table in [table_2024(), table_2025()] {
        let l = leg(&table);
        for base in situations() {
            let mut precedent: Option<i128> = None;
            for r in (0..=400_000).step_by(1) {
                let f = avec_r(base, r);
                let liq = liquider(&f, &l);
                assert_eq!(liq.revenu_imposable, i128::from(r));
                if r % 97 == 0 {
                    verifier_bornes(&f, &l, &liq);
                }
                if let Some(p) = precedent {
                    let saut = liq.ir_droits_simples - p;
                    assert!((0..=2).contains(&saut), "{base:?} R = {r} : saut {saut}");
                }
                precedent = Some(liq.ir_droits_simples);
            }
        }
    }
}

/// Taux marginal effectif borné : 0 ≤ DS(R + ΔR) − DS(R) ≤ max t × (1 + θ) × ΔR + 2 €.
#[test]
fn taux_marginal_effectif_borne() {
    let l = leg(&table_2024());
    let mut g = Xoshiro256pp::depuis_etat([1, 2, 3, 4]);
    let tm = taux_max(&l);
    let theta = l.decote.taux;
    for base in situations() {
        for _ in 0..3_000 {
            let r = (g.suivant_u64() % 400_000) as i64;
            let dr = (g.suivant_u64() % 20_000) as i64;
            let a = liquider(&avec_r(base, r), &l).ir_droits_simples;
            let b = liquider(&avec_r(base, r + dr), &l).ir_droits_simples;
            // (b − a) ≤ tm/10⁴ × (1 + θ/10⁴) × ΔR + 2, en entiers.
            assert!(b - a >= 0);
            assert!(
                (b - a - 2) * 100_000_000 <= tm * (10_000 + theta) * i128::from(dr),
                "{base:?} R = {r}, ΔR = {dr}"
            );
        }
    }
}

/// Revenu imposable non décroissant en chacun des revenus ; DS non décroissant en salaires et pensions,
/// y compris pour les foyers âgés (la marche de l'abattement d'âge fait monter R).
#[test]
fn monotonie_en_chaque_revenu() {
    let l = leg(&table_2024());
    let ages = [
        Foyer {
            nb_declarants_65_ans_ou_plus: 1,
            ..celibataire()
        },
        Foyer {
            nb_declarants_65_ans_ou_plus: 2,
            ..couple(0)
        },
    ];
    for base in situations().into_iter().chain(ages) {
        let couple = base.situation == Situation::MariePacse;
        let modifs: Vec<fn(&mut Foyer, i64)> = if couple {
            vec![
                |f, v| f.salaires[0] = v,
                |f, v| f.salaires[1] = v,
                |f, v| f.pensions[0] = v,
                |f, v| f.pensions[1] = v,
                |f, v| f.autres_revenus_nets = v,
            ]
        } else {
            vec![|f, v| f.salaires[0] = v, |f, v| f.pensions[0] = v, |f, v| {
                f.autres_revenus_nets = v
            }]
        };
        for modif in modifs {
            let mut f = base;
            f.salaires = [20_000, if couple { 10_000 } else { 0 }];
            f.pensions = [3_000, 0];
            let mut prec = (i128::MIN, i128::MIN);
            for v in (0..=300_000).step_by(13) {
                modif(&mut f, v);
                let liq = liquider(&f, &l);
                assert!(liq.revenu_imposable >= prec.0, "{f:?}");
                assert!(liq.ir_droits_simples >= prec.1, "{f:?}");
                prec = (liq.revenu_imposable, liq.ir_droits_simples);
            }
        }
    }
}

// --------------------------------------------------------------------------------- sens des paramètres

/// Législation tirée au hasard, cohérente, à taux de tranche non décroissants et majorations en
/// demi-parts (valeurs sans portée économique : seule la forme compte).
fn legislation_aleatoire(g: &mut Xoshiro256pp) -> Legislation {
    let mut u = |n: u64| i128::from((g.suivant_u64() % n) as u32);
    let k = 3 + u(4) as usize;
    let mut bareme = vec![Tranche {
        seuil: 0,
        taux: u(500),
    }];
    for _ in 1..k {
        let prec = *bareme.last().unwrap();
        bareme.push(Tranche {
            seuil: prec.seuil + 1 + u(60_000),
            taux: (prec.taux + u(3_000)).min(10_000),
        });
    }
    let s1 = u(30_000);
    let m2 = u(3_000);
    let ns = 2 + 2 * u(2);
    let min_s = u(1_000);
    let min_p = u(1_000);
    Legislation {
        bareme,
        qf: QuotientFamilial {
            parts_base_personne_seule: ns,
            parts_base_couple: ns + 2 * u(3),
            majoration_enfant_rang_1_2: 2 * u(2),
            majoration_enfant_rang_3_plus: 2 * u(3),
            majoration_parent_isole: 2 * u(2),
            majoration_ancien_parent_isole: 2 * u(2),
            plafond_demi_part: u(4_000),
            plafond_parent_isole: u(8_000),
            plafond_ancien_parent_isole: u(2_000),
            reduction_complementaire_veuf: u(4_000),
        },
        decote: Decote {
            plafond_personne_seule: u(2_000),
            plafond_couple: u(3_000),
            taux: u(10_001),
        },
        outre_mer_gmr: Refaction {
            taux: u(10_001),
            plafond: u(5_000),
        },
        outre_mer_guyane_mayotte: Refaction {
            taux: u(10_001),
            plafond: u(5_000),
        },
        abattement_salaires: Abattement {
            taux: u(3_000),
            minimum: min_s,
            plafond: min_s + u(20_000),
        },
        abattement_pensions: Abattement {
            taux: u(3_000),
            minimum: min_p,
            plafond: min_p + u(8_000),
        },
        abattement_age: AbattementAge {
            seuil_1: s1,
            montant_1: m2 + u(3_000),
            seuil_2: s1 + u(20_000),
            montant_2: m2,
        },
    }
}

fn foyer_aleatoire(g: &mut Xoshiro256pp) -> Foyer {
    let mut u = |n: u64| (g.suivant_u64() % n) as i64;
    let situation = [
        Situation::Celibataire,
        Situation::MariePacse,
        Situation::DivorceSepare,
        Situation::Veuf,
    ][u(4) as usize];
    let couple = situation == Situation::MariePacse;
    let e = if u(2) == 0 { 0 } else { u(5) };
    let t = matches!(situation, Situation::Celibataire | Situation::DivorceSepare) && e >= 1 && u(2) == 0;
    let l = !couple && e == 0 && u(3) == 0;
    Foyer {
        situation,
        nb_enfants_charge: e,
        parent_isole: t,
        ancien_parent_isole: l,
        nb_declarants_65_ans_ou_plus: u(if couple { 3 } else { 2 }),
        salaires: [u(150_000), if couple { u(80_000) } else { 0 }],
        pensions: [u(2) * u(60_000), if couple { u(2) * u(40_000) } else { 0 }],
        autres_revenus_nets: u(40_000) - 10_000,
        charges_deductibles: u(3_000),
        complement_rfr: u(5_000),
        zone: [
            Zone::Metropole,
            Zone::GuadeloupeMartiniqueReunion,
            Zone::GuyaneMayotte,
        ][u(3) as usize],
    }
}

type Modif = (&'static str, fn(&mut Legislation, i128));

/// Paramètres dont la hausse ne fait jamais baisser DS (fiche, « Sens (paramètres) »).
fn hausses_qui_relevent() -> Vec<Modif> {
    vec![
        ("tranche_k.taux", |l, d| {
            let k = (d as usize) % l.bareme.len();
            l.bareme[k].taux = (l.bareme[k].taux + d).min(10_000);
        }),
        ("decote.taux", |l, d| {
            l.decote.taux = (l.decote.taux + d).min(10_000)
        }),
    ]
}

/// Paramètres dont la hausse ne fait jamais monter DS.
fn hausses_qui_abaissent() -> Vec<Modif> {
    vec![
        ("tranche_k.seuil (k ≥ 2)", |l, d| {
            let k = 1 + (d as usize) % (l.bareme.len() - 1);
            let suivant = l.bareme.get(k + 1).map_or(i128::MAX, |t| t.seuil - 1);
            l.bareme[k].seuil = (l.bareme[k].seuil + d).min(suivant);
        }),
        ("decote.plafond_personne_seule", |l, d| {
            l.decote.plafond_personne_seule += d
        }),
        ("decote.plafond_couple", |l, d| l.decote.plafond_couple += d),
        ("qf.plafond_demi_part", |l, d| l.qf.plafond_demi_part += d),
        ("qf.plafond_parent_isole", |l, d| l.qf.plafond_parent_isole += d),
        ("qf.plafond_ancien_parent_isole", |l, d| {
            l.qf.plafond_ancien_parent_isole += d
        }),
        ("qf.reduction_complementaire_veuf", |l, d| {
            l.qf.reduction_complementaire_veuf += d
        }),
        ("qf.majoration_enfant_rang_1_2", |l, _| {
            l.qf.majoration_enfant_rang_1_2 += 2
        }),
        ("qf.majoration_enfant_rang_3_plus", |l, _| {
            l.qf.majoration_enfant_rang_3_plus += 2
        }),
        ("qf.majoration_parent_isole", |l, _| {
            l.qf.majoration_parent_isole += 2
        }),
        ("qf.majoration_ancien_parent_isole", |l, _| {
            l.qf.majoration_ancien_parent_isole += 2
        }),
        ("qf.parts_base_couple", |l, _| l.qf.parts_base_couple += 2),
        ("qf.parts_base_personne_seule", |l, _| {
            l.qf.parts_base_personne_seule = (l.qf.parts_base_personne_seule + 2).min(l.qf.parts_base_couple)
        }),
        ("outre_mer.gmr.taux", |l, d| {
            l.outre_mer_gmr.taux = (l.outre_mer_gmr.taux + d).min(10_000)
        }),
        ("outre_mer.gmr.plafond", |l, d| l.outre_mer_gmr.plafond += d),
        ("outre_mer.guyane_mayotte.taux", |l, d| {
            l.outre_mer_guyane_mayotte.taux = (l.outre_mer_guyane_mayotte.taux + d).min(10_000)
        }),
        ("outre_mer.guyane_mayotte.plafond", |l, d| {
            l.outre_mer_guyane_mayotte.plafond += d
        }),
        ("abattement_salaires.taux", |l, d| {
            l.abattement_salaires.taux = (l.abattement_salaires.taux + d).min(10_000)
        }),
        ("abattement_salaires.minimum", |l, d| {
            l.abattement_salaires.minimum =
                (l.abattement_salaires.minimum + d).min(l.abattement_salaires.plafond)
        }),
        ("abattement_salaires.plafond", |l, d| {
            l.abattement_salaires.plafond += d
        }),
        ("abattement_pensions.taux", |l, d| {
            l.abattement_pensions.taux = (l.abattement_pensions.taux + d).min(10_000)
        }),
        ("abattement_pensions.minimum", |l, d| {
            l.abattement_pensions.minimum =
                (l.abattement_pensions.minimum + d).min(l.abattement_pensions.plafond)
        }),
        ("abattement_pensions.plafond", |l, d| {
            l.abattement_pensions.plafond += d
        }),
        ("abattement_age.montant_1", |l, d| l.abattement_age.montant_1 += d),
        ("abattement_age.montant_2", |l, d| {
            l.abattement_age.montant_2 = (l.abattement_age.montant_2 + d).min(l.abattement_age.montant_1)
        }),
        ("abattement_age.seuil_1", |l, d| {
            l.abattement_age.seuil_1 = (l.abattement_age.seuil_1 + d).min(l.abattement_age.seuil_2)
        }),
        ("abattement_age.seuil_2", |l, d| l.abattement_age.seuil_2 += d),
    ]
}

#[test]
fn sens_des_parametres_sur_des_baremes_aleatoires() {
    let mut g = Xoshiro256pp::depuis_etat([11, 22, 33, 44]);
    for _ in 0..400 {
        let base = legislation_aleatoire(&mut g);
        base.verifier().unwrap();
        let foyers: Vec<Foyer> = (0..40).map(|_| foyer_aleatoire(&mut g)).collect();
        let delta = 1 + i128::from((g.suivant_u64() % 5_000) as u32);
        for (sens, modifs) in [(1i128, hausses_qui_relevent()), (-1, hausses_qui_abaissent())] {
            for (nom, modif) in modifs {
                let mut haute = base.clone();
                modif(&mut haute, delta);
                haute.verifier().unwrap();
                for f in &foyers {
                    let avant = liquider(f, &base).ir_droits_simples;
                    let apres = liquider(f, &haute).ir_droits_simples;
                    assert!(
                        sens * (apres - avant) >= 0,
                        "{nom} (+{delta}) : DS {avant} → {apres}\n{f:?}\n{base:?}"
                    );
                    verifier_bornes(f, &haute, &liquider(f, &haute));
                }
            }
        }
    }
}

/// Multiplier seuils, plafonds, montants et revenus par λ multiplie DS par λ, à ± 2 € par étape arrondie.
#[test]
fn neutralite_du_decoupage() {
    let l = leg(&table_2024());
    let lambda: i128 = 2;
    let mut m = l.clone();
    for t in &mut m.bareme {
        t.seuil *= lambda;
    }
    let qf = &mut m.qf;
    for x in [
        &mut qf.plafond_demi_part,
        &mut qf.plafond_parent_isole,
        &mut qf.plafond_ancien_parent_isole,
        &mut qf.reduction_complementaire_veuf,
        &mut m.decote.plafond_personne_seule,
        &mut m.decote.plafond_couple,
        &mut m.outre_mer_gmr.plafond,
        &mut m.outre_mer_guyane_mayotte.plafond,
        &mut m.abattement_salaires.minimum,
        &mut m.abattement_salaires.plafond,
        &mut m.abattement_pensions.minimum,
        &mut m.abattement_pensions.plafond,
        &mut m.abattement_age.seuil_1,
        &mut m.abattement_age.montant_1,
        &mut m.abattement_age.seuil_2,
        &mut m.abattement_age.montant_2,
    ] {
        *x *= lambda;
    }
    let mut g = Xoshiro256pp::depuis_etat([5, 6, 7, 8]);
    for _ in 0..20_000 {
        let f = foyer_aleatoire(&mut g);
        let l64 = lambda as i64;
        let fl = Foyer {
            salaires: [f.salaires[0] * l64, f.salaires[1] * l64],
            pensions: [f.pensions[0] * l64, f.pensions[1] * l64],
            autres_revenus_nets: f.autres_revenus_nets * l64,
            charges_deductibles: f.charges_deductibles * l64,
            ..f
        };
        let ds = liquider(&f, &l).ir_droits_simples;
        let dsl = liquider(&fl, &m).ir_droits_simples;
        // Six étapes arrondies (AS, AP, I, A, RD, DEC).
        assert!(
            (dsl - lambda * ds).abs() <= 2 * 6,
            "{f:?} : {ds} × {lambda} ≠ {dsl}"
        );
    }
}

#[test]
fn legislations_incoherentes_refusees() {
    let l = leg(&table_2024());
    let refus = |f: fn(&mut Legislation)| {
        let mut x = l.clone();
        f(&mut x);
        assert_eq!(x.verifier().unwrap_err().code(), "VALEUR_HORS_DOMAINE");
    };
    refus(|x| x.bareme[0].seuil = 1);
    refus(|x| x.bareme[2].seuil = x.bareme[1].seuil);
    refus(|x| x.bareme[1].taux = 10_001);
    refus(|x| x.bareme.clear());
    refus(|x| x.abattement_salaires.minimum = x.abattement_salaires.plafond + 1);
    refus(|x| x.abattement_pensions.plafond = x.abattement_pensions.minimum - 1);
    refus(|x| x.abattement_age.seuil_1 = x.abattement_age.seuil_2 + 1);
    refus(|x| x.abattement_age.montant_2 = x.abattement_age.montant_1 + 1);
    refus(|x| x.qf.parts_base_personne_seule = x.qf.parts_base_couple + 1);
    refus(|x| x.qf.majoration_parent_isole = -2);
    refus(|x| x.qf.plafond_demi_part = -1);
    refus(|x| x.decote.taux = -1);
    refus(|x| x.outre_mer_gmr.taux = 10_001);
}

// --------------------------------------------------------------------------------- commandes et partie

fn code(p: &mut Partie, id: &str, v: f64) -> &'static str {
    let avant = p.journal().len();
    let e = p.appliquer(fixer(id, v)).unwrap_err();
    assert_eq!(p.journal().len(), avant, "commande refusée hors du journal");
    e.code()
}

#[test]
fn commandes_incoherentes_refusees_sur_la_legislation_projetee() {
    let mut p = partie(3);
    // Pas de la loi, dans les deux sens.
    for (id, v) in [
        (TAUX_2, 0.11 + 0.000_05),
        (TAUX_2, 0.11 - 0.000_05),
        (SEUIL_2, 11_497.5),
        (SEUIL_2, 11_496.5),
        ("fiscal.ir.qf.majoration_parent_isole", 0.6),
        ("fiscal.ir.qf.majoration_parent_isole", 0.4),
    ] {
        assert_eq!(code(&mut p, id, v), "VALEUR_HORS_DOMAINE", "{id} = {v}");
    }
    // Cohérence, dans les deux sens.
    for (id, v) in [
        (SEUIL_2, 30_000.0),
        (SEUIL_2, 0.0),
        (SEUIL_3, 11_000.0),
        ("fiscal.ir.bareme.tranche_1.seuil", 100.0),
        ("fiscal.ir.abattement_salaires.minimum", 20_000.0),
        ("fiscal.ir.abattement_salaires.plafond", 400.0),
        ("fiscal.ir.abattement_age.seuil_1", 30_000.0),
        ("fiscal.ir.abattement_age.seuil_2", 17_000.0),
        ("fiscal.ir.abattement_age.montant_2", 3_000.0),
        ("fiscal.ir.abattement_age.montant_1", 1_000.0),
        ("fiscal.ir.qf.parts_base_personne_seule", 2.5),
        ("fiscal.ir.qf.parts_base_couple", 0.5),
        ("fiscal.ir.qf.plafond_demi_part", -1.0),
        ("fiscal.ir.qf.majoration_enfant_rang_1_2", -0.5),
    ] {
        assert_eq!(code(&mut p, id, v), "VALEUR_HORS_DOMAINE", "{id} = {v}");
    }
    // Déplacer un barème dans l'ordre qui garde la cohérence : la projection compte les commandes en attente.
    p.appliquer(fixer(SEUIL_3, 40_000.0)).unwrap();
    p.appliquer(fixer(SEUIL_2, 30_000.0)).unwrap();
    assert_eq!(code(&mut p, SEUIL_3, 25_000.0), "VALEUR_HORS_DOMAINE");
    assert_eq!(p.journal().len(), 2);
    p.avancer_mois().unwrap();
    assert_eq!(p.etat().legislation.euros(SEUIL_2).unwrap().valeur(), 30_000.0);
    // Un appel direct de pas_mensuel avec une commande incohérente échoue sans rien changer.
    assert_eq!(
        pas_mensuel(p.etat(), &[validee(fixer(SEUIL_2, 50_000.0))], p.donnees())
            .unwrap_err()
            .code(),
        "VALEUR_HORS_DOMAINE"
    );
}

fn total_ds(p: &Partie) -> f64 {
    p.agregat_national()
        .ir_droits_simples_total_euros
        .unwrap()
        .valeur()
}

#[test]
fn fixer_un_parametre_de_fis001_change_l_empreinte_et_les_sorties() {
    let mut temoin = partie(5);
    let mut p = partie(5);
    let ds0 = total_ds(&p);
    p.appliquer(fixer(TAUX_2, 0.12)).unwrap();
    let e = p.avancer_mois().unwrap();
    assert_ne!(e, temoin.avancer_mois().unwrap());
    assert!(total_ds(&p) > ds0);
    assert_eq!(total_ds(&temoin), ds0);
    // Valeur canonique dans l'état : 0,1 + 0,05 est conservé comme 0,15.
    p.appliquer(fixer(TAUX_2, 0.1 + 0.05)).unwrap();
    p.avancer_mois().unwrap();
    assert_eq!(
        p.etat().legislation.taux(TAUX_2).unwrap().valeur().to_bits(),
        0.15f64.to_bits()
    );
}

/// La variante 2025 appliquée par commandes (dans un ordre qui garde la cohérence) donne les droits simples
/// 2025 des foyers de la fixture (cas C1, C3, C8, C4, C9, C10, C7).
#[test]
fn variante_2025_par_commandes() {
    let mut p = partie(9);
    for (id, v) in VARIANTE_2025 {
        p.appliquer(fixer(id, v)).unwrap();
    }
    p.avancer_mois().unwrap();
    let sf: serde_json::Value = serde_json::from_str(&p.sorties_foyers_json().unwrap()).unwrap();
    assert_eq!(
        sf["ir_droits_simples_euros"],
        serde_json::json!([1564.0, 3023.0, 3672.0, 2398.0, 1899.0, 4623.0, 619.0])
    );
}

/// Appliquer +δ puis −δ, ou −δ puis +δ, rend exactement la législation de départ, puis l'état, les sorties
/// et l'empreinte d'une partie sans commande au même mois : les deux ordres, pour chaque paramètre.
#[test]
fn symetrie_hausse_baisse() {
    for (id, depart, delta) in [
        (TAUX_2, 0.11, 0.02),
        (SEUIL_2, 11_497.0, 1_000.0),
        ("fiscal.ir.qf.plafond_demi_part", 1_791.0, 500.0),
        ("fiscal.ir.qf.majoration_enfant_rang_1_2", 0.5, 0.25),
        ("fiscal.ir.decote.taux", 0.4525, 0.1),
    ] {
        for (ordre, signe) in [("+δ puis −δ", 1.0), ("−δ puis +δ", -1.0)] {
            let mut temoin = partie(4);
            let mut p = partie(4);
            let legislation_depart = p.etat().legislation.clone();
            p.appliquer(fixer(id, depart + signe * delta)).unwrap();
            p.avancer_mois().unwrap();
            assert_ne!(
                p.sorties_foyers(),
                temoin.sorties_foyers(),
                "{id} ({ordre}) : sans effet ?"
            );
            p.appliquer(fixer(id, depart)).unwrap();
            p.avancer_mois().unwrap();
            temoin.avancer_mois().unwrap();
            temoin.avancer_mois().unwrap();
            assert_eq!(p.etat().legislation, legislation_depart, "{id} ({ordre})");
            // L'historique législatif (section 16, A4a) garde les deux changements ; le reste de l'état est
            // celui du témoin.
            let changements = &p.etat().historique.changements;
            assert_eq!(changements.len(), 2, "{id} ({ordre})");
            assert_eq!(changements[0].0, Mois(1));
            // Valeur canonique au pas de la loi (A1) : à 1e-9 près de la valeur envoyée.
            assert!((changements[0].1[0].valeur - (depart + signe * delta)).abs() < 1e-9);
            assert_eq!(changements[1].0, Mois(2));
            assert_eq!(changements[1].1[0].valeur, depart);
            let mut sans_historique = p.etat().clone();
            sans_historique.historique.changements.clear();
            assert_eq!(&sans_historique, temoin.etat(), "{id} ({ordre})");
            assert_eq!(
                empreinte_etat(&sans_historique).unwrap(),
                temoin.empreinte().unwrap(),
                "{id} ({ordre})"
            );
        }
    }
}

/// Sans commande, un pas ne change que le mois : mêmes sorties, mêmes agrégats.
#[test]
fn pas_sans_commande_sorties_inchangees() {
    let mut p = partie(1);
    let avant = p.etat().sorties.clone();
    let national = p.agregat_national();
    p.avancer_mois().unwrap();
    assert_eq!(p.etat().sorties, avant);
    assert_eq!(p.agregat_national(), national);
}
