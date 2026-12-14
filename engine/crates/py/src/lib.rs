//! Liaison Python du moteur (ADR 0003, D12 et D13), module `france2027_moteur`. Aucune logique :
//! conversion de types et d'erreurs seulement. Les erreurs deviennent `ErreurMoteur` (sous-classe de
//! `ValueError`) avec un attribut `code` stable.

use f27_api::{Commande, Donnees, Graine};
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
    let err = ErreurMoteur::new_err(format!("{}: {}", e.code(), e));
    if let Err(autre) = err.value(py).setattr("code", e.code()) {
        return autre;
    }
    err
}

fn donnees(py: Python<'_>, menages: &[u8], params: &[u8], territoires: &[u8]) -> PyResult<Donnees> {
    Donnees::depuis_octets(menages, params, territoires).map_err(|e| erreur(py, e))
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
    /// `Partie(menages, params, territoires, graine)` ; graine `str` ou `int` (< 2^40).
    #[new]
    fn new(
        py: Python<'_>,
        menages: &[u8],
        params: &[u8],
        territoires: &[u8],
        graine: &Bound<'_, PyAny>,
    ) -> PyResult<Partie> {
        let graine = lire_graine(py, graine)?;
        let d = donnees(py, menages, params, territoires)?;
        let interne = f27_api::Partie::creer(d, graine).map_err(|e| erreur(py, e))?;
        Ok(Partie { interne })
    }

    /// Met en attente une commande JSON.
    fn appliquer(&mut self, py: Python<'_>, commande_json: &str) -> PyResult<()> {
        let c = Commande::depuis_json(commande_json).map_err(|e| erreur(py, e))?;
        self.interne.appliquer(c).map_err(|e| erreur(py, e))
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
    fn charger(
        py: Python<'_>,
        sauvegarde: &[u8],
        menages: &[u8],
        params: &[u8],
        territoires: &[u8],
    ) -> PyResult<Partie> {
        let d = donnees(py, menages, params, territoires)?;
        let interne = f27_api::Partie::charger(sauvegarde, d).map_err(|e| erreur(py, e))?;
        Ok(Partie { interne })
    }

    /// Rejoue une sauvegarde depuis l'état initial en contrôlant les empreintes.
    #[staticmethod]
    fn rejouer(
        py: Python<'_>,
        sauvegarde: &[u8],
        menages: &[u8],
        params: &[u8],
        territoires: &[u8],
    ) -> PyResult<Partie> {
        let d = donnees(py, menages, params, territoires)?;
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
    m.add_function(wrap_pyfunction!(version_moteur, m)?)?;
    Ok(())
}
