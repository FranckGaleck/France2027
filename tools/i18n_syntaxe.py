"""Sous-ensemble de ICU MessageFormat des catalogues de traduction (ADR 0008, point 2).

Formes permises : `{x}`, `{x, plural, one {…} other {…}}` (avec `#`), `{x, select, a {…} other {…}}`,
`{x, forme, f}` et les balises `<em>`, `<strong>`. Rien d'autre. Ce module sert à `check_i18n.py` (contrôle),
à `i18n_generer.py` (compilation, pseudo-langue) et à leurs tests ; il n'a aucune dépendance au réseau.
"""

from __future__ import annotations

import re

FORMES = ("nom", "defini", "de", "a", "lieu")
BALISES = ("em", "strong")
CATEGORIES_PLURIEL = {"fr": ("one", "many", "other"), "en": ("one", "other")}
CATEGORIES_OBLIGATOIRES = ("one", "other")
SUFFIXES_DERIVES = ("_genre", "_nombre", "_elision")
NOM_ARGUMENT = re.compile(r"[a-z][a-z0-9_]*\Z")
NOM_BRANCHE = re.compile(r"[a-z][a-z0-9_]*\Z")


class ErreurSyntaxe(ValueError):
    pass


# Nœuds : ("texte", str) ("arg", nom) ("diese",) ("plural", nom, {cat: nœuds}) ("select", nom, {clé: nœuds})
# ("forme", nom, forme) ("balise", nom, nœuds)
Noeud = tuple


class _Analyseur:
    def __init__(self, texte: str) -> None:
        self.t = texte
        self.i = 0

    def erreur(self, msg: str) -> ErreurSyntaxe:
        return ErreurSyntaxe(f"{msg} (position {self.i})")

    def message(self, *, dans_plural: bool, balise: str | None, branche: bool) -> list[Noeud]:
        """Lit jusqu'à la fin du texte, ou jusqu'à `}` (branche) ou `</balise>`."""
        sortie: list[Noeud] = []
        tampon: list[str] = []

        def vider() -> None:
            if tampon:
                sortie.append(("texte", "".join(tampon)))
                tampon.clear()

        while self.i < len(self.t):
            c = self.t[self.i]
            if c == "}":
                if branche:
                    vider()
                    return sortie
                raise self.erreur("« } » sans « { » ouvrant")
            if c == "{":
                vider()
                self.i += 1
                sortie.append(self.argument(dans_plural))
            elif c == "<":
                if self.t.startswith("</", self.i):
                    m = re.compile(r"</([a-z]+)>").match(self.t, self.i)
                    if not m or m.group(1) != balise:
                        raise self.erreur("balise fermante inattendue")
                    vider()
                    self.i = m.end()
                    return sortie
                m = re.compile(r"<([a-z]+)>").match(self.t, self.i)
                if not m or m.group(1) not in BALISES:
                    raise self.erreur(f"seules les balises {', '.join(BALISES)} sont permises")
                vider()
                self.i = m.end()
                interieur = self.message(dans_plural=dans_plural, balise=m.group(1), branche=False)
                sortie.append(("balise", m.group(1), interieur))
            elif c == "#" and dans_plural:
                vider()
                sortie.append(("diese",))
                self.i += 1
            else:
                tampon.append(c)
                self.i += 1
        vider()
        if branche:
            raise self.erreur("« { » non fermé")
        if balise is not None:
            raise self.erreur(f"balise <{balise}> non fermée")
        return sortie

    def ignorer_espaces(self) -> None:
        while self.i < len(self.t) and self.t[self.i] in " \t\n":
            self.i += 1

    def mot(self, motif: re.Pattern[str], quoi: str) -> str:
        self.ignorer_espaces()
        m = motif.match(self.t, self.i)
        if not m:
            raise self.erreur(f"{quoi} attendu")
        self.i = m.end()
        return m.group(0)

    def argument(self, dans_plural: bool) -> Noeud:
        mot = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
        nom = self.mot(mot, "nom d'emplacement")
        if not NOM_ARGUMENT.match(nom):
            raise self.erreur(f"emplacement « {nom} » : minuscules, chiffres et _ seulement")
        self.ignorer_espaces()
        if self.t.startswith("}", self.i):
            self.i += 1
            return ("arg", nom)
        if not self.t.startswith(",", self.i):
            raise self.erreur("« , » ou « } » attendu")
        self.i += 1
        type_ = self.mot(mot, "type d'emplacement")
        if type_ not in ("plural", "select", "forme"):
            raise self.erreur(f"type « {type_} » interdit (permis : plural, select, forme ; le format dépend du type)")
        self.ignorer_espaces()
        if not self.t.startswith(",", self.i):
            raise self.erreur("« , » attendu")
        self.i += 1
        if type_ == "forme":
            forme = self.mot(mot, "forme")
            if forme not in FORMES:
                raise self.erreur(f"forme « {forme} » inconnue (permis : {', '.join(FORMES)})")
            self.ignorer_espaces()
            if not self.t.startswith("}", self.i):
                raise self.erreur("« } » attendu après la forme")
            self.i += 1
            return ("forme", nom, forme)
        branches: dict[str, list[Noeud]] = {}
        while True:
            self.ignorer_espaces()
            if self.t.startswith("}", self.i):
                self.i += 1
                break
            cle = self.mot(mot, "clé de branche")
            if not NOM_BRANCHE.match(cle):
                raise self.erreur(f"branche « {cle} » invalide")
            if cle in branches:
                raise self.erreur(f"branche « {cle} » en double")
            self.ignorer_espaces()
            if not self.t.startswith("{", self.i):
                raise self.erreur("« { » attendu après la clé de branche")
            self.i += 1
            branches[cle] = self.message(dans_plural=(type_ == "plural") or dans_plural, balise=None, branche=True)
            self.i += 1  # le « } » fermant de la branche
        if not branches:
            raise self.erreur(f"{type_} sans branche")
        return (type_, nom, branches)


def analyser(texte: str) -> list[Noeud]:
    """Analyse un message ; lève ErreurSyntaxe. Voir les formes permises en tête de module."""
    a = _Analyseur(texte)
    noeuds = a.message(dans_plural=False, balise=None, branche=False)
    if a.i != len(texte):
        raise a.erreur("texte restant")
    return noeuds


def parcourir(noeuds: list[Noeud]):
    """Tous les nœuds, en profondeur."""
    for n in noeuds:
        yield n
        if n[0] in ("plural", "select"):
            for b in n[2].values():
                yield from parcourir(b)
        elif n[0] == "balise":
            yield from parcourir(n[2])


def est_derive(nom: str) -> bool:
    return nom.endswith(SUFFIXES_DERIVES)


def emplacements(noeuds: list[Noeud]) -> dict[str, set[str]]:
    """Emplacements du message : nom -> usages parmi plain, plural, select, forme.

    Les arguments dérivés (`x_genre`, `x_nombre`, `x_elision`, point 4.3) dépendent de la grammaire de la langue :
    ils sont fournis à l'exécution et omis ici."""
    sortie: dict[str, set[str]] = {}
    for n in parcourir(noeuds):
        genre, nom = n[0], n[1] if len(n) > 1 else None
        if genre in ("arg", "plural", "select", "forme") and nom is not None and not est_derive(nom):
            sortie.setdefault(nom, set()).add("plain" if genre == "arg" else genre)
    return sortie


def type_emplacement(usages: set[str]) -> str:
    """Type TypeScript de l'emplacement : forme (entité) > plural (nombre) > select (énumération) > valeur."""
    for u, t in (("forme", "entite"), ("plural", "nombre"), ("select", "choix")):
        if u in usages:
            return t
    return "valeur"


def controler_message(noeuds: list[Noeud], langue: str) -> list[str]:
    """Erreurs de structure : `other` dans tout select et plural, catégories de pluriel, `#` hors pluriel."""
    erreurs = []
    for n in parcourir(noeuds):
        if n[0] == "select" and "other" not in n[2]:
            erreurs.append(f"select sur « {n[1]} » sans branche other")
        if n[0] == "plural":
            permises = CATEGORIES_PLURIEL.get(langue, ("one", "other"))
            for obligatoire in CATEGORIES_OBLIGATOIRES:
                if obligatoire not in n[2]:
                    erreurs.append(f"plural sur « {n[1]} » : catégorie « {obligatoire} » manquante")
            for cat in n[2]:
                if cat not in permises:
                    erreurs.append(f"plural sur « {n[1]} » : catégorie « {cat} » inconnue en {langue}")
    return erreurs


# --- Typographie française (point 2.4) -------------------------------------------------------------

ESPACES_INSECABLES = "  "


def controler_typographie_fr(noeuds: list[Noeud]) -> list[str]:
    """Une espace ordinaire avant `: ; ! ?` ou à l'intérieur de `« »` : erreur (le texte `fr` porte l'insécable)."""
    erreurs = []
    for n in parcourir(noeuds):
        if n[0] != "texte":
            continue
        t = n[1]
        if re.search(r" [:;!?]", t):
            erreurs.append(f"espace ordinaire avant une ponctuation double dans « {t.strip()[:40]} »")
        if re.search(r"« | »", t):
            erreurs.append(f"espace ordinaire dans des guillemets français dans « {t.strip()[:40]} »")
    return erreurs


def typographie_fr(texte: str) -> str:
    """Remplace les espaces ordinaires fautives par des insécables (utilisé pour les libellés générés du registre)."""
    texte = re.sub(r" ([:])", " \\1", texte)
    texte = re.sub(r" ([;!?])", " \\1", texte)
    texte = texte.replace("« ", "« ").replace(" »", " »")
    return texte


# --- Pluriel (copie de contrôle de web/src/i18n/pluriel.ts, point 2.2) -------------------------------


def categorie_pluriel(langue: str, n: float) -> str:
    """Catégorie CLDR retenue par le projet. `fr` : one si la partie entière vaut 0 ou 1 (donc |n| < 2) ;
    many pour les millions exacts ; other sinon. `en` : one pour exactement 1."""
    if langue == "fr":
        a = abs(n)
        if int(a) in (0, 1):
            return "one"
        if a == int(a) and a % 1_000_000 == 0:
            return "many"
        return "other"
    if langue == "en":
        return "one" if n == 1 else "other"
    raise ValueError(f"langue sans règle de pluriel : {langue}")


# --- Pseudo-langue xx (point 7.4) ---------------------------------------------------------------

_ACCENTS = str.maketrans("aeiouyAEIOUYcCnN", "àéîõüýÀÉÎÕÜÝçÇñÑ")


def pseudo(noeuds: list[Noeud]) -> list[Noeud]:
    """Accentue les lettres, allonge de 35 % et encadre de ⟦ ⟧. Les emplacements et la syntaxe sont inchangés."""
    n_lettres = sum(len(n[1]) for n in parcourir(noeuds) if n[0] == "texte")

    def accentuer(ns: list[Noeud]) -> list[Noeud]:
        sortie = []
        for n in ns:
            if n[0] == "texte":
                sortie.append(("texte", n[1].translate(_ACCENTS)))
            elif n[0] in ("plural", "select"):
                sortie.append((n[0], n[1], {k: accentuer(v) for k, v in n[2].items()}))
            elif n[0] == "balise":
                sortie.append(("balise", n[1], accentuer(n[2])))
            else:
                sortie.append(n)
        return sortie

    bourrage = "~" * ((n_lettres * 35 + 99) // 100)
    return [("texte", "⟦")] + accentuer(noeuds) + [("texte", bourrage + "⟧")]
