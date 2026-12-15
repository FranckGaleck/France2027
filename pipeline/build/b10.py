"""data/jeu/B10-biais-sommet-ir.json : écarts du sommet de l'IR que l'interface affiche à côté des leviers du barème.

Extraction de `validation/diagnostics/B10-biais-sommet-ir.json` (produit par `validation/b10.py`, règles de
`validation/preenregistrement/B10-sommet-ir.md`, § 2 et 3) : toutes les entrées d'`affichage`, un résumé des
contrôles de rendement d'un point (RDT-IR-*) et l'empreinte du diagnostic d'origine. Aucune valeur n'est recalculée
ni arrondie : le fichier du jeu recopie celles du diagnostic, que le check compare à l'origine.

Le constructeur ne lit aucun intermédiaire ; le check ne lit que des fichiers versionnés (il passe en CI sans cache).
Agrégats seulement (foyers, parts, RFR et impôt par tranche, dixième et territoire), aucune microdonnée.
"""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

from validation.b10 import SEUILS

from ..core import paths
from ..core.store import dumps_jeu, write_jeu

REQUIRES: list[str] = []
NOM = "B10-biais-sommet-ir.json"
PRODUCES = [NOM]
FORMAT = "france2027.b10_biais_sommet_ir"
TAILLE_MAX = 100_000  # 0,1 Mo
ORIGINE = Path("validation") / "diagnostics" / "B10-biais-sommet-ir.json"
FORMAT_ORIGINE = "france2027.validation.b10_biais_sommet_ir"
CLASSES = ("negligeable", "affiche", "injouable")
CHAMPS_AFFICHAGE = ("id", "niveau", "groupe", "grandeur", "unite", "modele", "publie", "rapport", "bande", "classe",
                    "texte")  # fmt: skip


def classe_attendue(r: float) -> str:
    """Classe du § 3 du pré-enregistrement, seuils de `validation/b10.py`."""
    if SEUILS["negligeable"][0] <= r <= SEUILS["negligeable"][1]:
        return "negligeable"
    if SEUILS["affiche"][0] <= r <= SEUILS["affiche"][1]:
        return "affiche"
    return "injouable"


def _groupe_rdt(id_controle: str) -> str:
    """« RDT-IR-T5 » → « tranche_5 »."""
    return "tranche_" + id_controle.rsplit("T", 1)[1]


def construire(origine: Path | None = None) -> dict:
    chemin = origine or paths.ROOT / ORIGINE
    brut = chemin.read_bytes()
    d = json.loads(brut)
    if d.get("format") != FORMAT_ORIGINE or d.get("version_format") != 1:
        raise ValueError(f"{ORIGINE} : format {d.get('format')!r} v{d.get('version_format')!r} inattendu")
    controles = {}
    for k, c in sorted(d["controles_rendement"].items()):
        controles[k] = {
            "id": c["id"],
            "groupe": _groupe_rdt(c["id"]),
            "statut": c["statut"],
            "fourchette_2024": c["fourchette_2024"],
            "mediane_plus": c["plus"]["mediane"],
            "mediane_moins_valeur_absolue": c["moins_valeur_absolue"]["mediane"],
            "verdict": c["verdict"],
        }
    return {
        "format": FORMAT,
        "version_format": 1,
        "titre": d["titre"],
        "regles": d["regles"],
        "seuils": {"negligeable": list(SEUILS["negligeable"]), "affiche": list(SEUILS["affiche"])},
        "nombre_graines": len(d["graines"]),
        "origine": {"fichier": ORIGINE.as_posix(), "sha256": hashlib.sha256(brut).hexdigest()},
        "affichage": [{k: a[k] for k in CHAMPS_AFFICHAGE} for a in d["affichage"]],
        "controles_rendement": controles,
    }


def build() -> None:
    write_jeu(NOM, construire())


def check(jeu_dir: Path) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    p = jeu_dir / NOM
    if not p.exists():
        return [("ECHEC", f"{NOM} absent : lancer `python -m pipeline b10`")]
    texte = p.read_text(encoding="utf-8")
    d = json.loads(texte)
    if d.get("format") != FORMAT or d.get("version_format") != 1:
        return [("ECHEC", f"{NOM} : format {d.get('format')!r} v{d.get('version_format')!r} inattendu")]
    if (paths.ROOT / ORIGINE).exists():
        if texte != dumps_jeu(construire()):
            out.append(("ECHEC", f"{NOM} n'est pas à jour avec {ORIGINE} : lancer `python -m pipeline b10`"))
    else:
        out.append(("ECHEC", f"{ORIGINE} absent : {NOM} n'a plus d'origine"))
    out += controler(d, NOM)
    taille = p.stat().st_size
    if taille > TAILLE_MAX:
        out.append(("ECHEC", f"{NOM} : {taille} octets > budget de {TAILLE_MAX}"))
    if not any(n == "ECHEC" for n, _ in out):
        n = {c: sum(1 for a in d["affichage"] if a["classe"] == c) for c in CLASSES}
        out.append(("OK", f"{NOM} : {len(d['affichage'])} écarts cohérents ({n}), {taille / 1e3:.0f} ko"))
    return out


def controler(d: dict, nom: str) -> list[tuple[str, str]]:
    """Cohérence interne : identifiants uniques, rapport = modèle / publié, classe conforme aux seuils (injouable
    permis en plus si le contrôle RDT de la tranche échoue), textes non vides."""
    out: list[tuple[str, str]] = []
    echecs_rdt = {c["groupe"] for c in d["controles_rendement"].values() if c["verdict"] == "échec"}
    ids = [a["id"] for a in d["affichage"]]
    if len(set(ids)) != len(ids):
        out.append(("ECHEC", f"{nom} : identifiants en double"))
    for a in d["affichage"]:
        if set(a) != set(CHAMPS_AFFICHAGE):
            out.append(("ECHEC", f"{nom} : {a.get('id')} : champs {sorted(a)}"))
            continue
        if not a["publie"] or not math.isclose(a["rapport"], a["modele"] / a["publie"], rel_tol=1e-9, abs_tol=1e-12):
            out.append(("ECHEC", f"{nom} : {a['id']} : rapport ≠ modèle / publié"))
        b0, b1 = a["bande"]
        if not b0 <= a["rapport"] <= b1:
            out.append(("ECHEC", f"{nom} : {a['id']} : rapport hors de sa bande"))
        attendue = classe_attendue(a["rapport"])
        if a["classe"] not in CLASSES or (
            a["classe"] != attendue and not (a["classe"] == "injouable" and a["groupe"] in echecs_rdt)
        ):
            out.append(("ECHEC", f"{nom} : {a['id']} : classe {a['classe']} ≠ {attendue} (seuils du § 3)"))
        if not a["texte"].strip():
            out.append(("ECHEC", f"{nom} : {a['id']} : texte vide"))
    for c in d["controles_rendement"].values():
        foyers = next((a for a in d["affichage"] if a["id"] == f"{c['groupe']}.foyers"), None)
        if c["verdict"] == "échec" and foyers is not None and foyers["classe"] != "injouable":
            out.append(
                (
                    "NOTE",
                    f"{nom} : {c['id']} en échec ({c['statut']}) mais {c['groupe']} classée {foyers['classe']} "
                    "(§ 3 : seul RDT-IR-T5 entre dans la règle ; à trancher par econometre)",
                )
            )
    return out
