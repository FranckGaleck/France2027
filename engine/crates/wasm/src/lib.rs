//! Liaison WebAssembly du moteur (ADR 0003, D12 et D13). Aucune logique : conversion de types et
//! d'erreurs seulement. Les erreurs deviennent des `Error` JavaScript dont le message commence par le code
//! stable (`"PAQUET_DIFFERENT: …"`). La libération (`free()`) est à la charge du pont.

use f27_api::{Commande, Donnees, ErreurMoteur, Graine};
use wasm_bindgen::prelude::*;

fn erreur(e: ErreurMoteur) -> JsError {
    JsError::new(&format!("{}: {}", e.code(), e))
}

fn donnees(menages: &[u8], params: &[u8], territoires: &[u8]) -> Result<Donnees, JsError> {
    Donnees::depuis_octets(menages, params, territoires).map_err(erreur)
}

/// Partie en cours.
#[wasm_bindgen]
pub struct Partie {
    interne: f27_api::Partie,
}

#[wasm_bindgen]
impl Partie {
    /// `new Partie(menages, params, territoires, graine)`.
    #[wasm_bindgen(constructor)]
    pub fn new(menages: &[u8], params: &[u8], territoires: &[u8], graine: &str) -> Result<Partie, JsError> {
        let graine = Graine::depuis_texte(graine).map_err(erreur)?;
        let interne =
            f27_api::Partie::creer(donnees(menages, params, territoires)?, graine).map_err(erreur)?;
        Ok(Partie { interne })
    }

    /// Met en attente une commande JSON (`{"type": "FixerParametreLegal", …}`).
    pub fn appliquer(
        &mut self,
        #[wasm_bindgen(js_name = "commandeJson")] commande_json: &str,
    ) -> Result<(), JsError> {
        let c = Commande::depuis_json(commande_json).map_err(erreur)?;
        self.interne.appliquer(c).map_err(erreur)
    }

    /// Avance d'un mois ; renvoie l'empreinte hexadécimale.
    #[wasm_bindgen(js_name = avancerMois)]
    pub fn avancer_mois(&mut self) -> Result<String, JsError> {
        self.interne.avancer_mois().map(|e| e.hex()).map_err(erreur)
    }

    /// Mois courant.
    pub fn mois(&self) -> u32 {
        self.interne.mois().valeur()
    }

    /// Graine `XXXX-XXXX`.
    pub fn graine(&self) -> String {
        self.interne.graine().texte()
    }

    /// Empreinte hexadécimale de l'état courant.
    pub fn empreinte(&self) -> Result<String, JsError> {
        self.interne.empreinte().map(|e| e.hex()).map_err(erreur)
    }

    /// Empreinte du paquet de données.
    #[wasm_bindgen(js_name = empreinteDonnees)]
    pub fn empreinte_donnees(&self) -> String {
        self.interne.donnees().empreinte().hex()
    }

    /// Empreintes par mois (JSON, liste de chaînes hexadécimales).
    pub fn empreintes(&self) -> String {
        self.interne.empreintes_json()
    }

    /// Journal (JSON).
    pub fn journal(&self) -> String {
        self.interne.journal_json()
    }

    /// Sauvegarde binaire.
    pub fn sauver(&self) -> Result<Vec<u8>, JsError> {
        self.interne.sauver().map_err(erreur)
    }

    /// Restaure une sauvegarde (instantané).
    pub fn charger(
        sauvegarde: &[u8],
        menages: &[u8],
        params: &[u8],
        territoires: &[u8],
    ) -> Result<Partie, JsError> {
        let interne =
            f27_api::Partie::charger(sauvegarde, donnees(menages, params, territoires)?).map_err(erreur)?;
        Ok(Partie { interne })
    }

    /// Rejoue une sauvegarde depuis l'état initial en contrôlant les empreintes.
    pub fn rejouer(
        sauvegarde: &[u8],
        menages: &[u8],
        params: &[u8],
        territoires: &[u8],
    ) -> Result<Partie, JsError> {
        let interne =
            f27_api::Partie::rejouer(sauvegarde, donnees(menages, params, territoires)?).map_err(erreur)?;
        Ok(Partie { interne })
    }

    /// Agrégats par territoire (JSON).
    #[wasm_bindgen(js_name = agregatsTerritoires)]
    pub fn agregats_territoires(&self) -> Result<String, JsError> {
        self.interne.agregats_territoires_json().map_err(erreur)
    }

    /// Agrégat national (JSON).
    #[wasm_bindgen(js_name = agregatNational)]
    pub fn agregat_national(&self) -> Result<String, JsError> {
        self.interne.agregat_national_json().map_err(erreur)
    }

    /// Sorties par foyer (JSON en colonnes).
    #[wasm_bindgen(js_name = sortiesFoyers)]
    pub fn sorties_foyers(&self) -> Result<String, JsError> {
        self.interne.sorties_foyers_json().map_err(erreur)
    }
}

/// Graine saisie → forme canonique `XXXX-XXXX`.
#[wasm_bindgen(js_name = normaliserGraine)]
pub fn normaliser_graine(texte: &str) -> Result<String, JsError> {
    Graine::depuis_texte(texte).map(|g| g.texte()).map_err(erreur)
}

/// Entier (< 2^40) → graine `XXXX-XXXX`.
#[wasm_bindgen(js_name = graineTexte)]
pub fn graine_texte(valeur: f64) -> Result<String, JsError> {
    if !(valeur.is_finite() && valeur >= 0.0 && valeur.trunc() == valeur && valeur < 1_099_511_627_776.0) {
        return Err(erreur(ErreurMoteur::GraineInvalide {
            detail: format!("{valeur} n'est pas un entier de 0 à 2^40 − 1"),
        }));
    }
    Graine::depuis_u64(valeur as u64)
        .map(|g| g.texte())
        .map_err(erreur)
}

/// Banc `libm` (JSON `{"sorties": [...], "empreinte": "..."}`).
#[wasm_bindgen(js_name = bancLibm)]
pub fn banc_libm() -> Result<String, JsError> {
    f27_api::banc_libm().vers_json().map_err(erreur)
}

/// Version du moteur.
#[wasm_bindgen(js_name = versionMoteur)]
pub fn version_moteur() -> String {
    f27_api::version_moteur().to_owned()
}
