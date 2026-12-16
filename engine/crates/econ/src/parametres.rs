//! Paramètres du paquet (ADR 0003, D8) : unités du registre, natures, valeurs typées, tables.

use std::collections::BTreeMap;

use f27_core::unites::{
    Annees, CapaciteAdministrative, CapitalPolitique, DureeMois, Entier, Euros, EurosParTonneCo2,
    PartsFiscales, Personnes, PlacesOrdreDuJour, Points, Ratio, Taux, TonnesCo2,
};
use f27_core::{ErreurMoteur, canonique, quantifier};
use serde::{Deserialize, Serialize};

/// Vocabulaire fermé des unités du registre (D8). Ordre des variantes gelé.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub enum Unite {
    Euros,
    Part,
    Points,
    ParPoint,
    SansDimension,
    PartsFiscales,
    Personnes,
    Annees,
    Mois,
    // Ajouts d'A4a, point 14 (unités de jeu), en fin.
    Entier,
    Booleen,
    CapitalPolitique,
    CapaciteAdministrative,
    PlacesOrdreDuJour,
    // Ajouts d'A6, point 3 (CO2), en fin.
    TonnesCo2,
    EurosParTonneCo2,
}

impl Unite {
    /// Unité depuis son nom dans le registre.
    pub fn depuis_registre(nom: &str) -> Option<Unite> {
        Some(match nom {
            "euros" => Unite::Euros,
            "part" => Unite::Part,
            "points" => Unite::Points,
            "par_point" => Unite::ParPoint,
            "sans_dimension" => Unite::SansDimension,
            "parts_fiscales" => Unite::PartsFiscales,
            "personnes" => Unite::Personnes,
            "annees" => Unite::Annees,
            "mois" => Unite::Mois,
            "entier" => Unite::Entier,
            "booleen" => Unite::Booleen,
            "capital_politique" => Unite::CapitalPolitique,
            "capacite_administrative" => Unite::CapaciteAdministrative,
            "places_ordre_du_jour" => Unite::PlacesOrdreDuJour,
            "tonnes_co2" => Unite::TonnesCo2,
            "euros_par_tonne_co2" => Unite::EurosParTonneCo2,
            _ => return None,
        })
    }

    /// Nom dans le registre.
    pub fn nom(self) -> &'static str {
        match self {
            Unite::Euros => "euros",
            Unite::Part => "part",
            Unite::Points => "points",
            Unite::ParPoint => "par_point",
            Unite::SansDimension => "sans_dimension",
            Unite::PartsFiscales => "parts_fiscales",
            Unite::Personnes => "personnes",
            Unite::Annees => "annees",
            Unite::Mois => "mois",
            Unite::Entier => "entier",
            Unite::Booleen => "booleen",
            Unite::CapitalPolitique => "capital_politique",
            Unite::CapaciteAdministrative => "capacite_administrative",
            Unite::PlacesOrdreDuJour => "places_ordre_du_jour",
            Unite::TonnesCo2 => "tonnes_co2",
            Unite::EurosParTonneCo2 => "euros_par_tonne_co2",
        }
    }
}

/// Nature d'un paramètre (D8). Ordre des variantes gelé.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub enum Nature {
    Monde,
    Legal,
    Jeu,
}

impl Nature {
    /// Nature depuis son nom dans le registre.
    pub fn depuis_registre(nom: &str) -> Option<Nature> {
        Some(match nom {
            "monde" => Nature::Monde,
            "legal" => Nature::Legal,
            "jeu" => Nature::Jeu,
            _ => return None,
        })
    }
}

/// Distribution d'un paramètre du monde caché. Ordre des variantes gelé.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub enum Distribution {
    Triangulaire,
    NormaleTronquee,
    Uniforme,
    Fixe,
}

impl Distribution {
    /// Distribution depuis son nom dans le registre.
    pub fn depuis_registre(nom: &str) -> Option<Distribution> {
        Some(match nom {
            "triangulaire" => Distribution::Triangulaire,
            "normale_tronquee" => Distribution::NormaleTronquee,
            "uniforme" => Distribution::Uniforme,
            "fixe" => Distribution::Fixe,
            _ => return None,
        })
    }
}

/// Statut de vérification d'un paramètre. Ordre des variantes gelé.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub enum Statut {
    Source,
    HypotheseDeJeu,
    AVerifier,
}

impl Statut {
    /// Statut depuis son nom dans le registre.
    pub fn depuis_registre(nom: &str) -> Option<Statut> {
        Some(match nom {
            "source" => Statut::Source,
            "hypothese_de_jeu" => Statut::HypotheseDeJeu,
            "a_verifier" => Statut::AVerifier,
            _ => return None,
        })
    }
}

/// Valeur d'un paramètre, portée par le type de son unité (D7). Ordre des variantes gelé.
#[derive(Clone, Copy, Debug, PartialEq, Serialize, Deserialize)]
pub enum Valeur {
    Euros(Euros),
    Part(Taux),
    Points(Points),
    ParPoint(Ratio),
    SansDimension(Ratio),
    PartsFiscales(PartsFiscales),
    Personnes(Personnes),
    Annees(Annees),
    Mois(DureeMois),
    // Ajouts d'A4a, point 14, en fin.
    Entier(Entier),
    Booleen(bool),
    CapitalPolitique(CapitalPolitique),
    CapaciteAdministrative(CapaciteAdministrative),
    PlacesOrdreDuJour(PlacesOrdreDuJour),
    // Ajouts d'A6, point 3, en fin.
    TonnesCo2(TonnesCo2),
    EurosParTonneCo2(EurosParTonneCo2),
}

impl Valeur {
    /// Valeur typée depuis un nombre exprimé dans l'unité du registre ; NaN et infinis refusés.
    pub fn nouvelle(unite: Unite, x: f64) -> Result<Valeur, ErreurMoteur> {
        Ok(match unite {
            Unite::Euros => Valeur::Euros(Euros::nouveau(x)?),
            Unite::Part => Valeur::Part(Taux::nouveau(x)?),
            Unite::Points => Valeur::Points(Points::nouveau(x)?),
            Unite::ParPoint => Valeur::ParPoint(Ratio::nouveau(x)?),
            Unite::SansDimension => Valeur::SansDimension(Ratio::nouveau(x)?),
            Unite::PartsFiscales => Valeur::PartsFiscales(PartsFiscales::nouveau(x)?),
            Unite::Personnes => Valeur::Personnes(Personnes::nouveau(x)?),
            Unite::Annees => Valeur::Annees(Annees::nouveau(x)?),
            Unite::Mois => Valeur::Mois(DureeMois::nouveau(x)?),
            Unite::Entier => Valeur::Entier(Entier::depuis_registre(x)?),
            Unite::Booleen => Valeur::Booleen(match x {
                0.0 => false,
                1.0 => true,
                _ => {
                    return Err(ErreurMoteur::ValeurHorsDomaine {
                        id: "valeur booléenne".to_owned(),
                        valeur: x,
                        detail: "un booléen vaut 0 ou 1 au registre (ADR 0003-A4a, point 14)".to_owned(),
                    });
                }
            }),
            Unite::CapitalPolitique => Valeur::CapitalPolitique(CapitalPolitique::depuis_registre(x)?),
            Unite::CapaciteAdministrative => {
                Valeur::CapaciteAdministrative(CapaciteAdministrative::depuis_registre(x)?)
            }
            Unite::PlacesOrdreDuJour => Valeur::PlacesOrdreDuJour(PlacesOrdreDuJour::depuis_registre(x)?),
            Unite::TonnesCo2 => Valeur::TonnesCo2(TonnesCo2::nouveau(x)?),
            Unite::EurosParTonneCo2 => Valeur::EurosParTonneCo2(EurosParTonneCo2::nouveau(x)?),
        })
    }

    /// Unité de la valeur.
    pub fn unite(&self) -> Unite {
        match self {
            Valeur::Euros(_) => Unite::Euros,
            Valeur::Part(_) => Unite::Part,
            Valeur::Points(_) => Unite::Points,
            Valeur::ParPoint(_) => Unite::ParPoint,
            Valeur::SansDimension(_) => Unite::SansDimension,
            Valeur::PartsFiscales(_) => Unite::PartsFiscales,
            Valeur::Personnes(_) => Unite::Personnes,
            Valeur::Annees(_) => Unite::Annees,
            Valeur::Mois(_) => Unite::Mois,
            Valeur::Entier(_) => Unite::Entier,
            Valeur::Booleen(_) => Unite::Booleen,
            Valeur::CapitalPolitique(_) => Unite::CapitalPolitique,
            Valeur::CapaciteAdministrative(_) => Unite::CapaciteAdministrative,
            Valeur::PlacesOrdreDuJour(_) => Unite::PlacesOrdreDuJour,
            Valeur::TonnesCo2(_) => Unite::TonnesCo2,
            Valeur::EurosParTonneCo2(_) => Unite::EurosParTonneCo2,
        }
    }

    /// Nombre brut dans l'unité du registre, pour l'export.
    pub fn brute(&self) -> f64 {
        match self {
            Valeur::Euros(v) => v.valeur(),
            Valeur::Part(v) => v.valeur(),
            Valeur::Points(v) => v.valeur(),
            Valeur::ParPoint(v) | Valeur::SansDimension(v) => v.valeur(),
            Valeur::PartsFiscales(v) => v.valeur(),
            Valeur::Personnes(v) => v.valeur(),
            Valeur::Annees(v) => v.valeur(),
            Valeur::Mois(v) => v.valeur(),
            Valeur::Entier(v) => v.valeur() as f64,
            Valeur::Booleen(b) => f64::from(u8::from(*b)),
            Valeur::CapitalPolitique(v) => v.valeur() as f64,
            Valeur::CapaciteAdministrative(v) => v.valeur() as f64,
            Valeur::PlacesOrdreDuJour(v) => v.valeur() as f64,
            Valeur::TonnesCo2(v) => v.valeur(),
            Valeur::EurosParTonneCo2(v) => v.valeur(),
        }
    }
}

/// Pas de la loi d'une unité légale (ADR 0003-A1, point 1) : `x` est accepté s'il est multiple de `1 / q`.
/// `euros` → euros entiers ; `part` → 0,0001 ; `parts_fiscales` → 0,25. Les autres unités n'ont pas de pas.
pub fn quantum(unite: Unite) -> Option<i64> {
    match unite {
        Unite::Euros => Some(1),
        Unite::Part => Some(10_000),
        Unite::PartsFiscales => Some(4),
        // 0,01 €/t (A6, point 3).
        Unite::EurosParTonneCo2 => Some(100),
        _ => None,
    }
}

/// Contrôle de domaine d'une valeur légale, identique à la hausse et à la baisse (neutralité, D10) :
/// valeur finie ; `part` dans [0, 1] ; valeur au pas de la loi (A1). Renvoie la valeur **canonique** `k / q`
/// conservée dans l'état, pour que deux hôtes qui envoient `0.12` et `0.12000000000000001` produisent la
/// même empreinte. La cohérence entre paramètres se contrôle à part, sur la législation projetée.
pub fn verifier_domaine(id: &str, unite: Unite, x: f64) -> Result<f64, ErreurMoteur> {
    if !x.is_finite() {
        return Err(ErreurMoteur::ValeurNonFinie {
            contexte: format!("valeur du paramètre {id}"),
        });
    }
    let hors = |detail: &str| ErreurMoteur::ValeurHorsDomaine {
        id: id.to_owned(),
        valeur: x,
        detail: detail.to_owned(),
    };
    if unite == Unite::Part && !(0.0..=1.0).contains(&x) {
        return Err(hors("une part doit être comprise entre 0 et 1"));
    }
    if unite == Unite::EurosParTonneCo2 && x < 0.0 {
        return Err(hors(
            "un prix du CO2 légal est positif ou nul (ADR 0003-A6, point 3)",
        ));
    }
    match quantum(unite) {
        None => Ok(x),
        Some(q) => match quantifier(x, q) {
            Some(k) => Ok(canonique(k, q)),
            None => Err(hors(match unite {
                Unite::Euros => "montant légal en euros entiers (ADR 0003-A1)",
                Unite::Part => "taux légal multiple de 0,0001, un centième de point (ADR 0003-A1)",
                Unite::EurosParTonneCo2 => "prix du CO2 multiple de 0,01 €/t (ADR 0003-A6, point 3)",
                _ => "nombre de parts multiple de 0,25 (ADR 0003-A1)",
            })),
        },
    }
}

/// Indexation d'un paramètre légal dans la base de référence (ADR 0003-A4b, point 22). Ordre gelé.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub enum Indexation {
    Aucune,
    Prix,
    Smic,
}

impl Indexation {
    /// Indexation depuis son nom dans `params.json`.
    pub fn depuis_nom(nom: &str) -> Option<Indexation> {
        Some(match nom {
            "aucune" => Indexation::Aucune,
            "prix" => Indexation::Prix,
            "smic" => Indexation::Smic,
            _ => return None,
        })
    }
}

/// Paramètre du paquet sous forme canonique (D11) : ce que le moteur lit, sans libellés ni notes.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Parametre {
    pub id: String,
    pub nature: Nature,
    pub distribution: Distribution,
    pub statut: Statut,
    pub millesime: Option<u16>,
    pub centrale: Valeur,
    pub basse: Valeur,
    pub haute: Valeur,
    // Champs d'A4b, points 22 et 23, et d'A6, point 2 (lus à partir de C1-4), en fin.
    /// Question d'étude (paramètres de `P` lus par un mécanisme implémenté).
    pub question_etude: Option<String>,
    /// Variables publiées qui localisent l'apprentissage C2, triées (ordre des octets).
    pub localisation_c2: Vec<String>,
    /// Indexation dans la base de référence (paramètres légaux ; `Aucune` par défaut).
    pub indexation: Indexation,
}

/// Entrée d'une table de paramètres de l'état.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct EntreeParametre {
    pub id: String,
    pub valeur: Valeur,
}

/// Table de paramètres triée par identifiant (`legislation` ou `reglages` de l'état).
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct TableParametres {
    entrees: Vec<EntreeParametre>,
}

fn unite_inattendue(id: &str, attendue: &str, trouvee: Unite) -> ErreurMoteur {
    ErreurMoteur::donnees(
        "params.json",
        format!(
            "le paramètre {id} est en {} alors que le moteur attend {attendue}",
            trouvee.nom()
        ),
    )
}

macro_rules! acces_type {
    ($(#[$doc:meta])* $nom:ident, $type:ty, $($variante:ident)|+, $attendue:literal) => {
        $(#[$doc])*
        pub fn $nom(&self, id: &str) -> Result<$type, ErreurMoteur> {
            match self.valeur(id) {
                $(Some(Valeur::$variante(v)) => Ok(*v),)+
                Some(autre) => Err(unite_inattendue(id, $attendue, autre.unite())),
                None => Err(ErreurMoteur::ParametreInconnu { id: id.to_owned() }),
            }
        }
    };
}

impl TableParametres {
    /// Table depuis des entrées triées par identifiant strictement croissant.
    pub fn nouvelle(entrees: Vec<EntreeParametre>) -> TableParametres {
        assert!(
            entrees.windows(2).all(|w| w[0].id < w[1].id),
            "table de paramètres non triée"
        );
        TableParametres { entrees }
    }

    /// Entrées, dans l'ordre des identifiants.
    pub fn entrees(&self) -> &[EntreeParametre] {
        &self.entrees
    }

    /// Valeur d'un paramètre.
    pub fn valeur(&self, id: &str) -> Option<&Valeur> {
        self.entrees
            .binary_search_by(|e| e.id.as_str().cmp(id))
            .ok()
            .map(|i| &self.entrees[i].valeur)
    }

    acces_type!(
        /// Paramètre en euros.
        euros,
        Euros,
        Euros,
        "euros"
    );
    acces_type!(
        /// Paramètre en part (fraction de 0 à 1).
        taux,
        Taux,
        Part,
        "part"
    );
    acces_type!(
        /// Paramètre en points de pourcentage.
        points,
        Points,
        Points,
        "points"
    );
    acces_type!(
        /// Paramètre sans dimension ou par point.
        ratio,
        Ratio,
        SansDimension | ParPoint,
        "sans_dimension ou par_point"
    );
    acces_type!(
        /// Paramètre en parts fiscales.
        parts_fiscales,
        PartsFiscales,
        PartsFiscales,
        "parts_fiscales"
    );
    acces_type!(
        /// Paramètre en personnes.
        personnes,
        Personnes,
        Personnes,
        "personnes"
    );
    acces_type!(
        /// Paramètre en années.
        annees,
        Annees,
        Annees,
        "annees"
    );
    acces_type!(
        /// Paramètre en mois.
        duree_mois,
        DureeMois,
        Mois,
        "mois"
    );
    acces_type!(
        /// Paramètre entier (A4a, point 14).
        entier,
        Entier,
        Entier,
        "entier"
    );
    acces_type!(
        /// Paramètre en euros par tonne de CO2 (A6, point 3).
        euros_par_tonne_co2,
        EurosParTonneCo2,
        EurosParTonneCo2,
        "euros_par_tonne_co2"
    );
    acces_type!(
        /// Paramètre booléen (A4a, point 14).
        booleen,
        bool,
        Booleen,
        "booleen"
    );

    /// Remplace la valeur d'un paramètre légal existant, dans son unité ; contrôle de domaine compris
    /// (valeur ramenée au pas de la loi, A1).
    pub fn fixer(&mut self, id: &str, x: f64) -> Result<(), ErreurMoteur> {
        let i = self
            .entrees
            .binary_search_by(|e| e.id.as_str().cmp(id))
            .map_err(|_| ErreurMoteur::ParametreInconnu { id: id.to_owned() })?;
        let unite = self.entrees[i].valeur.unite();
        let v = verifier_domaine(id, unite, x)?;
        self.entrees[i].valeur = Valeur::nouvelle(unite, v)?;
        Ok(())
    }

    /// Série indexée `<prefixe><k><suffixe>`, k = 1, 2, … contigus (D8). Un trou est une erreur ; une
    /// série absente donne une liste vide.
    pub fn serie_indexee(&self, prefixe: &str, suffixe: &str) -> Result<Vec<Valeur>, ErreurMoteur> {
        let mut trouves: BTreeMap<u32, Valeur> = BTreeMap::new();
        for e in &self.entrees {
            let Some(milieu) = e.id.strip_prefix(prefixe).and_then(|r| r.strip_suffix(suffixe)) else {
                continue;
            };
            let entier =
                !milieu.is_empty() && milieu.bytes().all(|b| b.is_ascii_digit()) && !milieu.starts_with('0');
            if let (true, Ok(k)) = (entier, milieu.parse::<u32>()) {
                trouves.insert(k, e.valeur);
            }
        }
        for (attendu, k) in (1u32..).zip(trouves.keys()) {
            if *k != attendu {
                return Err(ErreurMoteur::donnees(
                    "params.json",
                    format!("série {prefixe}<k>{suffixe} : indice {attendu} manquant"),
                ));
            }
        }
        Ok(trouves.into_values().collect())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn table() -> TableParametres {
        let e = |id: &str, u: Unite, x: f64| EntreeParametre {
            id: id.to_owned(),
            valeur: Valeur::nouvelle(u, x).unwrap(),
        };
        TableParametres::nouvelle(vec![
            e("a.serie.tranche_1.taux", Unite::Part, 0.0),
            e("a.serie.tranche_2.taux", Unite::Part, 0.1),
            e("a.serie.tranche_3.taux", Unite::Part, 0.3),
            e("a.seuil", Unite::Euros, 1000.0),
            e("b.trou.tranche_1.taux", Unite::Part, 0.1),
            e("b.trou.tranche_3.taux", Unite::Part, 0.2),
        ])
    }

    #[test]
    fn acces_types() {
        let t = table();
        assert_eq!(t.euros("a.seuil").unwrap().valeur(), 1000.0);
        assert_eq!(
            t.euros("a.serie.tranche_1.taux").unwrap_err().code(),
            "DONNEES_INVALIDES"
        );
        assert_eq!(t.taux("x.y").unwrap_err().code(), "PARAMETRE_INCONNU");
    }

    #[test]
    fn series() {
        let t = table();
        let s = t.serie_indexee("a.serie.tranche_", ".taux").unwrap();
        assert_eq!(
            s.iter().map(Valeur::brute).collect::<Vec<_>>(),
            vec![0.0, 0.1, 0.3]
        );
        assert_eq!(
            t.serie_indexee("b.trou.tranche_", ".taux"),
            Err(ErreurMoteur::donnees(
                "params.json",
                "série b.trou.tranche_<k>.taux : indice 2 manquant"
            ))
        );
        assert!(t.serie_indexee("c.absente.", ".taux").unwrap().is_empty());
    }

    #[test]
    fn fixer_symetrique() {
        let mut t = table();
        t.fixer("a.serie.tranche_2.taux", 0.2).unwrap();
        t.fixer("a.serie.tranche_2.taux", 0.05).unwrap();
        assert_eq!(t.taux("a.serie.tranche_2.taux").unwrap().valeur(), 0.05);
        assert_eq!(
            t.fixer("a.serie.tranche_2.taux", 1.01).unwrap_err().code(),
            "VALEUR_HORS_DOMAINE"
        );
        assert_eq!(
            t.fixer("a.serie.tranche_2.taux", -0.01).unwrap_err().code(),
            "VALEUR_HORS_DOMAINE"
        );
        assert_eq!(
            t.fixer("a.seuil", f64::NAN).unwrap_err().code(),
            "VALEUR_NON_FINIE"
        );
        t.fixer("a.seuil", 2000.0).unwrap();
        t.fixer("a.seuil", 500.0).unwrap();
    }

    #[test]
    fn pas_de_la_loi_et_valeur_canonique() {
        let mut t = table();
        t.fixer("a.serie.tranche_2.taux", 0.1 + 0.05).unwrap();
        assert_eq!(
            t.taux("a.serie.tranche_2.taux").unwrap().valeur().to_bits(),
            0.15f64.to_bits()
        );
        for (id, x) in [("a.serie.tranche_2.taux", 0.12345), ("a.seuil", 1000.5)] {
            assert_eq!(t.fixer(id, x).unwrap_err().code(), "VALEUR_HORS_DOMAINE");
        }
        assert_eq!(
            verifier_domaine("p", Unite::PartsFiscales, 0.3)
                .unwrap_err()
                .code(),
            "VALEUR_HORS_DOMAINE"
        );
        assert_eq!(verifier_domaine("p", Unite::PartsFiscales, 0.75), Ok(0.75));
        // CO2 (A6, point 3) : pas de 0,01 €/t, valeur négative refusée, même contrôle dans les deux sens.
        assert_eq!(verifier_domaine("c", Unite::EurosParTonneCo2, 44.6), Ok(44.6));
        assert_eq!(verifier_domaine("c", Unite::EurosParTonneCo2, 0.0), Ok(0.0));
        for x in [44.605, -0.01, -44.6] {
            assert_eq!(
                verifier_domaine("c", Unite::EurosParTonneCo2, x)
                    .unwrap_err()
                    .code(),
                "VALEUR_HORS_DOMAINE"
            );
        }
        assert_eq!(Unite::depuis_registre("tonnes_co2"), Some(Unite::TonnesCo2));
        assert_eq!(Unite::EurosParTonneCo2.nom(), "euros_par_tonne_co2");
        assert_eq!(quantum(Unite::TonnesCo2), None);
        assert_eq!(verifier_domaine("p", Unite::Points, 0.123_456), Ok(0.123_456));
        assert_eq!(
            verifier_domaine("p", Unite::Euros, 1e17).unwrap_err().code(),
            "VALEUR_HORS_DOMAINE"
        );
    }
}
