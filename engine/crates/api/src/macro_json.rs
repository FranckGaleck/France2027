//! Lecture de `macro.json` version 2 (`docs/DATA_CONTRACTS.md`, « `macro.json` version 2 : ce que lit le
//! moteur ») et résolution des données du cœur une fois par paquet (ADR 0003-A4b, point 15, et A8).

use f27_core::ErreurMoteur;
use f27_core::calendrier::{Calendrier, TrimestreCivil};
use f27_core::somme::somme_ordonnee;
use f27_core::unites::{Euros, EurosParTete, EurosVolume, IndicePrix, Personnes, Ratio, Taux};
use f27_econ::coeur::donnees::{
    Branche, Calage, Contenus, DonneesMacroBrutes, ExogeneBrut, FinancesDepart, PointHistorique,
    SegmentMacro, Tranche,
};
use f27_econ::coeur::menages::PopulationCoeur;
use f27_econ::coeur::variables::VARIABLES_C2;
use f27_econ::coeur::{DonneesMacro, EtatMacro, ParametresCoeur, construire};
use f27_econ::parametres::{Nature, Parametre, TableParametres};
use serde::Deserialize;

const MACRO: &str = "macro.json";
const FORMAT: &str = "france2027.macro";
/// Version de format lue par le moteur (contrat v2, J1-C1-4).
pub const VERSION_FORMAT_MACRO: u32 = 2;

fn invalide(detail: impl Into<String>) -> ErreurMoteur {
    ErreurMoteur::donnees(MACRO, detail)
}

#[derive(Deserialize)]
struct ValeurJson {
    id: String,
    valeur: Option<f64>,
    #[serde(default)]
    nature: Option<String>,
}

#[derive(Deserialize)]
struct PointJson {
    trimestre: TrimestreCivil,
    nature: String,
    valeurs: Vec<ValeurJson>,
}

#[derive(Deserialize)]
struct ScenarioJson {
    trimestre: TrimestreCivil,
    valeurs: Vec<ValeurJson>,
}

#[derive(Deserialize)]
struct BrancheJson {
    id: String,
    valeur_ajoutee_euros: f64,
    emploi: f64,
}

#[derive(Deserialize)]
struct SegmentJson {
    segment: String,
    parts_cinquiemes: Vec<f64>,
    part_transferts: f64,
}

#[derive(Deserialize)]
struct TrancheJson {
    borne_basse_smic: f64,
    borne_haute_smic: Option<f64>,
    salaire_moyen_smic: f64,
    part_emploi: f64,
    part_masse_salariale: f64,
}

#[derive(Deserialize)]
struct TranchesJson {
    tranches: Vec<TrancheJson>,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct SecteursJson {
    menages: f64,
    entreprises: f64,
    administrations: f64,
    reste_du_monde: f64,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct EtatJson {
    pib_volume: [f64; 4],
    pib_valeur: [f64; 4],
    consommation: f64,
    investissement_menages: f64,
    investissement_entreprises: f64,
    exportations: f64,
    importations: f64,
    prix_hors_taxes: [f64; 4],
    prix_consommation: [f64; 4],
    prix_etrangers: f64,
    salaire_moyen: [f64; 2],
    chomage_taux: [f64; 2],
    emploi_salarie_marchand: f64,
    emploi_non_salarie: f64,
    emploi_public: [f64; 2],
    population_active: [f64; 2],
    achats_publics_volume: f64,
    investissement_public_volume: f64,
    excedent_brut_exploitation: f64,
    patrimoine_financier_net: SecteursJson,
    dette_apu: f64,
    solde_apu: [f64; 4],
    prime_de_risque: f64,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct ContenusJson {
    mu_c: f64,
    mu_h: f64,
    mu_i: f64,
    mu_g: f64,
    mu_gi: f64,
    mu_x: f64,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct CalageJson {
    ecart_consommation_apu: f64,
    ecart_investissement_apu: f64,
    ecart_ebe: f64,
    delta_cal: Option<f64>,
    taux_employeur_publie: f64,
    remuneration_publique_par_tete: f64,
    part_salaire_brut_public: f64,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct DetentionJson {
    menages: f64,
    entreprises: f64,
    reste_du_monde: f64,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct FinancesJson {
    taux_salarie_marchand: f64,
    taux_salarie_public: f64,
    taux_tva: f64,
    taux_accises: f64,
    impots_production: f64,
    subventions: f64,
    pensions: f64,
    transferts: f64,
    taux_apparent: f64,
    parts_detention: DetentionJson,
    capacite_financement_apu: f64,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct CoeurJson {
    etat: EtatJson,
    ebe_precedent: f64,
    contenus: ContenusJson,
    mu_p: f64,
    part_revenus_distribues: f64,
    rho_cal: f64,
    taux_epargne_depart: f64,
    taux_epargne_reference: f64,
    calage: CalageJson,
    finances: FinancesJson,
}

/// En-tête, lu d'abord : une version inconnue est refusée avant toute autre clé.
#[derive(Deserialize)]
struct Entete {
    format: String,
    version_format: u32,
}

/// Racine : seuls les blocs lus par le moteur ; les autres (check, affichage) sont ignorés.
#[derive(Deserialize)]
struct MacroJson {
    millesime: u16,
    trimestre_depart: TrimestreCivil,
    historique_initial: Vec<PointJson>,
    scenario_exogene: Vec<ScenarioJson>,
    branches: Vec<BrancheJson>,
    segments: Vec<SegmentJson>,
    tranches_salaires: TranchesJson,
    coeur: CoeurJson,
}

fn taux(x: f64, quoi: &str) -> Result<Taux, ErreurMoteur> {
    Taux::nouveau(x).map_err(|e| invalide(format!("{quoi} : {e}")))
}

fn euros(x: f64, quoi: &str) -> Result<Euros, ErreurMoteur> {
    Euros::nouveau(x).map_err(|e| invalide(format!("{quoi} : {e}")))
}

fn volume(x: f64, quoi: &str) -> Result<EurosVolume, ErreurMoteur> {
    EurosVolume::nouveau(x).map_err(|e| invalide(format!("{quoi} : {e}")))
}

fn prix(x: f64, quoi: &str) -> Result<IndicePrix, ErreurMoteur> {
    IndicePrix::nouveau(x).map_err(|e| invalide(format!("{quoi} : {e}")))
}

fn personnes(x: f64, quoi: &str) -> Result<Personnes, ErreurMoteur> {
    Personnes::nouveau(x).map_err(|e| invalide(format!("{quoi} : {e}")))
}

fn etat(e: &EtatJson, t0: TrimestreCivil) -> Result<EtatMacro, ErreurMoteur> {
    let l4v = |a: [f64; 4], q: &str| -> Result<[EurosVolume; 4], ErreurMoteur> {
        Ok([
            volume(a[0], q)?,
            volume(a[1], q)?,
            volume(a[2], q)?,
            volume(a[3], q)?,
        ])
    };
    let l4e = |a: [f64; 4], q: &str| -> Result<[Euros; 4], ErreurMoteur> {
        Ok([euros(a[0], q)?, euros(a[1], q)?, euros(a[2], q)?, euros(a[3], q)?])
    };
    let l4p = |a: [f64; 4], q: &str| -> Result<[IndicePrix; 4], ErreurMoteur> {
        Ok([prix(a[0], q)?, prix(a[1], q)?, prix(a[2], q)?, prix(a[3], q)?])
    };
    let l2n = |a: [f64; 2], q: &str| -> Result<[Personnes; 2], ErreurMoteur> {
        Ok([personnes(a[0], q)?, personnes(a[1], q)?])
    };
    let p = &e.patrimoine_financier_net;
    Ok(EtatMacro {
        trimestre: t0,
        pib_volume: l4v(e.pib_volume, "pib_volume")?,
        pib_valeur: l4e(e.pib_valeur, "pib_valeur")?,
        consommation: volume(e.consommation, "consommation")?,
        investissement_menages: volume(e.investissement_menages, "investissement_menages")?,
        investissement_entreprises: volume(e.investissement_entreprises, "investissement_entreprises")?,
        exportations: volume(e.exportations, "exportations")?,
        importations: volume(e.importations, "importations")?,
        prix_hors_taxes: l4p(e.prix_hors_taxes, "prix_hors_taxes")?,
        prix_consommation: l4p(e.prix_consommation, "prix_consommation")?,
        prix_etrangers: prix(e.prix_etrangers, "prix_etrangers")?,
        salaire_moyen: [
            EurosParTete::nouveau(e.salaire_moyen[0])
                .map_err(|x| invalide(format!("salaire_moyen : {x}")))?,
            EurosParTete::nouveau(e.salaire_moyen[1])
                .map_err(|x| invalide(format!("salaire_moyen : {x}")))?,
        ],
        chomage_taux: [
            taux(e.chomage_taux[0], "chomage_taux")?,
            taux(e.chomage_taux[1], "chomage_taux")?,
        ],
        emploi_salarie_marchand: personnes(e.emploi_salarie_marchand, "emploi_salarie_marchand")?,
        emploi_non_salarie: personnes(e.emploi_non_salarie, "emploi_non_salarie")?,
        emploi_public: l2n(e.emploi_public, "emploi_public")?,
        population_active: l2n(e.population_active, "population_active")?,
        achats_publics_volume: volume(e.achats_publics_volume, "achats_publics_volume")?,
        investissement_public_volume: volume(e.investissement_public_volume, "investissement_public_volume")?,
        revenu_disponible_pondere: Euros::ZERO,
        log_taux_employeur_tranches: Vec::new(),
        excedent_brut_exploitation: euros(e.excedent_brut_exploitation, "excedent_brut_exploitation")?,
        patrimoine_financier_net: [
            euros(p.menages, "patrimoine_financier_net")?,
            euros(p.entreprises, "patrimoine_financier_net")?,
            euros(p.administrations, "patrimoine_financier_net")?,
            euros(p.reste_du_monde, "patrimoine_financier_net")?,
        ],
        dette_apu: euros(e.dette_apu, "dette_apu")?,
        solde_apu: l4e(e.solde_apu, "solde_apu")?,
        prime_de_risque: taux(e.prime_de_risque, "prime_de_risque")?,
    })
}

fn valeur_de<'a>(
    valeurs: &'a [ValeurJson],
    id: &str,
    quand: TrimestreCivil,
) -> Result<&'a ValeurJson, ErreurMoteur> {
    valeurs.iter().find(|v| v.id == id).ok_or_else(|| {
        invalide(format!(
            "{id} absent au trimestre {}T{}",
            quand.annee, quand.trimestre
        ))
    })
}

fn exogenes(s: &[ScenarioJson]) -> Result<Vec<ExogeneBrut>, ErreurMoteur> {
    s.iter()
        .map(|p| {
            let t = p.trimestre;
            let opt = |id: &str| -> Result<Option<f64>, ErreurMoteur> {
                let v = valeur_de(&p.valeurs, id, t)?;
                match (v.valeur, v.nature.as_deref()) {
                    (Some(x), _) => Ok(Some(x)),
                    (None, Some("sentier_reference")) => Ok(None),
                    (None, n) => Err(invalide(format!(
                        "{id} : null de nature {n:?} (sentier_reference attendu)"
                    ))),
                }
            };
            let requis = |id: &str| -> Result<f64, ErreurMoteur> {
                valeur_de(&p.valeurs, id, t)?
                    .valeur
                    .ok_or_else(|| invalide(format!("{id} : null interdit")))
            };
            let indice = valeur_de(&p.valeurs, "retraites_effectifs.indice", t)?
                .valeur
                .unwrap_or(1.0);
            Ok(ExogeneBrut {
                t,
                demande_mondiale_croissance: opt("demande_mondiale.croissance")?,
                prix_etrangers_croissance: opt("prix_etrangers.croissance")?,
                population_active: personnes(requis("population_active")?, "population_active")?,
                taux_allemand_10_ans: taux(requis("taux_allemand_10_ans")?, "taux_allemand_10_ans")?,
                indice_retraites: Ratio::nouveau(indice)?,
            })
        })
        .collect()
}

fn historique(h: &[PointJson]) -> Result<Vec<PointHistorique>, ErreurMoteur> {
    h.iter()
        .map(|p| {
            let mut valeurs = [Ratio::ZERO; 6];
            let mut observees = [false; 6];
            for (j, id) in VARIABLES_C2.iter().enumerate() {
                let v = valeur_de(&p.valeurs, id, p.trimestre)?;
                valeurs[j] = Ratio::nouveau(
                    v.valeur
                        .ok_or_else(|| invalide(format!("historique : {id} null")))?,
                )?;
                observees[j] = v.nature.as_deref().unwrap_or(p.nature.as_str()) == "observe";
            }
            Ok(PointHistorique {
                t: p.trimestre,
                observe: p.nature == "observe",
                valeurs,
                observees,
            })
        })
        .collect()
}

fn branches(b: &[BrancheJson]) -> Vec<Branche> {
    let va = somme_ordonnee(b.iter().map(|x| x.valeur_ajoutee_euros));
    let n = somme_ordonnee(b.iter().map(|x| x.emploi));
    b.iter()
        .map(|x| Branche {
            id: x.id.clone(),
            part_valeur_ajoutee: if va > 0.0 {
                x.valeur_ajoutee_euros / va
            } else {
                0.0
            },
            part_emploi: if n > 0.0 { x.emploi / n } else { 0.0 },
        })
        .collect()
}

/// Paramètres du cœur aux valeurs centrales du paquet.
pub fn parametres_centraux(parametres: &[Parametre]) -> Result<ParametresCoeur, ErreurMoteur> {
    ParametresCoeur::depuis(|id| {
        parametres
            .iter()
            .find(|p| p.id == id)
            .map(|p| p.centrale.brute())
            .ok_or_else(|| {
                ErreurMoteur::donnees("params.json", format!("paramètre {id} absent (MAC-001, TRA-001)"))
            })
    })
}

/// Législation légale de départ (valeurs centrales des paramètres `legal`).
pub fn legislation_depart(parametres: &[Parametre]) -> TableParametres {
    TableParametres::nouvelle(
        parametres
            .iter()
            .filter(|p| p.nature == Nature::Legal)
            .map(|p| f27_econ::parametres::EntreeParametre {
                id: p.id.clone(),
                valeur: p.centrale,
            })
            .collect(),
    )
}

/// Lit `macro.json` v2 et résout les données du cœur ; `calendrier` : date de départ des réglages.
pub fn lire_macro(
    octets: &[u8],
    millesime: u16,
    calendrier: &Calendrier,
    parametres: &[Parametre],
    population: &PopulationCoeur,
) -> Result<DonneesMacro, ErreurMoteur> {
    let entete: Entete =
        serde_json::from_slice(octets).map_err(|e| invalide(format!("JSON illisible : {e}")))?;
    if entete.format != FORMAT {
        return Err(invalide(format!(
            "format « {} » au lieu de « {FORMAT} »",
            entete.format
        )));
    }
    if entete.version_format != VERSION_FORMAT_MACRO {
        return Err(invalide(format!(
            "version_format {} ; version_format {VERSION_FORMAT_MACRO} attendu",
            entete.version_format
        )));
    }
    let m: MacroJson =
        serde_json::from_slice(octets).map_err(|e| invalide(format!("JSON illisible : {e}")))?;
    if m.millesime != millesime {
        return Err(invalide(format!(
            "millésime {} différent de celui de menages.json ({millesime})",
            m.millesime
        )));
    }
    let t0 = m.trimestre_depart;
    if calendrier.trimestre_de_depart().precedent() != t0 {
        return Err(invalide(format!(
            "trimestre_depart {}T{} : le trimestre qui précède le départ du calendrier est attendu",
            t0.annee, t0.trimestre
        )));
    }
    if m.segments.len() != population.segments.len()
        || m.segments
            .iter()
            .zip(&population.segments)
            .any(|(a, b)| &a.segment != b)
    {
        return Err(invalide(
            "segments : ordre différent de la colonne segment de menages.json",
        ));
    }
    let omega = population.parts_revenus();
    let segments =
        m.segments
            .iter()
            .zip(omega)
            .map(|(s, omega)| {
                let c: [f64; 5] =
                    s.parts_cinquiemes.as_slice().try_into().map_err(|_| {
                        invalide(format!("segment {} : 5 parts_cinquiemes attendues", s.segment))
                    })?;
                Ok(SegmentMacro {
                    id: s.segment.clone(),
                    cinquiemes: c,
                    part_transferts: s.part_transferts,
                    omega,
                })
            })
            .collect::<Result<Vec<_>, ErreurMoteur>>()?;
    let c = &m.coeur;
    let k = &c.calage;
    let f = &c.finances;
    let brutes = DonneesMacroBrutes {
        t0,
        etat: etat(&c.etat, t0)?,
        ebe_precedent: euros(c.ebe_precedent, "ebe_precedent")?,
        exogenes: exogenes(&m.scenario_exogene)?,
        contenus: Contenus {
            mu_c: c.contenus.mu_c,
            mu_h: c.contenus.mu_h,
            mu_i: c.contenus.mu_i,
            mu_g: c.contenus.mu_g,
            mu_gi: c.contenus.mu_gi,
            mu_x: c.contenus.mu_x,
        },
        mu_p: c.mu_p,
        part_revenus_distribues: c.part_revenus_distribues,
        rho_cal: c.rho_cal,
        taux_epargne_depart: c.taux_epargne_depart,
        taux_epargne_reference: c.taux_epargne_reference,
        calage: Calage {
            ecart_consommation_apu: volume(k.ecart_consommation_apu, "ecart_consommation_apu")?,
            ecart_investissement_apu: volume(k.ecart_investissement_apu, "ecart_investissement_apu")?,
            ecart_ebe: volume(k.ecart_ebe, "ecart_ebe")?,
            // Sans barèmes de FIS-006, `δ^cal` n'est pas lu (TRA-001 non branché).
            delta_cal: k.delta_cal.unwrap_or(0.0),
            taux_employeur_publie: taux(k.taux_employeur_publie, "taux_employeur_publie")?,
            remuneration_publique_par_tete: EurosParTete::nouveau(k.remuneration_publique_par_tete)
                .map_err(|e| invalide(format!("remuneration_publique_par_tete : {e}")))?,
            part_salaire_brut_public: k.part_salaire_brut_public,
        },
        finances: FinancesDepart {
            taux_salarie_marchand: taux(f.taux_salarie_marchand, "taux_salarie_marchand")?,
            taux_salarie_public: taux(f.taux_salarie_public, "taux_salarie_public")?,
            taux_tva: taux(f.taux_tva, "taux_tva")?,
            taux_accises: taux(f.taux_accises, "taux_accises")?,
            impots_production: euros(f.impots_production, "impots_production")?,
            subventions: euros(f.subventions, "subventions")?,
            pensions: euros(f.pensions, "pensions")?,
            transferts: euros(f.transferts, "transferts")?,
            taux_apparent: taux(f.taux_apparent, "taux_apparent")?,
            parts_detention: [
                f.parts_detention.menages,
                f.parts_detention.entreprises,
                f.parts_detention.reste_du_monde,
            ],
            capacite_financement_apu: euros(f.capacite_financement_apu, "capacite_financement_apu")?,
        },
        tranches: m
            .tranches_salaires
            .tranches
            .iter()
            .map(|t| Tranche {
                borne_basse: t.borne_basse_smic,
                borne_haute: t.borne_haute_smic,
                r: t.salaire_moyen_smic,
                n: t.part_emploi,
                m: t.part_masse_salariale,
            })
            .collect(),
        segments,
        historique: historique(&m.historique_initial)?,
        branches: branches(&m.branches),
    };
    let centrale = parametres_centraux(parametres)?;
    construire(
        brutes,
        &centrale,
        &legislation_depart(parametres),
        population,
        None,
    )
}
