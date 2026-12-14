"""validation/donnees/ir_rec_sommet.json : données du contrôle du sommet de la distribution pour IR-REC.

Spécification : validation/preenregistrement/IR-REC-sommet.md, § 10 (besoins de data-engineer), § 2 à 4. Le
fichier réunit, avec leur provenance :

* la série publiée par France Stratégie (part des revenus du capital éligibles au PFU dans le RFR, au-delà du
  99,9e centile des parts pour 2017 à 2020, et pour les neuf centièmes de 99 à 99,9 en 2020), recopiée du
  pré-enregistrement sans arrondi, chaque valeur avec sa nature (`ecrit` ou `lecture_graphique`) et sa page ;
* les masses nationales des cases 2DC, 2TR, 3VG, 3UA, 1AJ et 1BJ de la déclaration n° 2042 pour les revenus
  2020 et 2021, et de 1AJ et 1BJ pour 2024, lues dans les exports de l'API figés par leur sha256 ;
* le bloc `preenregistrement` (fourchette de S et borne basse de la mesure), recopié du pré-enregistrement sans
  modification ; tant qu'il n'est pas fourni, il porte `statut: en_attente` et le check() le signale.

Ce constructeur ne lit aucun intermédiaire : il lit les trois exports dans data/cache/dgfip_ir_2042/ (téléchargés
une fois par `python -m pipeline fetch dgfip_ir_2042` ; les exports 2020 et 2021 ne servent pas au jeu, ils
n'ont donc pas d'intermédiaire et l'Almanach ne les cite pas). Les valeurs de France Stratégie sont des
constantes de ce module : ce sont des nombres lus dans des PDF, que le pipeline ne sait pas extraire ; leur
provenance (URL officielle, copie DILA, sha256, taille, page) est vérifiée le 2026-12-14 par data-engineer.

Licence : Licence Ouverte 2.0 (docs/licenses.md, ligne France Stratégie, et entrée
`dgfip-ir-declarations-2042-nat` du registre). Aucun texte, aucune légende, aucun graphique n'est copié :
seulement des valeurs chiffrées avec leur page, et les titres des publications pour la mention de la source.

Contrat : docs/DATA_CONTRACTS.md, section « Données de validation », fichier `ir_rec_sommet.json`. Le check() ne
lit que validation/donnees/ (et, s'ils existent, le cache et le registre des sources) : il passe en CI sans
cache. Aucune microdonnée : agrégats nationaux publiés et parts publiées.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

from ..core import fetch, paths
from ..core.store import atomic_write_text
from .validation import dumps

REQUIRES: list[str] = []  # aucun intermédiaire (voir LIT)
LIT = "data/cache/dgfip_ir_2042/ (exports 2020, 2021 et 2024, figés par sha256), valeurs publiées de ce module"
NOM = "ir_rec_sommet.json"
PRODUCES = [f"validation/donnees/{NOM}"]
FORMAT = "france2027.validation.ir_rec_sommet"
TAILLE_MAX = 80_000
EPISODE = "IR-REC"
SOURCE_2042 = "dgfip_ir_2042"
PREENREGISTREMENT_TEXTE = "validation/preenregistrement/IR-REC-sommet.md"

TITRE = (
    "Contrôle du sommet d'IR-REC : part des revenus du capital éligibles au PFU dans le RFR au-delà du 99,9e "
    "centile des parts (France Stratégie, 2017 à 2020) et masses de la déclaration n° 2042 (2020, 2021, 2024)"
)
USAGE = "contrôle du sommet pré-enregistré (jamais une marge)"

COLONNES = {
    "bloc": "« serie_publiee » (part S publiée par France Stratégie) ou « masse_2042 » (case de la déclaration "
    "n° 2042, France entière, non-résidents compris)",
    "annee": "année des revenus",
    "groupe": "serie_publiee : groupe de parts fiscales classées par RFR par part, en centiles (« > 99,9 » = G1, "
    "« 99-99,1 » … « 99,8-99,9 ») ; masse_2042 : code de la case",
    "libelle": "masse_2042 : libellé publié de la case dans l'export de l'année ; serie_publiee : null (aucun texte "
    "de la source n'est copié)",
    "valeur": "serie_publiee : pourcent du RFR du groupe ; masse_2042 : euros",
    "unite": "« pourcent du RFR » ou « euros »",
    "nombre": "masse_2042 : déclarations où la case est renseignée ; serie_publiee : null",
    "nature": "« ecrit » (nombre écrit dans la source : texte, lecture du graphique, ou export de l'API) ou "
    "« lecture_graphique » (valeur relevée en pixels sur le graphique par econometre)",
    "precision": "demi-largeur de l'incertitude de lecture ou d'arrondi, dans l'unité de valeur (0,5 point : "
    "arrondi au point ou lecture à 111 pixels pour 10 points) ; null si la source ne la donne pas",
    "source": "identifiant de l'objet de provenance (a, b, c, d2020, d2021, d2024)",
    "page": "page imprimée et élément de la source ; null pour un export de l'API",
}

# --- provenance des publications de France Stratégie (vérifiée le 2026-12-14 : fichiers retéléchargés,
# tailles et sha256 recalculés, valeurs retrouvées aux pages citées) ---------------------------------------

LICENCE_FS = "Licence Ouverte 2.0 (Etalab), mentions légales de https://www.strategie-plan.gouv.fr/mentions-legales"
NOTE_DILA = (
    "copie de la DILA (vie-publique.fr) lue par econometre ; licence de la copie non établie (docs/licenses.md) : "
    "seules quelques valeurs chiffrées sont reprises, l'URL officielle de France Stratégie est citée"
)

PUBLICATIONS: list[dict] = [
    {
        "id": "a",
        "registre": "france-strategie-pdv-dividendes-2020",
        "titre": "Les gros dividendes se sont maintenus en 2020, les plus-values mobilières sont en repli (Point de "
        "vue)",
        "auteur": "Clément Dherbécourt, France Stratégie",
        "date": "2022-10-20",
        "url": "https://www.strategie-plan.gouv.fr/files/files/Publications/Points%20de%20vue/2022-10-20%20-%20"
        "Point%20de%20vue%20Gros%20dividendes%20-%20Plus-values/FS-2022-PDV_Distribution%20dividendes%20en%2020"
        "20_20oct.pdf",
        "sha256": "9470859437bf1a620e1a9ebe73f3c3da20ad2ed6e02b4e2f7b2d1d558caea4e1",
        "octets": 834704,
        "fichier": "FS-2022-PDV_Distribution dividendes en 2020_20oct.pdf",
        "pages": "p. 7, graphique 4 (page du PDF = page imprimée)",
        "usage": "série publiée : part S au-delà du 99,9e centile des parts, 2017 à 2020, et par centième de 99 à "
        "99,9 en 2020 (lignes serie_publiee)",
        "licence": LICENCE_FS,
        "mention": "Source : France Stratégie, Les gros dividendes se sont maintenus en 2020, les plus-values "
        "mobilières sont en repli, 20 octobre 2022, licence Ouverte 2.0",
    },
    {
        "id": "b",
        "registre": "france-strategie-fiscalite-capital-3e-rapport-2021",
        "titre": "Comité d'évaluation des réformes de la fiscalité du capital, troisième rapport",
        "auteur": "France Stratégie",
        "date": "2021-10",
        "url": "https://www.strategie-plan.gouv.fr/files/files/Publications/2021/1014%20Reforme%20de%20la%20fiscalit"
        "%C3%A9%20du%20capital/fs-2021-troisieme_rapport-fiscalite_du_capital-octobre.pdf",
        "sha256": "27feff4dd33bf2aa8e7759d914ca6f5a5d0a42a80511d1a8cd20b1631bcd4031",
        "octets": 4285134,
        "fichier": "fs-2021-troisieme_rapport-fiscalite_du_capital-octobre.pdf",
        "copie_dila": {
            "url": "https://www.vie-publique.fr/files/rapport/pdf/281944.pdf",
            "sha256": "0803fbc4f94dde1291fce67e75697570801d130e1407fcd038b315db8736b817",
            "octets": 4338744,
            "note": NOTE_DILA,
        },
        "pages": "p. 81 (page 83 du PDF, dans les deux fichiers), graphique 9, sa note et le texte de la page",
        "usage": "définition de S : dénominateur = RFR, numérateur = revenus du capital taxables au PFU ; profil de "
        "2017 à 2019 (pas de ligne : valeurs ci-dessous)",
        "valeurs": [
            {"grandeur": "S au-delà du 99,9e centile", "annee": 2017, "valeur_pourcent": 45, "nature": "ecrit"},
            {"grandeur": "S au-delà du 99,9e centile", "annee": 2018, "borne_basse_pourcent": 55, "nature": "ecrit"},
            {"grandeur": "S au-delà du 99,9e centile", "annee": 2019, "borne_basse_pourcent": 55, "nature": "ecrit"},
        ],
        "licence": LICENCE_FS,
        "mention": "Source : France Stratégie, Comité d'évaluation des réformes de la fiscalité du capital, "
        "troisième rapport, octobre 2021, licence Ouverte 2.0",
    },
    {
        "id": "c",
        "registre": "france-strategie-isf-2023",
        "titre": "Comité d'évaluation des réformes de la fiscalité du capital, rapport final",
        "auteur": "France Stratégie",
        "date": "2023-10",
        "url": "https://www.strategie-plan.gouv.fr/files/files/Publications/Rapport/fs-2023-rapport-isf-quatrieme_"
        "rapport_complet_17octobre_2.pdf",
        "sha256": "054482853fde6777a88a6da92427b66da13e9ab447b5e81b225a8de1b698a8df",
        "octets": 7761754,
        "fichier": "fs-2023-rapport-isf-quatrieme_rapport_complet_17octobre_2.pdf",
        "copie_dila": {
            "url": "https://www.vie-publique.fr/files/rapport/pdf/292639.pdf",
            "sha256": "fe3d8a87c4a8a5046a7771eff96ed63fc2c65eeada506e41166077eda2ce519e",
            "octets": 7764613,
            "note": NOTE_DILA,
        },
        "pages": "p. 191, texte, et p. 192, graphique 54a (page du PDF = page imprimée dans la copie DILA, page "
        "imprimée + 2 dans le fichier officiel)",
        "usage": "décomposition de la hausse du revenu du 0,1 % le plus aisé (foyers classés par RFR par part) de "
        "2020 à 2021, route B du transport (pas de ligne : valeurs ci-dessous)",
        "valeurs": [
            {
                "grandeur": "hausse du revenu du 0,1 % le plus aisé, 2020 à 2021",
                "valeur_pourcent": 37,
                "nature": "ecrit",
            },
            {
                "grandeur": "part de cette hausse due aux plus-values mobilières de droit commun",
                "valeur_pourcent": 44,
                "nature": "ecrit",
            },
            {"grandeur": "part de cette hausse due aux dividendes", "valeur_pourcent": 36, "nature": "ecrit"},
        ],
        "licence": LICENCE_FS,
        "mention": "Source : France Stratégie, Comité d'évaluation des réformes de la fiscalité du capital, rapport "
        "final, octobre 2023, licence Ouverte 2.0",
    },
]

# --- série publiée : (année, groupe, valeur en pourcent, nature, page), recopiée du § 2 du pré-enregistrement ----

PAGE_G4 = "p. 7, graphique 4"
SERIE: list[tuple[int, str, float, str, str]] = [
    (2017, "> 99,9", 45, "lecture_graphique", PAGE_G4),
    (2018, "> 99,9", 58, "lecture_graphique", PAGE_G4),
    (2019, "> 99,9", 56, "lecture_graphique", PAGE_G4),
    (2020, "> 99,9", 54, "ecrit", PAGE_G4 + ", lecture sous le graphique"),
    (2020, "99-99,1", 7.2, "lecture_graphique", PAGE_G4),
    (2020, "99,1-99,2", 8.1, "lecture_graphique", PAGE_G4),
    (2020, "99,2-99,3", 8.6, "lecture_graphique", PAGE_G4),
    (2020, "99,3-99,4", 9.6, "lecture_graphique", PAGE_G4),
    (2020, "99,4-99,5", 10.6, "lecture_graphique", PAGE_G4),
    (2020, "99,5-99,6", 12.1, "lecture_graphique", PAGE_G4),
    (2020, "99,6-99,7", 14.9, "lecture_graphique", PAGE_G4),
    (2020, "99,7-99,8", 18.1, "lecture_graphique", PAGE_G4),
    (2020, "99,8-99,9", 24.6, "lecture_graphique", PAGE_G4),
]
PRECISION_SERIE = 0.5  # points : arrondi au point (54 %) ou lecture graphique (pré-enregistrement, § 2 et § 4)
FRACTILES_2020 = [g for a, g, *_ in SERIE if a == 2020 and g != "> 99,9"]
BORNES_TEXTE_2020 = (7, 25)  # p. 7 : la part des autres centièmes du 1 % est comprise entre 7 % et 25 %

# --- masses de la déclaration n° 2042 --------------------------------------------------------------------------

CASES_CAPITAL = ("2DC", "2TR", "3VG", "3UA")  # revenus du capital éligibles au PFU (pré-enregistrement, § 1)
CASES_SALAIRES = ("1AJ", "1BJ")
MASSES: dict[int, tuple[str, ...]] = {
    2020: CASES_CAPITAL + CASES_SALAIRES,
    2021: CASES_CAPITAL + CASES_SALAIRES,
    2024: CASES_SALAIRES,  # les quatre cases de 2024 sont dans decl2042_cases.json
}
# Valeurs du pré-enregistrement (§ 1 et § 2), en milliards d'euros arrondis : recoupement du check().
MASSES_PREENREGISTREES: dict[int, dict[str, float]] = {
    2020: {"2DC": 23.62, "2TR": 4.17, "3VG": 11.37, "3UA": 3.69},
    2021: {"2DC": 33.56, "2TR": 4.18, "3VG": 19.29, "3UA": 5.73},
}
SALAIRES_PREENREGISTRES: dict[int, float] = {2020: 654.5, 2021: 681.3, 2024: 791.2}  # 1AJ + 1BJ, Md€ à 0,1 près

# --- bloc preenregistrement ---------------------------------------------------------------------------------
# Valeurs du texte du pré-enregistrement (§ 4, inchangées par l'erratum du § 12, commit d98d5f9), recopiées sans
# modification : fourchette de S, borne basse de la mesure quand le poste des capitaux est mélangé (α < 1), et,
# pour information, l'enveloppe transportée et son centre du § 12.2. None remettrait le bloc « en_attente ».
PREENREGISTREMENT: dict | None = {
    "statut": "recopie",
    "renvoi": f"{PREENREGISTREMENT_TEXTE}, § 4 et § 10, erratum du § 12 (d98d5f9) et décisions du § 13",
    "fourchette_s": {"basse": 0.55, "haute": 0.73, "bornes_incluses": True},
    "borne_basse_mesure": {
        "facteur": 0.55,
        "alpha_reference": 0.96,
        "formule": "0,55 × min(1, ᾱ / 0,96)",
        "structure_actuelle": {"alpha": 0.872083, "borne_basse": 0.50},
    },
    "enveloppe_transportee": {"basse": 0.5665, "haute": 0.7186, "centre": 0.646},
}


def bloc_preenregistrement() -> dict:
    if PREENREGISTREMENT is None:
        return {
            "statut": "en_attente",
            "renvoi": f"{PREENREGISTREMENT_TEXTE}, § 4 et § 10 ; erratum du § 12 attendu",
            "fourchette_s": None,
            "borne_basse_mesure": None,
        }
    return PREENREGISTREMENT


# --- construction -------------------------------------------------------------------------------------------


def _exports(manifest: dict, textes: dict[int, str]) -> tuple[list[dict], dict[int, dict]]:
    """Provenances d2020, d2021, d2024 et cases lues par année. `textes` : année → contenu de l'export."""
    from ..sources import dgfip_ir_2042 as d2042

    attendus = {a: f for a, (f, _s) in d2042.HISTORIQUE.items()} | {d2042.ANNEE: d2042.FICHIER}
    shas = {a: s for a, (_f, s) in d2042.HISTORIQUE.items()} | {d2042.ANNEE: d2042.SHA256}
    prov, cases = [], {}
    for annee in MASSES:
        fichier = attendus[annee]
        e = manifest.get(fichier)
        if e is None:
            raise ValueError(
                f"{fichier} absent du manifeste du cache (lancer `python -m pipeline fetch dgfip_ir_2042`)"
            )
        if e["sha256"] != shas[annee]:
            raise ValueError(f"{fichier} : sha256 {e['sha256']} ≠ {shas[annee]} (export republié : à revérifier)")
        prov.append(
            {
                "id": f"d{annee}",
                "registre": d2042.REGISTRE,
                "url": e["url"],
                "sha256": e["sha256"],
                "octets": e["bytes"],
                "fichier": fichier,
                "recupere_le": e["retrieved"],
                "onglet": "export JSON",
                "filtre": f"annee = {annee}",
                "licence": d2042.DgfipIr2042.info.licence,
                "mention": d2042.DgfipIr2042.info.mention,
            }
        )
        cases[annee] = {r["case"]: r for r in d2042.lire_export(textes[annee], annee)}
    return prov, cases


def construire(manifest: dict, textes: dict[int, str]) -> dict:
    """Objet du fichier. `manifest` : manifeste du cache de dgfip_ir_2042 ; `textes` : année → export JSON."""
    prov_d, cases = _exports(manifest, textes)
    lignes = []
    for annee, groupe, valeur, nature, page in SERIE:
        lignes.append(
            {
                "bloc": "serie_publiee",
                "annee": annee,
                "groupe": groupe,
                "libelle": None,
                "valeur": valeur,
                "unite": "pourcent du RFR",
                "nombre": None,
                "nature": nature,
                "precision": PRECISION_SERIE,
                "source": "a",
                "page": page,
            }
        )
    for annee, codes in MASSES.items():
        for c in codes:
            r = cases[annee].get(c)
            if r is None or r["montant"] is None or r["nombre"] is None:
                raise ValueError(f"export 2042 de {annee} : case {c} absente ou sans valeur")
            lignes.append(
                {
                    "bloc": "masse_2042",
                    "annee": annee,
                    "groupe": c,
                    "libelle": r["libelle"],
                    "valeur": r["montant"],
                    "unite": "euros",
                    "nombre": r["nombre"],
                    "nature": "ecrit",
                    "precision": None,
                    "source": f"d{annee}",
                    "page": None,
                }
            )
    return {
        "format": FORMAT,
        "version_format": 1,
        "titre": TITRE,
        "episode": EPISODE,
        "usage": USAGE,
        "provenance": [*PUBLICATIONS, *prov_d],
        "extraction": (
            "Lignes serie_publiee : valeurs de la source (a) recopiées du § 2 de "
            f"{PREENREGISTREMENT_TEXTE} sans arrondi (54 % écrit pour 2020 au-delà de 99,9 ; les autres en "
            "lecture du graphique par econometre, en pixels sur un rendu à 260 dpi ; la même lecture donne 53,8 % "
            "pour le 54 % écrit). Lignes masse_2042 : exports JSON de l'API (provenances d2020, d2021, d2024), "
            "montants et nombres tels que publiés. 1AJ et 1BJ de 2021 sont publiés en millions entiers d'euros "
            "(six zéros finals, comme 1AS et 9AB de la même année) : constat, non écrit par la source. Le libellé "
            "publié de 3UA diffère selon l'année (2020 : « après abattement », abrégé ; 2021 et 2024 : « avant "
            "abattement ») ; les montants sont copiés tels quels, sans interprétation. Les quatre cases "
            "du capital de 2024 sont dans decl2042_cases.json. Bloc preenregistrement : valeurs du texte du "
            "pré-enregistrement (non de la source), recopiées sans modification."
        ),
        "colonnes": COLONNES,
        "lignes": lignes,
        "preenregistrement": bloc_preenregistrement(),
    }


def _textes(manifest: dict) -> dict[int, str]:
    from ..sources import dgfip_ir_2042 as d2042

    fichiers = {a: f for a, (f, _s) in d2042.HISTORIQUE.items()} | {d2042.ANNEE: d2042.FICHIER}
    return {a: (fetch.cache_dir(SOURCE_2042) / fichiers[a]).read_text(encoding="utf-8") for a in MASSES}


def _cache_complet() -> bool:
    from ..sources import dgfip_ir_2042 as d2042

    man = fetch.read_manifest(SOURCE_2042)
    fichiers = [f for f, _s in d2042.HISTORIQUE.values()] + [d2042.FICHIER]
    return all(f in man and (fetch.cache_dir(SOURCE_2042) / f).exists() for f in fichiers)


def build() -> None:
    man = fetch.read_manifest(SOURCE_2042)
    texte = dumps(construire(man, _textes(man)))
    atomic_write_text(paths.VALIDATION_DONNEES / NOM, texte)
    print(f"    → validation/donnees/{NOM} ({len(texte.encode('utf-8')) / 1e3:.1f} ko)")


# --- contrôles --------------------------------------------------------------------------------------------


def _registre() -> dict[str, dict]:
    return {e["id"]: e for e in yaml.safe_load(paths.REGISTRE_SOURCES.read_text(encoding="utf-8")) or []}


def _controle_provenance(d: dict, registre: dict) -> list[tuple[str, str]]:
    out = []
    prov = d.get("provenance") or []
    ids = [p.get("id") for p in prov]
    attendus = ["a", "b", "c"] + [f"d{a}" for a in MASSES]
    if ids != attendus:
        return [("ECHEC", f"{NOM} : provenances {ids} ≠ {attendus}")]
    man = fetch.read_manifest(SOURCE_2042)
    for p in prov:
        cles = ["registre", "url", "sha256", "octets", "fichier", "licence", "mention"]
        cles += ["titre", "auteur", "date", "pages", "usage"] if len(p["id"]) == 1 else ["onglet", "filtre"]
        manquantes = [c for c in cles if p.get(c) in (None, "")]
        if manquantes:
            out.append(("ECHEC", f"{NOM} : provenance {p['id']} sans {manquantes}"))
        copies = [p] + ([p["copie_dila"]] if "copie_dila" in p else [])
        for q in copies:
            if not re.fullmatch(r"[0-9a-f]{64}", str(q.get("sha256", ""))) or not isinstance(q.get("octets"), int):
                out.append(("ECHEC", f"{NOM} : provenance {p['id']} : sha256 ou taille invalide ({q.get('url')})"))
        if not re.match(r"Licence Ouverte (Etalab )?2\.0", str(p.get("licence", ""))):
            out.append(("ECHEC", f"{NOM} : provenance {p['id']} : licence {p.get('licence')!r} non vérifiée"))
        e = registre.get(p.get("registre"))
        if e is None:
            out.append(("ECHEC", f"{NOM} : entrée {p.get('registre')!r} absente de sources/registre.yaml"))
            continue
        if e.get("statut") != "verifiee":
            out.append(("NOTE", f"{NOM} : {p['registre']} au statut {e.get('statut')}"))
        notes_sha = set(re.findall(r"\b[0-9a-f]{64}\b", str(e.get("note", ""))))
        if not any(q.get("sha256") in notes_sha for q in copies):
            out.append(
                (
                    "ALERTE",
                    f"{NOM} : provenance {p['id']} : aucune empreinte citée dans la note du registre {p['registre']} "
                    "(à reporter par verificateur-sources)",
                )
            )
        if p["id"].startswith("d") and man and man.get(p["fichier"], {}).get("sha256") not in (None, p["sha256"]):
            out.append(("ECHEC", f"{NOM} : {p['fichier']} : sha256 ≠ manifeste du cache"))
    return out


def _controle_lignes(d: dict) -> list[tuple[str, str]]:
    out = []
    colonnes = list(COLONNES)
    if list(d.get("colonnes", {})) != colonnes:
        return [("ECHEC", f"{NOM} : colonnes {list(d.get('colonnes', {}))} ≠ contrat {colonnes}")]
    lignes = d.get("lignes")
    if not isinstance(lignes, list) or not lignes:
        return [("ECHEC", f"{NOM} : aucune ligne")]
    for k, r in enumerate(lignes):
        if list(r) != colonnes:
            return [("ECHEC", f"{NOM} : ligne {k} : clés {list(r)} ≠ colonnes")]
    serie = [r for r in lignes if r["bloc"] == "serie_publiee"]
    masses = [r for r in lignes if r["bloc"] == "masse_2042"]
    if len(serie) + len(masses) != len(lignes):
        out.append(("ECHEC", f"{NOM} : bloc inconnu"))
    # Série publiée : identique aux valeurs du pré-enregistrement recopiées dans ce module, unités, natures.
    lu = [(r["annee"], r["groupe"], r["valeur"], r["nature"], r["page"]) for r in serie]
    if lu != SERIE:
        out.append(("ECHEC", f"{NOM} : série publiée ≠ valeurs recopiées du pré-enregistrement (SERIE)"))
    for r in serie:
        if (r["unite"], r["source"], r["precision"], r["libelle"], r["nombre"]) != (
            "pourcent du RFR",
            "a",
            PRECISION_SERIE,
            None,
            None,
        ):
            out.append(("ECHEC", f"{NOM} : série {r['annee']} {r['groupe']} : unité, source ou précision inattendue"))
        if r["nature"] not in ("ecrit", "lecture_graphique") or not 0 < r["valeur"] < 100:
            out.append(("ECHEC", f"{NOM} : série {r['annee']} {r['groupe']} : nature ou valeur hors de ]0, 100["))
    g1 = {r["annee"]: r for r in serie if r["groupe"] == "> 99,9"}
    if sorted(g1) != [2017, 2018, 2019, 2020] or g1.get(2020, {}).get("nature") != "ecrit":
        out.append(("ECHEC", f"{NOM} : G1 attendu de 2017 à 2020, 2020 écrit dans la source"))
    frac = [r["valeur"] for r in serie if r["annee"] == 2020 and r["groupe"] != "> 99,9"]
    bas, haut = BORNES_TEXTE_2020
    if (
        len(frac) != 9
        or frac != sorted(frac)
        or not all(bas - PRECISION_SERIE <= v <= haut + PRECISION_SERIE for v in frac)
        or (2020 in g1 and frac and g1[2020]["valeur"] <= frac[-1])
    ):
        out.append(("ECHEC", f"{NOM} : centièmes de 2020 non croissants, hors de [7, 25] ou au-dessus de G1"))
    # Masses : cases et années attendues, unités, entiers positifs, recoupement avec le pré-enregistrement.
    attendu = [(a, c) for a, codes in MASSES.items() for c in codes]
    if [(r["annee"], r["groupe"]) for r in masses] != attendu:
        return out + [("ECHEC", f"{NOM} : masses {[(r['annee'], r['groupe']) for r in masses]} ≠ {attendu}")]
    par = {(r["annee"], r["groupe"]): r for r in masses}
    for r in masses:
        if r["unite"] != "euros" or r["nature"] != "ecrit" or r["source"] != f"d{r['annee']}":
            out.append(("ECHEC", f"{NOM} : masse {r['annee']} {r['groupe']} : unité, nature ou source inattendue"))
        if not all(isinstance(r[c], int) and r[c] > 0 for c in ("valeur", "nombre")):
            out.append(("ECHEC", f"{NOM} : masse {r['annee']} {r['groupe']} : valeur ou nombre absent ou non entier"))
            return out
    for annee, ref in MASSES_PREENREGISTREES.items():
        for c, v in ref.items():
            if abs(par[(annee, c)]["valeur"] / 1e9 - v) > 0.005:
                out.append(("ECHEC", f"{NOM} : {c} {annee} = {par[(annee, c)]['valeur']} € ≠ {v} Md€ (§ 1)"))
    for annee, v in SALAIRES_PREENREGISTRES.items():
        s = sum(par[(annee, c)]["valeur"] for c in CASES_SALAIRES)
        if abs(s / 1e9 - v) > 0.05:
            out.append(("ECHEC", f"{NOM} : 1AJ + 1BJ {annee} = {s} € ≠ {v} Md€ (§ 2)"))
    decl = paths.VALIDATION_DONNEES / "decl2042_cases.json"
    if decl.exists():
        d24 = {r["case"]: r for r in json.loads(decl.read_text(encoding="utf-8"))["lignes"]}
        for c in CASES_SALAIRES:
            r = par[(2024, c)]
            if c not in d24 or (d24[c]["montant"], d24[c]["nombre"]) != (r["valeur"], r["nombre"]):
                out.append(("ECHEC", f"{NOM} : {c} 2024 ≠ decl2042_cases.json"))
    else:
        out.append(("NOTE", f"{NOM} : decl2042_cases.json absent, 2024 non recoupé"))
    capital = {a: sum(par[(a, c)]["valeur"] for c in CASES_CAPITAL) for a in MASSES_PREENREGISTREES}
    salaires = {a: sum(par[(a, c)]["valeur"] for c in CASES_SALAIRES) for a in MASSES}
    out.append(
        (
            "OK",
            f"{NOM} : capital éligible au PFU (2DC + 2TR + 3VG + 3UA) "
            + ", ".join(f"{a} {v} €" for a, v in capital.items())
            + " ; salaires 1AJ + 1BJ "
            + ", ".join(f"{a} {v} €" for a, v in salaires.items()),
        )
    )
    return out


def _controle_preenregistrement(d: dict) -> list[tuple[str, str]]:
    b = d.get("preenregistrement")
    if not isinstance(b, dict) or not b.get("renvoi"):
        return [("ECHEC", f"{NOM} : bloc preenregistrement absent ou sans renvoi")]
    if b.get("statut") == "en_attente":
        return [("ALERTE", f"{NOM} : bloc preenregistrement en attente (erratum du § 12 du pré-enregistrement)")]
    if b.get("statut") != "recopie":
        return [("ECHEC", f"{NOM} : statut du bloc preenregistrement {b.get('statut')!r} inattendu")]
    f, m = b.get("fourchette_s") or {}, b.get("borne_basse_mesure") or {}
    env = b.get("enveloppe_transportee") or {}
    try:
        sa = m["structure_actuelle"]
        ok = (
            0 < f["basse"] < f["haute"] < 1
            and 0 < m["facteur"] <= f["basse"]
            and 0 < m["alpha_reference"] <= 1
            # borne basse de la structure actuelle = facteur × min(1, α / α_ref), arrondie au point
            and round(m["facteur"] * min(1, sa["alpha"] / m["alpha_reference"]), 2) == sa["borne_basse"]
            # enveloppe et centre dans la fourchette (règle du § 4 : enveloppe ± 1 point, arrondie vers l'extérieur)
            and f["basse"] <= env["basse"] - 0.01 < env["centre"] < env["haute"] + 0.01 <= f["haute"]
        )
    except (KeyError, TypeError):
        ok = False
    if not ok:
        return [("ECHEC", f"{NOM} : fourchette ou borne basse du bloc preenregistrement incohérente")]
    if b != PREENREGISTREMENT:
        return [("ECHEC", f"{NOM} : bloc preenregistrement ≠ valeurs du constructeur")]
    return [
        (
            "OK",
            f"{NOM} : fourchette de S [{f['basse']} ; {f['haute']}], borne basse {m['formule']} "
            f"({sa['borne_basse']} pour α = {sa['alpha']}) ; centre transporté {env['centre']} (pré-enregistrement)",
        )
    ]


def check(jeu_dir: Path) -> list[tuple[str, str]]:
    """Contrôle validation/donnees/ir_rec_sommet.json (jeu_dir n'est pas lu : ce fichier ne va pas au jeu)."""
    p = paths.VALIDATION_DONNEES / NOM
    if not p.exists():
        return [("ECHEC", f"validation/donnees/{NOM} absent (lancer `python -m pipeline ir_rec_sommet`)")]
    out = []
    taille = p.stat().st_size
    if taille > TAILLE_MAX:
        out.append(("ECHEC", f"{NOM} : {taille} octets > budget de {TAILLE_MAX}"))
    d = json.loads(p.read_text(encoding="utf-8"))
    if d.get("format") != FORMAT or d.get("version_format") != 1:
        return out + [("ECHEC", f"{NOM} : format {d.get('format')!r} inattendu")]
    for cle, attendu in (("titre", TITRE), ("episode", EPISODE), ("usage", USAGE)):
        if d.get(cle) != attendu:
            out.append(("ECHEC", f"{NOM} : {cle} {d.get(cle)!r} ≠ {attendu!r}"))
    if not d.get("extraction"):
        out.append(("ECHEC", f"{NOM} : clé extraction absente"))
    out += _controle_provenance(d, _registre())
    out += _controle_lignes(d)
    out += _controle_preenregistrement(d)
    if _cache_complet():
        man = fetch.read_manifest(SOURCE_2042)
        if p.read_text(encoding="utf-8") != dumps(construire(man, _textes(man))):
            out.append(("ECHEC", f"{NOM} n'est pas à jour avec le cache (`python -m pipeline ir_rec_sommet`)"))
    else:
        out.append(("NOTE", f"{NOM} : exports 2042 absents du cache, fraîcheur non recontrôlée"))
    if not any(n == "ECHEC" for n, _ in out):
        out.append(("OK", f"{NOM} : {len(d['lignes'])} lignes, {taille / 1e3:.1f} ko"))
    return out
