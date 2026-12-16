//! État du moteur, version de format 2 (ADR 0003, D3 ; amendement A4a, point 3) : sérialisable, canonique,
//! sans `HashMap` ni `f64` nu. L'ordre des 21 sections est **gelé** ; une section nouvelle ou déplacée exige
//! un amendement. Dans une section, son propriétaire ajoute des champs à la fin (nouvelle version de format).

use f27_conseil::Lot;
use f27_conseil::contexte::{HistoriqueLegislation, ValeurLegale};
use f27_core::calendrier::Calendrier;
use f27_core::empreinte::{CONTEXTE_ETAT, empreinte_de};
use f27_core::unites::{CapitalPolitique, Mois};
use f27_core::{Empreinte, ErreurMoteur, FluxAleatoires, Graine};
use serde::{Deserialize, Serialize};

pub use f27_conseil::sections::{Conseillers, Etudes, Publications};
pub(crate) use f27_econ::sorties::ColonneSortieJson;
pub use f27_econ::sorties::{ColonneSortie, Sorties, ValeursSortie};

use crate::parametres::TableParametres;
use crate::population::Population;
use crate::reel::{EconomieReelle, MondeCache};

/// Occupation d'une ressource jusqu'à un mois (capacité administrative, places à l'ordre du jour).
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct Occupation {
    pub points: i64,
    pub jusqu_a: Mois,
}

/// Section 14 : ressources du joueur (A4a, point 14), entières. Valeurs de départ et règles par B2 et les
/// fiches `POL-` ; en B3a, seule la structure existe (toutes à zéro).
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct Ressources {
    pub capital_politique: CapitalPolitique,
    pub capacite: Vec<Occupation>,
    pub places: Vec<Occupation>,
}

impl Default for Ressources {
    fn default() -> Ressources {
        Ressources {
            capital_politique: CapitalPolitique::ZERO,
            capacite: Vec::new(),
            places: Vec::new(),
        }
    }
}

/// Étape d'un texte dans la file parlementaire. Ajouts en fin (procédure : `institutions-fr`, B3b).
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub enum EtapeTexte {
    Depose,
}

/// Texte de la file parlementaire.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Texte {
    pub numero: u32,
    pub lot: Lot,
    pub etape: EtapeTexte,
    pub depose_a: Mois,
}

/// Section 15 : file parlementaire minimale (textes déposés, étape, dates).
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Parlement {
    pub textes: Vec<Texte>,
}

/// Section 16 : législation initiale et changements de la législation en vigueur, par mois (indice du
/// premier état qui les porte). Sert au bilan (A4a, point 13).
pub type Historique = HistoriqueLegislation;

/// Section 17, réservée (`POL-`, B1 et C).
#[derive(Clone, Debug, Default, PartialEq, Eq, Serialize, Deserialize)]
pub struct Opinion {}
/// Section 18, réservée (phase D).
#[derive(Clone, Debug, Default, PartialEq, Eq, Serialize, Deserialize)]
pub struct Arbres {}
/// Section 19, réservée (phase D).
#[derive(Clone, Debug, Default, PartialEq, Eq, Serialize, Deserialize)]
pub struct Decrets {}
/// Section 20, réservée (phase D).
#[derive(Clone, Debug, Default, PartialEq, Eq, Serialize, Deserialize)]
pub struct Crises {}
/// Section 21, réservée (phase D).
#[derive(Clone, Debug, Default, PartialEq, Eq, Serialize, Deserialize)]
pub struct Lancement {}

/// État complet d'une partie, version de format 2. L'ordre des champs est gelé (A4a, point 3).
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Etat {
    /// 1. Mois simulés.
    pub mois: Mois,
    /// 2. Graine de 40 bits.
    pub graine: Graine,
    /// 3. États séquentiels des flux de `flux::NOMS`.
    pub flux: FluxAleatoires,
    /// 4. Paramètres de nature `legal` en vigueur ce mois.
    pub legislation: TableParametres,
    /// 5. Paramètres de nature `jeu`, et de nature `monde` à distribution `fixe` (connus de tous).
    pub reglages: TableParametres,
    /// 6. Calendrier (date de départ).
    pub calendrier: Calendrier,
    /// 7. Monde caché : lecture réservée au module [`crate::reel`].
    pub(crate) monde_cache: MondeCache,
    /// 8. Population synthétique.
    pub population: Population,
    /// 9. Sorties de FIS-001 du mois.
    pub sorties: Sorties,
    /// 10. Économie réelle non publiée : lecture réservée au module [`crate::reel`].
    pub(crate) economie: EconomieReelle,
    /// 11. Publications (JEU-001).
    pub publications: Publications,
    /// 12. Conseillers (JEU-001).
    pub conseillers: Conseillers,
    /// 13. Études (JEU-001).
    pub etudes: Etudes,
    /// 14. Ressources.
    pub ressources: Ressources,
    /// 15. File parlementaire.
    pub parlement: Parlement,
    /// 16. Historique législatif.
    pub historique: Historique,
    /// 17 à 21. Sections réservées, vides en v2.
    pub opinion: Opinion,
    pub arbres: Arbres,
    pub decrets: Decrets,
    pub crises: Crises,
    pub lancement: Lancement,
}

impl Etat {
    /// Valeurs d'une table de paramètres, dans l'ordre des identifiants.
    pub(crate) fn valeurs_legales(table: &TableParametres) -> Vec<ValeurLegale> {
        table
            .entrees()
            .iter()
            .map(|e| ValeurLegale {
                id: e.id.clone(),
                valeur: e.valeur.brute(),
            })
            .collect()
    }
}

/// Empreinte de l'état : BLAKE3 (contexte « france2027 2026-12 empreinte etat ») de ses octets postcard.
pub fn empreinte_etat(etat: &Etat) -> Result<Empreinte, ErreurMoteur> {
    empreinte_de(CONTEXTE_ETAT, etat)
}
