//! Graine de partie et générateur xoshiro256++ (ADR 0003, D5).

use core::fmt;

use serde::{Deserialize, Deserializer, Serialize, Serializer, de};

use crate::erreur::ErreurMoteur;

/// Plus grande graine admise : 2^40 − 1.
pub const GRAINE_MAX: u64 = (1 << 40) - 1;

/// Alphabet base 32 de Crockford, poids faible à droite.
const ALPHABET: &[u8; 32] = b"0123456789ABCDEFGHJKMNPQRSTVWXYZ";

/// Graine de partie : entier de 40 bits, affiché en 8 symboles Crockford `XXXX-XXXX`.
///
/// Le moteur ne tire jamais sa propre graine : l'hôte la fournit.
#[derive(Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub struct Graine(u64);

impl Graine {
    /// Graine depuis un entier ; refuse les valeurs ≥ 2^40.
    pub fn depuis_u64(valeur: u64) -> Result<Graine, ErreurMoteur> {
        if valeur > GRAINE_MAX {
            return Err(ErreurMoteur::GraineInvalide {
                detail: format!("{valeur} dépasse 2^40 − 1 = {GRAINE_MAX}"),
            });
        }
        Ok(Graine(valeur))
    }

    /// Lecture d'une graine saisie : casse ignorée, espaces et tirets ignorés, `O` lu `0`, `I` et `L`
    /// lus `1` ; `U` et tout autre caractère refusés ; exactement 8 symboles après nettoyage.
    pub fn depuis_texte(texte: &str) -> Result<Graine, ErreurMoteur> {
        let mut valeur: u64 = 0;
        let mut n = 0usize;
        for c in texte.chars() {
            if c == '-' || c.is_whitespace() {
                continue;
            }
            let chiffre = chiffre_crockford(c).ok_or_else(|| ErreurMoteur::GraineInvalide {
                detail: format!("caractère « {c} » hors de l'alphabet base 32 de Crockford"),
            })?;
            n += 1;
            if n > 8 {
                break;
            }
            valeur = valeur * 32 + u64::from(chiffre);
        }
        if n != 8 {
            return Err(ErreurMoteur::GraineInvalide {
                detail: format!("{n} symbole(s) au lieu de 8 dans « {texte} »"),
            });
        }
        Graine::depuis_u64(valeur)
    }

    /// Texte canonique `XXXX-XXXX`, poids fort en tête.
    pub fn texte(&self) -> String {
        let mut s = String::with_capacity(9);
        for i in 0..8 {
            if i == 4 {
                s.push('-');
            }
            let decalage = 5 * (7 - i);
            let chiffre = ((self.0 >> decalage) & 31) as usize;
            s.push(ALPHABET[chiffre] as char);
        }
        s
    }

    /// Valeur entière.
    pub fn valeur(&self) -> u64 {
        self.0
    }
}

fn chiffre_crockford(c: char) -> Option<u8> {
    let c = c.to_ascii_uppercase();
    match c {
        '0'..='9' => Some(c as u8 - b'0'),
        'O' => Some(0),
        'I' | 'L' => Some(1),
        _ => ALPHABET
            .iter()
            .position(|&a| a as char == c && a.is_ascii_uppercase())
            .map(|p| p as u8),
    }
}

impl fmt::Debug for Graine {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "Graine({})", self.texte())
    }
}

impl fmt::Display for Graine {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(&self.texte())
    }
}

impl Serialize for Graine {
    fn serialize<S: Serializer>(&self, s: S) -> Result<S::Ok, S::Error> {
        s.serialize_u64(self.0)
    }
}

impl<'de> Deserialize<'de> for Graine {
    fn deserialize<D: Deserializer<'de>>(d: D) -> Result<Self, D::Error> {
        let v = u64::deserialize(d)?;
        Graine::depuis_u64(v).map_err(de::Error::custom)
    }
}

/// Générateur xoshiro256++ (Blackman et Vigna), seul générateur du moteur.
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct Xoshiro256pp {
    s: [u64; 4],
}

/// 2^-53, exact.
const DEUX_PUISSANCE_MOINS_53: f64 = 1.0 / 9_007_199_254_740_992.0;

impl Xoshiro256pp {
    /// Générateur depuis son état ; l'état nul (point fixe) est refusé.
    pub fn depuis_etat(s: [u64; 4]) -> Xoshiro256pp {
        assert!(s != [0; 4], "état nul interdit pour xoshiro256++");
        Xoshiro256pp { s }
    }

    /// Générateur depuis 32 octets : quatre mots `u64` petit-boutistes.
    pub fn depuis_octets(octets: &[u8; 32]) -> Xoshiro256pp {
        let mut s = [0u64; 4];
        for (i, mot) in s.iter_mut().enumerate() {
            let mut b = [0u8; 8];
            b.copy_from_slice(&octets[8 * i..8 * i + 8]);
            *mot = u64::from_le_bytes(b);
        }
        Xoshiro256pp::depuis_etat(s)
    }

    /// Mot suivant.
    #[inline]
    pub fn suivant_u64(&mut self) -> u64 {
        let s = &mut self.s;
        let resultat = s[0].wrapping_add(s[3]).rotate_left(23).wrapping_add(s[0]);
        let t = s[1] << 17;
        s[2] ^= s[0];
        s[3] ^= s[1];
        s[1] ^= s[2];
        s[0] ^= s[3];
        s[2] ^= t;
        s[3] = s[3].rotate_left(45);
        resultat
    }

    /// Réel uniforme dans [0, 1) : `(x >> 11) × 2^-53`, exact.
    #[inline]
    pub fn reel(&mut self) -> f64 {
        (self.suivant_u64() >> 11) as f64 * DEUX_PUISSANCE_MOINS_53
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn vecteurs_de_la_graine() {
        for (v, t) in [
            (0u64, "0000-0000"),
            (1, "0000-0001"),
            (2027, "0000-01ZB"),
            (GRAINE_MAX, "ZZZZ-ZZZZ"),
        ] {
            let g = Graine::depuis_u64(v).unwrap();
            assert_eq!(g.texte(), t);
            assert_eq!(Graine::depuis_texte(t).unwrap().valeur(), v);
        }
        assert_eq!(Graine::depuis_texte("o000 01zb").unwrap().texte(), "0000-01ZB");
        assert_eq!(Graine::depuis_texte("0000-OOIL").unwrap().valeur(), 32 + 1);
        assert_eq!(Graine::depuis_texte("00000001").unwrap().valeur(), 1);
    }

    #[test]
    fn graines_refusees() {
        for t in [
            "",
            "0000-000",
            "0000-00000",
            "0000-000U",
            "0000-000*",
            "0000-000É",
        ] {
            let e = Graine::depuis_texte(t).unwrap_err();
            assert_eq!(e.code(), "GRAINE_INVALIDE", "{t}");
        }
        assert_eq!(
            Graine::depuis_u64(GRAINE_MAX + 1),
            Err(ErreurMoteur::GraineInvalide {
                detail: format!("{} dépasse 2^40 − 1 = {GRAINE_MAX}", GRAINE_MAX + 1)
            })
        );
        assert_eq!(
            postcard::from_bytes::<Graine>(&postcard::to_allocvec(&(GRAINE_MAX + 1)).unwrap()),
            Err(postcard::Error::SerdeDeCustom)
        );
    }

    #[test]
    fn aller_retour_de_graines() {
        let mut g = Xoshiro256pp::depuis_etat([1, 2, 3, 4]);
        for _ in 0..1000 {
            let v = g.suivant_u64() & GRAINE_MAX;
            let graine = Graine::depuis_u64(v).unwrap();
            assert_eq!(Graine::depuis_texte(&graine.texte()).unwrap(), graine);
            assert_eq!(
                Graine::depuis_texte(&graine.texte().to_lowercase()).unwrap(),
                graine
            );
        }
    }

    #[test]
    fn conforme_a_rand_xoshiro() {
        use rand_xoshiro::Xoshiro256PlusPlus;
        use rand_xoshiro::rand_core::{RngCore, SeedableRng};
        let mut graines = [[0u8; 32]; 3];
        for (k, g) in graines.iter_mut().enumerate() {
            for (i, o) in g.iter_mut().enumerate() {
                *o = (i as u8).wrapping_mul(31).wrapping_add(k as u8 * 7 + 1);
            }
        }
        for g in graines {
            let mut reference = Xoshiro256PlusPlus::from_seed(g);
            let mut nous = Xoshiro256pp::depuis_octets(&g);
            for _ in 0..10_000 {
                assert_eq!(nous.suivant_u64(), reference.next_u64());
            }
        }
    }

    #[test]
    fn vecteur_publie() {
        // Sorties de la référence C de xoshiro256++ pour l'état {1, 2, 3, 4}.
        let mut g = Xoshiro256pp::depuis_etat([1, 2, 3, 4]);
        let attendu = [41943041u64, 58720359, 3588806011781223, 3591011842654386];
        for a in attendu {
            assert_eq!(g.suivant_u64(), a);
        }
    }

    #[test]
    fn reels_dans_l_intervalle() {
        let mut g = Xoshiro256pp::depuis_etat([9, 8, 7, 6]);
        for _ in 0..10_000 {
            let x = g.reel();
            assert!((0.0..1.0).contains(&x));
        }
    }

    #[test]
    #[should_panic(expected = "état nul")]
    fn etat_nul_refuse() {
        let _ = Xoshiro256pp::depuis_etat([0; 4]);
    }
}
