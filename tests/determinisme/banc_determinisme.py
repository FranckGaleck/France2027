"""Banc de déterminisme multi-hôtes du J0, côté Python (module `france2027_moteur`).

Le protocole est décrit dans `tests/determinisme/banc_j0.json` ; il est rejoué à l'identique par le test Rust
(`engine/crates/api/tests/banc_determinisme.rs`), par vitest (`web/src/banc/banc.test.ts`, WASM sous Node) et par
Playwright (`web/tests/e2e/banc.spec.ts`, Chromium, Firefox, WebKit). Chaque hôte calcule le même `resultat` et le
compare à la section `attendu` du fichier.

Régénérer `attendu` (après un changement voulu du moteur ou du paquet de données, à justifier dans le commit) :

    uv run --no-sync python tests/determinisme/banc_determinisme.py --ecrire
"""

from __future__ import annotations

import json
import sys
import zlib
from pathlib import Path
from typing import Any

RACINE = Path(__file__).resolve().parents[2]
FICHIER_BANC = RACINE / "tests/determinisme/banc_j0.json"
TAILLE_EMPREINTE = 32


def lire_banc() -> dict[str, Any]:
    return json.loads(FICHIER_BANC.read_text(encoding="utf-8"))


def lire_donnees(chemins: dict[str, str]) -> tuple[bytes, bytes, bytes]:
    return tuple((RACINE / chemins[nom]).read_bytes() for nom in ("menages", "params", "territoires"))  # type: ignore[return-value]


def _issue(moteur, appel) -> str:
    """« OK » si l'appel réussit, sinon le code de l'erreur typée du moteur."""
    try:
        appel()
    except moteur.ErreurMoteur as e:
        return e.code
    return "OK"


def _commande_json(commande: dict[str, Any]) -> str:
    return json.dumps(commande)


def _actions(banc: dict[str, Any], mois: int, acceptees_seulement: bool) -> list[dict[str, Any]]:
    return [a for a in banc["actions"] if a["mois"] == mois and not (acceptees_seulement and "refus" in a)]


def _poursuivre(partie, banc: dict[str, Any], depuis: int) -> list[str]:
    """Joue les mois `depuis` .. mois_final − 1 (commandes acceptées seulement ; celles du mois `depuis` sont déjà en
    attente), envoie les commandes du mois final et avance encore d'un mois. Renvoie toutes les empreintes."""
    for k in range(depuis, banc["mois_final"] + 1):
        if k > depuis:
            for a in _actions(banc, k, acceptees_seulement=True):
                partie.appliquer(_commande_json(a["commande"]))
        partie.avancer_mois()
    return json.loads(partie.empreintes())


def historique_altere(sauvegarde: bytes, mois: int, mois_final: int) -> bytes:
    """Sauvegarde dont l'empreinte du mois `mois` est altérée (premier octet inversé), le reste intact.

    Le corps postcard finit par `empreintes: Vec<[u8; 32]>` (ADR 0003, D9) : l'empreinte du mois k commence à
    `len − (mois_final + 1 − k) × 32`. L'enveloppe est recompressée (zlib, somme de contrôle comprise).
    """
    corps = bytearray(zlib.decompress(sauvegarde[10:]))
    corps[len(corps) - (mois_final + 1 - mois) * TAILLE_EMPREINTE] ^= 0x01
    return sauvegarde[:10] + zlib.compress(bytes(corps))


def jouer_banc(moteur, banc: dict[str, Any]) -> tuple[dict[str, Any], dict[str, list[str]]]:
    """Joue le banc ; renvoie (`resultat`, comparable à `attendu`) et les reprises (listes d'empreintes)."""
    donnees = lire_donnees(banc["donnees"])
    autres = lire_donnees(banc["donnees_autre_paquet"])
    mois_final = banc["mois_final"]
    mois_inter = banc["mois_sauvegarde_intermediaire"]

    partie = moteur.Partie(*donnees, banc["graine_saisie"])
    issues: list[str] = []
    sauvegarde_inter = b""
    for k in range(mois_final + 1):
        for a in _actions(banc, k, acceptees_seulement=False):
            issues.append(_issue(moteur, lambda a=a: partie.appliquer(_commande_json(a["commande"]))))
        if k == mois_inter:
            sauvegarde_inter = partie.sauver()
        if k < mois_final:
            partie.avancer_mois()
    empreintes = json.loads(partie.empreintes())
    journal = json.loads(partie.journal())
    national = json.loads(partie.agregat_national())
    territoires = json.loads(partie.agregats_territoires())
    sauvegarde_fin = partie.sauver()
    empreinte_suite = partie.avancer_mois()

    autre = moteur.Partie(*donnees, banc["graine_autre"])
    for k in range(mois_final):
        for a in _actions(banc, k, acceptees_seulement=True):
            autre.appliquer(_commande_json(a["commande"]))
        autre.avancer_mois()

    def apres(fabrique, sauvegarde: bytes, depuis: int) -> list[str]:
        return _poursuivre(fabrique(sauvegarde, *donnees), banc, depuis)

    reprises = {
        "charger_fin": apres(moteur.Partie.charger, sauvegarde_fin, mois_final),
        "rejouer_fin": apres(moteur.Partie.rejouer, sauvegarde_fin, mois_final),
        "charger_intermediaire": apres(moteur.Partie.charger, sauvegarde_inter, mois_inter),
        "rejouer_intermediaire": apres(moteur.Partie.rejouer, sauvegarde_inter, mois_inter),
    }

    # Version de format inconnue : la suivante de la version courante (`VERSION_FORMAT + 1`), lue dans l'en-tête de la
    # sauvegarde qui vient d'être écrite, comme le font les hôtes Rust et web du banc.
    version_suivante = int.from_bytes(sauvegarde_fin[8:10], "little") + 1
    version_inconnue = sauvegarde_fin[:8] + version_suivante.to_bytes(2, "little") + sauvegarde_fin[10:]
    refus = {
        "graine_invalide": _issue(moteur, lambda: moteur.Partie(*donnees, "0000-000U")),
        "paquet_different_charger": _issue(moteur, lambda: moteur.Partie.charger(sauvegarde_fin, *autres)),
        "paquet_different_rejouer": _issue(moteur, lambda: moteur.Partie.rejouer(sauvegarde_fin, *autres)),
        "version_incompatible": _issue(moteur, lambda: moteur.Partie.charger(version_inconnue, *donnees)),
        "magique_alteree": _issue(moteur, lambda: moteur.Partie.charger(b"X" + sauvegarde_fin[1:], *donnees)),
        "sauvegarde_tronquee": _issue(
            moteur, lambda: moteur.Partie.charger(sauvegarde_fin[: len(sauvegarde_fin) // 2], *donnees)
        ),
        "historique_altere_rejouer": _issue(
            moteur,
            lambda: moteur.Partie.rejouer(historique_altere(sauvegarde_fin, mois_inter, mois_final), *donnees),
        ),
    }

    resultat = {
        "graine": partie.graine(),
        "empreinte_donnees": partie.empreinte_donnees(),
        "issues": issues,
        "journal": journal,
        "empreintes": empreintes,
        "empreinte_suite": empreinte_suite,
        "agregat_national_final": national,
        "agregats_territoires_final": territoires,
        "empreintes_graine_autre": json.loads(autre.empreintes()),
        "banc_libm": json.loads(moteur.banc_libm())["empreinte"],
        "refus_sauvegarde": refus,
    }
    return resultat, reprises


def ecrire_attendu() -> None:
    import france2027_moteur as moteur

    banc = lire_banc()
    resultat, reprises = jouer_banc(moteur, banc)
    attendues = resultat["empreintes"] + [resultat["empreinte_suite"]]
    for cas, liste in reprises.items():
        if liste != attendues:
            raise SystemExit(f"reprise {cas} divergente : le moteur n'est pas déterministe, rien n'est écrit")
    # Seule la section `attendu` (dernière clé du fichier) est réécrite : le protocole garde sa mise en forme.
    texte = FICHIER_BANC.read_text(encoding="utf-8")
    debut = texte.index('\n  "attendu": ')
    corps = json.dumps(resultat, ensure_ascii=False, indent=2).replace("\n", "\n  ")
    texte = texte[:debut] + '\n  "attendu": ' + corps + "\n}\n"
    if json.loads(texte)["attendu"] != resultat:
        raise SystemExit("réécriture incohérente de la section attendu")
    FICHIER_BANC.write_text(texte, encoding="utf-8")
    print(f"{FICHIER_BANC.relative_to(RACINE)} écrit ; empreinte finale {resultat['empreintes'][-1]}")


if __name__ == "__main__":
    if sys.argv[1:] != ["--ecrire"]:
        raise SystemExit(__doc__)
    ecrire_attendu()
