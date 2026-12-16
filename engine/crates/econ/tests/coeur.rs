//! Propriétés attendues de MAC-001 et TRA-001 (sections « Propriétés attendues » ; ADR 0003-A8, point 10) sur
//! des paquets de fixture. Aucune valeur de ces fixtures n'est une donnée économique : ce sont des nombres de
//! test, choisis pour que les retards soient sur le sentier du monde central.

use f27_core::calendrier::TrimestreCivil;
use f27_core::flux::CHOCS;
use f27_core::lois::quantile_triangulaire;
use f27_core::math::{exp, ln};
use f27_core::unites::{Euros, EurosParTete, EurosVolume, IndicePrix, Personnes, Ratio, Taux};
use f27_core::{Cle, ErreurMoteur, Graine, tirage_indexe};
use f27_econ::coeur::donnees::{
    Calage, Contenus, DonneesMacroBrutes, ExogeneBrut, FinancesDepart, PointHistorique, SegmentMacro,
    Tranche, demande_importee,
};
use f27_econ::coeur::finances::{
    ApresPib, ContexteDepenses, DepensesFinances, FinancesNonBranchees, FinancesPubliques, ImpotsDirects,
    IndicesRevenu, TauxFinances,
};
use f27_econ::coeur::tra001::{BaremesEmployeur, indicatrice_moyenne, taux_employeur};
use f27_econ::coeur::trimestre::{construire_sans_normalisation, productivite_suivante};
use f27_econ::coeur::variables::croissance_annuelle;
use f27_econ::coeur::{
    Cadre, ChocsTrimestre, ComptesTrimestre, DonneesMacro, EntreesTrimestre, EtatMacro, ParametresCoeur,
    construire, trimestre,
};
use f27_econ::parametres::{EntreeParametre, TableParametres, Unite, Valeur};

const T0: TrimestreCivil = TrimestreCivil {
    annee: 2027,
    trimestre: 1,
};

/// Monde central de fixture (centrales des tableaux de MAC-001 et TRA-001, seuils de la PR de C1-4).
fn centrale() -> ParametresCoeur {
    ParametresCoeur {
        a_c: 0.11,
        lambda_c: 0.33,
        chi_c: 0.0048,
        s_q: [0.0271, 0.0499, 0.0965, 0.1123, 0.2837],
        a_n: 0.15,
        lambda_n: 0.25,
        g_a: 0.007,
        a_i: 2.4,
        lambda_i: 0.085,
        a_x: 0.73,
        lambda_x: 0.15,
        sigma_x: 0.73,
        a_m: 1.17,
        lambda_m: 0.10,
        sigma_m: 0.35,
        lambda_p: 0.15,
        delta_d: 0.08,
        phi: 1.0,
        a_w: 0.15,
        b_w: 0.45,
        lambda_w: 0.13,
        chi_w: 0.018,
        pi_ext: 0.02,
        sigma_dem: 0.004,
        sigma_prod: 0.001,
        sigma_pm: 0.0065,
        eps_bas: 0.68,
        eps_haut: 0.33,
        rho_bas: 0.9,
        rho_haut: 1.8,
    }
}

// ---------------------------------------------------------------------------------------------- législation

fn table(entrees: &[(&str, Unite, f64)]) -> TableParametres {
    let mut v: Vec<EntreeParametre> = entrees
        .iter()
        .map(|(id, u, x)| EntreeParametre {
            id: (*id).to_owned(),
            valeur: Valeur::nouvelle(*u, *x).unwrap(),
        })
        .collect();
    v.sort_by(|a, b| a.id.cmp(&b.id));
    TableParametres::nouvelle(v)
}

fn lire(l: &TableParametres, id: &str) -> f64 {
    l.valeur(id).unwrap().brute()
}

/// Législation de fixture : taux brut, allègement en marche moyennée sous un seuil, crédit sous un seuil, IR
/// linéaire.
fn legislation(allegement: f64, seuil: f64, credit: f64, ir: f64) -> TableParametres {
    table(&[
        ("test.cotisations.brut", Unite::Part, 0.42),
        ("test.allegement.taux", Unite::Part, allegement),
        ("test.allegement.seuil", Unite::SansDimension, seuil),
        ("test.credit.taux", Unite::Part, credit),
        ("test.credit.seuil", Unite::SansDimension, 2.5),
        ("test.ir.taux", Unite::Part, ir),
    ])
}

fn legislation_depart() -> TableParametres {
    legislation(0.2, 1.6, 0.0, 0.1)
}

/// Barème de fixture (pas un barème de FIS-006).
struct BaremeTest;

impl BaremesEmployeur for BaremeTest {
    fn taux(&self, l: &TableParametres, tr: &Tranche) -> Result<[f64; 3], ErreurMoteur> {
        Ok([
            lire(l, "test.cotisations.brut"),
            lire(l, "test.allegement.taux") * indicatrice_moyenne(lire(l, "test.allegement.seuil"), tr),
            lire(l, "test.credit.taux") * indicatrice_moyenne(lire(l, "test.credit.seuil"), tr),
        ])
    }
}

/// IR linéaire de fixture (une tranche, sans décote ni plafonnement) : `taux × (S_s · i_sal + A_s · i_aut)`.
struct IrLineaire {
    salaires: Vec<f64>,
    autres: Vec<f64>,
}

impl ImpotsDirects for IrLineaire {
    fn par_segment(&self, l: &TableParametres, i: IndicesRevenu) -> Result<Vec<f64>, ErreurMoteur> {
        let t = lire(l, "test.ir.taux");
        Ok(self
            .salaires
            .iter()
            .zip(&self.autres)
            .map(|(s, a)| t * (s * i.salaires + a * i.autres))
            .collect())
    }
}

// ---------------------------------------------------------------------------------------------- paquet

struct Fixture {
    brutes: DonneesMacroBrutes,
    ir: IrLineaire,
}

fn tranches() -> Vec<Tranche> {
    let base = [
        (0.0, Some(1.0), 0.97, 0.3),
        (1.0, Some(2.0), 1.4, 0.4),
        (2.0, None, 3.0, 0.3),
    ];
    let r_moyen: f64 = base.iter().map(|(_, _, r, n)| r * n).sum();
    base.iter()
        .map(|&(b, h, r, n)| Tranche {
            borne_basse: b,
            borne_haute: h,
            r,
            n,
            m: n * r / r_moyen,
        })
        .collect()
}

/// Paquet dont tous les retards sont sur le sentier du monde central, `g_PA = 0`, sans emploi public ni
/// écart de calage ; `echelle` relève tous les prix et montants nominaux du départ (homogénéité).
fn fixture(echelle: f64, emploi_public: f64) -> Fixture {
    let p = centrale();
    let pil = p.ln_1_pi_e();
    let g = p.g_a / 4.0;
    let s = echelle;
    let (c, ih, i_f, g_ach, g_inv, x, m) = (4.2e11, 3.4e10, 1.0e11, 9.0e10, 3.5e10, 2.6e11, 2.7e11);
    let rho = -0.0005;
    let w_pub0 = 14_851.0;
    let y = (c + ih + i_f + g_ach + emploi_public * w_pub0 + g_inv + x - m) / (1.0 - rho);
    let pa = 3.3e7;
    let u = 0.08;
    let n_ns = 3.6e6;
    let nm = pa * (1.0 - u) - n_ns - emploi_public;
    let w = 11_000.0 * s;
    let lst = |v: f64, g: f64| [v * exp(-3.0 * g), v * exp(-2.0 * g), v * exp(-g), v];
    let ev = |a: [f64; 4]| a.map(|x| EurosVolume::nouveau(x).unwrap());
    let eu = |a: [f64; 4]| a.map(|x| Euros::nouveau(x).unwrap());
    let ip = |a: [f64; 4]| a.map(|x| IndicePrix::nouveau(x).unwrap());
    let tr = tranches();
    // δ^cal tel que τ^cot_{t0} = τ^pub.
    let l0 = legislation_depart();
    let tau_pub = 0.30;
    let mut somme = 0.0;
    for t in &tr {
        let [brut, a, _] = BaremeTest.taux(&l0, t).unwrap();
        somme += t.m * (brut - a);
    }
    let delta_cal = tau_pub - somme;
    let d2 = 0.11 * y * s;
    let d3 = 0.02 * y * s;
    let masse = w * nm;
    let ebe = y * s - w_pub0 * emploi_public * s - masse * (1.0 + tau_pub) - (d2 - d3);
    let etat = EtatMacro {
        trimestre: T0,
        pib_volume: ev(lst(y, g)),
        pib_valeur: eu(lst(y * s, g + pil)),
        consommation: EurosVolume::nouveau(c).unwrap(),
        investissement_menages: EurosVolume::nouveau(ih).unwrap(),
        investissement_entreprises: EurosVolume::nouveau(i_f).unwrap(),
        exportations: EurosVolume::nouveau(x).unwrap(),
        importations: EurosVolume::nouveau(m).unwrap(),
        prix_hors_taxes: ip(lst(s, pil)),
        prix_consommation: ip(lst(s, pil)),
        prix_etrangers: IndicePrix::nouveau(s).unwrap(),
        salaire_moyen: [w * exp(-(pil + g)), w].map(|x| EurosParTete::nouveau(x).unwrap()),
        chomage_taux: [Taux::nouveau(u).unwrap(); 2],
        emploi_salarie_marchand: Personnes::nouveau(nm).unwrap(),
        emploi_non_salarie: Personnes::nouveau(n_ns).unwrap(),
        emploi_public: [Personnes::nouveau(emploi_public).unwrap(); 2],
        population_active: [Personnes::nouveau(pa).unwrap(); 2],
        achats_publics_volume: EurosVolume::nouveau(g_ach).unwrap(),
        investissement_public_volume: EurosVolume::nouveau(g_inv).unwrap(),
        revenu_disponible_pondere: Euros::ZERO,
        log_taux_employeur_tranches: Vec::new(),
        excedent_brut_exploitation: Euros::nouveau(ebe).unwrap(),
        patrimoine_financier_net: [5e12, -3e12, -2.3e12, 3e11].map(|v| Euros::nouveau(v * s).unwrap()),
        dette_apu: Euros::nouveau(3.7e12 * s).unwrap(),
        solde_apu: eu(lst(-4e10 * s, g + pil)),
        prime_de_risque: Taux::nouveau(0.0085).unwrap(),
    };
    let exogenes = (1..=70)
        .scan(T0, |t, _| {
            *t = t.suivant();
            Some(ExogeneBrut {
                t: *t,
                demande_mondiale_croissance: None,
                prix_etrangers_croissance: None,
                population_active: Personnes::nouveau(pa).unwrap(),
                taux_allemand_10_ans: Taux::nouveau(0.03).unwrap(),
                indice_retraites: Ratio::nouveau(1.0).unwrap(),
            })
        })
        .collect();
    let segments = vec![
        SegmentMacro {
            id: "a".into(),
            cinquiemes: [0.4, 0.3, 0.2, 0.1, 0.0],
            part_transferts: 0.5,
            omega: [0.4, 0.5, 0.2],
        },
        SegmentMacro {
            id: "b".into(),
            cinquiemes: [0.0, 0.1, 0.2, 0.3, 0.4],
            part_transferts: 0.5,
            omega: [0.6, 0.5, 0.8],
        },
    ];
    let brutes = DonneesMacroBrutes {
        t0: T0,
        etat,
        ebe_precedent: Euros::nouveau(ebe * exp(-(pil + g))).unwrap(),
        exogenes,
        contenus: Contenus {
            mu_c: 0.25,
            mu_h: 0.27,
            mu_i: 0.32,
            mu_g: 0.24,
            mu_gi: 0.32,
            mu_x: 0.38,
        },
        mu_p: 0.2,
        part_revenus_distribues: 0.49,
        rho_cal: rho,
        taux_epargne_depart: 0.17,
        taux_epargne_reference: 0.1592,
        calage: Calage {
            ecart_consommation_apu: EurosVolume::ZERO,
            ecart_investissement_apu: EurosVolume::ZERO,
            ecart_ebe: EurosVolume::ZERO,
            delta_cal,
            taux_employeur_publie: Taux::nouveau(tau_pub).unwrap(),
            remuneration_publique_par_tete: EurosParTete::nouveau(w_pub0).unwrap(),
            part_salaire_brut_public: 0.661,
        },
        finances: FinancesDepart {
            taux_salarie_marchand: Taux::nouveau(0.22).unwrap(),
            taux_salarie_public: Taux::nouveau(0.2).unwrap(),
            taux_tva: Taux::nouveau(0.15).unwrap(),
            taux_accises: Taux::nouveau(0.04).unwrap(),
            impots_production: Euros::nouveau(d2).unwrap(),
            subventions: Euros::nouveau(d3).unwrap(),
            pensions: Euros::ZERO,
            transferts: Euros::ZERO,
            taux_apparent: Taux::nouveau(0.021).unwrap(),
            parts_detention: [0.01, 0.45, 0.54],
            capacite_financement_apu: Euros::nouveau(-4e10 * s).unwrap(),
        },
        tranches: tr,
        segments,
        historique: vec![PointHistorique {
            t: T0,
            observe: false,
            valeurs: [0.0018, 0.08, 0.02, -0.05, 1.2, 0.0085].map(|v| Ratio::nouveau(v).unwrap()),
            observees: [false; 6],
        }],
        branches: Vec::new(),
    };
    // IR linéaire sur les salaires seulement : sur le sentier (g_PA = 0), il croît comme le revenu.
    let ir = IrLineaire {
        salaires: vec![0.4 * masse, 0.6 * masse],
        autres: vec![0.0, 0.0],
    };
    Fixture { brutes, ir }
}

fn donnees(f: &Fixture, baremes: Option<&dyn BaremesEmployeur>) -> DonneesMacro {
    construire(
        f.brutes.clone(),
        &centrale(),
        &legislation_depart(),
        &f.ir,
        baremes,
    )
    .unwrap()
}

#[allow(clippy::too_many_arguments)]
/// Simulation de `n` trimestres ; `legislation(k)` : législation des trois mois du trimestre `k ≥ 1` ;
/// `chocs(k)` ; `finances` : fournisseur (non branché par défaut).
fn simuler(
    p: &ParametresCoeur,
    d: &DonneesMacro,
    ir: &dyn ImpotsDirects,
    baremes: Option<&dyn BaremesEmployeur>,
    finances: Option<&dyn FinancesPubliques>,
    n: usize,
    legislations: &dyn Fn(usize) -> [TableParametres; 3],
    chocs: &dyn Fn(usize) -> ChocsTrimestre,
) -> Result<Vec<(EtatMacro, ComptesTrimestre)>, ErreurMoteur> {
    let nb = FinancesNonBranchees { donnees: d };
    let cadre = Cadre {
        donnees: d,
        finances: finances.unwrap_or(&nb),
        impots: ir,
        baremes,
    };
    let mut etat = d.etat_depart.clone();
    let mut ln_a = [0.0, 0.0, 0.0];
    let mut sortie = Vec::with_capacity(n);
    for k in 1..=n {
        let ch = chocs(k);
        ln_a = [ln_a[1], ln_a[2], productivite_suivante(p, ln_a[2], &ch)];
        let l = legislations(k);
        let e = EntreesTrimestre {
            t: etat.trimestre.suivant(),
            legislations: [&l[0], &l[1], &l[2]],
            instabilite: [Ratio::ZERO; 3],
        };
        let (suivant, comptes) = trimestre(p, &etat, &e, &ch, ln_a, &cadre)?;
        etat = suivant.clone();
        sortie.push((suivant, comptes));
    }
    Ok(sortie)
}

fn constante(_: usize) -> [TableParametres; 3] {
    let l = legislation_depart();
    [l.clone(), l.clone(), l]
}

fn sans_choc(_: usize) -> ChocsTrimestre {
    ChocsTrimestre::default()
}

// ---------------------------------------------------------------------------------------------- tests

/// « Calage du départ » : en `t0`, chaque cible égale la valeur observée à 1e-12 près ; deux mondes donnent des
/// `κ_·` identiques au bit près ; I4 en `t0` est contrôlé au chargement.
#[test]
fn calage_du_depart() {
    let f = fixture(1.0, 0.0);
    let d = donnees(&f, Some(&BaremeTest));
    let p = centrale();
    let e = &d.etat_depart;
    let k = &d.kappas;
    let ym0 = EtatMacro::dernier(&e.pib_volume).valeur();
    let near = |a: f64, b: f64| assert!((a - b).abs() <= 1e-12 * b.abs().max(1.0), "{a} ≠ {b}");
    let c_cible = ln(e.revenu_disponible_pondere.valeur()) - 0.0 + k.c;
    near(c_cible, ln(e.consommation.valeur()));
    near(c_cible + k.h, ln(e.investissement_menages.valeur()));
    near(ln(ym0) + k.n, ln(e.emploi_salarie_marchand.valeur()));
    near(
        0.0 + 0.0 - p.chi_w * 100.0 * (e.chomage_taux[0].valeur() - e.chomage_taux[0].valeur()) + k.w,
        ln(11_000.0),
    );
    near(ln(ym0) + k.i, ln(e.investissement_entreprises.valeur()));
    near(k.x, ln(e.exportations.valeur()));
    let dm = demande_importee(
        &d.contenus,
        e.consommation.valeur(),
        e.investissement_menages.valeur(),
        e.investissement_entreprises.valeur(),
        e.achats_publics_volume.valeur(),
        e.investissement_public_volume.valeur(),
        e.exportations.valeur(),
    );
    near(ln(dm) + k.m, ln(e.importations.valeur()));
    // τ^cot_{t0} = τ^pub par construction de δ^cal (TRA-001, réserve T2).
    let tx = taux_employeur(&d, [&legislation_depart(); 3], Some(&BaremeTest)).unwrap();
    near(tx.tau_cot, 0.30);
    // Deux mondes différents : mêmes κ (aucune κ ne dépend de θ).
    let mut autre = centrale();
    autre.lambda_c = 0.5;
    autre.sigma_x = 0.6;
    autre.eps_bas = 0.9;
    let d2 = construire(
        f.brutes.clone(),
        &centrale(),
        &legislation_depart(),
        &f.ir,
        Some(&BaremeTest),
    )
    .unwrap();
    assert_eq!(d.kappas, d2.kappas);
    // Le premier trimestre vérifie I2, I3, I4 et I7.
    simuler(
        &autre,
        &d,
        &f.ir,
        Some(&BaremeTest),
        None,
        1,
        &constante,
        &sans_choc,
    )
    .unwrap();
    // Relecture (règle d'écriture de `macro.json` v2) : les flottants de calage écrits dans leur représentation la
    // plus courte se relisent au bit près, et I4 en t0 tient sur les valeurs relues.
    let mut relue = f.brutes.clone();
    let relire = |x: f64| -> f64 { format!("{x}").parse::<f64>().unwrap() };
    relue.rho_cal = relire(f.brutes.rho_cal);
    assert_eq!(relue.rho_cal.to_bits(), f.brutes.rho_cal.to_bits());
    relue.mu_p = relire(f.brutes.mu_p);
    relue.part_revenus_distribues = relire(f.brutes.part_revenus_distribues);
    relue.calage.delta_cal = relire(f.brutes.calage.delta_cal);
    assert_eq!(relue, f.brutes);
    construire(
        relue,
        &centrale(),
        &legislation_depart(),
        &f.ir,
        Some(&BaremeTest),
    )
    .unwrap();
    // Un `rho_cal` arrondi à 1e-8 (forme de la v1) casse I4 en t0 à 1e-9.
    let mut arrondie = f.brutes.clone();
    arrondie.rho_cal = (f.brutes.rho_cal * 1e8 + 0.37).trunc() / 1e8 - 4e-9;
    let err = construire(arrondie, &centrale(), &legislation_depart(), &f.ir, None).unwrap_err();
    assert_eq!(err.code(), "DONNEES_INVALIDES", "{err}");
    // I4 en t0 refusé au chargement si les composantes ne bouclent pas.
    let mut b = f.brutes.clone();
    b.etat.consommation = EurosVolume::nouveau(4.3e11).unwrap();
    let err = construire(b, &centrale(), &legislation_depart(), &f.ir, None).unwrap_err();
    assert_eq!(err.code(), "DONNEES_INVALIDES", "{err}");
}

/// « Sentier exact » : 60 trimestres sans choc ni réforme reproduisent `Y_t = Y_{t0} e^{k g*}` à 1e-9 près et
/// `c^TRA_t = 0` à 1e-12 près, TRA-001 branché sur le barème de fixture.
#[test]
fn sentier_exact() {
    let f = fixture(1.0, 0.0);
    let d = donnees(&f, Some(&BaremeTest));
    let p = centrale();
    let r = simuler(&p, &d, &f.ir, Some(&BaremeTest), None, 60, &constante, &sans_choc).unwrap();
    let y0 = EtatMacro::dernier(&d.etat_depart.pib_volume).valeur();
    let g = p.g_a / 4.0;
    let pi_annuel = exp(4.0 * p.ln_1_pi_e()) - 1.0;
    for (k, (e, c)) in r.iter().enumerate() {
        let k = (k + 1) as f64;
        let y = EtatMacro::dernier(&e.pib_volume).valeur();
        assert!((y / (y0 * exp(k * g)) - 1.0).abs() < 1e-9, "trimestre {k} : {y}");
        assert!(
            c.cout_travail.valeur().abs() < 1e-12,
            "c^TRA = {}",
            c.cout_travail.valeur()
        );
        assert!((c.variables[1].valeur() - 0.08).abs() < 1e-9);
        if k >= 4.0 {
            assert!(
                (c.variables[2].valeur() - pi_annuel).abs() < 1e-9,
                "inflation {}",
                c.variables[2].valeur()
            );
        }
    }
    // Sans barème (TRA-001 non branché), même sentier et c^TRA ≡ 0.
    let d_nb = donnees(&f, None);
    let r2 = simuler(&p, &d_nb, &f.ir, None, None, 60, &constante, &sans_choc).unwrap();
    for (k, (e, c)) in r2.iter().enumerate() {
        let y = EtatMacro::dernier(&e.pib_volume).valeur();
        assert!((y / (y0 * exp((k + 1) as f64 * g)) - 1.0).abs() < 1e-9);
        assert_eq!(c.cout_travail.valeur(), 0.0);
        assert_eq!(c.credit_salaires.valeur(), 0.0);
    }
}

/// « Homogénéité nominale » (barème de l'IR linéaire de fixture) : tous les prix, salaires et montants du départ
/// relevés de 1 % laissent les volumes inchangés à 1e-9 près et relèvent les prix de 1 %.
#[test]
fn homogeneite_nominale() {
    let p = centrale();
    let base = fixture(1.0, 0.0);
    let haut = fixture(1.01, 0.0);
    let ir_haut = IrLineaire {
        salaires: base.ir.salaires.iter().map(|x| x * 1.01).collect(),
        autres: vec![0.0, 0.0],
    };
    let d0 = donnees(&base, Some(&BaremeTest));
    let d1 = construire_sans_normalisation(
        haut.brutes.clone(),
        &p,
        &legislation_depart(),
        &ir_haut,
        Some(&BaremeTest),
    )
    .unwrap();
    let choc = |k: usize| ChocsTrimestre {
        demande: 0.003 * [1.0, -0.5, 0.2, -0.8][k % 4],
        productivite: 0.0,
        prix_importes: 0.004 * [-0.3, 0.9, -0.6, 0.1][k % 4],
    };
    let r0 = simuler(&p, &d0, &base.ir, Some(&BaremeTest), None, 12, &constante, &choc).unwrap();
    let r1 = simuler(&p, &d1, &ir_haut, Some(&BaremeTest), None, 12, &constante, &choc).unwrap();
    for ((a, _), (b, _)) in r0.iter().zip(&r1) {
        for (x, y) in [
            (a.pib_volume[3].valeur(), b.pib_volume[3].valeur()),
            (a.consommation.valeur(), b.consommation.valeur()),
            (
                a.emploi_salarie_marchand.valeur(),
                b.emploi_salarie_marchand.valeur(),
            ),
            (a.importations.valeur(), b.importations.valeur()),
        ] {
            assert!((y / x - 1.0).abs() < 1e-9, "volume {x} contre {y}");
        }
        for (x, y) in [
            (a.prix_consommation[3].valeur(), b.prix_consommation[3].valeur()),
            (a.prix_hors_taxes[3].valeur(), b.prix_hors_taxes[3].valeur()),
            (a.salaire_moyen[1].valeur(), b.salaire_moyen[1].valeur()),
        ] {
            assert!((y / x - 1.01).abs() < 1e-9, "prix {x} contre {y}");
        }
    }
}

/// Fournisseur de test : emploi public déplacé de `delta` (rémunéré à `P^ht w^pub_0`).
struct EmploiPublicDecale<'a> {
    base: FinancesNonBranchees<'a>,
    delta: f64,
}

impl FinancesPubliques for EmploiPublicDecale<'_> {
    fn taux(&self, l: [&TableParametres; 3]) -> Result<TauxFinances, ErreurMoteur> {
        self.base.taux(l)
    }
    fn depenses(
        &self,
        l: [&TableParametres; 3],
        c: &ContexteDepenses,
    ) -> Result<DepensesFinances, ErreurMoteur> {
        let mut d = self.base.depenses(l, c)?;
        d.emploi_public += self.delta;
        d.remunerations +=
            c.prix_hors_taxes * self.base.donnees.calage.remuneration_publique_par_tete.valeur() * self.delta;
        Ok(d)
    }
    fn apres_pib(&self, pib: f64, e: &EtatMacro) -> Result<ApresPib, ErreurMoteur> {
        self.base.apres_pib(pib, e)
    }
}

/// « Effet comptable de l'emploi public » : `Y^nm` varie de `±1 000 × w^pub_0` exactement, `ΔY` a le même signe ;
/// même équation dans les deux sens.
#[test]
fn effet_comptable_emploi_public() {
    let f = fixture(1.0, 50_000.0);
    let d = donnees(&f, None);
    let p = centrale();
    let w0 = d.calage.remuneration_publique_par_tete.valeur();
    let reference = simuler(&p, &d, &f.ir, None, None, 1, &constante, &sans_choc).unwrap();
    let ynm0 = reference[0].1.production_non_marchande.valeur();
    let y0 = reference[0].0.pib_volume[3].valeur();
    for delta in [1_000.0, -1_000.0] {
        let fin = EmploiPublicDecale {
            base: FinancesNonBranchees { donnees: &d },
            delta,
        };
        let r = simuler(&p, &d, &f.ir, None, Some(&fin), 1, &constante, &sans_choc).unwrap();
        let dynm = r[0].1.production_non_marchande.valeur() - ynm0;
        assert!(
            (dynm - delta * w0).abs() <= 1e-9 * (delta * w0).abs(),
            "ΔY^nm = {dynm}"
        );
        let dy = r[0].0.pib_volume[3].valeur() - y0;
        assert_eq!(dy.signum(), delta.signum(), "ΔY = {dy}");
    }
}

/// Monde tiré dans les lois de fixture (triangulaires de MAC-001 et TRA-001), pour la stabilité.
fn monde(graine: u64) -> ParametresCoeur {
    let mut p = centrale();
    let g = Graine::depuis_u64(graine).unwrap();
    let u = |id: &str| {
        tirage_indexe(
            g,
            CHOCS,
            &Cle::Epsilon {
                parametre: id.to_owned(),
            },
        )
        .uniforme_ouverte()
    };
    p.lambda_c = quantile_triangulaire(u("lc"), 0.16, 0.33, 0.53);
    p.chi_c = quantile_triangulaire(u("cc"), 0.0024, 0.0048, 0.0072);
    p.lambda_n = quantile_triangulaire(u("ln"), 0.15, 0.25, 0.35);
    p.g_a = quantile_triangulaire(u("ga"), 0.004, 0.007, 0.010);
    p.lambda_i = quantile_triangulaire(u("li"), 0.05, 0.085, 0.15);
    p.lambda_x = quantile_triangulaire(u("lx"), 0.10, 0.15, 0.25);
    p.sigma_x = quantile_triangulaire(u("sx"), 0.60, 0.73, 0.81);
    p.lambda_m = quantile_triangulaire(u("lm"), 0.05, 0.10, 0.20);
    p.sigma_m = quantile_triangulaire(u("sm"), 0.29, 0.35, 0.44);
    p.lambda_p = quantile_triangulaire(u("lp"), 0.10, 0.15, 0.25);
    p.delta_d = quantile_triangulaire(u("dd"), 0.03, 0.08, 0.10);
    p.lambda_w = quantile_triangulaire(u("lw"), 0.08, 0.13, 0.20);
    p.chi_w = quantile_triangulaire(u("cw"), 0.015, 0.018, 0.023);
    p
}

/// « Stabilité » (20 mondes en `cargo test` ; 1 000 dans `make valider`) : 60 trimestres, chocs actifs, aucune
/// valeur non finie, chômage dans [2 % ; 20 %], écart de production dans ± 8 %.
#[test]
fn stabilite_vingt_mondes() {
    stabilite(20);
}

/// La même propriété sur 1 000 mondes (`cargo test --release -- --ignored stabilite_mille_mondes`), pour la
/// suite de validation.
#[test]
#[ignore]
fn stabilite_mille_mondes() {
    stabilite(1000);
}

fn stabilite(nb_mondes: u64) {
    let f = fixture(1.0, 0.0);
    let d = donnees(&f, Some(&BaremeTest));
    for graine in 0..nb_mondes {
        let p = monde(graine);
        let g = Graine::depuis_u64(1_000 + graine).unwrap();
        let chocs = |k: usize| {
            let n = |type_choc: &str| {
                tirage_indexe(
                    g,
                    CHOCS,
                    &Cle::Choc {
                        t: TrimestreCivil {
                            annee: 2027 + (k / 4) as u16,
                            trimestre: (k % 4) as u8 + 1,
                        },
                        type_choc: type_choc.to_owned(),
                    },
                )
                .normale()
            };
            ChocsTrimestre::depuis_normales(
                &p,
                [
                    n("macro.demande"),
                    n("macro.productivite"),
                    n("macro.prix_importes"),
                ],
            )
        };
        let r = simuler(&p, &d, &f.ir, Some(&BaremeTest), None, 60, &constante, &chocs).unwrap();
        let y0 = EtatMacro::dernier(&d.etat_depart.pib_volume).valeur();
        let mut ln_a = 0.0;
        for (k, (e, c)) in r.iter().enumerate() {
            ln_a = productivite_suivante(&p, ln_a, &chocs(k + 1));
            let u = c.variables[1].valeur();
            assert!(
                (0.02..=0.20).contains(&u),
                "monde {graine}, trimestre {k} : chômage {u}"
            );
            let ecart = ln(e.pib_volume[3].valeur()) - (ln(y0) + ln_a);
            assert!(
                ecart.abs() < 0.08,
                "monde {graine}, trimestre {k} : écart {ecart}"
            );
        }
    }
}

/// TRA-001 : moyenne des trois mois (deux tiers), symétrie `±δ`, deux taux, évaluation par tranche.
#[test]
fn proprietes_tra001() {
    let f = fixture(1.0, 0.0);
    let d = donnees(&f, Some(&BaremeTest));
    let l0 = legislation_depart();
    let l1 = legislation(0.25, 1.6, 0.0, 0.1);
    let b: &dyn BaremesEmployeur = &BaremeTest;
    let base = taux_employeur(&d, [&l0, &l0, &l0], Some(b)).unwrap();
    let mois1 = taux_employeur(&d, [&l1, &l1, &l1], Some(b)).unwrap();
    let mois2 = taux_employeur(&d, [&l0, &l1, &l1], Some(b)).unwrap();
    for j in 0..d.tranches.len() {
        let e1 = mois1.ell[j] - base.ell[j];
        let e2 = mois2.ell[j] - base.ell[j];
        assert!((e2 - 2.0 / 3.0 * e1).abs() <= 1e-15, "tranche {j}");
    }
    // Symétrie à l'ordre 1 : ±δ sur le taux d'allègement.
    let plus = taux_employeur(
        &d,
        [&legislation(0.21, 1.6, 0.0, 0.1); 3].each_ref().map(|x| *x),
        Some(b),
    )
    .unwrap();
    let moins = taux_employeur(
        &d,
        [&legislation(0.19, 1.6, 0.0, 0.1); 3].each_ref().map(|x| *x),
        Some(b),
    )
    .unwrap();
    let (dp, dm) = (plus.tau_emp - base.tau_emp, moins.tau_emp - base.tau_emp);
    assert!(dp < 0.0 && dm > 0.0);
    assert!(((dp + dm) / dp).abs() < 0.01, "{dp} {dm}");
    // Deux taux : crédit non nul, législation constante dans le trimestre.
    let lc = legislation(0.2, 1.6, 0.06, 0.1);
    let tc = taux_employeur(&d, [&lc, &lc, &lc], Some(b)).unwrap();
    let somme_mc: f64 = d
        .tranches
        .iter()
        .zip(&tc.credit_moyen)
        .map(|(t, c)| t.m * c)
        .sum();
    assert!(
        (tc.tau_cot - base.tau_cot).abs() < 1e-15,
        "le crédit ne change pas τ^cot"
    );
    assert!(tc.tau_cot - tc.tau_emp > 0.0);
    assert!(((tc.tau_cot - tc.tau_emp) - somme_mc).abs() < 0.01 * somme_mc);
    // Seuil de bandeau déplacé de ±0,01 SMIC dans la tranche 1–2 : a(r_k) varie de ± b × 0,01 / largeur.
    let tr = &d.tranches[1];
    for ds in [0.01, -0.01] {
        let l = legislation(0.2, 1.6 + ds, 0.0, 0.1);
        let [_, a1, _] = BaremeTest.taux(&l, tr).unwrap();
        let [_, a0, _] = BaremeTest.taux(&l0, tr).unwrap();
        assert!((a1 - a0 - 0.2 * ds / 1.0).abs() < 1e-15);
    }
    // Sens : une baisse du taux employeur relève c^TRA et, à 2 ans, l'emploi salarié marchand.
    let p = centrale();
    let reforme = |k: usize| {
        let l = if k >= 1 {
            legislation(0.25, 1.6, 0.0, 0.1)
        } else {
            legislation_depart()
        };
        [l.clone(), l.clone(), l]
    };
    let r0 = simuler(&p, &d, &f.ir, Some(b), None, 8, &constante, &sans_choc).unwrap();
    let r1 = simuler(&p, &d, &f.ir, Some(b), None, 8, &reforme, &sans_choc).unwrap();
    assert!(r1[0].1.cout_travail.valeur() > 0.0);
    assert!(r1[7].0.emploi_salarie_marchand.valeur() > r0[7].0.emploi_salarie_marchand.valeur());
}

/// Invariant I7 : un emploi supérieur à la population active est une violation, sans repli.
#[test]
fn invariant_i7() {
    let f = fixture(1.0, 0.0);
    let d = donnees(&f, None);
    let fin = EmploiPublicDecale {
        base: FinancesNonBranchees { donnees: &d },
        delta: 5.0e6,
    };
    let err = simuler(
        &centrale(),
        &d,
        &f.ir,
        None,
        Some(&fin),
        1,
        &constante,
        &sans_choc,
    )
    .unwrap_err();
    assert_eq!(err.code(), "INVARIANT_COMPTABLE", "{err}");
}

/// `pib.croissance_annuelle` : produit dans l'ordre fixe, même formule dans les deux sens.
#[test]
fn croissance_annuelle_produit() {
    let g = [0.01, -0.02, 0.005, 0.0].map(|x| Ratio::nouveau(x).unwrap());
    let a = croissance_annuelle(g).unwrap().valeur();
    assert_eq!(a, (((1.0 + 0.01) * (1.0 - 0.02)) * (1.0 + 0.005)) * 1.0 - 1.0);
    let opp = croissance_annuelle(g.map(|x| Ratio::nouveau(-x.valeur()).unwrap()))
        .unwrap()
        .valeur();
    assert!(a < 0.0 && opp > 0.0);
}
