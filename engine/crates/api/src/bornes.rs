//! Refus structurés d'un lot et bornes d'un paramètre (ADR 0003-A4a, point 10).
//!
//! Une seule fonction juge un lot ([`evaluer_lot`]) ; [`bornes`] l'interroge sur la grille du pas de la loi.
//! Contrat : toute valeur quantifiée de `[min, max]` est acceptée avec le brouillon, `min − quantum` et
//! `max + quantum` sont refusés par un refus qui cite la contrainte de la borne. Les règles sont les mêmes à la
//! hausse et à la baisse. Les sources des bornes : domaine de l'unité, pas de la loi, contraintes de
//! cohérence des fiches (FIS-001) ; les bornes légales de `rules/` viendront en phase C (A4b).

use f27_conseil::{Changement, Lot};
use f27_core::unites::ENTIER_EXACT_MAX;
use f27_core::{Admissible, ErreurMoteur, MotifRefus, Refus, canonique, quantifier};
use f27_econ::parametres::{TableParametres, Unite, quantum};
use serde::Serialize;

/// Contrainte qui fixe une borne.
#[derive(Clone, Debug, PartialEq, Serialize)]
pub struct ContrainteBorne {
    pub id_contrainte: String,
    /// `"min"` ou `"max"`.
    pub borne: &'static str,
    pub parametres: Vec<String>,
    pub detail: String,
}

/// Bornes d'un paramètre avec un brouillon (JSON : `docs/DATA_CONTRACTS.md`).
#[derive(Clone, Debug, PartialEq, Serialize)]
pub struct Bornes {
    pub id: String,
    pub unite: &'static str,
    pub quantum: Option<f64>,
    pub valeur_courante: f64,
    pub min: f64,
    pub max: f64,
    pub contraintes: Vec<ContrainteBorne>,
}

/// Paramètres connus mais non modifiables par une commande (réglages et monde caché).
pub(crate) struct Connus<'a> {
    pub reglages: &'a TableParametres,
    pub monde: &'a [String],
    /// Paramètres légaux des leviers exposés (A4b, point 19) ; `None` : clé `leviers` absente, aucun filtre.
    pub ouverts: Option<Vec<String>>,
}

/// Refus d'un paramètre légal hors des leviers exposés (A4b, point 19) : même texte dans les deux sens.
fn refus_levier_ferme(connus: &Connus<'_>, id: &str) -> Option<Refus> {
    let ouverts = connus.ouverts.as_ref()?;
    if ouverts.iter().any(|x| x == id) {
        return None;
    }
    let mut r = refus_parametre(
        MotifRefus::ParametreNonModifiable,
        id,
        format!("le paramètre {id} n'appartient à aucun levier ouvert"),
    );
    r.contrainte = Some("levier.ferme".to_owned());
    Some(r)
}

impl Connus<'_> {
    fn contient(&self, id: &str) -> bool {
        self.reglages.valeur(id).is_some() || self.monde.iter().any(|x| x == id)
    }
}

fn refus_parametre(motif: MotifRefus, id: &str, detail: String) -> Refus {
    let mut r = Refus::nouveau(motif, detail);
    r.parametre = Some(id.to_owned());
    r.parametres = vec![id.to_owned()];
    r
}

/// Juge un lot canonique sur une législation de base : paramètres connus et légaux, domaine de l'unité, pas
/// de la loi, puis cohérence de la législation projetée (contraintes des fiches). Ne calcule pas
/// `admissible` (voir [`completer_admissible`]).
pub(crate) fn evaluer_lot(base: &TableParametres, connus: &Connus<'_>, lot: &Lot) -> Result<(), Box<Refus>> {
    evaluer(base, connus, lot).map_err(Box::new)
}

// Fonction privée, aussitôt mise en boîte par `evaluer_lot` : écrire `Err(r)` reste lisible.
#[allow(clippy::result_large_err)]
fn evaluer(base: &TableParametres, connus: &Connus<'_>, lot: &Lot) -> Result<(), Refus> {
    for c in &lot.changements {
        let Some(v) = base.valeur(&c.id) else {
            return Err(if connus.contient(&c.id) {
                refus_parametre(
                    MotifRefus::ParametreNonModifiable,
                    &c.id,
                    format!("le paramètre {} n'est pas de nature légale", c.id),
                )
            } else {
                refus_parametre(
                    MotifRefus::ParametreInconnu,
                    &c.id,
                    format!("paramètre inconnu : {}", c.id),
                )
            });
        };
        if let Some(r) = refus_levier_ferme(connus, &c.id) {
            return Err(r);
        }
        let unite = v.unite();
        let mut r = refus_parametre(MotifRefus::HorsBorne, &c.id, String::new());
        r.valeur_demandee = Some(c.valeur);
        r.unite = Some(unite.nom().to_owned());
        if unite == Unite::Part && !(0.0..=1.0).contains(&c.valeur) {
            r.contrainte = Some("unite.part".to_owned());
            r.detail = "une part est comprise entre 0 et 1".to_owned();
            return Err(r);
        }
        if let Some(q) = quantum(unite)
            && quantifier(c.valeur, q).is_none()
        {
            r.contrainte = Some("quantum".to_owned());
            r.detail = format!("valeur hors du pas de la loi (1/{q}) ou au-delà de 2^53 (ADR 0003-A1)");
            return Err(r);
        }
    }
    let projetee = lot.appliquer_a(base).map_err(|e| {
        let mut r = Refus::nouveau(MotifRefus::HorsBorne, e.to_string());
        r.contrainte = Some("domaine".to_owned());
        r
    })?;
    match crate::moteur::verifier_legislation(&projetee) {
        Ok(()) => Ok(()),
        Err(ErreurMoteur::ValeurHorsDomaine { id, detail, .. }) => {
            let mut parametres: Vec<String> = lot.changements.iter().map(|c| c.id.clone()).collect();
            if !parametres.contains(&id) {
                parametres.push(id.clone());
            }
            let seul = lot.changements.len() == 1 && lot.changements[0].id == id;
            // Paramètre en faute : celui que nomme la contrainte s'il est dans le lot ; sinon le premier
            // changement dont le retrait rend la législation cohérente ; sinon le premier changement.
            let en_faute = if lot.changements.iter().any(|c| c.id == id) {
                id.clone()
            } else {
                lot.changements
                    .iter()
                    .find(|c| {
                        let mut sans = lot.clone();
                        sans.changements.retain(|x| x.id != c.id);
                        sans.appliquer_a(base)
                            .is_ok_and(|l| crate::moteur::verifier_legislation(&l).is_ok())
                    })
                    .or(lot.changements.first())
                    .map_or(id.clone(), |c| c.id.clone())
            };
            let changement = lot.changements.iter().find(|c| c.id == en_faute);
            let mut r = Refus::nouveau(
                if seul {
                    MotifRefus::HorsBorne
                } else {
                    MotifRefus::Incoherence
                },
                detail,
            );
            r.contrainte = Some("coherence.FIS-001".to_owned());
            r.parametre = Some(en_faute.clone());
            r.valeur_demandee = changement.map(|c| c.valeur);
            r.unite = base.valeur(&en_faute).map(|v| v.unite().nom().to_owned());
            r.parametres = parametres;
            Err(r)
        }
        Err(autre) => {
            let mut r = Refus::nouveau(MotifRefus::Incoherence, autre.to_string());
            r.contrainte = Some("coherence".to_owned());
            Err(r)
        }
    }
}

/// Ajoute à un refus `HORS_BORNE` ou `INCOHERENCE` l'intervalle admissible de son paramètre avec ce brouillon
/// (si les autres changements du brouillon sont admissibles).
pub(crate) fn completer_admissible(
    base: &TableParametres,
    connus: &Connus<'_>,
    lot: &Lot,
    refus: &mut Refus,
) {
    if !matches!(refus.motif, MotifRefus::HorsBorne | MotifRefus::Incoherence) {
        return;
    }
    let Some(id) = refus.parametre.clone() else {
        return;
    };
    // Intervalle du paramètre avec les autres changements du brouillon, à partir de sa valeur de base.
    let mut autres = lot.clone();
    autres.changements.retain(|c| c.id != id);
    if let Ok(b) = bornes(base, connus, &id, &autres) {
        refus.admissible = Some(Admissible {
            min: b.min,
            max: b.max,
            quantum: b.quantum,
        });
    }
}

fn avec_valeur(autres: &Lot, id: &str, valeur: f64) -> Lot {
    let mut l = autres.clone();
    l.changements.push(Changement {
        id: id.to_owned(),
        valeur,
    });
    l.changements.sort_by(|a, b| a.id.as_bytes().cmp(b.id.as_bytes()));
    l
}

/// Bornes du paramètre `id` avec le brouillon `brouillon` (ses autres changements fixés), sur la législation
/// de base. Le brouillon doit être admissible ; sinon son refus est rendu.
pub(crate) fn bornes(
    base: &TableParametres,
    connus: &Connus<'_>,
    id: &str,
    brouillon: &Lot,
) -> Result<Bornes, ErreurMoteur> {
    let brouillon = brouillon.canonique(base)?;
    let Some(v) = base.valeur(id) else {
        let r = if connus.contient(id) {
            refus_parametre(
                MotifRefus::ParametreNonModifiable,
                id,
                format!("le paramètre {id} n'est pas de nature légale"),
            )
        } else {
            refus_parametre(
                MotifRefus::ParametreInconnu,
                id,
                format!("paramètre inconnu : {id}"),
            )
        };
        return Err(ErreurMoteur::refus(r));
    };
    if let Some(r) = refus_levier_ferme(connus, id) {
        return Err(ErreurMoteur::refus(r));
    }
    let unite = v.unite();
    let q = quantum(unite).ok_or_else(|| ErreurMoteur::CommandeInvalide {
        detail: format!("le paramètre {id} n'a pas de pas de la loi"),
    })?;
    let mut autres = brouillon.clone();
    autres.changements.retain(|c| c.id != id);
    let courante = brouillon
        .changements
        .iter()
        .find(|c| c.id == id)
        .map_or(v.brute(), |c| c.valeur);
    let k0 = quantifier(courante, q).ok_or_else(|| ErreurMoteur::CommandeInvalide {
        detail: format!("valeur courante de {id} hors du pas de la loi"),
    })?;
    let (k_min, k_max) = if unite == Unite::Part {
        (0, q)
    } else {
        (-ENTIER_EXACT_MAX, ENTIER_EXACT_MAX)
    };
    let juger = |k: i64| evaluer_lot(base, connus, &avec_valeur(&autres, id, canonique(k, q)));
    if let Err(r) = juger(k0) {
        return Err(ErreurMoteur::refus(*r));
    }
    // Dichotomie sur la grille : l'ensemble admissible est un intervalle (contraintes d'ordre et de domaine).
    let chercher = |depuis: i64, limite: i64| -> i64 {
        if juger(limite).is_ok() {
            return limite;
        }
        let (mut ok, mut ko) = (depuis, limite);
        while (ko - ok).abs() > 1 {
            let milieu = ok + (ko - ok) / 2;
            if juger(milieu).is_ok() {
                ok = milieu;
            } else {
                ko = milieu;
            }
        }
        ok
    };
    let kmax = chercher(k0, k_max);
    let kmin = chercher(k0, k_min);
    let mut contraintes = Vec::new();
    for (borne, k, au_dela) in [("min", kmin, kmin - 1), ("max", kmax, kmax + 1)] {
        let _ = k;
        if au_dela.abs() > ENTIER_EXACT_MAX {
            continue;
        }
        if let Err(r) = juger(au_dela) {
            contraintes.push(ContrainteBorne {
                id_contrainte: r.contrainte.unwrap_or_default(),
                borne,
                parametres: r.parametres,
                detail: r.detail,
            });
        }
    }
    Ok(Bornes {
        id: id.to_owned(),
        unite: unite.nom(),
        quantum: Some(canonique(1, q)),
        valeur_courante: courante,
        min: canonique(kmin, q),
        max: canonique(kmax, q),
        contraintes,
    })
}
