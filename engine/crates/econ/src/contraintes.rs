//! Contraintes entre paramètres tirés (ADR 0003-A6, point 1) : un champ générique de `params.json`
//! (`contraintes_tirage`), jamais de code propre à une paire. Une seule fonction de tirage conditionné, appelée
//! par le côté réel (`f27_api::reel`, clés `Epsilon` puis `EpsilonEssai`) et par les conseillers
//! (`f27_conseil::ensemble`, clés `Membres` puis `MembreEssai`) : chaque côté fournit le tirage de l'essai `k`,
//! si bien que chacun garde sa clé et que le nombre de rejets ne décale aucun autre tirage.

use f27_core::ErreurMoteur;
use f27_core::numerique::ESSAIS_MAX_CONTRAINTES;
use serde::{Deserialize, Serialize};

/// Relation entre deux paramètres. Seule `superieur_ou_egal` existe au J1 ; une autre demande un amendement.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub enum Relation {
    /// `θ_a ≥ θ_b`.
    SuperieurOuEgal,
}

impl Relation {
    /// Relation depuis son nom dans `params.json`.
    pub fn depuis_nom(nom: &str) -> Option<Relation> {
        match nom {
            "superieur_ou_egal" => Some(Relation::SuperieurOuEgal),
            _ => None,
        }
    }
}

/// Contrainte `{id, a, relation, b}` (forme canonique hachée, triée par `id`).
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct Contrainte {
    pub id: String,
    pub a: String,
    pub relation: Relation,
    pub b: String,
}

impl Contrainte {
    /// Vrai si la contrainte tient pour `θ` (valeurs dans l'ordre de `ids`) ; un identifiant absent de `ids`
    /// est une incohérence de données, refusée au chargement : la contrainte est alors tenue pour vraie.
    pub fn tient(&self, ids: &[String], theta: &[f64]) -> bool {
        let rang = |id: &str| ids.iter().position(|x| x == id);
        match (rang(&self.a), rang(&self.b)) {
            (Some(i), Some(j)) => match self.relation {
                Relation::SuperieurOuEgal => theta[i] >= theta[j],
            },
            _ => true,
        }
    }
}

/// `respecte(θ, contraintes)` : toutes les contraintes tiennent.
pub fn respecte(ids: &[String], theta: &[f64], contraintes: &[Contrainte]) -> bool {
    contraintes.iter().all(|c| c.tient(ids, theta))
}

/// Tirage conditionné par rejet, au plus `plafond` essais (0 à `plafond − 1`). `essai(k)` rend le tirage de
/// l'essai `k` : `(z, θ)` dans l'ordre de `ids`. Rend le premier qui respecte les contraintes, ou `None` après
/// `plafond` échecs : l'appelant prend alors les centrales (valides, `make check` l'impose).
pub fn tirer_sous_contraintes_plafond<T>(
    plafond: u8,
    ids: &[String],
    contraintes: &[Contrainte],
    mut essai: impl FnMut(u8) -> Result<(T, Vec<f64>), ErreurMoteur>,
) -> Result<Option<T>, ErreurMoteur> {
    for k in 0..plafond {
        let (tirage, theta) = essai(k)?;
        if respecte(ids, &theta, contraintes) {
            return Ok(Some(tirage));
        }
    }
    Ok(None)
}

/// [`tirer_sous_contraintes_plafond`] au plafond du moteur, `ESSAIS_MAX_CONTRAINTES` = 64.
pub fn tirer_sous_contraintes<T>(
    ids: &[String],
    contraintes: &[Contrainte],
    essai: impl FnMut(u8) -> Result<(T, Vec<f64>), ErreurMoteur>,
) -> Result<Option<T>, ErreurMoteur> {
    tirer_sous_contraintes_plafond(ESSAIS_MAX_CONTRAINTES, ids, contraintes, essai)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn c() -> Vec<Contrainte> {
        vec![Contrainte {
            id: "r1".into(),
            a: "x.bas".into(),
            relation: Relation::SuperieurOuEgal,
            b: "x.haut".into(),
        }]
    }

    #[test]
    fn respect_et_rejet() {
        let ids = vec!["x.bas".to_owned(), "x.haut".to_owned()];
        assert!(respecte(&ids, &[0.5, 0.3], &c()));
        assert!(respecte(&ids, &[0.3, 0.3], &c()));
        assert!(!respecte(&ids, &[0.2, 0.3], &c()));
        // Premier essai valide retenu.
        let r = tirer_sous_contraintes(&ids, &c(), |k| {
            Ok((k, if k < 2 { vec![0.1, 0.3] } else { vec![0.4, 0.3] }))
        })
        .unwrap();
        assert_eq!(r, Some(2));
        // Repli : plafond 1 et contrainte violée à l'essai 0 (A6, point 6).
        let r = tirer_sous_contraintes_plafond(1, &ids, &c(), |k| Ok((k, vec![0.1, 0.3]))).unwrap();
        assert_eq!(r, None);
        assert_eq!(
            Relation::depuis_nom("superieur_ou_egal"),
            Some(Relation::SuperieurOuEgal)
        );
        assert_eq!(Relation::depuis_nom("inferieur"), None);
    }
}
