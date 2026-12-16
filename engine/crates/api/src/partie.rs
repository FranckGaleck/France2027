//! Façade `Partie` (ADR 0003, D12 ; A4a, points 9, 10, 13 et 17) : la seule instance vit dans le Web Worker
//! moteur ou dans l'appelant Python.
//!
//! Hors de l'état, la partie garde des **mémorisations pures** (contexte de prévision, résultats de
//! référence par membre, prévisions) : ni sauvegardées, ni hachées, vidées à chaque `avancer_mois` et à chaque
//! `charger`. Elles ne changent aucun résultat.

use std::collections::BTreeMap;

use f27_conseil::prevision::{agreger, membres_sequentiels};
use f27_conseil::{Changement, ContextePrevision, Horizon, Lot, NatureLot, Prevision, ResultatMembre};
use f27_core::arrondi::Arrondi;
use f27_core::canonique;
use f27_core::empreinte::{CONTEXTE_PRIX, empreinte_de};
use f27_core::unites::Mois;
use f27_core::{Empreinte, ErreurMoteur, Graine, MotifRefus, Refus};
use f27_econ::parametres::{Indexation, Nature, quantum};
use serde_json::json;

use crate::agregats::{self, AgregatNational, AgregatTerritoire, SortiesFoyers};
use crate::bornes::{self, Bornes, Connus, completer_admissible, evaluer_lot};
use crate::commande::{Commande, CommandeValidee};
use crate::donnees::Donnees;
use crate::etat::{Etat, empreinte_etat};
use crate::moteur::{connu_hors_legislation, etat_initial, pas_mensuel, verifier_legislation};
use crate::parametres::TableParametres;
use crate::prix::{self, Prix};
use crate::sauvegarde::{self, CorpsRef};
use crate::{reel, version_moteur, vue};

/// Partie en cours : données, état, commandes en attente, journal depuis le début, empreintes par mois.
#[derive(Clone, Debug)]
pub struct Partie {
    donnees: Donnees,
    etat: Etat,
    en_attente: Vec<CommandeValidee>,
    journal: Vec<(Mois, CommandeValidee)>,
    empreintes: Vec<Empreinte>,
    terminee: bool,
    contexte: Option<ContextePrevision>,
    /// Références par `(empreinte_contexte, horizon)` et prévisions par `(empreinte_contexte, empreinte_lot,
    /// horizon)` (A7, point 7) : une commande qui ne change aucune section copiée dans le contexte ne les périme
    /// pas. Vidées à chaque `avancer_mois` et à chaque `charger`.
    references: BTreeMap<(Empreinte, Horizon), Vec<ResultatMembre>>,
    previsions: BTreeMap<(Empreinte, Empreinte, Horizon), Prevision>,
}

/// Mois civil de dépôt du texte budgétaire (paramètre de jeu du calendrier).
pub const MOIS_DEPOT_BUDGETAIRE: &str = "jeu.calendrier.texte_budgetaire_mois_depot";

fn refus(motif: MotifRefus, contrainte: &str, detail: impl Into<String>) -> ErreurMoteur {
    let mut r = Refus::nouveau(motif, detail);
    r.contrainte = Some(contrainte.to_owned());
    ErreurMoteur::refus(r)
}

impl Partie {
    fn depuis_etat(donnees: Donnees, etat: Etat, empreintes: Vec<Empreinte>) -> Partie {
        Partie {
            donnees,
            etat,
            en_attente: Vec::new(),
            journal: Vec::new(),
            empreintes,
            terminee: false,
            contexte: None,
            references: BTreeMap::new(),
            previsions: BTreeMap::new(),
        }
    }

    fn vider_memorisations(&mut self) {
        self.contexte = None;
        self.references.clear();
        self.previsions.clear();
    }

    /// Nouvelle partie à l'indice 0.
    pub fn creer(donnees: Donnees, graine: Graine) -> Result<Partie, ErreurMoteur> {
        let etat = etat_initial(&donnees, graine)?;
        let empreinte = empreinte_etat(&etat)?;
        Ok(Partie::depuis_etat(donnees, etat, vec![empreinte]))
    }

    /// Législation projetée : en vigueur, plus les commandes de banc en attente (A1-4). Les textes déposés ne
    /// changent la législation qu'à leur adoption.
    fn legislation_projetee(&self, en_attente: &[CommandeValidee]) -> Result<TableParametres, ErreurMoteur> {
        let mut l = self.etat.legislation.clone();
        for c in en_attente {
            if let Commande::FixerParametreLegal { id, valeur } = &c.commande {
                l.fixer(id, *valeur)?;
            }
        }
        Ok(l)
    }

    fn connus(&self) -> Connus<'_> {
        Connus {
            reglages: &self.etat.reglages,
            monde: &self.etat.conseillers.ids,
            ouverts: self.donnees.parametres_ouverts(),
        }
    }

    /// Valide une commande contre l'état et les commandes en attente ; rend la commande canonique (lot
    /// canonisé). Mêmes règles à la hausse et à la baisse.
    fn valider(&self, commande: &Commande, en_attente: &[CommandeValidee]) -> Result<Commande, ErreurMoteur> {
        if self.terminee {
            return Err(refus(
                MotifRefus::PartieTerminee,
                "partie.terminee",
                "la partie est terminée",
            ));
        }
        let k = self.etat.mois.valeur();
        let (indice_bilan, indice_fin) = crate::moteur::indices_calendrier(&self.etat.reglages)?;
        // A4b, point 9 : à l'indice de fin, seul `Terminer` est accepté (le mois suivant n'est jamais simulé).
        if k >= indice_fin && *commande != Commande::Terminer {
            return Err(refus(
                MotifRefus::HorsCalendrier,
                "calendrier.fin",
                format!("indice de fin ({indice_fin}) atteint : seul Terminer est accepté"),
            ));
        }
        match commande {
            Commande::FixerParametreLegal { id, valeur } => {
                let mut projetee = self.legislation_projetee(en_attente)?;
                Commande::valider_banc(id, *valeur, &projetee, |x| connu_hors_legislation(&self.etat, x))?;
                projetee.fixer(id, *valeur)?;
                verifier_legislation(&projetee)?;
                Ok(commande.clone())
            }
            Commande::Deposer { lot } => {
                if lot.nature.reservee_aux_previsions() {
                    return Err(ErreurMoteur::CommandeInvalide {
                        detail: format!("un lot de nature {:?} ne se dépose pas", lot.nature),
                    });
                }
                // Le texte budgétaire se dépose au mois fixé par le calendrier (règle du moteur, mois lu dans
                // `jeu.calendrier.texte_budgetaire_mois_depot` ; sans ce réglage, aucune contrainte).
                if lot.nature == NatureLot::TexteBudgetaire
                    && let Ok(m) = self.etat.reglages.entier(MOIS_DEPOT_BUDGETAIRE)
                {
                    let mois = self.etat.calendrier.mois_de_l_indice(k);
                    if i64::from(mois.mois) != m.valeur() {
                        let mut r = Refus::nouveau(
                            MotifRefus::HorsCalendrier,
                            format!(
                                "le texte budgétaire se dépose au mois {} ; mois joué : {}",
                                m.valeur(),
                                mois.mois
                            ),
                        );
                        r.contrainte = Some("calendrier.texte_budgetaire".to_owned());
                        return Err(ErreurMoteur::refus(r));
                    }
                }
                let base = self.legislation_projetee(en_attente)?;
                let lot = lot.canonique(&base)?;
                if lot.changements.is_empty() {
                    return Err(refus(
                        MotifRefus::LotVide,
                        "lot.vide",
                        "le texte ne change aucun paramètre",
                    ));
                }
                let connus = self.connus();
                if let Err(mut r) = evaluer_lot(&base, &connus, &lot) {
                    completer_admissible(&base, &connus, &lot, &mut r);
                    return Err(ErreurMoteur::Refus { refus: r });
                }
                Ok(Commande::Deposer { lot })
            }
            Commande::LancerEtude { question } => {
                // La liste des questions (format d'A4b, contenu de JEU-001) n'existe pas encore.
                let mut r = Refus::nouveau(
                    MotifRefus::QuestionInconnue,
                    format!("question inconnue : {question}"),
                );
                r.contrainte = Some("etudes.questions".to_owned());
                r.question = Some(question.clone());
                Err(ErreurMoteur::refus(r))
            }
            Commande::Terminer => {
                if k != indice_bilan && k != indice_fin {
                    return Err(refus(
                        MotifRefus::HorsCalendrier,
                        "calendrier.terminer",
                        format!(
                            "Terminer n'est accepté qu'aux indices {indice_bilan} et {indice_fin} (indice {k})"
                        ),
                    ));
                }
                // A4b, point 9 : toute commande du journal autre que `Terminer` est appliquée et payée ; on
                // ne clôt donc pas une partie dont la file n'est pas vide.
                if !en_attente.is_empty() {
                    return Err(refus(
                        MotifRefus::CommandesEnAttente,
                        "calendrier.terminer",
                        format!(
                            "{} commande(s) en attente du prochain pas : Terminer exige une file vide",
                            en_attente.len()
                        ),
                    ));
                }
                Ok(Commande::Terminer)
            }
        }
    }

    /// Ressources projetées : courantes moins les prix en attente ; refus `RESSOURCE_INSUFFISANTE` si le prix
    /// les dépasse.
    fn controler_ressources(&self, prix: &Prix, en_attente: &[CommandeValidee]) -> Result<(), ErreurMoteur> {
        let engage: i64 = en_attente.iter().map(|c| c.prix.capital_politique.total).sum();
        let disponible = self.etat.ressources.capital_politique.valeur() - engage;
        if prix.capital_politique.total > disponible {
            let mut r = Refus::nouveau(MotifRefus::RessourceInsuffisante, "capital politique insuffisant");
            r.contrainte = Some("ressource.capital_politique".to_owned());
            r.ressource = Some("capital_politique".to_owned());
            r.requis = Some(prix.capital_politique.total);
            r.disponible = Some(disponible);
            return Err(ErreurMoteur::refus(r));
        }
        Ok(())
    }

    /// Prix complet d'une commande (seule fonction de coût, A4a point 10). Refus structuré si la commande est
    /// refusée.
    pub fn prix(&self, commande: &Commande) -> Result<Prix, ErreurMoteur> {
        let c = self.valider(commande, &self.en_attente)?;
        Ok(prix::calculer(&self.etat, &c, self.etat.mois, true))
    }

    /// Prix immédiat (bandeau partiel) : `complet = false`, `rejet_prevu = null`.
    pub fn prix_immediat(&self, commande: &Commande) -> Result<Prix, ErreurMoteur> {
        let c = self.valider(commande, &self.en_attente)?;
        Ok(prix::calculer(&self.etat, &c, self.etat.mois, false))
    }

    /// Valide la commande, calcule son prix complet, le contrôle contre les ressources projetées, puis range
    /// `CommandeValidee { commande, prix }` dans la file et le journal, et rend le prix. Une commande refusée
    /// n'entre pas au journal et ne change rien. `Terminer` entre au journal sans entrer dans la file : la
    /// partie passe en lecture seule.
    pub fn appliquer(&mut self, commande: Commande) -> Result<Prix, ErreurMoteur> {
        let c = self.valider(&commande, &self.en_attente)?;
        let prix = prix::calculer(&self.etat, &c, self.etat.mois, true);
        self.controler_ressources(&prix, &self.en_attente)?;
        let validee = CommandeValidee {
            commande: c,
            prix: prix.clone(),
        };
        self.journal.push((self.etat.mois, validee.clone()));
        if validee.commande == Commande::Terminer {
            self.terminee = true;
        } else {
            self.en_attente.push(validee);
            // Le brouillon de la file a changé : les prévisions mémorisées restent justes (elles ne dépendent
            // que de l'état), le contexte aussi.
        }
        Ok(prix)
    }

    /// Raccourci de `appliquer(Terminer)`.
    pub fn terminer(&mut self) -> Result<Prix, ErreurMoteur> {
        self.appliquer(Commande::Terminer)
    }

    /// Vrai après `Terminer`.
    pub fn est_terminee(&self) -> bool {
        self.terminee
    }

    /// Avance d'un mois et renvoie la nouvelle empreinte. En cas d'erreur, la partie est inchangée. À
    /// l'indice de fin, refus `HORS_CALENDRIER` (contrainte `calendrier.fin`, A4b point 9).
    pub fn avancer_mois(&mut self) -> Result<Empreinte, ErreurMoteur> {
        if self.terminee {
            return Err(ErreurMoteur::PartieTerminee);
        }
        let suivant = pas_mensuel(&self.etat, &self.en_attente, &self.donnees)?;
        let empreinte = empreinte_etat(&suivant)?;
        self.etat = suivant;
        self.en_attente.clear();
        self.empreintes.push(empreinte);
        self.vider_memorisations();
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

    /// Journal des commandes acceptées depuis le début : (mois d'appel, commande et prix), dans l'ordre.
    pub fn journal(&self) -> &[(Mois, CommandeValidee)] {
        &self.journal
    }

    /// Commandes en attente du prochain pas.
    pub fn en_attente(&self) -> &[CommandeValidee] {
        &self.en_attente
    }

    /// État courant, en lecture (les sections 7 et 10 ne se lisent que dans `reel`).
    pub fn etat(&self) -> &Etat {
        &self.etat
    }

    /// Paquet de données de la partie.
    pub fn donnees(&self) -> &Donnees {
        &self.donnees
    }

    // ------------------------------------------------------------------------------------ lectures publiques

    /// Bornes d'un paramètre avec un brouillon (A4a, point 10), sur la législation projetée.
    pub fn bornes(&self, id: &str, brouillon: &Lot) -> Result<Bornes, ErreurMoteur> {
        let base = self.legislation_projetee(&self.en_attente)?;
        bornes::bornes(&base, &self.connus(), id, brouillon)
    }

    /// Bornes en JSON.
    pub fn bornes_json(&self, id: &str, brouillon: &Lot) -> Result<String, ErreurMoteur> {
        agregats::vers_json(&self.bornes(id, brouillon)?)
    }

    /// Réponse immédiate à un brouillon (JSON `Immediat`), sans ensemble.
    pub fn immediat(&self, lot: &Lot) -> Result<String, ErreurMoteur> {
        let base = self.legislation_projetee(&self.en_attente)?;
        let prix = Prix::nul(false);
        crate::immediat::immediat_json(&self.etat, &self.donnees, &base, lot, &prix)
    }

    /// Vue du joueur (JSON) : seule entrée des robots.
    pub fn vue_joueur(&self) -> Result<String, ErreurMoteur> {
        let national = serde_json::from_str(&self.agregat_national_json()?).unwrap_or_default();
        let banc = self
            .journal
            .iter()
            .any(|(_, c)| matches!(c.commande, Commande::FixerParametreLegal { .. }));
        Ok(vue::vue_joueur_json(
            &self.etat,
            &self.donnees,
            national,
            self.terminee,
            banc,
        ))
    }

    fn contexte(&mut self) -> Result<&ContextePrevision, ErreurMoteur> {
        if self.contexte.is_none() {
            self.contexte = Some(vue::contexte_prevision(&self.etat, &self.donnees)?);
        }
        self.contexte
            .as_ref()
            .ok_or_else(|| ErreurMoteur::calcul("contexte de prévision absent"))
    }

    /// Contexte de prévision (postcard), à diffuser aux Workers de prévision.
    pub fn contexte_prevision(&mut self) -> Result<Vec<u8>, ErreurMoteur> {
        self.contexte()?.octets()
    }

    /// Empreinte du contexte de prévision.
    pub fn empreinte_contexte(&mut self) -> Result<Empreinte, ErreurMoteur> {
        Ok(self.contexte()?.empreinte())
    }

    /// Prévisions à préparer, dans l'ordre (A4a, point 9).
    pub fn previsions_a_preparer(&self) -> Vec<(Lot, Horizon)> {
        vue::previsions_a_preparer(&self.etat, &self.donnees)
    }

    /// Prévisions à préparer en JSON (`[{"lot": …, "horizon": "Ans3"}, …]`).
    pub fn previsions_a_preparer_json(&self) -> String {
        let v: Vec<serde_json::Value> = self
            .previsions_a_preparer()
            .iter()
            .map(|(l, h)| json!({"lot": serde_json::to_value(l).unwrap_or_default(), "horizon": h.nom()}))
            .collect();
        serde_json::to_string(&v).unwrap_or_default()
    }

    fn cle_prevision(
        &self,
        contexte: Empreinte,
        lot: &Lot,
        horizon: Horizon,
    ) -> Result<(Empreinte, Empreinte, Horizon), ErreurMoteur> {
        let lot = lot.canonique(&self.etat.legislation)?;
        Ok((contexte, lot.empreinte()?, horizon))
    }

    /// Prévision en cache, ou `None` (aucun contexte calculé : rien en cache).
    pub fn prevision_en_cache(&self, lot: &Lot, horizon: Horizon) -> Result<Option<Prevision>, ErreurMoteur> {
        let Some(ctx) = &self.contexte else {
            return Ok(None);
        };
        let cle = self.cle_prevision(ctx.empreinte(), lot, horizon)?;
        Ok(self.previsions.get(&cle).cloned())
    }

    /// Intègre les résultats des membres calculés par les Workers (dans l'ordre de `m`). Le lot `Base` donne
    /// la référence de l'horizon ; une variante exige que la référence soit déjà intégrée
    /// (`PrevisionIncoherente` sinon).
    pub fn integrer_prevision(
        &mut self,
        lot: &Lot,
        horizon: Horizon,
        octets: &[Vec<u8>],
    ) -> Result<Prevision, ErreurMoteur> {
        let resultats: Vec<ResultatMembre> = octets
            .iter()
            .map(|o| ResultatMembre::depuis_octets(o))
            .collect::<Result<_, _>>()?;
        let ctx = self.contexte()?.clone();
        let cle = self.cle_prevision(ctx.empreinte(), lot, horizon)?;
        let est_base = lot.nature == NatureLot::Base && lot.changements.is_empty();
        let references = if est_base {
            resultats.clone()
        } else {
            self.references
                .get(&(ctx.empreinte(), horizon))
                .cloned()
                .ok_or_else(|| ErreurMoteur::PrevisionIncoherente {
                    detail: format!(
                        "référence de l'horizon {} absente : intégrer d'abord le lot Base",
                        horizon.nom()
                    ),
                })?
        };
        let p = agreger(&ctx, lot, horizon, &resultats, &references)?;
        if est_base {
            self.references.insert((ctx.empreinte(), horizon), resultats);
        }
        self.previsions.insert(cle, p.clone());
        Ok(p)
    }

    /// Prévision séquentielle (Python, robots, repli) ; remplit les mêmes mémorisations.
    pub fn prevoir(&mut self, lot: &Lot, horizon: Horizon) -> Result<Prevision, ErreurMoteur> {
        let ctx = self.contexte()?.clone();
        let cle = self.cle_prevision(ctx.empreinte(), lot, horizon)?;
        if let Some(p) = self.previsions.get(&cle) {
            return Ok(p.clone());
        }
        let cle_ref = (ctx.empreinte(), horizon);
        let references = match self.references.get(&cle_ref) {
            Some(r) => r.clone(),
            None => {
                let (r, _) = membres_sequentiels(&ctx, &Lot::base(), horizon)?;
                self.references.insert(cle_ref, r.clone());
                r
            }
        };
        let variantes = (1..=ctx.nb_membres() as u16)
            .map(|m| f27_conseil::prevoir_membre(&ctx, m, lot, horizon))
            .collect::<Result<Vec<_>, _>>()?;
        let p = agreger(&ctx, lot, horizon, &variantes, &references)?;
        self.previsions.insert(cle, p.clone());
        Ok(p)
    }

    /// Base de référence indexée (A4b, point 22) : fonction pure de l'état et de la prévision de base `Ans3`. Chaque
    /// paramètre légal indexé « prix » est multiplié par `1 + π̂`, puis ramené à son pas. `π̂` est la médiane, sur
    /// les membres, de `prix.inflation` (glissement annuel) au 4e trimestre de l'année civile du texte budgétaire,
    /// dans la **référence** de la prévision de base (législation constante, sans circularité). Année du texte :
    /// celle qui suit le prochain mois de dépôt (`jeu.calendrier.texte_budgetaire_mois_depot`, mois joué compris) ;
    /// sans ce réglage, l'année qui suit le mois joué. Au-delà de l'horizon : dernier trimestre prévu. Lot de
    /// nature `TexteBudgetaire`, vide sans cœur ou sans paramètre indexé.
    pub fn base_de_reference(&mut self) -> Result<Lot, ErreurMoteur> {
        let indexes: Vec<_> = self
            .donnees
            .parametres()
            .iter()
            .filter(|p| p.nature == Nature::Legal && p.indexation == Indexation::Prix)
            .map(|p| p.id.clone())
            .collect();
        let mut lot = Lot {
            nature: NatureLot::TexteBudgetaire,
            changements: Vec::new(),
        };
        if indexes.is_empty() || self.donnees.coeur().is_none() {
            return Ok(lot);
        }
        let k = self.etat.mois.valeur();
        let joue = self.etat.calendrier.mois_de_l_indice(k);
        let annee_texte = match self.etat.reglages.entier(MOIS_DEPOT_BUDGETAIRE) {
            Ok(m) if i64::from(joue.mois) > m.valeur() => joue.annee + 2,
            _ => joue.annee + 1,
        };
        let base = self.prevoir(&Lot::base(), Horizon::Ans3)?;
        let serie = base
            .series
            .iter()
            .find(|s| s.variable == "prix.inflation")
            .ok_or_else(|| ErreurMoteur::PrevisionIncoherente {
                detail: "base de référence : série prix.inflation absente de la prévision".to_owned(),
            })?;
        let point = serie
            .points
            .iter()
            .rev()
            .find(|p| {
                p.trimestre.annee < annee_texte
                    || (p.trimestre.annee == annee_texte && p.trimestre.trimestre == 4)
            })
            .or(serie.points.last())
            .ok_or_else(|| ErreurMoteur::PrevisionIncoherente {
                detail: "base de référence : prévision vide".to_owned(),
            })?;
        let pi = point.reference.mediane;
        for id in indexes {
            let v = self
                .etat
                .legislation
                .valeur(&id)
                .ok_or_else(|| ErreurMoteur::PrevisionIncoherente {
                    detail: format!("base de référence : {id} absent de la législation"),
                })?;
            let brut = v.brute() * (1.0 + pi);
            let valeur = match quantum(v.unite()) {
                Some(q) => canonique(Arrondi::EuroLePlusProche.appliquer(brut * q as f64) as i64, q),
                None => brut,
            };
            if valeur != v.brute() {
                lot.changements.push(Changement { id, valeur });
            }
        }
        Ok(lot)
    }

    // ---------------------------------------------------------------------------------- lectures réelles

    /// Révélation du monde caché, après `Terminer` seulement (A4a, point 13).
    pub fn revelation(&self) -> Result<String, ErreurMoteur> {
        if !self.terminee {
            return Err(ErreurMoteur::PartieEnCours);
        }
        Ok(reel::revelation_json(&self.etat))
    }

    /// Écart réel au robot « statu quo » sur la même graine, après `Terminer` seulement (A4a, point 13). B3a :
    /// recettes de l'IR seulement (aucune autre variable réelle n'existe).
    pub fn ecart_reel_statu_quo(&self) -> Result<String, ErreurMoteur> {
        if !self.terminee {
            return Err(ErreurMoteur::PartieEnCours);
        }
        let mut statu_quo = Partie::creer(self.donnees.clone(), self.etat.graine)?;
        for _ in 0..self.etat.mois.valeur() {
            statu_quo.avancer_mois()?;
        }
        let a = self.agregat_national().ir_droits_simples_total_euros;
        let b = statu_quo.agregat_national().ir_droits_simples_total_euros;
        let v = json!({
            "mois": self.etat.mois.valeur(),
            "recettes_ir_partie_euros": a.map(|x| x.valeur()),
            "recettes_ir_statu_quo_euros": b.map(|x| x.valeur()),
            "ecart_recettes_ir_euros": a.zip(b).map(|(x, y)| (x - y).valeur()),
        });
        agregats::vers_json(&v)
    }

    /// Accès de test au monde caché (JSON `{ids, z, theta}`) : jamais dans la liaison WASM.
    #[cfg(any(test, feature = "acces-test"))]
    pub fn acces_test_monde_cache(&self) -> String {
        reel::test::monde_cache_json(&self.etat)
    }

    /// Accès de test : remplace `z*` (ordre des identifiants) dans l'état courant. Change l'empreinte de
    /// l'état courant, qui n'est pas recalculée : réservé aux tests d'aveuglement.
    #[cfg(any(test, feature = "acces-test"))]
    pub fn acces_test_remplacer_monde_cache(&mut self, z: &[f64]) -> Result<(), ErreurMoteur> {
        let lois = vue::lois_marginales(&self.donnees);
        reel::test::remplacer_monde_cache(&mut self.etat, &lois, z)?;
        self.vider_memorisations();
        Ok(())
    }

    // ------------------------------------------------------------------------------------------ sauvegarde

    /// Sauvegarde : instantané et journal depuis le début (D9, version 2).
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

    /// Restaure l'instantané, remet en attente les commandes du journal datées du mois courant (revalidées)
    /// et restaure la clôture.
    pub fn charger(octets: &[u8], donnees: Donnees) -> Result<Partie, ErreurMoteur> {
        let corps = sauvegarde::lire(octets)?;
        verifier_paquet(corps.empreinte_donnees, &donnees)?;
        if empreinte_etat(&corps.instantane)? != corps.empreinte_etat {
            return Err(ErreurMoteur::sauvegarde(
                "l'empreinte de l'instantané ne correspond pas",
            ));
        }
        let mois = corps.instantane.mois;
        let mut p = Partie::depuis_etat(donnees, corps.instantane, corps.empreintes);
        for (m, c) in &corps.journal {
            if *m != mois {
                continue;
            }
            let canonique = p.valider(&c.commande, &p.en_attente)?;
            if canonique != c.commande {
                return Err(ErreurMoteur::sauvegarde("commande en attente non canonique"));
            }
            if c.commande == Commande::Terminer {
                p.terminee = true;
            } else {
                p.en_attente.push(c.clone());
            }
        }
        p.journal = corps.journal;
        Ok(p)
    }

    /// Repart de l'état initial et rejoue le journal mois par mois, prix compris, en comparant chaque
    /// empreinte et chaque prix à ceux de la sauvegarde ; au premier écart, `RejeuDivergent` (A4a, point 15).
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
        let rejouer_commande =
            |partie: &mut Partie, mois: u32, c: CommandeValidee| -> Result<(), ErreurMoteur> {
                let attendue = empreinte_de(CONTEXTE_PRIX, &c.prix)?;
                match partie.appliquer(c.commande) {
                    Ok(prix) => comparer(mois, attendue, empreinte_de(CONTEXTE_PRIX, &prix)?),
                    Err(_) => comparer(mois, attendue, Empreinte([0; 32])),
                }
            };
        comparer(0, corps.empreintes[0], partie.empreintes[0])?;
        let mut journal = corps.journal.into_iter().peekable();
        for k in 0..corps.mois {
            while let Some((_, c)) = journal.next_if(|(m, _)| *m == Mois(k)) {
                rejouer_commande(&mut partie, k, c)?;
            }
            let obtenue = partie.avancer_mois()?;
            comparer(k + 1, corps.empreintes[k as usize + 1], obtenue)?;
        }
        for (_, c) in journal {
            rejouer_commande(&mut partie, corps.mois, c)?;
        }
        comparer(corps.mois, corps.empreinte_etat, partie.empreinte()?)?;
        Ok(partie)
    }

    // ------------------------------------------------------------------------------------------- agrégats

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

    /// Journal en JSON (`[{"mois": m, "commande": {...}, "prix": {...}}, ...]`), pour les hôtes.
    pub fn journal_json(&self) -> String {
        let lignes: Vec<String> = self
            .journal
            .iter()
            .map(|(m, c)| {
                format!(
                    "{{\"mois\":{},\"commande\":{},\"prix\":{}}}",
                    m.valeur(),
                    c.commande.vers_json(),
                    c.prix.vers_json()
                )
            })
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
