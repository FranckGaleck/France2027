//! Sections 11 à 13 de `Etat` (ADR 0003-A4a, point 3), propriété de JEU-001 : publications, conseillers,
//! études. Structures seulement en B3a (fiche au statut brouillon) : les champs que la fiche validée
//! ajoutera se placent à la fin de chaque section.

use f27_core::calendrier::TrimestreCivil;
use f27_core::unites::{Mois, Ratio};
use f27_econ::coeur::EtatMacro;
use serde::{Deserialize, Serialize};

/// Valeur publiée d'une variable pour un trimestre, avec son mois de publication.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Millesime {
    pub valeur: Ratio,
    pub publie_a: Mois,
}

/// Publication d'une variable pour un trimestre : première publication `y⁽¹⁾` et publication révisée `y⁽²⁾`.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Publication {
    pub variable: String,
    pub trimestre: TrimestreCivil,
    pub y1: Option<Millesime>,
    pub y2: Option<Millesime>,
}

/// Estimation provisoire `ê_{v,t,n}` affichée au `n`-ième mois du trimestre.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct EstimationProvisoire {
    pub variable: String,
    pub trimestre: TrimestreCivil,
    pub n: u8,
    pub valeur: Ratio,
}

/// Section 11 : publications (historique initial, millésimes publiés, estimations provisoires).
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Publications {
    pub historique_initial: Vec<Publication>,
    pub publiees: Vec<Publication>,
    pub provisoires: Vec<EstimationProvisoire>,
    /// Ajout de C1-4 (A4b, points 12 et 14), en fin : état publié de départ des conseillers, celui du dernier
    /// trimestre publié (à l'indice 0 : `macro.json`). `None` sans cœur macro. Jamais montré au joueur.
    pub etat_publie_depart: Option<(TrimestreCivil, EtatMacro)>,
    /// Ajout de C1-4 (A7, point 2), en fin : bande que les conseillers prévoyaient pour chaque variable publiée,
    /// rangée à sa première publication (un trimestre révisé garde cette bande).
    pub ecarts: Vec<(String, TrimestreCivil, BandePrevue)>,
}

/// Bande prévue par les conseillers pour une variable et un trimestre : médiane et quantiles `q_b`, `q_h` sur
/// les projections des membres (A7, point 2).
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct BandePrevue {
    pub mediane: Ratio,
    pub bas: Ratio,
    pub haut: Ratio,
}

/// Section 12 : loi latente des conseillers et membres de l'ensemble (A4a, point 6). Réels latents en
/// `Ratio` ; `sigma` dense, rangée en triangle inférieur par lignes (`P(P+1)/2` réels).
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Conseillers {
    /// Identifiants des `P` paramètres incertains, triés (publics : ce sont les questions possibles).
    pub ids: Vec<String>,
    pub mu: Vec<Ratio>,
    pub sigma: Vec<Ratio>,
    /// `z_m` pour `m = 1..M`, chacun de longueur `P`.
    pub membres: Vec<Vec<Ratio>>,
    /// Compteur des retirages (clé `Membres{revision, …}`).
    pub revision: u32,
}

impl Conseillers {
    /// Nombre de membres `M`.
    pub fn nb_membres(&self) -> usize {
        self.membres.len()
    }
}

/// Étude en cours : rang et mois de rendu fixés au lancement (A4a, point 11).
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct EtudeEnCours {
    pub question: String,
    pub rang: u32,
    pub mois_lancement: Mois,
    pub mois_rendu: Mois,
}

/// Étude rendue : signal par paramètre de la question.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct EtudeRendue {
    pub question: String,
    pub rang: u32,
    pub mois_rendu: Mois,
    pub signal: Vec<(String, Ratio)>,
    pub precision: Ratio,
}

/// Section 13 : études (en cours, rendues, rangs par question triés par question).
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Etudes {
    pub en_cours: Vec<EtudeEnCours>,
    pub rendues: Vec<EtudeRendue>,
    pub rangs: Vec<(String, u32)>,
}
