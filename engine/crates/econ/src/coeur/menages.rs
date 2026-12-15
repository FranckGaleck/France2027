//! Lien entre le cœur et la population du paquet (MAC-001, section 4) : parts `ω^sal_s`, `ω^pen_s`, `ω^aut_s`
//! de chaque segment et impôts directs `T^dir_{s,t}` évalués par FIS-001 sur la population, revenus indexés.
//! Sommes dans l'ordre des foyers (D7).

use f27_core::ErreurMoteur;
use f27_core::arrondi::Arrondi;
use f27_core::somme::somme_ordonnee;
use f27_macros::mecanisme;

use super::finances::{ImpotsDirects, IndicesRevenu};
use crate::fis001::{self, Foyer};
use crate::microsimulation;
use crate::parametres::TableParametres;
use crate::population::{DonneesColonne, Population};
use crate::territoire::Territoire;

/// Colonne du segment de chaque foyer (`menages.json`).
pub const COLONNE_SEGMENT: &str = "segment";

/// Foyers de FIS-001, poids et segment de chaque foyer.
#[derive(Clone, Debug, PartialEq)]
pub struct PopulationCoeur {
    pub foyers: Vec<Foyer>,
    pub poids: Vec<f64>,
    pub segment: Vec<usize>,
    /// Identifiants des segments, dans l'ordre de la liste `valeurs` de la colonne.
    pub segments: Vec<String>,
}

impl PopulationCoeur {
    /// Lit la population : foyers de FIS-001 contrôlés, colonne `segment` sans `null`.
    pub fn depuis(pop: &Population, territoires: &[Territoire]) -> Result<PopulationCoeur, String> {
        let foyers = microsimulation::foyers(pop, territoires)?;
        let (segments, indices) = match pop.colonne(COLONNE_SEGMENT) {
            Some(DonneesColonne::Code { valeurs, indices }) => (valeurs.clone(), indices),
            Some(_) => return Err(format!("colonne {COLONNE_SEGMENT} : type code attendu")),
            None => return Err(format!("colonne {COLONNE_SEGMENT} absente")),
        };
        let segment = indices
            .iter()
            .enumerate()
            .map(|(i, x)| {
                x.map(usize::from)
                    .ok_or_else(|| format!("colonne {COLONNE_SEGMENT} : null au foyer {}", pop.foyers.id[i]))
            })
            .collect::<Result<Vec<_>, _>>()?;
        let poids = (0..pop.nb_foyers())
            .map(|i| pop.poids_du_foyer(i).valeur())
            .collect();
        Ok(PopulationCoeur {
            foyers,
            poids,
            segment,
            segments,
        })
    }

    /// `ω^sal_s`, `ω^pen_s`, `ω^aut_s` : part pondérée du segment dans les salaires, pensions et autres revenus
    /// nets déclarés de la population. Un total nul donne des parts nulles.
    #[mecanisme("MAC-001")]
    pub fn parts_revenus(&self) -> Vec<[f64; 3]> {
        let n = self.segments.len();
        let mut par_segment = vec![[0.0f64; 3]; n];
        let mut total = [0.0f64; 3];
        for (i, f) in self.foyers.iter().enumerate() {
            let w = self.poids[i];
            let v = [
                (f.salaires[0] + f.salaires[1]) as f64,
                (f.pensions[0] + f.pensions[1]) as f64,
                f.autres_revenus_nets as f64,
            ];
            for j in 0..3 {
                par_segment[self.segment[i]][j] += w * v[j];
                total[j] += w * v[j];
            }
        }
        par_segment
            .iter()
            .map(|s| core::array::from_fn(|j| if total[j] > 0.0 { s[j] / total[j] } else { 0.0 }))
            .collect()
    }
}

fn indexer(x: i64, indice: f64) -> i64 {
    Arrondi::EuroLePlusProche.appliquer(x as f64 * indice) as i64
}

/// `T^dir_{s,t}` : IR (droits simples de FIS-001) de chaque segment, revenus de la population multipliés par les
/// indices du trimestre (salaires par `W_t / W_{t0}`, autres montants par `P^c_t / P^c_{t0}`), arrondis à l'euro
/// le plus proche ; montant annuel pondéré, divisé par 4.
impl ImpotsDirects for PopulationCoeur {
    #[mecanisme("MAC-001")]
    fn par_segment(&self, legislation: &TableParametres, i: IndicesRevenu) -> Result<Vec<f64>, ErreurMoteur> {
        let l = microsimulation::legislation(legislation)?;
        let mut par_segment: Vec<Vec<f64>> = vec![Vec::new(); self.segments.len()];
        let unite = i.salaires == 1.0 && i.autres == 1.0;
        for (k, f) in self.foyers.iter().enumerate() {
            let ir = if unite {
                fis001::liquider(f, &l).ir_droits_simples
            } else {
                let g = Foyer {
                    salaires: f.salaires.map(|x| indexer(x, i.salaires)),
                    pensions: f.pensions.map(|x| indexer(x, i.autres)),
                    autres_revenus_nets: indexer(f.autres_revenus_nets, i.autres),
                    charges_deductibles: indexer(f.charges_deductibles, i.autres),
                    complement_rfr: indexer(f.complement_rfr, i.autres),
                    ..*f
                };
                fis001::liquider(&g, &l).ir_droits_simples
            };
            par_segment[self.segment[k]].push(self.poids[k] * ir as f64 / 4.0);
        }
        Ok(par_segment.into_iter().map(somme_ordonnee).collect())
    }
}
