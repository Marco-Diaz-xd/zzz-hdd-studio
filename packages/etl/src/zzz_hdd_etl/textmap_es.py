"""textmap_es: SpanishTextMap con TextMap_ESTemplateTb + Overwrite prioritario y sanitize_game_markup."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Optional


def sanitize_game_markup(text: str) -> str:
    """Limpia etiquetas de marcado de juego (Unity rich text) de un texto.

    Elimina:
    - Etiquetas ``<color=#...>`` y ``</color>``
    - Etiquetas básicas ``<b>``, ``</b>``, ``<i>``, ``</i>``, ``<u>``, ``</u>``
    - Marcadores de negrita ``**`` y ``__``

    Preserva:
    - Tildes y caracteres especiales del español
    - El contenido textual real

    Args:
        text: Texto que puede contener marcado de juego.

    Returns:
        Texto limpio sin etiquetas de marcado.
    """
    if not text:
        return text

    result = re.sub(r"</color>", "", text)
    result = re.sub(r"<color[^>]*>", "", result)
    result = re.sub(r"</?[biu]>", "", result)
    result = re.sub(r"<IconMap:[^>]*>", "", result)
    result = result.replace("{M#r}{F#ra}", "r/ra").replace("{M#}{F#a}", "a")
    result = result.replace("\u00a0", " ")
    result = result.replace("**", "").replace("__", "")
    result = re.sub(r"\s+", " ", result).strip()

    return result


# Glosario determinista ZZZ usado como fallback cuando una entrada beta
# aún no existe en TextMap.
ZZZ_GLOSSARY: dict[str, str] = {
    "anomalia": "Anomalía",
    "aturdimiento": "Aturdimiento",
    "energia": "Energía",
    "tasa_crit": "Tasa CRIT",
    "dano_crit": "Daño CRIT",
    "dano_electrico": "Daño Eléctrico",
    "etereo": "Etéreo",
    "fuego": "Fuego",
    "hielo": "Hielo",
    "fisico": "Físico",
    "viento": "Viento",
    "impacto": "Impacto",
    "penetracion": "Penetración",
}


class SpanishTextMap:
    """Carga mapas de texto en español de ZZZ.

    Carga TextMap_ESTemplateTb.json y opcionalmente
    TextMap_ESOverwriteTemplateTb.json; el Overwrite tiene prioridad sobre
    el Template cuando ambas tienen la misma clave.

    Attributes:
        template_path: Ruta del archivo de plantilla resuelta.
        overwrite_path: Ruta del archivo de sobrescritura resuelta (None si no se usó).
        template: Diccionario cargado de la plantilla (vacío si faltaba el archivo).
        overwrite: Diccionario cargado de la sobrescritura (None si no se usó).
    """

    def __init__(self, template_path: str, overwrite_path: Optional[str] = None):
        """Inicializa SpanishTextMap.

        Args:
            template_path: Ruta al archivo JSON de plantilla (obligatorio).
            overwrite_path: Ruta al archivo JSON de sobrescritura (opcional).

        Raises:
            ValueError: si template_path es None o vacío.
            json.JSONDecodeError: si el archivo de plantilla no es JSON válido.
        """
        if not isinstance(template_path, str) or not template_path.strip():
            raise ValueError("template_path must be a non-empty string")

        self.template_path = Path(template_path).expanduser().resolve()
        if not self.template_path.is_file():
            raise FileNotFoundError(
                f"TextMap template not found: {self.template_path}"
            )
        self.template = self._load_json(self.template_path)

        self.overwrite_path: Optional[Path] = None
        self.overwrite: Optional[dict[str, Any]] = None
        if overwrite_path:
            if not isinstance(overwrite_path, str) or not overwrite_path.strip():
                raise ValueError("overwrite_path must be a non-empty string")
            overwrite_resolved = Path(overwrite_path).expanduser().resolve()
            if overwrite_resolved.is_file():
                self.overwrite_path = overwrite_resolved
                self.overwrite = self._load_json(overwrite_resolved)

        self._merged: Optional[dict[str, Any]] = None

    def _load_json(self, path: Path) -> dict[str, Any]:
        """Carga y parsea un archivo JSON de TextMap.

        Raises:
            FileNotFoundError: si el archivo no existe.
            json.JSONDecodeError: si el contenido no es JSON válido.
        """
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Estructura real de ZenlessData: {"TextMap": {"TextMap_ES": {clave: valor}}}
        # o EnkaNetwork locs.json: {"es": {clave: valor}, "en": {...}}
        if isinstance(data, dict) and "TextMap" in data:
            inner = data["TextMap"]
            if isinstance(inner, dict):
                for value in inner.values():
                    if isinstance(value, dict):
                        return value
                return inner
        if isinstance(data, dict) and isinstance(data.get("es"), dict):
            return data["es"]
        if not isinstance(data, dict):
            raise json.JSONDecodeError("TextMap must be a JSON object", "", 0)
        return data

    @property
    def merged(self) -> dict[str, Any]:
        """Diccionario combinado (Overwrite tiene prioridad sobre Template)."""
        if self._merged is None:
            merged: dict[str, Any] = dict(self.template)
            if self.overwrite:
                merged.update(self.overwrite)
            self._merged = merged
        return self._merged

    def get_text(self, key: str, default: Any = None) -> Any:
        """Devuelve el texto localizado para una clave.

        Busca primero en el mapa combinado y, si no existe, aplica el
        glosario determinista ZZZ como fallback para entradas beta.

        Args:
            key: Clave de búsqueda.
            default: Valor devuelto si no se encuentra la clave.

        Returns:
            Texto localizado o default.
        """
        value = self.merged.get(key)
        if value is None:
            value = ZZZ_GLOSSARY.get(key)
        if value is None:
            return default
        return value

    def render(self, key: str, default: Any = None) -> str:
        """Devuelve el texto localizado para una clave con marcado limpiado."""
        text = self.get_text(key, default)
        return self.sanitize_game_markup(str(text))

    @staticmethod
    def sanitize_game_markup(text: str) -> str:
        """Limpia etiquetas de marcado de juego de un texto (acceso desde instancia)."""
        return sanitize_game_markup(text)

    def __getitem__(self, key: str) -> Any:
        return self.get_text(key)

    def __contains__(self, key: str) -> bool:
        return key in self.merged

    def __repr__(self) -> str:
        n_template = len(self.template)
        n_overwrite = len(self.overwrite) if self.overwrite else 0
        return (
            f"SpanishTextMap(template_keys={n_template}, "
            f"overwrite_keys={n_overwrite}, "
            f"merged_keys={len(self.merged)})"
        )
