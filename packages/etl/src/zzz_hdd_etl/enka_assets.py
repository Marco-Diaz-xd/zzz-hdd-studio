"""enka_assets: EnkaAssetResolver — colores Accent/AccentExtra/Mindscape desde store avatars.json,
iconos EnkaNetwork, manejo de 404 beta y retrato local opcional."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

import httpx


class EnkaAssetResolver:
    """Resuelve colores oficiales e iconos de EnkaNetwork para ZZZ.

    Consume EnkaNetwork/API-docs/store/zzz/avatars.json y extrae los colores
    oficiales Accent, AccentExtra y Mindscape de cada personaje. Mapea iconos a
    https://enka.network/ui/zzz/<icon>.png. Los personajes beta pueden devolver
    404; ese caso se maneja limpiamente (KeyError) en vez de fallar en silencio
    o lanzar excepciones inesperadas. Acepta un retrato local opcional vía
    ``portrait_path`` (equivalente a ``--portrait /ruta/local.png``).

    Soporta dos esquemas de avatars.json:
    - Esquema real EnkaNetwork: {id: {Colors: {Accent, AccentExtra, Mindscape}, Image: "/ui/zzz/IconRole01.png"}}
    - Esquema plano: {id: {accent, accentExtra, mindscape, icon, ...}}
    """

    DEFAULT_BASE_URL = "https://enka.network"
    DEFAULT_STORE_RELATIVE = "API-docs/store/zzz/avatars.json"

    _UNSET = object()

    def __init__(
        self,
        portrait_path: Optional[str] = _UNSET,
        base_url: str = DEFAULT_BASE_URL,
        auto_load_store: bool = True,
    ):
        """Inicializa el resolutor de assets de EnkaNetwork.

        Args:
            portrait_path: Ruta opcional a un retrato local. None o sin pasar
                significa "sin retrato local". Cadena vacía lanza ValueError;
                ruta inexistente lanza FileNotFoundError.
            base_url: Base URL de EnkaNetwork (default: https://enka.network).
            auto_load_store: Si se intenta cargar avatars.json al instanciar.

        Raises:
            ValueError: si base_url o portrait_path son cadenas vacías.
            FileNotFoundError: si portrait_path apunta a un archivo inexistente.
        """
        if not isinstance(base_url, str) or not base_url.strip():
            raise ValueError("base_url must be a non-empty string")
        self.base_url = base_url.strip().rstrip("/")

        # portrait_path no provisto (ni _UNSET ni None): sin retrato local.
        if portrait_path is self._UNSET or portrait_path is None:
            self.portrait_path: Optional[Path] = None
        else:
            if not isinstance(portrait_path, str) or not portrait_path.strip():
                raise ValueError("portrait_path must be a non-empty string")
            resolved = Path(portrait_path).expanduser().resolve()
            if not resolved.is_file():
                raise FileNotFoundError(f"Portrait file not found: {resolved}")
            self.portrait_path = resolved

        # Colores oficiales extraídos de avatars.json.
        self.accent: dict[str, str] = {}
        self.accent_extra: dict[str, str] = {}
        self.mindscape: dict[str, str] = {}

        # Caché de iconos resueltos: nombre de icono -> URL absoluta.
        self._icon_urls: dict[str, str] = {}

        if auto_load_store:
            self.load_avatars_store()

    # ------------------------------------------------------------------ store

    def load_avatars_store(self, store_path: Optional[str | Path] = None) -> bool:
        """Carga y parsea avatars.json de la store de EnkaNetwork.

        Busca, por orden:
        1. ``store_path`` si se pasa y apunta a un archivo existente.
        2. ``avatars.json`` en el directorio de trabajo actual.
        3. ``API-docs/store/zzz/avatars.json`` bajo el cwd y bajo la raíz del
           proyecto.
        4. ``packages/etl/src/zzz_hdd_etl/assets/avatars.json`` bajo la raíz del
           proyecto (sin dejar archivos en la raíz).

        Devuelve True si se cargó y parseó al menos un color; False si no se
        encontró el archivo o estaba mal formado. No lanza ante ausencia o
        malformado (manejo graceful de 404/falta de store).
        """
        path = self._resolve_store_path(store_path)
        if path is None or not path.is_file():
            return False
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError):
            return False
        if not isinstance(data, dict):
            return False
        return self._parse_avatars_data(data) > 0

    def sync_store(
        self,
        client: Optional[httpx.Client] = None,
        store_url: Optional[str] = None,
    ) -> bool:
        """Descarga avatars.json de EnkaNetwork, lo guarda en el paquete y lo parsea.

        El archivo se guarda bajo
        ``packages/etl/src/zzz_hdd_etl/assets/avatars.json`` (nunca en la raíz
        del proyecto) y luego se parsea con :meth:`load_avatars_store`.

        Args:
            client: httpx.Client opcional (p. ej. con httpx.MockTransport para
                tests sin red). Si no se pasa, se crea uno temporal.
            store_url: URL de la store a descargar. Por defecto se construye a
                partir de ``base_url`` y ``DEFAULT_STORE_RELATIVE``.

        Returns:
            True si se descargó, guardó y parseó al menos un color; False en
            caso contrario.

        Raises:
            httpx.HTTPStatusError: si la respuesta no es 2xx.
            httpx.TimeoutException: si se agota el tiempo de espera.
        """
        url = store_url or f"{self.base_url}/{self.DEFAULT_STORE_RELATIVE}"
        owns_client = client is None
        client = client or httpx.Client(timeout=30.0)
        try:
            response = client.get(url)
            response.raise_for_status()
            data = response.json()
        finally:
            if owns_client:
                client.close()

        if not isinstance(data, dict):
            return False

        target_dir = Path(__file__).resolve().parent / "assets"
        target_dir.mkdir(parents=True, exist_ok=True)
        target_path = target_dir / "avatars.json"
        try:
            target_path.write_text(
                json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
            )
        except OSError:
            return False

        return self._parse_avatars_data(data) > 0

    def _resolve_store_path(self, store_path) -> Optional[Path]:
        """Resuelve la ruta del archivo avatars.json a cargar."""
        if store_path:
            p = Path(store_path).expanduser()
            return p if p.is_file() else None
        project_root = Path(__file__).resolve().parents[4]
        candidates = [
            Path.cwd() / "avatars.json",
            Path.cwd() / self.DEFAULT_STORE_RELATIVE,
            project_root / "avatars.json",
            project_root / self.DEFAULT_STORE_RELATIVE,
            Path.cwd() / "packages" / "etl" / "src" / "zzz_hdd_etl" / "assets" / "avatars.json",
            project_root / "packages" / "etl" / "src" / "zzz_hdd_etl" / "assets" / "avatars.json",
        ]
        for c in candidates:
            try:
                if c.is_file():
                    return c
            except OSError:
                continue
        return None

    def _parse_avatars_data(self, data: dict) -> int:
        """Extrae Accent, AccentExtra y Mindscape de los datos de avatars.json.

        Soporta:
        - Esquema envuelto bajo ``avatars`` / ``data``.
        - Esquema real EnkaNetwork: {id: {Colors: {Accent, AccentExtra, Mindscape}, Image: "..."}}
        - Esquema plano: {id: {accent, accentExtra, mindscape, icon, ...}}

        Devuelve la cantidad de colores acumulados.
        """
        count = 0
        containers: list[dict] = []
        if isinstance(data.get("avatars"), dict):
            containers.append(data["avatars"])
        if isinstance(data.get("data"), dict):
            containers.append(data["data"])
        # Esquema real: la raíz misma es un dict {id: entry}.
        if not containers and isinstance(data, dict) and data:
            if all(isinstance(v, dict) for v in data.values()) and any(
                self._has_color_keys(v) for v in data.values()
            ):
                containers.append(data)

        for container in containers:
            for key, entry in container.items():
                if not isinstance(entry, dict):
                    continue
                char_id = str(entry.get("id") or key)
                if not char_id:
                    continue

                colors = entry.get("Colors")
                if isinstance(colors, dict):
                    # Esquema top-level por ID: Colors con claves mayúsculas.
                    accent = self._pick(colors, ["Accent", "accent"])
                    accent_extra = self._pick(colors, ["AccentExtra", "accentExtra", "accent_extra"])
                    mindscape = self._pick(colors, ["Mindscape", "mindscape", "mindScape", "mind_scape"])
                else:
                    # Esquema plano: claves directamente en el entry.
                    accent = self._pick(entry, ["accent", "accentColor", "accent_color"])
                    accent_extra = self._pick(
                        entry, ["accentExtra", "accent_extra", "accent_extra_color"]
                    )
                    mindscape = self._pick(
                        entry, ["mindscape", "mindScape", "mind_scape"]
                    )

                if accent:
                    self.accent[char_id] = accent
                    count += 1
                if accent_extra:
                    self.accent_extra[char_id] = accent_extra
                    count += 1
                if mindscape:
                    self.mindscape[char_id] = mindscape
                    count += 1

                # Registrar iconos del personaje si los declara (para 404 beta).
                for icon_key in (
                    "icon",
                    "sideIcon",
                    "side_icon",
                    "banner",
                    "squareIcon",
                    "Image",
                ):
                    icon = entry.get(icon_key)
                    if isinstance(icon, str) and icon.strip():
                        self.register_icon(icon.strip())

        return count

    @staticmethod
    def _pick(entry: dict, keys: list[str]) -> Optional[str]:
        """Devuelve el primer valor de cadena no vacía entre las claves dadas."""
        for k in keys:
            value = entry.get(k)
            if isinstance(value, str) and value.strip():
                return value.strip()
        return None

    @staticmethod
    def _has_color_keys(entry: dict) -> bool:
        """Devuelve True si el entry (o su subdict Colors) declara al menos un color oficial."""
        color_keys = (
            "accent",
            "accentColor",
            "accent_color",
            "accentExtra",
            "accent_extra",
            "mindscape",
            "mindScape",
            "mind_scape",
            "Accent",
            "AccentExtra",
            "Mindscape",
        )
        if any(isinstance(entry.get(k), str) and entry.get(k).strip() for k in color_keys):
            return True
        colors = entry.get("Colors")
        if isinstance(colors, dict):
            return any(isinstance(colors.get(k), str) and colors.get(k).strip() for k in color_keys)
        return False

    # ---------------------------------------------------------------- icons

    def resolve_icon(self, icon: str) -> str:
        """Devuelve la URL del icono: ``<base_url>/ui/zzz/<icon>.png``.

        Si el icono no está registrado (personaje beta sin asset, 404)
        lanza ``KeyError`` para que el llamador lo maneje limpiamente.
        """
        if not isinstance(icon, str) or not icon.strip():
            raise ValueError("icon must be a non-empty string")
        icon = icon.strip()
        if icon in self._icon_urls:
            return self._icon_urls[icon]
        raise KeyError(f"Icon not found: {icon!r}")

    def register_icon(self, icon: str) -> str:
        """Registra un icono visto en avatars.json y devuelve su URL absoluta."""
        cleaned = icon.strip()
        if cleaned.startswith("/ui/zzz/") or cleaned.endswith(".png"):
            short_name = cleaned.rsplit("/", 1)[-1].removesuffix(".png")
            url = f"{self.base_url}/ui/zzz/{short_name}.png"
            self._icon_urls[short_name] = url
            self._icon_urls[cleaned] = url
            return url
        url = f"{self.base_url}/ui/zzz/{cleaned}.png"
        self._icon_urls[cleaned] = url
        return url

    def __repr__(self) -> str:
        return (
            f"EnkaAssetResolver(base_url={self.base_url!r}, "
            f"portrait_path={self.portrait_path!r}, "
            f"accent={len(self.accent)}, mindscape={len(self.mindscape)})"
        )
