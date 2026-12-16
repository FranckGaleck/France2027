//! Contexte de prévision (ADR 0003-A4a, point 9) : seule entrée des conseillers. Il est construit par
//! `f27_api::vue::contexte_prevision`, qui ne lit jamais le monde caché ni l'économie réelle (point 4), et
//! transporté en postcard vers les Workers de prévision.

use f27_core::calendrier::{Calendrier, TrimestreCivil};
use f27_core::empreinte::{CONTEXTE_PREVISION, depuis_octets_canoniques, empreinte_de, octets_canoniques};
use f27_core::unites::Mois;
use f27_core::{CleConseillers, Empreinte, ErreurMoteur};
use f27_econ::parametres::{TableParametres, Valeur};
use f27_econ::population::Population;
use f27_econ::territoire::Territoire;
use serde::{Deserialize, Serialize};

use crate::ensemble::LoiMarginale;
use crate::sections::{Conseillers, EtudeRendue, Publications};

/// Horizon d'une prévision.
#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
pub enum Horizon {
    /// 12 trimestres.
    Ans3,
    /// 40 trimestres.
    Ans10,
    /// Rejeu des trimestres de la partie (bilan, A4a point 13).
    BilanAnnee,
}

impl Horizon {
    /// Lecture du nom d'hôte (`"Ans3"`, `"Ans10"`, `"BilanAnnee"`).
    pub fn depuis_nom(nom: &str) -> Result<Horizon, ErreurMoteur> {
        match nom {
            "Ans3" => Ok(Horizon::Ans3),
            "Ans10" => Ok(Horizon::Ans10),
            "BilanAnnee" => Ok(Horizon::BilanAnnee),
            autre => Err(ErreurMoteur::CommandeInvalide {
                detail: format!("horizon « {autre} » inconnu (Ans3, Ans10, BilanAnnee)"),
            }),
        }
    }

    /// Nom d'hôte.
    pub fn nom(self) -> &'static str {
        match self {
            Horizon::Ans3 => "Ans3",
            Horizon::Ans10 => "Ans10",
            Horizon::BilanAnnee => "BilanAnnee",
        }
    }
}

/// Valeur d'un paramètre légal à une date.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct ValeurLegale {
    pub id: String,
    pub valeur: f64,
}

/// Historique législatif public (copie de la section 16) : législation initiale et changements en vigueur,
/// par mois (indice du pas qui les a appliqués).
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct HistoriqueLegislation {
    pub changements: Vec<(Mois, Vec<ValeurLegale>)>,
    pub initiale: Vec<ValeurLegale>,
}

/// Loi adoptée connue, avec sa date d'application (partie publique de la section 15).
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct ApplicationConnue {
    pub mois_effet: Mois,
    pub changements: Vec<ValeurLegale>,
}

/// Données du contexte, hachées et transportées.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct DonneesContexte {
    pub mois: Mois,
    /// Clé dérivée des conseillers (A4b, point 8), à la place de la graine : seule source de leurs tirages.
    pub cle_conseillers: CleConseillers,
    pub calendrier: Calendrier,
    pub legislation: TableParametres,
    pub historique: HistoriqueLegislation,
    pub base_connue: Vec<ApplicationConnue>,
    pub reglages: TableParametres,
    pub territoires: Vec<Territoire>,
    pub population: Population,
    pub publications: Publications,
    pub conseillers: Conseillers,
    /// Lois marginales des paramètres incertains, dans l'ordre de `conseillers.ids`.
    pub lois: Vec<LoiMarginale>,
    /// `θ_m` de chaque membre, dans l'ordre de `conseillers.ids`.
    pub theta_membres: Vec<Vec<Valeur>>,
    pub etudes_rendues: Vec<EtudeRendue>,
    // Ajouts de C1-4, en fin.
    /// Contraintes de tirage du paquet (A6, point 1) : données publiques, comme les lois marginales.
    pub contraintes: Vec<f27_econ::contraintes::Contrainte>,
    /// Données publiques du cœur macro (`macro.json` résolu, A4b, point 14) ; `None` sans cœur.
    pub coeur: Option<f27_econ::coeur::DonneesMacro>,
}

impl DonneesContexte {
    /// Loi a priori jointe de `P` (lois marginales et contraintes), pour retirer les membres.
    pub fn loi_jointe(&self) -> crate::ensemble::LoiJointe {
        crate::ensemble::LoiJointe {
            lois: self.lois.clone(),
            contraintes: self.contraintes.clone(),
        }
    }
}

/// Contexte de prévision et son empreinte (calculée une fois, à la construction ou au décodage).
#[derive(Clone, Debug, PartialEq)]
pub struct ContextePrevision {
    donnees: DonneesContexte,
    empreinte: Empreinte,
}

impl ContextePrevision {
    /// Contexte depuis ses données ; calcule l'empreinte (BLAKE3, contexte
    /// « france2027 2026-12 contexte prevision », du postcard).
    pub fn nouveau(donnees: DonneesContexte) -> Result<ContextePrevision, ErreurMoteur> {
        let empreinte = empreinte_de(CONTEXTE_PREVISION, &donnees)?;
        Ok(ContextePrevision { donnees, empreinte })
    }

    /// Octets postcard, transportés vers les Workers.
    pub fn octets(&self) -> Result<Vec<u8>, ErreurMoteur> {
        octets_canoniques(&self.donnees)
    }

    /// Décodage strict des octets d'un hôte.
    pub fn depuis_octets(octets: &[u8]) -> Result<ContextePrevision, ErreurMoteur> {
        let donnees: DonneesContexte =
            depuis_octets_canoniques(octets).map_err(|e| ErreurMoteur::PrevisionIncoherente {
                detail: format!("contexte de prévision illisible : {e}"),
            })?;
        ContextePrevision::nouveau(donnees)
    }

    /// Empreinte du contexte.
    pub fn empreinte(&self) -> Empreinte {
        self.empreinte
    }

    /// Données du contexte.
    pub fn donnees(&self) -> &DonneesContexte {
        &self.donnees
    }

    /// Nombre de membres `M`.
    pub fn nb_membres(&self) -> usize {
        self.donnees.conseillers.nb_membres()
    }

    /// Trimestres couverts par un horizon. `Ans3` et `Ans10` partent du trimestre du mois de jeu `mois + 1`
    /// (celui que le joueur joue) ; `BilanAnnee` couvre les trimestres déjà simulés, du trimestre de départ
    /// à celui du dernier mois simulé (vide à l'indice 0).
    pub fn trimestres(&self, horizon: Horizon) -> Vec<TrimestreCivil> {
        let cal = &self.donnees.calendrier;
        let k = self.donnees.mois.valeur();
        let (debut, nombre) = match horizon {
            Horizon::Ans3 => (cal.trimestre_de_l_indice(k), 12),
            Horizon::Ans10 => (cal.trimestre_de_l_indice(k), 40),
            Horizon::BilanAnnee => {
                if k == 0 {
                    return Vec::new();
                }
                let fin = cal.trimestre_de_l_indice(k - 1);
                let mut t = cal.trimestre_de_depart();
                let mut v = vec![t];
                while t != fin {
                    t = t.suivant();
                    v.push(t);
                }
                return v;
            }
        };
        let mut v = Vec::with_capacity(nombre);
        let mut t = debut;
        for _ in 0..nombre {
            v.push(t);
            t = t.suivant();
        }
        v
    }
}
