"""DGFiP, « Impôt sur le revenu : les déclarations nationales » (jeu ir-declarations-2042-nat), revenus 2024.

Un fichier : l'export JSON du jeu de data.economie.gouv.fr filtré sur l'année de revenus 2024 (une ligne
par case de la déclaration n° 2042 et de ses annexes : code de la case, libellé, nombre de déclarations
où elle est renseignée, montant déclaré). Agrégats nationaux publiés, non-résidents compris (déduit par
le registre de l'égalité 0AM + 0AO + 0AC + 0AD + 0AV = total d'IRCOM, pas écrit par la source).

Le fichier est figé par le sha256 inscrit dans la note de l'entrée `dgfip-ir-declarations-2042-nat` de
sources/registre.yaml : process() refuse un export dont l'empreinte diffère (le portail peut republier le
jeu ; un nouveau millésime passe par verificateur-sources).

Valeurs : `nombre` et `montant` tels que publiés ; une valeur absente reste null, jamais zéro. Le champ
`montant` est un montant en euros, sauf pour quelques cases dont le libellé dit qu'il compte des personnes
(enfants à charge 0CF, 0DJ…) : la source ne donne pas d'unité par case, le libellé fait foi.
"""

from __future__ import annotations

import json
import re

from ..core.source import Resultat, Source, SourceInfo
from ..core.store import Colonne

ANNEE = 2024
REGISTRE = "dgfip-ir-declarations-2042-nat"
FICHIER = "ir-declarations-2042-nat-2024.json"
URL = (
    "https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/ir-declarations-2042-nat/exports/json"
    "?where=annee=date'2024'"
)
PAGE = "https://data.economie.gouv.fr/explore/dataset/ir-declarations-2042-nat/information/"
SHA256 = "f61726323b78350fc69036a140f7895f5a87c392844229b291ce09ce5502d157"  # note du registre
LIGNES_ATTENDUES = 1213
MILLESIME = "DGFiP, déclarations n° 2042 nationales, revenus 2024 (mise à jour du 07/04/2026)"


def url_export(annee: int) -> str:
    """Export JSON du jeu filtré sur une année de revenus (même requête pour chaque année)."""
    return (
        "https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/ir-declarations-2042-nat/exports/json"
        f"?where=annee=date'{annee}'"
    )


# Exports des revenus 2020 et 2021, lus seulement par le constructeur ir_rec_sommet (contrôle du sommet d'IR-REC,
# validation/preenregistrement/IR-REC-sommet.md, § 10) : ils ne servent pas aux données du jeu, et process() ne
# les lit pas (l'Almanach ne les cite donc pas). Téléchargés une fois le 2026-12-14 ; sha256 figés ici, à reporter
# dans la note du registre par verificateur-sources.
HISTORIQUE: dict[int, tuple[str, str]] = {
    2020: (
        "ir-declarations-2042-nat-2020.json",
        "504e0553a9052c86517adfa6dd8c9b1041fbb10bf630cf35898d2de74c9a66b5",
    ),
    2021: (
        "ir-declarations-2042-nat-2021.json",
        "cd4409d7d388f96b4f0d7dfc7f689197227ca1c27c8718dc6a632c3237bf03b6",
    ),
}

# Contrôles relevés dans la note du registre (vérifiée le 2026-12-14).
SITUATIONS = ("0AM", "0AO", "0AC", "0AD", "0AV")
FOYERS_IRCOM = 41_635_259
CASES_COMPLEMENT_J0 = ("2DC", "2TR", "2TS", "2CH", "2DH", "2EE", "2ZZ", "2FU", "3VG", "3UA", "3VZ")
COMPLEMENT_J0_EUROS = 94_955_813_546


def _entier(v, champ: str, case: str) -> int | None:
    """Nombre entier publié ; null si absent. Refuse une valeur non entière (pas d'arrondi silencieux)."""
    if v is None or v == "":
        return None
    x = float(v)
    if x != int(x):
        raise ValueError(f"case {case} : {champ} = {v!r} non entier")
    return int(x)


def lire_export(texte: str, annee_attendue: int = ANNEE) -> list[dict]:
    """Export JSON (liste d'objets annee, nom, libelle, nombre, montant) → lignes de la table `cases`."""
    brut = json.loads(texte)
    if not isinstance(brut, list) or not brut:
        raise ValueError("export 2042 : liste d'objets attendue")
    out, vus = [], set()
    for k, r in enumerate(brut):
        manquants = {"annee", "nom", "libelle", "nombre", "montant"} - set(r)
        if manquants:
            raise ValueError(f"export 2042 : ligne {k} sans {sorted(manquants)}")
        annee = str(r["annee"])[:4]
        if annee != str(annee_attendue):
            raise ValueError(f"export 2042 : ligne {k} de l'année {r['annee']!r}, {annee_attendue} attendue")
        case = str(r["nom"]).strip().upper()
        if not re.fullmatch(r"[0-9A-Z]{3,4}", case):
            raise ValueError(f"export 2042 : code de case {r['nom']!r} inattendu")
        if case in vus:
            raise ValueError(f"export 2042 : case {case} en double")
        vus.add(case)
        out.append(
            {
                "case": case,
                "libelle": re.sub(r"\s+", " ", str(r["libelle"] or "")).strip(),
                "nombre": _entier(r["nombre"], "nombre", case),
                "montant": _entier(r["montant"], "montant", case),
            }
        )
    out.sort(key=lambda r: r["case"])
    return out


def controles(cases: list[dict]) -> list[str]:
    """Recoupements avec les valeurs relevées au registre ; lève sur un écart."""
    par = {r["case"]: r for r in cases}
    if len(cases) != LIGNES_ATTENDUES:
        raise ValueError(f"export 2042 : {len(cases)} cases, {LIGNES_ATTENDUES} attendues (registre)")
    manquantes = [c for c in (*SITUATIONS, *CASES_COMPLEMENT_J0) if c not in par]
    if manquantes:
        raise ValueError(f"export 2042 : cases {manquantes} absentes")
    foyers = sum(par[c]["nombre"] for c in SITUATIONS)
    if foyers != FOYERS_IRCOM:
        raise ValueError(f"export 2042 : 0AM + 0AO + 0AC + 0AD + 0AV = {foyers} ≠ {FOYERS_IRCOM} (IRCOM)")
    comp = sum(par[c]["montant"] for c in CASES_COMPLEMENT_J0)
    if comp != COMPLEMENT_J0_EUROS:
        raise ValueError(f"export 2042 : somme des 11 cases du complément = {comp} ≠ {COMPLEMENT_J0_EUROS}")
    nuls = sum(1 for r in cases if r["montant"] is None)
    return [
        f"{len(cases)} cases, année {ANNEE} ; situations = {foyers} foyers (total IRCOM)",
        f"11 cases du complément de RFR du J0 : {comp} € (registre)",
        f"{nuls} cases sans montant publié (null)",
    ]


class DgfipIr2042(Source):
    info = SourceInfo(
        id="dgfip_ir_2042",
        titre="Impôt sur le revenu : les déclarations nationales (cases de la déclaration n° 2042, revenus 2024)",
        editeur="DGFiP, Département des études et statistiques fiscales (data.economie.gouv.fr)",
        page=PAGE,
        licence="Licence Ouverte Etalab 2.0 (clause générale du portail data.economie.gouv.fr)",
        mention="DGFiP, Impôt sur le revenu : les déclarations nationales, data.economie.gouv.fr, "
        "mise à jour du 07/04/2026",
        registre=REGISTRE,
        description="Nombre de déclarations où chaque case est renseignée et montant déclaré, France entière "
        "(non-résidents compris), année de revenus 2024. Agrégats nationaux seulement.",
        utilise_pour=[
            "Structure a priori de la population synthétique (situations, enfants, complément de RFR)",
            "Contrôle hors ligne du complément de RFR (validation/donnees/decl2042_cases.json)",
        ],
    )
    colonnes = {
        "cases": [
            Colonne("case", "texte", "", "nom", "Code de la case (ex. 1AJ), en majuscules."),
            Colonne("libelle", "texte", "", "libelle", "Libellé publié de la case, espaces réduits."),
            Colonne(
                "nombre", "entier", "déclarations", "nombre", "Déclarations où la case est renseignée ; null si absent."
            ),
            Colonne(
                "montant",
                "entier",
                "euros (personnes pour les cases d'effectifs, selon le libellé)",
                "montant",
                "Montant déclaré, tel que publié ; null si absent (jamais zéro).",
            ),
        ]
    }

    def fetch(self, force: bool = False) -> None:
        self.download(URL, FICHIER, force=force, extra=lambda _p: {"registre": REGISTRE, "page": PAGE})
        for annee, (fichier, _sha) in HISTORIQUE.items():
            self.download(
                url_export(annee), fichier, force=force, extra=lambda _p: {"registre": REGISTRE, "page": PAGE}
            )

    def process(self) -> Resultat:
        from ..core import fetch as f

        e = f.read_manifest(self.id).get(FICHIER)
        if e is None:
            raise ValueError(f"{FICHIER} absent du manifeste du cache")
        if e["sha256"] != SHA256:
            raise ValueError(
                f"{FICHIER} : sha256 {e['sha256']} ≠ registre {SHA256} (export republié : à revérifier par "
                "verificateur-sources avant usage)"
            )
        cases = lire_export((self.cache_dir / FICHIER).read_text(encoding="utf-8"))
        notes = controles(cases)
        for n in notes:
            print(f"    {n}")
        return Resultat(
            tables={"cases": cases},
            millesime=MILLESIME,
            fichiers=[FICHIER],
            notes=notes,
            extra={"revenus": ANNEE},
        )
