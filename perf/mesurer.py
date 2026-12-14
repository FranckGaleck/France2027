"""Harnais du budget de performance (`make perf`) : docs/spec/50-moteur.md, machine perf/machine_reference.yaml.

Étapes, sans réseau :
1. construction : module WASM (`make wasm`), interface (vite, dans perf/.construction/web-dist), roue Python
   du moteur (maturin, dans perf/.construction/py : le .venv partagé n'est pas touché), banc natif (perf/natif) ;
2. moteur sur le paquet réel (data/jeu, 5 000 foyers, FIS-001) : création d'une partie, pas mensuel (médiane,
   p95), agrégats, en natif, en Python, en WASM sous Node et en WASM dans un Web Worker (Chromium, Firefox) ;
3. navigateur (Playwright, sans affichage) : octets transférés au chargement à froid, temps avant interaction de
   la page carte, images par seconde pendant un déplacement et un zoom scriptés, mémoire ;
4. verdict par budget (tenu, non tenu, non mesurable ici), ligne ajoutée à perf/historique.jsonl, résultats
   bruts dans perf/.construction/derniere-mesure.json.

Code de sortie 1 si un budget est dépassé de plus de 20 % (règle de docs/spec/50-moteur.md) ou si les
empreintes finales diffèrent d'un hôte à l'autre (une mesure ne doit jamais changer un résultat du moteur).
Exception : les images par seconde mesurées ici (rendu logiciel, sans GPU) sont indicatives et ne font pas
échouer la commande ; le budget de 60 images/s se vérifie sur l'Iris Xe et la RTX 4060 de la machine de référence.

Usage : uv run python perf/mesurer.py [--rapide] [--navigateurs chromium,firefox] [--sans-construction]
                                      [--sans-navigateur] [--sans-historique]
"""

from __future__ import annotations

import argparse
import gzip
import json
import math
import os
import platform
import shutil
import subprocess
import sys
import time
import zipfile
from datetime import UTC, datetime
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
PERF = RACINE / "perf"
CONSTRUCTION = PERF / ".construction"
DIST = CONSTRUCTION / "web-dist"
ROUE = CONSTRUCTION / "py"
PKG = RACINE / "web" / "src" / "moteur" / "pkg"
DONNEES = RACINE / "data" / "jeu"
HISTORIQUE = PERF / "historique.jsonl"
NATIF = PERF / "natif" / "target" / "release" / "f27-perf-natif"
LIBS_PLAYWRIGHT = Path.home() / ".local" / "pwlibs" / "usr" / "lib" / "x86_64-linux-gnu"

GRAINE = "0000-0001"
# Commande appliquée chaque mois, en alternance : taux de la tranche 2 du barème à sa valeur centrale du
# registre ± ECART_BANC (même écart à la hausse et à la baisse). Sert à exercer la validation des commandes ;
# le coût du pas ne dépend pas de la valeur.
PARAMETRE_BANC = "fiscal.ir.bareme.tranche_2.taux"
ECART_BANC = 0.001
NIVEAU_GZIP = 6  # niveau courant d'un serveur web ; perf/navigateur/serveur.mjs utilise le même

# Budget du J1 (docs/spec/50-moteur.md), mesuré dès le J0. Les Mo sont des millions d'octets.
BUDGET = {
    "telechargement_initial_mo": 5.0,
    "temps_avant_interaction_s": 3.0,
    "pas_mensuel_wasm_worker_ms": 20.0,
    "prevision_ensemble_s": 2.0,
    "images_par_seconde": 60.0,
    "memoire_mo": 300.0,
}
TOLERANCE_CI = 0.20
# Le rendu est cadencé par requestAnimationFrame (60 Hz ici) : 60 images/s sont tenues si la cadence mesurée
# atteint 95 % de la fréquence de rafraîchissement (au-delà, l'écart est celui de l'horloge des images).
PART_CADENCE = 0.95

TENU, NON_TENU, NON_MESURABLE = "tenu", "non tenu", "non mesurable ici"


# --- outils -----------------------------------------------------------------------------------------------


def stats(valeurs: list[float]) -> dict:
    """Médiane, p95 (rang le plus proche), min, max, moyenne."""
    v = sorted(valeurs)
    n = len(v)
    if n == 0:
        return {"n": 0}
    mediane = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    return {
        "n": n,
        "mediane": mediane,
        "p95": v[max(0, math.ceil(0.95 * n) - 1)],
        "min": v[0],
        "max": v[-1],
        "moyenne": sum(v) / n,
    }


def arrondi(x: object) -> object:
    """Flottants arrondis à 3 décimales, récursivement (lignes de l'historique)."""
    if isinstance(x, float):
        return round(x, 3)
    if isinstance(x, dict):
        return {k: arrondi(v) for k, v in x.items()}
    if isinstance(x, list):
        return [arrondi(v) for v in x]
    return x


def en_ms(valeurs_ns: list[int]) -> list[float]:
    return [x / 1e6 for x in valeurs_ns]


def environnement() -> dict[str, str]:
    env = dict(os.environ)
    env["CARGO_NET_OFFLINE"] = "true"
    env["UV_OFFLINE"] = "1"
    env.setdefault("CARGO_BUILD_JOBS", "4")
    chemins = [str(Path.home() / ".cargo" / "bin"), str(Path.home() / ".local" / "bin")]
    node = trouver_node()
    if node:
        chemins.insert(0, str(Path(node).parent))
    env["PATH"] = os.pathsep.join([*chemins, env.get("PATH", "")])
    if LIBS_PLAYWRIGHT.is_dir() and str(LIBS_PLAYWRIGHT) not in env.get("LD_LIBRARY_PATH", ""):
        env["LD_LIBRARY_PATH"] = os.pathsep.join(filter(None, [str(LIBS_PLAYWRIGHT), env.get("LD_LIBRARY_PATH")]))
    return env


def version_node(node: str) -> tuple[int, ...]:
    try:
        sortie = subprocess.run([node, "--version"], capture_output=True, text=True, check=True).stdout
        return tuple(int(x) for x in sortie.strip().lstrip("v").split("."))
    except (OSError, ValueError, subprocess.CalledProcessError):
        return (0,)


def trouver_node() -> str | None:
    """Node 22 (version de l'outillage du dépôt), sinon un Node ≥ 22 : celui du PATH, puis ceux de ~/.nvm."""
    candidats = [shutil.which("node")]
    nvm = Path.home() / ".nvm" / "versions" / "node"
    if nvm.is_dir():
        candidats += [str(p / "bin" / "node") for p in sorted(nvm.iterdir(), reverse=True)]
    versions = [(c, version_node(c)) for c in candidats if c]
    for c, v in versions:
        if v[0] == 22:
            return c
    return next((c for c, v in versions if v >= (22,)), None)


def executer(cmd: list[str], cwd: Path, env: dict[str, str], etape: str) -> str:
    t = time.perf_counter()
    r = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stdout[-4000:] + r.stderr[-4000:])
        raise SystemExit(f"échec de l'étape « {etape} » : {' '.join(cmd)}")
    print(f"  {etape} : {time.perf_counter() - t:.1f} s", flush=True)
    return r.stdout


def lire_cpu() -> dict:
    modele, fils = None, 0
    try:
        for ligne in Path("/proc/cpuinfo").read_text().splitlines():
            if ligne.startswith("model name"):
                modele = modele or ligne.split(":", 1)[1].strip()
                fils += 1
    except OSError:
        pass
    memoire = None
    try:
        for ligne in Path("/proc/meminfo").read_text().splitlines():
            if ligne.startswith("MemTotal:"):
                memoire = round(int(ligne.split()[1]) / 1024 / 1024, 1)
    except OSError:
        pass
    return {"processeur": modele or platform.processor(), "fils": fils or os.cpu_count(), "memoire_go": memoire}


def charge() -> list[float] | None:
    try:
        return [float(x) for x in Path("/proc/loadavg").read_text().split()[:3]]
    except (OSError, ValueError):
        return None


def pression_memoire() -> dict:
    """Mémoire disponible et swap utilisé au début de la mesure (Go) : la mémoire des navigateurs en dépend."""
    m = {}
    try:
        for ligne in Path("/proc/meminfo").read_text().splitlines():
            cle, valeur = ligne.split(":", 1)
            m[cle] = int(valeur.split()[0]) / 1024 / 1024
    except (OSError, ValueError):
        return {}
    return {
        "memoire_disponible_go": round(m.get("MemAvailable", 0), 2),
        "swap_utilise_go": round(m.get("SwapTotal", 0) - m.get("SwapFree", 0), 2),
    }


def perturbee(hote: dict, charge_fin: list[float] | None) -> bool:
    """Vrai si la charge sur 1 min, au début ou à la fin, dépasse la moitié des processeurs logiques."""
    seuil = (hote.get("fils") or os.cpu_count() or 1) / 2
    charges = [c[0] for c in (hote.get("charge"), charge_fin) if c]
    return any(c > seuil for c in charges)


def contexte(env: dict[str, str]) -> dict:
    def git(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=RACINE, capture_output=True, text=True).stdout.strip()

    noyau = platform.release()
    node = trouver_node()
    rustc = subprocess.run(["rustc", "--version"], cwd=RACINE / "engine", env=env, capture_output=True, text=True)
    return {
        "commit": git("rev-parse", "HEAD"),
        "arbre_modifie": bool(git("status", "--porcelain", "--untracked-files=no")),
        "date": datetime.now(UTC).isoformat(timespec="seconds"),
        "hote": {
            **lire_cpu(),
            "systeme": f"{platform.system()} {noyau}",
            "wsl2": "microsoft" in noyau.lower() and "wsl2" in noyau.lower(),
            "python": platform.python_version(),
            "node": ".".join(map(str, version_node(node))) if node else None,
            "rustc": rustc.stdout.strip() or None,
            # Charge au début de la mesure (moyenne sur 1, 5, 15 min) : d'autres travaux sur la machine faussent
            # les durées ; à relire avant de comparer deux lignes de l'historique.
            "charge": charge(),
            **pression_memoire(),
        },
    }


# --- construction ------------------------------------------------------------------------------------------


def construire(env: dict[str, str]) -> None:
    print("Construction (hors ligne) :", flush=True)
    executer(["make", "--no-print-directory", "wasm"], RACINE, env, "module WASM (make wasm)")
    vite = RACINE / "web" / "node_modules" / "vite" / "bin" / "vite.js"
    node = trouver_node()
    if not node:
        raise SystemExit("Node ≥ 22 introuvable (PATH ou ~/.nvm)")
    executer(
        [node, str(vite), "build", "--outDir", str(DIST), "--emptyOutDir", "--logLevel", "warn"],
        RACINE / "web",
        env,
        "interface (vite build)",
    )
    roues = CONSTRUCTION / "roues"
    shutil.rmtree(roues, ignore_errors=True)
    executer(
        # Dossier cible propre : engine/target/maturin est partagé avec `make py` des autres tâches.
        [
            "uv",
            "run",
            "--no-sync",
            "maturin",
            "build",
            "--release",
            "-m",
            "engine/crates/py/Cargo.toml",
            "--target-dir",
            str(CONSTRUCTION / "cible-py"),
            "-o",
            str(roues),
        ],
        RACINE,
        env,
        "module Python (maturin build)",
    )
    shutil.rmtree(ROUE, ignore_errors=True)
    for roue in roues.glob("*.whl"):
        with zipfile.ZipFile(roue) as z:
            z.extractall(ROUE)
    # Le dossier engine/ fixe la chaîne Rust épinglée (rust-toolchain.toml).
    executer(
        ["cargo", "build", "--release", "--offline", "--manifest-path", "../perf/natif/Cargo.toml"],
        RACINE / "engine",
        env,
        "banc natif (cargo build)",
    )


# --- moteur ------------------------------------------------------------------------------------------------


def options_banc(rapide: bool) -> dict:
    params = json.loads((DONNEES / "params.json").read_text())["parametres"]
    centrale = next(p["centrale"] for p in params if p["id"] == PARAMETRE_BANC)
    commandes = [
        json.dumps({"type": "FixerParametreLegal", "id": PARAMETRE_BANC, "valeur": round(centrale + s * ECART_BANC, 6)})
        for s in (1, -1)
    ]
    # 180 mois : l'horizon d'une partie (15 ans).
    return {"graine": GRAINE, "mois": 60 if rapide else 180, "repetitions": 5 if rapide else 10, "commandes": commandes}


def banc_natif(env: dict[str, str], opts: dict) -> dict:
    sortie = executer(
        [str(NATIF), str(DONNEES), opts["graine"], str(opts["mois"]), str(opts["repetitions"]), *opts["commandes"]],
        RACINE,
        env,
        "moteur natif",
    )
    r = json.loads(sortie)
    out = {k[:-3] + "_ms": en_ms(v) for k, v in r.items() if k.endswith("_ns")}
    return {**out, **{k: v for k, v in r.items() if not k.endswith("_ns")}, "hote": "natif (Rust, release)"}


def banc_python(env: dict[str, str], opts: dict) -> dict:
    env = {**env, "PYTHONPATH": str(ROUE)}
    sortie = executer(
        [sys.executable, str(PERF / "banc_python.py"), str(DONNEES), json.dumps(opts)], RACINE, env, "moteur Python"
    )
    r = json.loads(sortie)
    if not str(Path(r["module"]).resolve()).startswith(str(ROUE.resolve())):
        raise SystemExit(f"le banc Python n'a pas chargé la roue construite : {r['module']}")
    out = {k[:-3] + "_ms": en_ms(v) for k, v in r.items() if k.endswith("_ns")}
    return {**out, **{k: v for k, v in r.items() if not k.endswith("_ns")}}


def banc_node(env: dict[str, str], opts: dict) -> dict:
    node = trouver_node()
    sortie = executer(
        [node, str(PERF / "wasm_node.mjs"), str(PKG), str(DONNEES), json.dumps(opts)], RACINE, env, "moteur WASM (Node)"
    )
    return json.loads(sortie)


def resume_banc(r: dict) -> dict:
    return {
        "creation_partie_ms": stats(r["creation_ms"]),
        "pas_mensuel_ms": stats(r["pas_ms"]),
        "agregats_territoires_ms": stats(r["agregats_territoires_ms"]),
        "agregat_national_ms": stats(r["agregat_national_ms"]),
        "sorties_foyers_ms": stats(r["sorties_foyers_ms"]),
        **(
            {
                "decomposition_pas_ms": {
                    "copie_etat": stats(r["copie_etat_ms"]),
                    "pas_sans_empreinte": stats(r["pas_sans_empreinte_ms"]),
                    "empreinte_etat": stats(r["empreinte_etat_ms"]),
                },
                "taille_sauvegarde_octets": r["taille_sauvegarde_octets"],
            }
            if "copie_etat_ms" in r
            else {}
        ),
        **({"memoire_wasm_octets": r["memoire_wasm_octets"]} if "memoire_wasm_octets" in r else {}),
        "empreinte_finale": r["empreinte_finale"],
        "mois": r["mois"],
    }


# --- chargement --------------------------------------------------------------------------------------------


def taille_gzip(chemin: Path) -> int:
    return len(gzip.compress(chemin.read_bytes(), compresslevel=NIVEAU_GZIP, mtime=0))


def tailles_statiques() -> dict:
    """Tailles brutes et gzip (niveau 6) : page (HTML, JS, CSS du jeu), module WASM, tout data/jeu."""
    page = [DIST / "index.html", *sorted(p for p in (DIST / "assets").glob("*") if p.suffix in {".js", ".css"})]
    page = [p for p in page if not p.name.startswith("banc")]
    wasm = sorted((DIST / "assets").glob("*.wasm"))
    donnees = sorted(DONNEES.glob("*.json"))

    def bloc(fichiers: list[Path], base: Path) -> dict:
        detail = {str(f.relative_to(base)): {"brut": f.stat().st_size, "gzip": taille_gzip(f)} for f in fichiers}
        return {
            "brut": sum(d["brut"] for d in detail.values()),
            "gzip": sum(d["gzip"] for d in detail.values()),
            "fichiers": detail,
        }

    blocs = {"page": bloc(page, DIST), "wasm": bloc(wasm, DIST), "donnees": bloc(donnees, RACINE)}
    return {
        **blocs,
        "total_gzip": sum(b["gzip"] for b in blocs.values()),
        "total_brut": sum(b["brut"] for b in blocs.values()),
    }


# --- navigateur --------------------------------------------------------------------------------------------


def banc_navigateurs(env: dict[str, str], opts: dict, navigateurs: list[str], rapide: bool) -> list[dict]:
    node = trouver_node()
    options = {
        "web": str(RACINE / "web"),
        "dist": str(DIST),
        "pkg": str(PKG),
        "perf": str(PERF),
        "navigateurs": navigateurs,
        "chargements": 2 if rapide else 5,
        "chargements_liaison": 1 if rapide else 3,
        # Liaison simulée (hypothèse de mesure, pas une donnée du jeu) : ADSL correct ou 4G moyenne.
        "liaison": {"mbits": 20, "latenceMs": 40},
        "fenetre": [1920, 1080],
        "banc": opts,
    }
    sortie = executer(
        [node, str(PERF / "navigateur" / "mesurer.mjs"), json.dumps(options)],
        RACINE,
        env,
        f"navigateurs ({', '.join(navigateurs)})",
    )
    return json.loads(sortie)


def resume_rendu(phase: dict) -> dict:
    images = phase["images"]
    instants = [i[0] for i in images]
    intervalles = [b - a for a, b in zip(instants, instants[1:], strict=False)]
    duree = (instants[-1] - instants[0]) if len(instants) > 1 else 0
    ips = (len(instants) - 1) / (duree / 1000) if duree > 0 else 0.0
    return {
        "images": len(images),
        "duree_ms": duree,
        "images_par_seconde": ips,
        "intervalle_ms": stats(intervalles),
        "images_manquees": sum(1 for x in intervalles if x > 1.5 * 1000 / 60),
        "cout_dessin_ms": stats([i[1] for i in images]),
    }


def resume_memoire(m: dict, vide: dict) -> dict:
    page = next((p for p in m["processus"] if p["role"] in ("renderer", "contenu:tab")), None)
    return {
        "arbre_pss_mo": m["pss_octets"] / 1e6,
        "arbre_rss_mo": m["rss_octets"] / 1e6,
        "page_vide_pss_mo": vide["pss_octets"] / 1e6,
        "increment_pss_mo": (m["pss_octets"] - vide["pss_octets"]) / 1e6,
        "processus_page_pss_mo": page["pss_octets"] / 1e6 if page else None,
        "tas_js_page_mo": m["tas_js_page_utilise_octets"] / 1e6 if m.get("tas_js_page_utilise_octets") else None,
        "processus": [{**p, "pss_mo": p["pss_octets"] / 1e6} for p in m["processus"]],
    }


def resume_navigateur(n: dict) -> dict:
    if "erreur" in n:
        return {"navigateur": n["navigateur"], "erreur": n["erreur"]}
    chargements = n["chargements"]
    transferes = [sum(r["octets_envoyes"] for r in c["requetes"] if r["statut"] == 200) for c in chargements]
    requetes = chargements[0]["requetes"]
    return {
        "navigateur": n["navigateur"],
        "version": n["version"],
        "gpu_webgl": n.get("gpu"),
        "fenetre": n["fenetre"],
        "transfere_octets": max(transferes),
        "requetes": [(r["chemin"], r["octets_envoyes"]) for r in requetes],
        "interactif_ms": stats([c["temps"]["interactif_ms"] for c in chargements]),
        "premier_dessin_ms": stats([c["temps"]["premier_dessin_ms"] for c in chargements]),
        "interactif_liaison_ms": stats([c["temps"]["interactif_ms"] for c in n.get("chargements_liaison", [])]),
        "liaison": n.get("liaison"),
        "rendu": {p["nom"]: resume_rendu(p) for p in n["rendu"] if p["nom"] in ("deplacement", "zoom")},
        "memoire_apres_chargement": resume_memoire(n["memoire_apres_chargement"], n["memoire_page_vide"]),
        "memoire_apres_rendu": resume_memoire(n["memoire_apres_rendu"], n["memoire_page_vide"]),
        "banc_worker": resume_banc({k: v for k, v in n["banc"].items()}) if "erreur" not in n["banc"] else n["banc"],
        "banc_isolation": n["banc"].get("isolation"),
    }


# --- verdicts ----------------------------------------------------------------------------------------------


def verdict(nom: str, valeur: float | None, budget: float, sens: str, unite: str, note: str = "") -> dict:
    """sens « max » : valeur ≤ budget ; « min » : valeur ≥ budget. Dépassement relatif au budget."""
    if valeur is None:
        return {
            "indicateur": nom,
            "valeur": None,
            "budget": budget,
            "unite": unite,
            "statut": NON_MESURABLE,
            "note": note,
        }
    depassement = (valeur - budget) / budget if sens == "max" else (budget - valeur) / budget
    return {
        "indicateur": nom,
        "valeur": round(valeur, 3),
        "budget": budget,
        "unite": unite,
        "statut": TENU if depassement <= 0 else NON_TENU,
        "depassement": round(depassement, 4),
        "echec_ci": depassement > TOLERANCE_CI,
        "note": note,
    }


def verdicts(moteur: dict, tailles: dict, navs: list[dict]) -> list[dict]:
    ok = [n for n in navs if "erreur" not in n]
    v = []
    if ok:
        pas = {n["navigateur"]: n["banc_worker"]["pas_mensuel_ms"]["p95"] for n in ok}
        v.append(
            verdict(
                "pas_mensuel_wasm_worker_ms",
                max(pas.values()),
                BUDGET["pas_mensuel_wasm_worker_ms"],
                "max",
                "ms (p95, pire navigateur)",
                ", ".join(f"{k} {x:.2f}" for k, x in pas.items()),
            )
        )
        tr = {n["navigateur"]: n["transfere_octets"] for n in ok}
        v.append(
            verdict(
                "telechargement_initial_mo",
                max(tr.values()) / 1e6,
                BUDGET["telechargement_initial_mo"],
                "max",
                "Mo gzip (chargement à froid)",
                f"tout data/jeu compris : {tailles['total_gzip'] / 1e6:.2f} Mo",
            )
        )
        tti = {n["navigateur"]: n["interactif_ms"]["mediane"] for n in ok}
        v.append(
            verdict(
                "temps_avant_interaction_s",
                max(tti.values()) / 1000,
                BUDGET["temps_avant_interaction_s"],
                "max",
                "s (médiane, pire navigateur, serveur local)",
                ", ".join(f"{k} {x / 1000:.2f} s" for k, x in tti.items())
                + "; liaison simulée : "
                + ", ".join(
                    f"{n['navigateur']} {n['interactif_liaison_ms'].get('mediane', 0) / 1000:.2f} s" for n in ok
                ),
            )
        )
        ips = {f"{n['navigateur']} {k}": r["images_par_seconde"] for n in ok for k, r in n["rendu"].items()}
        pire = min(ips.values())
        seuil = BUDGET["images_par_seconde"] * PART_CADENCE
        rendu = verdict(
            "images_par_seconde_rendu_logiciel",
            pire,
            BUDGET["images_par_seconde"],
            "min",
            "images/s (pire phase, rendu logiciel sans GPU)",
            ", ".join(f"{k} {x:.1f}" for k, x in ips.items())
            + " ; coût du dessin p95 (ms) : "
            + ", ".join(
                f"{n['navigateur']} {k} {r['cout_dessin_ms']['p95']:.1f}" for n in ok for k, r in n["rendu"].items()
            ),
        )
        if pire >= seuil:
            rendu["statut"] = TENU
        # Indicatif : le rendu logiciel de WSL2 sans affichage n'est pas celui de la machine de référence (GPU),
        # il ne fait donc pas échouer `make perf`.
        rendu["echec_ci"] = False
        v.append(rendu)
        v.append(
            verdict(
                "images_par_seconde_gpu_humain",
                None,
                BUDGET["images_par_seconde"],
                "min",
                "images/s",
                "Iris Xe et RTX 4060 : non accessibles depuis WSL2 sans affichage (SwiftShader, llvmpipe)",
            )
        )
        mem = {
            n["navigateur"]: max(n[m]["increment_pss_mo"] for m in ("memoire_apres_chargement", "memoire_apres_rendu"))
            for n in ok
        }
        v.append(
            verdict(
                "memoire_mo",
                max(mem.values()),
                BUDGET["memoire_mo"],
                "max",
                "Mo (PSS, swap compris, ajoutée par la page carte ; pire navigateur)",
                ", ".join(f"{k} {x:.0f}" for k, x in mem.items())
                + "; navigateur entier : "
                + ", ".join(f"{n['navigateur']} {n['memoire_apres_rendu']['arbre_pss_mo']:.0f}" for n in ok),
            )
        )
    else:
        for nom in ("pas_mensuel_wasm_worker_ms", "temps_avant_interaction_s", "images_par_seconde", "memoire_mo"):
            v.append(verdict(nom, None, BUDGET[nom], "max", "", "navigateurs non mesurés"))
        v.append(
            verdict(
                "telechargement_initial_mo",
                tailles["total_gzip"] / 1e6,
                BUDGET["telechargement_initial_mo"],
                "max",
                "Mo gzip (page, WASM, tout data/jeu)",
            )
        )
    # Prévision d'ensemble : absente au J0. Extrapolation donnée pour information (30 × 36 pas mensuels), avec
    # le pas médian du pire navigateur (à défaut, celui de Node).
    pas_node = max(
        [n["banc_worker"]["pas_mensuel_ms"]["mediane"] for n in ok]
        or [moteur["wasm_node"]["pas_mensuel_ms"]["mediane"]]
    )
    v.append(
        verdict(
            "prevision_ensemble_s",
            None,
            BUDGET["prevision_ensemble_s"],
            "max",
            "s",
            f"fonction absente au J0 ; extrapolation 30 tirages × 36 mois × {pas_node:.1f} ms = "
            f"{30 * 36 * pas_node / 1000:.1f} s sur un cœur",
        )
    )
    return v


# --- programme ---------------------------------------------------------------------------------------------


def afficher(resultat: dict) -> None:
    print("\nMoteur (paquet réel, 5 000 foyers, FIS-001), ms :")
    print(f"  {'hôte':<28}{'création méd.':>14}{'pas méd.':>10}{'pas p95':>10}{'agrégats terr.':>16}")
    lignes = [(k, r) for k, r in resultat["moteur"].items()]
    lignes += [
        (f"wasm worker {n['navigateur']}", n["banc_worker"]) for n in resultat["navigateurs"] if "banc_worker" in n
    ]
    for nom, r in lignes:
        print(
            f"  {nom:<28}{r['creation_partie_ms']['mediane']:>14.2f}{r['pas_mensuel_ms']['mediane']:>10.2f}"
            f"{r['pas_mensuel_ms']['p95']:>10.2f}{r['agregats_territoires_ms']['mediane']:>16.2f}"
        )
    print("\nBudget :")
    for v in resultat["verdicts"]:
        valeur = "—" if v["valeur"] is None else f"{v['valeur']:.3g}"
        print(f"  {v['indicateur']:<36}{valeur:>10} / {v['budget']:<6g} {v['statut']:<20}{v['unite']}")
        if v["note"]:
            print(f"  {'':<36}{v['note']}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rapide", action="store_true", help="moins de répétitions (essai du harnais)")
    ap.add_argument("--navigateurs", default="chromium,firefox")
    ap.add_argument("--sans-construction", action="store_true")
    ap.add_argument("--sans-navigateur", action="store_true")
    ap.add_argument("--sans-historique", action="store_true")
    args = ap.parse_args()

    debut = time.perf_counter()
    env = environnement()
    CONSTRUCTION.mkdir(parents=True, exist_ok=True)
    ctx = contexte(env)
    print(f"Mesure du budget de performance : {ctx['commit'][:10]} sur {ctx['hote']['processeur']}", flush=True)
    if not args.sans_construction:
        construire(env)
    print("Mesures :", flush=True)
    opts = options_banc(args.rapide)
    bruts = {"natif": banc_natif(env, opts), "python": banc_python(env, opts), "wasm_node": banc_node(env, opts)}
    navs_bruts = [] if args.sans_navigateur else banc_navigateurs(env, opts, args.navigateurs.split(","), args.rapide)

    moteur = {k: resume_banc(r) for k, r in bruts.items()}
    navs = [resume_navigateur(n) for n in navs_bruts]
    tailles = tailles_statiques()
    empreintes = {k: r["empreinte_finale"] for k, r in moteur.items()}
    empreintes |= {
        f"worker {n['navigateur']}": n["banc_worker"]["empreinte_finale"] for n in navs if "banc_worker" in n
    }
    resultat = {
        **ctx,
        "banc": opts,
        "moteur": moteur,
        "navigateurs": navs,
        "tailles": tailles,
        "empreintes_finales": empreintes,
        "empreintes_identiques": len(set(empreintes.values())) == 1,
    }
    resultat["verdicts"] = verdicts(moteur, tailles, navs)
    resultat["duree_s"] = round(time.perf_counter() - debut, 1)
    resultat["charge_fin"] = charge()
    resultat["perturbee"] = perturbee(ctx["hote"], resultat["charge_fin"])
    (CONSTRUCTION / "derniere-mesure.json").write_text(
        json.dumps({**resultat, "bruts": {"moteur": bruts, "navigateurs": navs_bruts}}, ensure_ascii=False)
    )
    afficher(resultat)

    if not args.sans_historique:
        ligne = {
            "commit": ctx["commit"],
            "arbre_modifie": ctx["arbre_modifie"],
            "date": ctx["date"],
            "hote": ctx["hote"],
            "rapide": args.rapide,
            "charge_fin": resultat["charge_fin"],
            "valeurs": {
                **{
                    f"pas_{k}_ms": {"mediane": r["pas_mensuel_ms"]["mediane"], "p95": r["pas_mensuel_ms"]["p95"]}
                    for k, r in moteur.items()
                },
                **{
                    f"{n['navigateur']}": {
                        "pas_worker_ms": {
                            "mediane": n["banc_worker"]["pas_mensuel_ms"]["mediane"],
                            "p95": n["banc_worker"]["pas_mensuel_ms"]["p95"],
                        },
                        "transfere_octets": n["transfere_octets"],
                        "interactif_ms": n["interactif_ms"]["mediane"],
                        "interactif_liaison_ms": n["interactif_liaison_ms"].get("mediane"),
                        "images_par_seconde": {k: round(r["images_par_seconde"], 2) for k, r in n["rendu"].items()},
                        "cout_dessin_p95_ms": {k: round(r["cout_dessin_ms"]["p95"], 3) for k, r in n["rendu"].items()},
                        "memoire_increment_mo": round(
                            max(n[m]["increment_pss_mo"] for m in ("memoire_apres_chargement", "memoire_apres_rendu")),
                            1,
                        ),
                        "memoire_navigateur_mo": round(n["memoire_apres_rendu"]["arbre_pss_mo"], 1),
                    }
                    for n in navs
                    if "erreur" not in n
                },
                "taille_gzip_octets": tailles["total_gzip"],
                "memoire_wasm_octets": moteur["wasm_node"].get("memoire_wasm_octets"),
                "taille_sauvegarde_octets": moteur["natif"].get("taille_sauvegarde_octets"),
            },
            "statuts": {v["indicateur"]: v["statut"] for v in resultat["verdicts"]},
            "empreintes_identiques": resultat["empreintes_identiques"],
            "perturbee": resultat["perturbee"],
        }
        with HISTORIQUE.open("a", encoding="utf-8") as f:
            f.write(json.dumps(arrondi(ligne), ensure_ascii=False, separators=(",", ":")) + "\n")
        print(f"\nLigne ajoutée à {HISTORIQUE.relative_to(RACINE)} ; détail : perf/.construction/derniere-mesure.json")

    print(
        f"Durée : {resultat['duree_s']} s ; charge (1, 5, 15 min) au début : {ctx['hote']['charge']}, "
        f"à la fin : {resultat['charge_fin']}"
    )
    if resultat["perturbee"]:
        print(
            "ATTENTION : machine chargée pendant la mesure (charge > moitié des processeurs logiques) : durées, "
            "images/s et mémoire ne sont pas comparables ; mesure marquée « perturbee » dans l'historique."
        )
    erreurs = [n["navigateur"] for n in navs if "erreur" in n]
    if erreurs:
        print(f"ERREUR : navigateurs non mesurés : {', '.join(erreurs)}")
    if not resultat["empreintes_identiques"]:
        print(f"ERREUR : empreintes finales différentes selon l'hôte : {empreintes}")
        return 1
    echecs = [v["indicateur"] for v in resultat["verdicts"] if v.get("echec_ci")]
    if echecs:
        print(f"ÉCHEC : budget dépassé de plus de 20 % : {', '.join(echecs)}")
        return 1
    return 1 if erreurs else 0


if __name__ == "__main__":
    sys.exit(main())
