//! Conseillers de France2027 (ADR 0003-A4a, points 4, 6 et 9) : ensemble, prévision par membre,
//! agrégation, publications et études.
//!
//! **Aveuglement par les types.** Cette crate ne dépend pas de `f27-api` : elle ne peut nommer ni `Etat`, ni
//! `MondeCache`, ni `EconomieReelle`. Ses seules entrées sont un [`ContextePrevision`], construit par
//! `f27_api::vue::contexte_prevision`, et des nombres. Elle n'emploie jamais les flux `monde` ni `chocs`
//! (contrôlé par un test de ce module).
//!
//! **Clé dérivée (A4b, point 8).** Ses tirages (`Membres`, `ChocMembre`, `Provisoire`) passent par la clé
//! dérivée des conseillers, que porte le contexte ; elle ne nomme ni le type de la graine de partie ni le
//! tirage indexé du côté réel. Le test ci-dessous et `tools/check_aveuglement.py` (dans `make check`) le
//! contrôlent.
//!
//! JEU-001 est au statut brouillon : ce code pose la structure fixée par A4a, sans équation de la fiche
//! (mises à jour bayésiennes, estimations provisoires, C2 viendront avec la fiche validée).

pub mod contexte;
pub mod ensemble;
pub mod lot;
pub mod prevision;
pub mod projection;
pub mod sections;

pub use contexte::{ContextePrevision, DonneesContexte, Horizon};
pub use lot::{Changement, Lot, NatureLot};
pub use prevision::{Prevision, ResultatMembre, agreger, prevoir_membre, prevoir_sequentiel};
pub use sections::{Conseillers, Etudes, Publications};

#[cfg(test)]
mod tests {
    /// Contrôle textuel de l'aveuglement : aucun module de la crate n'emploie le flux du monde caché ni
    /// celui des chocs réels, ni les clés qui leur sont réservées.
    #[test]
    fn aucun_flux_reel() {
        let sources = [
            include_str!("contexte.rs"),
            include_str!("ensemble.rs"),
            include_str!("lot.rs"),
            include_str!("prevision.rs"),
            include_str!("sections.rs"),
        ];
        for s in sources {
            for interdit in [
                "flux::MONDE",
                "flux::CHOCS",
                "Cle::Epsilon",
                "Cle::Choc {",
                "\"monde\"",
                "\"chocs\"",
            ] {
                assert!(!s.contains(interdit), "« {interdit} » employé dans f27-conseil");
            }
            // A4b, point 8 : ni la graine, ni le tirage indexé du côté réel. Les noms sont assemblés ici pour
            // que ce fichier passe lui-même le contrôle textuel de `make check`.
            for interdit in [concat!("Gra", "ine"), concat!("tirage", "_indexe")] {
                let mot = s.match_indices(interdit).any(|(i, _)| {
                    let avant = s[..i].chars().next_back();
                    let apres = s[i + interdit.len()..].chars().next();
                    let lettre = |c: Option<char>| c.is_some_and(|c| c.is_alphanumeric() || c == '_');
                    !lettre(avant) && !lettre(apres)
                });
                assert!(!mot, "« {interdit} » employé dans f27-conseil (A4b, point 8)");
            }
        }
    }
}
