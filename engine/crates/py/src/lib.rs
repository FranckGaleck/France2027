//! Liaison Python du moteur (ADR 0003, D12 et D13), module `france2027_moteur`. Aucune logique :
//! conversion de types et d'erreurs seulement. Les erreurs deviennent `ErreurMoteur` (sous-classe de
//! `ValueError`) avec un attribut `code` stable ; un refus structuré porte aussi l'attribut `refus` (dict du
//! JSON du refus, A4a point 10), sinon `refus` vaut `None`.
//!
//! La fonction `acces-test` (activée par maturin, `pyproject.toml`) ajoute la méthode
//! `acces_test_monde_cache` réservée aux tests et à l'analyse après partie (A4a, point 4).

use f27_api::{Commande, ContextePrevision, Donnees, Graine, Horizon, Lot};
use pyo3::create_exception;
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::types::PyBytes;

create_exception!(
    france2027_moteur,
    ErreurMoteur,
    PyValueError,
    "Erreur du moteur ; attribut `code` stable."
);

fn erreur(py: Python<'_>, e: f27_api::ErreurMoteur) -> PyErr {
    let err = ErreurMoteur::new_err(f27_api::message_hote(&e));
    if let Err(autre) = err.value(py).setattr("code", e.code()) {
        return autre;
    }
    let refus = match &e {
        f27_api::ErreurMoteur::Refus { refus } => {
            let json = py
                .import("json")
                .and_then(|m| m.call_method1("loads", (f27_api::refus_json(refus),)));
            match json {
                Ok(v) => v.unbind(),
                Err(autre) => return autre,
            }
        }
        _ => py.None(),
    };
    if let Err(autre) = err.value(py).setattr("refus", refus) {
        return autre;
    }
    err
}

fn lot(py: Python<'_>, texte: &str) -> PyResult<Lot> {
    Lot::depuis_json(texte).map_err(|e| erreur(py, e))
}

fn horizon(py: Python<'_>, nom: &str) -> PyResult<Horizon> {
    Horizon::depuis_nom(nom).map_err(|e| erreur(py, e))
}

/// Paquet ; `macro_json` (version 2) facultatif (J1-C1-4) : `None` = paquet sans cœur macro.
fn donnees(
    py: Python<'_>,
    menages: &[u8],
    params: &[u8],
    territoires: &[u8],
    macro_json: Option<&[u8]>,
) -> PyResult<Donnees> {
    Donnees::depuis_octets_paquet(menages, params, territoires, macro_json).map_err(|e| erreur(py, e))
}

fn lire_graine(py: Python<'_>, graine: &Bound<'_, PyAny>) -> PyResult<Graine> {
    let r = if let Ok(texte) = graine.extract::<String>() {
        Graine::depuis_texte(&texte)
    } else if let Ok(valeur) = graine.extract::<u64>() {
        Graine::depuis_u64(valeur)
    } else {
        Err(f27_api::ErreurMoteur::GraineInvalide {
            detail: "graine attendue : texte XXXX-XXXX ou entier de 0 à 2^40 − 1".to_owned(),
        })
    };
    r.map_err(|e| erreur(py, e))
}

/// Partie en cours.
#[pyclass(module = "france2027_moteur")]
struct Partie {
    interne: f27_api::Partie,
}

#[pymethods]
impl Partie {
    /// `Partie(menages, params, territoires, graine, macro_json=None)` ; graine `str` ou `int` (< 2^40) ;
    /// `macro_json` : octets de `macro.json` v2, facultatifs.
    #[new]
    #[pyo3(signature = (menages, params, territoires, graine, macro_json = None))]
    fn new(
        py: Python<'_>,
        menages: &[u8],
        params: &[u8],
        territoires: &[u8],
        graine: &Bound<'_, PyAny>,
        macro_json: Option<&[u8]>,
    ) -> PyResult<Partie> {
        let graine = lire_graine(py, graine)?;
        let d = donnees(py, menages, params, territoires, macro_json)?;
        let interne = f27_api::Partie::creer(d, graine).map_err(|e| erreur(py, e))?;
        Ok(Partie { interne })
    }

    /// Met en attente une commande JSON ; renvoie son prix (JSON).
    fn appliquer(&mut self, py: Python<'_>, commande_json: &str) -> PyResult<String> {
        let c = Commande::depuis_json(commande_json).map_err(|e| erreur(py, e))?;
        self.interne
            .appliquer(c)
            .map(|p| p.vers_json())
            .map_err(|e| erreur(py, e))
    }

    /// Prix complet d'une commande (JSON), sans l'appliquer.
    fn prix(&self, py: Python<'_>, commande_json: &str) -> PyResult<String> {
        let c = Commande::depuis_json(commande_json).map_err(|e| erreur(py, e))?;
        self.interne
            .prix(&c)
            .map(|p| p.vers_json())
            .map_err(|e| erreur(py, e))
    }

    /// Prix immédiat (JSON, `complet: false`).
    fn prix_immediat(&self, py: Python<'_>, commande_json: &str) -> PyResult<String> {
        let c = Commande::depuis_json(commande_json).map_err(|e| erreur(py, e))?;
        self.interne
            .prix_immediat(&c)
            .map(|p| p.vers_json())
            .map_err(|e| erreur(py, e))
    }

    /// Bornes d'un paramètre avec un brouillon (JSON).
    fn bornes(&self, py: Python<'_>, id: &str, brouillon_json: &str) -> PyResult<String> {
        let b = lot(py, brouillon_json)?;
        self.interne.bornes_json(id, &b).map_err(|e| erreur(py, e))
    }

    /// Réponse immédiate à un brouillon (JSON).
    fn immediat(&self, py: Python<'_>, lot_json: &str) -> PyResult<String> {
        let l = lot(py, lot_json)?;
        self.interne.immediat(&l).map_err(|e| erreur(py, e))
    }

    /// Vue du joueur (JSON) : seule entrée des robots.
    fn vue_joueur(&self, py: Python<'_>) -> PyResult<String> {
        self.interne.vue_joueur().map_err(|e| erreur(py, e))
    }

    /// Contexte de prévision (octets).
    fn contexte_prevision<'py>(&mut self, py: Python<'py>) -> PyResult<Bound<'py, PyBytes>> {
        let o = self.interne.contexte_prevision().map_err(|e| erreur(py, e))?;
        Ok(PyBytes::new(py, &o))
    }

    /// Empreinte hexadécimale du contexte de prévision.
    fn empreinte_contexte(&mut self, py: Python<'_>) -> PyResult<String> {
        self.interne
            .empreinte_contexte()
            .map(|e| e.hex())
            .map_err(|e| erreur(py, e))
    }

    /// Prévisions à préparer (JSON).
    fn previsions_a_preparer(&self) -> String {
        self.interne.previsions_a_preparer_json()
    }

    /// Base de référence indexée (JSON `Lot`, A4b, point 22) : le lot que dépose le robot statu quo.
    fn base_de_reference(&mut self, py: Python<'_>) -> PyResult<String> {
        self.interne
            .base_de_reference()
            .map(|l| l.vers_json())
            .map_err(|e| erreur(py, e))
    }

    /// Prévision en cache (JSON) ou `None`.
    fn prevision_en_cache(
        &self,
        py: Python<'_>,
        lot_json: &str,
        horizon_nom: &str,
    ) -> PyResult<Option<String>> {
        let (l, h) = (lot(py, lot_json)?, horizon(py, horizon_nom)?);
        self.interne
            .prevision_en_cache(&l, h)
            .map(|p| p.map(|p| p.vers_json()))
            .map_err(|e| erreur(py, e))
    }

    /// Intègre les résultats des membres 1 à M (liste d'octets dans l'ordre de `m`) ; renvoie la prévision.
    fn integrer_prevision(
        &mut self,
        py: Python<'_>,
        lot_json: &str,
        horizon_nom: &str,
        membres: Vec<Vec<u8>>,
    ) -> PyResult<String> {
        let (l, h) = (lot(py, lot_json)?, horizon(py, horizon_nom)?);
        self.interne
            .integrer_prevision(&l, h, &membres)
            .map(|p| p.vers_json())
            .map_err(|e| erreur(py, e))
    }

    /// Prévision séquentielle (JSON).
    fn prevoir(&mut self, py: Python<'_>, lot_json: &str, horizon_nom: &str) -> PyResult<String> {
        let (l, h) = (lot(py, lot_json)?, horizon(py, horizon_nom)?);
        self.interne
            .prevoir(&l, h)
            .map(|p| p.vers_json())
            .map_err(|e| erreur(py, e))
    }

    /// Clôt la partie ; renvoie le prix (JSON).
    fn terminer(&mut self, py: Python<'_>) -> PyResult<String> {
        self.interne
            .terminer()
            .map(|p| p.vers_json())
            .map_err(|e| erreur(py, e))
    }

    /// Vrai après `Terminer`.
    fn est_terminee(&self) -> bool {
        self.interne.est_terminee()
    }

    /// Révélation du monde caché (JSON), après `Terminer`.
    fn revelation(&self, py: Python<'_>) -> PyResult<String> {
        self.interne.revelation().map_err(|e| erreur(py, e))
    }

    /// Écart réel au statu quo (JSON), après `Terminer`.
    fn ecart_reel_statu_quo(&self, py: Python<'_>) -> PyResult<String> {
        self.interne.ecart_reel_statu_quo().map_err(|e| erreur(py, e))
    }

    /// Accès de test au monde caché (JSON `{ids, z, theta}`) : tests et analyse après partie seulement.
    #[cfg(feature = "acces-test")]
    fn acces_test_monde_cache(&self) -> String {
        self.interne.acces_test_monde_cache()
    }

    /// Avance d'un mois ; renvoie l'empreinte hexadécimale.
    fn avancer_mois(&mut self, py: Python<'_>) -> PyResult<String> {
        self.interne
            .avancer_mois()
            .map(|e| e.hex())
            .map_err(|e| erreur(py, e))
    }

    /// Mois courant.
    fn mois(&self) -> u32 {
        self.interne.mois().valeur()
    }

    /// Graine `XXXX-XXXX`.
    fn graine(&self) -> String {
        self.interne.graine().texte()
    }

    /// Empreinte hexadécimale de l'état courant.
    fn empreinte(&self, py: Python<'_>) -> PyResult<String> {
        self.interne
            .empreinte()
            .map(|e| e.hex())
            .map_err(|e| erreur(py, e))
    }

    /// Empreinte du paquet de données.
    fn empreinte_donnees(&self) -> String {
        self.interne.donnees().empreinte().hex()
    }

    /// Empreintes par mois (JSON).
    fn empreintes(&self) -> String {
        self.interne.empreintes_json()
    }

    /// Journal (JSON).
    fn journal(&self) -> String {
        self.interne.journal_json()
    }

    /// Sauvegarde binaire.
    fn sauver<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyBytes>> {
        let octets = self.interne.sauver().map_err(|e| erreur(py, e))?;
        Ok(PyBytes::new(py, &octets))
    }

    /// Restaure une sauvegarde (instantané).
    #[staticmethod]
    #[pyo3(signature = (sauvegarde, menages, params, territoires, macro_json = None))]
    fn charger(
        py: Python<'_>,
        sauvegarde: &[u8],
        menages: &[u8],
        params: &[u8],
        territoires: &[u8],
        macro_json: Option<&[u8]>,
    ) -> PyResult<Partie> {
        let d = donnees(py, menages, params, territoires, macro_json)?;
        let interne = f27_api::Partie::charger(sauvegarde, d).map_err(|e| erreur(py, e))?;
        Ok(Partie { interne })
    }

    /// Rejoue une sauvegarde depuis l'état initial en contrôlant les empreintes.
    #[staticmethod]
    #[pyo3(signature = (sauvegarde, menages, params, territoires, macro_json = None))]
    fn rejouer(
        py: Python<'_>,
        sauvegarde: &[u8],
        menages: &[u8],
        params: &[u8],
        territoires: &[u8],
        macro_json: Option<&[u8]>,
    ) -> PyResult<Partie> {
        let d = donnees(py, menages, params, territoires, macro_json)?;
        let interne = f27_api::Partie::rejouer(sauvegarde, d).map_err(|e| erreur(py, e))?;
        Ok(Partie { interne })
    }

    /// Agrégats par territoire (JSON).
    fn agregats_territoires(&self, py: Python<'_>) -> PyResult<String> {
        self.interne
            .agregats_territoires_json()
            .map_err(|e| erreur(py, e))
    }

    /// Agrégat national (JSON).
    fn agregat_national(&self, py: Python<'_>) -> PyResult<String> {
        self.interne.agregat_national_json().map_err(|e| erreur(py, e))
    }

    /// Sorties par foyer (JSON en colonnes).
    fn sorties_foyers(&self, py: Python<'_>) -> PyResult<String> {
        self.interne.sorties_foyers_json().map_err(|e| erreur(py, e))
    }
}

/// Graine saisie → forme canonique `XXXX-XXXX`.
#[pyfunction]
fn normaliser_graine(py: Python<'_>, texte: &str) -> PyResult<String> {
    Graine::depuis_texte(texte)
        .map(|g| g.texte())
        .map_err(|e| erreur(py, e))
}

/// Entier (< 2^40) → graine `XXXX-XXXX`.
#[pyfunction]
fn graine_texte(py: Python<'_>, valeur: &Bound<'_, PyAny>) -> PyResult<String> {
    lire_graine(py, valeur).map(|g| g.texte())
}

/// Banc `libm` (JSON).
#[pyfunction]
fn banc_libm(py: Python<'_>) -> PyResult<String> {
    f27_api::banc_libm().vers_json().map_err(|e| erreur(py, e))
}

/// Banc mathématique (JSON), A4a point 7.
#[pyfunction]
fn banc_math(py: Python<'_>) -> PyResult<String> {
    f27_api::banc_math()
        .and_then(|b| b.vers_json())
        .map_err(|e| erreur(py, e))
}

/// Prévision d'un membre : contexte (octets), `m` de 1 à M, lot (JSON), horizon ; octets du résultat.
#[pyfunction]
fn prevoir_membre<'py>(
    py: Python<'py>,
    contexte: &[u8],
    m: u16,
    lot_json: &str,
    horizon_nom: &str,
) -> PyResult<Bound<'py, PyBytes>> {
    let ctx = ContextePrevision::depuis_octets(contexte).map_err(|e| erreur(py, e))?;
    let (l, h) = (lot(py, lot_json)?, horizon(py, horizon_nom)?);
    let o = f27_api::prevoir_membre(&ctx, m, &l, h)
        .and_then(|r| r.octets())
        .map_err(|e| erreur(py, e))?;
    Ok(PyBytes::new(py, &o))
}

/// Contexte de prévision de l'état de création avec un programme daté (validation, A4b, point 24) : octets.
/// `programme_json` : `[{"mois_effet": n, "changements": [{"id", "valeur"}]}]`.
#[cfg(feature = "acces-test")]
#[pyfunction]
#[pyo3(signature = (menages, params, territoires, graine, programme_json, macro_json = None))]
fn contexte_programme<'py>(
    py: Python<'py>,
    menages: &[u8],
    params: &[u8],
    territoires: &[u8],
    graine: &Bound<'_, PyAny>,
    programme_json: &str,
    macro_json: Option<&[u8]>,
) -> PyResult<Bound<'py, PyBytes>> {
    let d = donnees(py, menages, params, territoires, macro_json)?;
    let g = lire_graine(py, graine)?;
    let o = f27_api::validation::contexte_programme_json(&d, g, programme_json)
        .and_then(|c| c.octets())
        .map_err(|e| erreur(py, e))?;
    Ok(PyBytes::new(py, &o))
}

/// Résumé JSON d'un résultat de membre.
#[pyfunction]
fn resume_membre(py: Python<'_>, octets: &[u8]) -> PyResult<String> {
    f27_api::ResultatMembre::depuis_octets(octets)
        .map(|r| r.resume_json())
        .map_err(|e| erreur(py, e))
}

/// Version du moteur.
#[pyfunction]
fn version_moteur() -> &'static str {
    f27_api::version_moteur()
}

#[pymodule]
fn france2027_moteur(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add("ErreurMoteur", m.py().get_type::<ErreurMoteur>())?;
    m.add_class::<Partie>()?;
    m.add_function(wrap_pyfunction!(normaliser_graine, m)?)?;
    m.add_function(wrap_pyfunction!(graine_texte, m)?)?;
    m.add_function(wrap_pyfunction!(banc_libm, m)?)?;
    m.add_function(wrap_pyfunction!(banc_math, m)?)?;
    m.add_function(wrap_pyfunction!(prevoir_membre, m)?)?;
    m.add_function(wrap_pyfunction!(resume_membre, m)?)?;
    m.add_function(wrap_pyfunction!(version_moteur, m)?)?;
    #[cfg(feature = "acces-test")]
    m.add_function(wrap_pyfunction!(contexte_programme, m)?)?;
    Ok(())
}
