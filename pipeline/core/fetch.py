"""Téléchargements en cache, avec provenance.

Porté d'Europe-Civilization (pipeline/core/fetch.py, MIT, © Andrej Karpathy, © Mathieu Astruc et
contributeurs), avec les changements suivants : cache dans data/cache/<source>/, messages en
français, en-tête User-Agent générique, champ `extra` libre dans le manifeste (empreinte du contenu
pour les réponses de service web), pas de téléchargement partiel.

Chaque fichier téléchargé par une source arrive dans data/cache/<source>/ et est inscrit dans le
manifest.json de ce dossier (url, sha256, octets, date de récupération). Le manifeste alimente
l'Almanach (data/jeu/sources.json) : chaque chiffre affiché remonte à un fichier exact.

Les téléchargements sont retentés (RETRIES essais, attente exponentielle) sur erreur réseau,
délai dépassé et HTTP 5xx ; un essai raté ne laisse jamais de fichier partiel.

OFFLINE (mis par `python -m pipeline ... --offline`) signifie « seulement ce qui est en cache » :
download() d'un fichier absent lève OfflineError.
"""

from __future__ import annotations

import hashlib
import http.client
import json
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

from . import paths
from .store import atomic_write_text

USER_AGENT = "france2027-pipeline/0.1 (donnees ouvertes)"
OFFLINE = False  # mis par l'option --offline de la ligne de commande
RETRIES = 3  # essais par téléchargement
BACKOFF = 2.0  # secondes avant le 2e essai ; double à chaque fois


class OfflineError(RuntimeError):
    """Une requête réseau était nécessaire alors que le pipeline tourne avec --offline."""


class UnexpectedContentError(RuntimeError):
    """Le serveur a répondu 200 mais avec une page HTML au lieu du fichier attendu."""


def _request(url: str, headers: dict | None = None) -> urllib.request.Request:
    return urllib.request.Request(url, headers={"User-Agent": USER_AGENT, **(headers or {})})


def _retryable(exc: BaseException) -> bool:
    """Vrai pour les échecs passagers : HTTP 5xx, connexion, délai (pas les 4xx)."""
    if isinstance(exc, urllib.error.HTTPError):
        return exc.code >= 500
    return isinstance(exc, (urllib.error.URLError, TimeoutError, ConnectionError, http.client.HTTPException))


def cache_dir(source_id: str) -> Path:
    return paths.CACHE / source_id


def manifest_path(source_id: str) -> Path:
    return cache_dir(source_id) / "manifest.json"


def read_manifest(source_id: str) -> dict:
    p = manifest_path(source_id)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def _write_manifest(source_id: str, manifest: dict) -> None:
    atomic_write_text(manifest_path(source_id), json.dumps(manifest, indent=2, sort_keys=True, ensure_ascii=False))


def _fetch_to(url: str, tmp: Path, timeout: int, headers: dict | None, expect_binary: bool) -> tuple[str, int]:
    """Un essai de téléchargement dans `tmp`. Renvoie (sha256 hex, taille)."""
    digest = hashlib.sha256()
    size = 0
    with urllib.request.urlopen(_request(url, headers), timeout=timeout) as resp:
        ctype = (resp.headers.get("Content-Type") or "").lower()
        length = resp.headers.get("Content-Length")
        identity = not resp.headers.get("Content-Encoding")
        if expect_binary and ctype.startswith("text/html"):
            raise UnexpectedContentError(f"{url} a renvoyé une page HTML ({ctype!r}), pas un fichier de données")
        with open(tmp, "wb") as out:
            while chunk := resp.read(1 << 20):
                out.write(chunk)
                digest.update(chunk)
                size += len(chunk)
    if length and identity and length.strip().isdigit() and size != int(length):
        raise ConnectionError(f"lecture tronquée : {size} octets sur {length} depuis {url}")
    return digest.hexdigest(), size


def _download_with(
    source_id: str,
    url: str,
    rel_path: str,
    attempt: Callable[[Path], tuple[str, int]],
    *,
    force: bool,
    extra: Callable[[Path], dict] | None = None,
) -> Path:
    dest = cache_dir(source_id) / rel_path
    if dest.exists() and not force:
        return dest
    if OFFLINE:
        raise OfflineError(f"--offline : {source_id}/{rel_path} n'est pas en cache ({url})")
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".part")
    print(f"    ↓ {url}")
    for n in range(1, RETRIES + 1):
        try:
            sha, size = attempt(tmp)
            break
        except BaseException as exc:
            tmp.unlink(missing_ok=True)
            if n == RETRIES or not _retryable(exc):
                raise
            if isinstance(exc, urllib.error.HTTPError):
                exc.close()
            wait = BACKOFF * 2 ** (n - 1)
            print(f"      essai {n} raté ({exc}) ; nouvel essai dans {wait:g} s")
            time.sleep(wait)
    tmp.replace(dest)
    manifest = read_manifest(source_id)
    manifest[rel_path] = {
        "url": url,
        "sha256": sha,
        "bytes": size,
        "retrieved": datetime.now(UTC).isoformat(timespec="seconds"),
        **(extra(dest) if extra else {}),
    }
    _write_manifest(source_id, manifest)
    print(f"      {size / 1e6:.1f} Mo")
    return dest


def download(
    source_id: str,
    url: str,
    rel_path: str,
    *,
    force: bool = False,
    timeout: int = 600,
    headers: dict | None = None,
    expect_binary: bool = False,
    extra: Callable[[Path], dict] | None = None,
) -> Path:
    """Télécharge `url` vers data/cache/<source_id>/<rel_path> s'il n'est pas déjà en cache.

    `extra(chemin)` renvoie des champs ajoutés à l'entrée du manifeste (par exemple l'empreinte du
    contenu utile d'une réponse de service web dont un horodatage change à chaque requête).
    """
    return _download_with(
        source_id,
        url,
        rel_path,
        lambda tmp: _fetch_to(url, tmp, timeout, headers, expect_binary),
        force=force,
        extra=extra,
    )


def record(source_id: str, rel_path: str, url: str, note: str = "") -> None:
    """Inscrit au manifeste un fichier que la source a construit elle-même."""
    path = cache_dir(source_id) / rel_path
    manifest = read_manifest(source_id)
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    if manifest.get(rel_path, {}).get("sha256") == sha:
        return
    manifest[rel_path] = {
        "url": url,
        "sha256": sha,
        "bytes": path.stat().st_size,
        "retrieved": datetime.fromtimestamp(path.stat().st_mtime, UTC).isoformat(timespec="seconds"),
        **({"note": note} if note else {}),
    }
    _write_manifest(source_id, manifest)


def discard(source_id: str, rel_path: str) -> None:
    """Supprime un fichier en cache défectueux et son entrée de manifeste."""
    (cache_dir(source_id) / rel_path).unlink(missing_ok=True)
    manifest = read_manifest(source_id)
    if manifest.pop(rel_path, None) is not None:
        _write_manifest(source_id, manifest)
