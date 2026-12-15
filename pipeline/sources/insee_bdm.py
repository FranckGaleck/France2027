"""Insee, Banque de données macro-économiques (BDM) : comptes nationaux trimestriels, dette des APU, chômage, IPC,
emploi salarié régional. Service SDMX 2.1 de la BDM (https://bdm.insee.fr/series/sdmx), sans clé d'accès.

Six requêtes figées (`REQUETES`) : quatre flux entiers depuis 2009 (comptes trimestriels base 2020 : équilibre
du PIB, comptes de secteurs, comptes de branches ; dette trimestrielle des APU au sens de Maastricht), l'emploi
salarié trimestriel par région et branche depuis 2011, et deux séries désignées par leur identifiant (taux de
chômage au sens du BIT, France hors Mayotte ; IPC base 2025, ensemble des ménages, France). Aucune découverte
réseau : les adresses sont des constantes.

L'en-tête de chaque réponse SDMX porte un horodatage (`Prepared`) et un identifiant de message qui changent à
chaque requête : le sha256 du fichier n'est donc pas reproductible. Le manifeste garde en plus
`empreinte_contenu`, le sha256 des séries (attributs triés) et de leurs observations, indépendant de l'en-tête
(même règle que la source IGN). L'Insee révise ses séries à chaque publication : l'empreinte change alors, et le
manifeste date la version utilisée.

Usage : `macro.json` du jeu et du paquet de validation de 2012 (constructeur `macro`). Ce sont des séries
publiées, agrégées au niveau national ou régional : aucune microdonnée.
"""

from __future__ import annotations

import hashlib
import json
import xml.etree.ElementTree as ET
from pathlib import Path

from ..core.source import Resultat, Source, SourceInfo
from ..core.store import Colonne

BASE = "https://bdm.insee.fr/series/sdmx/data/"
PAGE = "https://www.insee.fr/fr/information/2868055"

# fichier du cache → (requête, entrée du registre)
REQUETES: dict[str, tuple[str, str]] = {
    "cnt_pib.xml": ("CNT-2020-PIB-EQB-RF?startPeriod=2009", "insee-bdm-cnt-2020"),
    "cnt_secteurs.xml": ("CNT-2020-CSI?startPeriod=2009", "insee-bdm-cnt-2020"),
    "cnt_branches.xml": ("CNT-2020-CB?startPeriod=2009", "insee-bdm-cnt-2020"),
    "dette_apu.xml": ("DETTE-TRIM-APU-2020?startPeriod=2009", "insee-bdm-dette-trim-apu-2020"),
    "emploi_regional.xml": ("TCRED-EMPLOI-SALARIE-TRIM?startPeriod=2011", "insee-bdm-emploi-chomage-ipc"),
    "chomage_ipc.xml": ("SERIES_BDM/001688527+011814630", "insee-bdm-emploi-chomage-ipc"),
}

# Attributs de série recopiés dans l'intermédiaire (nom SDMX → colonne). Les autres (TITLE_EN, DECIMALS…) sont omis.
ATTRIBUTS = {
    "FREQ": "frequence",
    "INDICATEUR": "indicateur",
    "OPERATION": "operation",
    "SECT-INST": "secteur",
    "COMPTE": "compte",
    "VALORISATION": "valorisation",
    "CNA_PRODUIT": "produit",
    "NAF2": "naf",
    "DETTE_MAASTRICHT_INTRUMENTS": "instrument",
    "NATURE": "nature",
    "CORRECTION": "correction",
    "UNIT_MEASURE": "unite",
    "UNIT_MULT": "puissance",
    "REF_AREA": "zone",
    "SERIE_ARRETEE": "arretee",
    "LAST_UPDATE": "derniere_maj",
}


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def lire_sdmx(contenu: bytes) -> list[dict]:
    """Séries d'une réponse SDMX 2.1 « structure specific » de la BDM : [{attrs, obs: {période: texte}}].

    Une réponse d'erreur (message `Error`, par exemple « réponse trop volumineuse ») lève ValueError."""
    racine = ET.fromstring(contenu)
    if _local(racine.tag) == "Error":
        texte = " ".join((e.text or "").strip() for e in racine.iter() if _local(e.tag) == "Text")
        raise ValueError(f"réponse d'erreur SDMX : {texte[:300]}")
    series = []
    for el in racine.iter():
        if _local(el.tag) != "Series":
            continue
        obs = {}
        for o in el:
            if _local(o.tag) == "Obs":
                obs[o.get("TIME_PERIOD")] = o.get("OBS_VALUE")
        series.append({"attrs": dict(el.attrib), "obs": obs})
    if not series:
        raise ValueError("réponse SDMX sans série")
    return series


def empreinte_contenu(contenu: bytes) -> str:
    """sha256 des séries et observations, indépendant de l'en-tête (horodatage, identifiant du message)."""
    series = sorted(lire_sdmx(contenu), key=lambda s: s["attrs"].get("IDBANK", ""))
    canon = [[sorted(s["attrs"].items()), sorted(s["obs"].items())] for s in series]
    return hashlib.sha256(json.dumps(canon, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()


def valeur(texte: str | None) -> float | None:
    """Valeur d'observation ; null si absente ou « NaN » (jamais zéro)."""
    if texte is None or texte.strip() in ("", "NaN", "nan"):
        return None
    return float(texte)


# Flux dont les séries arrêtées (SERIE_ARRETEE = TRUE, plus mises à jour) sont écartées dès l'intermédiaire : dans
# l'emploi salarié régional, ce sont des séries départementales (196 sur 1 473 le 2026-12-15, signalées par
# verificateur-sources, J1-VS4). Le constructeur macro ne les lisait déjà pas (filtre sur `arretee`).
FICHIERS_SANS_SERIES_ARRETEES = {"emploi_regional.xml"}


def tables_depuis(fichier: str, contenu: bytes) -> tuple[list[dict], list[dict]]:
    series, observations = [], []
    flux = REQUETES[fichier][0].split("?")[0].split("/")[0]
    for s in lire_sdmx(contenu):
        a = s["attrs"]
        idbank = a.get("IDBANK")
        if not idbank:
            raise ValueError(f"{fichier} : série sans IDBANK")
        if fichier in FICHIERS_SANS_SERIES_ARRETEES and a.get("SERIE_ARRETEE") == "TRUE":
            continue
        ligne = {"idbank": idbank, "fichier": fichier, "flux": flux, "titre": a.get("TITLE_FR")}
        for nom_sdmx, col in ATTRIBUTS.items():
            v = a.get(nom_sdmx)
            ligne[col] = (v == "TRUE") if col == "arretee" and v is not None else v
        series.append(ligne)
        for periode in sorted(s["obs"]):
            observations.append({"idbank": idbank, "periode": periode, "valeur": valeur(s["obs"][periode])})
    return series, observations


def _col_texte(nom: str, libelle: str, description: str) -> Colonne:
    return Colonne(nom, "texte", "", libelle, description)


class InseeBdm(Source):
    info = SourceInfo(
        id="insee_bdm",
        titre="Banque de données macro-économiques de l'Insee : comptes trimestriels (base 2020), dette des APU, "
        "chômage, prix, emploi salarié régional",
        editeur="Insee",
        page=PAGE,
        licence="Licence Ouverte 2.0 (conditions générales de l'Insee, https://www.insee.fr/fr/information/2008466)",
        mention="Source : Insee, comptes nationaux trimestriels (base 2020), dette trimestrielle des administrations "
        "publiques, enquête Emploi, indice des prix à la consommation, estimations d'emploi",
        registre="insee-bdm-cnt-2020",
        description="Séries trimestrielles nationales (PIB et ses emplois, comptes des secteurs institutionnels, "
        "comptes de branches, dette de Maastricht, taux de chômage BIT, IPC) et emploi salarié par région et branche.",
        utilise_pour=[
            "Comptes de départ du cœur macro (macro.json) : PIB, emplois, comptes des quatre secteurs, recettes et "
            "dépenses des administrations, dette, emploi, chômage, prix",
            "Historique initial des variables publiées et dix branches d'affichage",
            "Paquet de validation de 2012 (épisode CICE)",
        ],
    )
    colonnes = {
        "series": [
            Colonne("idbank", "texte", "", "IDBANK", "Identifiant Insee de la série (10 chiffres)."),
            Colonne("fichier", "texte", "", "", "Fichier du cache (data/cache/insee_bdm/) qui contient la série."),
            Colonne("flux", "texte", "", "(flux SDMX)", "Flux de la BDM, ou SERIES_BDM pour une requête par idbank."),
            _col_texte("titre", "TITLE_FR", "Libellé Insee de la série."),
            _col_texte("frequence", "FREQ", "T (trimestrielle), A (annuelle) ou M (mensuelle)."),
            _col_texte("indicateur", "INDICATEUR", "Indicateur Insee (par exemple CNT-EQUILIBRE_PIB)."),
            _col_texte("operation", "OPERATION", "Opération de comptabilité nationale (SEC 2010), ou null."),
            _col_texte(
                "secteur", "SECT-INST", "Secteur institutionnel (S11…S2 ; S13111, S1313… pour la dette), ou null."
            ),
            _col_texte("compte", "COMPTE", "R (ressource reçue), E (emploi versé), SO (solde), ou null."),
            _col_texte("valorisation", "VALORISATION", "V (prix courants), L (volume chaîné), SO, ou null."),
            _col_texte("produit", "CNA_PRODUIT", "Branche ou agrégat de branches (A17-…, D-CNT…), ou null."),
            _col_texte("naf", "NAF2", "Branche de l'emploi salarié régional (A17-…, A5-…), ou null."),
            _col_texte("instrument", "DETTE_MAASTRICHT_INTRUMENTS", "Instrument de dette (F, F3…), ou null."),
            _col_texte("nature", "NATURE", "VALEUR_ABSOLUE, TAUX, INDICE…"),
            _col_texte("correction", "CORRECTION", "CVS, CVS-CJO ou BRUT."),
            _col_texte("unite", "UNIT_MEASURE", "EUROS, INDIVIDUS, POURCENT…"),
            _col_texte("puissance", "UNIT_MULT", "Puissance de 10 de l'unité (6 = millions)."),
            _col_texte("zone", "REF_AREA", "FE (France), FR-D976 (France hors Mayotte), R11… (région), D971…"),
            Colonne("arretee", "booleen", "", "SERIE_ARRETEE", "Série arrêtée (plus mise à jour)."),
            _col_texte("derniere_maj", "LAST_UPDATE", "Date de dernière mise à jour de la série par l'Insee."),
        ],
        "observations": [
            Colonne("idbank", "texte", "", "IDBANK", "Série."),
            Colonne("periode", "texte", "", "TIME_PERIOD", "Période : AAAA-Qn, AAAA-MM ou AAAA."),
            Colonne(
                "valeur",
                "reel",
                "unité et puissance de la série",
                "OBS_VALUE",
                "Valeur publiée, à pleine précision ; null si absente (jamais zéro).",
            ),
        ],
    }

    def fetch(self, force: bool = False) -> None:
        for fichier, (requete, registre) in REQUETES.items():
            self.download(
                BASE + requete,
                fichier,
                force=force,
                expect_binary=True,
                extra=lambda chemin, r=registre: {
                    "empreinte_contenu": empreinte_contenu(Path(chemin).read_bytes()),
                    "registre": r,
                },
            )

    def process(self) -> Resultat:
        series, observations = [], []
        for fichier in REQUETES:
            s, o = tables_depuis(fichier, (self.cache_dir / fichier).read_bytes())
            series += s
            observations += o
        ids = [s["idbank"] for s in series]
        if len(ids) != len(set(ids)):
            raise ValueError("insee_bdm : une série figure dans deux requêtes")
        series.sort(key=lambda s: s["idbank"])
        observations.sort(key=lambda o: (o["idbank"], o["periode"]))
        print(f"    BDM : {len(series)} séries, {len(observations)} observations")
        return Resultat(
            tables={"series": series, "observations": observations},
            millesime="BDM de l'Insee, comptes trimestriels base 2020 (versions du manifeste)",
            fichiers=list(REQUETES),
            notes=[
                "Séries révisées à chaque publication : la version utilisée est datée par le manifeste "
                "(retrieved, empreinte_contenu)."
            ],
        )
