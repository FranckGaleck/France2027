"""Lecture et contrôle des registres de France2027 (paramètres, sources, épisodes, fiches).

Utilisé par check_params.py, check_sources.py, check_tracabilite.py et les tests.
Dépendances : pyyaml, jsonschema.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

RACINE = Path(__file__).resolve().parents[1]
STATUTS_FICHE_ACCEPTES = {"validee", "implementee", "validee-donnees"}
MOTIF_ANNOTATION = re.compile(r"""(?:#\[mecanisme\(\s*"([A-Z]+-\d{3})"\s*\)\]|#\s*mecanisme:\s*([A-Z]+-\d{3}))""")


@dataclass
class Rapport:
    erreurs: list[str] = field(default_factory=list)
    # Constats qui ne font pas échouer make check (par exemple un dossier de millésime en préparation).
    avertissements: list[str] = field(default_factory=list)

    def ajouter(self, message: str) -> None:
        self.erreurs.append(message)

    def avertir(self, message: str) -> None:
        self.avertissements.append(message)

    @property
    def ok(self) -> bool:
        return not self.erreurs


def charger_schema(nom: str, racine: Path = RACINE) -> Draft202012Validator:
    schema = json.loads((racine / "schemas" / f"{nom}.schema.json").read_text(encoding="utf-8"))
    return Draft202012Validator(schema)


def lire_yaml_liste(chemin: Path) -> list[dict]:
    contenu = yaml.safe_load(chemin.read_text(encoding="utf-8"))
    if contenu is None:
        return []
    if isinstance(contenu, dict):
        return [contenu]
    if isinstance(contenu, list):
        return contenu
    raise ValueError(f"{chemin} : attendu une liste ou un objet YAML")


def charger_sources(racine: Path = RACINE) -> dict[str, dict]:
    chemin = racine / "sources" / "registre.yaml"
    if not chemin.exists():
        return {}
    return {s["id"]: s for s in lire_yaml_liste(chemin) if isinstance(s, dict) and "id" in s}


def controler_sources(racine: Path = RACINE) -> Rapport:
    rapport = Rapport()
    chemin = racine / "sources" / "registre.yaml"
    if not chemin.exists():
        return rapport
    validateur = charger_schema("source", racine)
    vus: set[str] = set()
    for entree in lire_yaml_liste(chemin):
        ident = entree.get("id", "?")
        for err in validateur.iter_errors(entree):
            rapport.ajouter(f"source {ident} : {err.message}")
        if ident in vus:
            rapport.ajouter(f"source {ident} : identifiant en double")
        vus.add(ident)
        if entree.get("statut") == "verifiee" and not (entree.get("verifie_par") and entree.get("verifie_le")):
            rapport.ajouter(f"source {ident} : statut verifiee sans verifie_par ni verifie_le")
    return rapport


# Sous-dossiers de params/ lus ; même liste que pipeline/build/params.py (SOUS_DOSSIERS).
SOUS_DOSSIERS_PARAMETRES = ("registre", "jeu")


def charger_parametres(racine: Path = RACINE) -> list[tuple[Path, dict]]:
    """Paramètres de params/registre et params/jeu (comme pipeline/build/params.py)."""
    sortie = []
    for sous in SOUS_DOSSIERS_PARAMETRES:
        dossier = racine / "params" / sous
        if dossier.exists():
            for chemin in sorted(dossier.glob("*.yaml")):
                for entree in lire_yaml_liste(chemin):
                    sortie.append((chemin, entree))
    return sortie


def controler_dossiers_parametres(racine: Path = RACINE) -> Rapport:
    """Refuse un doublon entre dossiers, une entrée de params/jeu non `jeu`, une entrée `jeu` hors de params/jeu."""
    rapport = Rapport()
    vus: dict[str, str] = {}
    for chemin, p in charger_parametres(racine):
        ident = p.get("id", "?")
        dossier = chemin.parent.name
        if ident in vus and vus[ident] != dossier:
            rapport.ajouter(f"paramètre {ident} : présent dans params/{vus[ident]} et params/{dossier}")
        vus.setdefault(ident, dossier)
        nature = p.get("nature")
        if dossier == "jeu" and nature != "jeu":
            rapport.ajouter(f"paramètre {chemin.name}:{ident} : une entrée de params/jeu est de nature jeu")
        if dossier != "jeu" and nature == "jeu":
            rapport.ajouter(f"paramètre {chemin.name}:{ident} : une entrée de nature jeu vit dans params/jeu")
    return rapport


def controler_parametres(racine: Path = RACINE) -> Rapport:
    rapport = Rapport()
    validateur = charger_schema("parametre", racine)
    sources = charger_sources(racine)
    rapport.erreurs.extend(controler_dossiers_parametres(racine).erreurs)
    vus: set[str] = set()
    for chemin, p in charger_parametres(racine):
        ident = p.get("id", "?")
        lieu = f"{chemin.name}:{ident}"
        for err in validateur.iter_errors(p):
            rapport.ajouter(f"paramètre {lieu} : {err.message}")
        if ident in vus:
            rapport.ajouter(f"paramètre {lieu} : identifiant en double")
        vus.add(ident)
        try:
            if not (p["basse"] <= p["centrale"] <= p["haute"]):
                rapport.ajouter(f"paramètre {lieu} : il faut basse ≤ centrale ≤ haute")
        except (KeyError, TypeError):
            pass
        if p.get("nature") == "legal":
            controler_parametre_legal(p, lieu, rapport)
        controler_references_sources(p, lieu, sources, rapport)
    for message in controler_champs_etude([p for _, p in charger_parametres(racine)], charger_fiches(racine)):
        rapport.ajouter(message)
    registre = [p for chemin, p in charger_parametres(racine) if chemin.parent.name == "registre"]
    for message in controler_series(registre):
        rapport.ajouter(f"params/registre : {message}")
    millesimes = controler_millesimes(racine)
    rapport.erreurs.extend(millesimes.erreurs)
    rapport.avertissements.extend(millesimes.avertissements)
    return rapport


def controler_references_sources(p: dict, lieu: str, sources: dict[str, dict], rapport: Rapport) -> None:
    """Sources d'un paramètre : présentes au registre ; vérifiées et avec page si le statut est `source`."""
    refs = p.get("sources") or []
    if p.get("statut") == "source" and not refs:
        rapport.ajouter(f"paramètre {lieu} : statut source sans source")
    for ref in refs:
        src = sources.get(ref.get("id"))
        if src is None:
            rapport.ajouter(f"paramètre {lieu} : source {ref.get('id')} absente du registre")
        if p.get("statut") != "source":
            continue
        if src is not None and src.get("statut") != "verifiee":
            rapport.ajouter(f"paramètre {lieu} : source {ref.get('id')} non vérifiée")
        if not ref.get("page"):
            rapport.ajouter(f"paramètre {lieu} : page ou tableau manquant pour {ref.get('id')}")


# --- Champs d'étude (ADR 0003-A4b, point 23 ; A6, point 2) ---

STATUTS_FICHE_IMPLEMENTEE = {"implementee", "validee-donnees"}
CHAMPS_ETUDE = ("question_etude", "exclusion_etude", "localisation_c2")


def controler_champs_etude(parametres: list[dict], fiches: dict[str, dict]) -> list[str]:
    """Champs d'étude réservés aux paramètres de P ; `question_etude` et `exclusion_etude` s'excluent ; tout
    paramètre de P lu par un mécanisme implémenté (fiche `implementee` ou `validee-donnees`) porte exactement un
    des deux (contrôle 1 du point 2 d'A6). Les autres paramètres de P peuvent les porter à l'avance."""
    erreurs = []
    lus = {
        (ident, pid)
        for ident, f in fiches.items()
        if f.get("statut") in STATUTS_FICHE_IMPLEMENTEE
        for pid in f.get("parametres") or []
    }
    lus_par: dict[str, list[str]] = {}
    for ident, pid in sorted(lus):
        lus_par.setdefault(pid, []).append(ident)
    for p in parametres:
        pid = p.get("id", "?")
        dans_p_ = p.get("nature", "monde") == "monde" and p.get("distribution") != "fixe"
        for champ in CHAMPS_ETUDE:
            if champ in p and not dans_p_:
                erreurs.append(f"paramètre {pid} : {champ} réservé aux paramètres de P (monde, non fixe)")
        if "question_etude" in p and "exclusion_etude" in p:
            erreurs.append(f"paramètre {pid} : question_etude et exclusion_etude s'excluent")
        if dans_p_ and pid in lus_par and ("question_etude" in p) == ("exclusion_etude" in p):
            erreurs.append(
                f"paramètre {pid} : lu par {', '.join(lus_par[pid])} (implémenté) ; il porte exactement un champ "
                "parmi question_etude et exclusion_etude"
            )
    return erreurs


# --- Séries de longueur variable (ADR 0005-A1, point 2) ---

JETON_SERIE = "<k>"


def motif_serie(modele: str) -> re.Pattern[str]:
    """Identifiants d'une série : le modèle où <k> est un entier k ≥ 1 écrit sans zéro en tête."""
    avant, apres = modele.split(JETON_SERIE, 1)
    return re.compile(re.escape(avant) + r"([1-9][0-9]*)" + re.escape(apres))


def famille_serie(modele: str) -> str:
    """Partie du modèle avant <k> (`fiscal.ir.bareme.tranche_` pour les seuils et les taux du barème)."""
    return modele.split(JETON_SERIE, 1)[0]


def controler_series(entrees: list[dict]) -> list[str]:
    """Contrôles 1 à 3 des séries d'un ensemble de paramètres (registre ou dossier de millésime).

    1. une série est contiguë à partir de 1, sans trou ni doublon ;
    2. les séries d'une même famille ont la même longueur ;
    3. un modèle n'est porté que par des identifiants qui lui correspondent, et un identifiant qui correspond au
       modèle d'une série déclarée porte `serie`.
    Le champ est réservé aux paramètres légaux."""
    erreurs: list[str] = []
    rangs: dict[str, list[int]] = {}
    for p in entrees:
        modele = p.get("serie")
        if modele is None:
            continue
        ident = p.get("id", "?")
        if not isinstance(modele, str) or modele.count(JETON_SERIE) != 1:
            erreurs.append(f"{ident} : le modèle de série {modele!r} doit contenir une fois {JETON_SERIE}")
            continue
        if p.get("nature") != "legal":
            erreurs.append(f"{ident} : serie réservée aux paramètres légaux")
        m = motif_serie(modele).fullmatch(ident)
        if m is None:
            erreurs.append(f"{ident} : ne correspond pas au modèle de série {modele}")
            continue
        rangs.setdefault(modele, []).append(int(m.group(1)))
    for modele, ks in sorted(rangs.items()):
        if sorted(ks) != list(range(1, len(ks) + 1)):
            erreurs.append(f"série {modele} : rangs {sorted(ks)}, attendu 1 à n sans trou ni doublon")
    longueurs: dict[str, dict[str, int]] = {}
    for modele, ks in rangs.items():
        longueurs.setdefault(famille_serie(modele), {})[modele] = len(ks)
    for famille, par_modele in sorted(longueurs.items()):
        if len(set(par_modele.values())) > 1:
            detail = ", ".join(f"{m} : {n}" for m, n in sorted(par_modele.items()))
            erreurs.append(f"famille de séries {famille}<k> : longueurs différentes ({detail})")
    motifs = {modele: motif_serie(modele) for modele in rangs}
    for p in entrees:
        if p.get("serie") is not None:
            continue
        for modele, motif in sorted(motifs.items()):
            if motif.fullmatch(p.get("id", "")):
                erreurs.append(f"{p.get('id')} : correspond au modèle de série {modele} sans porter serie")
    return erreurs


def ensemble_legal(entrees: list[dict]) -> tuple[set[str], set[str]]:
    """(identifiants hors séries, modèles de séries) des paramètres légaux d'un ensemble."""
    legaux = [p for p in entrees if p.get("nature") == "legal"]
    return {p.get("id") for p in legaux if not p.get("serie")}, {p["serie"] for p in legaux if p.get("serie")}


# --- Paramètres d'un autre millésime : params/millesimes/<a>/ (ADR 0005, point 2 ; amendement A1, point 2) ---


def dossiers_millesimes(racine: Path = RACINE) -> list[Path]:
    dossier = racine / "params" / "millesimes"
    return sorted(d for d in dossier.iterdir() if d.is_dir()) if dossier.exists() else []


def paquet_validation(racine: Path, millesime: str) -> Path:
    return racine / "validation" / "paquets" / millesime / "params.json"


def controler_millesimes(racine: Path = RACINE) -> Rapport:
    """Règles 1 à 4 d'un dossier `params/millesimes/<a>/` (unicité par paquet, non sur tout params/).

    Règle 3 (A1) : identifiants légaux hors séries et modèles de séries égaux à ceux du registre ; longueur d'une
    famille libre. Un identifiant en plus est toujours refusé. Un identifiant manquant est refusé dès que le paquet
    `validation/paquets/<a>/params.json` existe ; avant, le dossier est en préparation : avertissement seulement
    (le constructeur `params_millesimes` refuse de construire un paquet incomplet)."""
    rapport = Rapport()
    dossiers = dossiers_millesimes(racine)
    if not dossiers:
        return rapport
    validateur = charger_schema("parametre", racine)
    sources = charger_sources(racine)
    registre = [p for chemin, p in charger_parametres(racine) if chemin.parent.name == "registre"]
    hors_reg, modeles_reg = ensemble_legal(registre)
    for dossier in dossiers:
        nom = dossier.name
        if not re.fullmatch(r"(19|20)[0-9]{2}", nom):
            rapport.ajouter(f"params/millesimes/{nom} : le nom du dossier est une année")
            continue
        entrees, vus = [], set()
        for chemin in sorted(dossier.glob("*.yaml")):
            for p in lire_yaml_liste(chemin):
                ident = p.get("id", "?")
                lieu = f"millesimes/{nom}/{chemin.name}:{ident}"
                for err in validateur.iter_errors(p):
                    rapport.ajouter(f"paramètre {lieu} : {err.message}")
                if p.get("nature") != "legal":
                    rapport.ajouter(f"paramètre {lieu} : un dossier de millésime ne contient que des paramètres légaux")
                controler_parametre_legal(p, lieu, rapport)
                if p.get("millesime") != int(nom):
                    rapport.ajouter(f"paramètre {lieu} : millesime {p.get('millesime')} ≠ dossier {nom}")
                if ident in vus:
                    rapport.ajouter(f"paramètre {lieu} : identifiant en double dans le dossier")
                vus.add(ident)
                controler_references_sources(p, lieu, sources, rapport)
                entrees.append(p)
        for message in controler_series(entrees):
            rapport.ajouter(f"params/millesimes/{nom} : {message}")
        hors, modeles = ensemble_legal(entrees)
        for ident in sorted(hors - hors_reg):
            rapport.ajouter(f"params/millesimes/{nom} : {ident} absent des paramètres légaux du registre (hors séries)")
        for modele in sorted(modeles - modeles_reg):
            rapport.ajouter(f"params/millesimes/{nom} : série {modele} non déclarée au registre")
        manquants = sorted(hors_reg - hors) + sorted(modeles_reg - modeles)
        if manquants:
            message = (
                f"params/millesimes/{nom} : {len(manquants)} identifiant(s) ou série(s) légaux du registre absents "
                f"(par exemple {', '.join(manquants[:3])})"
            )
            if paquet_validation(racine, nom).exists():
                rapport.ajouter(message + " ; le paquet de validation existe, le dossier doit être complet")
            else:
                rapport.avertir(message + " ; dossier en préparation, paquet non construit")
    return rapport


def controler_parametre_legal(p: dict, lieu: str, rapport: Rapport) -> None:
    """Un paramètre légal (ADR 0003) est une valeur certaine, datée, tirée d'un texte."""
    if p.get("distribution") != "fixe":
        rapport.ajouter(f"paramètre {lieu} : un paramètre légal a la distribution fixe")
    if not (p.get("basse") == p.get("centrale") == p.get("haute")):
        rapport.ajouter(f"paramètre {lieu} : un paramètre légal a basse = centrale = haute")
    if p.get("millesime") is None and p.get("date_effet") is None:
        rapport.ajouter(f"paramètre {lieu} : un paramètre légal porte un millesime ou une date_effet")
    if p.get("statut") == "hypothese_de_jeu":
        rapport.ajouter(f"paramètre {lieu} : un paramètre légal ne peut pas être une hypothèse de jeu")


def jalon_courant(racine: Path = RACINE) -> int:
    """Jalon en cours, tenu par le manager dans validation/jalon_courant.yaml (0 si absent)."""
    chemin = racine / "validation" / "jalon_courant.yaml"
    if not chemin.exists():
        return 0
    contenu = yaml.safe_load(chemin.read_text(encoding="utf-8")) or {}
    return int(contenu.get("jalon_courant", 0))


def controler_jalon_courant(racine: Path = RACINE) -> Rapport:
    """`livraisons` : liste de références `J<n>-<bloc>` (vide par défaut)."""
    rapport = Rapport()
    chemin = racine / "validation" / "jalon_courant.yaml"
    if not chemin.exists():
        return rapport
    contenu = yaml.safe_load(chemin.read_text(encoding="utf-8")) or {}
    liv = contenu.get("livraisons", [])
    if not isinstance(liv, list):
        rapport.ajouter("jalon_courant.yaml : livraisons doit être une liste")
        return rapport
    for ref in liv:
        if not isinstance(ref, str) or not re.fullmatch(r"J[0-9]+-[A-Za-z0-9-]+", ref):
            rapport.ajouter(f"jalon_courant.yaml : livraison {ref!r} ne respecte pas J<n>-<bloc>")
    return rapport


def id_reference(ref: str | dict) -> str | None:
    return ref if isinstance(ref, str) else ref.get("id")


def cle_tableau(ref: str | dict) -> tuple[str | None, str | None, str | None]:
    """Identifie un tableau précis d'une source : (id, page, tableau)."""
    if isinstance(ref, str):
        return (ref, None, None)
    return (ref.get("id"), ref.get("page"), ref.get("tableau"))


def episode_strict(ep: dict, courant: int) -> bool:
    """Épisode de calibrage à cible extraite d'un jalon atteint : il doit être gelé et non circulaire."""
    cible = ep.get("cible") or {}
    return ep.get("usage") == "calibrage" and cible.get("statut") == "extraite" and ep.get("jalon", 99) <= courant


def controler_episode_strict(ep: dict, ident: str, sources: dict[str, dict], rapport: Rapport) -> None:
    for champ in ("definition", "millesime", "gele_le"):
        if not ep.get(champ):
            rapport.ajouter(f"épisode {ident} : champ {champ} obligatoire pour un calibrage à cible extraite")
    marges = ep.get("marges_calage") or []
    temoins = ep.get("temoins") or []
    if not marges:
        rapport.ajouter(f"épisode {ident} : marges_calage obligatoires pour un calibrage à cible extraite")
    if not temoins:
        rapport.ajouter(f"épisode {ident} : au moins un témoin hors calage est obligatoire")
    if not ep.get("sources"):
        rapport.ajouter(f"épisode {ident} : source de la cible obligatoire")
    refs = [("cible", r) for r in ep.get("sources") or []]
    refs += [(f"marge {m.get('id')}", m.get("source")) for m in marges]
    refs += [(f"témoin {t.get('id')}", t.get("source")) for t in temoins]
    for role, ref in refs:
        if ref is None:
            continue
        if isinstance(ref, str) or not (ref.get("page") or ref.get("tableau")):
            rapport.ajouter(f"épisode {ident} : {role} : page ou tableau manquant pour {id_reference(ref)}")
        src = sources.get(id_reference(ref))
        if src is not None and src.get("statut") != "verifiee":
            rapport.ajouter(f"épisode {ident} : {role} : source {id_reference(ref)} non vérifiée")
    # Pas de validation circulaire (ADR 0002, décision 3).
    tableaux_cible = {cle_tableau(r) for r in ep.get("sources") or []}
    tableaux_marges = {cle_tableau(m["source"]) for m in marges if m.get("source")}
    for m in marges:
        if m.get("source") and cle_tableau(m["source"]) in tableaux_cible:
            rapport.ajouter(f"épisode {ident} : marge {m.get('id')} calée sur le tableau de la cible")
    ids_marges = {m.get("id") for m in marges}
    for t in temoins:
        if t.get("id") in ids_marges:
            rapport.ajouter(f"épisode {ident} : témoin {t.get('id')} figure aussi dans les marges")
        if t.get("source") and cle_tableau(t["source"]) in tableaux_marges:
            rapport.ajouter(f"épisode {ident} : témoin {t.get('id')} pris dans un tableau de calage")


def controler_episodes(racine: Path = RACINE) -> Rapport:
    rapport = Rapport()
    dossier = racine / "validation" / "episodes"
    if not dossier.exists():
        return rapport
    validateur = charger_schema("episode", racine)
    sources = charger_sources(racine)
    courant = jalon_courant(racine)
    rapport.erreurs.extend(controler_jalon_courant(racine).erreurs)
    for chemin in sorted(dossier.glob("*.yaml")):
        for ep in lire_yaml_liste(chemin):
            ident = ep.get("id", chemin.stem)
            erreurs_schema = list(validateur.iter_errors(ep))
            for err in erreurs_schema:
                rapport.ajouter(f"épisode {ident} : {err.message}")
            if erreurs_schema:
                continue
            cible = ep.get("cible") or {}
            if cible.get("statut") == "extraite":
                if "basse" not in cible or "haute" not in cible:
                    rapport.ajouter(f"épisode {ident} : cible extraite sans basse et haute")
                elif cible["basse"] > cible["haute"]:
                    rapport.ajouter(f"épisode {ident} : basse > haute")
            references = list(ep.get("sources") or [])
            references += [m["source"] for m in ep.get("marges_calage") or []]
            references += [t["source"] for t in ep.get("temoins") or []]
            for ref in references:
                if id_reference(ref) not in sources:
                    rapport.ajouter(f"épisode {ident} : source {id_reference(ref)} absente du registre")
            for t in ep.get("temoins") or []:
                tc = t.get("cible") or {}
                if "basse" in tc and "haute" in tc and tc["basse"] > tc["haute"]:
                    rapport.ajouter(f"épisode {ident} : témoin {t.get('id')} : basse > haute")
            if episode_strict(ep, courant):
                controler_episode_strict(ep, ident, sources, rapport)
    return rapport


def lire_fiche(chemin: Path) -> dict:
    texte = chemin.read_text(encoding="utf-8")
    if not texte.startswith("---"):
        return {}
    morceaux = texte.split("---", 2)
    if len(morceaux) < 3:
        return {}
    return yaml.safe_load(morceaux[1]) or {}


def charger_fiches(racine: Path = RACINE) -> dict[str, dict]:
    dossier = racine / "docs" / "mecanismes"
    if not dossier.exists():
        return {}
    fiches = {}
    for chemin in sorted(dossier.glob("*.md")):
        if chemin.name.startswith("_"):
            continue
        fm = lire_fiche(chemin)
        fiches[fm.get("id", chemin.stem)] = fm
    return fiches


DOSSIERS_CODE = ("engine", "pipeline", "calibrage", "validation", "playtest", "web/src")
EXTENSIONS_CODE = {".rs", ".py", ".ts", ".tsx"}
# Dossiers générés ou tiers : jamais parcourus (compilation Rust, dépendances npm, environnements Python).
DOSSIERS_EXCLUS = {"target", "node_modules", ".venv", "__pycache__", "pkg"}


def annotations(racine: Path = RACINE) -> dict[str, list[Path]]:
    trouvees: dict[str, list[Path]] = {}
    for nom in DOSSIERS_CODE:
        dossier = racine / nom
        if not dossier.exists():
            continue
        for chemin in dossier.rglob("*"):
            if chemin.suffix not in EXTENSIONS_CODE or not chemin.is_file():
                continue
            if DOSSIERS_EXCLUS.intersection(chemin.relative_to(racine).parts):
                continue
            for m in MOTIF_ANNOTATION.finditer(chemin.read_text(encoding="utf-8", errors="ignore")):
                trouvees.setdefault(m.group(1) or m.group(2), []).append(chemin)
    return trouvees


def controler_tracabilite(racine: Path = RACINE) -> Rapport:
    rapport = Rapport()
    fiches = charger_fiches(racine)
    ids_parametres = {p.get("id") for _, p in charger_parametres(racine)}
    for ident, chemins in sorted(annotations(racine).items()):
        fiche = fiches.get(ident)
        if fiche is None:
            rapport.ajouter(f"mécanisme {ident} codé sans fiche ({chemins[0]})")
        elif fiche.get("statut") not in STATUTS_FICHE_ACCEPTES:
            rapport.ajouter(f"mécanisme {ident} codé alors que sa fiche est au statut {fiche.get('statut')}")
    codes = annotations(racine)
    for ident, fiche in sorted(fiches.items()):
        if fiche.get("statut") in {"implementee", "validee-donnees"} and ident not in codes:
            rapport.ajouter(f"fiche {ident} marquée {fiche.get('statut')} sans code annoté")
        if fiche.get("statut") in STATUTS_FICHE_ACCEPTES:
            for param in fiche.get("parametres") or []:
                if param not in ids_parametres:
                    rapport.ajouter(f"fiche {ident} : paramètre {param} absent du registre")
    return rapport


# --- Contraintes entre paramètres tirés : params/ecoles/contraintes.yaml (ADR 0003-A6, point 1) ---

RELATIONS_CONTRAINTES = {"superieur_ou_egal"}
ACCEPTATION_MIN = 0.5


def dans_p(p: dict) -> bool:
    """Paramètre de P : nature monde (défaut) et distribution non fixe."""
    return p.get("nature", "monde") == "monde" and p.get("distribution") != "fixe"


def charger_contraintes(racine: Path = RACINE) -> list[dict]:
    chemin = racine / "params" / "ecoles" / "contraintes.yaml"
    return lire_yaml_liste(chemin) if chemin.exists() else []


def _points_de_rupture(*lois: dict) -> list[float]:
    return sorted({float(x) for loi in lois for x in (loi["basse"], loi["centrale"], loi["haute"])})


def densite(loi: dict, x: float) -> float:
    """Densité de la loi marginale d'un paramètre de P (triangulaire ou uniforme sur [basse, haute])."""
    a, c, b = float(loi["basse"]), float(loi["centrale"]), float(loi["haute"])
    if not a <= x <= b or b <= a:
        return 0.0
    if loi["distribution"] == "uniforme":
        return 1.0 / (b - a)
    if loi["distribution"] == "triangulaire":
        if x < c:
            return 2.0 * (x - a) / ((b - a) * (c - a))
        if x > c:
            return 2.0 * (b - x) / ((b - a) * (b - c))
        return 2.0 / (b - a)
    raise ValueError(f"loi {loi['distribution']} non prise en charge par la quadrature (amendement requis)")


def repartition(loi: dict, x: float) -> float:
    """Fonction de répartition de la même loi."""
    a, c, b = float(loi["basse"]), float(loi["centrale"]), float(loi["haute"])
    if x <= a:
        return 0.0
    if x >= b:
        return 1.0
    if loi["distribution"] == "uniforme":
        return (x - a) / (b - a)
    if loi["distribution"] == "triangulaire":
        if x <= c:
            return (x - a) ** 2 / ((b - a) * (c - a))
        return 1.0 - (b - x) ** 2 / ((b - a) * (b - c))
    raise ValueError(f"loi {loi['distribution']} non prise en charge par la quadrature (amendement requis)")


def probabilite_superieur(loi_a: dict, loi_b: dict) -> float:
    """P(θ_a ≥ θ_b) pour deux lois indépendantes (C = I) : ∫ f_b(y) (1 − F_a(y)) dy.

    Quadrature déterministe : Simpson composite sur chaque intervalle entre les points de rupture des deux lois.
    L'intégrande y est un polynôme de degré ≤ 3 (lois triangulaires ou uniformes) : Simpson y est exact."""
    total = 0.0
    bornes = _points_de_rupture(loi_a, loi_b)
    for g, d in zip(bornes, bornes[1:], strict=False):
        if d <= g:
            continue
        n = 8
        h = (d - g) / n
        s = 0.0
        for i in range(n + 1):
            y = g + i * h
            poids = 1 if i in (0, n) else (4 if i % 2 else 2)
            # Valeur à l'intérieur de l'intervalle : évite l'ambiguïté de la densité aux points de rupture.
            yy = min(max(y, g + 1e-12 * (d - g)), d - 1e-12 * (d - g))
            s += poids * densite(loi_b, yy) * (1.0 - repartition(loi_a, yy))
        total += s * h / 3.0
    return total


def probabilite_acceptation(contraintes: list[dict], lois: dict[str, dict]) -> float:
    """Probabilité que toutes les contraintes tiennent sous les lois marginales indépendantes (C = I).

    Contraintes sans paramètre commun : produit des probabilités. Un paramètre partagé entre deux contraintes
    demande une intégration jointe, non écrite au J1 (une seule contrainte) : ValueError."""
    vus: set[str] = set()
    produit = 1.0
    for c in contraintes:
        if {c["a"], c["b"]} & vus:
            raise ValueError("contraintes qui partagent un paramètre : quadrature jointe à écrire (amendement)")
        vus |= {c["a"], c["b"]}
        produit *= probabilite_superieur(lois[c["a"]], lois[c["b"]])
    return produit


def controler_contraintes(racine: Path = RACINE) -> Rapport:
    """Contrôles de params/ecoles/contraintes.yaml (ADR 0003-A6, point 1)."""
    rapport = Rapport()
    contraintes = charger_contraintes(racine)
    if not contraintes:
        return rapport
    validateur = charger_schema("contraintes", racine)
    sources = charger_sources(racine)
    params = {p.get("id"): p for _, p in charger_parametres(racine)}
    fiches = charger_fiches(racine)
    vus: set[str] = set()
    valides = []
    for c in contraintes:
        ident = c.get("id", "?")
        lieu = f"contrainte {ident}"
        erreurs_schema = list(validateur.iter_errors(c))
        for err in erreurs_schema:
            rapport.ajouter(f"{lieu} : {err.message}")
        if erreurs_schema:
            continue
        if ident in vus:
            rapport.ajouter(f"{lieu} : identifiant en double")
        vus.add(ident)
        if c["a"] == c["b"]:
            rapport.ajouter(f"{lieu} : a et b identiques")
            continue
        if c["relation"] not in RELATIONS_CONTRAINTES:
            rapport.ajouter(f"{lieu} : relation {c['relation']} inconnue")
            continue
        manque = False
        for cote in ("a", "b"):
            p = params.get(c[cote])
            if p is None or not dans_p(p):
                rapport.ajouter(f"{lieu} : {c[cote]} n'est pas un paramètre de P (nature monde, distribution non fixe)")
                manque = True
        if manque:
            continue
        pa, pb = params[c["a"]], params[c["b"]]
        if pa.get("unite") != pb.get("unite"):
            rapport.ajouter(f"{lieu} : unités différentes ({pa.get('unite')} et {pb.get('unite')})")
        if not pa["centrale"] >= pb["centrale"]:
            rapport.ajouter(f"{lieu} : les centrales violent la contrainte ({pa['centrale']} < {pb['centrale']})")
        fiche = fiches.get(c["fiche"])
        if fiche is None:
            rapport.ajouter(f"{lieu} : fiche {c['fiche']} absente")
        elif not {c["a"], c["b"]} <= set(fiche.get("parametres") or []):
            rapport.ajouter(f"{lieu} : la fiche {c['fiche']} ne liste pas {c['a']} et {c['b']}")
        controler_references_sources(c, lieu, sources, rapport)
        valides.append(c)
    if valides and rapport.ok:
        try:
            p_acc = probabilite_acceptation(valides, params)
        except ValueError as exc:
            rapport.ajouter(f"contraintes : {exc}")
        else:
            if p_acc < ACCEPTATION_MIN:
                rapport.ajouter(
                    f"contraintes : probabilité d'acceptation {p_acc:.4f} < {ACCEPTATION_MIN} sous les lois marginales"
                )
    return rapport
