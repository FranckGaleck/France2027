"""DGFiP, IRCOM 2025 (revenus 2024) : l'impôt sur le revenu par collectivité territoriale.

Archive annuelle de la DGFiP (DESF) sur data.gouv.fr. Elle contient :

* `national/national.xls` : totaux nationaux par tranche de revenu fiscal de référence (RFR), avec
  le détail des tranches au-delà de 100 000 € et la ligne des non-résidents (DINR) ;
* `regional/*.xls` : un fichier par région (onglet nommé par le code COG), plus `dom.xls` (les cinq
  départements d'outre-mer ensemble) et `b31.xls` (non-résidents) ;
* `departemental/*.xls` : en tête de chaque fichier, le total du département par tranche ;
* `ircom_communes_complet_revenus_<N>.xlsx` : toutes les communes (par tranche pour les plus grandes,
  total seul pour les autres), avec des cellules couvertes par le secret statistique (« n.c. »).

Les tableaux régionaux et nationaux publiés (sans secret sur les totaux) sont la référence pour les
marges ; l'agrégation communes → départements → régions par la table officielle des départements
(IGN Admin Express, code `code_insee_de_la_region`) sert de contrôle et de base aux niveaux que la
DGFiP ne publie pas. Les communes ne sortent jamais du pipeline (data/interim/, non versionné).

Unités : les montants du fichier sont en milliers d'euros (mention lue dans chaque feuille) ; ils
sont convertis en euros entiers. Les bornes des tranches viennent des libellés du fichier.
"""

from __future__ import annotations

import io
import re
import zipfile
from collections import defaultdict

from ..core import xlsx
from ..core.nomenclatures import territoire_de_region
from ..core.source import Resultat, Source, SourceInfo
from ..core.store import Colonne, load_table

MILLESIME = "IRCOM 2025, revenus 2024"
URL = (
    "https://static.data.gouv.fr/resources/limpot-sur-le-revenu-par-collectivite-territoriale-ircom/"
    "20260526-131537/ircom-2025-revenus-2024.zip"
)
FICHIER = "ircom-2025-revenus-2024.zip"
PAGE = "https://www.data.gouv.fr/datasets/limpot-sur-le-revenu-par-collectivite-territoriale-ircom"

# (colonne, type, en-tête principal du fichier, sous-en-tête, unité, description)
MESURES = [
    (
        "nb_foyers",
        "entier",
        "Nombre de foyers fiscaux",
        "",
        "foyers fiscaux",
        "Nombre de déclarations déposées, foyers imposés et non imposés.",
    ),
    (
        "rfr_euros",
        "euros",
        "Revenu fiscal de référence des foyers fiscaux",
        "",
        "euros",
        "Somme des revenus fiscaux de référence des foyers.",
    ),
    (
        "impot_net_euros",
        "euros",
        "Impôt net (total)*",
        "",
        "euros",
        "Impôt sur le revenu émis par voie de rôle, net des restitutions (peut être négatif), hors PFU et "
        "prélèvements libératoires (note * du fichier).",
    ),
    (
        "nb_foyers_imposes",
        "entier",
        "Nombre de foyers fiscaux imposés",
        "",
        "foyers fiscaux",
        "Foyers dont l'impôt final est strictement positif.",
    ),
    (
        "rfr_foyers_imposes_euros",
        "euros",
        "Revenu fiscal de référence des foyers fiscaux imposés",
        "",
        "euros",
        "Somme des revenus fiscaux de référence des foyers imposés.",
    ),
    (
        "nb_foyers_salaires",
        "entier",
        "Traitements et salaires",
        "Nombre de foyers concernés",
        "foyers fiscaux",
        "Foyers déclarant des traitements et salaires.",
    ),
    (
        "salaires_euros",
        "euros",
        "Traitements et salaires",
        "Montant",
        "euros",
        "Traitements et salaires déclarés, avant la déduction forfaitaire de 10 %.",
    ),
    (
        "nb_foyers_pensions",
        "entier",
        "Retraites et pensions",
        "Nombre de foyers concernés",
        "foyers fiscaux",
        "Foyers déclarant des pensions, retraites et rentes.",
    ),
    (
        "pensions_euros",
        "euros",
        "Retraites et pensions",
        "Montant",
        "euros",
        "Pensions, retraites et rentes déclarées, avant la déduction forfaitaire de 10 %.",
    ),
]
NOMS_MESURES = [m[0] for m in MESURES]
SECRET = "n.c."
ENTETE_TRANCHE = "revenu fiscal de référence par tranche (en euros)"


def _norm(v) -> str:
    return re.sub(r"\s+", " ", str(v if v is not None else "")).strip().lower()


def _col_mesure(nom: str, t: str, entete: str, sous: str, unite: str, desc: str) -> Colonne:
    libelle = entete + (f" / {sous}" if sous else "")
    conversion = " Montant du fichier (milliers d'euros) × 1 000." if t == "euros" else ""
    return Colonne(nom, t, unite, libelle, desc + conversion)


COLS_TRANCHE = [
    Colonne("rang", "entier", "", "", "Rang de la ligne dans son bloc du fichier (ordre de publication)."),
    Colonne(
        "tranche_libelle",
        "texte",
        "",
        "Revenu fiscal de référence par tranche (en euros)",
        "Libellé exact de la tranche ou de la ligne de total.",
    ),
    Colonne(
        "niveau",
        "texte",
        "",
        "",
        "« tranche » (les lignes « tranche » d'un bloc forment une partition du total), « sous_total » "
        "(« Plus de 100 000 dont: »), « total », « dont_non_residents ».",
    ),
    Colonne(
        "borne_basse_euros",
        "euros",
        "euros de RFR",
        "(libellé de la tranche)",
        "Borne basse lue dans le libellé ; null pour une ligne de total.",
    ),
    Colonne(
        "borne_basse_incluse",
        "booleen",
        "",
        "(libellé de la tranche)",
        "Vrai pour « X à Y » (borne X incluse), faux pour « Plus de X » ou « + de X ».",
    ),
    Colonne(
        "borne_haute_euros",
        "euros",
        "euros de RFR",
        "(libellé de la tranche)",
        "Borne haute incluse lue dans le libellé ; null pour une tranche ouverte ou un total.",
    ),
    *[_col_mesure(*m) for m in MESURES],
    Colonne(
        "cellules_secretes",
        "entier",
        "cellules",
        "n.c.",
        "Nombre de cellules de la ligne couvertes par le secret statistique (valeur null).",
    ),
]


def _cols_agregees() -> list[Colonne]:
    out = []
    for nom, t, entete, sous, unite, desc in MESURES:
        out.append(
            Colonne(
                nom,
                t,
                unite,
                entete + (f" / {sous}" if sous else ""),
                f"Somme des lignes « Total » des communes dont la cellule est publiée. {desc} "
                "Minorée si des cellules sont secrètes.",
            )
        )
        out.append(
            Colonne(
                f"{nom}_cellules_secretes",
                "entier",
                "communes",
                "n.c.",
                f"Nombre de communes dont la cellule {nom} est secrète (absente de la somme).",
            )
        )
    return out


def analyser_tranche(libelle: str) -> tuple[str, int | None, bool | None, int | None]:
    """(niveau, borne basse, borne basse incluse, borne haute) d'après le libellé du fichier."""
    lib = re.sub(r"[\s \xa0]+", " ", libelle).strip()
    nombre = r"(\d{1,3}(?: \d{3})*)"
    if lib.lower() == "total":
        return "total", None, None, None
    if lib.lower().startswith("dont non-résidents"):
        return "dont_non_residents", None, None, None
    if m := re.fullmatch(nombre + r" à " + nombre, lib):
        return "tranche", int(m.group(1).replace(" ", "")), True, int(m.group(2).replace(" ", ""))
    if m := re.fullmatch(r"(?:\+ de|Plus de) " + nombre + r"( dont ?:?)?", lib, re.I):
        return ("sous_total" if m.group(2) else "tranche"), int(m.group(1).replace(" ", "")), False, None
    raise ValueError(f"libellé de tranche inconnu : {libelle!r}")


def facteur_montants(lignes: list[list]) -> int:
    """Facteur de conversion des montants en euros, d'après la mention de l'en-tête de la feuille."""
    for r in lignes[:8]:
        for c in r:
            if "montants en milliers d'euros" in _norm(c):
                return 1000
    raise ValueError("mention d'unité « Montants en milliers d'euros » introuvable")


def colonnes_mesures(lignes: list[list]) -> tuple[int, int, dict[str, int]]:
    """Repère l'en-tête : (indice de la ligne d'en-tête, colonne du libellé de tranche, {mesure: colonne})."""
    k = next(i for i, r in enumerate(lignes) if any(_norm(c) == ENTETE_TRANCHE for c in r))
    entete, sous = list(lignes[k]), list(lignes[k + 1]) + [None] * len(lignes[k])
    j_tranche = next(j for j, c in enumerate(entete) if _norm(c) == ENTETE_TRANCHE)
    cles, courant = {}, ""
    for j, c in enumerate(entete):
        if _norm(c):
            courant = _norm(c)
        elif not _norm(sous[j]):
            continue
        cles[(courant, _norm(sous[j]))] = j
    cols = {}
    for nom, _t, ent, so, *_ in MESURES:
        cle = (_norm(ent), _norm(so))
        if cle not in cles:
            raise ValueError(f"colonne « {ent} {so} » introuvable dans l'en-tête")
        cols[nom] = cles[cle]
    return k, j_tranche, cols


def valeurs(r: list, cols: dict[str, int], facteur: int) -> tuple[dict, int]:
    """Mesures d'une ligne (euros entiers, effectifs entiers, null si secret ou vide) et nombre de secrets."""
    out, secrets = {}, 0
    types = {m[0]: m[1] for m in MESURES}
    for nom in NOMS_MESURES:
        v = r[cols[nom]] if cols[nom] < len(r) else None
        if isinstance(v, str):
            v = v.strip()
            if v == SECRET:
                secrets += 1
                v = None
            elif v == "":
                v = None
        if v is None:
            out[nom] = None
        else:
            f = float(v)
            out[nom] = round(f * facteur) if types[nom] == "euros" else round(f)
    return out, secrets


def ligne_tranche(rang: int, libelle: str, vals: dict, secrets: int) -> dict:
    niveau, basse, incluse, haute = analyser_tranche(libelle)
    return {
        "rang": rang,
        "tranche_libelle": re.sub(r"\s+", " ", libelle).strip(),
        "niveau": niveau,
        "borne_basse_euros": basse,
        "borne_basse_incluse": incluse,
        "borne_haute_euros": haute,
        **vals,
        "cellules_secretes": secrets,
    }


def lire_bloc(lignes: list[list], *, colonne_code: int | None = None) -> list[dict]:
    """Lit le premier bloc de tranches d'une feuille nationale, régionale ou départementale, jusqu'à la
    ligne « Total » (incluse) et la ligne « Dont non-résidents » qui peut la suivre."""
    facteur = facteur_montants(lignes)
    k, j_tranche, cols = colonnes_mesures(lignes)
    out, vu_total = [], False
    for r in lignes[k + 2 :]:
        r = list(r)
        lib = r[j_tranche] if j_tranche < len(r) else None
        if not isinstance(lib, str) or not lib.strip():
            if vu_total:
                break
            continue
        if lib.strip().startswith("*") or lib.strip().startswith("n.c."):
            break
        try:
            analyser_tranche(lib)
        except ValueError:
            if vu_total:
                break
            raise
        if vu_total and not lib.lower().startswith("dont"):
            break
        vals, secrets = valeurs(r, cols, facteur)
        out.append(ligne_tranche(len(out), lib, vals, secrets))
        vu_total = vu_total or lib.strip().lower() == "total"
    if not vu_total:
        raise ValueError("ligne « Total » introuvable")
    return out


def dep_cog(dep_dgfip: str) -> str | None:
    """Code COG du département d'un code de direction DGFiP (« 290 » → « 29 », « 131 » → « 13 »,
    « 2A0 » → « 2A », « 754 » → « 75 », « 971 » → « 971 ») ; None pour B31 (non-résidents)."""
    if dep_dgfip.upper().startswith("B"):
        return None
    return dep_dgfip if dep_dgfip.startswith("97") else dep_dgfip[:2]


def lire_communes(lignes) -> list[dict]:
    """Lignes du fichier complet des communes (tranches et totaux)."""
    lignes = iter(lignes)
    tete = []
    for r in lignes:
        tete.append(list(r))
        if any(_norm(c) == ENTETE_TRANCHE for c in r):
            break
    tete.append(list(next(lignes)))
    facteur = facteur_montants(tete)
    k, j_tranche, cols = colonnes_mesures(tete)
    entete = [_norm(c) for c in tete[k]]
    j_dep, j_com = entete.index("dép."), entete.index("commune")
    j_lib = entete.index("libellé de la commune")
    out = []
    for r in lignes:
        r = list(r) + [None] * 16
        if not r[j_dep] or not r[j_tranche]:
            continue
        vals, secrets = valeurs(r, cols, facteur)
        niveau, basse, incluse, haute = analyser_tranche(r[j_tranche])
        d = str(r[j_dep]).strip()
        out.append(
            {
                "dep_dgfip": d,
                "dep_cog": dep_cog(d),
                "commune_dgfip": str(r[j_com]).strip(),
                "libelle": r[j_lib],
                "tranche_libelle": re.sub(r"\s+", " ", r[j_tranche]).strip(),
                "niveau": niveau,
                "borne_basse_euros": basse,
                "borne_basse_incluse": incluse,
                "borne_haute_euros": haute,
                **vals,
                "cellules_secretes": secrets,
            }
        )
    return out


def agreger(lignes: list[dict], cle: str) -> dict[str, dict]:
    """Somme des mesures publiées par valeur de `cle`, avec le décompte des cellules secrètes."""
    acc: dict[str, dict] = {}
    for r in lignes:
        a = acc.setdefault(
            r[cle], {"n": 0, **{m: 0 for m in NOMS_MESURES}, **{f"{m}_cellules_secretes": 0 for m in NOMS_MESURES}}
        )
        a["n"] += r.get("_n", 1)
        for m in NOMS_MESURES:
            if r[m] is None:
                a[f"{m}_cellules_secretes"] += 1
            else:
                a[m] += r[m]
            a[f"{m}_cellules_secretes"] += r.get(f"{m}_cellules_secretes", 0)
    return acc


def _mesures_agregees(a: dict) -> dict:
    out = {}
    for m in NOMS_MESURES:
        out[m] = a[m]
        out[f"{m}_cellules_secretes"] = a[f"{m}_cellules_secretes"]
    return out


def agreger_communes(communes: list[dict], dep_region: dict[str, str]) -> tuple[list[dict], list[dict]]:
    """Communes (lignes « Total ») → départements COG → régions COG, par la table officielle dep → région."""
    totaux = [r for r in communes if r["niveau"] == "total" and r["dep_cog"] is not None]
    inconnus = sorted({r["dep_cog"] for r in totaux} - set(dep_region))
    if inconnus:
        raise ValueError(f"départements de l'IRCOM absents de la table officielle : {inconnus}")
    par_dep = agreger(totaux, "dep_cog")
    deps = []
    for d in sorted(par_dep):
        a = par_dep[d]
        reg = dep_region[d]
        deps.append(
            {
                "dep_cog": d,
                "cog_region": reg,
                "territoire": territoire_de_region(reg),
                "nb_communes": a["n"],
                **_mesures_agregees(a),
            }
        )
    lignes_reg = []
    for d in deps:
        lignes_reg.append(
            {
                "cog_region": d["cog_region"],
                "_n": d["nb_communes"],
                **{m: d[m] for m in NOMS_MESURES},
                **{f"{m}_cellules_secretes": d[f"{m}_cellules_secretes"] for m in NOMS_MESURES},
            }
        )
    # agreger() ajoute 1 secret par valeur None ; ici les valeurs ne sont jamais None, seuls les compteurs s'ajoutent.
    par_reg = agreger(lignes_reg, "cog_region")
    nb_deps = defaultdict(int)
    for d in deps:
        nb_deps[d["cog_region"]] += 1
    regs = [
        {
            "cog_region": r,
            "territoire": territoire_de_region(r),
            "nb_departements": nb_deps[r],
            "nb_communes": par_reg[r]["n"],
            **_mesures_agregees(par_reg[r]),
        }
        for r in sorted(par_reg)
    ]
    return deps, regs


class DgfipIrcom(Source):
    after = ("ign_admin_express",)
    info = SourceInfo(
        id="dgfip_ircom",
        titre="L'impôt sur le revenu par collectivité territoriale (IRCOM 2025, revenus 2024)",
        editeur="DGFiP, Département des études et statistiques fiscales (DESF)",
        page=PAGE,
        licence="Licence Ouverte (Etalab), identifiant fr-lo sur data.gouv.fr",
        mention="Source : DGFiP, IRCOM 2025 (revenus 2024), mise à jour du 2026-05-26",
        registre="dgfip-ircom-2025-revenus-2024",
        description="Nombre de foyers fiscaux, revenu fiscal de référence, impôt net, foyers imposés, salaires et "
        "pensions, par tranche de revenu fiscal de référence : France entière, régions, départements, communes.",
        utilise_pour=[
            "Marges de calage et témoins de la population synthétique (par région et par tranche)",
            "Totaux nationaux par tranche de revenu fiscal de référence",
        ],
    )
    colonnes = {
        "national": COLS_TRANCHE,
        "regions": [
            Colonne(
                "zone_ircom",
                "texte",
                "",
                "(nom de l'onglet)",
                "Onglet du fichier régional : code COG de la région, « DM » (les cinq DOM) ou « ET » (non-résidents).",
            ),
            Colonne("libelle_zone", "texte", "", "REGION:", "Libellé de la zone dans le fichier."),
            Colonne("cog_region", "texte", "", "(nom de l'onglet)", "Code COG de la région ; null pour DM et ET."),
            Colonne(
                "territoire",
                "texte",
                "",
                "",
                "Territoire du jeu (NUTS 2024) : la région, FRY pour « DM » (contrôlé contre la somme des cinq "
                "départements d'outre-mer), null pour les non-résidents.",
            ),
            *COLS_TRANCHE,
        ],
        "departements": [
            Colonne("dep_dgfip", "texte", "", "Dép.", "Code de direction DGFiP (« 290 », « 131 », « 2A0 », « B31 »…)."),
            Colonne("dep_cog", "texte", "", "", "Code COG du département ; null pour B31 (non-résidents)."),
            Colonne("cog_region", "texte", "", "", "Code COG de la région (table officielle IGN) ; null pour B31."),
            Colonne("libelle", "texte", "", "Département", "Libellé du fichier."),
            *COLS_TRANCHE,
        ],
        "communes": [
            Colonne("dep_dgfip", "texte", "", "Dép.", "Code de direction DGFiP."),
            Colonne("dep_cog", "texte", "", "", "Code COG du département ; null pour B31."),
            Colonne("commune_dgfip", "texte", "", "Commune", "Numéro de commune dans la direction (trois caractères)."),
            Colonne("libelle", "texte", "", "Libellé de la commune", "Nom de la commune."),
            *[c for c in COLS_TRANCHE if c.nom != "rang"],
        ],
        "departements_depuis_communes": [
            Colonne("dep_cog", "texte", "", "", "Code COG du département."),
            Colonne("cog_region", "texte", "", "", "Code COG de la région (table officielle IGN)."),
            Colonne("territoire", "texte", "", "", "Territoire du jeu (NUTS 2024)."),
            Colonne("nb_communes", "entier", "communes", "", "Nombre de lignes « Total » de communes sommées."),
            *_cols_agregees(),
        ],
        "regions_depuis_communes": [
            Colonne("cog_region", "texte", "", "", "Code COG de la région."),
            Colonne("territoire", "texte", "", "", "Territoire du jeu (NUTS 2024)."),
            Colonne("nb_departements", "entier", "départements", "", "Départements sommés."),
            Colonne("nb_communes", "entier", "communes", "", "Communes sommées."),
            *_cols_agregees(),
        ],
    }

    def fetch(self, force: bool = False) -> None:
        self.download(URL, FICHIER, force=force, expect_binary=True)

    def process(self) -> Resultat:
        import xlrd

        dep_region = {d["code_insee"]: d["code_region"] for d in load_table("ign_admin_express", "departements")}
        regions_cog = set(dep_region.values())
        notes = []
        with zipfile.ZipFile(self.cache_dir / FICHIER) as z:
            noms = z.namelist()
            utilises = []

            def feuilles(nom):
                utilises.append(nom)
                b = xlrd.open_workbook(file_contents=z.read(nom))
                return [(s.name, [s.row_values(i) for i in range(s.nrows)]) for s in b.sheets()]

            (nom_nat,) = [n for n in noms if n.endswith("national/national.xls")]
            national = lire_bloc(feuilles(nom_nat)[0][1])

            regions = []
            for nom in sorted(n for n in noms if "/regional/" in n and n.endswith(".xls")):
                for onglet, lignes in feuilles(nom):
                    libelle = next(
                        (
                            str(r[j + 1]).strip()
                            for r in lignes[:5]
                            for j, c in enumerate(r[:-1])
                            if _norm(c) == "region:"
                        ),
                        "",
                    )
                    cog = onglet if onglet in regions_cog else None
                    territoire = territoire_de_region(cog) if cog else ("FRY" if onglet == "DM" else None)
                    for t in lire_bloc(lignes):
                        regions.append(
                            {
                                "zone_ircom": onglet,
                                "libelle_zone": libelle,
                                "cog_region": cog,
                                "territoire": territoire,
                                **t,
                            }
                        )

            departements = []
            # dB31.xls (non-résidents par direction, en-têtes techniques) n'est pas lu : les non-résidents sont
            # dans regional/b31.xls et dans la ligne DINR du fichier national.
            for nom in sorted(n for n in noms if re.search(r"/departemental/[0-9][0-9AB][0-9]\.xls$", n)):
                for _onglet, lignes in feuilles(nom):
                    k, j_tranche, _ = colonnes_mesures(lignes)
                    entete = [_norm(c) for c in lignes[k]]
                    j_dep, j_lib = entete.index("dép."), entete.index("département")
                    premiere = next(r for r in lignes[k + 1 :] if r[j_dep])
                    d = str(premiere[j_dep]).strip()
                    for t in lire_bloc(lignes):
                        dc = dep_cog(d)
                        departements.append(
                            {
                                "dep_dgfip": d,
                                "dep_cog": dc,
                                "cog_region": dep_region.get(dc),
                                "libelle": premiere[j_lib],
                                **t,
                            }
                        )

            (nom_com,) = [n for n in noms if re.search(r"ircom_communes_complet_revenus_\d{4}\.xlsx$", n)]
            utilises.append(nom_com)
            communes = lire_communes(xlsx.read_rows(io.BytesIO(z.read(nom_com))))

        deps_c, regs_c = agreger_communes(communes, dep_region)
        notes += controles_coherence(national, regions, departements, regs_c)
        for n in notes:
            print(f"    {n}")
        return Resultat(
            tables={
                "national": national,
                "regions": regions,
                "departements": departements,
                "communes": communes,
                "departements_depuis_communes": deps_c,
                "regions_depuis_communes": regs_c,
            },
            millesime=MILLESIME,
            fichiers=[FICHIER],
            notes=notes,
            extra={"membres_archive_lus": sorted(utilises), "revenus": 2024, "annee_declaration": 2025},
        )


def controles_coherence(
    national: list[dict], regions: list[dict], departements: list[dict], regs_c: list[dict]
) -> list[str]:
    """Contrôles croisés entre les tableaux publiés et l'agrégation des communes ; lève sur un écart
    incompatible avec la publication, renvoie des notes sinon."""
    notes = []
    tot = lambda rows: next(r for r in rows if r["niveau"] == "total")  # noqa: E731
    nat = tot(national)
    part = [r for r in national if r["niveau"] == "tranche"]
    s = sum(r["nb_foyers"] for r in part)
    if s != nat["nb_foyers"]:
        raise ValueError(f"national : somme des tranches {s} ≠ total {nat['nb_foyers']}")
    notes.append(f"national : {len(part)} tranches, {nat['nb_foyers']} foyers, somme des tranches = total")
    par_zone = defaultdict(list)
    for r in regions:
        par_zone[r["zone_ircom"]].append(r)
    s = sum(tot(v)["nb_foyers"] for v in par_zone.values())
    if s != nat["nb_foyers"]:
        raise ValueError(f"régions + DM + ET : {s} foyers ≠ national {nat['nb_foyers']}")
    notes.append(f"régional : {len(par_zone)} zones, somme des totaux = total national")
    dom = sum(
        tot([r for r in departements if r["dep_dgfip"] == d])["nb_foyers"]
        for d in {r["dep_dgfip"] for r in departements if r["dep_dgfip"].startswith("97")}
    )
    if "DM" in par_zone and dom != tot(par_zone["DM"])["nb_foyers"]:
        raise ValueError(f"DM ({tot(par_zone['DM'])['nb_foyers']}) ≠ somme des départements 97x ({dom})")
    notes.append("régional DM = somme des cinq départements d'outre-mer : territoire FRY")
    officiel = {z: tot(v)["nb_foyers"] for z, v in par_zone.items()}
    ecarts = []
    for r in regs_c:
        z = r["cog_region"]
        ref = officiel.get(z) if z in officiel else None
        if ref:
            ecarts.append((abs(r["nb_foyers"] - ref) / ref, z))
    if ecarts:
        pire = max(ecarts)
        notes.append(
            f"communes → régions : écart maximal sur le nombre de foyers {pire[0]:.4%} (région {pire[1]}), "
            "dû aux cellules secrètes des communes"
        )
    return notes
