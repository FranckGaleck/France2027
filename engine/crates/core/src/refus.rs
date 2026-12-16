//! Refus structurés (ADR 0003-A4a, point 10) : une commande refusée dit pourquoi, dans une forme que
//! l'interface lit sans analyser de texte. Mêmes règles à la hausse et à la baisse.

use serde::{Deserialize, Serialize};

/// Motif d'un refus : liste fermée, ajouts en fin seulement.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum MotifRefus {
    HorsBorne,
    Incoherence,
    ParametreInconnu,
    ParametreNonModifiable,
    RessourceInsuffisante,
    CapaciteEtudesPleine,
    QuestionInconnue,
    HorsCalendrier,
    LotVide,
    PartieTerminee,
    /// `Terminer` demandé alors qu'une commande attend dans la file (A4b, point 9).
    CommandesEnAttente,
}

/// Intervalle admissible d'un paramètre, dans l'unité du registre.
#[derive(Clone, Copy, Debug, PartialEq, Serialize, Deserialize)]
pub struct Admissible {
    pub min: f64,
    pub max: f64,
    /// Pas de la loi (`null` pour une unité sans pas).
    pub quantum: Option<f64>,
}

/// Refus structuré. Toutes les clés sont présentes dans le JSON (`null` si sans objet).
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Refus {
    pub motif: MotifRefus,
    pub parametre: Option<String>,
    /// Identifiant stable de la règle (`unite.part`, `coherence.FIS-001`…).
    pub contrainte: Option<String>,
    /// Phrase en français, pour le débogage.
    pub detail: String,
    pub valeur_demandee: Option<f64>,
    pub admissible: Option<Admissible>,
    pub unite: Option<String>,
    /// Identifiants en cause.
    pub parametres: Vec<String>,
    pub ressource: Option<String>,
    pub requis: Option<i64>,
    pub disponible: Option<i64>,
    pub date_possible: Option<u32>,
    pub question: Option<String>,
}

impl Refus {
    /// Refus minimal : motif et détail, tout le reste vide.
    pub fn nouveau(motif: MotifRefus, detail: impl Into<String>) -> Refus {
        Refus {
            motif,
            parametre: None,
            contrainte: None,
            detail: detail.into(),
            valeur_demandee: None,
            admissible: None,
            unite: None,
            parametres: Vec::new(),
            ressource: None,
            requis: None,
            disponible: None,
            date_possible: None,
            question: None,
        }
    }

    /// Code JSON du motif (`"HORS_BORNE"`…).
    pub fn code_motif(&self) -> String {
        serde_json_motif(self.motif)
    }
}

fn serde_json_motif(m: MotifRefus) -> String {
    match m {
        MotifRefus::HorsBorne => "HORS_BORNE",
        MotifRefus::Incoherence => "INCOHERENCE",
        MotifRefus::ParametreInconnu => "PARAMETRE_INCONNU",
        MotifRefus::ParametreNonModifiable => "PARAMETRE_NON_MODIFIABLE",
        MotifRefus::RessourceInsuffisante => "RESSOURCE_INSUFFISANTE",
        MotifRefus::CapaciteEtudesPleine => "CAPACITE_ETUDES_PLEINE",
        MotifRefus::QuestionInconnue => "QUESTION_INCONNUE",
        MotifRefus::HorsCalendrier => "HORS_CALENDRIER",
        MotifRefus::LotVide => "LOT_VIDE",
        MotifRefus::PartieTerminee => "PARTIE_TERMINEE",
        MotifRefus::CommandesEnAttente => "COMMANDES_EN_ATTENTE",
    }
    .to_owned()
}
