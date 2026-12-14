"""DGFiP, IRCOM 2021 (revenus 2020) : tableaux national et régionaux, pour l'épisode de validation IR-2020.

Archive de la DGFiP (DESF) sur data.gouv.fr, ressource « IRCOM 2021 » mise en ligne le 2022-06-21. Mise en
page différente d'IRCOM 2025 : `national.xls` à la racine, et les tableaux régionaux dans une archive incluse
`regional.zip` (13 régions, `dom.xls` pour les cinq DOM, `b31.xls` pour les non-résidents, zone ET). Les
feuilles ont la même mise en page qu'IRCOM 2025 : elles sont lues par les fonctions de `dgfip_ircom`
(`lire_bloc`), sans changement. Les départements et les communes ne sont pas lus (IR-2020 n'en a pas besoin).

Source de validation seulement (`SOURCES_VALIDATION` de `pipeline/sources/__init__.py`) : elle ne sert pas au
jeu et l'Almanach (data/jeu/sources.json) ne la cite pas. Le fichier est figé par le sha256 relevé dans la note
de l'entrée `dgfip-ircom-2021-revenus-2020` de sources/registre.yaml : process() refuse une autre archive.

Unités : montants publiés en milliers d'euros (mention lue dans chaque feuille), convertis en euros entiers
par `dgfip_ircom.valeurs`. Une cellule « n.c. » (secret) donne null, jamais zéro.
"""

from __future__ import annotations

import io
import zipfile
from pathlib import Path

from ..core.nomenclatures import territoire_de_region
from ..core.source import Resultat, Source, SourceInfo
from . import dgfip_ircom as ic

REGISTRE = "dgfip-ircom-2021-revenus-2020"
MILLESIME = "IRCOM 2021, revenus 2020 (mise en ligne du 2022-06-21)"
URL = (
    "https://static.data.gouv.fr/resources/limpot-sur-le-revenu-par-collectivite-territoriale-ircom/"
    "20220621-110528/ircom-2021-revenus-2020.zip"
)
FICHIER = "ircom-2021-revenus-2020.zip"
SHA256 = "e13e73e40daad86f8c4652d30d0e2d03ade35fa350c5fdee53f95aac54514849"  # note du registre
OCTETS = 16_913_774
MEMBRE_NATIONAL = "national.xls"
MEMBRE_REGIONAL = "regional.zip"
PAGE = ic.PAGE
# Onglets des tableaux régionaux qui ne sont pas une région COG : les cinq DOM ensemble, et les non-résidents.
ZONES_HORS_REGION = {"DM": "FRY", "ET": None}


def lire_archive(contenu: bytes) -> tuple[list[dict], list[dict], list[str]]:
    """Archive IRCOM 2021 → (lignes du national, lignes des 15 zones régionales, membres lus).

    Les lignes ont les colonnes de `dgfip_ircom` (tables `national` et `regions`)."""
    import xlrd

    def feuilles(octets: bytes) -> list[tuple[str, list[list]]]:
        b = xlrd.open_workbook(file_contents=octets)
        return [(s.name, [s.row_values(i) for i in range(s.nrows)]) for s in b.sheets()]

    with zipfile.ZipFile(io.BytesIO(contenu)) as z:
        national = ic.lire_bloc(feuilles(z.read(MEMBRE_NATIONAL))[0][1])
        regional = z.read(MEMBRE_REGIONAL)
    regions, lus = [], [MEMBRE_NATIONAL]
    with zipfile.ZipFile(io.BytesIO(regional)) as r:
        for nom in sorted(n for n in r.namelist() if n.endswith(".xls")):
            lus.append(f"{MEMBRE_REGIONAL}/{nom}")
            for onglet, lignes in feuilles(r.read(nom)):
                libelle = next(
                    (
                        str(x[j + 1]).strip()
                        for x in lignes[:5]
                        for j, c in enumerate(x[:-1])
                        if ic._norm(c) == "region:"
                    ),
                    "",
                )
                if onglet in ZONES_HORS_REGION:
                    cog, territoire = None, ZONES_HORS_REGION[onglet]
                else:
                    cog, territoire = onglet, territoire_de_region(onglet)
                    if territoire is None:
                        raise ValueError(f"{nom} : onglet {onglet!r} ni région COG du jeu, ni DM, ni ET")
                for t in ic.lire_bloc(lignes):
                    regions.append(
                        {
                            "zone_ircom": onglet,
                            "libelle_zone": libelle,
                            "cog_region": cog,
                            "territoire": territoire,
                            **t,
                        }
                    )
    return national, regions, lus


def controles(national: list[dict], regions: list[dict]) -> list[str]:
    """Somme des tranches = total (national et par zone), somme des 15 zones = national ; lève sinon."""
    tot = next(r for r in national if r["niveau"] == "total")
    notes = []
    for m in ("nb_foyers", "rfr_euros"):
        s = sum(r[m] for r in national if r["niveau"] == "tranche")
        if s != tot[m]:
            raise ValueError(f"national : somme des tranches {m} {s} ≠ total {tot[m]}")
    zones: dict[str, list[dict]] = {}
    for r in regions:
        zones.setdefault(r["zone_ircom"], []).append(r)
    if len(zones) != 15 or "ET" not in zones or "DM" not in zones:
        raise ValueError(f"régional : zones {sorted(zones)}, 13 régions + DM + ET attendues")
    for m in ("nb_foyers", "rfr_euros"):
        s = sum(r[m] for r in regions if r["niveau"] == "total")
        if s != tot[m]:
            raise ValueError(f"régional : somme des 15 zones {m} {s} ≠ national {tot[m]}")
    notes.append(f"national : {tot['nb_foyers']} foyers ; 15 zones, somme des totaux = national")
    et = next(r for r in zones["ET"] if r["niveau"] == "total")
    dresg = next(r for r in national if r["niveau"] == "dont_non_residents")
    if (et["nb_foyers"], et["rfr_euros"]) != (dresg["nb_foyers"], dresg["rfr_euros"]):
        raise ValueError("zone ET ≠ ligne « Dont non-résidents (DRESG) » du national")
    notes.append(f"zone ET = ligne DRESG du national ({et['nb_foyers']} foyers non résidents)")
    return notes


class DgfipIrcom2020(Source):
    info = SourceInfo(
        id="dgfip_ircom_2020",
        titre="L'impôt sur le revenu par collectivité territoriale (IRCOM 2021, revenus 2020)",
        editeur="DGFiP, Département des études et statistiques fiscales (DESF)",
        page=PAGE,
        licence="Licence Ouverte (Etalab), identifiant fr-lo sur data.gouv.fr",
        mention="Source : DGFiP, IRCOM 2021 (revenus 2020), mise en ligne du 2022-06-21",
        registre=REGISTRE,
        description="Nombre de foyers fiscaux, revenu fiscal de référence, impôt net, salaires et pensions par "
        "tranche de revenu fiscal de référence, France entière et par région (revenus 2020).",
        utilise_pour=["Marges de calage, champ et non-résidents de l'épisode de validation IR-2020"],
    )
    colonnes = {
        "national": ic.COLS_TRANCHE,
        "regions": ic.DgfipIrcom.colonnes["regions"],
    }

    def fetch(self, force: bool = False) -> None:
        self.download(URL, FICHIER, force=force, expect_binary=True, extra=lambda _p: {"registre": REGISTRE})

    def chemin(self) -> Path:
        return self.cache_dir / FICHIER

    def process(self) -> Resultat:
        from ..core import fetch as f

        e = f.read_manifest(self.id).get(FICHIER)
        if e is None or e["sha256"] != SHA256:
            raise ValueError(f"{FICHIER} : sha256 ≠ registre {SHA256} (archive republiée : à revérifier)")
        national, regions, lus = lire_archive(self.chemin().read_bytes())
        notes = controles(national, regions)
        for n in notes:
            print(f"    {n}")
        return Resultat(
            tables={"national": national, "regions": regions},
            millesime=MILLESIME,
            fichiers=[FICHIER],
            notes=notes,
            extra={"membres_archive_lus": lus, "revenus": 2020, "annee_declaration": 2021},
        )
