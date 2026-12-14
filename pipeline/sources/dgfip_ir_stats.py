"""DGFiP, tableaux statistiques de l'impôt sur le revenu publiés sur impots.gouv.fr (revenus 2024).

Seize classeurs .xlsx de la rubrique « Statistiques - impôt sur le revenu » d'impots.gouv.fr, chacun
inscrit à son entrée de sources/registre.yaml (champ `registre` du manifeste) :

* PAR_003 national (node/25518) : répartition de l'impôt moyen par dixième de revenu fiscal de
  référence (RFR) par part, onglet `a2024` ;
* taux marginal (node/25519) : nombre de foyers et impôt net par taux marginal du barème, onglet `2024` ;
* PAR_003 régionaux (node/25521 à node/25534) : la même répartition pour les 13 régions métropolitaines
  et les régions d'outre-mer ensemble, onglet `2024`.

Seuls les onglets du millésime 2024 sont lus (6e émission des revenus 2024). Les valeurs sont gardées
dans l'unité publiée (milliers d'euros, milliers ou millions de foyers) et à la précision du fichier :
la cible d'IR-REC se calcule à partir des valeurs à pleine précision des tableaux régionaux. La
mention d'unité de chaque onglet est lue et contrôlée ; aucune unité n'est supposée.

Les URL sont celles des fichiers vers lesquels redirigent les pages node/<n> (relevées le 2026-12-13) :
pas de découverte réseau à chaque exécution, le sha256 du manifeste fige le fichier lu.
"""

from __future__ import annotations

import io
import re
import unicodedata
from dataclasses import dataclass

from ..core import xlsx
from ..core.source import Resultat, Source, SourceInfo
from ..core.store import Colonne

MILLESIME = "DGFiP, tableaux statistiques de l'IR, revenus 2024 (PAR_003 : 6e émission)"
BASE = (
    "https://www.impots.gouv.fr/sites/default/files/media/9_statistiques/0_etudes_et_stats/1_statistiques/"
    "1_impots_particuliers/ir/"
)
PAGE = "https://www.impots.gouv.fr/node/25518"  # page du tableau PAR_003 national (redirige vers le classeur)
ANNEE = 2024


@dataclass(frozen=True)
class Classeur:
    node: int
    fichier: str
    registre: str
    onglet: str
    zone: str  # « FR » (national) ou territoire du jeu (NUTS 2024)
    titre_attendu: str  # mots du titre de l'onglet (régionaux), sans accents, en majuscules ; vide sinon

    @property
    def url(self) -> str:
        return BASE + self.fichier


NATIONAL = Classeur(25518, "nid_25518_ir_deciles_rfr_par_part.xlsx", "dgfip-ir-deciles-rfr-part", "a2024", "FR", "")
TAUX_MARGINAL = Classeur(25519, "nid_25519_ir_taux_marginal.xlsx", "dgfip-ir-taux-marginal", "2024", "FR", "")


def _regional(node: int, slug: str, zone: str, titre: str, slug_registre: str | None = None) -> Classeur:
    return Classeur(
        node,
        f"nid_{node}_ir_deciles_rfr_par_part_{slug}.xlsx",
        f"dgfip-ir-deciles-rfr-part-{slug_registre or slug.replace('_', '-')}",
        str(ANNEE),
        zone,
        titre,
    )


# Ordre des territoires du jeu (pipeline/nomenclatures/territoires.yaml) : FR1, FRB … FRM, FRY.
REGIONAUX = [
    _regional(25529, "ile_de_france", "FR1", "ILE DE FRANCE"),
    _regional(25524, "centre_val_de_loire", "FRB", "CENTRE VAL DE LOIRE"),
    _regional(25522, "bourgogne_franche_comte", "FRC", "BOURGOGNE FRANCHE COMTE"),
    _regional(25530, "normandie", "FRD", "NORMANDIE"),
    _regional(25528, "hauts_de_france", "FRE", "HAUTS DE FRANCE"),
    _regional(25527, "grand_est", "FRF", "GRAND EST"),
    _regional(25533, "pays_de_la_loire", "FRG", "PAYS DE LA LOIRE"),
    _regional(25523, "bretagne", "FRH", "BRETAGNE"),
    _regional(25531, "nouvelle_aquitaine", "FRI", "NOUVELLE AQUITAINE"),
    _regional(25532, "occitanie", "FRJ", "OCCITANIE"),
    _regional(25521, "auvergne_rhone_alpes", "FRK", "AUVERGNE RHONE ALPES"),
    _regional(25534, "provence_alpes_cote_d_azur", "FRL", "PROVENCE ALPES"),
    _regional(25525, "corse", "FRM", "CORSE"),
    _regional(25526, "regions_outre_mer", "FRY", "REGIONS D OUTRE MER", slug_registre="outre-mer"),
]
CLASSEURS = [NATIONAL, TAUX_MARGINAL, *REGIONAUX]

# Colonnes du tableau PAR_003 : (nom, en-tête du fichier, description).
COLONNES_PAR003 = [
    ("parts_moyen", "Nombre de parts moyen", "Nombre moyen de parts fiscales par foyer."),
    ("rfr_moyen_par_part_keuros", "RFR moyen par part", "Revenu fiscal de référence moyen par part."),
    (
        "impot_bareme_moyen_par_part_keuros",
        "Impôt au barème moyen par part",
        "Impôt au barème (droits simples, grandeur de la cible d'IR-REC) moyen par part.",
    ),
    (
        "impot_forfaitaire_moyen_par_part_keuros",
        "Impôt forfaitaire et impositions additionnelles moyens par part",
        "Impôt forfaitaire et impositions additionnelles moyens par part.",
    ),
    ("cehr_moyen_par_part_keuros", "CEHR moyenne par part", "Contribution exceptionnelle sur les hauts revenus."),
    ("rici_moyen_par_part_keuros", "RICI (hors PFU) moyen par part", "Réductions et crédits d'impôt par part."),
    ("ir_net_moyen_par_part_keuros", "IR net moyen par part", "Impôt net moyen par part."),
]


def _norm(v) -> str:
    """Minuscules, espaces réduits, sans accents ni ponctuation finale."""
    s = unicodedata.normalize("NFKD", str(v if v is not None else ""))
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", s).strip().lower()


def _mots(v) -> str:
    return re.sub(r"[^A-Z0-9]+", " ", _norm(v).upper()).strip()


def _reel(v) -> float | None:
    """Valeur numérique d'une cellule ; null pour une cellule vide, « . » ou « n.s » (non significatif)."""
    if v is None:
        return None
    s = str(v).strip()
    if s in ("", ".", "-") or s.lower().startswith("n.s"):
        return None
    return float(s)


def _mention_unites(lignes: list[list]) -> str:
    for r in lignes[:8]:
        for c in r:
            if c and _norm(c).startswith("(nombres en"):
                return _norm(c)
    raise ValueError("mention d'unité « (nombres en … ) » introuvable")


def lire_par003(lignes: list[list], classeur: Classeur) -> tuple[list[dict], dict]:
    """Onglet PAR_003 (national ou régional) → (lignes par dixième, effectif).

    Lignes : dixièmes 1 à 10, « dont dernier centième », « dont dernier millième » (national seulement),
    « Moyenne pour l'ensemble ». Effectif : ligne « Nombre de foyers » (national, en millions) ou
    « Nombre de redevables » (régional, en milliers)."""
    unites = _mention_unites(lignes)
    if "milliers d'euros" not in unites:
        raise ValueError(f"{classeur.fichier} : montants attendus en milliers d'euros, mention {unites!r}")
    unite_effectif = "millions" if unites.startswith("(nombres en millions") else "milliers"
    if unite_effectif == "milliers" and not unites.startswith("(nombres en milliers"):
        raise ValueError(f"{classeur.fichier} : unité des nombres illisible : {unites!r}")
    if classeur.titre_attendu:
        titre = next((_mots(r[0]) for r in lignes[:5] if r and r[0] and _mots(r[0]).startswith("REGION")), "")
        if classeur.titre_attendu not in titre:
            raise ValueError(f"{classeur.fichier} : titre {titre!r} sans {classeur.titre_attendu!r}")
    k = next(i for i, r in enumerate(lignes) if any(_norm(c) == "nombre de parts moyen" for c in r))
    entete = [_norm(c) for c in lignes[k]]
    cols = {}
    for nom, libelle, _ in COLONNES_PAR003:
        if _norm(libelle) not in entete:
            raise ValueError(f"{classeur.fichier} : colonne « {libelle} » introuvable")
        cols[nom] = entete.index(_norm(libelle))
    j_inf = next(j for j, c in enumerate(entete) if c.startswith("borne inferieure du dixieme"))
    j_sup = next(j for j, c in enumerate(entete) if c.startswith("borne superieure du dixieme"))
    out, effectif = [], None
    for r in lignes[k + 1 :]:
        r = list(r) + [None] * 16
        tete = _norm(r[0])
        if not tete:
            continue
        if re.fullmatch(r"\d+", tete):
            ligne, dixieme = tete, int(tete)
        elif tete.startswith("dont dernier centieme"):
            ligne, dixieme = "dernier_centieme", None
        elif tete.startswith("dont dernier millieme"):
            ligne, dixieme = "dernier_millieme", None
        elif tete.startswith("moyenne pour l'ensemble"):
            ligne, dixieme = "ensemble", None
        elif tete in ("nombre de foyers", "nombre de redevables"):
            effectif = {
                "zone": classeur.zone,
                "registre": classeur.registre,
                "onglet": classeur.onglet,
                "libelle": str(r[0]).strip(),
                "valeur": _reel(r[1]),
                "unite": unite_effectif,
            }
            break
        else:
            break
        out.append(
            {
                "zone": classeur.zone,
                "registre": classeur.registre,
                "onglet": classeur.onglet,
                "ligne": ligne,
                "dixieme": dixieme,
                "borne_inferieure_keuros": _reel(r[j_inf]),
                "borne_superieure_keuros": _reel(r[j_sup]),
                **{nom: _reel(r[j]) for nom, j in cols.items()},
            }
        )
    dixiemes = [r["dixieme"] for r in out if r["dixieme"] is not None]
    if dixiemes != list(range(1, 11)):
        raise ValueError(f"{classeur.fichier} : dixièmes {dixiemes} ≠ 1 à 10")
    if not any(r["ligne"] == "ensemble" for r in out) or effectif is None or effectif["valeur"] is None:
        raise ValueError(f"{classeur.fichier} : ligne « Moyenne pour l'ensemble » ou effectif introuvable")
    return out, effectif


TAUX_ATTENDUS = [0.0, 0.11, 0.30, 0.41, 0.45]


def lire_taux_marginal(lignes: list[list], classeur: Classeur) -> list[dict]:
    """Onglet du tableau par taux marginal : 5 tranches du barème et le total."""
    unites = _mention_unites(lignes)
    if not unites.startswith("(nombres en milliers") or "millions d'euros" not in unites:
        raise ValueError(f"{classeur.fichier} : unités inattendues {unites!r}")
    k = next(i for i, r in enumerate(lignes) if any(_norm(c) == "taux marginal" for c in r))
    entete = [_norm(c) for c in lignes[k]]
    j_taux, j_foyers = entete.index("taux marginal"), entete.index("nombre de foyers")
    j_impot = next(j for j, c in enumerate(entete) if c.startswith("montant total de l'impot net"))
    out = []
    for r in lignes[k + 1 :]:
        r = list(r) + [None] * 8
        tete = str(r[0] or "").strip()
        if not tete:
            break
        total = _norm(tete) == "total"
        if not total and _reel(r[j_taux]) is None:
            break
        out.append(
            {
                "onglet": classeur.onglet,
                "rang": len(out),
                "quotient_libelle": re.sub(r"\s+", " ", tete),
                "niveau": "total" if total else "tranche",
                "tranche_marginale": None if total else len(out) + 1,
                "taux_marginal": _reel(r[j_taux]),
                "nb_foyers_milliers": _reel(r[j_foyers]),
                "impot_net_millions_euros": _reel(r[j_impot]),
            }
        )
        if total:
            break
    tranches = [r for r in out if r["niveau"] == "tranche"]
    taux = [round(r["taux_marginal"], 6) for r in tranches]
    if taux != TAUX_ATTENDUS or not out or out[-1]["niveau"] != "total":
        raise ValueError(f"{classeur.fichier} : taux marginaux {taux} ou ligne TOTAL inattendus")
    return out


def _col(nom, t, unite, libelle, desc):
    return Colonne(nom, t, unite, libelle, desc)


COLS_IDENT = [
    _col("zone", "texte", "", "", "« FR » (tableau national) ou territoire du jeu (NUTS 2024) du tableau régional."),
    _col("registre", "texte", "", "", "Entrée de sources/registre.yaml du classeur."),
    _col("onglet", "texte", "", "(nom de l'onglet)", "Onglet lu (a2024 pour le national, 2024 pour les régionaux)."),
]


class DgfipIrStats(Source):
    info = SourceInfo(
        id="dgfip_ir_stats",
        titre="Impôt sur le revenu : tableaux statistiques de la DGFiP (PAR_003 et taux marginal, revenus 2024)",
        editeur="DGFiP, impots.gouv.fr (rubrique Statistiques)",
        page=PAGE,
        licence="Licence Ouverte Etalab 2.0 (mentions légales d'impots.gouv.fr)",
        mention="Source : DGFiP, tableaux statistiques de l'impôt sur le revenu (revenus 2024)",
        registre=NATIONAL.registre,
        description="Répartition de l'impôt moyen par dixième de RFR par part, France entière et par région "
        "(tableaux PAR_003), et nombre de foyers par taux marginal du barème. Chaque classeur a sa propre "
        "entrée du registre des sources (champ registre de chaque fichier).",
        utilise_pour=[
            "Cible d'IR-REC : impôt au barème des 14 territoires (validation/donnees/)",
            "Marge de calage des parts fiscales par dixième de RFR par part",
            "Témoins par taux marginal du barème",
        ],
    )
    colonnes = {
        "par003": [
            *COLS_IDENT,
            _col(
                "ligne",
                "texte",
                "",
                "(1re colonne)",
                "« 1 » à « 10 » (dixième), « dernier_centieme », « dernier_millieme » (national), « ensemble ».",
            ),
            _col("dixieme", "entier", "", "Numéro du dixième de RFR par part", "1 à 10 ; null hors dixièmes."),
            _col(
                "borne_inferieure_keuros",
                "reel",
                "milliers d'euros de RFR par part",
                "Borne inférieure du dixième de RFR par part",
                "Telle que publiée ; null pour le premier dixième et la ligne d'ensemble.",
            ),
            _col(
                "borne_superieure_keuros",
                "reel",
                "milliers d'euros de RFR par part",
                "Borne supérieure du dixième de RFR par part",
                "Telle que publiée ; null pour le dernier dixième et la ligne d'ensemble.",
            ),
            *[
                _col(nom, "reel", "parts" if nom == "parts_moyen" else "milliers d'euros par part", lib, desc)
                for nom, lib, desc in COLONNES_PAR003
            ],
        ],
        "par003_effectifs": [
            *COLS_IDENT,
            _col("libelle", "texte", "", "Nombre de foyers / Nombre de redevables", "Libellé exact de la ligne."),
            _col("valeur", "reel", "voir unite", "(2e colonne)", "Effectif publié, foyers imposés ou non."),
            _col("unite", "texte", "", "(nombres en …)", "« millions » (national) ou « milliers » (régionaux)."),
        ],
        "taux_marginal": [
            _col("onglet", "texte", "", "(nom de l'onglet)", "Onglet lu (2024)."),
            _col("rang", "entier", "", "", "Rang de la ligne (0 à 4 pour les tranches, 5 pour le total)."),
            _col("quotient_libelle", "texte", "", "Quotient familial (2)", "Libellé exact de la tranche."),
            _col("niveau", "texte", "", "", "« tranche » ou « total »."),
            _col(
                "tranche_marginale",
                "entier",
                "",
                "",
                "1 à 5 (taux de 0, 11, 30, 41, 45 %), comme la sortie tranche_marginale de FIS-001 ; "
                "null pour le total.",
            ),
            _col("taux_marginal", "reel", "fraction", "Taux marginal", "Taux marginal du barème ; null pour le total."),
            _col("nb_foyers_milliers", "reel", "milliers de foyers", "Nombre de foyers", "Foyers au barème."),
            _col(
                "impot_net_millions_euros",
                "reel",
                "millions d'euros",
                "Montant total de l'impôt net (3)",
                "Impôt net émis par voie de rôle après crédits d'impôt (note 3) : pas des droits simples.",
            ),
        ],
    }

    def fetch(self, force: bool = False) -> None:
        for c in CLASSEURS:
            self.download(
                c.url,
                c.fichier,
                force=force,
                expect_binary=True,
                extra=lambda _p, c=c: {"registre": c.registre, "page": f"https://www.impots.gouv.fr/node/{c.node}"},
            )

    def _lignes(self, c: Classeur) -> list[list]:
        contenu = (self.cache_dir / c.fichier).read_bytes()
        return list(xlsx.read_rows(io.BytesIO(contenu), c.onglet))

    def process(self) -> Resultat:
        par003, effectifs = [], []
        for c in [NATIONAL, *REGIONAUX]:
            lignes, effectif = lire_par003(self._lignes(c), c)
            par003 += lignes
            effectifs.append(effectif)
        taux = lire_taux_marginal(self._lignes(TAUX_MARGINAL), TAUX_MARGINAL)
        notes = controles(par003, effectifs, taux)
        for n in notes:
            print(f"    {n}")
        return Resultat(
            tables={"par003": par003, "par003_effectifs": effectifs, "taux_marginal": taux},
            millesime=MILLESIME,
            fichiers=[c.fichier for c in CLASSEURS],
            notes=notes,
            extra={"onglets": {c.fichier: c.onglet for c in CLASSEURS}, "revenus": ANNEE},
        )


def controles(par003: list[dict], effectifs: list[dict], taux: list[dict]) -> list[str]:
    """Contrôles de cohérence interne ; lève sur une incohérence, renvoie des notes sinon."""
    notes = []
    zones = [e["zone"] for e in effectifs]
    attendues = ["FR"] + [c.zone for c in REGIONAUX]
    if zones != attendues:
        raise ValueError(f"zones {zones} ≠ {attendues}")
    for z in zones:
        d = [r for r in par003 if r["zone"] == z and r["dixieme"] is not None]
        for a, b in zip(d, d[1:], strict=False):
            if a["borne_superieure_keuros"] != b["borne_inferieure_keuros"]:
                raise ValueError(f"{z} : borne supérieure du dixième {a['dixieme']} ≠ borne inférieure du suivant")
    regionaux = sum(e["valeur"] for e in effectifs if e["zone"] != "FR")
    national = next(e["valeur"] for e in effectifs if e["zone"] == "FR")
    notes.append(
        f"PAR_003 : {regionaux:.3f} milliers de redevables dans les 14 tableaux régionaux, "
        f"{national} millions de foyers au national (non-résidents compris)"
    )
    tranches = [r for r in taux if r["niveau"] == "tranche"]
    total = next(r for r in taux if r["niveau"] == "total")
    s = sum(r["nb_foyers_milliers"] for r in tranches)
    if abs(s - total["nb_foyers_milliers"]) > 0.01:
        raise ValueError(f"taux marginal : somme des tranches {s} ≠ total {total['nb_foyers_milliers']}")
    notes.append(f"taux marginal : 5 tranches, somme = total ({total['nb_foyers_milliers']} milliers de foyers)")
    return notes
