"""Emprise de la carte : projection, fenêtre de l'Europe de l'Ouest, encarts de l'outre-mer.

Paramètres de mise en page, pas des données : ils décident où se trouvent les cases et sont
publiés dans carte.json. Le rayon des cases et l'échelle sont ceux d'Europe-Civilization (cases de
25 unités, 1 unité = 0,4 km : rayon 10 km, environ 17 km d'un bord à l'autre, 260 km²) ; les
fenêtres des encarts reprennent celles d'Europe-Civilization (core/europe.py, INSETS), placées ici
dans le golfe de Gascogne.
"""

from __future__ import annotations

# Projection azimutale équivalente de Lambert sur la sphère, centrée sur la France métropolitaine.
CENTRE_LON, CENTRE_LAT = 2.5, 46.5
UNITES_PAR_KM = 2.5
RAYON_CASE = 25.0  # unités de carte

# Fenêtre principale, en km de la projection (x vers l'est, y vers le nord) : de l'Atlantique au
# Portugal et à l'Irlande à l'ouest, jusqu'à l'Italie et au Danemark à l'est.
FENETRE_KM = {"x_min": -1100.0, "x_max": 1000.0, "y_min": -950.0, "y_max": 950.0}

# Fenêtre lon/lat large des fichiers sources (pays voisins) : couvre la fenêtre principale.
FENETRE_SOURCES_LONLAT = (-20.0, 32.0, 26.0, 62.0)

# Encarts des cinq régions d'outre-mer (territoire FRY). lon/lat : fenêtre ; k : échelle relative à
# la carte principale ; x/y : coin haut-gauche du cadre, en unités de carte (choisis en mer, dans le
# golfe de Gascogne ; le check() de carte.json vérifie qu'aucun cadre ne recouvre de terre).
ENCARTS = [
    {
        "id": "FRY1",
        "cog_region": "01",
        "nom": "Guadeloupe",
        "lon": [-61.90, -60.95],
        "lat": [15.80, 16.55],
        "k": 1.0,
        "x": 560.0,
        "y": 2170.0,
    },
    {
        "id": "FRY2",
        "cog_region": "02",
        "nom": "Martinique",
        "lon": [-61.30, -60.75],
        "lat": [14.35, 14.90],
        "k": 1.0,
        "x": 900.0,
        "y": 2170.0,
    },
    {
        "id": "FRY3",
        "cog_region": "03",
        "nom": "Guyane",
        "lon": [-54.70, -51.50],
        "lat": [2.00, 5.85],
        "k": 0.35,
        "x": 1135.0,
        "y": 2170.0,
    },
    {
        "id": "FRY4",
        "cog_region": "04",
        "nom": "La Réunion",
        "lon": [55.15, 55.90],
        "lat": [-21.45, -20.80],
        "k": 1.0,
        "x": 560.0,
        "y": 2470.0,
    },
    {
        "id": "FRY5",
        "cog_region": "06",
        "nom": "Mayotte",
        "lon": [44.95, 45.35],
        "lat": [-13.05, -12.60],
        "k": 1.5,
        "x": 840.0,
        "y": 2470.0,
    },
]


def fenetres_encarts() -> list[tuple[float, float, float, float]]:
    """(lon0, lat0, lon1, lat1) de chaque encart."""
    return [(e["lon"][0], e["lat"][0], e["lon"][1], e["lat"][1]) for e in ENCARTS]
