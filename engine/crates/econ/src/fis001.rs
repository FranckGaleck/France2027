//! FIS-001 — Barème de l'impôt sur le revenu, effet mécanique (droits simples).
//!
//! Fiche : `docs/mecanismes/FIS-001.md` (équations 1 à 14, règles d'arrondi, contraintes de cohérence).
//! Liquidation en entiers exacts (ADR 0003-A1) : montants en euros entiers, parts en quarts de part, taux en
//! dix-millièmes, sommes intermédiaires en `i128` ; l'arrondi légal (euro le plus proche, la fraction 0,50
//! comptant pour 1) s'applique à la valeur rationnelle exacte par [`Arrondi::appliquer_rationnel`]. Aucune
//! valeur économique n'est écrite ici : tout vient des paramètres légaux `fiscal.ir.*` de l'état.

use f27_core::ErreurMoteur;
use f27_core::arrondi::Arrondi;
use f27_core::unites::{Euros, PartsFiscales, Taux};
use f27_macros::mecanisme;

/// Dénominateur des taux exprimés en dix-millièmes (pas de la loi, ADR 0003-A1).
const DIX_MILLE: i128 = 10_000;
/// Quarts de part par part.
const QUARTS: i128 = 4;

/// Borne technique (non économique) des montants d'entrée d'un foyer, en valeur absolue : 2^49 €. Elle
/// garantit que toute somme de la liquidation reste un entier exact en `f64` (2^53, ADR 0003-D7).
pub const MONTANT_ENTREE_MAX: i64 = 1 << 49;

/// Identifiants des paramètres légaux lus par FIS-001 (section « Paramètres » de la fiche).
pub mod ids {
    /// Préfixe des séries indexées du barème : `fiscal.ir.bareme.tranche_<k>.seuil` et `.taux`.
    pub const BAREME_PREFIXE: &str = "fiscal.ir.bareme.tranche_";
    pub const BAREME_SEUIL: &str = ".seuil";
    pub const BAREME_TAUX: &str = ".taux";
    pub const PARTS_BASE_PERSONNE_SEULE: &str = "fiscal.ir.qf.parts_base_personne_seule";
    pub const PARTS_BASE_COUPLE: &str = "fiscal.ir.qf.parts_base_couple";
    pub const MAJORATION_ENFANT_RANG_1_2: &str = "fiscal.ir.qf.majoration_enfant_rang_1_2";
    pub const MAJORATION_ENFANT_RANG_3_PLUS: &str = "fiscal.ir.qf.majoration_enfant_rang_3_plus";
    pub const MAJORATION_PARENT_ISOLE: &str = "fiscal.ir.qf.majoration_parent_isole";
    pub const MAJORATION_ANCIEN_PARENT_ISOLE: &str = "fiscal.ir.qf.majoration_ancien_parent_isole";
    pub const PLAFOND_DEMI_PART: &str = "fiscal.ir.qf.plafond_demi_part";
    pub const PLAFOND_PARENT_ISOLE: &str = "fiscal.ir.qf.plafond_parent_isole";
    pub const PLAFOND_ANCIEN_PARENT_ISOLE: &str = "fiscal.ir.qf.plafond_ancien_parent_isole";
    pub const REDUCTION_COMPLEMENTAIRE_VEUF: &str = "fiscal.ir.qf.reduction_complementaire_veuf";
    pub const DECOTE_PLAFOND_PERSONNE_SEULE: &str = "fiscal.ir.decote.plafond_personne_seule";
    pub const DECOTE_PLAFOND_COUPLE: &str = "fiscal.ir.decote.plafond_couple";
    pub const DECOTE_TAUX: &str = "fiscal.ir.decote.taux";
    pub const OUTRE_MER_GMR_TAUX: &str = "fiscal.ir.outre_mer.gmr.taux";
    pub const OUTRE_MER_GMR_PLAFOND: &str = "fiscal.ir.outre_mer.gmr.plafond";
    pub const OUTRE_MER_GUYANE_MAYOTTE_TAUX: &str = "fiscal.ir.outre_mer.guyane_mayotte.taux";
    pub const OUTRE_MER_GUYANE_MAYOTTE_PLAFOND: &str = "fiscal.ir.outre_mer.guyane_mayotte.plafond";
    pub const ABATTEMENT_SALAIRES_TAUX: &str = "fiscal.ir.abattement_salaires.taux";
    pub const ABATTEMENT_SALAIRES_MINIMUM: &str = "fiscal.ir.abattement_salaires.minimum";
    pub const ABATTEMENT_SALAIRES_PLAFOND: &str = "fiscal.ir.abattement_salaires.plafond";
    pub const ABATTEMENT_PENSIONS_TAUX: &str = "fiscal.ir.abattement_pensions.taux";
    pub const ABATTEMENT_PENSIONS_MINIMUM: &str = "fiscal.ir.abattement_pensions.minimum";
    pub const ABATTEMENT_PENSIONS_PLAFOND: &str = "fiscal.ir.abattement_pensions.plafond";
    pub const ABATTEMENT_AGE_SEUIL_1: &str = "fiscal.ir.abattement_age.seuil_1";
    pub const ABATTEMENT_AGE_MONTANT_1: &str = "fiscal.ir.abattement_age.montant_1";
    pub const ABATTEMENT_AGE_SEUIL_2: &str = "fiscal.ir.abattement_age.seuil_2";
    pub const ABATTEMENT_AGE_MONTANT_2: &str = "fiscal.ir.abattement_age.montant_2";

    /// Identifiant d'un paramètre de la série du barème.
    pub fn tranche(k: usize, suffixe: &str) -> String {
        format!("{BAREME_PREFIXE}{k}{suffixe}")
    }
}

/// Colonnes d'entrée (`variables_entree`) et de sortie (`variables_sortie`) de la fiche.
pub mod colonnes {
    pub const SITUATION_FAMILIALE: &str = "situation_familiale";
    pub const NB_ENFANTS_CHARGE: &str = "nb_enfants_charge";
    pub const PARENT_ISOLE: &str = "parent_isole";
    pub const ANCIEN_PARENT_ISOLE: &str = "ancien_parent_isole";
    pub const NB_DECLARANTS_65_ANS_OU_PLUS: &str = "nb_declarants_65_ans_ou_plus";
    pub const SALAIRES_DECLARANT1: &str = "salaires_declarant1_euros";
    pub const SALAIRES_DECLARANT2: &str = "salaires_declarant2_euros";
    pub const PENSIONS_DECLARANT1: &str = "pensions_declarant1_euros";
    pub const PENSIONS_DECLARANT2: &str = "pensions_declarant2_euros";
    pub const AUTRES_REVENUS_NETS: &str = "autres_revenus_nets_euros";
    pub const CHARGES_DEDUCTIBLES: &str = "charges_deductibles_euros";
    pub const COMPLEMENT_RFR: &str = "complement_rfr_euros";
    pub const ZONE_OUTRE_MER: &str = "zone_outre_mer";

    pub const PARTS_FISCALES: &str = "parts_fiscales";
    pub const REVENU_IMPOSABLE: &str = "revenu_imposable_euros";
    pub const IR_AVANT_DECOTE: &str = "ir_avant_decote_euros";
    pub const DECOTE: &str = "decote_euros";
    pub const IR_DROITS_SIMPLES: &str = "ir_droits_simples_euros";
    pub const REVENU_DECLARE: &str = "revenu_declare_euros";
    pub const REVENU_APRES_IR: &str = "revenu_apres_ir_euros";
    pub const REVENU_FISCAL_REFERENCE: &str = "revenu_fiscal_reference_euros";
    pub const TRANCHE_MARGINALE: &str = "tranche_marginale";

    /// Colonnes de sortie, dans l'ordre de `variables_sortie` de la fiche.
    pub const SORTIES: [&str; 9] = [
        PARTS_FISCALES,
        REVENU_IMPOSABLE,
        IR_AVANT_DECOTE,
        DECOTE,
        IR_DROITS_SIMPLES,
        REVENU_DECLARE,
        REVENU_APRES_IR,
        REVENU_FISCAL_REFERENCE,
        TRANCHE_MARGINALE,
    ];
}

// ------------------------------------------------------------------------------------------------ paramètres

/// Accès typé aux paramètres légaux, fourni par l'hôte du mécanisme (la table `legislation` de l'état).
pub trait SourceParametres {
    fn euros(&self, id: &str) -> Result<Euros, ErreurMoteur>;
    fn taux(&self, id: &str) -> Result<Taux, ErreurMoteur>;
    fn parts_fiscales(&self, id: &str) -> Result<PartsFiscales, ErreurMoteur>;
    /// Série indexée `<prefixe><k><suffixe>`, k = 1, 2, … contigus, en euros.
    fn serie_euros(&self, prefixe: &str, suffixe: &str) -> Result<Vec<Euros>, ErreurMoteur>;
    /// Série indexée `<prefixe><k><suffixe>`, k = 1, 2, … contigus, en part.
    fn serie_taux(&self, prefixe: &str, suffixe: &str) -> Result<Vec<Taux>, ErreurMoteur>;
}

/// Tranche du barème : seuil en euros, taux en dix-millièmes.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Tranche {
    pub seuil: i128,
    pub taux: i128,
}

/// Abattement proportionnel de 10 % (taux en dix-millièmes, minimum et plafond en euros).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Abattement {
    pub taux: i128,
    pub minimum: i128,
    pub plafond: i128,
}

/// Abattement des personnes âgées (CGI art. 157 bis), en euros.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct AbattementAge {
    pub seuil_1: i128,
    pub montant_1: i128,
    pub seuil_2: i128,
    pub montant_2: i128,
}

/// Quotient familial : parts en quarts de part, plafonds et réduction en euros.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct QuotientFamilial {
    pub parts_base_personne_seule: i128,
    pub parts_base_couple: i128,
    pub majoration_enfant_rang_1_2: i128,
    pub majoration_enfant_rang_3_plus: i128,
    pub majoration_parent_isole: i128,
    pub majoration_ancien_parent_isole: i128,
    pub plafond_demi_part: i128,
    pub plafond_parent_isole: i128,
    pub plafond_ancien_parent_isole: i128,
    pub reduction_complementaire_veuf: i128,
}

/// Décote : plafonds en euros, taux en dix-millièmes.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Decote {
    pub plafond_personne_seule: i128,
    pub plafond_couple: i128,
    pub taux: i128,
}

/// Réfaction outre-mer : taux en dix-millièmes, plafond en euros.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Refaction {
    pub taux: i128,
    pub plafond: i128,
}

/// Législation de FIS-001 en entiers exacts, lue depuis les paramètres légaux et contrôlée.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Legislation {
    pub bareme: Vec<Tranche>,
    pub qf: QuotientFamilial,
    pub decote: Decote,
    pub outre_mer_gmr: Refaction,
    pub outre_mer_guyane_mayotte: Refaction,
    pub abattement_salaires: Abattement,
    pub abattement_pensions: Abattement,
    pub abattement_age: AbattementAge,
}

fn hors_domaine(id: &str, valeur: f64, detail: impl Into<String>) -> ErreurMoteur {
    ErreurMoteur::ValeurHorsDomaine {
        id: id.to_owned(),
        valeur,
        detail: detail.into(),
    }
}

/// Rattache une erreur de conversion entière à l'identifiant du paramètre.
fn avec_id(id: &str, valeur: f64, e: ErreurMoteur) -> ErreurMoteur {
    match e {
        ErreurMoteur::ValeurHorsDomaine { detail, .. } => hors_domaine(id, valeur, detail),
        autre => autre,
    }
}

fn euros<S: SourceParametres + ?Sized>(src: &S, id: &str) -> Result<i128, ErreurMoteur> {
    let v = src.euros(id)?;
    v.en_entier()
        .map(i128::from)
        .map_err(|e| avec_id(id, v.valeur(), e))
}

fn taux<S: SourceParametres + ?Sized>(src: &S, id: &str) -> Result<i128, ErreurMoteur> {
    let v = src.taux(id)?;
    v.en_dix_milliemes()
        .map(i128::from)
        .map_err(|e| avec_id(id, v.valeur(), e))
}

fn quarts<S: SourceParametres + ?Sized>(src: &S, id: &str) -> Result<i128, ErreurMoteur> {
    let v = src.parts_fiscales(id)?;
    v.en_quarts()
        .map(i128::from)
        .map_err(|e| avec_id(id, v.valeur(), e))
}

impl Legislation {
    /// Lit les paramètres de la fiche, les convertit en entiers exacts (refus d'une valeur hors du pas de la
    /// loi) et contrôle les contraintes de cohérence. Erreur : `ValeurHorsDomaine` pour une législation
    /// incohérente ; `ParametreInconnu` ou `DonneesInvalides` si un paramètre manque ou n'a pas la bonne unité.
    #[mecanisme("FIS-001")]
    pub fn lire<S: SourceParametres + ?Sized>(src: &S) -> Result<Legislation, ErreurMoteur> {
        use ids::*;
        let seuils = src.serie_euros(BAREME_PREFIXE, BAREME_SEUIL)?;
        let taux_serie = src.serie_taux(BAREME_PREFIXE, BAREME_TAUX)?;
        if seuils.is_empty() || seuils.len() != taux_serie.len() {
            return Err(hors_domaine(
                BAREME_PREFIXE,
                seuils.len() as f64,
                format!(
                    "séries du barème de longueurs différentes ou vides ({} seuils, {} taux)",
                    seuils.len(),
                    taux_serie.len()
                ),
            ));
        }
        let mut bareme = Vec::with_capacity(seuils.len());
        for (k, (s, t)) in seuils.iter().zip(&taux_serie).enumerate() {
            let id_s = tranche(k + 1, BAREME_SEUIL);
            let id_t = tranche(k + 1, BAREME_TAUX);
            bareme.push(Tranche {
                seuil: s
                    .en_entier()
                    .map(i128::from)
                    .map_err(|e| avec_id(&id_s, s.valeur(), e))?,
                taux: t
                    .en_dix_milliemes()
                    .map(i128::from)
                    .map_err(|e| avec_id(&id_t, t.valeur(), e))?,
            });
        }
        let l = Legislation {
            bareme,
            qf: QuotientFamilial {
                parts_base_personne_seule: quarts(src, PARTS_BASE_PERSONNE_SEULE)?,
                parts_base_couple: quarts(src, PARTS_BASE_COUPLE)?,
                majoration_enfant_rang_1_2: quarts(src, MAJORATION_ENFANT_RANG_1_2)?,
                majoration_enfant_rang_3_plus: quarts(src, MAJORATION_ENFANT_RANG_3_PLUS)?,
                majoration_parent_isole: quarts(src, MAJORATION_PARENT_ISOLE)?,
                majoration_ancien_parent_isole: quarts(src, MAJORATION_ANCIEN_PARENT_ISOLE)?,
                plafond_demi_part: euros(src, PLAFOND_DEMI_PART)?,
                plafond_parent_isole: euros(src, PLAFOND_PARENT_ISOLE)?,
                plafond_ancien_parent_isole: euros(src, PLAFOND_ANCIEN_PARENT_ISOLE)?,
                reduction_complementaire_veuf: euros(src, REDUCTION_COMPLEMENTAIRE_VEUF)?,
            },
            decote: Decote {
                plafond_personne_seule: euros(src, DECOTE_PLAFOND_PERSONNE_SEULE)?,
                plafond_couple: euros(src, DECOTE_PLAFOND_COUPLE)?,
                taux: taux(src, DECOTE_TAUX)?,
            },
            outre_mer_gmr: Refaction {
                taux: taux(src, OUTRE_MER_GMR_TAUX)?,
                plafond: euros(src, OUTRE_MER_GMR_PLAFOND)?,
            },
            outre_mer_guyane_mayotte: Refaction {
                taux: taux(src, OUTRE_MER_GUYANE_MAYOTTE_TAUX)?,
                plafond: euros(src, OUTRE_MER_GUYANE_MAYOTTE_PLAFOND)?,
            },
            abattement_salaires: Abattement {
                taux: taux(src, ABATTEMENT_SALAIRES_TAUX)?,
                minimum: euros(src, ABATTEMENT_SALAIRES_MINIMUM)?,
                plafond: euros(src, ABATTEMENT_SALAIRES_PLAFOND)?,
            },
            abattement_pensions: Abattement {
                taux: taux(src, ABATTEMENT_PENSIONS_TAUX)?,
                minimum: euros(src, ABATTEMENT_PENSIONS_MINIMUM)?,
                plafond: euros(src, ABATTEMENT_PENSIONS_PLAFOND)?,
            },
            abattement_age: AbattementAge {
                seuil_1: euros(src, ABATTEMENT_AGE_SEUIL_1)?,
                montant_1: euros(src, ABATTEMENT_AGE_MONTANT_1)?,
                seuil_2: euros(src, ABATTEMENT_AGE_SEUIL_2)?,
                montant_2: euros(src, ABATTEMENT_AGE_MONTANT_2)?,
            },
        };
        l.verifier()?;
        Ok(l)
    }

    /// Contraintes de cohérence de la fiche (section « Contraintes de cohérence de la législation »), plus
    /// les domaines des réformes jouables : taux dans [0, 1], montants et majorations de parts ≥ 0. Mêmes
    /// règles quel que soit le sens de la modification. Erreur : `ValeurHorsDomaine`.
    pub fn verifier(&self) -> Result<(), ErreurMoteur> {
        use ids::*;
        let f = |x: i128| x as f64;
        let premier = self
            .bareme
            .first()
            .ok_or_else(|| hors_domaine(BAREME_PREFIXE, 0.0, "barème sans tranche"))?;
        if premier.seuil != 0 {
            return Err(hors_domaine(
                &tranche(1, BAREME_SEUIL),
                f(premier.seuil),
                "le seuil de la première tranche doit être 0 (le barème couvre tout revenu dès 0 €)",
            ));
        }
        for (k, paire) in self.bareme.windows(2).enumerate() {
            if paire[1].seuil <= paire[0].seuil {
                return Err(hors_domaine(
                    &tranche(k + 2, BAREME_SEUIL),
                    f(paire[1].seuil),
                    format!(
                        "seuils du barème strictement croissants exigés (tranche {} : {} €)",
                        k + 1,
                        paire[0].seuil
                    ),
                ));
            }
        }
        for (k, t) in self.bareme.iter().enumerate() {
            if !(0..=DIX_MILLE).contains(&t.taux) {
                return Err(hors_domaine(
                    &tranche(k + 1, BAREME_TAUX),
                    f(t.taux) / 1e4,
                    "taux entre 0 et 1",
                ));
            }
        }
        let qf = &self.qf;
        let d = &self.decote;
        let positifs: [(&str, i128, i128); 22] = [
            (PARTS_BASE_PERSONNE_SEULE, qf.parts_base_personne_seule, QUARTS),
            (PARTS_BASE_COUPLE, qf.parts_base_couple, QUARTS),
            (MAJORATION_ENFANT_RANG_1_2, qf.majoration_enfant_rang_1_2, QUARTS),
            (
                MAJORATION_ENFANT_RANG_3_PLUS,
                qf.majoration_enfant_rang_3_plus,
                QUARTS,
            ),
            (MAJORATION_PARENT_ISOLE, qf.majoration_parent_isole, QUARTS),
            (
                MAJORATION_ANCIEN_PARENT_ISOLE,
                qf.majoration_ancien_parent_isole,
                QUARTS,
            ),
            (PLAFOND_DEMI_PART, qf.plafond_demi_part, 1),
            (PLAFOND_PARENT_ISOLE, qf.plafond_parent_isole, 1),
            (PLAFOND_ANCIEN_PARENT_ISOLE, qf.plafond_ancien_parent_isole, 1),
            (REDUCTION_COMPLEMENTAIRE_VEUF, qf.reduction_complementaire_veuf, 1),
            (DECOTE_PLAFOND_PERSONNE_SEULE, d.plafond_personne_seule, 1),
            (DECOTE_PLAFOND_COUPLE, d.plafond_couple, 1),
            (OUTRE_MER_GMR_PLAFOND, self.outre_mer_gmr.plafond, 1),
            (
                OUTRE_MER_GUYANE_MAYOTTE_PLAFOND,
                self.outre_mer_guyane_mayotte.plafond,
                1,
            ),
            (ABATTEMENT_SALAIRES_MINIMUM, self.abattement_salaires.minimum, 1),
            (ABATTEMENT_SALAIRES_PLAFOND, self.abattement_salaires.plafond, 1),
            (ABATTEMENT_PENSIONS_MINIMUM, self.abattement_pensions.minimum, 1),
            (ABATTEMENT_PENSIONS_PLAFOND, self.abattement_pensions.plafond, 1),
            (ABATTEMENT_AGE_SEUIL_1, self.abattement_age.seuil_1, 1),
            (ABATTEMENT_AGE_MONTANT_1, self.abattement_age.montant_1, 1),
            (ABATTEMENT_AGE_SEUIL_2, self.abattement_age.seuil_2, 1),
            (ABATTEMENT_AGE_MONTANT_2, self.abattement_age.montant_2, 1),
        ];
        for (id, v, q) in positifs {
            if v < 0 {
                return Err(hors_domaine(id, f(v) / f(q), "valeur positive ou nulle exigée"));
            }
        }
        let taux = [
            (DECOTE_TAUX, d.taux),
            (OUTRE_MER_GMR_TAUX, self.outre_mer_gmr.taux),
            (OUTRE_MER_GUYANE_MAYOTTE_TAUX, self.outre_mer_guyane_mayotte.taux),
            (ABATTEMENT_SALAIRES_TAUX, self.abattement_salaires.taux),
            (ABATTEMENT_PENSIONS_TAUX, self.abattement_pensions.taux),
        ];
        for (id, t) in taux {
            if !(0..=DIX_MILLE).contains(&t) {
                return Err(hors_domaine(id, f(t) / 1e4, "taux entre 0 et 1"));
            }
        }
        let ordres = [
            (
                ABATTEMENT_SALAIRES_MINIMUM,
                self.abattement_salaires.minimum,
                self.abattement_salaires.plafond,
                "abattement_salaires.minimum ≤ abattement_salaires.plafond",
            ),
            (
                ABATTEMENT_PENSIONS_MINIMUM,
                self.abattement_pensions.minimum,
                self.abattement_pensions.plafond,
                "abattement_pensions.minimum ≤ abattement_pensions.plafond",
            ),
            (
                ABATTEMENT_AGE_SEUIL_1,
                self.abattement_age.seuil_1,
                self.abattement_age.seuil_2,
                "abattement_age.seuil_1 ≤ abattement_age.seuil_2",
            ),
            (
                ABATTEMENT_AGE_MONTANT_2,
                self.abattement_age.montant_2,
                self.abattement_age.montant_1,
                "abattement_age.montant_2 ≤ abattement_age.montant_1",
            ),
            (
                PARTS_BASE_PERSONNE_SEULE,
                qf.parts_base_personne_seule,
                qf.parts_base_couple,
                "qf.parts_base_personne_seule ≤ qf.parts_base_couple",
            ),
        ];
        for (id, petit, grand, regle) in ordres {
            if petit > grand {
                let q = if id == PARTS_BASE_PERSONNE_SEULE {
                    QUARTS
                } else {
                    1
                };
                return Err(hors_domaine(
                    id,
                    f(petit) / f(q),
                    format!("législation incohérente : {regle} exigé"),
                ));
            }
        }
        Ok(())
    }
}

// ------------------------------------------------------------------------------------------------ foyers

/// Situation familiale au 31 décembre (colonne `situation_familiale`).
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum Situation {
    #[default]
    Celibataire,
    MariePacse,
    DivorceSepare,
    Veuf,
}

impl Situation {
    /// Codes de la colonne, dans l'ordre des variantes.
    pub const CODES: [&'static str; 4] = ["celibataire", "marie_pacse", "divorce_separe", "veuf"];
    const TOUTES: [Situation; 4] = [
        Situation::Celibataire,
        Situation::MariePacse,
        Situation::DivorceSepare,
        Situation::Veuf,
    ];

    /// Situation depuis son code.
    pub fn depuis_code(code: &str) -> Option<Situation> {
        Self::CODES
            .iter()
            .position(|c| *c == code)
            .map(|i| Self::TOUTES[i])
    }
}

/// Zone de domicile (colonne `zone_outre_mer`).
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum Zone {
    #[default]
    Metropole,
    GuadeloupeMartiniqueReunion,
    GuyaneMayotte,
}

impl Zone {
    /// Codes de la colonne, dans l'ordre des variantes.
    pub const CODES: [&'static str; 3] = ["metropole", "guadeloupe_martinique_reunion", "guyane_mayotte"];
    const TOUTES: [Zone; 3] = [
        Zone::Metropole,
        Zone::GuadeloupeMartiniqueReunion,
        Zone::GuyaneMayotte,
    ];

    /// Zone depuis son code.
    pub fn depuis_code(code: &str) -> Option<Zone> {
        Self::CODES
            .iter()
            .position(|c| *c == code)
            .map(|i| Self::TOUTES[i])
    }
}

/// Foyer fiscal : colonnes d'entrée de la fiche (montants en euros entiers annuels du millésime).
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Foyer {
    pub situation: Situation,
    pub nb_enfants_charge: i64,
    pub parent_isole: bool,
    pub ancien_parent_isole: bool,
    pub nb_declarants_65_ans_ou_plus: i64,
    pub salaires: [i64; 2],
    pub pensions: [i64; 2],
    pub autres_revenus_nets: i64,
    pub charges_deductibles: i64,
    pub complement_rfr: i64,
    pub zone: Zone,
}

impl Foyer {
    /// Contraintes de la fiche qui font refuser le fichier (section « Entrées ») ; `outre_mer` est le
    /// drapeau du territoire du ménage. Renvoie la raison du refus.
    pub fn verifier(&self, outre_mer: bool) -> Result<(), String> {
        use Situation::*;
        let couple = self.situation == MariePacse;
        if !(0..=12).contains(&self.nb_enfants_charge) {
            return Err(format!(
                "nb_enfants_charge = {} hors de 0 à 12",
                self.nb_enfants_charge
            ));
        }
        let max65 = if couple { 2 } else { 1 };
        if !(0..=max65).contains(&self.nb_declarants_65_ans_ou_plus) {
            return Err(format!(
                "nb_declarants_65_ans_ou_plus = {} hors de 0 à {max65}",
                self.nb_declarants_65_ans_ou_plus
            ));
        }
        if self.parent_isole && self.ancien_parent_isole {
            return Err("parent_isole et ancien_parent_isole vrais ensemble".to_owned());
        }
        if self.parent_isole
            && !(matches!(self.situation, Celibataire | DivorceSepare) && self.nb_enfants_charge >= 1)
        {
            return Err(
                "parent_isole vrai exige celibataire ou divorce_separe et au moins un enfant à charge"
                    .to_owned(),
            );
        }
        if self.ancien_parent_isole && (couple || self.nb_enfants_charge != 0) {
            return Err("ancien_parent_isole vrai exige une personne seule sans enfant à charge".to_owned());
        }
        if !couple && (self.salaires[1] != 0 || self.pensions[1] != 0) {
            return Err("revenus du déclarant 2 non nuls hors marie_pacse".to_owned());
        }
        let montants = [
            (colonnes::SALAIRES_DECLARANT1, self.salaires[0], true),
            (colonnes::SALAIRES_DECLARANT2, self.salaires[1], true),
            (colonnes::PENSIONS_DECLARANT1, self.pensions[0], true),
            (colonnes::PENSIONS_DECLARANT2, self.pensions[1], true),
            (colonnes::AUTRES_REVENUS_NETS, self.autres_revenus_nets, false),
            (colonnes::CHARGES_DEDUCTIBLES, self.charges_deductibles, true),
            (colonnes::COMPLEMENT_RFR, self.complement_rfr, true),
        ];
        for (nom, v, positif) in montants {
            if positif && v < 0 {
                return Err(format!("{nom} = {v} négatif"));
            }
            if v.unsigned_abs() > MONTANT_ENTREE_MAX as u64 {
                return Err(format!("{nom} = {v} au-delà de 2^49 € en valeur absolue"));
            }
        }
        if (self.zone != Zone::Metropole) != outre_mer {
            return Err(format!(
                "zone_outre_mer {} incohérente avec un territoire {}",
                Zone::CODES[self.zone as usize],
                if outre_mer {
                    "d'outre-mer"
                } else {
                    "métropolitain"
                }
            ));
        }
        Ok(())
    }
}

// ------------------------------------------------------------------------------------------------ liquidation

/// Résultat de la liquidation d'un foyer : sorties de la fiche et étapes intermédiaires, en entiers exacts
/// (euros, sauf `parts_quarts` en quarts de part).
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Liquidation {
    /// Déductions de 10 % sur les salaires, par déclarant (équation 1).
    pub abattement_salaires: [i128; 2],
    /// Abattement de 10 % sur les pensions du foyer (équation 2).
    pub abattement_pensions: i128,
    /// Revenu net global (équation 4).
    pub revenu_net_global: i128,
    /// Abattement des personnes âgées (équation 5).
    pub abattement_age: i128,
    /// Revenu net imposable `R` (équation 6).
    pub revenu_imposable: i128,
    /// Parts `N` en quarts de part (équation 7).
    pub parts_quarts: i128,
    /// Parts de référence `N₀` en quarts de part.
    pub parts_reference_quarts: i128,
    /// Impôt du barème pour `N` parts, `I` (équation 8).
    pub impot_bareme: i128,
    /// Impôt du barème pour `N₀` parts, `A`.
    pub impot_reference: i128,
    /// Plafond de l'avantage `B` (équation 9).
    pub plafond_avantage: i128,
    /// Impôt plafonné `I₁` (équation 10).
    pub impot_plafonne: i128,
    /// Réduction complémentaire des veufs `H` (équation 11).
    pub reduction_veuf: i128,
    /// `I₂` (équation 11).
    pub impot_apres_reduction: i128,
    /// Réfaction outre-mer `RD` (équation 12).
    pub refaction: i128,
    /// `I₃` : sortie `ir_avant_decote_euros` (équation 12).
    pub ir_avant_decote: i128,
    /// Décote `DEC` (équation 13).
    pub decote: i128,
    /// Droits simples `DS` (équation 14).
    pub ir_droits_simples: i128,
    /// Revenu déclaré `Y`.
    pub revenu_declare: i128,
    /// `Y − DS`.
    pub revenu_apres_ir: i128,
    /// `R + complement_rfr`.
    pub revenu_fiscal_reference: i128,
    /// Indice de la tranche qui contient `R / N` (1 à K).
    pub tranche_marginale: u32,
}

#[inline]
fn arr(numerateur: i128, denominateur: i128) -> i128 {
    Arrondi::EuroLePlusProche.appliquer_rationnel(numerateur, denominateur)
}

/// Impôt du barème `Imp(R, n)` (équation 8), bornes multipliées par `n` : somme exacte en
/// 1/40 000 € (taux en dix-millièmes × base en quarts d'euro), puis arrondi légal à l'euro le plus proche.
#[mecanisme("FIS-001")]
pub fn impot_bareme(revenu: i128, parts_quarts: i128, bareme: &[Tranche]) -> i128 {
    let r4 = QUARTS * revenu;
    let mut somme: i128 = 0;
    for (k, t) in bareme.iter().enumerate() {
        let bas = parts_quarts * t.seuil;
        let haut = bareme
            .get(k + 1)
            .map_or(r4, |suivante| r4.min(parts_quarts * suivante.seuil));
        somme += t.taux * (haut - bas).max(0);
    }
    arr(somme, QUARTS * DIX_MILLE)
}

/// Tranche marginale : `max {k : k = 1 ou R > N σ_k}`.
fn tranche_marginale(revenu: i128, parts_quarts: i128, bareme: &[Tranche]) -> u32 {
    let r4 = QUARTS * revenu;
    let mut k = 1u32;
    for (i, t) in bareme.iter().enumerate().skip(1) {
        if r4 > parts_quarts * t.seuil {
            k = i as u32 + 1;
        }
    }
    k
}

/// Liquidation des droits simples d'un foyer (équations 1 à 14 de la fiche). Fonction pure, entière, exacte.
///
/// Le plafond `B` (équation 9) est calculé en demi-euros puis arrondi à l'euro le plus proche : avec des
/// majorations multiples d'une demi-part (législation en vigueur), `B` est entier et l'arrondi est sans effet ;
/// il ne joue que si une commande fixe une majoration ou une part de base à un quart de part.
#[mecanisme("FIS-001")]
pub fn liquider(f: &Foyer, l: &Legislation) -> Liquidation {
    let s = [i128::from(f.salaires[0]), i128::from(f.salaires[1])];
    let p = [i128::from(f.pensions[0]), i128::from(f.pensions[1])];
    let x = i128::from(f.autres_revenus_nets);
    let c = i128::from(f.charges_deductibles);
    let e = i128::from(f.nb_enfants_charge);
    let a = i128::from(f.nb_declarants_65_ans_ou_plus);
    let couple = f.situation == Situation::MariePacse;
    let veuf_avec_enfant = f.situation == Situation::Veuf && e >= 1;

    // 1. Déduction de 10 % sur les salaires, par déclarant.
    let sal = &l.abattement_salaires;
    let abattement_salaire = |si: i128| {
        if si == 0 {
            0
        } else {
            si.min(sal.plafond.min(sal.minimum.max(arr(sal.taux * si, DIX_MILLE))))
        }
    };
    let as_ = [abattement_salaire(s[0]), abattement_salaire(s[1])];
    // 2. Abattement de 10 % sur les pensions : minimum par pensionné, plafond par foyer.
    let pen = &l.abattement_pensions;
    let mut somme_ap: i128 = 0;
    for pi in p {
        if pi > 0 {
            somme_ap += pi.min(pen.minimum.max(arr(pen.taux * pi, DIX_MILLE)));
        }
    }
    let ap = pen.plafond.min(somme_ap);
    // 3 et 4. Revenu brut global, revenu net global.
    let rbg = (s[0] + s[1] - as_[0] - as_[1]) + (p[0] + p[1] - ap) + x;
    let rng = rbg - c;
    // 5. Abattement des personnes âgées.
    let age = &l.abattement_age;
    let palier = if rng <= age.seuil_1 {
        age.montant_1
    } else if rng <= age.seuil_2 {
        age.montant_2
    } else {
        0
    };
    let aa = a * palier;
    // 6. Revenu net imposable.
    let r = (rng - aa).max(0);
    // 7. Parts, en quarts de part.
    let qf = &l.qf;
    let n0 = if couple {
        qf.parts_base_couple
    } else {
        qf.parts_base_personne_seule
    };
    let base = if couple || veuf_avec_enfant {
        qf.parts_base_couple
    } else {
        qf.parts_base_personne_seule
    };
    let n = base
        + qf.majoration_enfant_rang_1_2 * e.min(2)
        + qf.majoration_enfant_rang_3_plus * (e - 2).max(0)
        + if f.parent_isole {
            qf.majoration_parent_isole
        } else {
            0
        }
        + if f.ancien_parent_isole {
            qf.majoration_ancien_parent_isole
        } else {
            0
        };
    // 8. Impôt du barème.
    let i = impot_bareme(r, n, &l.bareme);
    let aref = impot_bareme(r, n0, &l.bareme);
    // 9. Plafond de l'avantage : δ = 2 (N − N₀) demi-parts = (N − N₀) en quarts / 2 ; B calculé en demi-euros.
    let exces_quarts = n - n0;
    let b_demi = if f.parent_isole {
        2 * qf.plafond_parent_isole
            + qf.plafond_demi_part
                * (exces_quarts - qf.majoration_enfant_rang_1_2 - qf.majoration_parent_isole)
    } else if f.ancien_parent_isole {
        2 * qf.plafond_ancien_parent_isole
    } else {
        qf.plafond_demi_part * exces_quarts
    };
    let b = arr(b_demi, 2);
    // 10. Impôt plafonné.
    let i1 = i.max(aref - b);
    // 11. Réduction complémentaire des veufs avec enfant à charge.
    let h = if veuf_avec_enfant {
        qf.reduction_complementaire_veuf.min((aref - i - b).max(0))
    } else {
        0
    };
    let i2 = i1 - h;
    // 12. Réfaction outre-mer.
    let rd = match f.zone {
        Zone::Metropole => 0,
        Zone::GuadeloupeMartiniqueReunion => l
            .outre_mer_gmr
            .plafond
            .min(arr(l.outre_mer_gmr.taux * i2, DIX_MILLE)),
        Zone::GuyaneMayotte => l
            .outre_mer_guyane_mayotte
            .plafond
            .min(arr(l.outre_mer_guyane_mayotte.taux * i2, DIX_MILLE)),
    };
    let i3 = i2 - rd;
    // 13. Décote.
    let plafond_decote = if couple {
        l.decote.plafond_couple
    } else {
        l.decote.plafond_personne_seule
    };
    let dec = i3.min(arr(plafond_decote * DIX_MILLE - l.decote.taux * i3, DIX_MILLE).max(0));
    // 14. Droits simples et sorties.
    let ds = i3 - dec;
    let y = s[0] + s[1] + p[0] + p[1] + x;
    Liquidation {
        abattement_salaires: as_,
        abattement_pensions: ap,
        revenu_net_global: rng,
        abattement_age: aa,
        revenu_imposable: r,
        parts_quarts: n,
        parts_reference_quarts: n0,
        impot_bareme: i,
        impot_reference: aref,
        plafond_avantage: b,
        impot_plafonne: i1,
        reduction_veuf: h,
        impot_apres_reduction: i2,
        refaction: rd,
        ir_avant_decote: i3,
        decote: dec,
        ir_droits_simples: ds,
        revenu_declare: y,
        revenu_apres_ir: y - ds,
        revenu_fiscal_reference: r + i128::from(f.complement_rfr),
        tranche_marginale: tranche_marginale(r, n, &l.bareme),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Barème jouet à deux tranches (valeurs sans portée économique) pour les tests unitaires.
    fn jouet() -> Vec<Tranche> {
        vec![
            Tranche { seuil: 0, taux: 0 },
            Tranche {
                seuil: 100,
                taux: 1_000,
            },
            Tranche {
                seuil: 200,
                taux: 5_000,
            },
        ]
    }

    #[test]
    fn bareme_jouet() {
        let b = jouet();
        assert_eq!(impot_bareme(0, 4, &b), 0);
        assert_eq!(impot_bareme(100, 4, &b), 0);
        // 0,1 × 50 = 5
        assert_eq!(impot_bareme(150, 4, &b), 5);
        // 0,1 × 100 + 0,5 × 100 = 60
        assert_eq!(impot_bareme(300, 4, &b), 60);
        // 2 parts : bornes 200 et 400 ; 0,1 × 100 = 10
        assert_eq!(impot_bareme(300, 8, &b), 10);
        // 1,5 part : bornes 150 et 300 ; 0,1 × 5 = 0,5 → 1 (la fraction 0,50 compte pour 1)
        assert_eq!(impot_bareme(155, 6, &b), 1);
        // Zéro part : tout le revenu dans la dernière tranche.
        assert_eq!(impot_bareme(10, 0, &b), 5);
        assert_eq!(tranche_marginale(10, 0, &b), 3);
        assert_eq!(tranche_marginale(100, 4, &b), 1);
        assert_eq!(tranche_marginale(101, 4, &b), 2);
        assert_eq!(tranche_marginale(201, 4, &b), 3);
    }

    #[test]
    fn codes() {
        assert_eq!(Situation::depuis_code("veuf"), Some(Situation::Veuf));
        assert_eq!(Situation::depuis_code("divorce"), None);
        assert_eq!(Zone::depuis_code("guyane_mayotte"), Some(Zone::GuyaneMayotte));
        for (i, c) in Situation::CODES.iter().enumerate() {
            assert_eq!(Situation::depuis_code(c).map(|s| s as usize), Some(i));
        }
    }

    #[test]
    fn foyers_refuses() {
        let seul = Foyer::default;
        let couple = || Foyer {
            situation: Situation::MariePacse,
            ..Foyer::default()
        };
        // Un foyer invalide par règle, et la raison exacte attendue ; le drapeau est l'outre-mer du territoire.
        let cas: Vec<(Foyer, bool, &str)> = vec![
            (
                Foyer {
                    nb_enfants_charge: 13,
                    ..seul()
                },
                false,
                "nb_enfants_charge = 13 hors de 0 à 12",
            ),
            (
                Foyer {
                    nb_enfants_charge: -1,
                    ..seul()
                },
                false,
                "nb_enfants_charge = -1 hors de 0 à 12",
            ),
            (
                Foyer {
                    nb_declarants_65_ans_ou_plus: 2,
                    ..seul()
                },
                false,
                "nb_declarants_65_ans_ou_plus = 2 hors de 0 à 1",
            ),
            (
                Foyer {
                    nb_declarants_65_ans_ou_plus: 3,
                    ..couple()
                },
                false,
                "nb_declarants_65_ans_ou_plus = 3 hors de 0 à 2",
            ),
            (
                Foyer {
                    nb_enfants_charge: 1,
                    parent_isole: true,
                    ancien_parent_isole: true,
                    ..seul()
                },
                false,
                "parent_isole et ancien_parent_isole vrais ensemble",
            ),
            (
                Foyer {
                    parent_isole: true,
                    ..seul()
                },
                false,
                "parent_isole vrai exige celibataire ou divorce_separe et au moins un enfant à charge",
            ),
            (
                Foyer {
                    nb_enfants_charge: 1,
                    parent_isole: true,
                    ..couple()
                },
                false,
                "parent_isole vrai exige celibataire ou divorce_separe et au moins un enfant à charge",
            ),
            (
                Foyer {
                    situation: Situation::Veuf,
                    nb_enfants_charge: 1,
                    parent_isole: true,
                    ..seul()
                },
                false,
                "parent_isole vrai exige celibataire ou divorce_separe et au moins un enfant à charge",
            ),
            (
                Foyer {
                    nb_enfants_charge: 1,
                    ancien_parent_isole: true,
                    ..seul()
                },
                false,
                "ancien_parent_isole vrai exige une personne seule sans enfant à charge",
            ),
            (
                Foyer {
                    ancien_parent_isole: true,
                    ..couple()
                },
                false,
                "ancien_parent_isole vrai exige une personne seule sans enfant à charge",
            ),
            (
                Foyer {
                    salaires: [0, 1],
                    ..seul()
                },
                false,
                "revenus du déclarant 2 non nuls hors marie_pacse",
            ),
            (
                Foyer {
                    pensions: [0, 1],
                    ..seul()
                },
                false,
                "revenus du déclarant 2 non nuls hors marie_pacse",
            ),
            (
                Foyer {
                    salaires: [-1, 0],
                    ..seul()
                },
                false,
                "salaires_declarant1_euros = -1 négatif",
            ),
            (
                Foyer {
                    salaires: [0, -2],
                    ..couple()
                },
                false,
                "salaires_declarant2_euros = -2 négatif",
            ),
            (
                Foyer {
                    pensions: [-3, 0],
                    ..seul()
                },
                false,
                "pensions_declarant1_euros = -3 négatif",
            ),
            (
                Foyer {
                    pensions: [0, -4],
                    ..couple()
                },
                false,
                "pensions_declarant2_euros = -4 négatif",
            ),
            (
                Foyer {
                    charges_deductibles: -5,
                    ..seul()
                },
                false,
                "charges_deductibles_euros = -5 négatif",
            ),
            (
                Foyer {
                    complement_rfr: -6,
                    ..seul()
                },
                false,
                "complement_rfr_euros = -6 négatif",
            ),
            (
                Foyer {
                    autres_revenus_nets: MONTANT_ENTREE_MAX + 1,
                    ..seul()
                },
                false,
                "autres_revenus_nets_euros = 562949953421313 au-delà de 2^49 € en valeur absolue",
            ),
            (
                Foyer {
                    autres_revenus_nets: -MONTANT_ENTREE_MAX - 1,
                    ..seul()
                },
                false,
                "autres_revenus_nets_euros = -562949953421313 au-delà de 2^49 € en valeur absolue",
            ),
            (
                Foyer {
                    salaires: [MONTANT_ENTREE_MAX + 1, 0],
                    ..seul()
                },
                false,
                "salaires_declarant1_euros = 562949953421313 au-delà de 2^49 € en valeur absolue",
            ),
            (
                Foyer {
                    zone: Zone::GuyaneMayotte,
                    ..seul()
                },
                false,
                "zone_outre_mer guyane_mayotte incohérente avec un territoire métropolitain",
            ),
            (
                seul(),
                true,
                "zone_outre_mer metropole incohérente avec un territoire d'outre-mer",
            ),
        ];
        for (f, outre_mer, raison) in cas {
            assert_eq!(f.verifier(outre_mer), Err(raison.to_owned()), "{f:?}");
        }
        // Acceptés : bornes atteintes, autres revenus négatifs, déclarant 2 d'un couple, zone cohérente.
        let acceptes = [
            (
                Foyer {
                    nb_enfants_charge: 12,
                    parent_isole: true,
                    situation: Situation::DivorceSepare,
                    ..seul()
                },
                false,
            ),
            (
                Foyer {
                    autres_revenus_nets: -MONTANT_ENTREE_MAX,
                    nb_declarants_65_ans_ou_plus: 2,
                    salaires: [0, 3],
                    pensions: [0, 4],
                    ..couple()
                },
                false,
            ),
            (
                Foyer {
                    ancien_parent_isole: true,
                    situation: Situation::Veuf,
                    ..seul()
                },
                false,
            ),
            (
                Foyer {
                    zone: Zone::GuadeloupeMartiniqueReunion,
                    ..seul()
                },
                true,
            ),
        ];
        for (f, outre_mer) in acceptes {
            assert_eq!(f.verifier(outre_mer), Ok(()), "{f:?}");
        }
    }
}
