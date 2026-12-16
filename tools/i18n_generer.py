"""Génération et compilation des catalogues de traduction (ADR 0008, points 1.4, 4.2, 7.2, 7.3 et 7.4).

Commandes :
- (défaut, `make i18n`) : écrit le catalogue `fr` des paramètres (libellés du registre), `web/src/i18n/cles.gen.ts`
  (union des clés et types des arguments) et les catalogues compilés `build/i18n/<langue>.<hash>.json`
  (formes des entités calculées, messages analysés), pseudo-langue `xx` comprise ;
- `--verifier` : n'écrit rien, signale ce qui est périmé (appelé par `check_i18n.py`, donc par `make check`) ;
- `--squelette` (`make i18n-squelette`) : ajoute dans les langues autres que fr les clés absentes, avec `null`.

Le `libelle` du registre reste en français et hors des catalogues traduits : le traduire changerait l'empreinte des
données (ADR 0008, point 1.4).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

import i18n_syntaxe as syn
import yaml
from registres import RACINE, charger_parametres

DOSSIER_I18N = Path("content") / "i18n"
FICHIER_CLES = Path("web") / "src" / "i18n" / "cles.gen.ts"
DOSSIER_COMPILE = Path("build") / "i18n"
REFERENCE = "fr"
ENTETE_PARAMETRES = (
    "# GÉNÉRÉ par `make i18n` (tools/i18n_generer.py) depuis le champ `libelle` de params/.\n"
    "# Ne s'édite jamais à la main (ADR 0008, point 1.4) : pour changer un libellé, modifier le registre.\n"
)
CATEGORIES_ENTITES = ("partis", "territoires", "segments", "institutions", "personnages", "ecoles", "bases")


def lire_yaml(chemin: Path):
    return yaml.safe_load(chemin.read_text(encoding="utf-8"))


def ecrire_yaml_texte(donnees, entete: str = "") -> str:
    return entete + yaml.safe_dump(donnees, sort_keys=False, allow_unicode=True, width=110)


def langues(racine: Path = RACINE) -> dict[str, dict]:
    return lire_yaml(racine / DOSSIER_I18N / "langues.yaml")["langues"]


def fichiers_catalogue(racine: Path, langue: str) -> dict[str, Path]:
    """Fichiers de messages d'une langue : préfixe de clé -> chemin (entites.yaml exclu, point 4)."""
    base = racine / DOSSIER_I18N / langue
    sortie: dict[str, Path] = {}
    for nom in ("interface.yaml", "parametres.yaml"):
        if (base / nom).exists():
            sortie[nom] = base / nom
    for sous in ("textes", "evenements"):
        for chemin in sorted((base / sous).glob("*.yaml")) if (base / sous).exists() else []:
            sortie[f"{sous}/{chemin.name}"] = chemin
    return sortie


def prefixe(fichier: str) -> str:
    """Préfixe de la clé complète : textes/x.yaml -> textes.x ; interface et parametres : aucun."""
    if "/" in fichier:
        sous, nom = fichier.split("/")
        return f"{sous}.{nom.removesuffix('.yaml')}"
    return ""


def aplatir(noeud, chemin: str = ""):
    """Feuilles d'un catalogue imbriqué : (clé pointée, valeur)."""
    if isinstance(noeud, dict):
        for k, v in noeud.items():
            yield from aplatir(v, f"{chemin}.{k}" if chemin else str(k))
    else:
        yield chemin, noeud


# --- Libellés des paramètres (point 1.4) ----------------------------------------------------------------


def catalogue_parametres(racine: Path = RACINE) -> dict:
    """{"parametres": {...}} : libellés du registre, imbriqués par identifiant, typographie française appliquée."""
    arbre: dict = {}
    for _, entree in sorted(charger_parametres(racine), key=lambda p: p[1]["id"]):
        *tete, feuille = entree["id"].split(".")
        noeud = arbre
        for segment in tete:
            noeud = noeud.setdefault(segment, {})
            if not isinstance(noeud, dict):
                raise ValueError(f"paramètre {entree['id']} : {segment} est déjà une feuille")
        if feuille in noeud:
            raise ValueError(f"paramètre {entree['id']} : conflit de clé (feuille et branche)")
        noeud[feuille] = syn.typographie_fr(entree["libelle"])
    return {"parametres": arbre}


def texte_parametres_fr(racine: Path = RACINE) -> str:
    return ecrire_yaml_texte(catalogue_parametres(racine), ENTETE_PARAMETRES)


# --- Formes des entités (point 4.2) ---------------------------------------------------------------------


def formes_entite(langue: str, ent: dict) -> dict[str, str | None]:
    """Toutes les formes d'une entité ; une forme écrite dans `formes` l'emporte sur le calcul."""
    nom = ent.get("nom")
    surcharges = ent.get("formes") or {}
    if nom is None:
        return {"nom": None, "defini": None, "de": None, "a": None, "lieu": None}
    if langue == "fr":
        elision, nombre, genre = ent.get("elision", False), ent.get("nombre", "s"), ent.get("genre", "m")
        if nombre == "p":
            defini, de, a = f"les {nom}", f"des {nom}", f"aux {nom}"
        elif elision:
            defini, de, a = f"l'{nom}", f"de l'{nom}", f"à l'{nom}"
        elif genre == "f":
            defini, de, a = f"la {nom}", f"de la {nom}", f"à la {nom}"
        else:
            defini, de, a = f"le {nom}", f"du {nom}", f"au {nom}"
        lieu = f"dans {defini}"
    else:
        defini, de, a, lieu = f"the {nom}", f"of the {nom}", f"to the {nom}", f"in the {nom}"
    calculees = {"nom": nom, "defini": defini, "de": de, "a": a, "lieu": lieu}
    return {**calculees, **surcharges}


def entites_compilees(langue: str, donnees: dict) -> dict:
    sortie: dict = {}
    for categorie in CATEGORIES_ENTITES:
        sortie[categorie] = {}
        for ident, ent in (donnees.get(categorie) or {}).items():
            sortie[categorie][ident] = {
                "genre": ent.get("genre"),
                "nombre": ent.get("nombre"),
                "elision": ent.get("elision"),
                "formes": formes_entite(langue, ent),
            }
    return sortie


# --- Compilation (point 7.3 et 7.4) ---------------------------------------------------------------------


def messages_langue(racine: Path, langue: str) -> dict[str, str | None]:
    """Clé complète -> message brut (ou None) pour une langue."""
    sortie: dict[str, str | None] = {}
    for fichier, chemin in fichiers_catalogue(racine, langue).items():
        pre = prefixe(fichier)
        for cle, valeur in aplatir(lire_yaml(chemin) or {}):
            sortie[f"{pre}.{cle}" if pre else cle] = valeur
    return sortie


def _hash(donnees) -> str:
    texte = json.dumps(donnees, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()[:8]


def _json_noeuds(noeuds):
    """Les nœuds (tuples) en listes JSON : ["texte", s], ["plural", nom, {cat: [...]}] ..."""
    sortie = []
    for n in noeuds:
        if n[0] in ("plural", "select"):
            sortie.append([n[0], n[1], {k: _json_noeuds(v) for k, v in n[2].items()}])
        elif n[0] == "balise":
            sortie.append([n[0], n[1], _json_noeuds(n[2])])
        else:
            sortie.append(list(n))
    return sortie


def compiler(racine: Path = RACINE) -> dict[str, dict]:
    """langue -> {"langue", "etat", "messages": {clé: nœuds|None}, "entites": {...}} ; xx dérivée de fr."""
    etats = langues(racine)
    sortie: dict[str, dict] = {}
    for langue, meta in etats.items():
        brut = messages_langue(racine, langue)
        entites = lire_yaml(racine / DOSSIER_I18N / langue / "entites.yaml") or {}
        sortie[langue] = {
            "langue": langue,
            "etat": meta["etat"],
            "messages": {k: None if v is None else _json_noeuds(syn.analyser(v)) for k, v in brut.items()},
            "entites": entites_compilees(langue, entites),
        }
    fr = messages_langue(racine, REFERENCE)
    sortie["xx"] = {
        "langue": "xx",
        "etat": "test",
        "messages": {k: _json_noeuds(syn.pseudo(syn.analyser(v))) for k, v in fr.items() if v is not None},
        "entites": sortie[REFERENCE]["entites"],
    }
    return sortie


def ecrire_compile(racine: Path = RACINE) -> list[Path]:
    dossier = racine / DOSSIER_COMPILE
    if dossier.exists():
        shutil.rmtree(dossier)
    dossier.mkdir(parents=True)
    ecrits = []
    manifeste = {}
    for langue, contenu in compiler(racine).items():
        nom = f"{langue}.{_hash(contenu)}.json"
        (dossier / nom).write_text(json.dumps(contenu, sort_keys=True, ensure_ascii=False), encoding="utf-8")
        manifeste[langue] = {"fichier": nom, "etat": contenu["etat"]}
        ecrits.append(dossier / nom)
    (dossier / "manifeste.json").write_text(json.dumps(manifeste, indent=2, sort_keys=True), encoding="utf-8")
    return ecrits


# --- Types TypeScript des clés (point 7.3) --------------------------------------------------------------

TYPES_TS = {"entite": "Entite", "nombre": "number", "choix": "string", "valeur": "Valeur"}


def texte_cles_ts(racine: Path = RACINE) -> str:
    """Union des clés de fr (interface et paramètres) et type des arguments de chaque message."""
    lignes = [
        "// GÉNÉRÉ par `make i18n` (tools/i18n_generer.py) depuis content/i18n/fr/.",
        "// Ne pas éditer (ADR 0008, point 7.3).",
        "",
        "export interface Entite {",
        "  readonly genre_entite: string;",
        "  readonly id: string;",
        "}",
        "",
        "export type Valeur = string | number;",
        "",
        "/** Clé -> arguments du message. Les arguments dérivés (`x_genre`, `x_nombre`, `x_elision`)",
        " * sont ajoutés à l'exécution. */",
        "export interface ArgsCles {",
    ]
    brut = messages_langue(racine, REFERENCE)
    for cle in sorted(k for k in brut if not k.startswith(("textes.", "evenements."))):
        valeur = brut[cle]
        emplacements = syn.emplacements(syn.analyser(valeur)) if valeur is not None else {}
        if emplacements:
            corps = "; ".join(
                f"readonly {nom}: {TYPES_TS[syn.type_emplacement(u)]}" for nom, u in sorted(emplacements.items())
            )
            lignes.append(f'  readonly "{cle}": {{ {corps} }};')
        else:
            lignes.append(f'  readonly "{cle}": Record<string, never>;')
    lignes += ["}", "", "export type Cle = keyof ArgsCles;", ""]
    return "\n".join(lignes)


# --- Squelette (point 7.2) ------------------------------------------------------------------------------


def _completer(ref, cible):
    """Ajoute à `cible` les clés de `ref` absentes, avec None ; garde l'ordre de `ref`, puis les clés en plus."""
    if not isinstance(ref, dict):
        return cible
    cible = cible if isinstance(cible, dict) else {}
    sortie = {}
    for k, v in ref.items():
        if isinstance(v, dict):
            sortie[k] = _completer(v, cible.get(k))
        else:
            sortie[k] = cible[k] if k in cible else None
    for k, v in cible.items():
        sortie.setdefault(k, v)
    return sortie


def _completer_entites(ref: dict, cible: dict) -> dict:
    sortie = {}
    for categorie in CATEGORIES_ENTITES:
        ent_cible = (cible or {}).get(categorie) or {}
        ent_ref = (ref or {}).get(categorie) or {}
        fusion = {ident: ent_cible.get(ident, {"nom": None}) for ident in ent_ref}
        for ident, e in ent_cible.items():
            fusion.setdefault(ident, e)
        sortie[categorie] = fusion
    return sortie


def squelette(racine: Path = RACINE) -> list[Path]:
    """Complète les langues autres que fr avec les clés de fr (null). Retourne les fichiers modifiés."""
    modifies = []
    base = racine / DOSSIER_I18N
    for langue in langues(racine):
        if langue == REFERENCE:
            continue
        for fichier, chemin_ref in fichiers_catalogue(racine, REFERENCE).items():
            chemin = base / langue / fichier
            ref = lire_yaml(chemin_ref) or {}
            existant = lire_yaml(chemin) if chemin.exists() else None
            nouveau = _completer(ref, existant)
            if nouveau != existant:
                chemin.parent.mkdir(parents=True, exist_ok=True)
                chemin.write_text(ecrire_yaml_texte(nouveau), encoding="utf-8")
                modifies.append(chemin)
        chemin_ent = base / langue / "entites.yaml"
        ref_ent = lire_yaml(base / REFERENCE / "entites.yaml") or {}
        existant = lire_yaml(chemin_ent) if chemin_ent.exists() else None
        nouveau = _completer_entites(ref_ent, existant or {})
        if nouveau != (existant or {}):
            chemin_ent.write_text(ecrire_yaml_texte(nouveau), encoding="utf-8")
            modifies.append(chemin_ent)
    return modifies


# --- Fichiers générés à jour ? --------------------------------------------------------------------------


def fichiers_perimes(racine: Path = RACINE) -> list[str]:
    """Fichiers versionnés que `make i18n` réécrirait différemment."""
    perimes = []
    attendus = {
        racine / DOSSIER_I18N / REFERENCE / "parametres.yaml": texte_parametres_fr(racine),
        racine / FICHIER_CLES: texte_cles_ts(racine),
    }
    for chemin, attendu in attendus.items():
        actuel = chemin.read_text(encoding="utf-8") if chemin.exists() else None
        if actuel != attendu:
            perimes.append(str(chemin.relative_to(racine)))
    return perimes


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--squelette", action="store_true", help="ajoute les clés absentes (null) dans les autres langues")
    ap.add_argument("--verifier", action="store_true", help="n'écrit rien ; signale les fichiers générés périmés")
    args = ap.parse_args(argv)
    if args.verifier:
        perimes = fichiers_perimes()
        for p in perimes:
            print(f"i18n : {p} périmé ; lancer `make i18n`", file=sys.stderr)
        return 1 if perimes else 0
    if args.squelette:
        for p in squelette():
            print(f"i18n-squelette : {p.relative_to(RACINE)} complété")
        return 0
    chemin_params = RACINE / DOSSIER_I18N / REFERENCE / "parametres.yaml"
    chemin_params.write_text(texte_parametres_fr(), encoding="utf-8")
    chemin_ts = RACINE / FICHIER_CLES
    chemin_ts.parent.mkdir(parents=True, exist_ok=True)
    chemin_ts.write_text(texte_cles_ts(), encoding="utf-8")
    squelette()  # les clés générées de fr entrent aussitôt dans les autres langues
    ecrits = ecrire_compile()
    print(f"i18n : parametres.yaml (fr), cles.gen.ts et {len(ecrits)} catalogues compilés dans {DOSSIER_COMPILE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
