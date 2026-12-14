//! Empreinte d'état et sérialisation canonique (ADR 0003, D4).
//!
//! Empreinte = BLAKE3 en mode dérivation de clé sur les octets postcard d'une valeur. postcard 1.x a un
//! format de fil spécifié (varints, longueurs en préfixe, champs dans l'ordre de déclaration, flottants par
//! leurs bits IEEE 754 petit-boutistes). On ne hache jamais d'octets compressés.

use core::fmt;

use serde::de::DeserializeOwned;
use serde::{Deserialize, Serialize};

use crate::erreur::ErreurMoteur;

/// Contexte BLAKE3 de l'empreinte de l'état.
pub const CONTEXTE_ETAT: &str = "france2027 2026-12 empreinte etat";
/// Contexte BLAKE3 de la dérivation des flux.
pub const CONTEXTE_FLUX: &str = "france2027 2026-12 flux xoshiro256++";
/// Contexte BLAKE3 de l'empreinte du paquet de données.
pub const CONTEXTE_PAQUET: &str = "france2027 2026-12 paquet";
/// Contexte BLAKE3 de l'empreinte du banc `libm`.
pub const CONTEXTE_BANC_LIBM: &str = "france2027 2026-12 banc libm";
/// Contexte BLAKE3 des tirages indexés (A4a, point 5).
pub const CONTEXTE_TIRAGE_INDEXE: &str = "france2027 2026-12 tirage indexe";
/// Contexte BLAKE3 de l'empreinte du banc mathématique (A4a, point 7).
pub const CONTEXTE_BANC_MATH: &str = "france2027 2026-12 banc math";
/// Contexte BLAKE3 de l'empreinte d'un lot canonique (A4a, point 10).
pub const CONTEXTE_LOT: &str = "france2027 2026-12 lot";
/// Contexte BLAKE3 de l'empreinte du contexte de prévision (A4a, point 9).
pub const CONTEXTE_PREVISION: &str = "france2027 2026-12 contexte prevision";
/// Contexte BLAKE3 du prix d'une commande, comparé au rejeu (A4a, point 15).
pub const CONTEXTE_PRIX: &str = "france2027 2026-12 prix";
/// Contexte BLAKE3 de la clé dérivée des conseillers (A4b, point 8).
pub const CONTEXTE_CLE_CONSEILLERS: &str = "france2027 2026-12 cle conseillers";
/// Contexte BLAKE3 des tirages indexés des conseillers (A4b, point 8).
pub const CONTEXTE_TIRAGE_CONSEILLERS: &str = "france2027 2026-12 tirage indexe conseillers";

/// Empreinte BLAKE3 de 32 octets, affichée en 64 caractères hexadécimaux minuscules.
#[derive(Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Serialize, Deserialize)]
pub struct Empreinte(pub [u8; 32]);

impl Empreinte {
    /// Hexadécimal minuscule.
    pub fn hex(&self) -> String {
        const H: &[u8; 16] = b"0123456789abcdef";
        let mut s = String::with_capacity(64);
        for o in self.0 {
            s.push(H[(o >> 4) as usize] as char);
            s.push(H[(o & 15) as usize] as char);
        }
        s
    }

    /// Lecture de 64 caractères hexadécimaux (casse indifférente).
    pub fn depuis_hex(texte: &str) -> Option<Empreinte> {
        let b = texte.as_bytes();
        if b.len() != 64 {
            return None;
        }
        let mut o = [0u8; 32];
        for (i, x) in o.iter_mut().enumerate() {
            let fort = (b[2 * i] as char).to_digit(16)?;
            let faible = (b[2 * i + 1] as char).to_digit(16)?;
            *x = (fort * 16 + faible) as u8;
        }
        Some(Empreinte(o))
    }

    /// Octets bruts.
    pub fn octets(&self) -> &[u8; 32] {
        &self.0
    }
}

impl fmt::Debug for Empreinte {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "Empreinte({})", self.hex())
    }
}

impl fmt::Display for Empreinte {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(&self.hex())
    }
}

/// Octets postcard d'une valeur ; une valeur non finie fait échouer la sérialisation.
pub fn octets_canoniques<T: Serialize + ?Sized>(valeur: &T) -> Result<Vec<u8>, ErreurMoteur> {
    postcard::to_allocvec(valeur).map_err(|e| match e {
        postcard::Error::SerdeSerCustom => ErreurMoteur::ValeurNonFinie {
            contexte: "sérialisation canonique".to_owned(),
        },
        autre => ErreurMoteur::sauvegarde(format!("sérialisation postcard : {autre}")),
    })
}

/// Décodage postcard strict : tous les octets doivent être consommés.
pub fn depuis_octets_canoniques<T: DeserializeOwned>(octets: &[u8]) -> Result<T, ErreurMoteur> {
    let (valeur, reste) = postcard::take_from_bytes::<T>(octets).map_err(|e| match e {
        postcard::Error::SerdeDeCustom => {
            ErreurMoteur::sauvegarde("valeur refusée au décodage (non finie ou hors domaine)")
        }
        autre => ErreurMoteur::sauvegarde(format!("décodage postcard : {autre}")),
    })?;
    if !reste.is_empty() {
        return Err(ErreurMoteur::sauvegarde(format!(
            "{} octet(s) en trop après le corps",
            reste.len()
        )));
    }
    Ok(valeur)
}

/// BLAKE3 en dérivation de clé sur des octets.
pub fn empreinte_octets(contexte: &str, octets: &[u8]) -> Empreinte {
    let mut h = blake3::Hasher::new_derive_key(contexte);
    h.update(octets);
    Empreinte(*h.finalize().as_bytes())
}

/// Empreinte d'une valeur : BLAKE3 (contexte donné) de ses octets postcard.
pub fn empreinte_de<T: Serialize + ?Sized>(contexte: &str, valeur: &T) -> Result<Empreinte, ErreurMoteur> {
    Ok(empreinte_octets(contexte, &octets_canoniques(valeur)?))
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::unites::Euros;

    #[test]
    fn hex_aller_retour() {
        let e = empreinte_octets(CONTEXTE_ETAT, b"abc");
        assert_eq!(e.hex().len(), 64);
        assert_eq!(Empreinte::depuis_hex(&e.hex()), Some(e));
        assert_eq!(Empreinte::depuis_hex(&e.hex().to_uppercase()), Some(e));
        assert_eq!(Empreinte::depuis_hex("zz"), None);
    }

    #[test]
    fn contextes_separes() {
        assert_ne!(
            empreinte_octets(CONTEXTE_ETAT, b"x"),
            empreinte_octets(CONTEXTE_PAQUET, b"x")
        );
    }

    #[test]
    fn non_fini_refuse() {
        let infini = Euros::nouveau(f64::MAX).unwrap() + Euros::nouveau(f64::MAX).unwrap();
        let e = empreinte_de(CONTEXTE_ETAT, &vec![Euros::ZERO, infini]).unwrap_err();
        assert_eq!(e.code(), "VALEUR_NON_FINIE");
    }

    #[test]
    fn decodage_strict() {
        let o = octets_canoniques(&(1u32, 2u32)).unwrap();
        assert_eq!(depuis_octets_canoniques::<(u32, u32)>(&o).unwrap(), (1, 2));
        let mut plus = o.clone();
        plus.push(0);
        assert_eq!(
            depuis_octets_canoniques::<(u32, u32)>(&plus),
            Err(ErreurMoteur::sauvegarde("1 octet(s) en trop après le corps"))
        );
        // Corps tronqué : erreur de décodage, distincte d'une valeur refusée par son type.
        let e = depuis_octets_canoniques::<(u32, u32)>(&o[..1]).unwrap_err();
        assert_eq!(e.code(), "SAUVEGARDE_INVALIDE");
        assert!(e.to_string().contains("décodage postcard"), "{e}");
    }
}
