"""validation/paquets/<a>/params.json : paquet de validation d'un autre millésime (ADR 0005, point 3 ; amendement A1).

Pour chaque dossier `params/millesimes/<a>/` :

* la liste de `data/jeu/params.json` (construite par `params.construire`), dont **toutes** les entrées de nature
  `legal` sont remplacées par celles du dossier (`fichier` valant `millesimes/<a>/<nom>.yaml`). Une série de
  longueur variable (champ `serie`, A1 point 2) peut donc compter un autre nombre de rangs que le registre ;
* les entrées `monde` et `jeu` reprises telles quelles, sauf `jeu.calendrier.depart_annee` et
  `jeu.calendrier.depart_mois`, **dérivées** de `trimestre_depart` du `macro.json` du paquet (le mois qui suit ce
  trimestre : `2012T4` donne janvier 2013 ; A1, point 5) ;
* les clés racines de `data/jeu/params.json` reprises, et `"usage": "validation"` placé après `version_format`.

Un dossier incomplet (identifiants légaux hors séries ou modèles de séries différents de ceux du registre) est en
préparation : rien n'est écrit, le check() le note, et `tools/registres.py` l'avertit tant que le paquet n'existe
pas. Le jeu ne lit jamais ces fichiers (`SOUS_DOSSIERS` de `params` reste `("registre", "jeu")`).
"""

from __future__ import annotations

import copy
import json
import re
from pathlib import Path

import yaml

from ..core import paths
from ..core.store import atomic_write_text, dumps_jeu
from . import params

REQUIRES: list[str] = []
PRODUCES = ["validation/paquets/<a>/params.json"]
USAGE = "validation"
CALENDRIER = ("jeu.calendrier.depart_annee", "jeu.calendrier.depart_mois")
JETON = "<k>"


def dossiers() -> list[Path]:
    d = paths.PARAMS / "millesimes"
    return sorted(x for x in d.iterdir() if x.is_dir()) if d.exists() else []


def _nom(chemin: Path) -> str:
    return f"validation/paquets/{chemin.parent.name}/{chemin.name}"


def depart_de(trimestre: dict) -> tuple[int, int]:
    """Mois de départ du calendrier : le premier mois du trimestre qui suit `trimestre_depart` (A4a, point 12)."""
    n = trimestre["annee"] * 4 + trimestre["trimestre"]  # indice du trimestre suivant (0 = T1)
    return n // 4, (n % 4) * 3 + 1


def _motif(modele: str) -> re.Pattern[str]:
    avant, apres = modele.split(JETON, 1)
    return re.compile(re.escape(avant) + r"[1-9][0-9]*" + re.escape(apres))


def _ensemble_legal(entrees: list[dict]) -> tuple[set[str], set[str]]:
    legaux = [e for e in entrees if e.get("nature") == "legal"]
    return {e["id"] for e in legaux if not e.get("serie")}, {e["serie"] for e in legaux if e.get("serie")}


def lire_dossier(dossier: Path) -> list[dict]:
    """Entrées d'un dossier de millésime, contrôlées comme celles du registre (schéma, champs d'A4b)."""
    validateur = params._validateur()
    a = int(dossier.name)
    entrees, vus = [], set()
    for chemin in sorted(dossier.glob("*.yaml")):
        contenu = yaml.safe_load(chemin.read_text(encoding="utf-8")) or []
        for e in contenu if isinstance(contenu, list) else [contenu]:
            e = params._texte_dates(dict(e))
            fichier = f"millesimes/{dossier.name}/{chemin.name}"
            erreurs = [err.message for err in validateur.iter_errors(e)]
            if erreurs:
                raise ValueError(f"{fichier} : paramètre {e.get('id')} invalide : {erreurs}")
            if e.get("nature") != "legal" or e.get("millesime") != a:
                raise ValueError(f"{fichier} : {e.get('id')} : nature legal et millesime {a} exigés")
            if e["id"] in vus:
                raise ValueError(f"{fichier} : paramètre {e['id']} en double")
            vus.add(e["id"])
            refus = [m for _, m in params._controle_champs(e)]
            if refus:
                raise ValueError(f"{fichier} : {' ; '.join(refus)}")
            if e.get("serie") and not _motif(e["serie"]).fullmatch(e["id"]):
                raise ValueError(f"{fichier} : {e['id']} ne correspond pas au modèle {e['serie']}")
            e["fichier"] = fichier
            entrees.append(e)
    return entrees


def ecart_au_registre(base: list[dict], entrees: list[dict]) -> list[str]:
    """Identifiants hors séries et modèles de séries en plus ou en moins par rapport au registre (règle 3, A1)."""
    hors_b, mod_b = _ensemble_legal(base)
    hors_m, mod_m = _ensemble_legal(entrees)
    return sorted((hors_b ^ hors_m) | (mod_b ^ mod_m))


def lire_macro(a: str) -> dict:
    p = paths.PAQUETS / a / "macro.json"
    if not p.exists():
        raise ValueError(f"validation/paquets/{a}/macro.json absent : lancer `python -m pipeline macro`")
    return json.loads(p.read_text(encoding="utf-8"))


def construire(dossier: Path, base: dict | None = None, macro: dict | None = None) -> dict:
    """Paquet de validation du millésime `dossier.name`. ValueError si le dossier est incomplet."""
    base = copy.deepcopy(base if base is not None else params.construire())
    entrees = lire_dossier(dossier)
    ecart = ecart_au_registre(base["parametres"], entrees)
    if ecart:
        raise ValueError(
            f"params/millesimes/{dossier.name} incomplet ou en trop par rapport au registre : "
            f"{len(ecart)} identifiant(s) ou série(s) ({', '.join(ecart[:3])}…)"
        )
    macro = macro if macro is not None else lire_macro(dossier.name)
    if macro.get("millesime") != int(dossier.name):
        raise ValueError(f"validation/paquets/{dossier.name}/macro.json : millésime {macro.get('millesime')}")
    derives = dict(zip(CALENDRIER, depart_de(macro["trimestre_depart"]), strict=True))
    sortie = []
    for e in base["parametres"]:
        if e["nature"] == "legal":
            continue
        if e["id"] in derives:
            e.update(centrale=derives[e["id"]], basse=derives[e["id"]], haute=derives[e["id"]])
        sortie.append(e)
    manquants = set(derives) - {e["id"] for e in sortie}
    if manquants:
        raise ValueError(f"paramètres de calendrier absents de params.json : {sorted(manquants)}")
    sortie += entrees
    sortie.sort(key=lambda e: e["id"])
    paquet = {}
    for cle, valeur in base.items():
        paquet[cle] = sortie if cle == "parametres" else valeur
        if cle == "version_format":
            paquet["usage"] = USAGE
    return paquet


def documents() -> tuple[dict[Path, dict], dict[str, str]]:
    """(paquets construits, motif de chaque dossier en préparation)."""
    base = params.construire()
    construits, en_preparation = {}, {}
    for d in dossiers():
        entrees = lire_dossier(d)
        ecart = ecart_au_registre(base["parametres"], entrees)
        if ecart:
            en_preparation[d.name] = f"{len(ecart)} identifiant(s) ou série(s) d'écart au registre"
            continue
        construits[paths.PAQUETS / d.name / "params.json"] = construire(d, base)
    return construits, en_preparation


def build() -> None:
    construits, en_preparation = documents()
    for chemin, doc in construits.items():
        texte = dumps_jeu(doc)
        atomic_write_text(chemin, texte)
        print(f"    → {_nom(chemin)} ({len(texte.encode('utf-8')) / 1e3:.0f} ko)")
    for a, motif in en_preparation.items():
        print(f"    params/millesimes/{a} en préparation ({motif}) : paquet non construit")


def controler_paquet(doc: dict, a: str, jeu: dict) -> list[tuple[str, str]]:
    """Règles de make data-check sur un paquet de validation (ADR 0005, point 3 ; A1, point 5)."""
    out = []
    nom = f"validation/paquets/{a}/params.json"
    if doc.get("usage") != USAGE:
        out.append(("ECHEC", f"{nom} : usage {doc.get('usage')!r} ≠ {USAGE!r}"))
    non_legaux_jeu = {e["id"]: e for e in jeu["parametres"] if e["nature"] != "legal"}
    non_legaux = {e["id"]: e for e in doc.get("parametres", []) if e.get("nature") != "legal"}
    if set(non_legaux) != set(non_legaux_jeu):
        out.append(("ECHEC", f"{nom} : entrées non légales différentes de data/jeu/params.json"))
    try:
        derives = dict(zip(CALENDRIER, depart_de(lire_macro(a)["trimestre_depart"]), strict=True))
    except ValueError as exc:
        return out + [("ECHEC", str(exc))]
    for ident, e in non_legaux.items():
        attendu = non_legaux_jeu.get(ident)
        if attendu is None:
            continue
        if ident in derives:
            attendu = {**attendu, "centrale": derives[ident], "basse": derives[ident], "haute": derives[ident]}
        if e != attendu:
            regle = "dérivée de trimestre_depart" if ident in derives else "identique à data/jeu/params.json"
            out.append(("ECHEC", f"{nom} : {ident} : entrée non légale non conforme ({regle})"))
    for e in doc.get("parametres", []):
        if e.get("nature") == "legal" and (e.get("millesime") != int(a) or not e["fichier"].startswith("millesimes/")):
            out.append(("ECHEC", f"{nom} : {e['id']} : entrée légale hors du millésime {a}"))
    return out


def check(jeu_dir: Path) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    noms = {d.name for d in dossiers()}
    orphelins = (
        sorted(p.parent.name for p in paths.PAQUETS.glob("*/params.json") if p.parent.name not in noms)
        if paths.PAQUETS.exists()
        else []
    )
    for a in orphelins:
        out.append(("ECHEC", f"validation/paquets/{a}/params.json sans dossier params/millesimes/{a}"))
    try:
        construits, en_preparation = documents()
    except ValueError as exc:
        return out + [("ECHEC", f"params/millesimes : {exc}")]
    jeu = (
        json.loads((jeu_dir / "params.json").read_text(encoding="utf-8"))
        if (jeu_dir / "params.json").exists()
        else None
    )
    for a, motif in sorted(en_preparation.items()):
        p = paths.PAQUETS / a / "params.json"
        if p.exists():
            out.append(("ECHEC", f"{_nom(p)} existe alors que params/millesimes/{a} est incomplet"))
        else:
            out.append(("NOTE", f"params/millesimes/{a} en préparation ({motif}) : paquet non construit"))
    for chemin, attendu in sorted(construits.items()):
        nom = _nom(chemin)
        if not chemin.exists():
            out.append(("ECHEC", f"{nom} absent : lancer `python -m pipeline params_millesimes`"))
            continue
        texte = chemin.read_text(encoding="utf-8")
        if texte != dumps_jeu(attendu):
            out.append(("ECHEC", f"{nom} n'est pas à jour : lancer `python -m pipeline params_millesimes`"))
        if jeu is not None:
            out += controler_paquet(json.loads(texte), chemin.parent.name, jeu)
    if not any(n == "ECHEC" for n, _ in out):
        out.append(
            ("OK", f"paquets de validation : {len(construits)} construit(s), {len(en_preparation)} en préparation")
        )
    return out
