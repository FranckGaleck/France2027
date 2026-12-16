//! Enveloppe de sauvegarde (ADR 0003, D9).
//!
//! ```text
//! octets 0 à 7   magique  "F2027SAV"
//! octets 8 et 9  version_format  u16 petit-boutiste (1 au J0, 2 depuis A4a)
//! octets 10…     zlib (miniz_oxide, niveau 6) de postcard(CorpsSauvegarde)
//! ```
//!
//! Avant la bêta, aucune migration (A4a, point 15) : une sauvegarde d'une autre version est refusée par
//! `VersionIncompatible`, sans décompression ni panique.

use f27_core::empreinte::{depuis_octets_canoniques, octets_canoniques};
use f27_core::unites::Mois;
use f27_core::{Empreinte, ErreurMoteur};
use serde::{Deserialize, Serialize};

use crate::commande::CommandeValidee;
use crate::etat::Etat;

/// Magique des sauvegardes.
pub const MAGIQUE: &[u8; 8] = b"F2027SAV";
/// Version de format écrite par ce moteur : 2 (`Etat` v2 et journal de `CommandeValidee`, A4a points 3 et 15).
pub const VERSION_FORMAT: u16 = 2;
/// Niveau de compression zlib.
const NIVEAU_ZLIB: u8 = 6;
/// Taille décompressée maximale acceptée (protection contre une sauvegarde malveillante).
const TAILLE_MAX: usize = 256 * 1024 * 1024;

/// Corps de sauvegarde, version 2 (à l'écriture, par référence).
#[derive(Serialize)]
pub(crate) struct CorpsRef<'a> {
    pub version_moteur: &'a str,
    pub empreinte_donnees: Empreinte,
    pub graine: u64,
    pub mois: u32,
    pub empreinte_etat: Empreinte,
    pub instantane: &'a Etat,
    pub journal: &'a [(Mois, CommandeValidee)],
    pub empreintes: &'a [Empreinte],
}

/// Corps de sauvegarde, version 2 (à la lecture). Mêmes champs, même ordre que [`CorpsRef`].
#[derive(Deserialize)]
pub(crate) struct Corps {
    #[allow(dead_code)]
    pub version_moteur: String,
    pub empreinte_donnees: Empreinte,
    pub graine: u64,
    pub mois: u32,
    pub empreinte_etat: Empreinte,
    pub instantane: Etat,
    pub journal: Vec<(Mois, CommandeValidee)>,
    pub empreintes: Vec<Empreinte>,
}

/// Enveloppe : magique, version, corps postcard compressé.
pub(crate) fn ecrire(corps: &CorpsRef<'_>) -> Result<Vec<u8>, ErreurMoteur> {
    let brut = octets_canoniques(corps)?;
    let compresse = miniz_oxide::deflate::compress_to_vec_zlib(&brut, NIVEAU_ZLIB);
    let mut sortie = Vec::with_capacity(10 + compresse.len());
    sortie.extend_from_slice(MAGIQUE);
    sortie.extend_from_slice(&VERSION_FORMAT.to_le_bytes());
    sortie.extend_from_slice(&compresse);
    Ok(sortie)
}

/// Lecture : magique et version d'abord (aiguillage vers la migration), puis décompression et décodage,
/// puis contrôles de cohérence du corps.
pub(crate) fn lire(octets: &[u8]) -> Result<Corps, ErreurMoteur> {
    if octets.len() < 10 || &octets[..8] != MAGIQUE {
        return Err(ErreurMoteur::sauvegarde("magique F2027SAV absente"));
    }
    let version = u16::from_le_bytes([octets[8], octets[9]]);
    let corps = match version {
        VERSION_FORMAT => {
            let brut = miniz_oxide::inflate::decompress_to_vec_zlib_with_limit(&octets[10..], TAILLE_MAX)
                .map_err(|e| ErreurMoteur::sauvegarde(format!("décompression zlib : {:?}", e.status)))?;
            depuis_octets_canoniques::<Corps>(&brut)?
        }
        autre => {
            return Err(ErreurMoteur::VersionIncompatible {
                trouvee: autre,
                attendue: VERSION_FORMAT,
            });
        }
    };
    verifier(&corps)?;
    Ok(corps)
}

fn verifier(c: &Corps) -> Result<(), ErreurMoteur> {
    if c.empreintes.len() != c.mois as usize + 1 {
        return Err(ErreurMoteur::sauvegarde(
            "nombre d'empreintes différent de mois + 1",
        ));
    }
    if c.empreintes.last() != Some(&c.empreinte_etat) {
        return Err(ErreurMoteur::sauvegarde(
            "dernière empreinte différente de l'empreinte de l'état",
        ));
    }
    if c.instantane.mois != Mois(c.mois) || c.instantane.graine.valeur() != c.graine {
        return Err(ErreurMoteur::sauvegarde(
            "mois ou graine de l'instantané incohérents",
        ));
    }
    if !c.journal.windows(2).all(|w| w[0].0 <= w[1].0) || c.journal.last().is_some_and(|j| j.0 > Mois(c.mois))
    {
        return Err(ErreurMoteur::sauvegarde(
            "journal non trié ou daté après le mois courant",
        ));
    }
    Ok(())
}
