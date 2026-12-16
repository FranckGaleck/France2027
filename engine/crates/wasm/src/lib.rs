//! Liaison WebAssembly du moteur (ADR 0003, D12 et D13). Aucune logique : conversion de types et
//! d'erreurs seulement. Les erreurs deviennent des `Error` JavaScript dont le message commence par le code
//! stable (`"PAQUET_DIFFERENT: …"`) ; un refus structuré donne `"REFUS: "` suivi du JSON du refus (A4a,
//! point 10). La libération (`free()`) est à la charge du pont.
//!
//! L'accès de test au monde caché (`acces-test`) n'est **jamais** compilé ici (A4a, point 4).

use f27_api::{Commande, ContextePrevision, Donnees, ErreurMoteur, Graine, Horizon, Lot};
use wasm_bindgen::prelude::*;

fn erreur(e: ErreurMoteur) -> JsError {
    JsError::new(&f27_api::message_hote(&e))
}

fn lot(texte: &str) -> Result<Lot, JsError> {
    Lot::depuis_json(texte).map_err(erreur)
}

fn horizon(nom: &str) -> Result<Horizon, JsError> {
    Horizon::depuis_nom(nom).map_err(erreur)
}

/// Découpe les résultats des membres concaténés (`octets`) selon `longueurs`.
fn decouper(octets: &[u8], longueurs: &[u32]) -> Result<Vec<Vec<u8>>, JsError> {
    let mut sortie = Vec::with_capacity(longueurs.len());
    let mut debut = 0usize;
    for &l in longueurs {
        let fin = debut + l as usize;
        let Some(morceau) = octets.get(debut..fin) else {
            return Err(erreur(ErreurMoteur::PrevisionIncoherente {
                detail: "longueurs des résultats incohérentes avec les octets".to_owned(),
            }));
        };
        sortie.push(morceau.to_vec());
        debut = fin;
    }
    if debut != octets.len() {
        return Err(erreur(ErreurMoteur::PrevisionIncoherente {
            detail: "octets de résultats en trop".to_owned(),
        }));
    }
    Ok(sortie)
}

/// Paquet ; `macro.json` (version 2) en 4e fichier facultatif (J1-C1-4) : `undefined` = paquet sans cœur macro.
fn donnees(
    menages: &[u8],
    params: &[u8],
    territoires: &[u8],
    macro_json: Option<Vec<u8>>,
) -> Result<Donnees, JsError> {
    Donnees::depuis_octets_paquet(menages, params, territoires, macro_json.as_deref()).map_err(erreur)
}

/// Partie en cours.
#[wasm_bindgen]
pub struct Partie {
    interne: f27_api::Partie,
}

#[wasm_bindgen]
impl Partie {
    /// `new Partie(menages, params, territoires, graine, macro?)` ; `macro` : octets de `macro.json` v2, facultatifs.
    #[wasm_bindgen(constructor)]
    pub fn new(
        menages: &[u8],
        params: &[u8],
        territoires: &[u8],
        graine: &str,
        macro_json: Option<Vec<u8>>,
    ) -> Result<Partie, JsError> {
        let graine = Graine::depuis_texte(graine).map_err(erreur)?;
        let interne = f27_api::Partie::creer(donnees(menages, params, territoires, macro_json)?, graine)
            .map_err(erreur)?;
        Ok(Partie { interne })
    }

    /// Met en attente une commande JSON (`{"type": "FixerParametreLegal", …}`) ; renvoie son prix (JSON).
    pub fn appliquer(
        &mut self,
        #[wasm_bindgen(js_name = "commandeJson")] commande_json: &str,
    ) -> Result<String, JsError> {
        let c = Commande::depuis_json(commande_json).map_err(erreur)?;
        self.interne.appliquer(c).map(|p| p.vers_json()).map_err(erreur)
    }

    /// Prix complet d'une commande (JSON), sans l'appliquer.
    pub fn prix(
        &self,
        #[wasm_bindgen(js_name = "commandeJson")] commande_json: &str,
    ) -> Result<String, JsError> {
        let c = Commande::depuis_json(commande_json).map_err(erreur)?;
        self.interne.prix(&c).map(|p| p.vers_json()).map_err(erreur)
    }

    /// Prix immédiat (JSON, `complet: false`).
    #[wasm_bindgen(js_name = prixImmediat)]
    pub fn prix_immediat(
        &self,
        #[wasm_bindgen(js_name = "commandeJson")] commande_json: &str,
    ) -> Result<String, JsError> {
        let c = Commande::depuis_json(commande_json).map_err(erreur)?;
        self.interne
            .prix_immediat(&c)
            .map(|p| p.vers_json())
            .map_err(erreur)
    }

    /// Bornes d'un paramètre avec un brouillon (JSON `Bornes`).
    pub fn bornes(
        &self,
        id: &str,
        #[wasm_bindgen(js_name = "brouillonJson")] brouillon_json: &str,
    ) -> Result<String, JsError> {
        self.interne
            .bornes_json(id, &lot(brouillon_json)?)
            .map_err(erreur)
    }

    /// Réponse immédiate à un brouillon (JSON `Immediat`).
    pub fn immediat(&self, #[wasm_bindgen(js_name = "lotJson")] lot_json: &str) -> Result<String, JsError> {
        self.interne.immediat(&lot(lot_json)?).map_err(erreur)
    }

    /// Vue du joueur (JSON `VueJoueur`).
    #[wasm_bindgen(js_name = vueJoueur)]
    pub fn vue_joueur(&self) -> Result<String, JsError> {
        self.interne.vue_joueur().map_err(erreur)
    }

    /// Contexte de prévision (octets postcard), à diffuser aux Workers de prévision.
    #[wasm_bindgen(js_name = contextePrevision)]
    pub fn contexte_prevision(&mut self) -> Result<Vec<u8>, JsError> {
        self.interne.contexte_prevision().map_err(erreur)
    }

    /// Empreinte hexadécimale du contexte de prévision.
    #[wasm_bindgen(js_name = empreinteContexte)]
    pub fn empreinte_contexte(&mut self) -> Result<String, JsError> {
        self.interne.empreinte_contexte().map(|e| e.hex()).map_err(erreur)
    }

    /// Prévisions à préparer, dans l'ordre (JSON `[{"lot": …, "horizon": "Ans3"}, …]`).
    #[wasm_bindgen(js_name = previsionsAPreparer)]
    pub fn previsions_a_preparer(&self) -> String {
        self.interne.previsions_a_preparer_json()
    }

    /// Base de référence indexée (JSON `Lot`, A4b, point 22) ; calcule la prévision de base `Ans3` si besoin.
    #[wasm_bindgen(js_name = baseDeReference)]
    pub fn base_de_reference(&mut self) -> Result<String, JsError> {
        self.interne
            .base_de_reference()
            .map(|l| l.vers_json())
            .map_err(erreur)
    }

    /// Prévision en cache (JSON `Prevision`) ou `undefined`.
    #[wasm_bindgen(js_name = previsionEnCache)]
    pub fn prevision_en_cache(
        &self,
        #[wasm_bindgen(js_name = "lotJson")] lot_json: &str,
        horizon_nom: &str,
    ) -> Result<Option<String>, JsError> {
        self.interne
            .prevision_en_cache(&lot(lot_json)?, horizon(horizon_nom)?)
            .map(|p| p.map(|p| p.vers_json()))
            .map_err(erreur)
    }

    /// Intègre les résultats des membres 1 à M (octets concaténés dans l'ordre de `m`, et leurs longueurs) ;
    /// renvoie la prévision (JSON).
    #[wasm_bindgen(js_name = integrerPrevision)]
    pub fn integrer_prevision(
        &mut self,
        #[wasm_bindgen(js_name = "lotJson")] lot_json: &str,
        horizon_nom: &str,
        octets: &[u8],
        longueurs: &[u32],
    ) -> Result<String, JsError> {
        let membres = decouper(octets, longueurs)?;
        self.interne
            .integrer_prevision(&lot(lot_json)?, horizon(horizon_nom)?, &membres)
            .map(|p| p.vers_json())
            .map_err(erreur)
    }

    /// Prévision séquentielle (repli sans Workers) ; JSON.
    pub fn prevoir(
        &mut self,
        #[wasm_bindgen(js_name = "lotJson")] lot_json: &str,
        horizon_nom: &str,
    ) -> Result<String, JsError> {
        self.interne
            .prevoir(&lot(lot_json)?, horizon(horizon_nom)?)
            .map(|p| p.vers_json())
            .map_err(erreur)
    }

    /// Clôt la partie (`Terminer`) ; renvoie le prix (JSON).
    pub fn terminer(&mut self) -> Result<String, JsError> {
        self.interne.terminer().map(|p| p.vers_json()).map_err(erreur)
    }

    /// Vrai après `Terminer`.
    #[wasm_bindgen(js_name = estTerminee)]
    pub fn est_terminee(&self) -> bool {
        self.interne.est_terminee()
    }

    /// Révélation du monde caché (JSON), après `Terminer` seulement.
    pub fn revelation(&self) -> Result<String, JsError> {
        self.interne.revelation().map_err(erreur)
    }

    /// Écart réel au statu quo (JSON), après `Terminer` seulement.
    #[wasm_bindgen(js_name = ecartReelStatuQuo)]
    pub fn ecart_reel_statu_quo(&self) -> Result<String, JsError> {
        self.interne.ecart_reel_statu_quo().map_err(erreur)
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
        macro_json: Option<Vec<u8>>,
    ) -> Result<Partie, JsError> {
        let interne =
            f27_api::Partie::charger(sauvegarde, donnees(menages, params, territoires, macro_json)?)
                .map_err(erreur)?;
        Ok(Partie { interne })
    }

    /// Rejoue une sauvegarde depuis l'état initial en contrôlant les empreintes.
    pub fn rejouer(
        sauvegarde: &[u8],
        menages: &[u8],
        params: &[u8],
        territoires: &[u8],
        macro_json: Option<Vec<u8>>,
    ) -> Result<Partie, JsError> {
        let interne =
            f27_api::Partie::rejouer(sauvegarde, donnees(menages, params, territoires, macro_json)?)
                .map_err(erreur)?;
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

/// Banc mathématique (JSON `{"sorties": [...], "empreinte": "..."}`), A4a point 7.
#[wasm_bindgen(js_name = bancMath)]
pub fn banc_math() -> Result<String, JsError> {
    f27_api::banc_math().and_then(|b| b.vers_json()).map_err(erreur)
}

/// Prévision d'un membre (Worker de prévision) : contexte (octets), `m` de 1 à M, lot (JSON), horizon ;
/// renvoie les octets du `ResultatMembre`.
#[wasm_bindgen(js_name = prevoirMembre)]
pub fn prevoir_membre(
    contexte: &[u8],
    m: u16,
    lot_json: &str,
    horizon_nom: &str,
) -> Result<Vec<u8>, JsError> {
    let ctx = ContextePrevision::depuis_octets(contexte).map_err(erreur)?;
    f27_api::prevoir_membre(&ctx, m, &lot(lot_json)?, horizon(horizon_nom)?)
        .and_then(|r| r.octets())
        .map_err(erreur)
}

/// Résumé JSON d'un résultat de membre (`{"m", "empreinte_contexte", "empreinte_lot", "horizon"}`).
#[wasm_bindgen(js_name = resumeMembre)]
pub fn resume_membre(octets: &[u8]) -> Result<String, JsError> {
    f27_api::ResultatMembre::depuis_octets(octets)
        .map(|r| r.resume_json())
        .map_err(erreur)
}

/// Version du moteur.
#[wasm_bindgen(js_name = versionMoteur)]
pub fn version_moteur() -> String {
    f27_api::version_moteur().to_owned()
}
