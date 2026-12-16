//! Branchement de FIS-001 (`f27_econ::fis001`) sur l'état : lecture des paramètres légaux, des colonnes de
//! foyers et production des colonnes de sortie. Aucune logique économique ici : la liquidation est dans
//! `f27_econ::fis001`. Déplacé de `f27-api` (où il reste exporté sous `f27_api::fis001`) pour que
//! `f27-conseil` puisse calculer l'effet mécanique sans dépendre de `f27-api` (ADR 0003-A4a, point 4).

use crate::fis001::{self, Foyer, Legislation, Situation, SourceParametres, Zone, colonnes};
use crate::parametres::{TableParametres, Valeur};
use crate::population::{DonneesColonne, Population};
use crate::sorties::{ColonneSortie, Sorties, ValeursSortie};
use crate::territoire::Territoire;
use f27_core::ErreurMoteur;
use f27_core::unites::{Euros, PartsFiscales, Taux};

fn unite_serie(prefixe: &str, suffixe: &str, attendue: &str) -> ErreurMoteur {
    ErreurMoteur::donnees(
        "params.json",
        format!("série {prefixe}<k>{suffixe} : unité {attendue} attendue"),
    )
}

impl SourceParametres for TableParametres {
    fn euros(&self, id: &str) -> Result<Euros, ErreurMoteur> {
        TableParametres::euros(self, id)
    }

    fn taux(&self, id: &str) -> Result<Taux, ErreurMoteur> {
        TableParametres::taux(self, id)
    }

    fn parts_fiscales(&self, id: &str) -> Result<PartsFiscales, ErreurMoteur> {
        TableParametres::parts_fiscales(self, id)
    }

    fn serie_euros(&self, prefixe: &str, suffixe: &str) -> Result<Vec<Euros>, ErreurMoteur> {
        self.serie_indexee(prefixe, suffixe)?
            .into_iter()
            .map(|v| match v {
                Valeur::Euros(e) => Ok(e),
                _ => Err(unite_serie(prefixe, suffixe, "euros")),
            })
            .collect()
    }

    fn serie_taux(&self, prefixe: &str, suffixe: &str) -> Result<Vec<Taux>, ErreurMoteur> {
        self.serie_indexee(prefixe, suffixe)?
            .into_iter()
            .map(|v| match v {
                Valeur::Part(t) => Ok(t),
                _ => Err(unite_serie(prefixe, suffixe, "part")),
            })
            .collect()
    }
}

/// Législation de FIS-001 lue depuis la table des paramètres légaux, contrôlée (pas de la loi, cohérence).
pub fn legislation(table: &TableParametres) -> Result<Legislation, ErreurMoteur> {
    Legislation::lire(table)
}

/// Colonne d'entrée exigée : présente, du bon type, sans `null`.
fn colonne<'a>(pop: &'a Population, nom: &str, type_attendu: &str) -> Result<&'a DonneesColonne, String> {
    let c = pop
        .colonne(nom)
        .ok_or_else(|| format!("colonne d'entrée {nom} de FIS-001 absente"))?;
    if c.type_registre() != type_attendu {
        return Err(format!(
            "colonne {nom} de type {} au lieu de {type_attendu}",
            c.type_registre()
        ));
    }
    Ok(c)
}

fn sans_null<T: Copy>(nom: &str, v: &[Option<T>]) -> Result<Vec<T>, String> {
    v.iter()
        .enumerate()
        .map(|(i, x)| x.ok_or_else(|| format!("colonne {nom} : null refusé (foyer d'indice {i})")))
        .collect()
}

fn entiers(pop: &Population, nom: &str) -> Result<Vec<i64>, String> {
    match colonne(pop, nom, "entier")? {
        DonneesColonne::Entier(v) => sans_null(nom, v),
        _ => unreachable!("type contrôlé"),
    }
}

fn booleens(pop: &Population, nom: &str) -> Result<Vec<bool>, String> {
    match colonne(pop, nom, "booleen")? {
        DonneesColonne::Booleen(v) => sans_null(nom, v),
        _ => unreachable!("type contrôlé"),
    }
}

fn montants(pop: &Population, nom: &str) -> Result<Vec<i64>, String> {
    match colonne(pop, nom, "euros_entiers")? {
        DonneesColonne::Euros(v) => sans_null(nom, v)?
            .into_iter()
            .map(|e| {
                e.en_entier()
                    .map_err(|_| format!("colonne {nom} : montant non entier"))
            })
            .collect(),
        _ => unreachable!("type contrôlé"),
    }
}

/// Codes d'une colonne, traduits par `traduire` ; toute valeur déclarée hors de la liste de la fiche est
/// refusée, même inutilisée.
fn codes<T: Copy>(
    pop: &Population,
    nom: &str,
    attendus: &[&str],
    traduire: impl Fn(&str) -> Option<T>,
) -> Result<Vec<T>, String> {
    match colonne(pop, nom, "code")? {
        DonneesColonne::Code { valeurs, indices } => {
            let table: Vec<T> = valeurs
                .iter()
                .map(|v| {
                    traduire(v).ok_or_else(|| {
                        format!("colonne {nom} : code « {v} » hors de la liste de FIS-001 {attendus:?}")
                    })
                })
                .collect::<Result<_, _>>()?;
            Ok(sans_null(nom, indices)?
                .into_iter()
                .map(|i| table[usize::from(i)])
                .collect())
        }
        _ => unreachable!("type contrôlé"),
    }
}

/// Foyers de FIS-001 dans l'ordre de la population, contrôlés (types, `null`, bornes et contraintes de la
/// fiche, zone outre-mer cohérente avec le territoire du ménage). Renvoie la raison d'un refus.
pub fn foyers(pop: &Population, territoires: &[Territoire]) -> Result<Vec<Foyer>, String> {
    use colonnes::*;
    let situation = codes(
        pop,
        SITUATION_FAMILIALE,
        &Situation::CODES,
        Situation::depuis_code,
    )?;
    let zone = codes(pop, ZONE_OUTRE_MER, &Zone::CODES, Zone::depuis_code)?;
    let enfants = entiers(pop, NB_ENFANTS_CHARGE)?;
    let age = entiers(pop, NB_DECLARANTS_65_ANS_OU_PLUS)?;
    let t = booleens(pop, PARENT_ISOLE)?;
    let l = booleens(pop, ANCIEN_PARENT_ISOLE)?;
    let s1 = montants(pop, SALAIRES_DECLARANT1)?;
    let s2 = montants(pop, SALAIRES_DECLARANT2)?;
    let p1 = montants(pop, PENSIONS_DECLARANT1)?;
    let p2 = montants(pop, PENSIONS_DECLARANT2)?;
    let x = montants(pop, AUTRES_REVENUS_NETS)?;
    let c = montants(pop, CHARGES_DEDUCTIBLES)?;
    let rfr = montants(pop, COMPLEMENT_RFR)?;
    let mut sortie = Vec::with_capacity(pop.nb_foyers());
    for i in 0..pop.nb_foyers() {
        let f = Foyer {
            situation: situation[i],
            nb_enfants_charge: enfants[i],
            parent_isole: t[i],
            ancien_parent_isole: l[i],
            nb_declarants_65_ans_ou_plus: age[i],
            salaires: [s1[i], s2[i]],
            pensions: [p1[i], p2[i]],
            autres_revenus_nets: x[i],
            charges_deductibles: c[i],
            complement_rfr: rfr[i],
            zone: zone[i],
        };
        let outre_mer = territoires[pop.territoire_du_foyer(i)].outre_mer;
        f.verifier(outre_mer)
            .map_err(|e| format!("foyer {} : {e}", pop.foyers.id[i]))?;
        sortie.push(f);
    }
    Ok(sortie)
}

fn euros_exacts(x: i128) -> Result<Euros, ErreurMoteur> {
    let entier = i64::try_from(x).map_err(|_| ErreurMoteur::ValeurNonFinie {
        contexte: "FIS-001 : montant hors des entiers 64 bits".to_owned(),
    })?;
    Euros::depuis_entier(entier)
}

/// Colonnes de sortie de FIS-001 (ordre de `variables_sortie`), pour tous les foyers.
pub fn sorties(foyers: &[Foyer], legislation: &Legislation) -> Result<Sorties, ErreurMoteur> {
    let n = foyers.len();
    let mut parts = Vec::with_capacity(n);
    let mut euros: [Vec<Euros>; 7] = Default::default();
    let mut tranche = Vec::with_capacity(n);
    for f in foyers {
        let l = fis001::liquider(f, legislation);
        let quarts = i64::try_from(l.parts_quarts).map_err(|_| ErreurMoteur::ValeurNonFinie {
            contexte: "FIS-001 : nombre de parts hors des entiers 64 bits".to_owned(),
        })?;
        parts.push(PartsFiscales::depuis_quarts(quarts)?);
        let valeurs = [
            l.revenu_imposable,
            l.ir_avant_decote,
            l.decote,
            l.ir_droits_simples,
            l.revenu_declare,
            l.revenu_apres_ir,
            l.revenu_fiscal_reference,
        ];
        for (col, v) in euros.iter_mut().zip(valeurs) {
            col.push(euros_exacts(v)?);
        }
        tranche.push(l.tranche_marginale);
    }
    let [r, i3, dec, ds, y, apres, rfr] = euros;
    let col = |nom: &str, valeurs: ValeursSortie| ColonneSortie {
        nom: nom.to_owned(),
        valeurs,
    };
    use colonnes::*;
    Ok(Sorties {
        colonnes: vec![
            col(PARTS_FISCALES, ValeursSortie::PartsFiscales(parts)),
            col(REVENU_IMPOSABLE, ValeursSortie::Euros(r)),
            col(IR_AVANT_DECOTE, ValeursSortie::Euros(i3)),
            col(DECOTE, ValeursSortie::Euros(dec)),
            col(IR_DROITS_SIMPLES, ValeursSortie::Euros(ds)),
            col(REVENU_DECLARE, ValeursSortie::Euros(y)),
            col(REVENU_APRES_IR, ValeursSortie::Euros(apres)),
            col(REVENU_FISCAL_REFERENCE, ValeursSortie::Euros(rfr)),
            col(TRANCHE_MARGINALE, ValeursSortie::Entier(tranche)),
        ],
    })
}
