//! Erreurs du moteur (ADR 0003, D12) : chaque variante a un code stable et un message en français.

use core::fmt;

use crate::empreinte::Empreinte;
use crate::refus::Refus;

/// Erreur renvoyée par toute fonction publique du moteur.
#[derive(Clone, Debug, PartialEq)]
pub enum ErreurMoteur {
    /// Un fichier du paquet de données est mal formé ou incohérent.
    DonneesInvalides { fichier: String, detail: String },
    /// Graine illisible ou hors de l'intervalle de 40 bits.
    GraineInvalide { detail: String },
    /// Identifiant de paramètre absent du paquet.
    ParametreInconnu { id: String },
    /// Le paramètre existe mais n'est pas de nature `legal` : il ne se modifie pas par commande.
    ParametreNonLegal { id: String },
    /// Valeur finie mais hors du domaine admis pour l'unité du paramètre.
    ValeurHorsDomaine { id: String, valeur: f64, detail: String },
    /// NaN ou infini rencontré (bogue de modèle ou entrée refusée).
    ValeurNonFinie { contexte: String },
    /// Sauvegarde illisible : magique, décompression, décodage ou cohérence interne.
    SauvegardeInvalide { detail: String },
    /// Version de format de sauvegarde inconnue de ce moteur.
    VersionIncompatible { trouvee: u16, attendue: u16 },
    /// La sauvegarde a été faite avec un autre paquet de données.
    PaquetDifferent { attendue: Empreinte, obtenue: Empreinte },
    /// Le rejeu ne retrouve pas l'empreinte enregistrée au mois indiqué.
    RejeuDivergent {
        mois: u32,
        attendue: Empreinte,
        obtenue: Empreinte,
    },
    /// Commande illisible à la frontière d'un hôte (JSON mal formé ou type inconnu).
    CommandeInvalide { detail: String },
    /// Commande refusée, avec un refus structuré (ADR 0003-A4a, point 10).
    Refus { refus: Box<Refus> },
    /// La partie est close par `Terminer` : plus aucun pas ni commande (A4a, point 13).
    PartieTerminee,
    /// Lecture réservée à la fin de partie, demandée avant `Terminer` (A4a, point 13).
    PartieEnCours,
    /// Ensemble de résultats de prévision incomplet, désordonné ou mélangé (A4a, point 9).
    PrevisionIncoherente { detail: String },
    /// Échec d'un calcul numérique (pivot de Cholesky non positif, probabilité hors de ]0, 1[) : bogue de
    /// modèle, sans repli silencieux (A4a, points 6 et 7).
    CalculNumerique { detail: String },
    /// Invariant comptable violé dans `trimestre` (`I1` à `I7`, ADR 0003-A4b, point 17) : bogue de modèle,
    /// sans repli. `trimestre` est au format `AAAA-Tn`.
    InvariantComptable {
        invariant: String,
        trimestre: String,
        ecart: f64,
    },
}

impl ErreurMoteur {
    /// Code stable, en majuscules, repris par les liaisons WASM et Python.
    pub fn code(&self) -> &'static str {
        match self {
            ErreurMoteur::DonneesInvalides { .. } => "DONNEES_INVALIDES",
            ErreurMoteur::GraineInvalide { .. } => "GRAINE_INVALIDE",
            ErreurMoteur::ParametreInconnu { .. } => "PARAMETRE_INCONNU",
            ErreurMoteur::ParametreNonLegal { .. } => "PARAMETRE_NON_LEGAL",
            ErreurMoteur::ValeurHorsDomaine { .. } => "VALEUR_HORS_DOMAINE",
            ErreurMoteur::ValeurNonFinie { .. } => "VALEUR_NON_FINIE",
            ErreurMoteur::SauvegardeInvalide { .. } => "SAUVEGARDE_INVALIDE",
            ErreurMoteur::VersionIncompatible { .. } => "VERSION_INCOMPATIBLE",
            ErreurMoteur::PaquetDifferent { .. } => "PAQUET_DIFFERENT",
            ErreurMoteur::RejeuDivergent { .. } => "REJEU_DIVERGENT",
            ErreurMoteur::CommandeInvalide { .. } => "COMMANDE_INVALIDE",
            ErreurMoteur::Refus { .. } => "REFUS",
            ErreurMoteur::PartieTerminee => "PARTIE_TERMINEE",
            ErreurMoteur::PartieEnCours => "PARTIE_EN_COURS",
            ErreurMoteur::PrevisionIncoherente { .. } => "PREVISION_INCOHERENTE",
            ErreurMoteur::CalculNumerique { .. } => "CALCUL_NUMERIQUE",
            ErreurMoteur::InvariantComptable { .. } => "INVARIANT_COMPTABLE",
        }
    }

    /// Raccourci pour une erreur de données.
    pub fn donnees(fichier: &str, detail: impl Into<String>) -> Self {
        ErreurMoteur::DonneesInvalides {
            fichier: fichier.to_owned(),
            detail: detail.into(),
        }
    }

    /// Raccourci pour un refus structuré.
    pub fn refus(refus: Refus) -> Self {
        ErreurMoteur::Refus {
            refus: Box::new(refus),
        }
    }

    /// Raccourci pour un échec de calcul numérique.
    pub fn calcul(detail: impl Into<String>) -> Self {
        ErreurMoteur::CalculNumerique {
            detail: detail.into(),
        }
    }

    /// Raccourci pour une sauvegarde invalide.
    pub fn sauvegarde(detail: impl Into<String>) -> Self {
        ErreurMoteur::SauvegardeInvalide {
            detail: detail.into(),
        }
    }
}

impl fmt::Display for ErreurMoteur {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            ErreurMoteur::DonneesInvalides { fichier, detail } => {
                write!(f, "données invalides dans {fichier} : {detail}")
            }
            ErreurMoteur::GraineInvalide { detail } => write!(f, "graine invalide : {detail}"),
            ErreurMoteur::ParametreInconnu { id } => write!(f, "paramètre inconnu : {id}"),
            ErreurMoteur::ParametreNonLegal { id } => {
                write!(
                    f,
                    "le paramètre {id} n'est pas de nature légale et ne se modifie pas par commande"
                )
            }
            ErreurMoteur::ValeurHorsDomaine { id, valeur, detail } => {
                write!(f, "valeur {valeur} hors du domaine du paramètre {id} : {detail}")
            }
            ErreurMoteur::ValeurNonFinie { contexte } => {
                write!(f, "valeur non finie (NaN ou infini) : {contexte}")
            }
            ErreurMoteur::SauvegardeInvalide { detail } => write!(f, "sauvegarde invalide : {detail}"),
            ErreurMoteur::VersionIncompatible { trouvee, attendue } => write!(
                f,
                "version de format de sauvegarde {trouvee} inconnue de ce moteur (version attendue : {attendue})"
            ),
            ErreurMoteur::PaquetDifferent { attendue, obtenue } => write!(
                f,
                "la sauvegarde attend le paquet de données {} et a reçu {}",
                attendue.hex(),
                obtenue.hex()
            ),
            ErreurMoteur::RejeuDivergent {
                mois,
                attendue,
                obtenue,
            } => write!(
                f,
                "le rejeu diverge au mois {mois} : empreinte attendue {}, obtenue {}",
                attendue.hex(),
                obtenue.hex()
            ),
            ErreurMoteur::CommandeInvalide { detail } => write!(f, "commande invalide : {detail}"),
            ErreurMoteur::Refus { refus } => {
                write!(f, "commande refusée ({}) : {}", refus.code_motif(), refus.detail)
            }
            ErreurMoteur::PartieTerminee => write!(f, "la partie est terminée"),
            ErreurMoteur::PartieEnCours => {
                write!(f, "lecture réservée à la fin de partie (après Terminer)")
            }
            ErreurMoteur::PrevisionIncoherente { detail } => {
                write!(f, "prévision incohérente : {detail}")
            }
            ErreurMoteur::CalculNumerique { detail } => write!(f, "échec de calcul numérique : {detail}"),
            ErreurMoteur::InvariantComptable {
                invariant,
                trimestre,
                ecart,
            } => write!(
                f,
                "invariant comptable {invariant} violé au trimestre {trimestre} (écart {ecart})"
            ),
        }
    }
}

impl std::error::Error for ErreurMoteur {}
