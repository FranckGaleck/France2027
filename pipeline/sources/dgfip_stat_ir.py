"""DGFiP Statistiques n° 7, n° 41 et n° 53 : classeurs des publications sur l'impôt sur le revenu (IR-2020).

Trois classeurs .xlsx de la collection « DGFiP Statistiques » (impots.gouv.fr), chacun inscrit à son entrée de
sources/registre.yaml (champ `registre` du manifeste du cache) :

* n° 7 (mai 2022, revenus 2020) : graphique 1 (montant d'émission de l'IR par année de revenus), tableau 2
  (déciles de RFR par part en 2020), tableau 3 (crédits et réductions d'impôt, revenus 2020) ;
* n° 41 (novembre 2025, revenus 2024) : graphique 1 (variations annuelles des composantes de l'IR), tableau 2
  (ligne « Total ») ;
* n° 53 (novembre 2026, revenus 2025) : mêmes éléments que le n° 41, un an plus tard.

Seules les cellules dont l'épisode validation/episodes/IR-2020.yaml a besoin sont lues (table `valeurs`, une
ligne par valeur publiée). Valeurs à la précision du fichier, dans l'unité publiée ; aucun calcul. Les en-têtes
et libellés de ligne sont contrôlés : un classeur réorganisé fait échouer process().

Unités : les en-têtes du tableau 2 des n° 41 et n° 53 disent « Montant (en Md€) », mais les cellules de la ligne
« Total » contiennent des euros (101 704 203 623 pour l'impôt au barème 2025 ; même valeur en euros dans la
note du registre) : la colonne `unite` dit « euros » et la colonne `entete` garde l'en-tête publié.

Source de validation seulement (`SOURCES_VALIDATION`), hors de l'Almanach du jeu. Les sha256 attendus sont
ceux du registre quand sa note en cite (n° 7), sinon ceux du manifeste du premier téléchargement (2026-12-14).
"""

from __future__ import annotations

import io
import re
import unicodedata
from dataclasses import dataclass

from ..core import xlsx
from ..core.source import Resultat, Source, SourceInfo
from ..core.store import Colonne

BASE = (
    "https://www.impots.gouv.fr/sites/default/files/media/9_statistiques/0_etudes_et_stats/0_publications/"
    "dgfip_statistiques/"
)
MILLESIME = "DGFiP Statistiques n° 7 (mai 2022), n° 41 (novembre 2025) et n° 53 (novembre 2026)"


@dataclass(frozen=True)
class Classeur:
    numero: int
    fichier: str
    chemin: str  # sous BASE
    registre: str
    sha256: str
    octets: int

    @property
    def url(self) -> str:
        return BASE + self.chemin + self.fichier


N07 = Classeur(
    7,
    "dgfip_statistiques_07_mai2022.xlsx",
    "2022/num07_05/",
    "dgfip-statistiques-07-ir-2020",
    "09fb08439a263794dd139c3fc30c889d10d59f299faf1b72b14ed4e8a4092b67",  # note du registre
    40_465,
)
N41 = Classeur(
    41,
    "dgfip_stat_41.xlsx",
    "2025/num41_11/",
    "dgfip-statistiques-41-ir-2024",
    "0d7fd5b950231738da88f7f62827fbd41da8247dac6ca1f3d93812452a76a4f8",  # manifeste ; taille = note du registre
    44_115,
)
N53 = Classeur(
    53,
    "dgfip_stat_53_ir_2025.xlsx",
    "2026/num53_11/",
    "dgfip-statistiques-53-ir-2025",
    "da182bc9fe100e5bfb60decd4b08b96eca05298411278ae845db041129592682",  # manifeste (2026-12-14)
    44_791,
)
CLASSEURS = [N07, N41, N53]


def _norm(v) -> str:
    s = unicodedata.normalize("NFKD", str(v if v is not None else ""))
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", s).strip().lower()


def _reel(v) -> float | None:
    """Valeur numérique ; null pour une cellule vide ou « n.s. » (non significatif), jamais zéro."""
    if v is None:
        return None
    s = str(v).strip()
    if s == "" or s.lower().startswith("n.s"):
        return None
    return float(s)


def _ligne(c: Classeur, onglet: str, ligne: str, entete: str, valeur: float | None, unite: str) -> dict:
    return {
        "publication": c.numero,
        "registre": c.registre,
        "fichier": c.fichier,
        "onglet": onglet,
        "ligne": re.sub(r"\s+", " ", ligne).strip(),
        "entete": re.sub(r"\s+", " ", entete).strip(),
        "valeur": valeur,
        "unite": unite,
    }


def _entete(lignes: list[list], colonne: str) -> tuple[int, int]:
    """(indice de la ligne d'en-tête, indice de la colonne) de la première cellule égale à `colonne`."""
    for i, r in enumerate(lignes):
        for j, c in enumerate(r):
            if _norm(c) == _norm(colonne):
                return i, j
    raise ValueError(f"en-tête « {colonne} » introuvable")


def lire_graphique1(lignes: list[list], c: Classeur, colonne: str = "Impôt au barème") -> list[dict]:
    """Graphique 1 des n° 41 et n° 53 : variation annuelle (Md€) de la colonne, une ligne par année publiée."""
    k, j = _entete(lignes, colonne)
    out = []
    for r in lignes[k + 1 :]:
        r = list(r) + [None] * 16
        annee = str(r[1] or "").strip()
        if not re.match(r"^\d{4}", annee):
            break
        v = _reel(r[j])
        if v is None:
            raise ValueError(f"n° {c.numero}, graphique 1 : {colonne} {annee} absent")
        out.append(_ligne(c, "Graphique 1", annee, colonne, v, "Md€ (variation sur un an)"))
    if not out:
        raise ValueError(f"n° {c.numero}, graphique 1 : aucune année")
    return out


def lire_total_tableau2(lignes: list[list], c: Classeur, colonne: str = "Impôt au barème") -> list[dict]:
    """Tableau 2 des n° 41 et n° 53 : ligne « Total » de la colonne (montant en euros, évolution en %)."""
    _k, j = _entete(lignes, colonne)
    for i, r in enumerate(lignes):
        r = list(r) + [None] * 16
        if _norm(r[1]) == "total":
            sous = list(lignes[i - 1]) + [None] * 16
            if not _norm(sous[j]).startswith("montant") or not _norm(sous[j + 1]).startswith("evolution"):
                raise ValueError(f"n° {c.numero}, tableau 2 : sous-en-têtes {sous[j]!r}, {sous[j + 1]!r} inattendus")
            montant = _reel(r[j])
            if montant is None or montant < 1e9:
                raise ValueError(f"n° {c.numero}, tableau 2 : montant {r[j]!r} inattendu (euros attendus)")
            return [
                _ligne(c, "Tableau 2", "Total", f"{colonne} / {sous[j]}", montant, "euros"),
                _ligne(c, "Tableau 2", "Total", f"{colonne} / {sous[j + 1]}", _reel(r[j + 1]), "% (sur un an)"),
            ]
    raise ValueError(f"n° {c.numero}, tableau 2 : ligne « Total » introuvable")


def lire_n07(feuilles: dict[str, list[list]]) -> list[dict]:
    """n° 7 : graphique 1 (ligne 2020), tableau 2 (déciles 1 à 9 et moyenne), tableau 3 (total des RICI)."""
    c, out = N07, []
    g = feuilles["Graphique 1"]
    col = "Montant d'émission IR (en milliards d'euros)"
    k, j = _entete(g, col)
    r = next((list(x) for x in g[k + 1 :] if x and len(x) > 1 and str(x[1]).strip() == "2020"), None)
    if r is None:
        raise ValueError("n° 7, graphique 1 : ligne 2020 introuvable")
    out.append(_ligne(c, "Graphique 1", "2020", col, _reel(r[j]), "Md€"))

    t2 = feuilles["Tableau 2"]
    col = "Valeur du décile en 2020 (en €)"
    k, j = _entete(t2, col)
    attendues = [str(d) for d in range(1, 10)] + ["RFR par part moyen"]
    lues = []
    for x in t2[k + 1 : k + 1 + len(attendues)]:
        x = list(x) + [None] * 8
        lues.append(str(x[1] or "").strip())
        out.append(_ligne(c, "Tableau 2", str(x[1]), col, _reel(x[j]), "euros de RFR par part"))
    if lues != attendues:
        raise ValueError(f"n° 7, tableau 2 : lignes {lues} ≠ {attendues}")

    t3 = feuilles["Tableau 3"]
    col = "Montants accordés (en Md€)"
    k, j = _entete(t3, col)
    r = next(
        (list(x) for x in t3[k + 1 :] if x and len(x) > 1 and _norm(x[1]).startswith("credits et reductions")),
        None,
    )
    if r is None:
        raise ValueError("n° 7, tableau 3 : ligne « Crédits et réductions d'impôt : Total » introuvable")
    out.append(_ligne(c, "Tableau 3", str(r[1]), col, _reel(r[j]), "Md€"))
    return out


def lire_classeur(c: Classeur, contenu: bytes) -> list[dict]:
    noms = ["Graphique 1", "Tableau 2"] + (["Tableau 3"] if c is N07 else [])
    feuilles = {n: list(xlsx.read_rows(io.BytesIO(contenu), n)) for n in noms}
    if c is N07:
        return lire_n07(feuilles)
    return lire_graphique1(feuilles["Graphique 1"], c) + lire_total_tableau2(feuilles["Tableau 2"], c)


class DgfipStatIr(Source):
    info = SourceInfo(
        id="dgfip_stat_ir",
        titre="DGFiP Statistiques n° 7, n° 41 et n° 53 : l'impôt sur le revenu (classeurs)",
        editeur="DGFiP, impots.gouv.fr (collection DGFiP Statistiques)",
        page="https://www.impots.gouv.fr/dgfip-statistiques-limpot-sur-les-revenus-percus-en-2020",
        licence="Licence Ouverte Etalab 2.0 (mentions légales d'impots.gouv.fr ; confirmée par conformite le "
        "2026-12-14)",
        mention="Source : DGFiP Statistiques n° 7 (mai 2022), n° 41 (novembre 2025) et n° 53 (novembre 2026)",
        registre=N53.registre,
        description="Impôt au barème total et ses variations annuelles (n° 41 et n° 53), montant d'émission de "
        "l'IR, déciles de RFR par part et crédits et réductions d'impôt des revenus 2020 (n° 7).",
        utilise_pour=["Cible déduite, témoins de déciles et contrôle d'ordre de grandeur de l'épisode IR-2020"],
    )
    colonnes = {
        "valeurs": [
            Colonne("publication", "entier", "", "", "Numéro de la publication DGFiP Statistiques (7, 41, 53)."),
            Colonne("registre", "texte", "", "", "Entrée de sources/registre.yaml du classeur."),
            Colonne("fichier", "texte", "", "", "Classeur lu (data/cache/dgfip_stat_ir/)."),
            Colonne("onglet", "texte", "", "(nom de l'onglet)", "Onglet lu."),
            Colonne("ligne", "texte", "", "(1re colonne utile)", "Libellé de la ligne (année, décile, Total…)."),
            Colonne("entete", "texte", "", "(en-tête)", "En-tête publié de la colonne (et sous-en-tête)."),
            Colonne("valeur", "reel", "voir unite", "", "Valeur publiée, pleine précision ; null si « n.s. »."),
            Colonne("unite", "texte", "", "", "Unité de la valeur (voir le docstring pour le tableau 2)."),
        ]
    }

    def fetch(self, force: bool = False) -> None:
        for c in CLASSEURS:
            self.download(
                c.url, c.fichier, force=force, expect_binary=True, extra=lambda _p, c=c: {"registre": c.registre}
            )

    def process(self) -> Resultat:
        from ..core import fetch as f

        man = f.read_manifest(self.id)
        valeurs = []
        for c in CLASSEURS:
            e = man.get(c.fichier)
            if e is None or e["sha256"] != c.sha256:
                raise ValueError(f"{c.fichier} : sha256 ≠ {c.sha256} (classeur republié : à revérifier)")
            valeurs += lire_classeur(c, (self.cache_dir / c.fichier).read_bytes())
        notes = [f"{len(valeurs)} valeurs publiées lues dans {len(CLASSEURS)} classeurs"]
        return Resultat(
            tables={"valeurs": valeurs},
            millesime=MILLESIME,
            fichiers=[c.fichier for c in CLASSEURS],
            notes=notes,
            extra={"registres": {c.fichier: c.registre for c in CLASSEURS}},
        )
