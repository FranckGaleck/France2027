"""Contrôle des catalogues de traduction (ADR 0008, points 1, 2, 4 et 7).

Règles vérifiées :
- `content/i18n/langues.yaml` : schéma, une seule langue de référence (fr), un dossier par langue ;
- chaque catalogue (interface, parametres, textes/*, evenements/*) et chaque `entites.yaml` suit son schéma ;
- chaque message est analysé avec le sous-ensemble ICU du point 2 ; `other` dans tout `select` et `plural` ;
  catégories de pluriel `one` et `other` présentes ;
- parité avec fr : mêmes fichiers, mêmes clés, mêmes emplacements (nom et nature : nombre, choix, entité) ;
  les arguments dérivés `x_genre`, `x_nombre`, `x_elision` dépendent de la langue et sont hors parité ;
- `null` (à traduire) permis seulement dans une langue `en_cours` ; fr n'en a aucun ;
- fr : espaces insécables avant `: ; ! ?` et dans « » ;
- entités : mêmes identifiants par catégorie ; fr donne genre, nombre et elision à toute entité nommée ;
- fichiers générés à jour : `parametres.yaml` (fr) et `web/src/i18n/cles.gen.ts` (voir `make i18n`).

Usage : `python tools/check_i18n.py`. Aucun accès réseau.
"""

from __future__ import annotations

import sys
from pathlib import Path

import i18n_generer as gen
import i18n_syntaxe as syn
from registres import RACINE, Rapport, charger_schema


def _valider_schema(rapport: Rapport, validateur, donnees, nom: str) -> bool:
    erreurs = sorted(validateur.iter_errors(donnees), key=lambda e: list(e.path))
    for e in erreurs:
        chemin = ".".join(str(p) for p in e.path) or "(racine)"
        rapport.ajouter(f"{nom} : {chemin} : {e.message[:160]}")
    return not erreurs


def _lire(rapport: Rapport, chemin: Path, nom: str):
    try:
        return gen.lire_yaml(chemin)
    except Exception as exc:  # YAML invalide
        rapport.ajouter(f"{nom} : YAML illisible : {str(exc).splitlines()[0]}")
        return None


def _analyser(rapport: Rapport, nom: str, texte: str, langue: str):
    try:
        noeuds = syn.analyser(texte)
    except syn.ErreurSyntaxe as exc:
        rapport.ajouter(f"{nom} : {exc}")
        return None
    for e in syn.controler_message(noeuds, langue):
        rapport.ajouter(f"{nom} : {e}")
    if langue == "fr":
        for e in syn.controler_typographie_fr(noeuds):
            rapport.ajouter(f"{nom} : {e}")
    return noeuds


def _parite_emplacements(rapport: Rapport, nom: str, ref: dict[str, set[str]], autre: dict[str, set[str]]) -> None:
    manquants, en_trop = sorted(set(ref) - set(autre)), sorted(set(autre) - set(ref))
    if manquants:
        rapport.ajouter(f"{nom} : emplacements absents de la traduction : {', '.join(manquants)}")
    if en_trop:
        rapport.ajouter(f"{nom} : emplacements inconnus de fr : {', '.join(en_trop)}")
    for emplacement in sorted(set(ref) & set(autre)):
        natures = {syn.type_emplacement(u) for u in (ref[emplacement], autre[emplacement])}
        a, b = (ref[emplacement] - {"plain"}), (autre[emplacement] - {"plain"})
        if a and b and syn.type_emplacement(a) != syn.type_emplacement(b):
            rapport.ajouter(
                f"{nom} : emplacement « {emplacement} » de nature différente de fr ({', '.join(sorted(natures))})"
            )


def controler_messages(rapport: Rapport, racine: Path, langue: str, meta: dict, validateur) -> dict[str, dict]:
    """Contrôle les catalogues d'une langue ; retourne clé complète -> {"texte", "noeuds"}."""
    sortie: dict[str, dict] = {}
    for fichier, chemin in gen.fichiers_catalogue(racine, langue).items():
        nom_fichier = f"{langue}/{fichier}"
        donnees = _lire(rapport, chemin, nom_fichier)
        if donnees is None:
            continue
        if not _valider_schema(rapport, validateur, donnees, nom_fichier):
            continue
        pre = gen.prefixe(fichier)
        for cle, texte in gen.aplatir(donnees):
            complete = f"{pre}.{cle}" if pre else cle
            nom = f"{nom_fichier} : {complete}"
            if texte is None:
                if meta["etat"] != "en_cours":
                    rapport.ajouter(f"{nom} : null interdit dans une langue {meta['etat']} (à traduire)")
                sortie[complete] = {"texte": None, "noeuds": None, "fichier": fichier}
                continue
            sortie[complete] = {"texte": texte, "noeuds": _analyser(rapport, nom, texte, langue), "fichier": fichier}
    return sortie


def controler_entites(rapport: Rapport, racine: Path, langues: dict[str, dict], validateur) -> None:
    donnees: dict[str, dict] = {}
    for langue in langues:
        chemin = racine / gen.DOSSIER_I18N / langue / "entites.yaml"
        nom = f"{langue}/entites.yaml"
        if not chemin.exists():
            rapport.ajouter(f"{nom} : fichier absent")
            continue
        d = _lire(rapport, chemin, nom)
        if d is not None and _valider_schema(rapport, validateur, d, nom):
            donnees[langue] = d
    ref = donnees.get(gen.REFERENCE)
    if ref is None:
        return
    for categorie in gen.CATEGORIES_ENTITES:
        for ident, ent in (ref.get(categorie) or {}).items():
            if ent["nom"] is None:
                rapport.ajouter(f"fr/entites.yaml : {categorie}.{ident} : nom null interdit en fr")
            for champ in ("genre", "nombre", "elision"):
                if champ not in ent:
                    rapport.ajouter(f"fr/entites.yaml : {categorie}.{ident} : « {champ} » obligatoire en fr")
    for langue, d in donnees.items():
        if langue == gen.REFERENCE:
            continue
        for categorie in gen.CATEGORIES_ENTITES:
            ids_ref, ids = set(ref.get(categorie) or {}), set(d.get(categorie) or {})
            for ident in sorted(ids_ref - ids):
                rapport.ajouter(f"{langue}/entites.yaml : {categorie}.{ident} absent (présent en fr)")
            for ident in sorted(ids - ids_ref):
                rapport.ajouter(f"{langue}/entites.yaml : {categorie}.{ident} inconnu de fr")
            for ident, ent in (d.get(categorie) or {}).items():
                if ent["nom"] is None and langues[langue]["etat"] != "en_cours":
                    rapport.ajouter(
                        f"{langue}/entites.yaml : {categorie}.{ident} : null interdit dans une langue publiée"
                    )


def controler(racine: Path = RACINE) -> Rapport:
    rapport = Rapport()
    chemin_langues = racine / gen.DOSSIER_I18N / "langues.yaml"
    if not chemin_langues.exists():
        rapport.ajouter("content/i18n/langues.yaml : fichier absent")
        return rapport
    donnees = _lire(rapport, chemin_langues, "langues.yaml")
    if donnees is None or not _valider_schema(rapport, charger_schema("i18n-langues", racine), donnees, "langues.yaml"):
        return rapport
    langues = donnees["langues"]
    references = [k for k, v in langues.items() if v.get("reference")]
    if references != [gen.REFERENCE] or langues.get(gen.REFERENCE, {}).get("etat") != "publiee":
        rapport.ajouter("langues.yaml : fr doit être la seule langue de référence et être publiee")
        return rapport
    for langue in langues:
        if not (racine / gen.DOSSIER_I18N / langue).is_dir():
            rapport.ajouter(f"content/i18n/{langue} : dossier absent")
            return rapport
    validateur = charger_schema("i18n-catalogue", racine)
    messages = {
        langue: controler_messages(rapport, racine, langue, meta, validateur) for langue, meta in langues.items()
    }
    ref = messages[gen.REFERENCE]
    for langue in langues:
        if langue == gen.REFERENCE:
            continue
        autre = messages[langue]
        for cle in sorted(set(ref) - set(autre)):
            rapport.ajouter(f"{langue} : clé absente : {cle} (fichier {ref[cle]['fichier']} ; `make i18n-squelette`)")
        for cle in sorted(set(autre) - set(ref)):
            rapport.ajouter(f"{langue} : clé inconnue de fr : {cle}")
        for cle in sorted(set(ref) & set(autre)):
            a, b = ref[cle], autre[cle]
            if a["noeuds"] is not None and b["noeuds"] is not None:
                _parite_emplacements(
                    rapport, f"{langue} : {cle}", syn.emplacements(a["noeuds"]), syn.emplacements(b["noeuds"])
                )
    controler_entites(rapport, racine, langues, charger_schema("i18n-entites", racine))
    if rapport.ok:
        try:
            for perime in gen.fichiers_perimes(racine):
                rapport.ajouter(f"{perime} : périmé ; lancer `make i18n`")
        except Exception as exc:
            rapport.ajouter(f"génération impossible : {exc}")
    return rapport


def main() -> int:
    rapport = controler()
    for e in rapport.erreurs:
        print(f"i18n : {e}", file=sys.stderr)
    if rapport.ok:
        print("i18n : catalogues conformes")
    return 0 if rapport.ok else 1


if __name__ == "__main__":
    sys.exit(main())
