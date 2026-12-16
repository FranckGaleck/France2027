//! `EtatMacro` (MAC-001, section « `EtatMacro` » ; ADR 0003-A4b, point 12, et A8, point 2) : stocks et retards,
//! tous publiés ou déduits de grandeurs publiées, de la législation publique et de paramètres `fixe`. Aucune
//! grandeur qui dépend de `θ` ou d'un choc non publié n'y entre (`A`, `e`, `Y^{m*}`, `N*`, `W*`, `c^TRA`).
//!
//! Convention des listes de retards : du plus ancien au plus récent ; le dernier élément est `t − 1` vu du
//! trimestre suivant (c'est-à-dire le trimestre de l'état lui-même).

use f27_core::calendrier::TrimestreCivil;
use f27_core::unites::{Euros, EurosParTete, EurosVolume, IndicePrix, Personnes, Ratio, Taux};
use serde::{Deserialize, Serialize};

/// Les quatre secteurs de la matrice des flux (MAC-001, section 9). Ordre gelé.
#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
pub enum Secteur {
    Menages,
    Entreprises,
    Administrations,
    ResteDuMonde,
}

impl Secteur {
    /// Les quatre secteurs, dans l'ordre de la matrice.
    pub const TOUS: [Secteur; 4] = [
        Secteur::Menages,
        Secteur::Entreprises,
        Secteur::Administrations,
        Secteur::ResteDuMonde,
    ];

    /// Rang du secteur dans [`Secteur::TOUS`].
    pub fn rang(self) -> usize {
        self as usize
    }
}

/// État macroéconomique à la fin d'un trimestre (champ `economie.etat` réel, `publications.etat_publie_depart`,
/// état de départ de chaque membre). Champs ajoutés en fin seulement.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct EtatMacro {
    /// Trimestre de l'état (le dernier trimestre calculé).
    pub trimestre: TrimestreCivil,
    /// PIB en volume, `t − 3` à `t`.
    pub pib_volume: [EurosVolume; 4],
    /// PIB en valeur, `t − 3` à `t`.
    pub pib_valeur: [Euros; 4],
    pub consommation: EurosVolume,
    pub investissement_menages: EurosVolume,
    pub investissement_entreprises: EurosVolume,
    pub exportations: EurosVolume,
    pub importations: EurosVolume,
    /// Prix hors taxes, `t − 3` à `t`.
    pub prix_hors_taxes: [IndicePrix; 4],
    /// Prix à la consommation, `t − 3` à `t`.
    pub prix_consommation: [IndicePrix; 4],
    pub prix_etrangers: IndicePrix,
    /// Salaire brut moyen par tête des branches marchandes, `t − 1` et `t` (euros par trimestre).
    pub salaire_moyen: [EurosParTete; 2],
    /// Taux de chômage au sens du BIT, `t − 1` et `t`.
    pub chomage_taux: [Taux; 2],
    pub emploi_salarie_marchand: Personnes,
    pub emploi_non_salarie: Personnes,
    /// Emploi public, `t − 1` et `t`.
    pub emploi_public: [Personnes; 2],
    /// Population active, `t − 1` et `t`.
    pub population_active: [Personnes; 2],
    pub achats_publics_volume: EurosVolume,
    pub investissement_public_volume: EurosVolume,
    /// `Σ_s θ_s YD_{s,t}` (euros du trimestre).
    pub revenu_disponible_pondere: Euros,
    /// `ℓ_{k,t}` de TRA-001, une valeur par tranche (logarithmes, sans dimension).
    pub log_taux_employeur_tranches: Vec<Ratio>,
    /// Excédent brut d'exploitation avant IS du trimestre (S11, S12, S14A).
    pub excedent_brut_exploitation: Euros,
    /// Patrimoine financier net des quatre secteurs, dans l'ordre de [`Secteur::TOUS`].
    pub patrimoine_financier_net: [Euros; 4],
    // Champs de FIN-001 (fournisseur « non branché » au J1-C1, voir `finances`).
    /// Dette des administrations au sens de Maastricht, fin de trimestre.
    pub dette_apu: Euros,
    /// Capacité de financement des administrations, `t − 3` à `t`.
    pub solde_apu: [Euros; 4],
    /// Écart OAT-Bund à 10 ans, moyenne du trimestre.
    pub prime_de_risque: Taux,
}

impl EtatMacro {
    /// Dernier élément d'une liste de retards.
    pub fn dernier<T: Copy, const N: usize>(x: &[T; N]) -> T {
        x[N - 1]
    }

    /// Décale une liste de retards d'un trimestre et y range la valeur de `t`.
    pub fn pousser<T: Copy, const N: usize>(x: &[T; N], v: T) -> [T; N] {
        let mut s = *x;
        s.rotate_left(1);
        s[N - 1] = v;
        s
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Aveuglement de l'état (ADR 0003-A8, point 1) : la déstructuration est exhaustive, tout champ ajouté à
    /// `EtatMacro` casse ce test et doit être relu ; aucun champ ne porte `A`, `e`, `Y^{m*}`, `N*`, `W*` ou
    /// `c^TRA`.
    #[test]
    fn etat_sans_grandeur_latente() {
        #[allow(dead_code)]
        fn exhaustif(e: &EtatMacro) {
            let EtatMacro {
                trimestre: _,
                pib_volume: _,
                pib_valeur: _,
                consommation: _,
                investissement_menages: _,
                investissement_entreprises: _,
                exportations: _,
                importations: _,
                prix_hors_taxes: _,
                prix_consommation: _,
                prix_etrangers: _,
                salaire_moyen: _,
                chomage_taux: _,
                emploi_salarie_marchand: _,
                emploi_non_salarie: _,
                emploi_public: _,
                population_active: _,
                achats_publics_volume: _,
                investissement_public_volume: _,
                revenu_disponible_pondere: _,
                log_taux_employeur_tranches: _,
                excedent_brut_exploitation: _,
                patrimoine_financier_net: _,
                dette_apu: _,
                solde_apu: _,
                prime_de_risque: _,
            } = e;
        }
        // Liste des champs, tenue à côté de la déstructuration exhaustive ci-dessus.
        let liste = [
            "trimestre",
            "pib_volume",
            "pib_valeur",
            "consommation",
            "investissement_menages",
            "investissement_entreprises",
            "exportations",
            "importations",
            "prix_hors_taxes",
            "prix_consommation",
            "prix_etrangers",
            "salaire_moyen",
            "chomage_taux",
            "emploi_salarie_marchand",
            "emploi_non_salarie",
            "emploi_public",
            "population_active",
            "achats_publics_volume",
            "investissement_public_volume",
            "revenu_disponible_pondere",
            "log_taux_employeur_tranches",
            "excedent_brut_exploitation",
            "patrimoine_financier_net",
            "dette_apu",
            "solde_apu",
            "prime_de_risque",
        ];
        let interdits = [
            "productivite",
            "ecart_production",
            "potentiel",
            "cible",
            "cout_travail",
            "ln_a",
        ];
        assert_eq!(liste.len(), 26);
        for nom in liste {
            assert!(!interdits.iter().any(|i| nom.contains(i)), "{nom}");
        }
    }
}
