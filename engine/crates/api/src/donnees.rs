//! Paquet de données (ADR 0003, D11 et D15) : lecture, contrôles et forme canonique.

use serde::{Deserialize, Serialize};
use serde_json::Value;

use f27_core::empreinte::{CONTEXTE_PAQUET, empreinte_de};
use f27_core::unites::{Euros, Poids, Reel};
use f27_core::{Empreinte, ErreurMoteur};

use crate::parametres::{
    Distribution, EntreeParametre, Nature, Parametre, Statut, TableParametres, Unite, Valeur,
};
use crate::population::{Colonne, DonneesColonne, Foyers, Menages, Population};

const MENAGES: &str = "menages.json";
const PARAMS: &str = "params.json";
const TERRITOIRES: &str = "territoires.json";
const VERSION_FORMAT: u32 = 1;

/// Territoire sous forme canonique : identifiant de jeu (code NUTS 2024) et drapeau outre-mer.
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct Territoire {
    pub id: String,
    pub outre_mer: bool,
}

/// Forme canonique hachée (D11) : ce que le moteur utilise, sans libellés ni notes.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
struct Contenu {
    millesime: u16,
    graine_population: u64,
    territoires: Vec<Territoire>,
    parametres: Vec<Parametre>,
    population: Population,
}

/// Paquet de données immuable et son empreinte.
#[derive(Clone, Debug, PartialEq)]
pub struct Donnees {
    contenu: Contenu,
    empreinte: Empreinte,
}

impl Donnees {
    /// Décode et contrôle les trois fichiers du paquet ; toute anomalie donne `DonneesInvalides`.
    pub fn depuis_octets(menages: &[u8], params: &[u8], territoires: &[u8]) -> Result<Donnees, ErreurMoteur> {
        let territoires = lire_territoires(territoires)?;
        let (millesime, graine_population, population) = lire_menages(menages, &territoires)?;
        let parametres = lire_params(params, millesime)?;
        verifier_mecanismes(&parametres, &population, &territoires)?;
        let contenu = Contenu {
            millesime,
            graine_population,
            territoires,
            parametres,
            population,
        };
        let empreinte = empreinte_de(CONTEXTE_PAQUET, &contenu)?;
        Ok(Donnees { contenu, empreinte })
    }

    /// Empreinte du paquet (BLAKE3 de la forme canonique).
    pub fn empreinte(&self) -> Empreinte {
        self.empreinte
    }

    /// Millésime commun du paquet.
    pub fn millesime(&self) -> u16 {
        self.contenu.millesime
    }

    /// Territoires, dans l'ordre de `territoires.json`.
    pub fn territoires(&self) -> &[Territoire] {
        &self.contenu.territoires
    }

    /// Paramètres, triés par identifiant.
    pub fn parametres(&self) -> &[Parametre] {
        &self.contenu.parametres
    }

    /// Population synthétique.
    pub fn population(&self) -> &Population {
        &self.contenu.population
    }
}

fn json<'a, T: Deserialize<'a>>(fichier: &str, octets: &'a [u8]) -> Result<T, ErreurMoteur> {
    serde_json::from_slice(octets)
        .map_err(|e| ErreurMoteur::donnees(fichier, format!("JSON illisible : {e}")))
}

fn verifier_entete(fichier: &str, format: &str, attendu: &str, version: u32) -> Result<(), ErreurMoteur> {
    if format != attendu {
        return Err(ErreurMoteur::donnees(
            fichier,
            format!("format « {format} » au lieu de « {attendu} »"),
        ));
    }
    if version != VERSION_FORMAT {
        return Err(ErreurMoteur::donnees(
            fichier,
            format!("version_format {version} inconnue (attendue : {VERSION_FORMAT})"),
        ));
    }
    Ok(())
}

/// Contrats des mécanismes (FIS-001 au J0) : législation légale cohérente (`params.json`) et colonnes
/// d'entrée des foyers présentes, typées, sans `null` et cohérentes (`menages.json`).
fn verifier_mecanismes(
    parametres: &[Parametre],
    population: &Population,
    territoires: &[Territoire],
) -> Result<(), ErreurMoteur> {
    let legales = parametres
        .iter()
        .filter(|p| p.nature == Nature::Legal)
        .map(|p| EntreeParametre {
            id: p.id.clone(),
            valeur: p.centrale,
        })
        .collect();
    crate::moteur::verifier_legislation(&TableParametres::nouvelle(legales))
        .map_err(|e| ErreurMoteur::donnees(PARAMS, format!("législation de FIS-001 : {e}")))?;
    crate::fis001::foyers(population, territoires).map_err(|d| ErreurMoteur::donnees(MENAGES, d))?;
    Ok(())
}

// ---------------------------------------------------------------------------------------------- territoires

#[derive(Deserialize)]
struct TerritoiresJson {
    format: String,
    version_format: u32,
    territoires: Vec<TerritoireJson>,
}

#[derive(Deserialize)]
struct TerritoireJson {
    id: String,
    outre_mer: bool,
}

fn lire_territoires(octets: &[u8]) -> Result<Vec<Territoire>, ErreurMoteur> {
    let t: TerritoiresJson = json(TERRITOIRES, octets)?;
    verifier_entete(TERRITOIRES, &t.format, "france2027.territoires", t.version_format)?;
    if t.territoires.is_empty() || t.territoires.len() > usize::from(u16::MAX) {
        return Err(ErreurMoteur::donnees(
            TERRITOIRES,
            "nombre de territoires hors de 1 à 65535",
        ));
    }
    let mut sortie: Vec<Territoire> = Vec::with_capacity(t.territoires.len());
    for x in t.territoires {
        if x.id.is_empty() || !x.id.bytes().all(|b| b.is_ascii_uppercase() || b.is_ascii_digit()) {
            return Err(ErreurMoteur::donnees(
                TERRITOIRES,
                format!("identifiant « {} » invalide", x.id),
            ));
        }
        if sortie.iter().any(|s| s.id == x.id) {
            return Err(ErreurMoteur::donnees(
                TERRITOIRES,
                format!("identifiant {} en double", x.id),
            ));
        }
        sortie.push(Territoire {
            id: x.id,
            outre_mer: x.outre_mer,
        });
    }
    Ok(sortie)
}

// ---------------------------------------------------------------------------------------------- params

#[derive(Deserialize)]
struct ParamsJson {
    format: String,
    version_format: u32,
    parametres: Vec<ParametreJson>,
}

#[derive(Deserialize)]
struct ParametreJson {
    id: String,
    unite: String,
    nature: String,
    centrale: f64,
    basse: f64,
    haute: f64,
    distribution: String,
    statut: String,
    #[serde(default)]
    millesime: Option<u16>,
}

fn id_valide(id: &str) -> bool {
    let morceaux: Vec<&str> = id.split('.').collect();
    morceaux.len() >= 2
        && morceaux.iter().all(|m| {
            !m.is_empty()
                && m.bytes()
                    .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit() || b == b'_')
        })
}

fn lire_params(octets: &[u8], millesime_paquet: u16) -> Result<Vec<Parametre>, ErreurMoteur> {
    let p: ParamsJson = json(PARAMS, octets)?;
    verifier_entete(PARAMS, &p.format, "france2027.params", p.version_format)?;
    let mut sortie: Vec<Parametre> = Vec::with_capacity(p.parametres.len());
    for x in p.parametres {
        let err = |detail: String| ErreurMoteur::donnees(PARAMS, format!("{} : {detail}", x.id));
        if !id_valide(&x.id) {
            return Err(err("identifiant invalide".to_owned()));
        }
        if let Some(prec) = sortie.last()
            && prec.id >= x.id
        {
            return Err(err(format!(
                "paramètres non triés par id ou en double (après {})",
                prec.id
            )));
        }
        let unite =
            Unite::depuis_registre(&x.unite).ok_or_else(|| err(format!("unité « {} » inconnue", x.unite)))?;
        let nature = Nature::depuis_registre(&x.nature)
            .ok_or_else(|| err(format!("nature « {} » inconnue", x.nature)))?;
        let distribution = Distribution::depuis_registre(&x.distribution)
            .ok_or_else(|| err(format!("distribution « {} » inconnue", x.distribution)))?;
        let statut = Statut::depuis_registre(&x.statut)
            .ok_or_else(|| err(format!("statut « {} » inconnu", x.statut)))?;
        if !(x.basse <= x.centrale && x.centrale <= x.haute) {
            return Err(err("il faut basse ≤ centrale ≤ haute".to_owned()));
        }
        if nature == Nature::Legal {
            if distribution != Distribution::Fixe || x.basse != x.haute {
                return Err(err(
                    "un paramètre légal a une distribution fixe et basse = centrale = haute".to_owned(),
                ));
            }
            if statut == Statut::HypotheseDeJeu {
                return Err(err(
                    "un paramètre légal ne peut pas être une hypothèse de jeu".to_owned()
                ));
            }
            if let Some(m) = x.millesime
                && m != millesime_paquet
            {
                return Err(err(format!(
                    "millésime {m} différent de celui du paquet ({millesime_paquet})"
                )));
            }
        }
        // Paramètre légal : valeur au pas de la loi, conservée sous sa forme canonique (ADR 0003-A1).
        let canon = |v: f64| -> Result<f64, ErreurMoteur> {
            if nature == Nature::Legal {
                crate::parametres::verifier_domaine(&x.id, unite, v).map_err(|e| err(e.to_string()))
            } else {
                Ok(v)
            }
        };
        sortie.push(Parametre {
            centrale: Valeur::nouvelle(unite, canon(x.centrale)?)?,
            basse: Valeur::nouvelle(unite, canon(x.basse)?)?,
            haute: Valeur::nouvelle(unite, canon(x.haute)?)?,
            id: x.id,
            nature,
            distribution,
            statut,
            millesime: x.millesime,
        });
    }
    Ok(sortie)
}

// ---------------------------------------------------------------------------------------------- menages

#[derive(Deserialize)]
struct MenagesJson {
    format: String,
    version_format: u32,
    millesime: u16,
    graine_population: u64,
    menages: TableMenagesJson,
    colonnes_foyers: Vec<ColonneJson>,
    foyers: serde_json::Map<String, Value>,
}

#[derive(Deserialize)]
struct TableMenagesJson {
    id: Vec<u32>,
    territoire: Vec<String>,
    poids: Vec<f64>,
}

#[derive(Deserialize)]
struct ColonneJson {
    nom: String,
    #[serde(rename = "type")]
    type_colonne: String,
    #[serde(default)]
    valeurs: Option<Vec<String>>,
}

fn nom_colonne_valide(nom: &str) -> bool {
    nom.bytes().next().is_some_and(|b| b.is_ascii_lowercase())
        && nom
            .bytes()
            .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit() || b == b'_')
        && nom != "id"
        && nom != "menage"
}

fn lire_menages(octets: &[u8], territoires: &[Territoire]) -> Result<(u16, u64, Population), ErreurMoteur> {
    let m: MenagesJson = json(MENAGES, octets)?;
    verifier_entete(MENAGES, &m.format, "france2027.menages", m.version_format)?;
    let err = |detail: String| ErreurMoteur::donnees(MENAGES, detail);

    // Ménages.
    let n = m.menages.id.len();
    if n == 0 || n > u32::MAX as usize {
        return Err(err("table menages vide ou trop grande".to_owned()));
    }
    if m.menages.territoire.len() != n || m.menages.poids.len() != n {
        return Err(err(
            "colonnes de la table menages de longueurs différentes".to_owned()
        ));
    }
    if !m.menages.id.windows(2).all(|w| w[0] < w[1]) {
        return Err(err("menages.id doit être strictement croissant".to_owned()));
    }
    let mut territoire = Vec::with_capacity(n);
    for t in &m.menages.territoire {
        let i = territoires
            .iter()
            .position(|x| &x.id == t)
            .ok_or_else(|| err(format!("territoire « {t} » absent de territoires.json")))?;
        territoire.push(i as u16);
    }
    let mut poids = Vec::with_capacity(n);
    for (i, p) in m.menages.poids.iter().enumerate() {
        if !(p.is_finite() && *p > 0.0) {
            return Err(err(format!(
                "poids du ménage {} non strictement positif",
                m.menages.id[i]
            )));
        }
        poids.push(Poids::nouveau(*p)?);
    }
    let menages = Menages {
        id: m.menages.id,
        territoire,
        poids,
    };

    // Foyers : colonnes fixes.
    let mut table = m.foyers;
    let ids: Vec<u32> = colonne_fixe(&mut table, "id")?;
    let menage: Vec<u32> = colonne_fixe(&mut table, "menage")?;
    let nf = ids.len();
    if nf == 0 || nf > u32::MAX as usize || menage.len() != nf {
        return Err(err(
            "table foyers vide, trop grande ou de longueurs différentes".to_owned()
        ));
    }
    if !ids.windows(2).all(|w| w[0] < w[1]) {
        return Err(err("foyers.id doit être strictement croissant".to_owned()));
    }
    if menage[0] != 0
        || !menage.windows(2).all(|w| w[1] == w[0] || w[1] == w[0] + 1)
        || menage[nf - 1] as usize != n - 1
    {
        return Err(err(
            "foyers.menage doit être non décroissant et donner au moins un foyer à chaque ménage".to_owned(),
        ));
    }

    // Foyers : colonnes variables décrites par colonnes_foyers.
    let mut colonnes: Vec<Colonne> = Vec::with_capacity(m.colonnes_foyers.len());
    for c in m.colonnes_foyers {
        if !nom_colonne_valide(&c.nom) {
            return Err(err(format!("nom de colonne « {} » invalide", c.nom)));
        }
        if colonnes.iter().any(|x| x.nom == c.nom) {
            return Err(err(format!("colonne {} décrite deux fois", c.nom)));
        }
        if (c.type_colonne == "euros_entiers") != c.nom.ends_with("_euros") {
            return Err(err(format!(
                "colonne {} : les colonnes en euros_entiers, et elles seules, sont suffixées _euros",
                c.nom
            )));
        }
        let brute = match table.remove(&c.nom) {
            Some(Value::Array(v)) => v,
            Some(_) => return Err(err(format!("foyers.{} n'est pas un tableau", c.nom))),
            None => return Err(err(format!("colonne {} décrite mais absente de foyers", c.nom))),
        };
        if brute.len() != nf {
            return Err(err(format!(
                "foyers.{} : {} valeurs pour {nf} foyers",
                c.nom,
                brute.len()
            )));
        }
        let donnees = lire_colonne(&c, &brute).map_err(|d| err(format!("foyers.{} : {d}", c.nom)))?;
        colonnes.push(Colonne { nom: c.nom, donnees });
    }
    if let Some(cle) = table.keys().next() {
        return Err(err(format!("colonne foyers.{cle} absente de colonnes_foyers")));
    }
    colonnes.sort_by(|a, b| a.nom.cmp(&b.nom));

    let population = Population {
        menages,
        foyers: Foyers {
            id: ids,
            menage,
            colonnes,
        },
    };
    Ok((m.millesime, m.graine_population, population))
}

fn colonne_fixe(table: &mut serde_json::Map<String, Value>, nom: &str) -> Result<Vec<u32>, ErreurMoteur> {
    let v = table
        .remove(nom)
        .ok_or_else(|| ErreurMoteur::donnees(MENAGES, format!("foyers.{nom} absent")))?;
    serde_json::from_value(v)
        .map_err(|e| ErreurMoteur::donnees(MENAGES, format!("foyers.{nom} : entiers u32 attendus ({e})")))
}

fn lire_colonne(c: &ColonneJson, brute: &[Value]) -> Result<DonneesColonne, String> {
    fn chaque<T>(brute: &[Value], f: impl Fn(&Value) -> Option<T>) -> Result<Vec<Option<T>>, String> {
        brute
            .iter()
            .enumerate()
            .map(|(i, v)| {
                if v.is_null() {
                    Ok(None)
                } else {
                    f(v).map(Some).ok_or(format!("valeur {i} invalide : {v}"))
                }
            })
            .collect()
    }
    if c.valeurs.is_some() && c.type_colonne != "code" {
        return Err("seules les colonnes de type code ont une liste valeurs".to_owned());
    }
    Ok(match c.type_colonne.as_str() {
        "entier" => DonneesColonne::Entier(chaque(brute, Value::as_i64)?),
        "euros_entiers" => DonneesColonne::Euros(chaque(brute, |v| {
            v.as_i64().and_then(|x| Euros::depuis_entier(x).ok())
        })?),
        "reel" => DonneesColonne::Reel(chaque(brute, |v| v.as_f64().and_then(|x| Reel::nouveau(x).ok()))?),
        "booleen" => DonneesColonne::Booleen(chaque(brute, Value::as_bool)?),
        "code" => {
            let valeurs = c
                .valeurs
                .clone()
                .ok_or("liste valeurs obligatoire pour un code")?;
            if valeurs.is_empty() || valeurs.len() > usize::from(u16::MAX) {
                return Err("liste valeurs vide ou trop longue".to_owned());
            }
            for (i, v) in valeurs.iter().enumerate() {
                if valeurs[..i].contains(v) {
                    return Err(format!("valeur de code « {v} » en double"));
                }
            }
            let indices = chaque(brute, |v| {
                v.as_str()
                    .and_then(|s| valeurs.iter().position(|x| x == s))
                    .map(|p| p as u16)
            })?;
            DonneesColonne::Code { valeurs, indices }
        }
        autre => return Err(format!("type « {autre} » inconnu")),
    })
}
