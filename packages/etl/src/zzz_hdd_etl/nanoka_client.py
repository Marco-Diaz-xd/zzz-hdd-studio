"""nanoka_client: NanokaClient con caché en disco y mockable con httpx.MockTransport."""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any, Optional

import httpx


class NanokaClient:
    """Cliente de los CDN de Nanoka con caché en disco.

    Consume:
    - https://static.nanoka.cc/manifest.json
    - https://static.nanoka.cc/zzz/{version}/character.json
    - https://static.nanoka.cc/zzz/{version}/weapon.json
    - https://static.nanoka.cc/zzz/{version}/en/character/{id}.json

    El caché se guarda en disco bajo el directorio de caché configurado
    (por defecto ~/.cache/zzz-hdd-studio/nanoka).

    Se puede inyectar un httpx.Client (p. ej. con httpx.MockTransport) para
    hacer los tests mockables sin red.
    """

    def __init__(
        self,
        base_url: str = "https://static.nanoka.cc",
        version: Optional[str] = "zzz",
        cache_dir: Optional[str] = None,
        client: Optional[httpx.Client] = None,
    ):
        if not isinstance(base_url, str) or not base_url.strip():
            raise ValueError("base_url must be a non-empty string")

        self.base_url = base_url.strip().rstrip("/")
        self.version = version
        self.cache_dir = (
            Path(cache_dir).expanduser().resolve()
            if cache_dir
            else Path.home() / ".cache" / "zzz-hdd-studio" / "nanoka"
        )
        self.cache_dir.mkdir(parents=True, exist_ok=True)

        self._client = client
        self._owns_client = client is None

    def _cache_path(self, url: str) -> Path:
        h = hashlib.md5(url.encode("utf-8")).hexdigest()
        return self.cache_dir / f"{h}.json"

    def _read_cache(self, cache_path: Path) -> Optional[Any]:
        if not cache_path.exists():
            return None
        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (OSError, json.JSONDecodeError):
            return None

    def _write_cache(self, cache_path: Path, data: Any) -> None:
        try:
            with open(cache_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except OSError:
            # Fallo de escritura de caché: no es fatal.
            pass

    def fetch(
        self,
        endpoint: str,
        timeout: float = 30.0,
        use_cache: bool = True,
    ) -> Any:
        """Descarga un endpoint de Nanoka con caché en disco.

        Args:
            endpoint: Ruta del endpoint (ej. "/manifest.json").
            timeout: Tiempo de espera de la petición en segundos.
            use_cache: Si se usa el caché de disco cuando está disponible.

        Returns:
            Respuesta parseada (dict/list según el endpoint).

        Raises:
            httpx.HTTPStatusError: si la respuesta no es 2xx.
            httpx.TimeoutException: si se agota el tiempo de espera.
        """
        full_url = f"{self.base_url}{endpoint}"
        cache_path = self._cache_path(full_url)

        if use_cache:
            cached = self._read_cache(cache_path)
            if cached is not None:
                return cached

        client = self._client or httpx.Client(timeout=timeout)
        try:
            response = client.get(full_url)
            response.raise_for_status()
            data = response.json()
        finally:
            if self._owns_client:
                client.close()

        if use_cache:
            self._write_cache(cache_path, data)

        return data

    def fetch_manifest(self, timeout: float = 30.0, use_cache: bool = True) -> Any:
        return self.fetch("/manifest.json", timeout=timeout, use_cache=use_cache)

    def fetch_characters(self, timeout: float = 30.0, use_cache: bool = True) -> Any:
        return self.fetch(
            f"/zzz/{self.version}/character.json",
            timeout=timeout,
            use_cache=use_cache,
        )

    def fetch_weapons(self, timeout: float = 30.0, use_cache: bool = True) -> Any:
        return self.fetch(
            f"/zzz/{self.version}/weapon.json",
            timeout=timeout,
            use_cache=use_cache,
        )

    def fetch_character_textmap(
        self,
        character_id: str | int,
        timeout: float = 30.0,
        use_cache: bool = True,
    ) -> Any:
        return self.fetch(
            f"/zzz/{self.version}/en/character/{character_id}.json",
            timeout=timeout,
            use_cache=use_cache,
        )

    def clear_cache(self, older_than_days: int = 30) -> int:
        seconds = older_than_days * 86400
        deleted = 0
        for cache_file in self.cache_dir.glob("*.json"):
            if time.time() - cache_file.stat().st_mtime > seconds:
                cache_file.unlink()
                deleted += 1
        return deleted

    def close(self) -> None:
        if self._client is not None and self._owns_client:
            self._client.close()

    def __enter__(self) -> "NanokaClient":
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    def __repr__(self) -> str:
        return (
            f"NanokaClient(base_url={self.base_url!r}, version={self.version!r}, "
            f"cache_dir={self.cache_dir})"
        )
