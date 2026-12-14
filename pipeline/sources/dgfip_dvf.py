"""DGFiP, Demandes de valeurs foncières (DVF) : archive locale des fichiers semestriels, pour TAUX-2022.

Le jeu « Demandes de valeurs foncières » (data.gouv.fr) ne garde en ligne que les cinq dernières années : chaque
mise à jour semestrielle (avril, octobre) supprime et remplace tous les fichiers. La fenêtre de l'épisode
TAUX-2022-TRANSACTIONS commence en juillet 2021 ; le fichier du second semestre 2021, le plus ancien en ligne à
la mise à jour du 2026-10-12, disparaîtra à la suivante. Il est donc archivé dès maintenant (tâche
J1-IR2020-3), avec son empreinte, dans data/cache/dgfip_dvf/ (ignoré par git).

Conditions (CGU de la DGFiP jointes au jeu, lues le 2026-12-14, et avis de conformite) : licence Licence
Ouverte 2.0 ; le fichier contient des données à caractère personnel (adresse, références cadastrales, prix de
chaque mutation) ; la réutilisation ne doit permettre ni la réidentification des personnes (art. R* 112 A-3 du
LPF) ni l'indexation par des moteurs de recherche ; elle n'est autorisée que pour concourir à la transparence des
marchés fonciers et immobiliers. Les CGU ne disent rien contre une copie locale ; elles rappellent que le
responsable du traitement doit fixer une durée de conservation (RGPD). En conséquence :

* le fichier brut ne quitte jamais data/cache/ : aucune ligne, adresse, parcelle ni transaction n'entre dans le
  dépôt, ni dans data/interim/ ;
* process() ne produit qu'une table de description des archives (`archives` : fichier, période, nombre de
  lignes, dates de mutation extrêmes, en-tête), sans aucune valeur par bien ;
* les agrégats de TAUX-2022 (comptages ou indices par zone et par mois, avec un effectif minimal par cellule)
  viendront en phase C, par un constructeur dont la règle de comptage sera écrite avant l'extraction.

Source de validation seulement (`SOURCES_VALIDATION`), hors de l'Almanach du jeu.
"""

from __future__ import annotations

import io
import zipfile
from dataclasses import dataclass
from datetime import date

from ..core.source import Resultat, Source, SourceInfo
from ..core.store import Colonne

REGISTRE = "dgfip-dvf"
PAGE = "https://www.data.gouv.fr/datasets/demandes-de-valeurs-foncieres"
MISE_A_JOUR = "2026-10-12"  # mise à jour du jeu à laquelle les fichiers ci-dessous ont été lus
MILLESIME = f"DVF, mise à jour du {MISE_A_JOUR} (fichiers semestriels archivés)"
SEPARATEUR = "|"


@dataclass(frozen=True)
class Archive:
    fichier: str
    url: str
    periode: str  # « 2021-S2 »
    debut: date
    fin: date
    sha1_publie: str  # somme de contrôle publiée par l'API data.gouv.fr
    sha256: str  # calculée au téléchargement du 2026-12-14
    octets: int


ARCHIVES = [
    Archive(
        "valeursfoncieres-2021-s2.txt.zip",
        "https://static.data.gouv.fr/resources/demandes-de-valeurs-foncieres/20261012-171609/"
        "valeursfoncieres-2021-s2.txt.zip",
        "2021-S2",
        date(2021, 7, 1),
        date(2021, 12, 31),
        "96e904ced87f4ead78bee79af42da5d6ef97c896",
        "1ea3f6dde2502ce91597c9fa545e6d801b956faa081a59230ee4b5e8e1a6098d",
        46_916_061,
    ),
]
# Pièces jointes du jeu qui fixent les conditions et le format (petites, gardées avec l'archive).
DOCUMENTS = {
    "conditions-generales-dutilisation-20201016.pdf": (
        "https://static.data.gouv.fr/resources/demandes-de-valeurs-foncieres/20201026-172435/"
        "conditions-generales-dutilisation-20201016.pdf"
    ),
    "notice-descriptive-du-fichier-dvf-20221017.pdf": (
        "https://static.data.gouv.fr/resources/demandes-de-valeurs-foncieres/20221017-153319/"
        "notice-descriptive-du-fichier-dvf-20221017.pdf"
    ),
}
COLONNE_DATE = "Date mutation"


def _date(s: str) -> date:
    j, m, a = s.strip().split("/")
    return date(int(a), int(m), int(j))


def decrire(contenu: io.BufferedIOBase | bytes, archive: Archive) -> dict:
    """Description d'une archive (aucune valeur par bien) : nombre de lignes, dates de mutation extrêmes, en-tête.

    Lit le fichier texte de l'archive ligne à ligne, sans le garder en mémoire."""
    source = io.BytesIO(contenu) if isinstance(contenu, bytes) else contenu
    with zipfile.ZipFile(source) as z:
        membres = [n for n in z.namelist() if not n.endswith("/")]
        if len(membres) != 1:
            raise ValueError(f"{archive.fichier} : {len(membres)} membres, un fichier texte attendu")
        with z.open(membres[0]) as f:
            entete = f.readline().decode("utf-8").rstrip("\r\n").split(SEPARATEUR)
            if COLONNE_DATE not in entete:
                raise ValueError(f"{archive.fichier} : colonne « {COLONNE_DATE} » absente de l'en-tête")
            j = entete.index(COLONNE_DATE)
            n, dmin, dmax = 0, None, None
            for brut in f:
                champs = brut.decode("utf-8").split(SEPARATEUR)
                d = _date(champs[j])
                dmin = d if dmin is None or d < dmin else dmin
                dmax = d if dmax is None or d > dmax else dmax
                n += 1
    if n == 0 or dmin < archive.debut or dmax > archive.fin:
        raise ValueError(f"{archive.fichier} : dates de mutation {dmin} à {dmax} hors de la période {archive.periode}")
    return {
        "fichier": archive.fichier,
        "membre": membres[0],
        "periode": archive.periode,
        "lignes": n,
        "date_mutation_min": dmin.isoformat(),
        "date_mutation_max": dmax.isoformat(),
        "colonnes": SEPARATEUR.join(entete),
    }


class DgfipDvf(Source):
    info = SourceInfo(
        id="dgfip_dvf",
        titre="Demandes de valeurs foncières (DVF), fichiers semestriels archivés",
        editeur="DGFiP (ministères économiques et financiers), data.gouv.fr",
        page=PAGE,
        licence="Licence Ouverte 2.0, avec les conditions générales d'utilisation de la DGFiP (pas de "
        "réidentification, pas d'indexation)",
        mention=f"Source : DGFiP, Demandes de valeurs foncières, mise à jour du {MISE_A_JOUR}",
        registre=REGISTRE,
        description="Mutations immobilières (date, nature, prix, bien) hors Alsace, Moselle et Mayotte. Archive "
        "locale seulement ; seuls des agrégats par zone et par mois entreront dans le dépôt (phase C de TAUX-2022).",
        utilise_pour=["Témoin de ventilation régionale des transactions (TAUX-2022-TRANSACTIONS, phase C)"],
    )
    colonnes = {
        "archives": [
            Colonne("fichier", "texte", "", "", "Archive dans data/cache/dgfip_dvf/."),
            Colonne("membre", "texte", "", "", "Fichier texte de l'archive."),
            Colonne("periode", "texte", "", "", "Semestre ou année couvert (« 2021-S2 »)."),
            Colonne("lignes", "entier", "lignes", "", "Lignes de données (une ligne par lot ou bien d'une mutation)."),
            Colonne("date_mutation_min", "texte", "date ISO", "Date mutation", "Plus ancienne date de mutation."),
            Colonne("date_mutation_max", "texte", "date ISO", "Date mutation", "Plus récente date de mutation."),
            Colonne("colonnes", "texte", "", "(en-tête)", "En-tête du fichier, champs séparés par « | »."),
        ]
    }

    def fetch(self, force: bool = False) -> None:
        for a in ARCHIVES:
            self.download(
                a.url,
                a.fichier,
                force=force,
                expect_binary=True,
                extra=lambda _p, a=a: {
                    "registre": REGISTRE,
                    "page": PAGE,
                    "sha1_publie": a.sha1_publie,
                    "mise_a_jour_jeu": MISE_A_JOUR,
                },
            )
        for fichier, url in DOCUMENTS.items():
            self.download(url, fichier, force=force, expect_binary=True, extra=lambda _p: {"registre": REGISTRE})

    def process(self) -> Resultat:
        import hashlib

        from ..core import fetch as f

        man = f.read_manifest(self.id)
        lignes = []
        for a in ARCHIVES:
            e = man.get(a.fichier)
            if e is None or e["sha256"] != a.sha256 or e["bytes"] != a.octets:
                raise ValueError(f"{a.fichier} : absent du manifeste ou empreinte ≠ {a.sha256}")
            chemin = self.cache_dir / a.fichier
            h = hashlib.sha1()
            with open(chemin, "rb") as g:
                while bloc := g.read(1 << 20):
                    h.update(bloc)
            if h.hexdigest() != a.sha1_publie:
                raise ValueError(f"{a.fichier} : sha1 ≠ somme publiée par data.gouv.fr {a.sha1_publie}")
            with open(chemin, "rb") as g:
                lignes.append(decrire(g, a))
        notes = [
            f"{d['fichier']} : {d['lignes']} lignes, {d['date_mutation_min']} à {d['date_mutation_max']}"
            for d in lignes
        ]
        for n in notes:
            print(f"    {n}")
        return Resultat(
            tables={"archives": lignes},
            millesime=MILLESIME,
            fichiers=[a.fichier for a in ARCHIVES],
            notes=notes,
            extra={"documents": sorted(DOCUMENTS)},
        )
