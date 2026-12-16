"""Le moteur vu de Python (ADR 0003, D4 et D12) : la partie de référence donne les mêmes empreintes qu'en Rust.

Le module `france2027_moteur` se construit par `uv run maturin develop --release -m engine/crates/py/Cargo.toml`.
S'il est absent, les tests sont sautés, sauf si `F2027_EXIGER_MOTEUR=1` (CI) : ils échouent alors.
"""

from __future__ import annotations

import hashlib
import importlib
import json
import os
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]
REFERENCE = json.loads((RACINE / "engine/tests/reference/partie_j0.json").read_text(encoding="utf-8"))
SAUVEGARDES = RACINE / "engine/tests/sauvegardes"
SAUVEGARDE_V1 = SAUVEGARDES / "partie_j0_v1.sav"
SAUVEGARDE_V2 = SAUVEGARDES / "partie_j0_v2.sav"
VERSION_COURANTE = 2


def _charger_module():
    try:
        return importlib.import_module("france2027_moteur")
    except ImportError:
        if os.environ.get("F2027_EXIGER_MOTEUR") == "1":
            raise
        pytest.skip(
            "module france2027_moteur non construit (uv run maturin develop -m engine/crates/py/Cargo.toml)",
            allow_module_level=True,
        )


moteur = _charger_module()


def _fixture(nom: str) -> bytes:
    return (RACINE / REFERENCE["fixtures"][nom]).read_bytes()


def _donnees() -> tuple[bytes, bytes, bytes]:
    return _fixture("menages"), _fixture("params"), _fixture("territoires")


def _jouer(graine=REFERENCE["graine"], prix: list | None = None):
    """Joue la partie de référence ; `prix` reçoit, dans l'ordre, le prix renvoyé par chaque `appliquer`."""
    partie = moteur.Partie(*_donnees(), graine)
    for k in range(REFERENCE["mois_final"]):
        for ligne in REFERENCE["journal"]:
            if ligne["mois"] == k:
                payes = partie.appliquer(json.dumps(ligne["commande"]))
                if prix is not None:
                    prix.append(json.loads(payes))
        partie.avancer_mois()
    return partie


def test_partie_de_reference_memes_empreintes_qu_en_rust():
    prix: list = []
    partie = _jouer(prix=prix)
    assert partie.empreinte_donnees() == REFERENCE["empreinte_donnees"]
    assert json.loads(partie.empreintes()) == REFERENCE["empreintes"]
    assert partie.empreinte() == REFERENCE["empreintes"][-1]
    assert partie.mois() == REFERENCE["mois_final"]
    assert partie.graine() == REFERENCE["graine"]
    journal = json.loads(partie.journal())
    # Journal v2 (ADR 0003-A4a, point 15) : chaque ligne porte en plus le prix payé, celui que `appliquer` a renvoyé.
    assert [{"mois": ligne["mois"], "commande": ligne["commande"]} for ligne in journal] == REFERENCE["journal"]
    assert [ligne["prix"] for ligne in journal] == prix


def test_graine_entiere_equivalente():
    assert json.loads(_jouer(2027).empreintes()) == REFERENCE["empreintes"]


def test_banc_libm():
    banc = json.loads(moteur.banc_libm())
    assert banc["empreinte"] == REFERENCE["banc_libm"]["empreinte"]
    assert len(banc["sorties"]) == 5 * REFERENCE["banc_libm"]["entrees_par_fonction"]


def test_sauver_charger_rejouer():
    partie = _jouer()
    sauvegarde = partie.sauver()
    assert isinstance(sauvegarde, bytes)
    assert sauvegarde[:8] == b"F2027SAV"
    assert sauvegarde[8:10] == (2).to_bytes(2, "little")
    for restauree in (moteur.Partie.charger(sauvegarde, *_donnees()), moteur.Partie.rejouer(sauvegarde, *_donnees())):
        assert restauree.empreintes() == partie.empreintes()
        assert restauree.journal() == partie.journal()
        assert restauree.avancer_mois() == _jouer().avancer_mois()


def test_sauvegarde_de_reference_v1():
    # Sauvegarde gelée de la version 1 : refusée sans migration depuis l'ADR 0003-A4a (point 15).
    sauvegarde = SAUVEGARDE_V1.read_bytes()
    for ouvrir in (moteur.Partie.charger, moteur.Partie.rejouer):
        with pytest.raises(moteur.ErreurMoteur) as e:
            ouvrir(sauvegarde, *_donnees())
        assert e.value.code == "VERSION_INCOMPATIBLE"
        assert e.value.refus is None


def test_sauvegarde_de_reference_v2():
    """Sauvegarde gelée de la version courante (ADR 0003-A4a, point 15), produite en natif : elle se charge et se
    rejoue sur les empreintes et le journal de la référence, et la poursuite donne le même mois suivant."""
    sauvegarde = SAUVEGARDE_V2.read_bytes()
    assert sauvegarde[:8] == b"F2027SAV"
    assert sauvegarde[8:10] == VERSION_COURANTE.to_bytes(2, "little")
    jouee = _jouer()
    for ouvrir in (moteur.Partie.charger, moteur.Partie.rejouer):
        restauree = ouvrir(sauvegarde, *_donnees())
        assert restauree.mois() == REFERENCE["mois_final"]
        assert restauree.graine() == REFERENCE["graine"]
        assert json.loads(restauree.empreintes()) == REFERENCE["empreintes"]
        assert restauree.journal() == jouee.journal()
    assert moteur.Partie.charger(sauvegarde, *_donnees()).avancer_mois() == _jouer().avancer_mois()


def test_sauvegarde_v2_identique_a_celle_du_moteur():
    """Le moteur écrit, pour la partie de référence, exactement les octets gelés : tout changement de la disposition
    de l'état, du journal ou de l'enveloppe se voit ici (il impose une nouvelle version et un nouveau fichier)."""
    assert _jouer().sauver() == SAUVEGARDE_V2.read_bytes()


def test_sommes_des_sauvegardes_de_reference():
    """Les sauvegardes de référence ne sont jamais régénérées : leur sha256 est figé dans `SHA256SUMS`, et chaque
    version de 1 à la version courante a son fichier."""
    lignes = (SAUVEGARDES / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    sommes = dict(reversed(ligne.split("  ", 1)) for ligne in lignes)
    attendus = {f"partie_j0_v{v}.sav" for v in range(1, VERSION_COURANTE + 1)}
    assert set(sommes) == attendus == {f.name for f in SAUVEGARDES.glob("*.sav")}
    for nom, somme in sommes.items():
        assert hashlib.sha256((SAUVEGARDES / nom).read_bytes()).hexdigest() == somme, nom


def test_erreurs_typees():
    assert issubclass(moteur.ErreurMoteur, ValueError)

    def commande(id_: str, valeur: float) -> str:
        return json.dumps({"type": "FixerParametreLegal", "id": id_, "valeur": valeur})

    cas = [
        (lambda: moteur.Partie(*_donnees(), 2**40), "GRAINE_INVALIDE"),
        (lambda: moteur.Partie(*_donnees(), "0000-000U"), "GRAINE_INVALIDE"),
        (lambda: moteur.Partie(b"{", *_donnees()[1:], 1), "DONNEES_INVALIDES"),
        (lambda: moteur.Partie(*_donnees(), 1).appliquer("pas du json"), "COMMANDE_INVALIDE"),
        (
            lambda: moteur.Partie(*_donnees(), 1).appliquer(commande("fiscal.ir.bareme.tranche_2.taux", 1.5)),
            "VALEUR_HORS_DOMAINE",
        ),
        (lambda: moteur.Partie(*_donnees(), 1).appliquer(commande("test.jeu.rythme", 2)), "PARAMETRE_NON_LEGAL"),
    ]
    for appel, code in cas:
        with pytest.raises(moteur.ErreurMoteur) as e:
            appel()
        assert e.value.code == code
        assert str(e.value).startswith(code + ": ")
    for version in (1, 3):
        sauvegarde = bytearray(_jouer().sauver())
        sauvegarde[8:10] = version.to_bytes(2, "little")
        with pytest.raises(moteur.ErreurMoteur) as e:
            moteur.Partie.charger(bytes(sauvegarde), *_donnees())
        assert e.value.code == "VERSION_INCOMPATIBLE"


def test_graines():
    assert moteur.normaliser_graine("o000 01zb") == "0000-01ZB"
    assert moteur.graine_texte(2027) == "0000-01ZB"
    assert moteur.graine_texte(2**40 - 1) == "ZZZZ-ZZZZ"


def test_agregats_json():
    partie = _jouer()
    territoires = json.loads(partie.agregats_territoires())
    assert [t["id"] for t in territoires] == ["FR1", "FRK", "FRY"]
    national = json.loads(partie.agregat_national())
    assert national["foyers_synthetiques"] == 7
    # Somme séquentielle sans compensation (ADR 0003-D7) ; `sum()` de Python 3.12 compense, d'où la boucle.
    total = 0.0
    for t in territoires:
        total += t["ir_droits_simples_total_euros"]
    assert national["ir_droits_simples_total_euros"] == total > 0
    assert all(t["revenu_apres_ir_median_euros"] > 0 for t in territoires)
    sorties = json.loads(partie.sorties_foyers())
    assert sorties["id"] == [1, 2, 3, 4, 5, 6, 7]
    assert len(sorties["ir_droits_simples_euros"]) == 7
