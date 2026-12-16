"""validation/donnees/2020/ : copies hors ligne des données publiées dont l'épisode IR-2020 a besoin.

Épisode : validation/episodes/IR-2020.yaml (gelé le 2026-12-14). Rangement et noms : ADR 0005, point 3 — même
nom et même format que le fichier de 2024 pour un tableau publié dans les deux millésimes (`episode` vaut
`IR-2020`), plus les fichiers que seul IR-2020 demande. Six fichiers :

* `ircom_regions.json` et `ircom_national.json` : IRCOM 2021 (revenus 2020), mêmes lignes et colonnes que les
  fichiers de 2024 (15 zones dont ET, non-résidents, marquée par `territoire: null` ; rangs 7 à 27 du national,
  ligne DRESG comprise) ;
* `taux_marginal_2020.json` : onglet 2020 du classeur nid_25519, même format que `taux_marginal_2024.json` (le
  nom garde l'année, comme celui de 2024) ;
* `decl2042_cases.json` : mêmes cases et groupes que le fichier de 2024 (`CASES_2042` du constructeur
  `validation`), lus dans l'export 2042 des revenus 2020 ; une case absente de l'export de 2020 reste null ;
* `dgfip_stat07_deciles_2020.json` : déciles de RFR par part de 2020 (DGFiP Statistiques n° 7, tableau 2) ;
* `ir_2020_cible.json` : les valeurs publiées du chaînage de la cible (n° 53, n° 41, lignes DRESG d'IRCOM 2021
  et DINR d'IRCOM 2025, cible d'IR-REC) et le bloc `chainage`, recopié du texte gelé de l'épisode (formule et
  valeurs écrites par econometre). Ce constructeur ne calcule aucune cible ; le check() refait seulement le
  calcul écrit dans l'épisode pour s'assurer que la copie est fidèle.

Ce constructeur ne lit aucun intermédiaire : il lit les fichiers bruts dans data/cache/ (sources
`dgfip_ircom_2020`, `dgfip_stat_ir`, `dgfip_ir_stats`, `dgfip_ir_2042`, `dgfip_ircom`), après contrôle de leur
sha256, et validation/donnees/ir_rec_cible.json. Le check() ne lit que validation/ et le registre des sources :
il passe en CI sans cache. Aucune microdonnée : tableaux publiés seulement.

Contrat : docs/DATA_CONTRACTS.md, section « Données de validation de 2020 ».
"""

from __future__ import annotations

import hashlib
import io
import json
import re
import zipfile
from collections import defaultdict
from pathlib import Path

import yaml

from ..core import fetch, paths, xlsx
from ..core.store import atomic_write_text
from . import validation as v24
from .validation import CASES_2042, SALAIRES_EXONERES, dumps

REQUIRES: list[str] = []  # aucun intermédiaire (voir LIT)
LIT = (
    "data/cache/ (dgfip_ircom_2020, dgfip_stat_ir, dgfip_ir_stats onglet 2020, dgfip_ir_2042 export 2020, "
    "dgfip_ircom national), validation/donnees/ir_rec_cible.json"
)
MILLESIME = 2020
EPISODE = "IR-2020"
PREFIXE = "france2027.validation."
TAILLE_MAX = 80_000
TOLERANCE_SALAIRES = 0.005  # salaires 2042 contre salaires d'IRCOM, même tolérance qu'en 2024
# Groupes de salaires exonérés que la colonne « Traitements et salaires » d'IRCOM comprend, par millésime (note du
# 2026-12-15 d'econometre dans validation/episodes/IR-2020.yaml) : en 2020, salaires imposables + S4 (cases 1AC à
# 1DC) seulement, sans S1 (heures supplémentaires exonérées) ni S5 ; en 2024, la règle du constructeur validation
# (S1, S2, S4, S5).
SALAIRES_COMPRIS_IRCOM: dict[int, tuple[str, ...]] = {2020: ("S4",), 2024: SALAIRES_EXONERES}
# Routes de contrôle du niveau (hors cible) : une unité de la dernière décimale écrite (0,001 Md€), pour le double
# arrondi relevé par econometre dans la même note ; les autres valeurs écrites gardent la demi-unité.
TOLERANCE_ROUTES_MD = 0.001


def dossier() -> Path:
    return paths.VALIDATION_DONNEES / str(MILLESIME)


COLONNES_DECILES = {
    "ligne": "« 1 » à « 9 » (décile) ou « moyenne » (ligne « RFR par part moyen »)",
    "decile": "1 à 9 ; null pour la moyenne",
    "rfr_par_part_euros": "euros de RFR par part : valeur du décile (borne haute du dixième), ou moyenne",
}
COLONNES_CIBLE = {
    "id": "identifiant de la valeur, cité par le bloc chainage",
    "role": "« chainage » (entre dans la formule de la cible), « route_controle » (routes de contrôle du "
    "niveau), « non_residents » (retrait des non-résidents), « champ » (effectifs du champ) ou « ordre_de_grandeur » "
    "(contrôle non comparé)",
    "source": "identifiant de l'objet de provenance (n53, n41, n07, ircom2021, ircom2025, ir_rec)",
    "onglet": "onglet ou membre lu",
    "ligne": "libellé publié de la ligne",
    "colonne": "en-tête publié de la colonne",
    "valeur": "valeur publiée, pleine précision, dans l'unité de la colonne unite",
    "unite": "unité de la valeur",
}

# nom → (titre, usage, colonnes, mesures non nulles)
FICHIERS: dict[str, tuple[str, str, dict[str, str], list[str]]] = {
    "ircom_regions.json": (
        "IRCOM 2021 (revenus 2020) : foyers, RFR, salaires et pensions par zone et tranche de RFR",
        "marges de calage",
        v24.FICHIERS["ircom_regions.json"][2],
        v24.MESURES_REQUISES["ircom_regions.json"],
    ),
    "ircom_national.json": (
        "IRCOM 2021 (revenus 2020) : tranches de RFR au-delà de 100 000 €, total et non-résidents (DRESG), "
        "France entière",
        "marges de calage (hauts revenus)",
        v24.FICHIERS["ircom_national.json"][2],
        v24.MESURES_REQUISES["ircom_national.json"],
    ),
    "taux_marginal_2020.json": (
        "Nombre de foyers par taux marginal du barème, revenus 2020 (onglet 2020)",
        "témoins",
        v24.FICHIERS["taux_marginal_2024.json"][2],
        v24.MESURES_REQUISES["taux_marginal_2024.json"],
    ),
    "decl2042_cases.json": (
        "Cases de la déclaration n° 2042 utiles au complément de RFR, France entière (non-résidents compris), "
        "revenus 2020",
        "structure a priori de la population de 2020 et contrôle du complément de RFR (jamais une marge)",
        v24.FICHIERS["decl2042_cases.json"][2],
        [],  # une case absente de l'export de 2020 reste null (contrôlé à part)
    ),
    "dgfip_stat07_deciles_2020.json": (
        "Déciles de RFR par part fiscale en 2020 (DGFiP Statistiques n° 7, tableau 2)",
        "témoins",
        COLONNES_DECILES,
        ["rfr_par_part_euros"],
    ),
    "ir_2020_cible.json": (
        "Valeurs publiées du chaînage de la cible d'IR-2020 (n° 53, n° 41, IRCOM 2021 et 2025, cible d'IR-REC) et "
        "formule recopiée de l'épisode",
        "cible",
        COLONNES_CIBLE,
        ["valeur"],
    ),
}
PRODUCES = [f"validation/donnees/{MILLESIME}/{n}" for n in FICHIERS]

# --- bloc chainage : recopié du texte gelé de validation/episodes/IR-2020.yaml (cible.texte) ------------------
# Chaque valeur écrite garde le nombre de décimales du texte ; `texte` est la graphie de l'épisode (contrôlée).
VALEURS_ECRITES: dict[str, tuple[float, str]] = {
    "niveau_2025_n53_md": (101.704, "101,704 Md€"),
    "somme_variations_2021_2025_md": (19.600, "19,600 Md€"),
    "niveau_2020_national_md": (82.104, "82,104 Md€"),
    "route_controle_evolution_md": (82.100, "82,100 Md€"),
    "route_controle_n41_md": (82.146, "82,146 Md€"),
    "niveau_2024_n41_md": (98.843, "98,843 Md€"),
    "evolution_2025_n53_pct": (2.8639, "2,8639 %"),
    "impot_net_nr_2020_keuros": (664776, "664 776 milliers"),
    "niveau_2024_n53_md": (98.873, "98,873 Md€"),
    "cible_ir_rec_md": (97.917, "97,917 Md€"),
    "bareme_nr_2024_md": (0.956, "0,956 Md€"),
    "impot_net_nr_2024_keuros": (953414, "953 414 milliers"),
    "rapport_bareme_net_nr_2024": (1.0026, "1,0026"),
    "non_residents_2020_md": (0.667, "0,667 Md€"),
    "cible_md": (81.438, "81,438 Md€"),
    "incertitude_chainage_md": (0.25, "0,25 Md€"),
    "incertitude_non_residents_md": (0.20, "0,20 Md€"),
    "elargissement_md": (0.45, "0,45 Md€"),
}
FORMULE = [
    "niveau_2020_national_md = n53_t2_total_bareme / 1e9 − Σ n53_g1_bareme_2021 … n53_g1_bareme_2025",
    "route_controle_evolution_md = n53_t2_total_bareme / 1e9 / (1 + n53_t2_total_evolution / 100) − Σ "
    "n53_g1_bareme_2021 … n53_g1_bareme_2024",
    "route_controle_n41_md = n41_t2_total_bareme / 1e9 − Σ n41_g1_bareme_2021 … n41_g1_bareme_2024",
    "niveau_2024_n53_md = n53_t2_total_bareme / 1e9 / (1 + n53_t2_total_evolution / 100)",
    "bareme_nr_2024_md = niveau_2024_n53_md − ir_rec_cible / 1e9",
    "rapport_bareme_net_nr_2024 = bareme_nr_2024_md / (ircom2025_dinr_impot_net / 1e9), arrondi à 1,0026 "
    "(hypothèse de construction de l'épisode)",
    "non_residents_2020_md = ircom2021_dresg_impot_net / 1e9 × 1,0026",
    "cible_md = niveau_2020_national_md − non_residents_2020_md",
    "basse = cible_md × 0,97 − 0,45 ; haute = cible_md × 1,03 + 0,45 (± 3 % comme IR-REC, élargis de 0,25 Md€ "
    "pour le chaînage et de 0,20 Md€ pour les non-résidents), arrondies au millième",
]
FOURCHETTE = {"basse": 78.545, "haute": 84.331, "unite": "Md€"}


def bloc_chainage() -> dict:
    return {
        "renvoi": "validation/episodes/IR-2020.yaml, cible.texte (gelé le 2026-12-14 par econometre) ; valeurs "
        "recopiées sans modification, aucune recalculée par ce constructeur",
        "formule": FORMULE,
        "valeurs_ecrites": {k: {"valeur": val, "texte": t} for k, (val, t) in VALEURS_ECRITES.items()},
        "fourchette": FOURCHETTE,
    }


# --- lecture du cache ---------------------------------------------------------------------------------------


def _entree(source: str, fichier: str, sha256: str | None) -> dict:
    e = fetch.read_manifest(source).get(fichier)
    if e is None:
        raise ValueError(
            f"{source}/{fichier} absent du manifeste du cache (lancer `python -m pipeline fetch {source}`)"
        )
    if sha256 and e["sha256"] != sha256:
        raise ValueError(f"{source}/{fichier} : sha256 {e['sha256']} ≠ {sha256} (fichier republié : à revérifier)")
    return e


def _prov(id_: str | None, e: dict, registre: str, fichier: str, onglet: str, **plus) -> dict:
    out = {}
    if id_:
        out["id"] = id_
    out |= {"registre": registre, "url": e["url"], "sha256": e["sha256"], "octets": e["bytes"], "fichier": fichier}
    out |= {k: val for k, val in plus.items() if k != "onglet"}
    out["onglet"] = onglet
    return out


def _ircom_2025_national() -> tuple[list[dict], dict]:
    from ..sources import dgfip_ircom as ic

    e = _entree("dgfip_ircom", ic.FICHIER, None)
    import xlrd

    with zipfile.ZipFile(fetch.cache_dir("dgfip_ircom") / ic.FICHIER) as z:
        (nom,) = [n for n in z.namelist() if n.endswith("national/national.xls")]
        b = xlrd.open_workbook(file_contents=z.read(nom))
    s = b.sheets()[0]
    return ic.lire_bloc([s.row_values(i) for i in range(s.nrows)]), e


def entrees() -> dict:
    """Tout ce que lit `construire`, depuis le cache (lève si un fichier manque ou a changé)."""
    from ..sources import dgfip_ir_2042 as d2042
    from ..sources import dgfip_ir_stats as st
    from ..sources import dgfip_ircom_2020 as i20
    from ..sources import dgfip_stat_ir as pub

    out: dict = {}
    e = _entree("dgfip_ircom_2020", i20.FICHIER, i20.SHA256)
    out["ircom2021"] = (*i20.lire_archive((fetch.cache_dir("dgfip_ircom_2020") / i20.FICHIER).read_bytes()), e)
    out["ircom2025"] = _ircom_2025_national()
    out["publications"] = {}
    for c in pub.CLASSEURS:
        e = _entree("dgfip_stat_ir", c.fichier, c.sha256)
        out["publications"][c.numero] = (
            pub.lire_classeur(c, (fetch.cache_dir("dgfip_stat_ir") / c.fichier).read_bytes()),
            e,
        )
    tm = st.Classeur(st.TAUX_MARGINAL.node, st.TAUX_MARGINAL.fichier, st.TAUX_MARGINAL.registre, "2020", "FR", "")
    e = _entree("dgfip_ir_stats", tm.fichier, None)
    lignes = list(xlsx.read_rows(io.BytesIO((fetch.cache_dir("dgfip_ir_stats") / tm.fichier).read_bytes()), "2020"))
    out["taux_marginal"] = (st.lire_taux_marginal(lignes, tm), e, tm)
    f2042, sha2042 = d2042.HISTORIQUE[MILLESIME]
    e = _entree("dgfip_ir_2042", f2042, sha2042)
    texte = (fetch.cache_dir("dgfip_ir_2042") / f2042).read_text(encoding="utf-8")
    out["decl2042"] = (d2042.lire_export(texte, MILLESIME), e, f2042)
    p = paths.VALIDATION_DONNEES / "ir_rec_cible.json"
    out["ir_rec"] = (json.loads(p.read_text(encoding="utf-8")), p.read_bytes())
    return out


# --- construction -------------------------------------------------------------------------------------------


def _entete(nom: str, provenance: list[dict], extraction: str) -> dict:
    titre, usage, colonnes, _ = FICHIERS[nom]
    return {
        "format": PREFIXE + nom.removesuffix(".json"),
        "version_format": 1,
        "titre": titre,
        "episode": EPISODE,
        "usage": usage,
        "provenance": provenance,
        "extraction": extraction,
        "colonnes": colonnes,
    }


def _garder(ligne: dict, nom: str) -> dict:
    return {c: ligne[c] for c in FICHIERS[nom][2]}


def _valeur(pubs: list[dict], onglet: str, ligne: str, entete: str) -> float:
    r = [x for x in pubs if x["onglet"] == onglet and x["ligne"] == ligne and x["entete"] == entete]
    if len(r) != 1 or r[0]["valeur"] is None:
        raise ValueError(f"valeur publiée introuvable : {onglet} / {ligne} / {entete}")
    return r[0]["valeur"]


def construire(ent: dict) -> dict[str, dict]:
    from ..sources import dgfip_ir_2042 as d2042
    from ..sources import dgfip_ircom as ic
    from ..sources import dgfip_ircom_2020 as i20
    from ..sources import dgfip_stat_ir as pub

    out: dict[str, dict] = {}
    national, regions, lus, e21 = ent["ircom2021"]
    regionaux = [m for m in lus if m.startswith(i20.MEMBRE_REGIONAL)]

    # 1. IRCOM 2021 régional.
    nom = "ircom_regions.json"
    out[nom] = {
        **_entete(
            nom,
            [
                {
                    **_prov(None, e21, i20.REGISTRE, i20.FICHIER, "un onglet par zone, nommé comme zone_ircom"),
                    "membre": i20.MEMBRE_REGIONAL,
                    "membres": regionaux,
                }
            ],
            "Archive IRCOM 2021, regional.zip (archive incluse) : 13 régions, dom.xls (zone DM, territoire FRY) et "
            "b31.xls (zone ET, non-résidents, territoire null), lignes « tranche » et « Total » ; mêmes colonnes "
            "que validation/donnees/ircom_regions.json (impôt net et foyers imposés retirés). Montants convertis "
            "des milliers d'euros publiés en euros entiers.",
        ),
        "lignes": [_garder(r, nom) for r in regions if r["niveau"] in ("tranche", "total")],
    }

    # 2. IRCOM 2021 national, rangs 7 à 27.
    nom = "ircom_national.json"
    out[nom] = {
        **_entete(
            nom,
            [_prov(None, e21, i20.REGISTRE, i20.FICHIER, "nat", membre=i20.MEMBRE_NATIONAL)],
            "Archive IRCOM 2021, national.xls, rangs 7 à 27 (« Plus de 100 000 dont: », les 18 tranches de "
            "100 001 à plus de 9 000 000 €, Total, « Dont non-résidents (DRESG) »), colonnes nb_foyers et "
            "rfr_euros ; mêmes rangs et colonnes que validation/donnees/ircom_national.json.",
        ),
        "lignes": [_garder(r, nom) for r in national if 7 <= r["rang"] <= 27],
    }

    # 3. Taux marginal, onglet 2020.
    nom = "taux_marginal_2020.json"
    tm, etm, ctm = ent["taux_marginal"]
    tranches = [r for r in tm if r["niveau"] == "tranche"]
    total = next(r for r in tm if r["niveau"] == "total")
    if abs(sum(r["nb_foyers_milliers"] for r in tranches) - total["nb_foyers_milliers"]) > 0.01:
        raise ValueError("taux marginal 2020 : somme des tranches ≠ ligne TOTAL")
    out[nom] = {
        **_entete(
            nom,
            [_prov(None, etm, ctm.registre, ctm.fichier, ctm.onglet)],
            "Classeur nid_25519 (le même fichier que pour 2024, data/cache/dgfip_ir_stats/), onglet 2020, les 5 "
            f"lignes « tranche » (ligne TOTAL, {total['nb_foyers_milliers']} milliers, et colonne d'impôt net "
            "retirées ; somme des tranches = TOTAL, contrôlé à la construction). Les foyers au taux minimum "
            "(non-résidents) sont exclus par la DGFiP (note 1 du tableau).",
        ),
        "lignes": [_garder(r, nom) for r in tranches],
    }

    # 4. Déclaration n° 2042, revenus 2020.
    nom = "decl2042_cases.json"
    cases, e42, f42 = ent["decl2042"]
    par = {r["case"]: r for r in cases}
    lignes, absentes = [], []
    for groupe, codes in CASES_2042.items():
        for c in codes:
            r = par.get(c)
            if r is None:
                absentes.append(c)
                lignes.append({"case": c, "groupe": groupe, "libelle": None, "nombre": None, "montant": None})
            else:
                lignes.append(
                    {
                        "case": c,
                        "groupe": groupe,
                        "libelle": r["libelle"],
                        "nombre": r["nombre"],
                        "montant": r["montant"],
                    }
                )
    out[nom] = {
        **_entete(
            nom,
            [
                {
                    **_prov(None, e42, d2042.REGISTRE, f42, "export JSON"),
                    "filtre": f"annee = {MILLESIME}",
                }
            ],
            f"Export JSON de l'API, revenus {MILLESIME} (data/cache/dgfip_ir_2042/{f42}), "
            f"{sum(len(c) for c in CASES_2042.values())} cases dans les groupes et l'ordre de "
            "validation/donnees/decl2042_cases.json (CASES_2042 du constructeur validation) ; valeurs et libellés "
            f"tels que publiés pour {MILLESIME}. Cases absentes de l'export de {MILLESIME} (libellé, nombre et "
            f"montant null, jamais zéro) : {', '.join(absentes) or 'aucune'}. Une case présente les deux années "
            "peut avoir changé de libellé ou de sens entre 2020 et 2024 (libellés de 2020 conservés pour "
            "l'interprétation) ; le check() liste les libellés qui diffèrent du fichier de 2024. Aucune case "
            "d'impôt.",
        ),
        "lignes": lignes,
    }

    # 5. Déciles de RFR par part, n° 7.
    nom = "dgfip_stat07_deciles_2020.json"
    p07, e07 = ent["publications"][7]
    t2 = [r for r in p07 if r["onglet"] == "Tableau 2"]
    lignes = []
    for r in t2:
        decile = int(r["ligne"]) if r["ligne"].isdigit() else None
        lignes.append(
            {
                "ligne": r["ligne"] if decile else "moyenne",
                "decile": decile,
                "rfr_par_part_euros": r["valeur"],
            }
        )
    out[nom] = {
        **_entete(
            nom,
            [_prov(None, e07, pub.N07.registre, pub.N07.fichier, "Tableau 2")],
            "Classeur du n° 7, onglet « Tableau 2 », colonne « Valeur du décile en 2020 (en €) », lignes 1 à 9 et "
            "« RFR par part moyen » ; colonnes d'évolution retirées. « Un décile correspond ici à 10 % de "
            "l'ensemble des foyers fiscaux, classés par niveau de RFR par part fiscale » (note du tableau) ; "
            "champ : ensemble des foyers fiscaux déclarant l'IR, non-résidents compris.",
        ),
        "lignes": lignes,
    }

    # 6. Cible : valeurs publiées du chaînage, et bloc recopié de l'épisode.
    nom = "ir_2020_cible.json"
    p53, e53 = ent["publications"][53]
    p41, e41 = ent["publications"][41]
    nat25, e25 = ent["ircom2025"]
    cible_ir_rec, octets_ir_rec = ent["ir_rec"]
    lignes = []

    def ajouter(id_, role, source, onglet, ligne, colonne, valeur, unite):
        lignes.append(
            {
                "id": id_,
                "role": role,
                "source": source,
                "onglet": onglet,
                "ligne": ligne,
                "colonne": colonne,
                "valeur": valeur,
                "unite": unite,
            }
        )

    for n, pubs, annees in ((53, p53, range(2021, 2026)), (41, p41, range(2021, 2025))):
        t2c = [r for r in pubs if r["onglet"] == "Tableau 2"]
        role = "chainage" if n == 53 else "route_controle"
        ajouter(
            f"n{n}_t2_total_bareme", role, f"n{n}", "Tableau 2", "Total", t2c[0]["entete"], t2c[0]["valeur"], "euros"
        )
        if n == 53:
            ajouter(
                "n53_t2_total_evolution",
                "route_controle",
                "n53",
                "Tableau 2",
                "Total",
                t2c[1]["entete"],
                t2c[1]["valeur"],
                "% (sur un an)",
            )
        g1 = {r["ligne"][:4]: r for r in pubs if r["onglet"] == "Graphique 1"}
        for a in annees:
            r = g1[str(a)]
            ajouter(
                f"n{n}_g1_bareme_{a}",
                role,
                f"n{n}",
                "Graphique 1",
                r["ligne"],
                r["entete"],
                r["valeur"],
                "Md€ (variation sur un an)",
            )
    tot = next(r for r in national if r["niveau"] == "total")
    dresg = next(r for r in national if r["niveau"] == "dont_non_residents")
    col_foyers, col_impot = "Nombre de foyers fiscaux", "Impôt net (total)*"
    ajouter(
        "ircom2021_total_foyers",
        "champ",
        "ircom2021",
        i20.MEMBRE_NATIONAL,
        tot["tranche_libelle"],
        col_foyers,
        tot["nb_foyers"],
        "foyers fiscaux",
    )
    ajouter(
        "ircom2021_dresg_foyers",
        "champ",
        "ircom2021",
        i20.MEMBRE_NATIONAL,
        dresg["tranche_libelle"],
        col_foyers,
        dresg["nb_foyers"],
        "foyers fiscaux",
    )
    ajouter(
        "ircom2021_dresg_impot_net",
        "non_residents",
        "ircom2021",
        i20.MEMBRE_NATIONAL,
        dresg["tranche_libelle"],
        col_impot,
        dresg["impot_net_euros"],
        "euros (milliers d'euros publiés × 1 000)",
    )
    ajouter(
        "ircom2021_total_impot_net",
        "ordre_de_grandeur",
        "ircom2021",
        i20.MEMBRE_NATIONAL,
        tot["tranche_libelle"],
        col_impot,
        tot["impot_net_euros"],
        "euros (milliers d'euros publiés × 1 000)",
    )
    dinr = next(r for r in nat25 if r["niveau"] == "dont_non_residents")
    ajouter(
        "ircom2025_dinr_impot_net",
        "non_residents",
        "ircom2025",
        "national/national.xls",
        dinr["tranche_libelle"],
        col_impot,
        dinr["impot_net_euros"],
        "euros (milliers d'euros publiés × 1 000)",
    )
    ajouter(
        "ir_rec_cible",
        "non_residents",
        "ir_rec",
        "lignes",
        "somme des 14 territoires",
        "redevables_milliers × 1 000 × parts_moyen × impot_bareme_moyen_par_part_keuros × 1 000",
        round(v24._somme_cible(cible_ir_rec["lignes"])),
        "euros",
    )
    p07g = next(r for r in p07 if r["onglet"] == "Graphique 1")
    p07t3 = next(r for r in p07 if r["onglet"] == "Tableau 3")
    ajouter(
        "n07_g1_emission_2020",
        "ordre_de_grandeur",
        "n07",
        "Graphique 1",
        p07g["ligne"],
        p07g["entete"],
        p07g["valeur"],
        "Md€",
    )
    ajouter(
        "n07_t3_rici_total",
        "ordre_de_grandeur",
        "n07",
        "Tableau 3",
        p07t3["ligne"],
        p07t3["entete"],
        p07t3["valeur"],
        "Md€",
    )

    provenance = [
        _prov("n53", e53, pub.N53.registre, pub.N53.fichier, "Tableau 2, Graphique 1"),
        _prov("n41", e41, pub.N41.registre, pub.N41.fichier, "Tableau 2, Graphique 1"),
        _prov("n07", e07, pub.N07.registre, pub.N07.fichier, "Graphique 1, Tableau 3"),
        _prov("ircom2021", e21, i20.REGISTRE, i20.FICHIER, "nat", membre=i20.MEMBRE_NATIONAL),
        _prov("ircom2025", e25, ic.DgfipIrcom.info.registre, ic.FICHIER, "nat", membre="national/national.xls"),
        {
            "id": "ir_rec",
            "registre": None,
            "url": None,
            "sha256": hashlib.sha256(octets_ir_rec).hexdigest(),
            "octets": len(octets_ir_rec),
            "fichier": "validation/donnees/ir_rec_cible.json",
            "onglet": "lignes",
            "note": "cible gelée d'IR-REC (validation/episodes/IR-REC.yaml) : somme du fichier, dont la provenance "
            "cite les 14 classeurs PAR_003 régionaux et leurs entrées du registre",
        },
    ]
    out[nom] = {
        **_entete(
            nom,
            provenance,
            "Valeurs publiées à pleine précision, dans l'unité de la colonne unite : n° 53 et n° 41, tableau 2, "
            "ligne « Total », colonne « Impôt au barème » (l'en-tête dit « Montant (en Md€) », la cellule contient "
            "des euros) et graphique 1, colonne « Impôt au barème » (variations annuelles en Md€) ; IRCOM 2021, "
            "lignes « Total » et « Dont non-résidents (DRESG) » ; IRCOM 2025, ligne DINR ; cible d'IR-REC, somme de "
            "validation/donnees/ir_rec_cible.json ; contrôles d'ordre de grandeur du n° 7. Le bloc chainage "
            "recopie la formule et les valeurs écrites de l'épisode : aucune n'est calculée ici.",
        ),
        "lignes": lignes,
        "chainage": bloc_chainage(),
    }
    return out


def build() -> None:
    d = dossier()
    for nom, contenu in construire(entrees()).items():
        texte = dumps(contenu)
        atomic_write_text(d / nom, texte)
        print(f"    → validation/donnees/{MILLESIME}/{nom} ({len(texte.encode('utf-8')) / 1e3:.1f} ko)")


# --- contrôles ----------------------------------------------------------------------------------------------


def _registre() -> dict[str, dict]:
    return {e["id"]: e for e in yaml.safe_load(paths.REGISTRE_SOURCES.read_text(encoding="utf-8")) or []}


def _episode() -> dict | None:
    p = paths.EPISODES / f"{EPISODE}.yaml"
    return yaml.safe_load(p.read_text(encoding="utf-8")) if p.exists() else None


SOURCE_DU_FICHIER = {
    "ircom-2021-revenus-2020.zip": "dgfip_ircom_2020",
    "ircom-2025-revenus-2024.zip": "dgfip_ircom",
    "nid_25519_ir_taux_marginal.xlsx": "dgfip_ir_stats",
    "ir-declarations-2042-nat-2020.json": "dgfip_ir_2042",
    "dgfip_statistiques_07_mai2022.xlsx": "dgfip_stat_ir",
    "dgfip_stat_41.xlsx": "dgfip_stat_ir",
    "dgfip_stat_53_ir_2025.xlsx": "dgfip_stat_ir",
}


def _controle_provenance(nom: str, d: dict, registre: dict) -> list[tuple[str, str]]:
    out = []
    prov = d.get("provenance") or []
    if not prov:
        return [("ECHEC", f"{nom} : provenance absente")]
    for p in prov:
        if p.get("id") == "ir_rec":
            q = paths.VALIDATION_DONNEES / "ir_rec_cible.json"
            if q.exists() and hashlib.sha256(q.read_bytes()).hexdigest() != p.get("sha256"):
                out.append(("ECHEC", f"{nom} : validation/donnees/ir_rec_cible.json a changé depuis la construction"))
            continue
        for cle in ("registre", "url", "sha256", "octets", "fichier", "onglet"):
            if p.get(cle) in (None, ""):
                out.append(("ECHEC", f"{nom} : provenance sans {cle} ({p.get('fichier')})"))
        if not re.fullmatch(r"[0-9a-f]{64}", str(p.get("sha256", ""))) or not isinstance(p.get("octets"), int):
            out.append(("ECHEC", f"{nom} : {p.get('fichier')} : sha256 ou taille invalide"))
        e = registre.get(p.get("registre"))
        if e is None:
            out.append(("ECHEC", f"{nom} : entrée {p.get('registre')!r} absente de sources/registre.yaml"))
            continue
        if e.get("statut") != "verifiee":
            out.append(("NOTE", f"{nom} : {p['registre']} au statut {e.get('statut')}"))
        if "confirmer" in str(e.get("licence", "")).lower():
            out.append(("NOTE", f"{nom} : licence de {p['registre']} à confirmer par conformite"))
        notes_sha = set(re.findall(r"\b[0-9a-f]{64}\b", str(e.get("note", ""))))
        if notes_sha and p.get("sha256") not in notes_sha:
            out.append(
                ("ALERTE", f"{nom} : sha256 de {p.get('fichier')} absent de la note du registre {p['registre']}")
            )
        source = SOURCE_DU_FICHIER.get(p.get("fichier"))
        man = fetch.read_manifest(source) if source else {}
        if man and man.get(p["fichier"], {}).get("sha256") not in (None, p["sha256"]):
            out.append(("ECHEC", f"{nom} : {p['fichier']} : sha256 ≠ manifeste du cache (reconstruire)"))
    return out


def _controle_structure(nom: str, d: dict, registre: dict) -> list[tuple[str, str]]:
    titre, usage, colonnes, mesures = FICHIERS[nom]
    if d.get("format") != PREFIXE + nom.removesuffix(".json") or d.get("version_format") != 1:
        return [("ECHEC", f"{nom} : format {d.get('format')!r} inattendu")]
    out = []
    for cle, attendu in (("titre", titre), ("episode", EPISODE), ("usage", usage)):
        if d.get(cle) != attendu:
            out.append(("ECHEC", f"{nom} : {cle} {d.get(cle)!r} ≠ {attendu!r}"))
    if not d.get("extraction"):
        out.append(("ECHEC", f"{nom} : clé extraction absente"))
    if list(d.get("colonnes", {})) != list(colonnes):
        out.append(("ECHEC", f"{nom} : colonnes {list(d.get('colonnes', {}))} ≠ contrat {list(colonnes)}"))
    out += _controle_provenance(nom, d, registre)
    lignes = d.get("lignes")
    if not isinstance(lignes, list) or not lignes:
        return out + [("ECHEC", f"{nom} : aucune ligne")]
    for k, ligne in enumerate(lignes):
        if list(ligne) != list(colonnes):
            out.append(("ECHEC", f"{nom} : ligne {k} : clés {list(ligne)} ≠ colonnes"))
            break
        nuls = [c for c in mesures if ligne[c] is None]
        if nuls:
            out.append(("ECHEC", f"{nom} : ligne {k} : valeurs absentes {nuls}"))
            break
    return out


def _controle_ircom(d: dict[str, dict]) -> list[tuple[str, str]]:
    out = []
    reg, nat = d.get("ircom_regions.json"), d.get("ircom_national.json")
    if reg:
        zones = defaultdict(list)
        for r in reg["lignes"]:
            zones[r["zone_ircom"]].append(r)
        if len(zones) != 15 or any(len(z) != 9 for z in zones.values()):
            out.append(("ECHEC", f"ircom_regions.json : {len(zones)} zones, 15 × 9 lignes attendues"))
        for z, lignes in zones.items():
            tot = [r for r in lignes if r["niveau"] == "total"]
            for m in FICHIERS["ircom_regions.json"][3]:
                if len(tot) != 1 or sum(r[m] for r in lignes if r["niveau"] == "tranche") != tot[0][m]:
                    out.append(("ECHEC", f"ircom_regions.json : zone {z} : somme des tranches {m} ≠ total"))
        et = zones.get("ET", [])
        if not et or any(r["territoire"] is not None or r["cog_region"] is not None for r in et):
            out.append(("ECHEC", "ircom_regions.json : zone ET (non-résidents) absente ou rattachée à un territoire"))
        terr = sorted({r["territoire"] for r in reg["lignes"] if r["territoire"]})
        from ..core import nomenclatures

        jeu = sorted(t["id"] for t in nomenclatures.territoires()["territoires"])
        if terr != jeu:
            out.append(("ECHEC", f"ircom_regions.json : territoires {terr} ≠ territoires du jeu {jeu}"))
        residents = sum(r["nb_foyers"] for r in reg["lignes"] if r["niveau"] == "total" and r["zone_ircom"] != "ET")
        rfr_res = sum(r["rfr_euros"] for r in reg["lignes"] if r["niveau"] == "total" and r["zone_ircom"] != "ET")
        out.append(("OK", f"ircom_regions.json : 14 zones résidentes, {residents} foyers, RFR {rfr_res} €"))
    if nat:
        rangs = [r["rang"] for r in nat["lignes"]]
        niv = {r["rang"]: r["niveau"] for r in nat["lignes"]}
        if rangs != list(range(7, 28)) or (niv.get(7), niv.get(26), niv.get(27)) != (
            "sous_total",
            "total",
            "dont_non_residents",
        ):
            return out + [("ECHEC", f"ircom_national.json : rangs {rangs} ou niveaux inattendus")]
        for m in ("nb_foyers", "rfr_euros"):
            if sum(r[m] for r in nat["lignes"] if r["niveau"] == "tranche") != nat["lignes"][0][m]:
                out.append(("ECHEC", f"ircom_national.json : somme des tranches > 100 000 € ({m}) ≠ sous-total"))
        if reg:
            for m in ("nb_foyers", "rfr_euros"):
                tot = next(r for r in nat["lignes"] if r["rang"] == 26)[m]
                s = sum(r[m] for r in reg["lignes"] if r["niveau"] == "total")
                if tot != s:
                    out.append(("ECHEC", f"ircom_national.json : total {m} {tot} ≠ somme des 15 zones {s}"))
            et = next(r for r in reg["lignes"] if r["zone_ircom"] == "ET" and r["niveau"] == "total")
            dresg = next(r for r in nat["lignes"] if r["rang"] == 27)
            if (et["nb_foyers"], et["rfr_euros"]) != (dresg["nb_foyers"], dresg["rfr_euros"]):
                out.append(("ECHEC", "ircom_national.json : ligne DRESG ≠ total de la zone ET"))
    return out


def _controle_taux_marginal(d: dict[str, dict], episode: dict | None) -> list[tuple[str, str]]:
    tm = d.get("taux_marginal_2020.json")
    if not tm:
        return []
    out = []
    if [r["tranche_marginale"] for r in tm["lignes"]] != [1, 2, 3, 4, 5]:
        return [("ECHEC", "taux_marginal_2020.json : tranches 1 à 5 attendues")]
    if [round(r["taux_marginal"], 6) for r in tm["lignes"]] != [0.0, 0.11, 0.30, 0.41, 0.45]:
        out.append(("ECHEC", "taux_marginal_2020.json : taux marginaux inattendus"))
    temoins = [t for t in (episode or {}).get("temoins", []) if t["id"].startswith("foyers_taux_marginal_")]
    if len(temoins) == 5:
        for r, t in zip(tm["lignes"], temoins, strict=True):
            n = r["nb_foyers_milliers"] * 1000
            if not t["cible"]["basse"] <= n <= t["cible"]["haute"]:
                out.append(("ECHEC", f"taux_marginal_2020.json : {n:.0f} foyers hors du témoin {t['id']}"))
            libelle = re.search(r"ligne « ([^»]+) »", t["source"]["tableau"])
            if libelle and libelle.group(1).replace(" ", " ") != r["quotient_libelle"].replace(" ", " "):
                out.append(
                    ("ALERTE", f"taux_marginal_2020.json : libellé {r['quotient_libelle']!r} ≠ témoin {t['id']}")
                )
    else:
        out.append(("NOTE", "taux_marginal_2020.json : témoins de l'épisode non retrouvés, non recontrôlés"))
    total = sum(r["nb_foyers_milliers"] for r in tm["lignes"])
    out.append(("OK", f"taux_marginal_2020.json : 5 tranches, {total:.3f} milliers de foyers"))
    return out


def _controle_2042(d: dict[str, dict]) -> list[tuple[str, str]]:
    nom = "decl2042_cases.json"
    p = d.get(nom)
    if not p:
        return []
    attendu = [(g, c) for g, codes in CASES_2042.items() for c in codes]
    if [(r["groupe"], r["case"]) for r in p["lignes"]] != attendu:
        return [("ECHEC", f"{nom} : cases ou groupes ≠ liste du constructeur validation (CASES_2042)")]
    out = []
    absentes, lib_diff = [], []
    for r in p["lignes"]:
        vals = (r["libelle"], r["nombre"], r["montant"])
        if all(x is None for x in vals):
            absentes.append(r["case"])
        elif any(x is None for x in vals):
            out.append(("ECHEC", f"{nom} : case {r['case']} partiellement renseignée"))
        elif r["nombre"] < 0 or r["montant"] < 0:
            out.append(("ECHEC", f"{nom} : case {r['case']} négative"))
    if absentes and absentes[0] not in str(p.get("extraction", "")):
        out.append(("ECHEC", f"{nom} : cases absentes {absentes} non citées dans extraction"))
    p24 = paths.VALIDATION_DONNEES / nom
    if p24.exists():
        lib24 = {r["case"]: r["libelle"] for r in json.loads(p24.read_text(encoding="utf-8"))["lignes"]}
        lib_diff = [r["case"] for r in p["lignes"] if r["libelle"] is not None and r["libelle"] != lib24.get(r["case"])]
    reg = d.get("ircom_regions.json")
    if reg:
        decl, ircom, ecart = ecart_salaires(p["lignes"], reg["lignes"], MILLESIME)
        groupes = " + ".join(SALAIRES_COMPRIS_IRCOM[MILLESIME])
        out.append(
            (
                "OK" if ecart <= TOLERANCE_SALAIRES else "ALERTE",
                f"{nom} : salaires imposables + {groupes} {decl} € ; IRCOM 2021 (15 zones) {ircom} € "
                f"(écart {ecart:.3%})",
            )
        )
    out.append(
        (
            "NOTE",
            f"{nom} : {len(absentes)} cases absentes de l'export de {MILLESIME} ({', '.join(absentes)}) ; "
            f"{len(lib_diff)} libellés différents de ceux de 2024 (sens à vérifier par eco-fiscalite avant usage)",
        )
    )
    return out


def ecart_salaires(lignes_2042: list[dict], lignes_ircom: list[dict], millesime: int) -> tuple[int, int, float]:
    """(salaires de la déclaration 2042 au sens d'IRCOM du millésime, salaires d'IRCOM des 15 zones, écart relatif).

    Salaires 2042 = groupe salaires_imposables + groupes de SALAIRES_COMPRIS_IRCOM[millesime] ; une case absente
    (null) compte pour rien."""
    groupes = ("salaires_imposables", *SALAIRES_COMPRIS_IRCOM[millesime])
    decl = sum(r["montant"] or 0 for r in lignes_2042 if r["groupe"] in groupes)
    ircom = sum(r["salaires_euros"] for r in lignes_ircom if r["niveau"] == "total")
    return decl, ircom, abs(decl - ircom) / ircom


def _controle_deciles(d: dict[str, dict], episode: dict | None) -> list[tuple[str, str]]:
    nom = "dgfip_stat07_deciles_2020.json"
    p = d.get(nom)
    if not p:
        return []
    lignes = p["lignes"]
    if [r["ligne"] for r in lignes] != [str(k) for k in range(1, 10)] + ["moyenne"] or [
        r["decile"] for r in lignes
    ] != [*range(1, 10), None]:
        return [("ECHEC", f"{nom} : lignes 1 à 9 et moyenne attendues")]
    out = []
    val = [r["rfr_par_part_euros"] for r in lignes[:9]]
    if val != sorted(val) or len(set(val)) != 9:
        out.append(("ECHEC", f"{nom} : déciles non strictement croissants"))
    for t in (episode or {}).get("temoins", []):
        m = re.match(r"foyers_sous_decile_(\d)_rfr_par_part", t["id"])
        if not m:
            continue
        k = int(m.group(1))
        ecrit = re.search(r"\(([0-9  ]+(?:,[0-9]+)?) €\)", t["grandeur"])
        if ecrit:
            v = float(ecrit.group(1).replace(" ", "").replace(" ", "").replace(",", "."))
            if v != val[k - 1]:
                out.append(("ECHEC", f"{nom} : décile {k} = {val[k - 1]} ≠ témoin {t['id']} ({v})"))
    out.append(("OK", f"{nom} : déciles 1 à 9 de {val[0]} à {val[-1]} €, moyenne {lignes[-1]['rfr_par_part_euros']} €"))
    return out


def _md(x: float) -> float:
    return x / 1e9


def recalcul(lignes: list[dict]) -> dict[str, float]:
    """Le calcul écrit dans l'épisode (FORMULE), refait sur les valeurs publiées du fichier, sans arrondi
    intermédiaire sauf le rapport 1,0026 que l'épisode fixe. Sert seulement à contrôler la copie."""
    v = {r["id"]: r["valeur"] for r in lignes}
    t53 = _md(v["n53_t2_total_bareme"])
    n2024 = t53 / (1 + v["n53_t2_total_evolution"] / 100)
    g53 = [v[f"n53_g1_bareme_{a}"] for a in range(2021, 2026)]
    g41 = [v[f"n41_g1_bareme_{a}"] for a in range(2021, 2025)]
    rapport_ecrit = VALEURS_ECRITES["rapport_bareme_net_nr_2024"][0]
    out = {
        "niveau_2025_n53_md": t53,
        "somme_variations_2021_2025_md": sum(g53),
        "niveau_2020_national_md": t53 - sum(g53),
        "route_controle_evolution_md": n2024 - sum(g53[:4]),
        "route_controle_n41_md": _md(v["n41_t2_total_bareme"]) - sum(g41),
        "niveau_2024_n41_md": _md(v["n41_t2_total_bareme"]),
        "evolution_2025_n53_pct": v["n53_t2_total_evolution"],
        "impot_net_nr_2020_keuros": v["ircom2021_dresg_impot_net"] / 1000,
        "niveau_2024_n53_md": n2024,
        "cible_ir_rec_md": _md(v["ir_rec_cible"]),
        "bareme_nr_2024_md": n2024 - _md(v["ir_rec_cible"]),
        "impot_net_nr_2024_keuros": v["ircom2025_dinr_impot_net"] / 1000,
        "rapport_bareme_net_nr_2024": (n2024 - _md(v["ir_rec_cible"])) / _md(v["ircom2025_dinr_impot_net"]),
        "non_residents_2020_md": _md(v["ircom2021_dresg_impot_net"]) * rapport_ecrit,
    }
    out["cible_md"] = out["niveau_2020_national_md"] - out["non_residents_2020_md"]
    return out


def _decimales(texte: str) -> int:
    m = re.search(r",(\d+)", texte)
    return len(m.group(1)) if m else 0


def _controle_cible(d: dict[str, dict], episode: dict | None) -> list[tuple[str, str]]:
    nom = "ir_2020_cible.json"
    p = d.get(nom)
    if not p:
        return []
    out = []
    if p.get("chainage") != bloc_chainage():
        out.append(("ECHEC", f"{nom} : bloc chainage ≠ valeurs recopiées de l'épisode (constructeur)"))
    ids = [r["id"] for r in p["lignes"]]
    if len(set(ids)) != len(ids):
        out.append(("ECHEC", f"{nom} : identifiants en double"))
    sources = {q.get("id") for q in p.get("provenance", [])}
    if any(r["source"] not in sources for r in p["lignes"]):
        out.append(("ECHEC", f"{nom} : ligne dont la source n'est pas dans la provenance"))
    try:
        calc = recalcul(p["lignes"])
    except KeyError as exc:
        return out + [("ECHEC", f"{nom} : valeur {exc} absente")]
    for k, (ecrit, texte) in VALEURS_ECRITES.items():
        if k not in calc:
            continue
        route = k.startswith("route_controle")
        tol = (TOLERANCE_ROUTES_MD if route else 0.5 * 10 ** -_decimales(texte)) + 1e-9
        if abs(calc[k] - ecrit) > tol:
            out.append(
                ("ECHEC", f"{nom} : {k} = {calc[k]:.6f} d'après les valeurs publiées ≠ {texte} écrit (± {tol:g})")
            )
    c = VALEURS_ECRITES["cible_md"][0]
    e = VALEURS_ECRITES["elargissement_md"][0]
    if (round(c * 0.97 - e, 3), round(c * 1.03 + e, 3)) != (FOURCHETTE["basse"], FOURCHETTE["haute"]):
        out.append(("ECHEC", f"{nom} : fourchette {FOURCHETTE} ≠ cible ± (3 % + {e} Md€)"))
    if episode:
        ec = episode.get("cible", {})
        if (ec.get("basse"), ec.get("haute"), ec.get("unite")) != (FOURCHETTE["basse"], FOURCHETTE["haute"], "Md€"):
            out.append(("ECHEC", f"{nom} : fourchette ≠ cible gelée de {EPISODE}.yaml"))
        texte = re.sub(r"\s+", " ", str(ec.get("texte", ""))).replace(" ", " ")
        manquants = [t for _, t in VALEURS_ECRITES.values() if t.replace(" ", " ") not in texte]
        if manquants:
            out.append(("ECHEC", f"{nom} : valeurs écrites absentes du texte de l'épisode : {manquants}"))
    else:
        out.append(("NOTE", f"{nom} : épisode {EPISODE} absent, chainage non recoupé avec le texte gelé"))
    out.append(
        (
            "OK",
            f"{nom} : {len(p['lignes'])} valeurs publiées ; le calcul écrit dans l'épisode, refait sur elles, "
            f"redonne chaque valeur écrite à son arrondi (cible {calc['cible_md']:.4f} Md€ pour "
            f"{VALEURS_ECRITES['cible_md'][1]} écrit)",
        )
    )
    return out


def _cache_complet() -> bool:
    try:
        entrees()
    except (ValueError, FileNotFoundError, OSError):
        return False
    return True


def check(jeu_dir: Path) -> list[tuple[str, str]]:
    """Contrôle validation/donnees/2020/ (jeu_dir n'est pas lu : ces fichiers ne vont pas au jeu)."""
    dos = dossier()
    registre, episode = _registre(), _episode()
    out, donnees = [], {}
    for nom in FICHIERS:
        p = dos / nom
        if not p.exists():
            out.append(("ECHEC", f"validation/donnees/{MILLESIME}/{nom} absent (`python -m pipeline validation_2020`)"))
            continue
        if p.stat().st_size > TAILLE_MAX:
            out.append(("ECHEC", f"{nom} : {p.stat().st_size} octets > budget de {TAILLE_MAX}"))
        d = json.loads(p.read_text(encoding="utf-8"))
        res = _controle_structure(nom, d, registre)
        out += res
        if not any(n == "ECHEC" for n, _ in res):
            donnees[nom] = d
    out += _controle_ircom(donnees)
    out += _controle_taux_marginal(donnees, episode)
    out += _controle_2042(donnees)
    out += _controle_deciles(donnees, episode)
    out += _controle_cible(donnees, episode)
    if _cache_complet():
        for nom, contenu in construire(entrees()).items():
            p = dos / nom
            if p.exists() and p.read_text(encoding="utf-8") != dumps(contenu):
                out.append(
                    (
                        "ECHEC",
                        f"{MILLESIME}/{nom} n'est pas à jour avec le cache (`python -m pipeline validation_2020`)",
                    )
                )
    else:
        out.append(("NOTE", f"validation/donnees/{MILLESIME} : cache absent, fraîcheur non recontrôlée"))
    if not any(n == "ECHEC" for n, _ in out):
        taille = sum((dos / n).stat().st_size for n in FICHIERS)
        out.append(("OK", f"validation/donnees/{MILLESIME} : {len(FICHIERS)} fichiers, {taille / 1e3:.1f} ko"))
    return out
