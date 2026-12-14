//! Commandes du joueur et des bancs (ADR 0003, D10 ; amendement A4a, point 10).

use f27_conseil::Lot;
use f27_core::ErreurMoteur;
use serde::{Deserialize, Serialize};

use crate::parametres::{TableParametres, verifier_domaine};
use crate::prix::Prix;

/// Commande appliquée au pas suivant. Sérialisée en postcard dans la sauvegarde (étiquette externe) et en
/// JSON à la frontière des hôtes (`{"type": …}`). On n'ajoute une variante qu'à la fin.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub enum Commande {
    /// Commande de banc : fixe un paramètre légal, dans l'unité du registre (erreurs du J0 conservées).
    FixerParametreLegal { id: String, valeur: f64 },
    /// Dépose un texte dans la file parlementaire (A4a, point 10).
    Deposer { lot: Lot },
    /// Lance une étude d'évaluation (A4a, point 11).
    LancerEtude { question: String },
    /// Clôt la partie (A4a, point 13).
    Terminer,
}

/// Commande acceptée et son prix, rangés ensemble dans la file et le journal (A4a, point 10).
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct CommandeValidee {
    pub commande: Commande,
    pub prix: Prix,
}

/// Forme JSON des hôtes, étiquetée par `type`. Un champ inconnu (par exemple `prix`) est refusé.
#[derive(Serialize, Deserialize)]
#[serde(tag = "type", deny_unknown_fields)]
enum CommandeJson {
    FixerParametreLegal { id: String, valeur: f64 },
    Deposer { lot: Lot },
    LancerEtude { question: String },
    // Variante à champs vide : avec une variante unité, serde ne refuse pas les champs inconnus.
    Terminer {},
}

impl Commande {
    /// Lecture depuis le JSON d'un hôte.
    pub fn depuis_json(texte: &str) -> Result<Commande, ErreurMoteur> {
        let c: CommandeJson = serde_json::from_str(texte).map_err(|e| ErreurMoteur::CommandeInvalide {
            detail: e.to_string(),
        })?;
        Ok(match c {
            CommandeJson::FixerParametreLegal { id, valeur } => Commande::FixerParametreLegal { id, valeur },
            CommandeJson::Deposer { lot } => Commande::Deposer { lot },
            CommandeJson::LancerEtude { question } => Commande::LancerEtude { question },
            CommandeJson::Terminer {} => Commande::Terminer,
        })
    }

    /// JSON d'hôte.
    pub fn vers_json(&self) -> String {
        let c = match self.clone() {
            Commande::FixerParametreLegal { id, valeur } => CommandeJson::FixerParametreLegal { id, valeur },
            Commande::Deposer { lot } => CommandeJson::Deposer { lot },
            Commande::LancerEtude { question } => CommandeJson::LancerEtude { question },
            Commande::Terminer => CommandeJson::Terminer {},
        };
        serde_json::to_string(&c).unwrap_or_default()
    }

    /// Contrôles du J0 de la commande de banc (D10), identiques à la hausse et à la baisse : identifiant connu
    /// et de nature légale, valeur finie, `part` dans [0, 1], pas de la loi. `connu` dit si un identifiant
    /// absent de la législation est un autre paramètre du paquet (`PARAMETRE_NON_LEGAL`).
    pub fn valider_banc(
        id: &str,
        valeur: f64,
        legislation: &TableParametres,
        connu: impl Fn(&str) -> bool,
    ) -> Result<(), ErreurMoteur> {
        let Some(v) = legislation.valeur(id) else {
            return Err(if connu(id) {
                ErreurMoteur::ParametreNonLegal { id: id.to_owned() }
            } else {
                ErreurMoteur::ParametreInconnu { id: id.to_owned() }
            });
        };
        verifier_domaine(id, v.unite(), valeur).map(|_| ())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn json_aller_retour() {
        let texte =
            r#"{"type": "FixerParametreLegal", "id": "fiscal.ir.bareme.tranche_2.taux", "valeur": 0.12}"#;
        let c = Commande::depuis_json(texte).unwrap();
        assert_eq!(
            c,
            Commande::FixerParametreLegal {
                id: "fiscal.ir.bareme.tranche_2.taux".into(),
                valeur: 0.12
            }
        );
        assert_eq!(Commande::depuis_json(&c.vers_json()).unwrap(), c);
        for t in [
            r#"{"type": "Terminer"}"#,
            r#"{"type": "LancerEtude", "question": "q"}"#,
            r#"{"type": "Deposer", "lot": {"nature": "TexteOrdinaire", "changements": [{"id": "a.b", "valeur": 0.12}]}}"#,
        ] {
            let c = Commande::depuis_json(t).unwrap();
            assert_eq!(Commande::depuis_json(&c.vers_json()).unwrap(), c, "{t}");
        }
    }

    #[test]
    fn json_refuse() {
        for t in [
            r#"{"type": "Inconnue", "id": "a.b", "valeur": 1}"#,
            r#"{"id": "a.b", "valeur": 1}"#,
            r#"{"type": "FixerParametreLegal", "id": "a.b"}"#,
            r#"{"type": "FixerParametreLegal", "id": "a.b", "valeur": "x"}"#,
            r#"{"type": "FixerParametreLegal", "id": "a.b", "valeur": 1, "autre": 2}"#,
            r#"{"type": "Terminer", "prix": {}}"#,
            r#"{"type": "Deposer", "lot": {"nature": "TexteOrdinaire", "changements": []}, "prix": 0}"#,
            r#"{"type": "Deposer", "lot": {"nature": "TexteOrdinaire", "changements": [], "prix": 0}}"#,
            r#"{"type": "LancerEtude"}"#,
            "pas du json",
        ] {
            assert_eq!(
                Commande::depuis_json(t).unwrap_err().code(),
                "COMMANDE_INVALIDE",
                "{t}"
            );
        }
    }
}
