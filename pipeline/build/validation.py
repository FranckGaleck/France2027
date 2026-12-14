"""validation/donnees/ : copies hors ligne des données publiées dont la validation d'IR-REC a besoin.

La validation (`make valider`) et la construction de la population tournent en CI sans réseau ni cache
(data/cache/ et data/interim/ ne sont pas versionnés). Ce constructeur extrait des intermédiaires
`dgfip_ircom`, `dgfip_ir_stats` et `dgfip_ir_2042` les seules lignes et colonnes que demande l'épisode
validation/episodes/IR-REC.yaml ou son diagnostic (grandeurs de contrôle hors impôt des corrections C2 à C4
de validation/diagnostics/IR-REC-2026-12-14.md), en JSON lisible sans pyarrow, et les écrit dans
validation/donnees/ (versionné). Chaque fichier porte un en-tête de provenance : entrée du registre des sources, URL,
sha256 et taille du fichier source, membre d'archive et onglet lus, intermédiaire et filtre appliqués.

Contrat : docs/DATA_CONTRACTS.md, section « Données de validation ». Le check() ne lit que
validation/donnees/ (et, s'ils existent, les intermédiaires, le cache, le registre des sources et
l'épisode) : il passe en CI sans cache.

Aucune microdonnée : seuls des agrégats publiés (tableaux nationaux et régionaux) sont copiés.
"""

from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

import yaml

from ..core import fetch, nomenclatures, paths
from ..core.store import atomic_write_text, interim_exists, load_meta, load_table

REQUIRES = ["dgfip_ircom", "dgfip_ir_stats", "dgfip_ir_2042"]
PREFIXE = "france2027.validation."
TAILLE_MAX = 80_000  # par fichier
EPISODE = "IR-REC"

# nom du fichier → (titre, usage dans l'épisode, colonnes et unités)
FICHIERS: dict[str, tuple[str, str, dict[str, str]]] = {
    "ir_rec_cible.json": (
        "Impôt au barème des 14 territoires, revenus 2024 (tableaux PAR_003 régionaux, onglet 2024)",
        "cible",
        {
            "territoire": "territoire du jeu (NUTS 2024)",
            "registre": "entrée de sources/registre.yaml",
            "noeud": "numéro de la page impots.gouv.fr (node/<n>)",
            "redevables_milliers": "milliers de foyers (ligne « Nombre de redevables », imposés ou non)",
            "parts_moyen": "parts par foyer (ligne « Moyenne pour l'ensemble »)",
            "impot_bareme_moyen_par_part_keuros": "milliers d'euros par part (ligne « Moyenne pour l'ensemble »)",
        },
    ),
    "ircom_regions.json": (
        "IRCOM 2025 (revenus 2024) : foyers, RFR, salaires et pensions par zone et tranche de RFR",
        "marges de calage",
        {
            "zone_ircom": "onglet : code COG de la région, DM (cinq DOM) ou ET (non-résidents)",
            "libelle_zone": "libellé après « REGION: »",
            "cog_region": "code COG ; null pour DM et ET",
            "territoire": "territoire du jeu ; FRY pour DM ; null pour ET",
            "rang": "rang de la ligne dans le bloc de la zone",
            "tranche_libelle": "libellé exact",
            "niveau": "tranche ou total",
            "borne_basse_euros": "euros de RFR ; null pour le total",
            "borne_basse_incluse": "vrai pour « X à Y », faux pour « + de X » ; null pour le total",
            "borne_haute_euros": "euros de RFR, incluse ; null pour une tranche ouverte ou le total",
            "nb_foyers": "foyers fiscaux",
            "rfr_euros": "euros",
            "nb_foyers_salaires": "foyers fiscaux",
            "salaires_euros": "euros, avant la déduction de 10 %",
            "nb_foyers_pensions": "foyers fiscaux",
            "pensions_euros": "euros, avant l'abattement de 10 %",
        },
    ),
    "ircom_national.json": (
        "IRCOM 2025 (revenus 2024) : tranches de RFR au-delà de 100 000 €, total et non-résidents, France entière",
        "marges de calage (hauts revenus)",
        {
            "rang": "rang de la ligne dans le fichier national (7 à 27)",
            "tranche_libelle": "libellé exact",
            "niveau": "sous_total (« Plus de 100 000 dont: »), tranche, total ou dont_non_residents",
            "borne_basse_euros": "euros de RFR ; null pour total et non-résidents",
            "borne_basse_incluse": "vrai pour « X à Y », faux pour « Plus de X »",
            "borne_haute_euros": "euros de RFR, incluse ; null pour une tranche ouverte",
            "nb_foyers": "foyers fiscaux",
            "rfr_euros": "euros",
        },
    ),
    "par003_parts_dixiemes.json": (
        "Nombre de parts moyen par dixième national de RFR par part, revenus 2024 (PAR_003, onglet a2024)",
        "marge de calage",
        {
            "dixieme": "1 à 10",
            "borne_inferieure_keuros": "milliers d'euros de RFR par part ; null pour le dixième 1",
            "borne_superieure_keuros": "milliers d'euros de RFR par part ; null pour le dixième 10",
            "parts_moyen": "parts par foyer (valeur publiée, arrondie au centième)",
        },
    ),
    "par003_impot_dixiemes.json": (
        "Impôt au barème moyen par part par dixième national de RFR par part, revenus 2024 (PAR_003, onglet a2024)",
        "répartition informative (hors cible, hors témoins)",
        {
            "dixieme": "1 à 10",
            "borne_inferieure_keuros": "milliers d'euros de RFR par part ; null pour le dixième 1",
            "borne_superieure_keuros": "milliers d'euros de RFR par part ; null pour le dixième 10",
            "impot_bareme_moyen_par_part_keuros": "milliers d'euros par part (valeur publiée, arrondie à 10 €)",
        },
    ),
    "taux_marginal_2024.json": (
        "Nombre de foyers par taux marginal du barème, revenus 2024 (onglet 2024)",
        "témoins",
        {
            "rang": "rang de la ligne (0 à 4)",
            "tranche_marginale": "1 à 5, comme la sortie tranche_marginale de FIS-001",
            "quotient_libelle": "libellé exact (quotient = revenu net imposable / parts)",
            "taux_marginal": "fraction",
            "nb_foyers_milliers": "milliers de foyers",
        },
    ),
    "par003_rfr_dixiemes.json": (
        "RFR moyen par part par dixième national de RFR par part, dernier centième et dernier millième, "
        "revenus 2024 (PAR_003, onglet a2024)",
        "contrôle de la structure a priori (corrections C3 et C4 ; jamais une marge, hors cible, hors témoins)",
        {
            "ligne": "« 1 » à « 10 », « dernier_centieme », « dernier_millieme » ou « ensemble »",
            "dixieme": "1 à 10 ; null hors dixièmes",
            "borne_inferieure_keuros": "milliers d'euros de RFR par part ; null pour le dixième 1 et l'ensemble",
            "borne_superieure_keuros": "milliers d'euros de RFR par part ; null pour le dixième 10, le dernier "
            "centième, le dernier millième et l'ensemble",
            "parts_moyen": "parts par foyer (valeur publiée, arrondie au centième)",
            "rfr_moyen_par_part_keuros": "milliers d'euros de RFR par part (valeur publiée, arrondie à 10 €)",
        },
    ),
    "decl2042_cases.json": (
        "Cases de la déclaration n° 2042 utiles au complément de RFR, France entière (non-résidents compris), "
        "revenus 2024",
        "contrôle de la structure a priori (correction C2 : complément de RFR ; jamais une marge)",
        {
            "case": "code de la case",
            "groupe": "groupe de cases (voir extraction)",
            "libelle": "libellé publié",
            "nombre": "déclarations où la case est renseignée",
            "montant": "euros (pour 2OP, case à cocher : nombre de cases cochées)",
        },
    ),
    "ircom_imposes.json": (
        "IRCOM 2025 (revenus 2024) : foyers imposés et leur RFR par zone et tranche de RFR",
        "diagnostic informatif (jamais une marge ni un témoin)",
        {
            "zone_ircom": "onglet : code COG de la région, DM (cinq DOM) ou ET (non-résidents)",
            "territoire": "territoire du jeu ; FRY pour DM ; null pour ET",
            "rang": "rang de la ligne dans le bloc de la zone (comme ircom_regions.json)",
            "tranche_libelle": "libellé exact",
            "niveau": "tranche ou total",
            "nb_foyers_imposes": "foyers fiscaux (libellé « Nombre de foyers fiscaux imposés »)",
            "rfr_foyers_imposes_euros": "euros de RFR des foyers imposés",
        },
    ),
}
PRODUCES = [f"validation/donnees/{n}" for n in FICHIERS]

MESURES_REQUISES = {
    "ir_rec_cible.json": ["redevables_milliers", "parts_moyen", "impot_bareme_moyen_par_part_keuros"],
    "ircom_regions.json": [
        "nb_foyers",
        "rfr_euros",
        "nb_foyers_salaires",
        "salaires_euros",
        "nb_foyers_pensions",
        "pensions_euros",
    ],
    "ircom_national.json": ["nb_foyers", "rfr_euros"],
    "par003_parts_dixiemes.json": ["parts_moyen"],
    "par003_impot_dixiemes.json": ["impot_bareme_moyen_par_part_keuros"],
    "taux_marginal_2024.json": ["taux_marginal", "nb_foyers_milliers"],
    "par003_rfr_dixiemes.json": ["parts_moyen", "rfr_moyen_par_part_keuros"],
    "decl2042_cases.json": ["nombre", "montant"],
    "ircom_imposes.json": ["nb_foyers_imposes", "rfr_foyers_imposes_euros"],
}

# Cases de la déclaration n° 2042 copiées dans decl2042_cases.json, par groupe, dans cet ordre. Les groupes S1 à
# E1 sont ceux de l'annexe docs/mecanismes/annexes/FIS-001-rfr.md (§ 2, éléments du RFR hors revenu imposé au
# barème, eco-fiscalite, correction C1) ; les montants sont les montants déclarés, avant les coefficients de
# l'annexe (part qui entre dans le RFR), que ce fichier n'applique pas.
CASES_2042: dict[str, tuple[str, ...]] = {
    # Salaires et assimilés exonérés.
    "S1": ("1GH", "1HH", "1IH", "1JH"),  # heures supplémentaires et RTT exonérées
    "S2": ("1AD", "1BD", "1CD", "1DD"),  # prime de partage de la valeur exonérée
    "S3": ("1PB", "1PC", "1PD", "1PE"),  # pourboires exonérés
    "S4": ("1AC", "1BC", "1CC", "1DC"),  # salaires exonérés de source étrangère
    "S5": ("1DY", "1EY"),  # revenus exonérés des impatriés
    "S6": ("1AQ", "1BQ"),  # agents d'assurance en ZFU-TE
    "S7": ("1SM", "1DN"),  # CET affecté à l'épargne retraite d'entreprise
    # Pensions.
    "P1": ("1AH", "1BH", "1CH", "1DH"),  # pensions exonérées de source étrangère
    "P2": ("1AT", "1BT", "1CT", "1DT"),  # pensions en capital au prélèvement de 7,5 %
    # Revenus de capitaux.
    "K1": ("2DC", "2FU"),  # dividendes
    "K2": ("2TR", "2TT"),  # intérêts, prêts participatifs
    "K3": ("2TS",),  # autres revenus distribués
    "K4": ("2DH", "2XX", "2EE"),  # prélèvements libératoires
    "K5": ("2VV", "2WW"),  # assurance-vie de 8 ans et plus, versements depuis le 27.9.2017
    "K6": ("2ZZ",),  # assurance-vie de moins de 8 ans, versements depuis le 27.9.2017
    "K7": ("2TZ",),  # plans d'épargne retraite, sortie en capital
    "K8": ("2VM", "2VO", "2VP"),  # bons et contrats de capitalisation étrangers
    "K9": ("2DM",),  # revenus de capitaux exonérés des impatriés
    # Plus-values.
    "V1": ("3VG",),  # valeurs mobilières, avant abattement
    "V2": ("3UA",),  # dirigeants partant à la retraite, abattement renforcé, avant abattement
    "V3": ("3VZ",),  # plus-values immobilières
    "V4": ("3AN", "3VT", "3PI"),  # actifs numériques, clôture du PEA, instruments financiers
    "V5": ("3SJ", "3SK", "3TJ", "3VD", "3VI", "3VF"),  # BSPCE et gains à 18, 30 ou 41 %
    "V6": ("3VC", "3VQ"),  # capital-risque, impatriés
    "V7": ("3SB", "3WE", "3WN", "3XN", "3WI", "3WJ"),  # reports expirés en 2024, complément de prix
    # Indépendants. I1 : recettes brutes, avant les abattements de 71 %, 50 % et 34 %.
    "I1": ("5TA", "5UA", "5VA", "5TB", "5UB", "5VB", "5TE", "5UE", "5VE"),
    "I2": (
        *("5KB", "5LB", "5MB", "5KN", "5LN", "5MN", "5NB", "5OB", "5NN", "5ON", "5PN"),  # BIC
        *("5QB", "5RB", "5SB", "5HP", "5IP", "5JP", "5HK", "5JK", "5TH", "5UH", "5VH"),  # BNC
        *("5HB", "5IB", "5XA", "5YA", "5ZA"),  # BA
    ),
    "I3": (
        *("5HE", "5IE", "5HR", "5IR", "5HX", "5IX", "5KE", "5LE", "5KQ", "5LQ"),
        *("5KV", "5LV", "5NE", "5OE", "5NQ", "5QD", "5RD", "5SO", "5NT", "5TC"),
    ),  # plus-values professionnelles à 12,8 %, produits des inventeurs à 10 %
    "I4": ("5QL", "5RL"),  # jeunes artistes de la création plastique
    # Charges déduites et autres.
    "C1": ("6NS", "6NT", "6NU", "6QS", "6QT", "6QU", "6RS", "6RT", "6RU"),  # épargne retraite déduite
    "E1": ("8TI",),  # revenus exonérés par convention, fonctionnaires internationaux
    # Hors complément : revenus au quotient et option pour le barème (annexe, § 4 et § 5).
    "quotient_et_option_bareme": ("0XX", "2OP"),
    # Salaires imposables du contrôle des salaires (avec S1, S2, S4, S5 ≈ salaires d'IRCOM ; annexe, note a).
    "salaires_imposables": (
        *("1AJ", "1BJ", "1CJ", "1DJ"),
        *("1AP", "1BP", "1CP", "1DP"),
        *("1AA", "1BA", "1CA", "1DA"),
        *("1AF", "1BF", "1CF", "1DF"),
        *("1AG", "1BG", "1CG", "1DG"),
        *("1GB", "1HB", "1IB", "1JB"),
    ),
    # Cases écartées par l'annexe (§ 3 et § 6) : à ne jamais ajouter au complément.
    "exclusions": (
        *("2CH", "2UU", "3VA", "3WP", "3WH", "3WG"),
        *("3SG", "3SL", "1UZ", "1WZ"),  # abattements déjà compris dans 3VG et 3UA ; actions gratuites (§ 3)
    ),
}
# Groupes du complément de RFR (annexe, § 2), dans l'ordre de l'annexe.
GROUPES_COMPLEMENT = tuple(g for g in CASES_2042 if g[0] in "SPKVICE" and g[1:].isdigit())
# Groupes dont la somme avec les salaires imposables est rapprochée des salaires d'IRCOM (annexe, note a).
SALAIRES_EXONERES = ("S1", "S2", "S4", "S5")


# --- sérialisation ----------------------------------------------------------------------------------------


def dumps(d: dict) -> str:
    """En-tête indenté, puis une ligne de données par ligne de texte (diffs lisibles, fichiers petits)."""
    tete = {k: v for k, v in d.items() if k != "lignes"}
    s = json.dumps(tete, ensure_ascii=False, indent=1, allow_nan=False)
    lignes = ",\n".join(
        "  " + json.dumps(ligne, ensure_ascii=False, allow_nan=False, separators=(", ", ": ")) for ligne in d["lignes"]
    )
    return s[:-2] + ',\n "lignes": [\n' + lignes + "\n ]\n}\n"


# --- construction -----------------------------------------------------------------------------------------


def _provenance(manifest: dict, fichier: str, registre: str, onglet: str, membre: str | None = None) -> dict:
    e = manifest.get(fichier)
    if e is None:
        raise ValueError(f"{fichier} absent du manifeste du cache")
    out = {"registre": registre, "url": e["url"], "sha256": e["sha256"], "octets": e["bytes"], "fichier": fichier}
    if membre:
        out["membre"] = membre
    out["onglet"] = onglet
    return out


def _entete(nom: str, provenance: list[dict], extraction: str) -> dict:
    titre, usage, colonnes = FICHIERS[nom]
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


def construire(tables: dict[str, list[dict]], manifests: dict[str, dict], metas: dict[str, dict]) -> dict[str, dict]:
    """Objets des fichiers de FICHIERS. `tables` : « source/table » → lignes ; `manifests` et `metas` par source."""
    from ..sources import dgfip_ir_2042 as d2042
    from ..sources import dgfip_ir_stats as st
    from ..sources import dgfip_ircom as ic

    out: dict[str, dict] = {}
    man_s, man_i = manifests["dgfip_ir_stats"], manifests["dgfip_ircom"]
    reg_ircom = ic.DgfipIrcom.info.registre

    # 1. Cible : 14 tableaux régionaux.
    par003 = tables["dgfip_ir_stats/par003"]
    eff = {e["zone"]: e for e in tables["dgfip_ir_stats/par003_effectifs"]}
    lignes, prov = [], []
    for c in st.REGIONAUX:
        ens = next(r for r in par003 if r["zone"] == c.zone and r["ligne"] == "ensemble")
        e = eff[c.zone]
        if e["unite"] != "milliers":
            raise ValueError(f"{c.fichier} : effectif en {e['unite']}, milliers attendus")
        lignes.append(
            {
                "territoire": c.zone,
                "registre": c.registre,
                "noeud": c.node,
                "redevables_milliers": e["valeur"],
                "parts_moyen": ens["parts_moyen"],
                "impot_bareme_moyen_par_part_keuros": ens["impot_bareme_moyen_par_part_keuros"],
            }
        )
        prov.append(_provenance(man_s, c.fichier, c.registre, c.onglet))
    out["ir_rec_cible.json"] = {
        **_entete(
            "ir_rec_cible.json",
            prov,
            "data/interim/dgfip_ir_stats/par003.parquet (ligne = ensemble) et par003_effectifs.parquet, zones des "
            "14 territoires ; valeurs à la précision du fichier, unités publiées. Impôt au barème du territoire = "
            "redevables_milliers × 1 000 × parts_moyen × impot_bareme_moyen_par_part_keuros × 1 000 €.",
        ),
        "lignes": lignes,
    }

    # 2. IRCOM régional : lignes tranche et total, 15 zones (ET comprise), sans impôt ni foyers imposés.
    membres = metas["dgfip_ircom"].get("membres_archive_lus", [])
    regionaux = [m.split("/", 1)[-1] for m in membres if "/regional/" in m]
    lignes = [
        _garder(r, "ircom_regions.json") for r in tables["dgfip_ircom/regions"] if r["niveau"] in ("tranche", "total")
    ]
    out["ircom_regions.json"] = {
        **_entete(
            "ircom_regions.json",
            [
                {
                    **_provenance(man_i, ic.FICHIER, reg_ircom, "un onglet par zone, nommé comme zone_ircom"),
                    "membres": regionaux,
                }
            ],
            "data/interim/dgfip_ircom/regions.parquet, lignes niveau ∈ {tranche, total}, toutes les zones (ET "
            "comprise) ; colonnes d'impôt net et de foyers imposés retirées. Montants convertis des milliers "
            "d'euros publiés en euros entiers.",
        ),
        "lignes": lignes,
    }

    # 3. IRCOM national, rangs 7 à 27.
    lignes = [_garder(r, "ircom_national.json") for r in tables["dgfip_ircom/national"] if 7 <= r["rang"] <= 27]
    out["ircom_national.json"] = {
        **_entete(
            "ircom_national.json",
            [_provenance(man_i, ic.FICHIER, reg_ircom, "nat", membre="national/national.xls")],
            "data/interim/dgfip_ircom/national.parquet, rangs 7 à 27 (« Plus de 100 000 dont: », les 18 tranches "
            "de 100 001 à plus de 9 000 000 €, Total, Dont non-résidents), colonnes nb_foyers et rfr_euros.",
        ),
        "lignes": lignes,
    }

    # 4 et 5. PAR_003 national, onglet a2024.
    dix = [r for r in par003 if r["zone"] == "FR" and r["dixieme"] is not None]
    prov_nat = [_provenance(man_s, st.NATIONAL.fichier, st.NATIONAL.registre, st.NATIONAL.onglet)]
    out["par003_parts_dixiemes.json"] = {
        **_entete(
            "par003_parts_dixiemes.json",
            prov_nat,
            "data/interim/dgfip_ir_stats/par003.parquet, zone FR, dixièmes 1 à 10 ; colonnes des bornes et du "
            "nombre de parts moyen. Non-résidents compris.",
        ),
        "lignes": [_garder(r, "par003_parts_dixiemes.json") for r in dix],
    }
    out["par003_impot_dixiemes.json"] = {
        **_entete(
            "par003_impot_dixiemes.json",
            prov_nat,
            "data/interim/dgfip_ir_stats/par003.parquet, zone FR, dixièmes 1 à 10 ; colonnes des bornes et de "
            "l'impôt au barème moyen par part. Non-résidents compris. Ne sert jamais au calage.",
        ),
        "lignes": [_garder(r, "par003_impot_dixiemes.json") for r in dix],
    }

    # 6. Taux marginal 2024.
    tm = [r for r in tables["dgfip_ir_stats/taux_marginal"] if r["niveau"] == "tranche"]
    out["taux_marginal_2024.json"] = {
        **_entete(
            "taux_marginal_2024.json",
            [_provenance(man_s, st.TAUX_MARGINAL.fichier, st.TAUX_MARGINAL.registre, st.TAUX_MARGINAL.onglet)],
            "data/interim/dgfip_ir_stats/taux_marginal.parquet, les 5 lignes « tranche » (ligne TOTAL et colonne "
            "d'impôt net retirées). Les 209 000 foyers au taux minimum (non-résidents) sont exclus par la DGFiP.",
        ),
        "lignes": [_garder(r, "taux_marginal_2024.json") for r in tm],
    }

    # 7. PAR_003 national : RFR moyen par part (dixièmes, dernier centième, dernier millième, ensemble).
    ordre = [str(k) for k in range(1, 11)] + ["dernier_centieme", "dernier_millieme", "ensemble"]
    nat = {r["ligne"]: r for r in par003 if r["zone"] == "FR"}
    manquantes = [x for x in ordre if x not in nat]
    if manquantes:
        raise ValueError(f"PAR_003 national : lignes {manquantes} absentes")
    out["par003_rfr_dixiemes.json"] = {
        **_entete(
            "par003_rfr_dixiemes.json",
            prov_nat,
            "data/interim/dgfip_ir_stats/par003.parquet, zone FR, lignes dixièmes 1 à 10, « dont dernier "
            "centième », « dont dernier millième » et « Moyenne pour l'ensemble » ; colonnes des bornes, du "
            "nombre de parts moyen et du RFR moyen par part (colonnes d'impôt retirées). Non-résidents compris. "
            "Contrôle de la forme du RFR et des parts au sommet, jamais une marge (ADR 0002, décision 14).",
        ),
        "lignes": [_garder(nat[x], "par003_rfr_dixiemes.json") for x in ordre],
    }

    # 8. Déclaration n° 2042 : cases du complément de RFR et du contrôle des salaires.
    cases = {r["case"]: r for r in tables["dgfip_ir_2042/cases"]}
    lignes = []
    for groupe, codes in CASES_2042.items():
        for c in codes:
            if c not in cases:
                raise ValueError(f"déclaration 2042 : case {c} absente de l'intermédiaire")
            r = cases[c]
            lignes.append(
                {"case": c, "groupe": groupe, "libelle": r["libelle"], "nombre": r["nombre"], "montant": r["montant"]}
            )
    out["decl2042_cases.json"] = {
        **_entete(
            "decl2042_cases.json",
            [
                {
                    **_provenance(manifests["dgfip_ir_2042"], d2042.FICHIER, d2042.REGISTRE, "export JSON"),
                    "filtre": "annee = 2024",
                }
            ],
            "data/interim/dgfip_ir_2042/cases.parquet, "
            f"{sum(len(v) for v in CASES_2042.values())} cases réparties en groupes ("
            + ", ".join(CASES_2042)
            + ") ; valeurs telles que publiées (nombre de déclarations, montant en euros). Groupes S1 à E1 : "
            "éléments du RFR hors revenu imposé au barème de l'annexe docs/mecanismes/annexes/FIS-001-rfr.md "
            "(§ 2), montants déclarés avant les coefficients de l'annexe ; exclusions : cases écartées par "
            "l'annexe (§ 3 et § 6). Recettes du versement libératoire (I1) avant abattements. Ne contient aucune "
            "case d'impôt.",
        ),
        "lignes": lignes,
    }

    # 9. IRCOM régional : foyers imposés (diagnostic informatif).
    out["ircom_imposes.json"] = {
        **_entete(
            "ircom_imposes.json",
            [
                {
                    **_provenance(man_i, ic.FICHIER, reg_ircom, "un onglet par zone, nommé comme zone_ircom"),
                    "membres": regionaux,
                }
            ],
            "data/interim/dgfip_ircom/regions.parquet, lignes niveau ∈ {tranche, total}, toutes les zones (ET "
            "comprise), mêmes lignes que ircom_regions.json ; colonnes des foyers imposés et de leur RFR. "
            "Montants convertis des milliers d'euros publiés en euros entiers. « Foyers imposés » au sens "
            "d'IRCOM (impôt net), grandeur distincte des droits simples positifs de FIS-001. Ne sert jamais au "
            "calage.",
        ),
        "lignes": [
            _garder(r, "ircom_imposes.json")
            for r in tables["dgfip_ircom/regions"]
            if r["niveau"] in ("tranche", "total")
        ],
    }
    return out


def _entrees() -> tuple[dict, dict, dict]:
    tables = {
        f"{s}/{t}": load_table(s, t)
        for s, t in [
            ("dgfip_ircom", "regions"),
            ("dgfip_ircom", "national"),
            ("dgfip_ir_stats", "par003"),
            ("dgfip_ir_stats", "par003_effectifs"),
            ("dgfip_ir_stats", "taux_marginal"),
            ("dgfip_ir_2042", "cases"),
        ]
    }
    manifests = {s: fetch.read_manifest(s) for s in REQUIRES}
    metas = {s: load_meta(s) for s in REQUIRES}
    return tables, manifests, metas


def build() -> None:
    dossier = paths.VALIDATION_DONNEES
    for nom, d in construire(*_entrees()).items():
        texte = dumps(d)
        atomic_write_text(dossier / nom, texte)
        print(f"    → validation/donnees/{nom} ({len(texte.encode('utf-8')) / 1e3:.1f} ko)")


# --- contrôles --------------------------------------------------------------------------------------------


def _registre() -> dict[str, dict]:
    return {e["id"]: e for e in yaml.safe_load(paths.REGISTRE_SOURCES.read_text(encoding="utf-8")) or []}


def _episode() -> dict | None:
    p = paths.EPISODES / f"{EPISODE}.yaml"
    return yaml.safe_load(p.read_text(encoding="utf-8")) if p.exists() else None


def _controle_structure(nom: str, d: dict, registre: dict) -> list[tuple[str, str]]:
    out = []
    if d.get("format") != PREFIXE + nom.removesuffix(".json") or d.get("version_format") != 1:
        return [("ECHEC", f"{nom} : format {d.get('format')!r} inattendu")]
    for cle in ("titre", "episode", "usage", "extraction"):
        if not d.get(cle):
            out.append(("ECHEC", f"{nom} : clé {cle} absente"))
    colonnes = list(FICHIERS[nom][2])
    if list(d.get("colonnes", {})) != colonnes:
        out.append(("ECHEC", f"{nom} : colonnes {list(d.get('colonnes', {}))} ≠ contrat {colonnes}"))
    if not d.get("provenance"):
        out.append(("ECHEC", f"{nom} : provenance absente"))
    for p in d.get("provenance", []):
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
        notes_sha = set(re.findall(r"\b[0-9a-f]{64}\b", str(e.get("note", ""))))
        if notes_sha and p.get("sha256") not in notes_sha:
            out.append(
                ("ALERTE", f"{nom} : sha256 de {p.get('fichier')} absent de la note du registre {p['registre']}")
            )
        man = fetch.read_manifest(_source_de(p["fichier"]))
        if man and man.get(p["fichier"], {}).get("sha256") not in (None, p["sha256"]):
            out.append(("ECHEC", f"{nom} : {p['fichier']} : sha256 ≠ manifeste du cache (reconstruire)"))
    lignes = d.get("lignes")
    if not isinstance(lignes, list) or not lignes:
        return out + [("ECHEC", f"{nom} : aucune ligne")]
    for k, ligne in enumerate(lignes):
        if list(ligne) != colonnes:
            out.append(("ECHEC", f"{nom} : ligne {k} : clés {list(ligne)} ≠ colonnes"))
            break
        nuls = [c for c in MESURES_REQUISES[nom] if ligne[c] is None]
        if nuls:
            out.append(("ECHEC", f"{nom} : ligne {k} : valeurs absentes {nuls}"))
            break
    return out


def _source_de(fichier: str) -> str:
    if fichier.startswith("ircom"):
        return "dgfip_ircom"
    if fichier.startswith("ir-declarations-2042"):
        return "dgfip_ir_2042"
    return "dgfip_ir_stats"


def _somme_cible(lignes: list[dict]) -> float:
    return sum(
        r["redevables_milliers"] * 1000 * r["parts_moyen"] * r["impot_bareme_moyen_par_part_keuros"] * 1000
        for r in lignes
    )


RE_NOTE_CIBLE = re.compile(
    r"nombre de parts moyen ([0-9.]+), impôt au barème moyen par part ([0-9.]+) k€ ; "
    r"ligne « Nombre de redevables » ([0-9.]+) milliers"
)


def _controle_contenu(d: dict[str, dict], registre: dict, episode: dict | None) -> list[tuple[str, str]]:
    out = []
    # Cible.
    cible = d.get("ir_rec_cible.json")
    if cible:
        ordre = [t["id"] for t in nomenclatures.territoires()["territoires"]]
        terr = [r["territoire"] for r in cible["lignes"]]
        if terr != ordre:
            out.append(("ECHEC", f"ir_rec_cible.json : territoires {terr} ≠ ordre du jeu {ordre}"))
        for r in cible["lignes"]:
            m = RE_NOTE_CIBLE.search(str(registre.get(r["registre"], {}).get("note", "")))
            if not m:
                out.append(("NOTE", f"ir_rec_cible.json : valeurs de {r['registre']} non relevées dans le registre"))
                continue
            note = tuple(float(x) for x in m.groups())
            lu = (r["parts_moyen"], r["impot_bareme_moyen_par_part_keuros"], r["redevables_milliers"])
            if note != lu:
                out.append(("ECHEC", f"ir_rec_cible.json : {r['territoire']} : {lu} ≠ registre {note}"))
        somme = _somme_cible(cible["lignes"])
        if episode and episode.get("cible"):
            basse, haute = episode["cible"]["basse"] * 1e9, episode["cible"]["haute"] * 1e9
            if not basse <= somme <= haute:
                out.append(("ECHEC", f"ir_rec_cible.json : somme {somme:.0f} € hors de [{basse:.0f}, {haute:.0f}]"))
        out.append(("OK", f"ir_rec_cible.json : impôt au barème des 14 territoires = {round(somme)} €"))
    # IRCOM régional.
    reg = d.get("ircom_regions.json")
    total_regions = None
    if reg:
        zones = defaultdict(list)
        for r in reg["lignes"]:
            zones[r["zone_ircom"]].append(r)
        if len(zones) != 15 or any(len(v) != 9 for v in zones.values()):
            out.append(("ECHEC", f"ircom_regions.json : {len(zones)} zones, 15 × 9 lignes attendues"))
        for z, v in zones.items():
            tot = [r for r in v if r["niveau"] == "total"]
            for m in ("nb_foyers", "rfr_euros"):
                s = sum(r[m] for r in v if r["niveau"] == "tranche")
                if len(tot) != 1 or s != tot[0][m]:
                    out.append(("ECHEC", f"ircom_regions.json : zone {z} : somme des tranches {m} ≠ total"))
        if "ET" not in zones or any(r["territoire"] is not None for r in zones.get("ET", [])):
            out.append(("ECHEC", "ircom_regions.json : zone ET (non-résidents) absente ou rattachée à un territoire"))
        total_regions = sum(r["nb_foyers"] for r in reg["lignes"] if r["niveau"] == "total")
        residents = sum(r["nb_foyers"] for r in reg["lignes"] if r["niveau"] == "total" and r["zone_ircom"] != "ET")
        if cible:
            redev = round(sum(r["redevables_milliers"] for r in cible["lignes"]) * 1000)
            ecart = abs(redev - residents) / residents
            niveau = "OK" if ecart < 1e-4 else "ALERTE"
            out.append(
                (
                    niveau,
                    f"ircom_regions.json : {residents} foyers résidents ; redevables de la cible {redev} "
                    f"(écart {ecart:.4%})",
                )
            )
    # IRCOM national.
    nat = d.get("ircom_national.json")
    if nat:
        rangs = [r["rang"] for r in nat["lignes"]]
        niveaux = {r["rang"]: r["niveau"] for r in nat["lignes"]}
        if rangs != list(range(7, 28)) or niveaux.get(7) != "sous_total" or niveaux.get(26) != "total":
            out.append(("ECHEC", f"ircom_national.json : rangs {rangs} ou niveaux inattendus"))
        else:
            for m in ("nb_foyers", "rfr_euros"):
                s = sum(r[m] for r in nat["lignes"] if r["niveau"] == "tranche")
                if s != nat["lignes"][0][m]:
                    out.append(("ECHEC", f"ircom_national.json : somme des tranches > 100 000 € ({m}) ≠ sous-total"))
            total = nat["lignes"][rangs.index(26)]["nb_foyers"]
            if total_regions is not None and total != total_regions:
                out.append(("ECHEC", f"ircom_national.json : total {total} ≠ somme des 15 zones {total_regions}"))
    # PAR_003.
    bornes = {}
    for nom in ("par003_parts_dixiemes.json", "par003_impot_dixiemes.json"):
        p = d.get(nom)
        if not p:
            continue
        lignes = p["lignes"]
        if [r["dixieme"] for r in lignes] != list(range(1, 11)):
            out.append(("ECHEC", f"{nom} : dixièmes 1 à 10 attendus"))
            continue
        b = [(r["borne_inferieure_keuros"], r["borne_superieure_keuros"]) for r in lignes]
        if b[0][0] is not None or b[-1][1] is not None or any(x[1] != y[0] for x, y in zip(b, b[1:], strict=False)):
            out.append(("ECHEC", f"{nom} : bornes non contiguës"))
        bornes[nom] = b
    if len(bornes) == 2 and len(set(map(tuple, bornes.values()))) != 1:
        out.append(("ECHEC", "par003 : bornes différentes entre le fichier des parts et celui de l'impôt"))
    parts = d.get("par003_parts_dixiemes.json")
    if parts and not all(1 <= r["parts_moyen"] <= 3 for r in parts["lignes"]):
        out.append(("ECHEC", "par003_parts_dixiemes.json : nombre de parts moyen hors de [1, 3]"))
    # Taux marginal et témoins de l'épisode.
    tm = d.get("taux_marginal_2024.json")
    if tm:
        if [r["tranche_marginale"] for r in tm["lignes"]] != [1, 2, 3, 4, 5]:
            out.append(("ECHEC", "taux_marginal_2024.json : tranches 1 à 5 attendues"))
        temoins = [t for t in (episode or {}).get("temoins", []) if t["id"].startswith("foyers_taux_marginal_")]
        if len(temoins) == len(tm["lignes"]):
            for r, t in zip(tm["lignes"], temoins, strict=True):
                n = r["nb_foyers_milliers"] * 1000
                if not t["cible"]["basse"] <= n <= t["cible"]["haute"]:
                    out.append(("ECHEC", f"taux_marginal_2024.json : {n:.0f} foyers hors du témoin {t['id']}"))
        else:
            out.append(("NOTE", "taux_marginal_2024.json : témoins de l'épisode non retrouvés, non recontrôlés"))
    out += _controle_rfr_par_part(d)
    out += _controle_2042(d)
    out += _controle_imposes(d)
    return out


LIGNES_RFR = [str(k) for k in range(1, 11)] + ["dernier_centieme", "dernier_millieme", "ensemble"]
TOLERANCE_MOYENNE_RFR = 0.02  # moyenne des dixièmes pondérée par les parts contre la ligne d'ensemble (arrondis)
TOLERANCE_SALAIRES = 0.005  # salaires 2042 (imposables + exonérés) contre salaires d'IRCOM


def _controle_rfr_par_part(d: dict[str, dict]) -> list[tuple[str, str]]:
    nom = "par003_rfr_dixiemes.json"
    p = d.get(nom)
    if not p:
        return []
    lignes = p["lignes"]
    if [r["ligne"] for r in lignes] != LIGNES_RFR:
        return [("ECHEC", f"{nom} : lignes {[r['ligne'] for r in lignes]} ≠ {LIGNES_RFR}")]
    out = []
    dix, cent, mill, ens = lignes[:10], lignes[10], lignes[11], lignes[12]
    if [r["dixieme"] for r in dix] != list(range(1, 11)) or any(r["dixieme"] is not None for r in lignes[10:]):
        out.append(("ECHEC", f"{nom} : numéros de dixième incohérents avec la colonne ligne"))
    parts = d.get("par003_parts_dixiemes.json")
    if parts:
        ref = [(r["borne_inferieure_keuros"], r["borne_superieure_keuros"], r["parts_moyen"]) for r in parts["lignes"]]
        lu = [(r["borne_inferieure_keuros"], r["borne_superieure_keuros"], r["parts_moyen"]) for r in dix]
        if ref != lu:
            out.append(("ECHEC", f"{nom} : bornes ou parts des dixièmes ≠ par003_parts_dixiemes.json"))
    for r in dix:
        bas, haut, m = r["borne_inferieure_keuros"], r["borne_superieure_keuros"], r["rfr_moyen_par_part_keuros"]
        if (bas is not None and m < bas) or (haut is not None and m > haut):
            out.append(("ECHEC", f"{nom} : dixième {r['dixieme']} : RFR moyen {m} hors de ses bornes [{bas}, {haut}]"))
    d10 = dix[-1]
    if (
        any(r["borne_superieure_keuros"] is not None for r in (cent, mill))
        or not d10["borne_inferieure_keuros"] <= cent["borne_inferieure_keuros"] <= mill["borne_inferieure_keuros"]
        or any(r["rfr_moyen_par_part_keuros"] < r["borne_inferieure_keuros"] for r in (cent, mill))
        or not d10["rfr_moyen_par_part_keuros"] < cent["rfr_moyen_par_part_keuros"] < mill["rfr_moyen_par_part_keuros"]
    ):
        out.append(("ECHEC", f"{nom} : dernier centième ou dernier millième incohérent avec le dixième 10"))
    if any(r[c] is not None for r in [ens] for c in ("borne_inferieure_keuros", "borne_superieure_keuros")):
        out.append(("ECHEC", f"{nom} : la ligne d'ensemble n'a pas de bornes"))
    # Dixièmes à effectif égal : RFR total / parts totales = Σ parts × RFR par part / Σ parts.
    moyenne = sum(r["parts_moyen"] * r["rfr_moyen_par_part_keuros"] for r in dix) / sum(r["parts_moyen"] for r in dix)
    ecart = abs(moyenne - ens["rfr_moyen_par_part_keuros"]) / ens["rfr_moyen_par_part_keuros"]
    out.append(
        (
            "OK" if ecart <= TOLERANCE_MOYENNE_RFR else "ALERTE",
            f"{nom} : RFR moyen par part des dixièmes pondéré par les parts {moyenne:.2f} k€, ensemble "
            f"{ens['rfr_moyen_par_part_keuros']} k€ (écart {ecart:.2%}) ; parts du dernier centième "
            f"{cent['parts_moyen']}, du dernier millième {mill['parts_moyen']}",
        )
    )
    return out


def _controle_2042(d: dict[str, dict]) -> list[tuple[str, str]]:
    from ..sources import dgfip_ir_2042 as d2042

    nom = "decl2042_cases.json"
    p = d.get(nom)
    if not p:
        return []
    attendu = [(g, c) for g, codes in CASES_2042.items() for c in codes]
    lu = [(r["groupe"], r["case"]) for r in p["lignes"]]
    if lu != attendu:
        return [("ECHEC", f"{nom} : cases ou groupes ≠ liste du constructeur (CASES_2042)")]
    out = []
    codes = [c for _, c in attendu]
    doubles = sorted({c for c in codes if codes.count(c) > 1})
    if doubles:
        out.append(("ECHEC", f"{nom} : cases dans plusieurs groupes : {doubles}"))
    negatifs = [r["case"] for r in p["lignes"] if r["nombre"] < 0 or r["montant"] < 0]
    if negatifs:
        out.append(("ECHEC", f"{nom} : valeurs négatives pour {negatifs}"))
    somme = defaultdict(int)
    for r in p["lignes"]:
        somme[r["groupe"]] += r["montant"]
    j0 = sum(r["montant"] for r in p["lignes"] if r["case"] in d2042.CASES_COMPLEMENT_J0)
    if j0 != d2042.COMPLEMENT_J0_EUROS:
        out.append(("ECHEC", f"{nom} : 11 cases du complément du J0 = {j0} € ≠ registre {d2042.COMPLEMENT_J0_EUROS} €"))
    op = next(r for r in p["lignes"] if r["case"] == "2OP")
    if op["montant"] != op["nombre"]:
        out.append(("ALERTE", f"{nom} : 2OP (case à cocher) : montant {op['montant']} ≠ nombre {op['nombre']}"))
    reg = d.get("ircom_regions.json")
    if reg:
        ircom = sum(r["salaires_euros"] for r in reg["lignes"] if r["niveau"] == "total")
        decl = somme["salaires_imposables"] + sum(somme[g] for g in SALAIRES_EXONERES)
        ecart = abs(decl - ircom) / ircom
        out.append(
            (
                "OK" if ecart <= TOLERANCE_SALAIRES else "ALERTE",
                f"{nom} : salaires imposables + exonérés {decl} € ; IRCOM (15 zones) {ircom} € (écart {ecart:.3%})",
            )
        )
    out.append(
        (
            "OK",
            f"{nom} : {len(p['lignes'])} cases ; montants déclarés des groupes du complément (€, avant "
            f"coefficients de l'annexe) : {sum(somme[g] for g in GROUPES_COMPLEMENT)}, dont "
            + ", ".join(f"{g} {somme[g]}" for g in GROUPES_COMPLEMENT)
            + f" ; exclusions {somme['exclusions']}",
        )
    )
    return out


def _controle_imposes(d: dict[str, dict]) -> list[tuple[str, str]]:
    nom = "ircom_imposes.json"
    p = d.get(nom)
    if not p:
        return []
    out = []
    zones = defaultdict(list)
    for r in p["lignes"]:
        zones[r["zone_ircom"]].append(r)
    if len(zones) != 15 or any(len(v) != 9 for v in zones.values()):
        out.append(("ECHEC", f"{nom} : {len(zones)} zones, 15 × 9 lignes attendues"))
    for z, v in zones.items():
        tot = [r for r in v if r["niveau"] == "total"]
        for m in ("nb_foyers_imposes", "rfr_foyers_imposes_euros"):
            if len(tot) != 1 or sum(r[m] for r in v if r["niveau"] == "tranche") != tot[0][m]:
                out.append(("ECHEC", f"{nom} : zone {z} : somme des tranches {m} ≠ total"))
    reg = d.get("ircom_regions.json")
    if reg:
        cle = {(r["zone_ircom"], r["rang"]): r for r in reg["lignes"]}
        for r in p["lignes"]:
            e = cle.get((r["zone_ircom"], r["rang"]))
            if e is None or (e["tranche_libelle"], e["territoire"]) != (r["tranche_libelle"], r["territoire"]):
                out.append(("ECHEC", f"{nom} : ligne {r['zone_ircom']}/{r['rang']} absente de ircom_regions.json"))
                break
            if r["nb_foyers_imposes"] > e["nb_foyers"] or r["rfr_foyers_imposes_euros"] > e["rfr_euros"]:
                out.append(("ECHEC", f"{nom} : {r['zone_ircom']}/{r['rang']} : plus d'imposés que de foyers"))
                break
    residents = sum(r["nb_foyers_imposes"] for r in p["lignes"] if r["niveau"] == "total" and r["zone_ircom"] != "ET")
    out.append(("OK", f"{nom} : {residents} foyers imposés résidents (informatif, hors calage)"))
    return out


def check(jeu_dir: Path) -> list[tuple[str, str]]:
    """Contrôle validation/donnees/ (jeu_dir n'est pas lu : ces fichiers ne vont pas au jeu)."""
    dossier = paths.VALIDATION_DONNEES
    registre = _registre()
    out, donnees = [], {}
    for nom in FICHIERS:
        p = dossier / nom
        if not p.exists():
            out.append(("ECHEC", f"validation/donnees/{nom} absent (lancer `python -m pipeline validation`)"))
            continue
        taille = p.stat().st_size
        if taille > TAILLE_MAX:
            out.append(("ECHEC", f"{nom} : {taille} octets > budget de {TAILLE_MAX}"))
        d = json.loads(p.read_text(encoding="utf-8"))
        res = _controle_structure(nom, d, registre)
        out += res
        if not any(n == "ECHEC" for n, _ in res):
            donnees[nom] = d
    out += _controle_contenu(donnees, registre, _episode())
    if all(interim_exists(s) for s in REQUIRES) and all(fetch.read_manifest(s) for s in REQUIRES):
        for nom, d in construire(*_entrees()).items():
            p = dossier / nom
            if p.exists() and p.read_text(encoding="utf-8") != dumps(d):
                out.append(
                    ("ECHEC", f"{nom} n'est pas à jour avec les intermédiaires (`python -m pipeline validation`)")
                )
    else:
        out.append(("NOTE", "validation/donnees : intermédiaires ou cache absents, fraîcheur non recontrôlée"))
    if not any(n == "ECHEC" for n, _ in out):
        tailles = sum((dossier / n).stat().st_size for n in FICHIERS)
        out.append(("OK", f"validation/donnees : {len(FICHIERS)} fichiers, {tailles / 1e3:.1f} ko"))
    return out
