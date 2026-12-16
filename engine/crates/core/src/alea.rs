//! Graine de partie et générateur xoshiro256++ (ADR 0003, D5).

use core::fmt;

use serde::{Deserialize, Deserializer, Serialize, Serializer, de};

use crate::calendrier::TrimestreCivil;
use crate::empreinte::{CONTEXTE_CLE_CONSEILLERS, CONTEXTE_TIRAGE_CONSEILLERS, CONTEXTE_TIRAGE_INDEXE};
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
/// 2^-52, exact.
const DEUX_PUISSANCE_MOINS_52: f64 = 1.0 / 4_503_599_627_370_496.0;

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

    /// Uniforme dans ]0, 1[, jamais 0 ni 1 : `((x >> 12) + 0,5) × 2⁻⁵²`, exact (A4a, point 5, corrigé : voir
    /// [`uniforme_ouverte`]).
    #[inline]
    pub fn uniforme_ouverte(&mut self) -> f64 {
        uniforme_ouverte(self.suivant_u64())
    }

    /// Normale centrée réduite `Φ⁻¹(u)`, une uniforme ouverte par tirage, sans rejet ni Box-Muller.
    #[inline]
    pub fn normale(&mut self) -> f64 {
        // u ∈ ]0, 1[ : phi_inv ne peut pas échouer.
        crate::math::phi_inv(self.uniforme_ouverte()).unwrap_or_else(|_| unreachable!())
    }

    /// Entier uniforme dans `[0, n)` : `(x as u128 × n) >> 64` (A4a, point 5).
    #[inline]
    pub fn entier_borne(&mut self, n: u64) -> u64 {
        entier_borne(self.suivant_u64(), n)
    }
}

/// `((x >> 12) + 0,5) × 2⁻⁵²` : uniforme dans ]0, 1[, exacte (52 bits et une demie tiennent dans les 53 bits
/// de la mantisse).
///
/// Écart à la lettre d'A4a, point 5 (`((x >> 11) + 0,5) × 2⁻⁵³`) : avec 53 bits, `k + 0,5` n'est plus
/// représentable dès `k ≥ 2⁵²` ; l'arrondi au pair donne alors des valeurs non exactes et, pour
/// `k = 2⁵³ − 1`, exactement 1, que `Φ⁻¹` refuse. La forme à 52 bits tient le contrat (« dans ]0, 1[, jamais
/// 0 », exacte).
#[inline]
pub fn uniforme_ouverte(x: u64) -> f64 {
    ((x >> 12) as f64 + 0.5) * DEUX_PUISSANCE_MOINS_52
}

/// `(x as u128 × n) >> 64` : entier dans `[0, n)`.
#[inline]
pub fn entier_borne(x: u64, n: u64) -> u64 {
    ((u128::from(x) * u128::from(n)) >> 64) as u64
}

/// Clé d'un tirage indexé (A4a, point 5). Les variantes ne s'ajoutent qu'en fin ; les identifiants sont des
/// chaînes stables (pas des indices de liste). Sérialisée en postcard dans la dérivation du sous-générateur.
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub enum Cle {
    /// `ε_j` du monde caché (flux `monde`).
    Epsilon { parametre: String },
    /// Chocs réels (flux `chocs`).
    Choc { t: TrimestreCivil, type_choc: String },
    /// Chocs propres au membre m, de même loi que les chocs réels (flux `ensemble`).
    ChocMembre {
        m: u16,
        t: TrimestreCivil,
        type_choc: String,
    },
    /// Permutation et uniformes de l'hypercube latin pour un paramètre (flux `ensemble`).
    Membres { revision: u32, parametre: String },
    /// Bruit d'une estimation provisoire `ê` (flux `estimation`).
    Provisoire {
        variable: String,
        t: TrimestreCivil,
        n: u8,
    },
    /// Bruit de la première publication `y⁽¹⁾` (flux `estimation`).
    Revision { variable: String, t: TrimestreCivil },
    /// Bruit du signal d'une étude (flux `estimation`).
    Etude {
        question: String,
        rang: u32,
        parametre: String,
    },
    /// Réservé à la phase D (décrets, crises ; flux `evenements`).
    Evenement { id: String, mois: u32 },
    /// Essai `k ≥ 1` du tirage conditionné du monde caché (flux `monde`, ADR 0003-A6, point 1).
    EpsilonEssai { essai: u8, parametre: String },
    /// Essai `k ≥ 1` du tirage conditionné d'un membre (flux `ensemble`, conseillers ; A6, point 1).
    MembreEssai {
        revision: u32,
        m: u16,
        essai: u8,
        parametre: String,
    },
}

impl Cle {
    /// Vrai pour les variantes des conseillers (A4b, point 8 ; A6, point 1) : `Membres`, `ChocMembre`,
    /// `Provisoire` et `MembreEssai`.
    /// Elles ne se tirent que par [`tirage_conseillers`] ; toutes les autres, que par [`tirage_indexe`].
    pub fn est_des_conseillers(&self) -> bool {
        matches!(
            self,
            Cle::Membres { .. } | Cle::ChocMembre { .. } | Cle::Provisoire { .. } | Cle::MembreEssai { .. }
        )
    }

    /// Flux propre à une variante des conseillers : `ensemble` pour `Membres` et `ChocMembre`, `estimation`
    /// pour `Provisoire` ; `None` pour les variantes du côté réel.
    fn flux_des_conseillers(&self) -> Option<&'static str> {
        match self {
            Cle::Membres { .. } | Cle::ChocMembre { .. } | Cle::MembreEssai { .. } => {
                Some(crate::flux::ENSEMBLE)
            }
            Cle::Provisoire { .. } => Some(crate::flux::ESTIMATION),
            _ => None,
        }
    }
}

/// Sous-générateur : BLAKE3 en dérivation de clé (contexte donné) sur `secret` ‖ nom du flux en UTF-8 ‖
/// `0x00` ‖ `postcard(cle)` ; les 32 octets donnent l'état du xoshiro256++.
fn sous_generateur(contexte: &str, secret: &[u8], nom_flux: &str, cle: &Cle) -> Xoshiro256pp {
    assert!(
        crate::flux::NOMS.contains(&nom_flux),
        "flux non déclaré : {nom_flux}"
    );
    // Une énumération de chaînes et d'entiers se sérialise toujours.
    let octets = postcard::to_allocvec(cle).unwrap_or_else(|_| unreachable!());
    let mut h = blake3::Hasher::new_derive_key(contexte);
    h.update(secret);
    h.update(nom_flux.as_bytes());
    h.update(&[0u8]);
    h.update(&octets);
    Xoshiro256pp::depuis_octets(h.finalize().as_bytes())
}

/// Sous-générateur d'un tirage indexé **du côté réel** : BLAKE3 en dérivation de clé (contexte
/// « france2027 2026-12 tirage indexe ») sur `graine.to_le_bytes()` ‖ nom du flux en UTF-8 ‖ `0x00` ‖
/// `postcard(cle)` ; les 32 octets donnent l'état du xoshiro256++. Pour une clé, l'appelant consomme les
/// valeurs dans un ordre fixé. Le nom de flux doit figurer dans `flux::NOMS`.
///
/// Réservé au côté réel et à la création de l'état (A4b, point 8) : `Epsilon`, `Choc`, `Revision`, `Etude`
/// (et `Evenement`). Une clé des conseillers (`Membres`, `ChocMembre`, `Provisoire`) est refusée : elle se
/// tire par [`tirage_conseillers`].
pub fn tirage_indexe(graine: Graine, nom_flux: &str, cle: &Cle) -> Xoshiro256pp {
    assert!(
        !cle.est_des_conseillers(),
        "clé des conseillers tirée avec la graine : {cle:?} (A4b, point 8)"
    );
    sous_generateur(
        CONTEXTE_TIRAGE_INDEXE,
        &graine.valeur().to_le_bytes(),
        nom_flux,
        cle,
    )
}

/// Clé dérivée des conseillers (A4b, point 8) : BLAKE3 en dérivation de clé, contexte
/// « france2027 2026-12 cle conseillers », sur `graine.to_le_bytes()`. Fonction à sens unique : la clé ne
/// permet de recalculer ni la graine, ni le monde caché (`Epsilon`), ni les chocs réels (`Choc`). C'est la
/// seule part de la graine que voient les conseillers (`ContextePrevision`).
#[derive(Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Serialize, Deserialize)]
pub struct CleConseillers([u8; 32]);

impl CleConseillers {
    /// Dérive la clé de la graine. Seul `f27-api` l'appelle (création de l'état, contexte de prévision).
    pub fn depuis_graine(graine: Graine) -> CleConseillers {
        let mut h = blake3::Hasher::new_derive_key(CONTEXTE_CLE_CONSEILLERS);
        h.update(&graine.valeur().to_le_bytes());
        CleConseillers(*h.finalize().as_bytes())
    }

    /// Clé depuis ses 32 octets (décodage, tests). Sans lien avec une graine, elle n'en révèle aucune.
    pub fn depuis_octets(octets: [u8; 32]) -> CleConseillers {
        CleConseillers(octets)
    }

    /// Octets de la clé.
    pub fn octets(&self) -> &[u8; 32] {
        &self.0
    }
}

impl fmt::Debug for CleConseillers {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "CleConseillers({})", crate::Empreinte(self.0).hex())
    }
}

/// Sous-générateur d'un tirage indexé **des conseillers** (A4b, point 8) : même construction que
/// [`tirage_indexe`], avec le contexte « france2027 2026-12 tirage indexe conseillers » et les 32 octets de la
/// clé à la place de la graine. N'accepte que `Membres` et `ChocMembre` sur le flux `ensemble`, et
/// `Provisoire` sur le flux `estimation`.
pub fn tirage_conseillers(cle_conseillers: &CleConseillers, nom_flux: &str, cle: &Cle) -> Xoshiro256pp {
    assert!(
        cle.flux_des_conseillers() == Some(nom_flux),
        "tirage des conseillers refusé : clé {cle:?} sur le flux {nom_flux} (A4b, point 8)"
    );
    sous_generateur(CONTEXTE_TIRAGE_CONSEILLERS, &cle_conseillers.0, nom_flux, cle)
}

#[cfg(test)]
mod tests {
    /// Vecteurs figés des clés d'essai (A6, point 6).
    const VECTEUR_EPSILON_ESSAI: u64 = 3_548_474_542_182_503_879;
    const VECTEUR_MEMBRE_ESSAI: u64 = 5_343_005_384_709_780_797;
    const VECTEUR_CHOC: u64 = 2_130_058_551_308_901_734;
    const VECTEUR_CHOC_MEMBRE: u64 = 14_703_672_052_990_600_097;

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
    fn uniformes_ouvertes_et_entiers_bornes() {
        assert_eq!(uniforme_ouverte(0), 0.5 * DEUX_PUISSANCE_MOINS_52);
        assert!(uniforme_ouverte(0) > 0.0);
        assert_eq!(uniforme_ouverte(u64::MAX), 1.0 - 0.5 * DEUX_PUISSANCE_MOINS_52);
        assert!(uniforme_ouverte(u64::MAX) < 1.0);
        assert_eq!(entier_borne(0, 30), 0);
        assert_eq!(entier_borne(u64::MAX, 30), 29);
        assert_eq!(entier_borne(1 << 63, 30), 15);
    }

    #[test]
    fn cle_postcard_figee() {
        // Vecteurs de test : la disposition de `Cle` est gelée (A4a, points 5 et 15).
        let t = TrimestreCivil {
            annee: 2027,
            trimestre: 3,
        };
        let cas: [(Cle, &[u8]); 4] = [
            (
                Cle::Epsilon {
                    parametre: "a.b".into(),
                },
                &[0, 3, b'a', b'.', b'b'],
            ),
            (
                Cle::ChocMembre {
                    m: 1,
                    t,
                    type_choc: "x".into(),
                },
                &[2, 1, 0xEB, 0x0F, 3, 1, b'x'],
            ),
            (
                Cle::Provisoire {
                    variable: "v".into(),
                    t,
                    n: 2,
                },
                &[4, 1, b'v', 0xEB, 0x0F, 3, 2],
            ),
            (
                Cle::Evenement {
                    id: "".into(),
                    mois: 300,
                },
                &[7, 0, 0xAC, 0x02],
            ),
        ];
        for (c, attendu) in cas {
            assert_eq!(postcard::to_allocvec(&c).unwrap(), attendu, "{c:?}");
        }
        // Variantes d'A6, point 1, en fin : indices 8 et 9 ; les précédentes sont inchangées.
        let essais: [(Cle, &[u8]); 2] = [
            (
                Cle::EpsilonEssai {
                    essai: 3,
                    parametre: "a.b".into(),
                },
                &[8, 3, 3, b'a', b'.', b'b'],
            ),
            (
                Cle::MembreEssai {
                    revision: 300,
                    m: 2,
                    essai: 63,
                    parametre: "x".into(),
                },
                &[9, 0xAC, 0x02, 2, 63, 1, b'x'],
            ),
        ];
        for (c, attendu) in essais {
            assert_eq!(postcard::to_allocvec(&c).unwrap(), attendu, "{c:?}");
        }
    }

    #[test]
    fn vecteurs_des_essais() {
        // Premiers tirages figés des clés d'essai (A6, point 6) : graine 2027, flux `monde` et `ensemble`.
        let g = Graine::depuis_u64(2027).unwrap();
        let e = tirage_indexe(
            g,
            crate::flux::MONDE,
            &Cle::EpsilonEssai {
                essai: 1,
                parametre: "travail.cout.elasticite_emploi_bas_salaires".into(),
            },
        )
        .suivant_u64();
        let k = CleConseillers::depuis_graine(g);
        let m = tirage_conseillers(
            &k,
            crate::flux::ENSEMBLE,
            &Cle::MembreEssai {
                revision: 0,
                m: 1,
                essai: 1,
                parametre: "travail.cout.elasticite_emploi_bas_salaires".into(),
            },
        )
        .suivant_u64();
        assert_eq!((e, m), (VECTEUR_EPSILON_ESSAI, VECTEUR_MEMBRE_ESSAI));
        assert!(
            !Cle::EpsilonEssai {
                essai: 1,
                parametre: "a".into()
            }
            .est_des_conseillers()
        );
    }

    #[test]
    fn vecteurs_des_chocs() {
        // Premiers tirages figés des clés de chocs du cœur (A4b, point 16) : graine 2027, chocs réels (flux
        // `chocs`) et chocs du membre 1 (flux `ensemble`, clé des conseillers), 2027T2, choc de demande.
        let g = Graine::depuis_u64(2027).unwrap();
        let t = crate::calendrier::TrimestreCivil {
            annee: 2027,
            trimestre: 2,
        };
        let reel = tirage_indexe(
            g,
            crate::flux::CHOCS,
            &Cle::Choc {
                t,
                type_choc: "macro.demande".into(),
            },
        )
        .suivant_u64();
        let k = CleConseillers::depuis_graine(g);
        let membre = tirage_conseillers(
            &k,
            crate::flux::ENSEMBLE,
            &Cle::ChocMembre {
                m: 1,
                t,
                type_choc: "macro.demande".into(),
            },
        )
        .suivant_u64();
        assert_eq!((reel, membre), (VECTEUR_CHOC, VECTEUR_CHOC_MEMBRE));
        assert!(
            Cle::ChocMembre {
                m: 1,
                t,
                type_choc: "x".into()
            }
            .est_des_conseillers()
        );
    }

    #[test]
    fn tirages_indexes_independants() {
        let g = Graine::depuis_u64(2027).unwrap();
        let cle = Cle::Etude {
            question: "q".into(),
            rang: 1,
            parametre: "a.b".into(),
        };
        let a = tirage_indexe(g, crate::flux::ESTIMATION, &cle).suivant_u64();
        // Même clé : même tirage, quel que soit ce qui a été tiré avant.
        let _ = tirage_indexe(
            g,
            crate::flux::ESTIMATION,
            &Cle::Etude {
                question: "q".into(),
                rang: 2,
                parametre: "a.b".into(),
            },
        );
        assert_eq!(tirage_indexe(g, crate::flux::ESTIMATION, &cle).suivant_u64(), a);
        // Autre flux, autre graine, autre clé : autres tirages.
        assert_ne!(tirage_indexe(g, crate::flux::ENSEMBLE, &cle).suivant_u64(), a);
        assert_ne!(
            tirage_indexe(Graine::depuis_u64(2028).unwrap(), crate::flux::ESTIMATION, &cle).suivant_u64(),
            a
        );
        let autre = Cle::Etude {
            question: "q".into(),
            rang: 2,
            parametre: "a.b".into(),
        };
        assert_ne!(tirage_indexe(g, crate::flux::ESTIMATION, &autre).suivant_u64(), a);
        // Le séparateur 0x00 distingue (flux « ab », clé …) de (flux « a », clé « b… »).
        let n = tirage_indexe(g, crate::flux::ESTIMATION, &cle).normale();
        assert!(n.is_finite());
    }

    #[test]
    fn cle_conseillers_derivee() {
        // Vecteur figé de la dérivation (A4b, point 8) : BLAKE3 en dérivation de clé, contexte
        // « france2027 2026-12 cle conseillers », sur les 8 octets petit-boutistes de la graine.
        let k = CleConseillers::depuis_graine(Graine::depuis_u64(2027).unwrap());
        assert_eq!(crate::Empreinte(*k.octets()).hex(), CLE_2027);
        assert_eq!(format!("{k:?}"), format!("CleConseillers({CLE_2027})"));
        // Une graine, une clé ; deux graines, deux clés ; la clé n'est pas la graine.
        assert_eq!(
            k,
            CleConseillers::depuis_graine(Graine::depuis_u64(2027).unwrap())
        );
        assert_ne!(
            k,
            CleConseillers::depuis_graine(Graine::depuis_u64(2028).unwrap())
        );
        assert_ne!(&k.octets()[..8], &2027u64.to_le_bytes());
        // Postcard : 32 octets bruts, sans préfixe.
        assert_eq!(postcard::to_allocvec(&k).unwrap(), k.octets().to_vec());
    }

    const CLE_2027: &str = "e130042a14244df7e663624b81daa5f63f0438da1ff0c54c502533b9c55f6fed";

    #[test]
    fn tirages_des_conseillers() {
        let k = CleConseillers::depuis_graine(Graine::depuis_u64(2027).unwrap());
        let t = TrimestreCivil {
            annee: 2027,
            trimestre: 3,
        };
        let membres = Cle::Membres {
            revision: 0,
            parametre: "a.b".into(),
        };
        let choc = Cle::ChocMembre {
            m: 1,
            t,
            type_choc: "x".into(),
        };
        let provisoire = Cle::Provisoire {
            variable: "v".into(),
            t,
            n: 1,
        };
        let a = tirage_conseillers(&k, crate::flux::ENSEMBLE, &membres).suivant_u64();
        assert_eq!(
            tirage_conseillers(&k, crate::flux::ENSEMBLE, &membres).suivant_u64(),
            a
        );
        assert_ne!(
            tirage_conseillers(&k, crate::flux::ENSEMBLE, &choc).suivant_u64(),
            a
        );
        assert_ne!(
            tirage_conseillers(&k, crate::flux::ESTIMATION, &provisoire).suivant_u64(),
            a
        );
        let autre = CleConseillers::depuis_graine(Graine::depuis_u64(2028).unwrap());
        assert_ne!(
            tirage_conseillers(&autre, crate::flux::ENSEMBLE, &membres).suivant_u64(),
            a
        );
        // Partage exact des variantes entre les deux côtés.
        let reel = [
            Cle::Epsilon {
                parametre: "a".into(),
            },
            Cle::Choc {
                t,
                type_choc: "x".into(),
            },
            Cle::Revision {
                variable: "v".into(),
                t,
            },
            Cle::Etude {
                question: "q".into(),
                rang: 1,
                parametre: "a".into(),
            },
            Cle::Evenement {
                id: "e".into(),
                mois: 1,
            },
        ];
        assert!(reel.iter().all(|c| !c.est_des_conseillers()));
        assert!([membres, choc, provisoire].iter().all(Cle::est_des_conseillers));
    }

    #[test]
    #[should_panic(expected = "clé des conseillers tirée avec la graine")]
    fn tirage_indexe_refuse_les_cles_des_conseillers() {
        let _ = tirage_indexe(
            Graine::depuis_u64(1).unwrap(),
            crate::flux::ENSEMBLE,
            &Cle::Membres {
                revision: 0,
                parametre: "a".into(),
            },
        );
    }

    #[test]
    #[should_panic(expected = "tirage des conseillers refusé")]
    fn tirage_conseillers_refuse_le_monde_cache() {
        let k = CleConseillers::depuis_graine(Graine::depuis_u64(1).unwrap());
        let _ = tirage_conseillers(
            &k,
            crate::flux::MONDE,
            &Cle::Epsilon {
                parametre: "a".into(),
            },
        );
    }

    #[test]
    #[should_panic(expected = "tirage des conseillers refusé")]
    fn tirage_conseillers_refuse_un_autre_flux() {
        let k = CleConseillers::depuis_graine(Graine::depuis_u64(1).unwrap());
        let _ = tirage_conseillers(
            &k,
            crate::flux::ESTIMATION,
            &Cle::Membres {
                revision: 0,
                parametre: "a".into(),
            },
        );
    }

    #[test]
    #[should_panic(expected = "flux non déclaré")]
    fn tirage_indexe_flux_inconnu() {
        let _ = tirage_indexe(
            Graine::depuis_u64(1).unwrap(),
            "inconnu",
            &Cle::Epsilon {
                parametre: "a".into(),
            },
        );
    }

    #[test]
    #[should_panic(expected = "état nul")]
    fn etat_nul_refuse() {
        let _ = Xoshiro256pp::depuis_etat([0; 4]);
    }
}
