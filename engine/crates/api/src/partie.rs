//! Façade `Partie` (ADR 0003, D12) : la seule instance vit dans le Web Worker ou dans l'appelant Python.

use f27_core::unites::Mois;
use f27_core::{Empreinte, ErreurMoteur, Graine};

use crate::agregats::{self, AgregatNational, AgregatTerritoire, SortiesFoyers};
use crate::commande::Commande;
use crate::donnees::Donnees;
use crate::etat::{Etat, empreinte_etat};
use crate::moteur::{etat_initial, pas_mensuel};
use crate::sauvegarde::{self, CorpsRef};
use crate::version_moteur;

/// Partie en cours : données, état, commandes en attente, journal depuis le début, empreintes par mois.
#[derive(Clone, Debug)]
pub struct Partie {
    donnees: Donnees,
    etat: Etat,
    en_attente: Vec<Commande>,
    journal: Vec<(Mois, Commande)>,
    empreintes: Vec<Empreinte>,
}

impl Partie {
    /// Nouvelle partie au mois 0.
    pub fn creer(donnees: Donnees, graine: Graine) -> Result<Partie, ErreurMoteur> {
        let etat = etat_initial(&donnees, graine)?;
        let empreinte = empreinte_etat(&etat)?;
        Ok(Partie {
            donnees,
            etat,
            en_attente: Vec::new(),
            journal: Vec::new(),
            empreintes: vec![empreinte],
        })
    }

    /// Valide la commande (domaine, pas de la loi, cohérence de la législation projetée), la met en attente pour le prochain pas et l'inscrit au journal avec le mois
    /// courant. Une commande refusée n'entre pas au journal. L'empreinte ne change qu'au pas.
    pub fn appliquer(&mut self, commande: Commande) -> Result<(), ErreurMoteur> {
        commande.valider_projetee(&self.etat.legislation, &self.etat.monde, &self.en_attente)?;
        self.journal.push((self.etat.mois, commande.clone()));
        self.en_attente.push(commande);
        Ok(())
    }

    /// Avance d'un mois et renvoie la nouvelle empreinte. En cas d'erreur, la partie est inchangée.
    pub fn avancer_mois(&mut self) -> Result<Empreinte, ErreurMoteur> {
        let suivant = pas_mensuel(&self.etat, &self.en_attente, &self.donnees)?;
        let empreinte = empreinte_etat(&suivant)?;
        self.etat = suivant;
        self.en_attente.clear();
        self.empreintes.push(empreinte);
        Ok(empreinte)
    }

    /// Mois courant.
    pub fn mois(&self) -> Mois {
        self.etat.mois
    }

    /// Graine de la partie.
    pub fn graine(&self) -> Graine {
        self.etat.graine
    }

    /// Empreinte de l'état courant.
    pub fn empreinte(&self) -> Result<Empreinte, ErreurMoteur> {
        self.empreintes
            .last()
            .copied()
            .ok_or_else(|| ErreurMoteur::sauvegarde("partie sans empreinte"))
    }

    /// `empreintes[k]` = empreinte de l'état au mois k, k = 0 ..= mois courant.
    pub fn empreintes(&self) -> &[Empreinte] {
        &self.empreintes
    }

    /// Journal des commandes acceptées depuis le début : (mois d'appel, commande), dans l'ordre d'application.
    pub fn journal(&self) -> &[(Mois, Commande)] {
        &self.journal
    }

    /// Commandes en attente du prochain pas.
    pub fn en_attente(&self) -> &[Commande] {
        &self.en_attente
    }

    /// État courant, en lecture.
    pub fn etat(&self) -> &Etat {
        &self.etat
    }

    /// Paquet de données de la partie.
    pub fn donnees(&self) -> &Donnees {
        &self.donnees
    }

    /// Sauvegarde : instantané et journal depuis le début (D9).
    pub fn sauver(&self) -> Result<Vec<u8>, ErreurMoteur> {
        let empreinte = empreinte_etat(&self.etat)?;
        sauvegarde::ecrire(&CorpsRef {
            version_moteur: version_moteur(),
            empreinte_donnees: self.donnees.empreinte(),
            graine: self.etat.graine.valeur(),
            mois: self.etat.mois.valeur(),
            empreinte_etat: empreinte,
            instantane: &self.etat,
            journal: &self.journal,
            empreintes: &self.empreintes,
        })
    }

    /// Restaure l'instantané et remet en attente les commandes du journal datées du mois courant.
    pub fn charger(octets: &[u8], donnees: Donnees) -> Result<Partie, ErreurMoteur> {
        let corps = sauvegarde::lire(octets)?;
        verifier_paquet(corps.empreinte_donnees, &donnees)?;
        if empreinte_etat(&corps.instantane)? != corps.empreinte_etat {
            return Err(ErreurMoteur::sauvegarde(
                "l'empreinte de l'instantané ne correspond pas",
            ));
        }
        let mois = corps.instantane.mois;
        let mut en_attente = Vec::new();
        for (m, c) in &corps.journal {
            if *m == mois {
                c.valider_projetee(
                    &corps.instantane.legislation,
                    &corps.instantane.monde,
                    &en_attente,
                )?;
                en_attente.push(c.clone());
            }
        }
        Ok(Partie {
            donnees,
            etat: corps.instantane,
            en_attente,
            journal: corps.journal,
            empreintes: corps.empreintes,
        })
    }

    /// Repart de l'état initial et rejoue le journal mois par mois en comparant chaque empreinte à celle
    /// de la sauvegarde ; au premier écart, `RejeuDivergent`.
    pub fn rejouer(octets: &[u8], donnees: Donnees) -> Result<Partie, ErreurMoteur> {
        let corps = sauvegarde::lire(octets)?;
        verifier_paquet(corps.empreinte_donnees, &donnees)?;
        let mut partie = Partie::creer(donnees, Graine::depuis_u64(corps.graine)?)?;
        let comparer = |mois: u32, attendue: Empreinte, obtenue: Empreinte| {
            if attendue == obtenue {
                Ok(())
            } else {
                Err(ErreurMoteur::RejeuDivergent {
                    mois,
                    attendue,
                    obtenue,
                })
            }
        };
        comparer(0, corps.empreintes[0], partie.empreintes[0])?;
        let mut journal = corps.journal.into_iter().peekable();
        for k in 0..corps.mois {
            while let Some((_, c)) = journal.next_if(|(m, _)| *m == Mois(k)) {
                partie.appliquer(c)?;
            }
            let obtenue = partie.avancer_mois()?;
            comparer(k + 1, corps.empreintes[k as usize + 1], obtenue)?;
        }
        for (_, c) in journal {
            partie.appliquer(c)?;
        }
        comparer(corps.mois, corps.empreinte_etat, partie.empreinte()?)?;
        Ok(partie)
    }

    /// Agrégats par territoire, dans l'ordre de `territoires.json`.
    pub fn agregats_territoires(&self) -> Vec<AgregatTerritoire> {
        agregats::calculer(&self.etat, &self.donnees).0
    }

    /// Agrégat national : totaux = somme des territoires dans l'ordre (D7), médiane sur tous les foyers.
    pub fn agregat_national(&self) -> AgregatNational {
        agregats::calculer(&self.etat, &self.donnees).1
    }

    /// Sorties par foyer, en colonnes, dans l'ordre des foyers du paquet.
    pub fn sorties_foyers(&self) -> SortiesFoyers {
        SortiesFoyers::depuis_etat(&self.etat)
    }

    /// Agrégats par territoire en JSON (`null` pour un indicateur pas encore calculé).
    pub fn agregats_territoires_json(&self) -> Result<String, ErreurMoteur> {
        agregats::vers_json(&self.agregats_territoires())
    }

    /// Agrégat national en JSON.
    pub fn agregat_national_json(&self) -> Result<String, ErreurMoteur> {
        agregats::vers_json(&self.agregat_national())
    }

    /// Sorties par foyer en JSON (colonnes).
    pub fn sorties_foyers_json(&self) -> Result<String, ErreurMoteur> {
        agregats::vers_json(&self.sorties_foyers())
    }

    /// Empreintes par mois, en JSON (liste de chaînes hexadécimales), pour les hôtes.
    pub fn empreintes_json(&self) -> String {
        let hex: Vec<String> = self.empreintes.iter().map(Empreinte::hex).collect();
        serde_json::to_string(&hex).unwrap_or_default()
    }

    /// Journal en JSON (`[{"mois": m, "commande": {...}}, ...]`), pour les hôtes.
    pub fn journal_json(&self) -> String {
        let lignes: Vec<String> = self
            .journal
            .iter()
            .map(|(m, c)| format!("{{\"mois\":{},\"commande\":{}}}", m.valeur(), c.vers_json()))
            .collect();
        format!("[{}]", lignes.join(","))
    }
}

fn verifier_paquet(attendue: Empreinte, donnees: &Donnees) -> Result<(), ErreurMoteur> {
    let obtenue = donnees.empreinte();
    if attendue != obtenue {
        return Err(ErreurMoteur::PaquetDifferent { attendue, obtenue });
    }
    Ok(())
}
