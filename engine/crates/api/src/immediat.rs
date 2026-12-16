//! Réponse immédiate à un brouillon (ADR 0003-A4a, point 10) : règles avant et après, refus éventuel, effet
//! mécanique de FIS-001 (une passe de microsimulation, sans ensemble) et prix immédiat.

use f27_conseil::Lot;
use f27_core::ErreurMoteur;
use f27_core::somme::somme_ordonnee;
use f27_core::unites::{Euros, Poids};
use f27_econ::population::DonneesColonne;
use serde_json::json;

use crate::agregats::SORTIE_IR_DROITS_SIMPLES;
use crate::bornes::{Connus, completer_admissible, evaluer_lot};
use crate::donnees::Donnees;
use crate::etat::{Etat, Sorties};
use crate::fis001;
use crate::parametres::TableParametres;
use crate::prix::Prix;

/// Nom de la colonne des segments des foyers (B0).
pub const COLONNE_SEGMENT: &str = "segment";

fn ir(sorties: &Sorties) -> Result<&[Euros], ErreurMoteur> {
    sorties
        .colonne_euros(SORTIE_IR_DROITS_SIMPLES)
        .ok_or_else(|| ErreurMoteur::calcul("colonne d'impôt absente des sorties de FIS-001"))
}

fn sorties(etat: &Etat, donnees: &Donnees, legislation: &TableParametres) -> Result<Sorties, ErreurMoteur> {
    let l = fis001::legislation(legislation)?;
    let foyers = fis001::foyers(&etat.population, donnees.territoires())
        .map_err(|d| ErreurMoteur::donnees("menages.json", d))?;
    fis001::sorties(&foyers, &l)
}

/// Total national pondéré : par territoire dans l'ordre des foyers, puis territoires dans l'ordre (D7).
fn total(etat: &Etat, nt: usize, valeurs: &[Euros]) -> Euros {
    let pop = &etat.population;
    let mut t = vec![Euros::ZERO; nt];
    for (i, v) in valeurs.iter().enumerate() {
        t[pop.territoire_du_foyer(i)] += v.fois_poids(pop.poids_du_foyer(i));
    }
    somme_ordonnee(t)
}

/// JSON `Immediat` (`docs/DATA_CONTRACTS.md`). `base` : législation projetée (en vigueur, plus les commandes
/// de banc en attente).
pub(crate) fn immediat_json(
    etat: &Etat,
    donnees: &Donnees,
    base: &TableParametres,
    lot: &Lot,
    prix: &Prix,
) -> Result<String, ErreurMoteur> {
    let lot = lot.canonique(base)?;
    // Les leviers fermés sont refusés au dépôt et par `bornes` (A4b, point 19) ; l'effet immédiat d'un brouillon
    // reste calculable, comme sa prévision.
    let connus = Connus {
        reglages: &etat.reglages,
        monde: &etat.conseillers.ids,
        ouverts: None,
    };
    let regles: Vec<serde_json::Value> = lot
        .changements
        .iter()
        .map(|c| {
            let v = base.valeur(&c.id);
            json!({
                "id": c.id,
                "unite": v.map(|v| v.unite().nom()),
                "avant": v.map(|v| v.brute()),
                "apres": c.valeur,
            })
        })
        .collect();
    let (refus, effet) = match evaluer_lot(base, &connus, &lot) {
        Err(mut r) => {
            completer_admissible(base, &connus, &lot, &mut r);
            (
                serde_json::to_value(&r).unwrap_or_default(),
                serde_json::Value::Null,
            )
        }
        Ok(()) => (
            serde_json::Value::Null,
            effet_mecanique(etat, donnees, base, &lot)?,
        ),
    };
    let v = json!({
        "lot": serde_json::to_value(&lot).unwrap_or_default(),
        "empreinte_lot": lot.empreinte()?.hex(),
        "regles": regles,
        "refus": refus,
        "effet_mecanique": effet,
        "prix": serde_json::to_value(prix).unwrap_or_default(),
    });
    crate::agregats::vers_json(&v)
}

fn effet_mecanique(
    etat: &Etat,
    donnees: &Donnees,
    base: &TableParametres,
    lot: &Lot,
) -> Result<serde_json::Value, ErreurMoteur> {
    let nt = donnees.territoires().len();
    let avant_s = sorties(etat, donnees, base)?;
    let apres_s = sorties(etat, donnees, &lot.appliquer_a(base)?)?;
    let (avant, apres) = (ir(&avant_s)?, ir(&apres_s)?);
    let pop = &etat.population;
    let segments: Option<(&[String], &[Option<u16>])> = match pop.colonne(COLONNE_SEGMENT) {
        Some(DonneesColonne::Code { valeurs, indices }) => Some((valeurs, indices)),
        _ => None,
    };
    let ns = segments.map_or(0, |s| s.0.len());
    let mut seg_poids = vec![Poids::ZERO; ns];
    let mut seg_gagnants = vec![Poids::ZERO; ns];
    let mut seg_perdants = vec![Poids::ZERO; ns];
    let mut seg_variation = vec![Euros::ZERO; ns];
    let mut gagnants = Poids::ZERO;
    let mut perdants = Poids::ZERO;
    for i in 0..pop.nb_foyers() {
        let p = pop.poids_du_foyer(i);
        let d = apres[i] - avant[i];
        let s = segments.and_then(|(_, idx)| idx[i]).map(usize::from);
        if let Some(s) = s {
            seg_poids[s] += p;
            seg_variation[s] += d.fois_poids(p);
        }
        if d.valeur() < 0.0 {
            gagnants += p;
            if let Some(s) = s {
                seg_gagnants[s] += p;
            }
        } else if d.valeur() > 0.0 {
            perdants += p;
            if let Some(s) = s {
                seg_perdants[s] += p;
            }
        }
    }
    let recettes_avant = total(etat, nt, avant);
    let recettes_apres = total(etat, nt, apres);
    let par_segment: Vec<serde_json::Value> = segments
        .map(|(noms, _)| {
            noms.iter()
                .enumerate()
                .map(|(s, nom)| {
                    json!({
                        "segment": nom,
                        "foyers_representes": seg_poids[s].valeur(),
                        "foyers_gagnants": seg_gagnants[s].valeur(),
                        "foyers_perdants": seg_perdants[s].valeur(),
                        "variation_euros": seg_variation[s].valeur(),
                    })
                })
                .collect()
        })
        .unwrap_or_default();
    Ok(json!({
        "nature": "mecanique_avant_comportements",
        "recettes_ir_avant_euros": recettes_avant.valeur(),
        "recettes_ir_apres_euros": recettes_apres.valeur(),
        "variation_recettes_euros": (recettes_apres - recettes_avant).valeur(),
        "foyers_gagnants": gagnants.valeur(),
        "foyers_perdants": perdants.valeur(),
        "par_segment": par_segment,
    }))
}
