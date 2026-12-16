//! `Lot` : ensemble de changements de paramètres légaux portés par un texte, un décret ou une prévision
//! (ADR 0003-A4a, point 10). Forme canonique : changements triés par `id` (ordre des octets), sans doublon,
//! valeurs ramenées au pas de la loi (A1-1). Le moteur canonise tout lot reçu.

use f27_core::empreinte::{CONTEXTE_LOT, empreinte_de};
use f27_core::{Empreinte, ErreurMoteur};
use f27_econ::parametres::{TableParametres, quantum};
use serde::{Deserialize, Serialize};

/// Nature d'un lot. Ajouts en fin seulement. `Base` et `Historique` servent aux prévisions ; une commande
/// qui les porte est refusée (`COMMANDE_INVALIDE`).
#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
pub enum NatureLot {
    Base,
    TexteBudgetaire,
    TexteOrdinaire,
    TexteRectificatif,
    Retrait,
    Decret,
    Historique,
}

impl NatureLot {
    /// Vrai si la nature ne sert qu'aux prévisions (refusée dans une commande).
    pub fn reservee_aux_previsions(self) -> bool {
        matches!(self, NatureLot::Base | NatureLot::Historique)
    }
}

/// Changement d'un paramètre, dans l'unité du registre.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Changement {
    pub id: String,
    pub valeur: f64,
}

/// Lot de changements.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Lot {
    pub nature: NatureLot,
    pub changements: Vec<Changement>,
}

impl Lot {
    /// Lot de base : aucun changement (référence des prévisions).
    pub fn base() -> Lot {
        Lot {
            nature: NatureLot::Base,
            changements: Vec::new(),
        }
    }

    /// Lecture JSON d'un hôte (`deny_unknown_fields`) ; erreur `COMMANDE_INVALIDE`.
    pub fn depuis_json(texte: &str) -> Result<Lot, ErreurMoteur> {
        serde_json::from_str(texte).map_err(|e| ErreurMoteur::CommandeInvalide {
            detail: format!("lot : {e}"),
        })
    }

    /// JSON d'hôte.
    pub fn vers_json(&self) -> String {
        serde_json::to_string(self).unwrap_or_default()
    }

    /// Forme canonique : tri par identifiant (octets), doublon refusé (`COMMANDE_INVALIDE`), valeurs
    /// non finies refusées, valeur d'un paramètre légal quantifiable ramenée à sa forme canonique `k / q`.
    /// Une valeur hors du pas reste telle quelle : la validation la refusera avec un refus structuré.
    pub fn canonique(&self, legislation: &TableParametres) -> Result<Lot, ErreurMoteur> {
        let mut changements = self.changements.clone();
        changements.sort_by(|a, b| a.id.as_bytes().cmp(b.id.as_bytes()));
        for w in changements.windows(2) {
            if w[0].id == w[1].id {
                return Err(ErreurMoteur::CommandeInvalide {
                    detail: format!("lot : paramètre {} présent deux fois", w[0].id),
                });
            }
        }
        for c in &mut changements {
            if !c.valeur.is_finite() {
                return Err(ErreurMoteur::CommandeInvalide {
                    detail: format!("lot : valeur non finie pour {}", c.id),
                });
            }
            if let Some(v) = legislation.valeur(&c.id)
                && let Some(q) = quantum(v.unite())
                && let Some(k) = f27_core::quantifier(c.valeur, q)
            {
                c.valeur = f27_core::canonique(k, q);
            }
        }
        Ok(Lot {
            nature: self.nature,
            changements,
        })
    }

    /// Empreinte du lot tel quel (BLAKE3, contexte « france2027 2026-12 lot », de son postcard). À appeler
    /// sur un lot canonique.
    pub fn empreinte(&self) -> Result<Empreinte, ErreurMoteur> {
        empreinte_de(CONTEXTE_LOT, self)
    }

    /// Législation projetée : `legislation` avec les changements du lot (contrôle de domaine compris).
    pub fn appliquer_a(&self, legislation: &TableParametres) -> Result<TableParametres, ErreurMoteur> {
        let mut l = legislation.clone();
        for c in &self.changements {
            l.fixer(&c.id, c.valeur)?;
        }
        Ok(l)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use f27_econ::parametres::{EntreeParametre, Unite, Valeur};

    fn legislation() -> TableParametres {
        TableParametres::nouvelle(vec![
            EntreeParametre {
                id: "a.seuil".into(),
                valeur: Valeur::nouvelle(Unite::Euros, 10.0).unwrap(),
            },
            EntreeParametre {
                id: "a.taux".into(),
                valeur: Valeur::nouvelle(Unite::Part, 0.1).unwrap(),
            },
        ])
    }

    #[test]
    fn canonique_et_empreinte() {
        let l = legislation();
        let a = Lot {
            nature: NatureLot::TexteOrdinaire,
            changements: vec![
                Changement {
                    id: "a.taux".into(),
                    valeur: 0.12000000000000001,
                },
                Changement {
                    id: "a.seuil".into(),
                    valeur: 12.0,
                },
            ],
        };
        let b = Lot {
            nature: NatureLot::TexteOrdinaire,
            changements: vec![
                Changement {
                    id: "a.seuil".into(),
                    valeur: 12.0,
                },
                Changement {
                    id: "a.taux".into(),
                    valeur: 0.12,
                },
            ],
        };
        let ca = a.canonique(&l).unwrap();
        assert_eq!(ca, b.canonique(&l).unwrap());
        assert_eq!(ca.changements[0].id, "a.seuil");
        assert_eq!(
            ca.empreinte().unwrap(),
            b.canonique(&l).unwrap().empreinte().unwrap()
        );
        let autre = Lot {
            nature: NatureLot::Decret,
            ..b.clone()
        };
        assert_ne!(
            autre.canonique(&l).unwrap().empreinte().unwrap(),
            ca.empreinte().unwrap()
        );
    }

    #[test]
    fn doublons_et_json() {
        let l = legislation();
        let d = Lot {
            nature: NatureLot::TexteOrdinaire,
            changements: vec![
                Changement {
                    id: "a.taux".into(),
                    valeur: 0.1,
                },
                Changement {
                    id: "a.taux".into(),
                    valeur: 0.2,
                },
            ],
        };
        assert_eq!(d.canonique(&l).unwrap_err().code(), "COMMANDE_INVALIDE");
        let j = r#"{"nature": "TexteOrdinaire", "changements": [{"id": "a.taux", "valeur": 0.12}]}"#;
        let lot = Lot::depuis_json(j).unwrap();
        assert_eq!(Lot::depuis_json(&lot.vers_json()).unwrap(), lot);
        for mauvais in [
            r#"{"nature": "TexteOrdinaire", "changements": [], "prix": 1}"#,
            r#"{"nature": "Inconnue", "changements": []}"#,
            r#"{"nature": "TexteOrdinaire", "changements": [{"id": "a", "valeur": 1, "x": 2}]}"#,
        ] {
            assert_eq!(Lot::depuis_json(mauvais).unwrap_err().code(), "COMMANDE_INVALIDE");
        }
    }
}
