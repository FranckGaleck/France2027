//! Fonction de transition (ADR 0003, D10) : `état suivant = f(état, commandes, paramètres, graine)`.

use f27_core::unites::Mois;
use f27_core::{ErreurMoteur, FluxAleatoires, Graine};

use crate::commande::Commande;
use crate::donnees::Donnees;
use crate::etat::{Etat, Sorties};
use crate::fis001;
use crate::parametres::{EntreeParametre, Nature, TableParametres};

/// État au mois 0 : législation et monde pris à leur valeur centrale (le tirage du monde caché arrive au
/// J1), population copiée du paquet, flux dérivés de la graine, sorties du mois 0 calculées.
pub fn etat_initial(donnees: &Donnees, graine: Graine) -> Result<Etat, ErreurMoteur> {
    let mut legislation = Vec::new();
    let mut monde = Vec::new();
    for p in donnees.parametres() {
        let e = EntreeParametre {
            id: p.id.clone(),
            valeur: p.centrale,
        };
        match p.nature {
            Nature::Legal => legislation.push(e),
            Nature::Monde | Nature::Jeu => monde.push(e),
        }
    }
    let mut etat = Etat {
        mois: Mois(0),
        graine,
        flux: FluxAleatoires::depuis_graine(graine),
        legislation: TableParametres::nouvelle(legislation),
        monde: TableParametres::nouvelle(monde),
        population: donnees.population().clone(),
        sorties: Sorties::default(),
    };
    etat.sorties = calculer_sorties(&etat, donnees)?;
    Ok(etat)
}

/// Pas mensuel, pur : applique les commandes dans l'ordre (la dernière l'emporte pour un même
/// identifiant), incrémente le mois, recalcule les sorties avec la législation courante.
pub fn pas_mensuel(etat: &Etat, commandes: &[Commande], donnees: &Donnees) -> Result<Etat, ErreurMoteur> {
    let mut suivant = etat.clone();
    for c in commandes {
        c.valider(&suivant.legislation, &suivant.monde)?;
        c.appliquer_a(&mut suivant.legislation)?;
    }
    // `Partie::appliquer` a déjà refusé toute commande incohérente (législation projetée, A1) ; ce contrôle
    // protège les appels directs de cette fonction publique.
    verifier_legislation(&suivant.legislation)?;
    suivant.mois = suivant.mois.suivant();
    suivant.sorties = calculer_sorties(&suivant, donnees)?;
    Ok(suivant)
}

/// Cohérence de la législation entre paramètres (ADR 0003-A1, point 4) : contraintes de chaque mécanisme
/// (FIS-001 au J0). Erreur : `ValeurHorsDomaine`.
pub fn verifier_legislation(legislation: &TableParametres) -> Result<(), ErreurMoteur> {
    fis001::legislation(legislation).map(|_| ())
}

/// Sorties des mécanismes pour l'état courant, avec sa législation : FIS-001 (droits simples de l'IR).
pub fn calculer_sorties(etat: &Etat, donnees: &Donnees) -> Result<Sorties, ErreurMoteur> {
    let legislation = fis001::legislation(&etat.legislation)?;
    let foyers = fis001::foyers(&etat.population, donnees.territoires())
        .map_err(|d| ErreurMoteur::donnees("menages.json", d))?;
    fis001::sorties(&foyers, &legislation)
}
