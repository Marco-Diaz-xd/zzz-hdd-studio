"""template: generación de HTML cards (passive y thumbnail) estilo ZZZ Indexcast."""

from __future__ import annotations

import base64
import html as html_module
import mimetypes
from pathlib import Path
from typing import Optional

from PIL import Image

from .alpha_crop import compute_visual_anchor
from .highlighter import highlight_passive_es

_TEMPLATES_DIR = Path(__file__).resolve().parents[2] / "templates"


def _require_nonempty_str(value, name: str) -> str:
    if value is None:
        raise TypeError(f"{name} must not be None")
    if not isinstance(value, str):
        raise TypeError(f"{name} must be a str, got {type(value).__name__}")
    if not value.strip():
        raise ValueError(f"{name} must not be empty")
    return value


def _require_hex_color(value, name: str) -> str:
    if value is None:
        raise TypeError(f"{name} must not be None")
    if not isinstance(value, str):
        raise TypeError(f"{name} must be a str, got {type(value).__name__}")
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"{name} must not be empty")
    return cleaned


def _to_image_src(image_path: str) -> str:
    """Convierte ruta local existente a data URI para render fiable en Playwright."""
    p = Path(image_path)
    if p.is_file():
        mime, _ = mimetypes.guess_type(str(p))
        mime = mime or "image/png"
        b64 = base64.b64encode(p.read_bytes()).decode("ascii")
        return f"data:{mime};base64,{b64}"
    return html_module.escape(image_path, quote=True)


def _compute_anchor_pct(image_path: str) -> tuple[float, float, float]:
    """Calcula porcentajes de encuadre automático usando el canal alfa si existe archivo local."""
    p = Path(image_path)
    if not p.is_file():
        return 50.0, 35.0, 1.0
    try:
        with Image.open(p) as im:
            w, h = im.size
            anchor = compute_visual_anchor(im)
            if anchor.width > 0 and anchor.height > 0:
                ax = round((anchor.center_x / max(1, w)) * 100.0, 2)
                ay = round((anchor.center_y / max(1, h)) * 100.0, 2)
                fill_h = anchor.height / max(1, h)
                scale = round(min(1.25, max(0.95, 0.88 / max(fill_h, 0.5))), 2)
                return ax, ay, scale
    except Exception:
        pass
    return 50.0, 35.0, 1.0


def _build_font_css(font_path: Optional[str]) -> tuple[str, str]:
    """Genera @font-face local opcional sin distribuir fuentes con copyright."""
    default_stack = "'Space Grotesk', 'Anton', 'DejaVu Sans', system-ui, sans-serif"
    if not font_path:
        return "", default_stack
    p = Path(font_path)
    if not p.is_file():
        return "", default_stack
    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
    css = (
        "@font-face { font-family: 'ZZZLocalFont'; "
        f"src: url('data:font/ttf;base64,{b64}'); font-display: swap; }}"
    )
    return css, f"'ZZZLocalFont', {default_stack}"


def _build_procedural_overlay_svg(accent_color: str, style: str) -> str:
    """Genera chispas o scanlines glitch procedurales en SVG sin descargas externas."""
    accent = html_module.escape(accent_color, quote=True)
    if style == "glitch":
        lines = "".join(
            f'<rect x="{(i * 173) % 1600}" y="{(i * 97) % 1020}" '
            f'width="{120 + (i * 41) % 360}" height="3" fill="{accent}" opacity="0.24"/>'
            for i in range(18)
        )
        return (
            '<svg class="overlay-svg glitch-layer" viewBox="0 0 1920 1080" preserveAspectRatio="none">'
            f"{lines}</svg>"
        )
    sparks = "".join(
        f'<circle cx="{(i * 157 + 90) % 1840}" cy="{(i * 113 + 70) % 1000}" '
        f'r="{2 + (i % 4)}" fill="{accent}" opacity="{0.25 + (i % 3) * 0.15:.2f}"/>'
        for i in range(26)
    )
    return (
        '<svg class="overlay-svg" viewBox="0 0 1920 1080" preserveAspectRatio="none">'
        f"{sparks}</svg>"
    )


def _load_template(filename: str) -> str:
    return (_TEMPLATES_DIR / filename).read_text(encoding="utf-8")


def generate_passive_card(
    image_path: str,
    mode: str = "passive",
    accent_color: str = "#FF0000",
    style: str = "editorial",
    text: str = "",
    agent_name: str = "Agente ZZZ",
    element: str = "Eléctrico",
    specialty: str = "Aturdimiento",
    faction: str = "New Eridu",
    watermark: str = "",
    font_path: Optional[str] = None,
    offset_x: int = 0,
    offset_y: int = 0,
    width: int = 1920,
    height: int = 1080,
) -> str:
    """Genera el HTML completo de la infografía de pasiva en español (1920x1080)."""
    _require_nonempty_str(image_path, "image_path")
    accent = _require_hex_color(accent_color, "accent_color")
    style = (style or "editorial").strip()

    image_src = _to_image_src(image_path)
    ax, ay, scale = _compute_anchor_pct(image_path)
    font_css, font_stack = _build_font_css(font_path)
    overlay_svg = _build_procedural_overlay_svg(accent, style)

    passive_html = (
        highlight_passive_es(text)
        if isinstance(text, str) and text.strip()
        else "<i>Sin descripción disponible.</i>"
    )
    ghost_html = (
        f'<img class="ghost-silhouette" src="{image_src}" alt="">'
        if image_src
        else ""
    )

    tpl = _load_template("passive_card.html")
    replacements = {
        "{{CUSTOM_FONT_CSS}}": font_css,
        "{{FONT_STACK}}": font_stack,
        "{{WIDTH}}": str(width),
        "{{HEIGHT}}": str(height),
        "{{ACCENT}}": html_module.escape(accent, quote=True),
        "{{STYLE}}": html_module.escape(style, quote=True),
        "{{BG_IMAGE_CSS}}": f"url('{image_src}')" if image_src.startswith("data:") else "none",
        "{{AGENT_NAME}}": html_module.escape(agent_name or "Agente ZZZ", quote=True),
        "{{GHOST_HTML}}": ghost_html,
        "{{IMAGE_SRC}}": image_src,
        "{{ANCHOR_X}}": str(ax),
        "{{ANCHOR_Y}}": str(ay),
        "{{OFFSET_X}}": str(int(offset_x)),
        "{{OFFSET_Y}}": str(int(offset_y)),
        "{{SCALE}}": str(scale),
        "{{OVERLAY_SVG}}": overlay_svg,
        "{{ELEMENT}}": html_module.escape(element or "N/A", quote=True),
        "{{SPECIALTY}}": html_module.escape(specialty or "N/A", quote=True),
        "{{FACTION}}": html_module.escape(faction or "N/A", quote=True),
        "{{PASSIVE_HTML}}": passive_html,
        "{{WATERMARK}}": html_module.escape(watermark or "", quote=True),
    }
    for key, val in replacements.items():
        tpl = tpl.replace(key, val)
    return tpl


def generate_thumbnail_card(
    image_path: str,
    mode: str = "thumbnail",
    accent_color: str = "#FF0000",
    style: str = "editorial",
    title: str = "GUÍA DEFINITIVA",
    subtitle: str = "",
    bg_word: str = "",
    wengine_name: str = "",
    discs_name: str = "",
    mindscape_path: Optional[str] = None,
    watermark: str = "",
    font_path: Optional[str] = None,
    offset_x: int = 0,
    offset_y: int = 0,
    width: int = 1280,
    height: int = 720,
) -> str:
    """Genera el HTML completo de miniatura estilo ZZZ (Indexcast #1) con degradado 3 tonos y kerning."""
    _require_nonempty_str(image_path, "image_path")
    accent = _require_hex_color(accent_color, "accent_color")
    style = (style or "editorial").strip()

    image_src = _to_image_src(image_path)
    mindscape_src = _to_image_src(mindscape_path) if mindscape_path else image_src
    ax, ay, scale = _compute_anchor_pct(image_path)
    font_css, font_stack = _build_font_css(font_path)
    overlay_svg = _build_procedural_overlay_svg(accent, style)

    gear_items: list[str] = []
    if wengine_name.strip():
        gear_items.append(
            '<div class="gear-pill"><div class="gear-label">W-ENGINE</div>'
            f'<div class="gear-value">{html_module.escape(wengine_name.strip())}</div></div>'
        )
    if discs_name.strip():
        gear_items.append(
            '<div class="gear-pill"><div class="gear-label">DRIVE DISCS</div>'
            f'<div class="gear-value">{html_module.escape(discs_name.strip())}</div></div>'
        )
    gear_html = f'<div class="gear-row">{"".join(gear_items)}</div>' if gear_items else ""

    safe_title = html_module.escape(title or "GUÍA DEFINITIVA", quote=True)
    safe_bg_word = html_module.escape((bg_word or title or "ZENLESS").split()[0], quote=True)

    tpl = _load_template("thumbnail_card.html")
    replacements = {
        "{{CUSTOM_FONT_CSS}}": font_css,
        "{{FONT_STACK}}": font_stack,
        "{{WIDTH}}": str(width),
        "{{HEIGHT}}": str(height),
        "{{ACCENT}}": html_module.escape(accent, quote=True),
        "{{STYLE}}": html_module.escape(style, quote=True),
        "{{BG_IMAGE_CSS}}": f"url('{image_src}')" if image_src.startswith("data:") else "none",
        "{{MINDSCAPE_CSS}}": f"url('{mindscape_src}')" if mindscape_src.startswith("data:") else "none",
        "{{BG_WORD}}": safe_bg_word,
        "{{IMAGE_SRC}}": image_src,
        "{{ANCHOR_X}}": str(ax),
        "{{ANCHOR_Y}}": str(ay),
        "{{OFFSET_X}}": str(int(offset_x)),
        "{{OFFSET_Y}}": str(int(offset_y)),
        "{{SCALE}}": str(scale),
        "{{OVERLAY_SVG}}": overlay_svg,
        "{{TITLE}}": safe_title,
        "{{SUBTITLE}}": html_module.escape(subtitle or "GUÍA DEFINITIVA · ZZZ", quote=True),
        "{{GEAR_HTML}}": gear_html,
        "{{WATERMARK}}": html_module.escape(watermark or "", quote=True),
    }
    for key, val in replacements.items():
        tpl = tpl.replace(key, val)
    return tpl
