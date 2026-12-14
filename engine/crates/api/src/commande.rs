//! Commandes du joueur et des bancs (ADR 0003, D10).

use f27_core::ErreurMoteur;
use serde::{Deserialize, Serialize};

use crate::parametres::{TableParametres, verifier_domaine};

/// Commande appliquée au pas suivant. Sérialisée en postcard dans la sauvegarde (étiquette externe) et en
/// JSON à la frontière des hôtes (`{"type": …}`). On n'ajoute une variante qu'à la fin.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub enum Commande {
    /// Commande de banc : fixe un paramètre légal, dans l'unité du registre.
    FixerParametreLegal { id: String, valeur: f64 },
}

/// Forme JSON des hôtes, étiquetée par `type`.
#[derive(Serialize, Deserialize)]
#[serde(tag = "type", deny_unknown_fields)]
enum CommandeJson {
    FixerParametreLegal { id: String, valeur: f64 },
}

impl Commande {
    /// Lecture depuis le JSON d'un hôte.
    pub fn depuis_json(texte: &str) -> Result<Commande, ErreurMoteur> {
        let c: CommandeJson = serde_json::from_str(texte).map_err(|e| ErreurMoteur::CommandeInvalide {
            detail: e.to_string(),
        })?;
        Ok(match c {
            CommandeJson::FixerParametreLegal { id, valeur } => Commande::FixerParametreLegal { id, valeur },
        })
    }

    /// JSON d'hôte.
    pub fn vers_json(&self) -> String {
        let c = match self.clone() {
            Commande::FixerParametreLegal { id, valeur } => CommandeJson::FixerParametreLegal { id, valeur },
        };
        serde_json::to_string(&c).unwrap_or_default()
    }

    /// Contrôles à l'appel (D10), identiques à la hausse et à la baisse : identifiant connu et de nature
    /// légale, valeur finie, `part` dans [0, 1].
    pub fn valider(
        &self,
        legislation: &TableParametres,
        monde: &TableParametres,
    ) -> Result<(), ErreurMoteur> {
        match self {
            Commande::FixerParametreLegal { id, valeur } => {
                let Some(v) = legislation.valeur(id) else {
                    return Err(if monde.valeur(id).is_some() {
                        ErreurMoteur::ParametreNonLegal { id: id.clone() }
                    } else {
                        ErreurMoteur::ParametreInconnu { id: id.clone() }
                    });
                };
                verifier_domaine(id, v.unite(), *valeur).map(|_| ())
            }
        }
    }

    /// Applique la commande à une table de législation (valeur ramenée au pas de la loi).
    pub fn appliquer_a(&self, legislation: &mut TableParametres) -> Result<(), ErreurMoteur> {
        match self {
            Commande::FixerParametreLegal { id, valeur } => legislation.fixer(id, *valeur),
        }
    }

    /// Contrôles à `appliquer` (ADR 0003-A1, point 4) : ceux de [`Commande::valider`], puis la cohérence de
    /// la législation **projetée** (législation courante, commandes en attente, puis cette commande). Une
    /// commande qui la rendrait incohérente est refusée (`ValeurHorsDomaine`), dans les deux sens.
    pub fn valider_projetee(
        &self,
        legislation: &TableParametres,
        monde: &TableParametres,
        en_attente: &[Commande],
    ) -> Result<(), ErreurMoteur> {
        self.valider(legislation, monde)?;
        let mut projetee = legislation.clone();
        for c in en_attente.iter().chain(core::iter::once(self)) {
            c.appliquer_a(&mut projetee)?;
        }
        crate::moteur::verifier_legislation(&projetee)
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
    }

    #[test]
    fn json_refuse() {
        for t in [
            r#"{"type": "Inconnue", "id": "a.b", "valeur": 1}"#,
            r#"{"id": "a.b", "valeur": 1}"#,
            r#"{"type": "FixerParametreLegal", "id": "a.b"}"#,
            r#"{"type": "FixerParametreLegal", "id": "a.b", "valeur": "x"}"#,
            r#"{"type": "FixerParametreLegal", "id": "a.b", "valeur": 1, "autre": 2}"#,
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
