"""highlighter: highlight_passive_es para resaltado semántico de texto en español ZZZ."""

from __future__ import annotations

import html as html_module
import re

ATTRIBUTES = (
    "Daño Eléctrico",
    "Daño de Fuego",
    "Daño de Hielo",
    "Daño Físico",
    "Daño Etéreo",
    "Daño de Viento",
    "Etéreo",
    "Fuego",
    "Hielo",
    "Físico",
    "Viento",
    "Eléctrico",
)

MECHANICS = (
    "Habilidad Adicional",
    "Técnica Definitiva",
    "Aturdimiento",
    "Anomalía",
    "Energía",
    "Tasa CRIT",
    "Daño CRIT",
    "Impacto",
    "Penetración",
    "Maestría de Anomalía",
    "Tasa de Anomalía",
)

_PCT_RE = r"\d+(?:[.,]\d+)?\s*%"
_DUR_RE = r"\b\d+(?:[.,]\d+)?\s*s(?:eg(?:undos?)?)?\b"


def _build_token_regex() -> re.Pattern[str]:
    attrs = "|".join(re.escape(a) for a in sorted(ATTRIBUTES, key=len, reverse=True))
    mechs = "|".join(re.escape(m) for m in sorted(MECHANICS, key=len, reverse=True))
    pattern = (
        f"(?P<pct>{_PCT_RE})"
        f"|(?P<dur>{_DUR_RE})"
        f"|(?P<attr>{attrs})"
        f"|(?P<mech>{mechs})"
    )
    return re.compile(pattern, re.IGNORECASE)


_TOKEN_RE = _build_token_regex()


def highlight_passive_es(text: str) -> str:
    """Resalta semánticamente un texto de pasiva en español ZZZ en una sola pasada segura.

    Escapa HTML inseguro y envuelve porcentajes, duraciones, atributos elementales
    y mecánicas clave en etiquetas <span>.
    """
    if text is None:
        raise TypeError("text must not be None")
    if not isinstance(text, str):
        raise TypeError(f"text must be a str, got {type(text).__name__}")
    if not text.strip():
        raise ValueError("text must not be empty")

    escaped = html_module.escape(text, quote=True)

    def _replace(match: re.Match[str]) -> str:
        val = match.group(0)
        if match.lastgroup == "pct":
            cls = "highlight-pct"
        elif match.lastgroup == "dur":
            cls = "highlight-duration"
        elif match.lastgroup == "attr":
            cls = "highlight-attribute"
        else:
            cls = "highlight-mechanic"
        return f'<span class="{cls}">{val}</span>'

    return _TOKEN_RE.sub(_replace, escaped)
