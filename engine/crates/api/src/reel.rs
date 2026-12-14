//! Monde caché et économie réelle (ADR 0003-A4a, points 4, 6 et 13) : **seul module** qui lit les sections 7
//! (`monde_cache`) et 10 (`economie`) de l'état. Liste fermée de ses lecteurs (JEU-001, règle d'aveuglement) :
//! le pas réel de l'économie, le signal des études, la publication, la révélation après `Terminer` et l'écart
//! réel au statu quo après `Terminer`. Les champs sont privés au module ; leur `Debug` ne montre rien.

use core::fmt;

use f27_conseil::ensemble::LoiMarginale;
use f27_core::flux::MONDE;
use f27_core::math::phi;
use f27_core::unites::Ratio;
use f27_core::{Cle, ErreurMoteur, Graine, tirage_indexe};
use f27_econ::parametres::Valeur;
use serde::{Deserialize, Serialize};
use serde_json::json;

use crate::etat::Etat;

/// Section 7 : `ids`, `z*` et `θ*` des paramètres `monde` tirés (A4a, point 6).
#[derive(Clone, PartialEq, Default, Serialize, Deserialize)]
pub struct MondeCache {
    ids: Vec<String>,
    z: Vec<Ratio>,
    theta: Vec<Valeur>,
}

impl fmt::Debug for MondeCache {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(
            f,
            "MondeCache {{ {} paramètre(s), contenu masqué }}",
            self.ids.len()
        )
    }
}

/// Section 10 : économie réelle non publiée (B3 : liste vide ; A4b : contenu macro).
#[derive(Clone, PartialEq, Default, Serialize, Deserialize)]
pub struct EconomieReelle {
    valeurs: Vec<(String, Ratio)>,
}

impl fmt::Debug for EconomieReelle {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "EconomieReelle {{ contenu masqué }}")
    }
}

/// Tire le monde caché à la création : `ε_j = N(Epsilon{id_j})` (flux `monde`, tirage indexé),
/// `z* = L ε` avec `L Lᵀ = C` (`C = I` tant qu'A4b n'a pas fixé les corrélations, donc `z* = ε`), puis
/// `θ*_j = F_j⁻¹(Φ(z*_j))`.
pub(crate) fn tirer_monde_cache(graine: Graine, lois: &[LoiMarginale]) -> Result<MondeCache, ErreurMoteur> {
    let mut m = MondeCache::default();
    for loi in lois {
        let z = tirage_indexe(
            graine,
            MONDE,
            &Cle::Epsilon {
                parametre: loi.id.clone(),
            },
        )
        .normale();
        m.ids.push(loi.id.clone());
        m.z.push(Ratio::depuis_reel(z)?);
        m.theta.push(loi.theta(z)?);
    }
    Ok(m)
}

/// Économie réelle de départ (vide en B3).
pub(crate) fn economie_initiale() -> EconomieReelle {
    EconomieReelle::default()
}

/// Étapes réelles du pas mensuel (A4a, point 8, étapes 4 à 6) : aucune fiche macro n'est validée en B3a ;
/// l'économie réelle et le monde caché ne changent pas.
pub(crate) fn pas_reel(_etat: &mut Etat) -> Result<(), ErreurMoteur> {
    Ok(())
}

/// Révélation après `Terminer` (A4a, point 13) : `θ*` et la position de chaque `z*_j` dans la loi
/// marginale courante des conseillers, `Φ((z*_j − μ_j) / √Σ_jj)`. JSON.
pub(crate) fn revelation_json(etat: &Etat) -> String {
    let c = &etat.conseillers;
    let parametres: Vec<serde_json::Value> = etat
        .monde_cache
        .ids
        .iter()
        .enumerate()
        .map(|(j, id)| {
            let position = c.ids.iter().position(|x| x == id).map(|k| {
                let mu = c.mu[k].valeur();
                let var = c.sigma[f27_core::algebre::indice(k, k)].valeur();
                phi((etat.monde_cache.z[j].valeur() - mu) / var.sqrt())
            });
            json!({
                "id": id,
                "unite": etat.monde_cache.theta[j].unite().nom(),
                "theta": etat.monde_cache.theta[j].brute(),
                "z": etat.monde_cache.z[j].valeur(),
                "quantile_dans_loi_des_conseillers": position,
            })
        })
        .collect();
    json!({"parametres": parametres, "erreurs_de_prevision": []}).to_string()
}

/// Accès de test (A4a, point 4) : jamais dans la liaison WASM. Réservé aux tests et à l'analyse après partie.
#[cfg(any(test, feature = "acces-test"))]
pub mod test {
    use super::*;

    /// Remplace `z*` (et `θ*`, qui s'en déduit) ; `z` dans l'ordre des identifiants du monde caché.
    pub fn remplacer_monde_cache(
        etat: &mut Etat,
        lois: &[LoiMarginale],
        z: &[f64],
    ) -> Result<(), ErreurMoteur> {
        if z.len() != etat.monde_cache.ids.len() || lois.len() != z.len() {
            return Err(ErreurMoteur::calcul(
                "remplacer_monde_cache : longueurs différentes",
            ));
        }
        for (j, (x, loi)) in z.iter().zip(lois).enumerate() {
            etat.monde_cache.z[j] = Ratio::depuis_reel(*x)?;
            etat.monde_cache.theta[j] = loi.theta(*x)?;
        }
        Ok(())
    }

    /// Remplace les valeurs de l'économie réelle.
    pub fn remplacer_economie(etat: &mut Etat, valeurs: &[(String, f64)]) -> Result<(), ErreurMoteur> {
        etat.economie.valeurs = valeurs
            .iter()
            .map(|(n, v)| Ok((n.clone(), Ratio::depuis_reel(*v)?)))
            .collect::<Result<_, ErreurMoteur>>()?;
        Ok(())
    }

    /// Lecture du monde caché : `(ids, z*, θ*)` en JSON.
    pub fn monde_cache_json(etat: &Etat) -> String {
        json!({
            "ids": etat.monde_cache.ids,
            "z": etat.monde_cache.z.iter().map(|x| x.valeur()).collect::<Vec<_>>(),
            "theta": etat.monde_cache.theta.iter().map(Valeur::brute).collect::<Vec<_>>(),
        })
        .to_string()
    }

    /// `z*` dans l'ordre des identifiants.
    pub fn z(etat: &Etat) -> Vec<f64> {
        etat.monde_cache.z.iter().map(|x| x.valeur()).collect()
    }
}
