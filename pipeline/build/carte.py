"""carte.json : grille hexagonale de l'Europe de l'Ouest, terre et mer, pays et région de chaque case,
contours simplifiés des régions, encarts de l'outre-mer. Lu par l'interface seule (pas par le moteur).

La grille, l'échelle et la règle de propriété des cases sont celles d'Europe-Civilization
(pipeline/build/world.py, MIT, © Andrej Karpathy, © Mathieu Astruc et contributeurs) : cases à sommet
en haut, disposition « odd-r », rayon 25 unités (10 km), propriétaire = majorité de 7 points (centre
et six points à 60 % du chemin vers les sommets), le centre départageant les égalités. Relief, eau
intérieure, villes et couverture du sol sont hors périmètre au J0.
"""

from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path

from ..core import emprise, nomenclatures
from ..core.geo import MapProjection, Shape, ShapeIndex, geojson_rings, ring_area, simplify_ring
from ..core.hexgrid import HexGrid
from ..core.store import interim_exists, load_table, write_jeu

REQUIRES = ["ign_admin_express", "natural_earth"]
PRODUCES = ["carte.json"]
FORMAT = "france2027.carte"
TAILLE_MAX = 1_500_000  # octets (docs/spec/53-pipeline.md)

TOLERANCE_CONTOURS = 1.0  # unités de carte (0,4 km) : Douglas-Peucker des contours des régions
AIRE_MIN_ANNEAU = 25.0  # unités² (4 km²) : îlots plus petits omis des contours
MER, HORS_FRANCE = -1, -1

REGLES = {
    "terre": "Une case est terre si au moins 4 de ses 7 points (centre et six points à 60 % du chemin vers les "
    "sommets) tombent dans une région française (IGN) ou un pays (Natural Earth) ; sinon c'est la mer. Les lacs "
    "ne sont pas distingués au J0.",
    "pays": "Pays majoritaire parmi les points terrestres de la case ; le centre départage les égalités. La France "
    "vient des régions IGN, les autres pays de Natural Earth.",
    "territoire": "Pour une case française, région majoritaire parmi ses points, le centre départageant ; une case "
    "française sans point dans une région (côte) prend la région la plus fréquente de ses voisines françaises. "
    "Une région qui n'aurait aucune case reçoit celle de son centre.",
    "encarts": "Les cinq régions d'outre-mer sont dessinées dans des encarts posés en mer, chacun avec sa propre "
    "échelle (km_par_unite) : une distance entre un encart et la carte principale n'a pas de sens.",
    "contours": f"Contours IGN simplifiés (Douglas-Peucker, tolérance {TOLERANCE_CONTOURS} unité), îlots de moins de "
    f"{AIRE_MIN_ANNEAU} unités² omis ; simplifiés région par région, les tracés de deux régions voisines peuvent "
    "différer de quelques centaines de mètres.",
}


def projection() -> MapProjection:
    f = emprise.FENETRE_KM
    return MapProjection(
        emprise.CENTRE_LON, emprise.CENTRE_LAT, f["x_min"], f["y_max"], emprise.UNITES_PAR_KM, emprise.ENCARTS
    )


def grille() -> HexGrid:
    f = emprise.FENETRE_KM
    s = emprise.UNITES_PAR_KM
    return HexGrid.covering((f["x_max"] - f["x_min"]) * s, (f["y_max"] - f["y_min"]) * s, emprise.RAYON_CASE)


def _majorite(valeurs: list, centre) -> object:
    c = Counter(valeurs)
    top = max(c.values())
    egaux = [v for v in c if c[v] == top]
    return centre if centre in egaux else egaux[0]


def construire(regions_ign: list[dict], pays_ne: list[dict], territoires: list[dict]) -> dict:
    proj = projection()
    grid = grille()
    encarts = {e.d["cog_region"]: e for e in proj.inset_list}
    encart_par_id = {e.d["id"]: e for e in proj.inset_list}
    terr_ids = [t["id"] for t in territoires]
    terr_de_cog = {c: k for k, t in enumerate(territoires) for c in t["cog_regions"]}

    # --- formes en unités de carte -----------------------------------------------------------------
    regions = sorted(regions_ign, key=lambda r: r["code_insee"])
    anneaux_reg = []
    for r in regions:
        rings = geojson_rings(json.loads(r["geometrie_geojson"]))
        ins = encarts.get(r["code_insee"])
        f = ins if ins is not None else proj.main
        anneaux_reg.append([[f(lon, lat) for lon, lat in ring] for ring in rings])
    reg_main = [k for k, r in enumerate(regions) if r["code_insee"] not in encarts]
    idx_reg_main = ShapeIndex([Shape(anneaux_reg[k]) for k in reg_main])
    idx_reg_encart = {
        e.d["id"]: (k, Shape(anneaux_reg[k]))
        for k, r in enumerate(regions)
        for e in [encarts.get(r["code_insee"])]
        if e is not None
    }

    codes_pays = sorted({p["code"] for p in pays_ne if p["code"] != "FR"})
    noms_pays = {p["code"]: p["nom"] for p in pays_ne}
    k_pays = {c: k for k, c in enumerate(codes_pays)}

    def formes(fenetre, f, garder):
        sel = [p for p in pays_ne if p["fenetre"] == fenetre and garder(p["code"])]
        return [k_pays.get(p["code"], -1) for p in sel], ShapeIndex(
            [Shape([[f(x, y) for x, y in ring] for ring in json.loads(p["anneaux_json"])]) for p in sel]
        )

    pays_main_k, idx_pays_main = formes("europe", proj.main, lambda c: c != "FR")
    _, idx_fr_ne = formes("europe", proj.main, lambda c: c == "FR")
    idx_pays_encart = {i: formes(i, e, lambda c: c != "FR") for i, e in encart_par_id.items()}

    # --- propriété des cases : majorité de 7 points ------------------------------------------------
    r = emprise.RAYON_CASE
    decalages = [(0.0, 0.0)] + [
        (0.6 * r * math.cos(math.radians(60 * k - 30)), 0.6 * r * math.sin(math.radians(60 * k - 30))) for k in range(6)
    ]
    pays = [MER] * grid.size  # indice dans `codes` (France = 0) ou -1
    region = [-1] * grid.size  # indice dans `regions` (interne)
    FR = "FR"
    for i in range(grid.size):
        cx, cy = grid.center(*grid.col_row(i))
        cadre = proj.frame_of(cx, cy)
        genres: list = []
        for dx, dy in decalages:
            x, y = cx + dx, cy + dy
            if cadre is not None:
                k_reg, forme = idx_reg_encart[cadre.d["id"]]
                if forme.contains(x, y):
                    genres.append((FR, k_reg))
                    continue
                ks, idx = idx_pays_encart[cadre.d["id"]]
                j = idx.locate(x, y)
                genres.append((codes_pays[ks[j]], -1) if j >= 0 else None)
                continue
            j = idx_reg_main.locate(x, y)
            if j >= 0:
                genres.append((FR, reg_main[j]))
                continue
            j = idx_pays_main.locate(x, y)
            if j >= 0:
                genres.append((codes_pays[pays_main_k[j]], -1))
                continue
            genres.append((FR, -1) if idx_fr_ne.locate(x, y) >= 0 else None)
        terre = [g for g in genres if g is not None]
        if len(terre) * 2 <= len(genres):
            continue
        centre = genres[0]
        proprio = _majorite([g[0] for g in terre], centre[0] if centre else None)
        pays[i] = proprio
        if proprio == FR:
            regs = [g[1] for g in terre if g[0] == FR and g[1] >= 0]
            if regs:
                region[i] = _majorite(regs, centre[1] if centre and centre[0] == FR else None)

    # Cases françaises sans région (côtes) : région la plus fréquente des voisines françaises.
    for _ in range(4):
        a_faire = [i for i in range(grid.size) if pays[i] == FR and region[i] < 0]
        if not a_faire:
            break
        for i in a_faire:
            voisines = [region[j] for j in grid.neighbours(i) if pays[j] == FR and region[j] >= 0]
            if voisines:
                region[i] = Counter(voisines).most_common(1)[0][0]
    for i in range(grid.size):
        if pays[i] == FR and region[i] < 0:
            pays[i] = MER  # îlot français isolé sans région : laissé à la mer

    # Une région sans case reçoit la case de son centre (moyenne des sommets de son plus grand anneau).
    attribuees = Counter(region[i] for i in range(grid.size) if region[i] >= 0)
    for k in range(len(regions)):
        if attribuees[k]:
            continue
        ring = max(anneaux_reg[k], key=ring_area)
        c = grid.cell_at(sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring))
        if c >= 0:
            pays[c], region[c] = FR, k

    # --- sortie ------------------------------------------------------------------------------------
    utilises = sorted({p for p in pays if p != MER and p != FR})
    codes = [FR] + utilises
    k_code = {c: k for k, c in enumerate(codes)}
    cases_pays = [k_code[p] if p != MER else -1 for p in pays]
    cases_terr = [
        terr_de_cog[regions[region[i]]["code_insee"]] if pays[i] == FR else HORS_FRANCE for i in range(grid.size)
    ]

    contours = []
    for k, reg in enumerate(regions):
        anneaux = []
        for ring in anneaux_reg[k]:
            s = simplify_ring(ring, TOLERANCE_CONTOURS)
            if len(s) >= 3 and ring_area(s) >= AIRE_MIN_ANNEAU:
                anneaux.append([v for x, y in s for v in (round(x, 1), round(y, 1))])
        contours.append(
            {
                "cog_region": reg["code_insee"],
                "nom": reg["nom"],
                "territoire": terr_ids[terr_de_cog[reg["code_insee"]]],
                "anneaux": anneaux,
            }
        )

    f = emprise.FENETRE_KM
    return {
        "format": FORMAT,
        "version_format": 1,
        "projection": {
            "type": "lambert_azimutale_equivalente_sphere",
            "lon0": emprise.CENTRE_LON,
            "lat0": emprise.CENTRE_LAT,
            "x_min_km": f["x_min"],
            "y_max_km": f["y_max"],
            "unites_par_km": emprise.UNITES_PAR_KM,
            "km_par_unite": round(1 / emprise.UNITES_PAR_KM, 6),
            "axes": "x vers l'est, y vers le bas, origine en haut à gauche",
        },
        "grille": {
            "rayon": grid.radius,
            "colonnes": grid.cols,
            "lignes": grid.rows,
            "largeur": round(grid.cols * math.sqrt(3) * grid.radius, 1),
            "hauteur": round((grid.rows - 1) * 1.5 * grid.radius + 2 * grid.radius, 1),
            "disposition": "sommet en haut, odd-r (lignes impaires décalées vers la droite)",
            "voisins": "E, SE, SO, O, NO, NE",
            "indice": "ligne * colonnes + colonne",
        },
        "pays": [{"code": c, "nom": noms_pays.get(c, c) if c != FR else "France"} for c in codes],
        "territoires": terr_ids,
        "cases": {"pays": cases_pays, "territoire": cases_terr},
        "encarts": [
            {
                "id": e.d["id"],
                "nom": e.d["nom"],
                "cog_region": e.d["cog_region"],
                "territoire": "FRY",
                "cadre": [round(v, 1) for v in e.frame],
                "km_par_unite": round(e.km_per_unit, 6),
                "fenetre_lon": e.d["lon"],
                "fenetre_lat": e.d["lat"],
            }
            for e in proj.inset_list
        ],
        "contours": contours,
        "regles": REGLES,
        "sources": ["ign_admin_express", "natural_earth"],
    }


def build() -> None:
    d = construire(
        load_table("ign_admin_express", "regions"),
        load_table("natural_earth", "pays"),
        nomenclatures.territoires()["territoires"],
    )
    n = sum(1 for p in d["cases"]["pays"] if p >= 0)
    nf = sum(1 for p in d["cases"]["pays"] if p == 0)
    print(
        f"    grille {d['grille']['colonnes']}×{d['grille']['lignes']} = {len(d['cases']['pays'])} cases, "
        f"{n} terrestres dont {nf} françaises"
    )
    write_jeu("carte.json", d, compact=True)


def verifier(d: dict, territoires_json: dict | None) -> list[tuple[str, str]]:
    out = []
    g = d["grille"]
    n = g["colonnes"] * g["lignes"]
    cp, ct = d["cases"]["pays"], d["cases"]["territoire"]
    if len(cp) != n or len(ct) != n:
        return [("ECHEC", f"carte.json : tableaux de cases de longueur {len(cp)}/{len(ct)} ≠ {n}")]
    npays, nterr = len(d["pays"]), len(d["territoires"])
    if d["pays"][0]["code"] != "FR":
        out.append(("ECHEC", "carte.json : la France doit être le pays d'indice 0"))
    for i in range(n):
        if not -1 <= cp[i] < npays or not -1 <= ct[i] < nterr:
            out.append(("ECHEC", f"carte.json : case {i} hors bornes ({cp[i]}, {ct[i]})"))
            break
        if (cp[i] == 0) != (ct[i] >= 0):
            out.append(("ECHEC", f"carte.json : case {i} française sans territoire ou territoire hors de France"))
            break
    par_terr = Counter(t for t in ct if t >= 0)
    vides = [d["territoires"][k] for k in range(nterr) if not par_terr[k]]
    if vides:
        out.append(("ECHEC", f"carte.json : territoires sans case : {vides}"))
    if territoires_json is not None:
        attendus = [t["id"] for t in territoires_json["territoires"]]
        if d["territoires"] != attendus:
            out.append(("ECHEC", "carte.json : liste des territoires ≠ territoires.json (même ordre exigé)"))
        cogs = sorted(c for t in territoires_json["territoires"] for c in t["cog_regions"])
        if sorted(c["cog_region"] for c in d["contours"]) != cogs:
            out.append(("ECHEC", "carte.json : contours ≠ régions COG de territoires.json"))
    larg, haut = g["largeur"], g["hauteur"]
    for c in d["contours"]:
        if not c["anneaux"]:
            out.append(("ECHEC", f"carte.json : région {c['cog_region']} sans contour"))
        for a in c["anneaux"]:
            if len(a) % 2 or len(a) < 6:
                out.append(("ECHEC", f"carte.json : anneau mal formé ({c['cog_region']})"))
            elif not all(-1 <= v <= max(larg, haut) + 1 for v in a):
                out.append(("ECHEC", f"carte.json : contour hors de la grille ({c['cog_region']})"))
    # Les cadres des encarts ne recouvrent aucune terre de la carte principale : toutes les cases dont le
    # centre est dans un cadre sont de la mer, l'outre-mer (FRY) ou un pays voisin de l'encart.
    fry = d["territoires"].index("FRY") if "FRY" in d["territoires"] else -2
    grid = HexGrid(g["rayon"], g["colonnes"], g["lignes"])
    for e in d["encarts"]:
        x0, y0, x1, y1 = e["cadre"]
        for i in range(n):
            cx, cy = grid.center(*grid.col_row(i))
            if x0 <= cx <= x1 and y0 <= cy <= y1 and cp[i] == 0 and ct[i] != fry:
                out.append(("ECHEC", f"carte.json : le cadre de l'encart {e['id']} recouvre la case française {i}"))
                break
        if not any(
            ct[i] == fry
            and x0 <= grid.center(*grid.col_row(i))[0] <= x1
            and y0 <= grid.center(*grid.col_row(i))[1] <= y1
            for i in range(n)
        ):
            out.append(("ECHEC", f"carte.json : encart {e['id']} sans case"))
    return out


def check(jeu_dir: Path) -> list[tuple[str, str]]:
    p = jeu_dir / "carte.json"
    if not p.exists():
        return [("ECHEC", "carte.json absent")]
    taille = p.stat().st_size
    d = json.loads(p.read_text(encoding="utf-8"))
    if d.get("format") != FORMAT or d.get("version_format") != 1:
        return [("ECHEC", f"carte.json : format {d.get('format')!r} inattendu")]
    tj = jeu_dir / "territoires.json"
    out = verifier(d, json.loads(tj.read_text(encoding="utf-8")) if tj.exists() else None)
    if taille > TAILLE_MAX:
        out.append(("ECHEC", f"carte.json : {taille} octets > budget de {TAILLE_MAX}"))
    if not (interim_exists("ign_admin_express") and interim_exists("natural_earth")):
        out.append(("NOTE", "carte.json : intermédiaires absents, fichier non reconstruit pour comparaison"))
    if not any(n == "ECHEC" for n, _ in out):
        cp = d["cases"]["pays"]
        out.append(
            (
                "OK",
                f"carte.json : {len(cp)} cases, {sum(1 for v in cp if v >= 0)} terrestres, "
                f"{sum(1 for v in cp if v == 0)} françaises, {len(d['pays'])} pays, "
                f"{taille / 1e3:.0f} ko (budget {TAILLE_MAX / 1e3:.0f} ko)",
            )
        )
    return out
