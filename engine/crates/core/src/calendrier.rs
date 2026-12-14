//! Calendrier de la partie (ADR 0003-A4a, point 1) : entiers seulement.
//!
//! `Etat.mois = k` compte les mois simulés ; le pas `k → k + 1` simule le **mois de jeu** `k + 1`, et le mois
//! de jeu 1 est le mois de départ. L'état d'indice `k` est donc le début du mois de jeu `k + 1`. La date de
//! départ vient des paramètres de jeu `jeu.calendrier.depart_annee` et `jeu.calendrier.depart_mois`.

use serde::{Deserialize, Serialize};

use crate::erreur::ErreurMoteur;

/// Indice de l'état où s'ouvre le bilan d'étape (fin de la première année ; A4a, points 1 et 13).
pub const INDICE_BILAN: u32 = 12;
/// Indice de l'état où s'arrête une partie du J1 (A4a, point 1).
pub const INDICE_FIN: u32 = 36;
/// Année de départ admise : de 2000 à 2100 (A4a, point 1).
pub const ANNEE_MIN: u16 = 2000;
/// Année de départ admise : de 2000 à 2100 (A4a, point 1).
pub const ANNEE_MAX: u16 = 2100;

/// Mois civil.
#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
pub struct MoisCivil {
    pub annee: u16,
    /// 1 à 12.
    pub mois: u8,
}

/// Trimestre civil (janvier à mars = 1).
#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
pub struct TrimestreCivil {
    pub annee: u16,
    /// 1 à 4.
    pub trimestre: u8,
}

impl MoisCivil {
    /// Mois civil contrôlé : mois de 1 à 12, année de 2000 à 2100.
    pub fn nouveau(annee: i64, mois: i64) -> Result<MoisCivil, ErreurMoteur> {
        if !(1..=12).contains(&mois) || !(i64::from(ANNEE_MIN)..=i64::from(ANNEE_MAX)).contains(&annee) {
            return Err(ErreurMoteur::donnees(
                "params.json",
                format!(
                    "date de départ {annee}-{mois} hors domaine (mois de 1 à 12, année de {ANNEE_MIN} à {ANNEE_MAX})"
                ),
            ));
        }
        Ok(MoisCivil {
            annee: annee as u16,
            mois: mois as u8,
        })
    }

    /// Rang absolu du mois (`12 × année + mois − 1`), pour l'arithmétique des dates.
    fn rang(self) -> u32 {
        12 * u32::from(self.annee) + u32::from(self.mois) - 1
    }

    fn depuis_rang(rang: u32) -> MoisCivil {
        MoisCivil {
            annee: (rang / 12) as u16,
            mois: (rang % 12 + 1) as u8,
        }
    }

    /// Mois civil `n` mois plus tard.
    pub fn plus(self, n: u32) -> MoisCivil {
        MoisCivil::depuis_rang(self.rang() + n)
    }
}

impl TrimestreCivil {
    /// Trimestre suivant.
    pub fn suivant(self) -> TrimestreCivil {
        if self.trimestre == 4 {
            TrimestreCivil {
                annee: self.annee + 1,
                trimestre: 1,
            }
        } else {
            TrimestreCivil {
                annee: self.annee,
                trimestre: self.trimestre + 1,
            }
        }
    }

    /// Trimestre précédent.
    pub fn precedent(self) -> TrimestreCivil {
        if self.trimestre == 1 {
            TrimestreCivil {
                annee: self.annee - 1,
                trimestre: 4,
            }
        } else {
            TrimestreCivil {
                annee: self.annee,
                trimestre: self.trimestre - 1,
            }
        }
    }
}

/// Mois civil du mois de jeu `numero` (1 = mois de départ). `numero = 0` désigne le mois qui précède le départ.
pub fn mois_civil(depart: MoisCivil, numero_mois_de_jeu: u32) -> MoisCivil {
    if numero_mois_de_jeu == 0 {
        return MoisCivil::depuis_rang(depart.rang() - 1);
    }
    depart.plus(numero_mois_de_jeu - 1)
}

/// Trimestre civil d'un mois.
pub fn trimestre_de(m: MoisCivil) -> TrimestreCivil {
    TrimestreCivil {
        annee: m.annee,
        trimestre: (m.mois - 1) / 3 + 1,
    }
}

/// Rang du mois dans son trimestre : 1, 2 ou 3.
pub fn rang_dans_trimestre(m: MoisCivil) -> u8 {
    (m.mois - 1) % 3 + 1
}

/// Mois de résultats : premier mois de chaque trimestre civil (janvier, avril, juillet, octobre). Règle du
/// calendrier, pas un paramètre (A4a, point 1).
pub fn est_mois_de_resultats(m: MoisCivil) -> bool {
    rang_dans_trimestre(m) == 1
}

/// Calendrier de la partie (section 6 de `Etat`).
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct Calendrier {
    pub depart: MoisCivil,
}

impl Calendrier {
    /// Mois civil simulé par le pas `indice → indice + 1`, c'est-à-dire le mois de jeu `indice + 1`, affiché
    /// à l'indice `indice`.
    pub fn mois_de_l_indice(&self, indice: u32) -> MoisCivil {
        mois_civil(self.depart, indice + 1)
    }

    /// Trimestre civil du mois de jeu `indice + 1`.
    pub fn trimestre_de_l_indice(&self, indice: u32) -> TrimestreCivil {
        trimestre_de(self.mois_de_l_indice(indice))
    }

    /// Trimestre de départ (celui du mois de jeu 1).
    pub fn trimestre_de_depart(&self) -> TrimestreCivil {
        trimestre_de(self.depart)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn juin_2027() -> MoisCivil {
        MoisCivil::nouveau(2027, 6).unwrap()
    }

    #[test]
    fn domaine_de_la_date_de_depart() {
        assert!(MoisCivil::nouveau(2027, 6).is_ok());
        for (a, m) in [(2027, 0), (2027, 13), (1999, 6), (2101, 6), (-1, 6)] {
            assert_eq!(MoisCivil::nouveau(a, m).unwrap_err().code(), "DONNEES_INVALIDES");
        }
        assert!(MoisCivil::nouveau(2000, 1).is_ok());
        assert!(MoisCivil::nouveau(2100, 12).is_ok());
    }

    #[test]
    fn mois_de_jeu_depuis_juin_2027() {
        let d = juin_2027();
        let c = Calendrier { depart: d };
        // Indice 0 : début de juin 2027 (mois de jeu 1).
        assert_eq!(c.mois_de_l_indice(0), d);
        // Indice 1 : juillet 2027, premier mois de résultats de la partie.
        assert_eq!(c.mois_de_l_indice(1), MoisCivil { annee: 2027, mois: 7 });
        assert!(est_mois_de_resultats(c.mois_de_l_indice(1)));
        // Indice 12 : début de juin 2028 (bilan d'étape) ; indice 36 : juin 2030.
        assert_eq!(
            c.mois_de_l_indice(INDICE_BILAN),
            MoisCivil { annee: 2028, mois: 6 }
        );
        assert_eq!(c.mois_de_l_indice(INDICE_FIN), MoisCivil { annee: 2030, mois: 6 });
        // Indice 7 : janvier 2028.
        assert_eq!(c.mois_de_l_indice(7), MoisCivil { annee: 2028, mois: 1 });
        assert_eq!(mois_civil(d, 0), MoisCivil { annee: 2027, mois: 5 });
        assert_eq!(
            mois_civil(MoisCivil { annee: 2027, mois: 1 }, 0),
            MoisCivil {
                annee: 2026,
                mois: 12
            }
        );
    }

    #[test]
    fn trimestres() {
        let d = juin_2027();
        assert_eq!(
            trimestre_de(d),
            TrimestreCivil {
                annee: 2027,
                trimestre: 2
            }
        );
        assert_eq!(rang_dans_trimestre(d), 3);
        assert_eq!(rang_dans_trimestre(MoisCivil { annee: 2027, mois: 4 }), 1);
        assert_eq!(
            rang_dans_trimestre(MoisCivil {
                annee: 2027,
                mois: 11
            }),
            2
        );
        let t4 = TrimestreCivil {
            annee: 2027,
            trimestre: 4,
        };
        assert_eq!(
            t4.suivant(),
            TrimestreCivil {
                annee: 2028,
                trimestre: 1
            }
        );
        assert_eq!(t4.suivant().precedent(), t4);
        let mois_resultats: Vec<u8> = (1..=12)
            .filter(|m| {
                est_mois_de_resultats(MoisCivil {
                    annee: 2027,
                    mois: *m,
                })
            })
            .collect();
        assert_eq!(mois_resultats, vec![1, 4, 7, 10]);
    }
}
