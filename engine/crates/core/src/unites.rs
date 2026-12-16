//! Unités typées (ADR 0003, D7).
//!
//! Chaque grandeur est un `f64` encapsulé, sans champ public, sans `Deref` et sans `Mul<f64>` : une
//! addition d'euros et de taux ne compile pas. Les constructeurs refusent NaN et infinis ; la
//! sérialisation et la désérialisation les refusent aussi (D4), ce qui rattrape une valeur devenue non
//! finie au fil d'un calcul. `valeur()` sert à l'export et aux tests.

use core::cmp::Ordering;
use core::ops::{Add, AddAssign, Div, Mul, Neg, Sub, SubAssign};

use serde::{Deserialize, Deserializer, Serialize, Serializer, de, ser};

use crate::arrondi::Arrondi;
use crate::erreur::ErreurMoteur;

/// Plus grand entier exactement représentable en `f64` : 2^53.
pub const ENTIER_EXACT_MAX: i64 = 1 << 53;

macro_rules! unite {
    ($(#[$doc:meta])* $nom:ident) => {
        $(#[$doc])*
        #[derive(Clone, Copy, Debug, PartialEq, PartialOrd)]
        pub struct $nom(f64);

        impl $nom {
            /// Zéro de l'unité.
            pub const ZERO: $nom = $nom(0.0);

            /// Construit une valeur ; NaN et infinis sont refusés.
            pub fn nouveau(valeur: f64) -> Result<Self, ErreurMoteur> {
                if valeur.is_finite() {
                    Ok($nom(valeur))
                } else {
                    Err(ErreurMoteur::ValeurNonFinie { contexte: concat!("construction de ", stringify!($nom)).to_owned() })
                }
            }

            /// Valeur brute, pour l'export et la sérialisation.
            #[inline]
            pub fn valeur(self) -> f64 {
                self.0
            }

            /// Vrai si la valeur est finie (un calcul peut avoir débordé).
            #[inline]
            pub fn est_fini(self) -> bool {
                self.0.is_finite()
            }

            /// Ordre total IEEE 754, pour des tris déterministes.
            #[inline]
            pub fn total_cmp(&self, autre: &Self) -> Ordering {
                self.0.total_cmp(&autre.0)
            }

            /// Plus petite des deux valeurs.
            #[inline]
            pub fn min(self, autre: Self) -> Self {
                $nom(self.0.min(autre.0))
            }

            /// Plus grande des deux valeurs.
            #[inline]
            pub fn max(self, autre: Self) -> Self {
                $nom(self.0.max(autre.0))
            }
        }

        impl Serialize for $nom {
            fn serialize<S: Serializer>(&self, s: S) -> Result<S::Ok, S::Error> {
                if !self.0.is_finite() {
                    return Err(ser::Error::custom(concat!("valeur non finie dans ", stringify!($nom))));
                }
                s.serialize_f64(self.0)
            }
        }

        impl<'de> Deserialize<'de> for $nom {
            fn deserialize<D: Deserializer<'de>>(d: D) -> Result<Self, D::Error> {
                let v = f64::deserialize(d)?;
                if v.is_finite() {
                    Ok($nom(v))
                } else {
                    Err(de::Error::custom(concat!("valeur non finie dans ", stringify!($nom))))
                }
            }
        }

        impl Add for $nom {
            type Output = $nom;
            #[inline]
            fn add(self, autre: $nom) -> $nom {
                $nom(self.0 + autre.0)
            }
        }

        impl Sub for $nom {
            type Output = $nom;
            #[inline]
            fn sub(self, autre: $nom) -> $nom {
                $nom(self.0 - autre.0)
            }
        }

        impl AddAssign for $nom {
            #[inline]
            fn add_assign(&mut self, autre: $nom) {
                self.0 += autre.0;
            }
        }

        impl SubAssign for $nom {
            #[inline]
            fn sub_assign(&mut self, autre: $nom) {
                self.0 -= autre.0;
            }
        }

        impl Neg for $nom {
            type Output = $nom;
            #[inline]
            fn neg(self) -> $nom {
                $nom(-self.0)
            }
        }
    };
}

unite!(
    /// Euros courants (unité de registre `euros`).
    Euros
);
unite!(
    /// Fraction de 0 à 1 (unité de registre `part`).
    Taux
);
unite!(
    /// Points de pourcentage (unité de registre `points`).
    Points
);
unite!(
    /// Grandeur sans dimension (unités de registre `sans_dimension` et `par_point`).
    Ratio
);
unite!(
    /// Nombre de parts de quotient familial (unité de registre `parts_fiscales`).
    PartsFiscales
);
unite!(
    /// Nombre de personnes (unité de registre `personnes`).
    Personnes
);
unite!(
    /// Poids de sondage : nombre d'unités représentées par une unité synthétique.
    Poids
);
unite!(
    /// Durée en années (unité de registre `annees`).
    Annees
);
unite!(
    /// Durée en mois (unité de registre `mois`) ; distinct de [`Mois`], indice de temps de la partie.
    DureeMois
);
unite!(
    /// Réel d'une colonne de type `reel` du paquet, sans unité déclarée : à typer par la fiche qui l'utilise.
    Reel
);

/// Erreur d'une conversion entière refusée (ADR 0003-A1) : valeur hors du pas de la loi.
fn non_quantifiee(x: f64, quoi: &str) -> ErreurMoteur {
    ErreurMoteur::ValeurHorsDomaine {
        id: quoi.to_owned(),
        valeur: x,
        detail: "valeur non quantifiée au pas de la loi (ADR 0003-A1)".to_owned(),
    }
}

/// Entier `k` tel que `x = k / q` exactement (valeur canonique de l'état).
fn exact(x: f64, q: i64, quoi: &str) -> Result<i64, ErreurMoteur> {
    match crate::arrondi::quantifier(x, q) {
        Some(k) if crate::arrondi::canonique(k, q) == x => Ok(k),
        _ => Err(non_quantifiee(x, quoi)),
    }
}

impl Taux {
    /// Taux en dix-millièmes entiers (ADR 0003-A1) ; refuse une valeur hors du pas de 0,0001.
    pub fn en_dix_milliemes(self) -> Result<i64, ErreurMoteur> {
        exact(self.0, 10_000, "taux en dix-millièmes")
    }
}

impl PartsFiscales {
    /// Parts en quarts de part entiers (ADR 0003-A1) ; refuse une valeur hors du pas de 0,25.
    pub fn en_quarts(self) -> Result<i64, ErreurMoteur> {
        exact(self.0, 4, "parts en quarts")
    }

    /// Parts depuis un nombre entier de quarts de part.
    pub fn depuis_quarts(quarts: i64) -> Result<PartsFiscales, ErreurMoteur> {
        PartsFiscales::nouveau(crate::arrondi::canonique(quarts, 4))
    }
}

impl Euros {
    /// Montant en euros entiers (ADR 0003-A1) ; refuse une valeur non entière ou au-delà de 2^53.
    pub fn en_entier(self) -> Result<i64, ErreurMoteur> {
        exact(self.0, 1, "euros entiers")
    }

    /// Montant entier du paquet de données (D7) ; refusé au-delà de 2^53 en valeur absolue.
    pub fn depuis_entier(montant: i64) -> Result<Euros, ErreurMoteur> {
        if montant.unsigned_abs() > ENTIER_EXACT_MAX as u64 {
            return Err(ErreurMoteur::ValeurHorsDomaine {
                id: "montant entier".to_owned(),
                valeur: montant as f64,
                detail: "au-delà de 2^53 euros en valeur absolue".to_owned(),
            });
        }
        Ok(Euros(montant as f64))
    }

    /// Montant par part de quotient familial.
    #[inline]
    pub fn par_part(self, parts: PartsFiscales) -> Euros {
        Euros(self.0 / parts.0)
    }

    /// Montant multiplié par un nombre de parts.
    #[inline]
    pub fn fois_parts(self, parts: PartsFiscales) -> Euros {
        Euros(self.0 * parts.0)
    }

    /// Montant pondéré : total représenté par une unité synthétique de poids donné.
    #[inline]
    pub fn fois_poids(self, poids: Poids) -> Euros {
        Euros(self.0 * poids.0)
    }

    /// Arrondi légal explicite.
    #[inline]
    pub fn arrondir(self, mode: Arrondi) -> Euros {
        Euros(mode.appliquer(self.0))
    }
}

impl Ratio {
    /// Réel latent depuis un `f64` fini (A4a, point 3) ; refuse NaN et infinis.
    pub fn depuis_reel(x: f64) -> Result<Ratio, ErreurMoteur> {
        Ratio::nouveau(x)
    }
}

impl Mul<Taux> for Euros {
    type Output = Euros;
    #[inline]
    fn mul(self, taux: Taux) -> Euros {
        Euros(self.0 * taux.0)
    }
}

impl Mul<Ratio> for Euros {
    type Output = Euros;
    #[inline]
    fn mul(self, ratio: Ratio) -> Euros {
        Euros(self.0 * ratio.0)
    }
}

impl Div<Euros> for Euros {
    type Output = Ratio;
    #[inline]
    fn div(self, autre: Euros) -> Ratio {
        Ratio(self.0 / autre.0)
    }
}

macro_rules! unite_entiere {
    ($(#[$doc:meta])* $nom:ident) => {
        $(#[$doc])*
        #[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
        #[serde(transparent)]
        pub struct $nom(i64);

        impl $nom {
            /// Zéro de l'unité.
            pub const ZERO: $nom = $nom(0);

            /// Valeur depuis un entier.
            #[inline]
            pub const fn nouveau(valeur: i64) -> $nom {
                $nom(valeur)
            }

            /// Valeur depuis un nombre du registre : refusée si elle n'est pas un entier exact (quantum 1,
            /// A4a point 14) ou si elle dépasse 2^53 en valeur absolue.
            pub fn depuis_registre(x: f64) -> Result<$nom, ErreurMoteur> {
                match crate::arrondi::quantifier(x, 1) {
                    Some(k) if k as f64 == x => Ok($nom(k)),
                    _ => Err(ErreurMoteur::ValeurHorsDomaine {
                        id: concat!("valeur de ", stringify!($nom)).to_owned(),
                        valeur: x,
                        detail: "unité de jeu entière : valeur entière exigée (ADR 0003-A4a, point 14)".to_owned(),
                    }),
                }
            }

            /// Valeur brute.
            #[inline]
            pub const fn valeur(self) -> i64 {
                self.0
            }

            /// Somme contrôlée : `None` en cas de dépassement. Plancher et plafond sont appliqués par l'appelant.
            #[inline]
            pub fn plus(self, autre: $nom) -> Option<$nom> {
                self.0.checked_add(autre.0).map($nom)
            }

            /// Différence contrôlée : `None` en cas de dépassement.
            #[inline]
            pub fn moins(self, autre: $nom) -> Option<$nom> {
                self.0.checked_sub(autre.0).map($nom)
            }
        }
    };
}

unite_entiere!(
    /// Entier du registre (unité `entier`) : comptes, rangs, année et mois civils (A4a, point 14).
    Entier
);
unite_entiere!(
    /// Capital politique (unité `capital_politique`), entier (A4a, point 14).
    CapitalPolitique
);
unite_entiere!(
    /// Capacité administrative (unité `capacite_administrative`), entière (A4a, point 14).
    CapaciteAdministrative
);
unite_entiere!(
    /// Places à l'ordre du jour parlementaire (unité `places_ordre_du_jour`), entières (A4a, point 14).
    PlacesOrdreDuJour
);

/// Indice de mois depuis le début de la partie (0 à la création, D16).
#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
#[serde(transparent)]
pub struct Mois(pub u32);

impl Mois {
    /// Mois suivant.
    #[inline]
    pub fn suivant(self) -> Mois {
        Mois(self.0 + 1)
    }

    /// Indice brut.
    #[inline]
    pub fn valeur(self) -> u32 {
        self.0
    }
}

// ------------------------------------------------------------------------------------------------------
// Ajouts du cœur macro (ADR 0003-A4b, point 11 ; A6, point 3 ; A8, point 7), en fin.

unite!(
    /// Volume en euros de l'année de base du paquet (A4b, point 11).
    EurosVolume
);
unite!(
    /// Indice de prix, égal à 1 au trimestre de base (A4b, point 11).
    IndicePrix
);
unite!(
    /// Euros courants par personne **et par trimestre** (A8, point 7) : salaires moyens par tête.
    EurosParTete
);
unite!(
    /// Tonnes de dioxyde de carbone émises (unité de registre `tonnes_co2`), flux sur la période du champ
    /// qui la porte (A6, point 3).
    TonnesCo2
);
unite!(
    /// Euros courants par tonne de CO2 (unité de registre `euros_par_tonne_co2`, A6, point 3).
    EurosParTonneCo2
);

/// `EurosVolume × IndicePrix → Euros` : valeur d'un volume (A8, point 7).
impl Mul<IndicePrix> for EurosVolume {
    type Output = Euros;
    #[inline]
    fn mul(self, prix: IndicePrix) -> Euros {
        Euros(self.0 * prix.0)
    }
}

/// `Euros / IndicePrix → EurosVolume` : montant déflaté (A8, point 7).
impl Div<IndicePrix> for Euros {
    type Output = EurosVolume;
    #[inline]
    fn div(self, prix: IndicePrix) -> EurosVolume {
        EurosVolume(self.0 / prix.0)
    }
}

/// `EurosParTete × Personnes → Euros` : masse salariale (A8, point 7).
impl Mul<Personnes> for EurosParTete {
    type Output = Euros;
    #[inline]
    fn mul(self, effectif: Personnes) -> Euros {
        Euros(self.0 * effectif.0)
    }
}

/// `Euros / Personnes → EurosParTete` : montant par tête (A8, point 7).
impl Div<Personnes> for Euros {
    type Output = EurosParTete;
    #[inline]
    fn div(self, effectif: Personnes) -> EurosParTete {
        EurosParTete(self.0 / effectif.0)
    }
}

/// `TonnesCo2 × EurosParTonneCo2 → Euros` : seule opération croisée du CO2 (A6, point 3).
impl Mul<EurosParTonneCo2> for TonnesCo2 {
    type Output = Euros;
    #[inline]
    fn mul(self, prix: EurosParTonneCo2) -> Euros {
        Euros(self.0 * prix.0)
    }
}

/// `TonnesCo2 × Ratio → TonnesCo2` (A6, point 3).
impl Mul<Ratio> for TonnesCo2 {
    type Output = TonnesCo2;
    #[inline]
    fn mul(self, r: Ratio) -> TonnesCo2 {
        TonnesCo2(self.0 * r.0)
    }
}

/// `EurosParTonneCo2 × Ratio → EurosParTonneCo2` (moyenne des trois mois, indexation ; A6, point 3).
impl Mul<Ratio> for EurosParTonneCo2 {
    type Output = EurosParTonneCo2;
    #[inline]
    fn mul(self, r: Ratio) -> EurosParTonneCo2 {
        EurosParTonneCo2(self.0 * r.0)
    }
}

impl Taux {
    /// Conversion unique `Taux → Points` (× 100), pour les coefficients exprimés par point (A8, point 7).
    /// C'est une conversion d'unité, pas une constante économique.
    #[inline]
    pub fn en_points(self) -> Points {
        Points(self.0 * 100.0)
    }
}

/// Doctests de non-compilation des opérations croisées interdites (A6, point 6 ; A8, point 7).
///
/// ```compile_fail
/// use f27_core::unites::{IndicePrix, EurosVolume};
/// let _ = IndicePrix::ZERO * EurosVolume::ZERO;
/// ```
///
/// ```compile_fail
/// use f27_core::unites::{EurosParTete, Personnes};
/// let _ = Personnes::ZERO * EurosParTete::ZERO;
/// ```
///
/// ```compile_fail
/// use f27_core::unites::{Euros, EurosVolume};
/// let _ = Euros::ZERO + EurosVolume::ZERO;
/// ```
///
/// ```compile_fail
/// use f27_core::unites::{EurosParTonneCo2, TonnesCo2};
/// let _ = EurosParTonneCo2::ZERO * TonnesCo2::ZERO;
/// ```
///
/// ```compile_fail
/// use f27_core::unites::{Euros, TonnesCo2};
/// let _ = Euros::ZERO + TonnesCo2::ZERO;
/// ```
///
/// ```compile_fail
/// use f27_core::unites::{Euros, TonnesCo2};
/// let _ = Euros::ZERO / TonnesCo2::ZERO;
/// ```
///
/// ```compile_fail
/// use f27_core::unites::{EurosParTonneCo2, TonnesCo2};
/// let _ = TonnesCo2::ZERO / EurosParTonneCo2::ZERO;
/// ```
///
/// ```compile_fail
/// use f27_core::unites::{EurosVolume, IndicePrix};
/// let _ = EurosVolume::ZERO / IndicePrix::ZERO;
/// ```
pub mod operations_interdites {}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn operations_croisees_du_coeur() {
        let v = EurosVolume::nouveau(100.0).unwrap();
        let p = IndicePrix::nouveau(1.02).unwrap();
        assert_eq!((v * p).valeur(), 100.0 * 1.02);
        assert_eq!((Euros::nouveau(102.0).unwrap() / p).valeur(), 102.0 / 1.02);
        let w = EurosParTete::nouveau(11_006.25).unwrap();
        let n = Personnes::nouveau(2.0).unwrap();
        assert_eq!((w * n).valeur(), 22_012.5);
        assert_eq!((Euros::nouveau(22_012.5).unwrap() / n).valeur(), 11_006.25);
        let t = TonnesCo2::nouveau(10.0).unwrap();
        let c = EurosParTonneCo2::nouveau(44.6).unwrap();
        assert_eq!((t * c).valeur(), 446.0);
        assert_eq!((t * Ratio::nouveau(0.5).unwrap()).valeur(), 5.0);
        assert_eq!((c * Ratio::nouveau(2.0).unwrap()).valeur(), 89.2);
        assert_eq!(Taux::nouveau(0.082).unwrap().en_points().valeur(), 0.082 * 100.0);
    }

    #[test]
    fn non_finis_refuses_a_la_construction() {
        let non_fini = |nom: &str| ErreurMoteur::ValeurNonFinie {
            contexte: format!("construction de {nom}"),
        };
        assert_eq!(Euros::nouveau(f64::NAN), Err(non_fini("Euros")));
        assert_eq!(Taux::nouveau(f64::INFINITY), Err(non_fini("Taux")));
        assert_eq!(Poids::nouveau(f64::NEG_INFINITY), Err(non_fini("Poids")));
        assert_eq!(
            Euros::nouveau(-0.0).map(|e| e.valeur().to_bits()),
            Ok((-0.0f64).to_bits())
        );
    }

    #[test]
    fn operations_typees() {
        let revenu = Euros::nouveau(30_000.0).unwrap();
        let taux = Taux::nouveau(0.11).unwrap();
        let parts = PartsFiscales::nouveau(2.0).unwrap();
        assert_eq!((revenu * taux).valeur(), 30_000.0 * 0.11);
        assert_eq!(revenu.par_part(parts).valeur(), 15_000.0);
        assert_eq!(revenu.par_part(parts).fois_parts(parts), revenu);
        assert_eq!((revenu / revenu).valeur(), 1.0);
        assert_eq!((revenu - revenu + revenu).valeur(), 30_000.0);
        assert_eq!(
            Euros::nouveau(10.5)
                .unwrap()
                .arrondir(Arrondi::EuroInferieur)
                .valeur(),
            10.0
        );
    }

    #[test]
    fn conversions_entieres() {
        assert_eq!(Taux::nouveau(0.4525).unwrap().en_dix_milliemes(), Ok(4_525));
        let hors_pas = |id: &str, valeur: f64| ErreurMoteur::ValeurHorsDomaine {
            id: id.to_owned(),
            valeur,
            detail: "valeur non quantifiée au pas de la loi (ADR 0003-A1)".to_owned(),
        };
        assert_eq!(
            Taux::nouveau(0.45251).unwrap().en_dix_milliemes(),
            Err(hors_pas("taux en dix-millièmes", 0.45251))
        );
        assert_eq!(PartsFiscales::nouveau(2.5).unwrap().en_quarts(), Ok(10));
        assert_eq!(
            PartsFiscales::nouveau(2.4).unwrap().en_quarts(),
            Err(hors_pas("parts en quarts", 2.4))
        );
        assert_eq!(PartsFiscales::depuis_quarts(10).unwrap().valeur(), 2.5);
        assert_eq!(Euros::nouveau(-17_065.0).unwrap().en_entier(), Ok(-17_065));
        assert_eq!(
            Euros::nouveau(0.5).unwrap().en_entier(),
            Err(hors_pas("euros entiers", 0.5))
        );
        // Au-delà de 2^53 : refusé par la même règle (pas exactement représentable).
        assert_eq!(
            Euros::nouveau(1e17).unwrap().en_entier(),
            Err(hors_pas("euros entiers", 1e17))
        );
    }

    #[test]
    fn entiers_bornes() {
        assert!(Euros::depuis_entier(ENTIER_EXACT_MAX).is_ok());
        assert!(Euros::depuis_entier(-ENTIER_EXACT_MAX).is_ok());
        let trop_grand = |m: i64| ErreurMoteur::ValeurHorsDomaine {
            id: "montant entier".to_owned(),
            valeur: m as f64,
            detail: "au-delà de 2^53 euros en valeur absolue".to_owned(),
        };
        assert_eq!(
            Euros::depuis_entier(ENTIER_EXACT_MAX + 1),
            Err(trop_grand(ENTIER_EXACT_MAX + 1))
        );
        assert_eq!(Euros::depuis_entier(i64::MIN), Err(trop_grand(i64::MIN)));
    }

    #[test]
    fn unites_entieres() {
        assert_eq!(Entier::depuis_registre(30.0), Ok(Entier::nouveau(30)));
        assert_eq!(Entier::depuis_registre(-2.0).map(Entier::valeur), Ok(-2));
        assert_eq!(
            CapitalPolitique::depuis_registre(0.5).unwrap_err().code(),
            "VALEUR_HORS_DOMAINE"
        );
        assert!(PlacesOrdreDuJour::depuis_registre(f64::NAN).is_err());
        let a = CapitalPolitique::nouveau(10);
        assert_eq!(
            a.moins(CapitalPolitique::nouveau(3)),
            Some(CapitalPolitique::nouveau(7))
        );
        assert_eq!(a.plus(CapitalPolitique::nouveau(i64::MAX)), None);
        assert!(CapitalPolitique::nouveau(2) < a);
        assert_eq!(postcard::to_allocvec(&Entier::nouveau(-1)).unwrap(), vec![1u8]);
    }

    #[test]
    fn serialisation_refuse_les_non_finis() {
        let infini = Euros::nouveau(f64::MAX).unwrap() + Euros::nouveau(f64::MAX).unwrap();
        assert!(!infini.est_fini());
        // Refus par le type (erreur personnalisée de serde), pas par une autre erreur de postcard.
        assert_eq!(
            postcard::to_allocvec(&infini),
            Err(postcard::Error::SerdeSerCustom)
        );
        let octets_nan = postcard::to_allocvec(&f64::NAN).unwrap();
        assert_eq!(
            postcard::from_bytes::<Euros>(&octets_nan),
            Err(postcard::Error::SerdeDeCustom)
        );
        let ok = postcard::to_allocvec(&Euros::nouveau(1.5).unwrap()).unwrap();
        assert_eq!(ok, 1.5f64.to_le_bytes());
    }
}
