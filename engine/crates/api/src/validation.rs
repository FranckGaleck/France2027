//! Chemin de la validation (ADR 0003-A4b, point 24), avec la seule fonctionnalité `acces-test` (Python) : contexte
//! de prévision de l'état de création, avec un programme daté rangé dans `base_connue`. L'évaluateur appelle
//! `prevoir_membre(·, m, Lot::base(), Ans3)` sur le contexte avec programme et sur le contexte sans programme ;
//! l'écart par membre se calcule en niveaux, avec les mêmes `ChocMembre` (nombres aléatoires communs). Ni chemin
//! de calcul propre à la validation, ni commande nouvelle.

use f27_conseil::ContextePrevision;
use f27_conseil::contexte::ApplicationConnue;
use f27_core::{ErreurMoteur, Graine};

use crate::donnees::Donnees;
use crate::moteur::etat_initial;
use crate::vue::contexte_avec_base_connue;

/// Contexte de prévision de l'état de création de `(donnees, graine)`, avec le programme `programme` (lois
/// adoptées connues, chacune à son mois d'effet). Programme trié par mois d'effet ; vide : contexte du jeu.
pub fn contexte_programme(
    donnees: &Donnees,
    graine: Graine,
    mut programme: Vec<ApplicationConnue>,
) -> Result<ContextePrevision, ErreurMoteur> {
    programme.sort_by_key(|a| a.mois_effet);
    let etat = etat_initial(donnees, graine)?;
    contexte_avec_base_connue(&etat, donnees, programme)
}

/// Même chose, programme en JSON : `[{"mois_effet": n, "changements": [{"id", "valeur"}]}]` (liaison Python).
pub fn contexte_programme_json(
    donnees: &Donnees,
    graine: Graine,
    programme_json: &str,
) -> Result<ContextePrevision, ErreurMoteur> {
    let programme: Vec<ApplicationConnue> =
        serde_json::from_str(programme_json).map_err(|e| ErreurMoteur::CommandeInvalide {
            detail: format!("programme : {e}"),
        })?;
    contexte_programme(donnees, graine, programme)
}
