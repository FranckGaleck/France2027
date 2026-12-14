"""Le contrat que chaque source de données respecte.

Porté d'Europe-Civilization (pipeline/core/source.py, MIT, © Andrej Karpathy, © Mathieu Astruc et
contributeurs). Ajouts : licence vérifiée, mention obligatoire, identifiant du registre des sources,
colonnes déclarées des intermédiaires.

Une source fait deux choses :

* ``fetch``   : télécharge les fichiers bruts (en cache, voir core.fetch) ;
* ``process`` : transforme les fichiers bruts en tables, enregistrées en Parquet dans
                data/interim/<id>/ (voir core.store.save_interim).

Une source ne sait rien des cases, des territoires du jeu ni de l'interface : combiner les sources
est le travail des constructeurs de pipeline/build/.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import ClassVar

from . import fetch
from .store import Colonne


@dataclass(frozen=True)
class SourceInfo:
    id: str
    titre: str
    editeur: str
    page: str  # page de présentation du producteur
    licence: str
    mention: str  # mention obligatoire à afficher dans l'Almanach
    registre: str  # identifiant de l'entrée de sources/registre.yaml
    description: str
    utilise_pour: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Resultat:
    """Ce que renvoie process() : tables (listes de lignes) et métadonnées.

    `millesime` : texte lisible (« IRCOM 2025, revenus 2024 ») ; `fichiers` : fichiers bruts utilisés,
    relatifs à data/cache/<id>/ (l'Almanach ne cite qu'eux) ; `notes` : approximations et choix."""

    tables: dict[str, list[dict]]
    millesime: str
    fichiers: list[str]
    notes: list[str] = field(default_factory=list)
    extra: dict = field(default_factory=dict)


class Source:
    info: ClassVar[SourceInfo]
    colonnes: ClassVar[dict[str, list[Colonne]]]
    after: ClassVar[tuple[str, ...]] = ()  # sources dont l'intermédiaire est lu par process()

    @property
    def id(self) -> str:
        return self.info.id

    @property
    def cache_dir(self) -> Path:
        return fetch.cache_dir(self.id)

    @property
    def offline(self) -> bool:
        return fetch.OFFLINE

    def download(
        self,
        url: str,
        rel_path: str,
        *,
        force: bool = False,
        headers: dict | None = None,
        expect_binary: bool = False,
        extra=None,
    ) -> Path:
        return fetch.download(
            self.id, url, rel_path, force=force, headers=headers, expect_binary=expect_binary, extra=extra
        )

    def discard(self, rel_path: str) -> None:
        fetch.discard(self.id, rel_path)

    def fetch(self, force: bool = False) -> None:
        raise NotImplementedError

    def process(self) -> Resultat:
        raise NotImplementedError
