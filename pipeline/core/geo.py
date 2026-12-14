"""Petits outils de géométrie sans dépendance.

Porté d'Europe-Civilization (pipeline/core/geo.py, MIT, © Andrej Karpathy, © Mathieu Astruc et
contributeurs) : projection azimutale équivalente de Lambert sur la sphère, encarts, test
point-dans-polygone (règle pair-impair), index par grands carreaux, découpe de Sutherland-Hodgman.
Changements : centre de la projection et encarts passés en paramètres (core/emprise.py) au lieu
d'être fixés pour l'Europe ; ajout de la simplification de Douglas-Peucker et de l'aire d'un anneau.

Tout ce qui est sur la carte vit en « unités de carte » : la projection, multipliée par
`unites_par_km` et décalée pour que le coin haut-gauche soit (0, 0), y vers le bas.
"""

from __future__ import annotations

import math
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass, field

R_EARTH_KM = 6371.0088
KM_PER_DEG_LAT = 110.57
KM_PER_DEG_LON_EQ = 111.32
INSET_PAD = 30.0  # unités de carte entre le cadre d'un encart et son contenu


class Laea:
    """Lambert azimutale équivalente sur la sphère. Sortie en km, y vers le haut."""

    def __init__(self, lon0: float, lat0: float):
        self.lon0, self.lat0 = math.radians(lon0), math.radians(lat0)
        self.sin0, self.cos0 = math.sin(self.lat0), math.cos(self.lat0)

    def __call__(self, lon: float, lat: float) -> tuple[float, float]:
        lam, phi = math.radians(lon) - self.lon0, math.radians(lat)
        sp, cp, cl = math.sin(phi), math.cos(phi), math.cos(lam)
        k = math.sqrt(2 / max(1e-12, 1 + self.sin0 * sp + self.cos0 * cp * cl))
        return R_EARTH_KM * k * cp * math.sin(lam), R_EARTH_KM * k * (self.cos0 * sp - self.sin0 * cp * cl)

    def inverse(self, x: float, y: float) -> tuple[float, float]:
        """km → (lon, lat)."""
        rho = math.hypot(x, y)
        if rho < 1e-9:
            return math.degrees(self.lon0), math.degrees(self.lat0)
        c = 2 * math.asin(min(1.0, rho / (2 * R_EARTH_KM)))
        sc, cc = math.sin(c), math.cos(c)
        lat = math.asin(max(-1.0, min(1.0, cc * self.sin0 + y * sc * self.cos0 / rho)))
        lon = self.lon0 + math.atan2(x * sc, rho * self.cos0 * cc - y * self.sin0 * sc)
        return math.degrees(lon), math.degrees(lat)


class Inset:
    """Un encart : une fenêtre lon/lat projetée en équirectangulaire à k fois l'échelle principale, le
    coin haut-gauche de son cadre en (x, y) unités de carte, le contenu à INSET_PAD du bord."""

    def __init__(self, d: dict, scale: float):
        self.d = d
        self.scale = scale
        self.lon0, self.lon1 = d["lon"]
        self.lat0, self.lat1 = d["lat"]
        latc = math.radians((self.lat0 + self.lat1) / 2)
        self.kx = KM_PER_DEG_LON_EQ * math.cos(latc) * scale * d["k"]  # unités de carte par degré de longitude
        self.ky = KM_PER_DEG_LAT * scale * d["k"]
        self.ox, self.oy = d["x"] + INSET_PAD, d["y"] + INSET_PAD
        self.w = (self.lon1 - self.lon0) * self.kx + 2 * INSET_PAD
        self.h = (self.lat1 - self.lat0) * self.ky + 2 * INSET_PAD
        self.frame = (d["x"], d["y"], d["x"] + self.w, d["y"] + self.h)

    def holds(self, lon: float, lat: float) -> bool:
        return self.lon0 <= lon <= self.lon1 and self.lat0 <= lat <= self.lat1

    def in_frame(self, x: float, y: float) -> bool:
        x0, y0, x1, y1 = self.frame
        return x0 <= x <= x1 and y0 <= y <= y1

    def __call__(self, lon: float, lat: float) -> tuple[float, float]:
        return self.ox + (lon - self.lon0) * self.kx, self.oy + (self.lat1 - lat) * self.ky

    def inverse(self, x: float, y: float) -> tuple[float, float]:
        return self.lon0 + (x - self.ox) / self.kx, self.lat1 - (y - self.oy) / self.ky

    @property
    def km_per_unit(self) -> float:
        return 1 / (self.scale * self.d["k"])


@dataclass
class MapProjection:
    """lon/lat → unités de carte (origine en haut à gauche, y vers le bas). min_x/max_y en km de la
    projection ; un point d'une fenêtre d'encart va dans son encart."""

    lon0: float
    lat0: float
    min_x: float
    max_y: float
    scale: float
    insets: list = field(default_factory=list)

    def __post_init__(self):
        self._laea = Laea(self.lon0, self.lat0)
        self._insets = [Inset(d, self.scale) for d in self.insets]

    def inset_of(self, lon: float, lat: float) -> Inset | None:
        for ins in self._insets:
            if ins.holds(lon, lat):
                return ins
        return None

    def main(self, lon: float, lat: float) -> tuple[float, float]:
        """Projection principale, sans les encarts."""
        x, y = self._laea(lon, lat)
        return (x - self.min_x) * self.scale, (self.max_y - y) * self.scale

    def __call__(self, lon: float, lat: float) -> tuple[float, float]:
        ins = self.inset_of(lon, lat)
        return ins(lon, lat) if ins is not None else self.main(lon, lat)

    def inverse(self, x: float, y: float) -> tuple[float, float]:
        for ins in self._insets:
            if ins.in_frame(x, y):
                return ins.inverse(x, y)
        return self._laea.inverse(x / self.scale + self.min_x, self.max_y - y / self.scale)

    def frame_of(self, x: float, y: float) -> Inset | None:
        for ins in self._insets:
            if ins.in_frame(x, y):
                return ins
        return None

    @property
    def inset_list(self) -> list[Inset]:
        return list(self._insets)


def ring_contains(ring: list[tuple[float, float]], x: float, y: float) -> bool:
    inside = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i]
        xj, yj = ring[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


class Shape:
    """Un (multi)polygone vu comme un sac d'anneaux ; la règle pair-impair traite les trous.

    Changement par rapport à Europe-Civilization : les arêtes sont rangées par bandes horizontales
    (hauteur `band`), pour que le test d'un point ne parcoure que les arêtes de sa bande (le résultat
    est le même que le lancer de rayon sur tous les anneaux)."""

    def __init__(self, rings: Iterable[list[tuple[float, float]]], band: float = 10.0):
        self.rings = [list(r) for r in rings if len(r) >= 3]
        xs = [p[0] for r in self.rings for p in r] or [0]
        ys = [p[1] for r in self.rings for p in r] or [0]
        self.bbox = (min(xs), min(ys), max(xs), max(ys))
        self.band = band
        self.bands: dict[int, list[tuple[float, float, float, float]]] = defaultdict(list)
        for r in self.rings:
            for (x1, y1), (x2, y2) in zip(r, r[1:] + r[:1], strict=True):
                if y1 == y2:
                    continue
                lo, hi = (y1, y2) if y1 < y2 else (y2, y1)
                for b in range(int(lo // band), int(hi // band) + 1):
                    self.bands[b].append((x1, y1, x2, y2))

    def contains(self, x: float, y: float) -> bool:
        x0, y0, x1, y1 = self.bbox
        if x < x0 or x > x1 or y < y0 or y > y1:
            return False
        inside = False
        for xi, yi, xj, yj in self.bands.get(int(y // self.band), ()):
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                inside = not inside
        return inside


class ShapeIndex:
    """Range les formes par grands carreaux pour qu'une recherche de point n'en teste que quelques-unes."""

    def __init__(self, shapes: list[Shape], cell: float = 250.0):
        self.shapes = shapes
        self.cell = cell
        self.buckets: dict[tuple[int, int], list[int]] = defaultdict(list)
        for k, s in enumerate(shapes):
            x0, y0, x1, y1 = s.bbox
            for gx in range(int(x0 // cell), int(x1 // cell) + 1):
                for gy in range(int(y0 // cell), int(y1 // cell) + 1):
                    self.buckets[(gx, gy)].append(k)

    def locate(self, x: float, y: float) -> int:
        for k in self.buckets.get((int(x // self.cell), int(y // self.cell)), ()):
            if self.shapes[k].contains(x, y):
                return k
        return -1


def geojson_rings(geom: dict) -> list[list[tuple[float, float]]]:
    """Anneaux (extérieurs et trous) d'un Polygon ou MultiPolygon GeoJSON, en (lon, lat)."""
    t, c = geom["type"], geom["coordinates"]
    polys = [c] if t == "Polygon" else c if t == "MultiPolygon" else []
    return [[(float(x), float(y)) for x, y, *_ in ring] for poly in polys for ring in poly]


def bbox_intersects(points: Iterable[tuple[float, float]], bbox: tuple[float, float, float, float]) -> bool:
    x0, y0, x1, y1 = bbox
    pts = list(points)
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return bool(pts) and min(xs) <= x1 and max(xs) >= x0 and min(ys) <= y1 and max(ys) >= y0


def clip_ring_to_window(ring: list, lon0: float, lat0: float, lon1: float, lat1: float) -> list:
    """Découpe de Sutherland-Hodgman d'un anneau par une fenêtre (porté d'Europe-Civilization)."""

    def clip(pts, inside, cut):
        out = []
        for i, cur in enumerate(pts):
            prev = pts[i - 1]
            if inside(cur):
                if not inside(prev):
                    out.append(cut(prev, cur))
                out.append(cur)
            elif inside(prev):
                out.append(cut(prev, cur))
        return out

    def at_x(a, b, x):
        t = (x - a[0]) / (b[0] - a[0])
        return (x, a[1] + t * (b[1] - a[1]))

    def at_y(a, b, y):
        t = (y - a[1]) / (b[1] - a[1])
        return (a[0] + t * (b[0] - a[0]), y)

    pts = [tuple(p) for p in ring]
    for inside, cut in (
        (lambda p: p[0] >= lon0, lambda a, b: at_x(a, b, lon0)),
        (lambda p: p[0] <= lon1, lambda a, b: at_x(a, b, lon1)),
        (lambda p: p[1] >= lat0, lambda a, b: at_y(a, b, lat0)),
        (lambda p: p[1] <= lat1, lambda a, b: at_y(a, b, lat1)),
    ):
        if not pts:
            break
        pts = clip(pts, inside, cut)
    return pts


def ring_area(ring: list[tuple[float, float]]) -> float:
    """Aire (valeur absolue) d'un anneau, formule du lacet."""
    s = 0.0
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1], strict=True):
        s += x0 * y1 - x1 * y0
    return abs(s) / 2


def douglas_peucker(points: list[tuple[float, float]], tol: float) -> list[tuple[float, float]]:
    """Simplification de Douglas-Peucker (itérative) d'une ligne ouverte ; garde les extrémités."""
    n = len(points)
    if n < 3:
        return list(points)
    keep = [False] * n
    keep[0] = keep[-1] = True
    stack = [(0, n - 1)]
    while stack:
        a, b = stack.pop()
        (xa, ya), (xb, yb) = points[a], points[b]
        dx, dy = xb - xa, yb - ya
        norm = math.hypot(dx, dy)
        best, best_d = -1, tol
        for i in range(a + 1, b):
            px, py = points[i]
            d = math.hypot(px - xa, py - ya) if norm == 0 else abs(dy * (px - xa) - dx * (py - ya)) / norm
            if d > best_d:
                best, best_d = i, d
        if best >= 0:
            keep[best] = True
            stack.append((a, best))
            stack.append((best, b))
    return [p for p, k in zip(points, keep, strict=True) if k]


def simplify_ring(ring: list[tuple[float, float]], tol: float) -> list[tuple[float, float]]:
    """Simplifie un anneau fermé : on le coupe en deux au point le plus éloigné du premier."""
    pts = list(ring)
    if len(pts) > 1 and pts[0] == pts[-1]:
        pts = pts[:-1]
    if len(pts) < 4:
        return pts
    far = max(range(len(pts)), key=lambda i: (pts[i][0] - pts[0][0]) ** 2 + (pts[i][1] - pts[0][1]) ** 2)
    first = douglas_peucker(pts[: far + 1], tol)
    second = douglas_peucker(pts[far:] + [pts[0]], tol)
    return first[:-1] + second[:-1]
