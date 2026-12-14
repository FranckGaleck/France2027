"""Marges de calage d'IR-REC (validation/episodes/IR-REC.yaml, marges_calage), lues dans les copies hors ligne.

Fichiers (validation/donnees/, format : docs/DATA_CONTRACTS.md, « Données de validation ») :
- ircom_regions.json : marges 1 et 2 (foyers et RFR par territoire × 8 tranches, zone ≠ ET, niveau
  « tranche »), marges 4 et 5 (foyers salariés ou pensionnés et montants, niveau « total ») ;
- ircom_national.json : marge 3 (18 tranches fines au-delà de 100 000 €, rangs 8 à 25), non-résidents de la
  ligne ET « + de 100 000 » retirés au prorata de chaque tranche (règle gelée dans IR-REC.yaml) ;
- par003_parts_dixiemes.json : marge 6 (parts moyennes des dixièmes 2 à 10 de RFR par part, bornes publiées).
Tolérances : celles d'IR-REC.yaml. La composition des tranches fines et la répartition des foyers d'outre-mer
entre départements, hors marges, viennent de structure_a_priori.yaml (releves_ircom).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import yaml

DOM_ZONE = {"971": 1, "972": 1, "974": 1, "973": 2, "976": 2}  # 1 = gmr, 2 = guyane_mayotte (FIS-001)
IDS_MARGES = [
    "foyers_territoire_tranche_rfr",
    "rfr_territoire_tranche_rfr",
    "hauts_revenus_national",
    "salaires_territoire",
    "pensions_territoire",
    "parts_par_dixieme_rfr_par_part",
]


@dataclass
class Cellule:
    """Cellule publiée : effectifs et montants (euros entiers)."""

    borne_basse: int  # RFR minimal inclus
    borne_haute: int | None  # RFR maximal inclus, None si ouverte
    nb_foyers: float
    rfr: float
    nb_salaires: float = 0.0
    salaires: float = 0.0
    nb_pensions: float = 0.0
    pensions: float = 0.0


@dataclass
class Marges:
    territoires: list[str]  # ordre de territoires.json
    outre_mer: list[bool]
    tranches: list[list[Cellule]]  # [territoire][k], 8 tranches
    fines: list[Cellule]  # 18 tranches nationales > 100 000 €, résidents (prorata) ; composition a priori
    totaux: list[Cellule]  # ligne total par territoire
    bornes_parts: list[int]  # euros de RFR par part, entre dixièmes successifs
    parts_moyennes: dict[int, float]  # dixièmes 2 à 10
    tolerances: dict[int, float]  # marge (1 à 6) → tolérance gelée
    zone_dom: list[list[float]]  # [k][zone 0..2] foyers d'outre-mer par zone de réfaction
    non_residents: Cellule | None = None  # ligne « Total » de la zone ET d'IRCOM (hors marges)

    def part_non_residents(self, grandeur: str) -> float:
        """Part des non-résidents dans le total national IRCOM (résidents + ET) de `grandeur`."""
        et = float(getattr(self.non_residents, grandeur))
        return et / (et + sum(float(getattr(t, grandeur)) for t in self.totaux))


def _borne_basse(ligne: dict) -> int:
    b = int(ligne["borne_basse_euros"])
    return b if ligne["borne_basse_incluse"] else b + 1


def _cellule(ligne: dict) -> Cellule:
    haute = ligne.get("borne_haute_euros")
    return Cellule(
        borne_basse=_borne_basse(ligne) if ligne.get("borne_basse_euros") is not None else 0,
        borne_haute=None if haute is None else int(haute),
        nb_foyers=float(ligne["nb_foyers"]),
        rfr=float(ligne["rfr_euros"]),
        nb_salaires=float(ligne.get("nb_foyers_salaires", 0)),
        salaires=float(ligne.get("salaires_euros", 0)),
        nb_pensions=float(ligne.get("nb_foyers_pensions", 0)),
        pensions=float(ligne.get("pensions_euros", 0)),
    )


def _lignes(dossier: Path, nom: str) -> list[dict]:
    p = Path(dossier) / f"{nom}.json"
    if not p.exists():
        raise FileNotFoundError(f"{p} absent : lancer `uv run python -m pipeline validation`")
    doc = json.loads(p.read_text(encoding="utf-8"))
    if doc.get("format") != f"france2027.validation.{nom}" or doc.get("version_format") != 1:
        raise ValueError(f"{p} : format inattendu")
    return doc["lignes"]


def tolerances_gelees(episode: Path) -> dict[int, float]:
    """Tolérances des six marges, dans l'ordre d'IR-REC.yaml (identifiants contrôlés)."""
    ep = yaml.safe_load(Path(episode).read_text(encoding="utf-8"))
    ids = [m["id"] for m in ep["marges_calage"]]
    if ids != IDS_MARGES:
        raise ValueError(f"marges d'IR-REC inattendues : {ids}")
    return {i + 1: float(m["tolerance"]) for i, m in enumerate(ep["marges_calage"])}


def charger(dossier: Path, episode: Path, territoires: list[dict], structure: dict) -> Marges:
    regions = _lignes(dossier, "ircom_regions")
    national = _lignes(dossier, "ircom_national")
    dixiemes = sorted(_lignes(dossier, "par003_parts_dixiemes"), key=lambda x: x["dixieme"])
    ids = [t["id"] for t in territoires]

    tranches: list[list[Cellule]] = []
    totaux: list[Cellule] = []
    for tid in ids:
        lignes = sorted(
            (x for x in regions if x["territoire"] == tid and x["zone_ircom"] != "ET"), key=lambda x: x["rang"]
        )
        tr = [_cellule(x) for x in lignes if x["niveau"] == "tranche"]
        tot = [_cellule(x) for x in lignes if x["niveau"] == "total"]
        if len(tr) != 8 or len(tot) != 1:
            raise ValueError(f"{tid} : 8 tranches et un total attendus dans ircom_regions.json")
        tranches.append(tr)
        totaux.append(tot[0])

    # Marge 3 : tranches fines nationales, non-résidents retirés au prorata de chaque tranche.
    et = [x for x in regions if x["zone_ircom"] == "ET" and x["niveau"] == "tranche"]
    et_haut = max(et, key=lambda x: x["rang"])
    et_total = [x for x in regions if x["zone_ircom"] == "ET" and x["niveau"] == "total"]
    if len(et_total) != 1:
        raise ValueError("ligne « Total » des non-résidents introuvable")
    if et_haut["borne_haute_euros"] is not None or _borne_basse(et_haut) != 100_001:
        raise ValueError("ligne « + de 100 000 » des non-résidents introuvable")
    brutes = sorted(
        (x for x in national if x["niveau"] == "tranche" and x["borne_basse_euros"] >= 100_000),
        key=lambda x: x["rang"],
    )
    if [x["rang"] for x in brutes] != list(range(8, 26)):
        raise ValueError("rangs 8 à 25 attendus dans ircom_national.json")
    compo = structure["releves_ircom"]["composition_tranches_fines"]
    if len(compo) != len(brutes) or any(int(c[0]) != int(x["nb_foyers"]) for c, x in zip(compo, brutes, strict=True)):
        raise ValueError("composition_tranches_fines ne correspond pas à ircom_national.json")
    total_n = sum(x["nb_foyers"] for x in brutes)
    total_r = sum(x["rfr_euros"] for x in brutes)
    fines = []
    for x, c in zip(brutes, compo, strict=True):
        cel = _cellule(x)
        cel.nb_foyers -= et_haut["nb_foyers"] * x["nb_foyers"] / total_n
        cel.rfr -= et_haut["rfr_euros"] * x["rfr_euros"] / total_r
        # Composition a priori (proportions publiées, non-résidents compris), ramenée aux résidents.
        f = cel.nb_foyers / float(c[0])
        cel.nb_salaires, cel.salaires, cel.nb_pensions, cel.pensions = (float(v) * f for v in c[1:])
        fines.append(cel)

    # Marge 6.
    if [x["dixieme"] for x in dixiemes] != list(range(1, 11)):
        raise ValueError("dixièmes 1 à 10 attendus dans par003_parts_dixiemes.json")
    bornes = [round(1000 * float(x["borne_superieure_keuros"])) for x in dixiemes[:-1]]
    parts = {int(x["dixieme"]): float(x["parts_moyen"]) for x in dixiemes if x["dixieme"] >= 2}

    zone_dom = [[0.0, 0.0, 0.0] for _ in range(8)]
    for dep, valeurs in structure["releves_ircom"]["foyers_dom_par_tranche"].items():
        for k, v in enumerate(valeurs):
            zone_dom[k][DOM_ZONE[str(dep)]] += float(v)

    return Marges(
        territoires=ids,
        outre_mer=[bool(t["outre_mer"]) for t in territoires],
        tranches=tranches,
        fines=fines,
        totaux=totaux,
        bornes_parts=bornes,
        parts_moyennes=parts,
        tolerances=tolerances_gelees(episode),
        zone_dom=zone_dom,
        non_residents=_cellule(et_total[0]),
    )
