"""png_export: exportación determinista de PNG vía Playwright Chromium (con fallback Pillow)."""

from __future__ import annotations

import hashlib
import tempfile
from pathlib import Path
from typing import Any, Optional

from PIL import Image, ImageDraw


def _require_nonempty_str(value, name: str) -> str:
    if value is None:
        raise TypeError(f"{name} must not be None")
    if not isinstance(value, str):
        raise TypeError(f"{name} must be a str, got {type(value).__name__}")
    if not value.strip():
        raise ValueError(f"{name} must not be empty")
    return value


def _require_mode(value, name: str) -> str:
    if value is None:
        raise TypeError(f"{name} must not be None")
    if not isinstance(value, str):
        raise TypeError(f"{name} must be a str, got {type(value).__name__}")
    if not value.strip():
        raise ValueError(f"{name} must not be empty")
    return value.strip()


def _placeholder_png(
    size: tuple[int, int],
    identifier: str,
    mode: str,
    style: str,
    accent: str = "#FF0000",
) -> Image.Image:
    """Genera un PNG determinista cuando Playwright/Chromium no está disponible."""
    w, h = size
    digest = hashlib.sha256(f"{identifier}:{mode}:{style}".encode("utf-8")).hexdigest()
    r, g, b = int(digest[0:2], 16), int(digest[2:4], 16), int(digest[4:6], 16)
    img = Image.new("RGB", (w, h), (r // 3, g // 3, b // 3))
    draw = ImageDraw.Draw(img)
    draw.rectangle([24, 24, w - 24, h - 24], outline=accent, width=4)
    draw.text((48, 48), f"{identifier}", fill=(255, 255, 255))
    draw.text((48, 84), f"{mode} / {style}", fill=(200, 220, 255))
    return img


def _find_chromium_executable() -> Optional[str]:
    """Locate an installed Chromium/chrome-headless-shell binary without forcing downloads."""
    import os
    import shutil

    env_bin = os.environ.get("ZZZ_CHROMIUM_PATH")
    if env_bin and Path(env_bin).is_file():
        return env_bin

    ms_cache = Path.home() / ".cache" / "ms-playwright"
    if ms_cache.is_dir():
        for pattern in (
            "chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell",
            "chromium-*/chrome-linux/chrome",
            "chromium-*/chrome-linux64/chrome",
        ):
            matches = sorted(ms_cache.glob(pattern), reverse=True)
            if matches:
                return str(matches[0])

    for candidate in ("chromium", "chromium-browser", "google-chrome"):
        found = shutil.which(candidate)
        if found:
            return found
    return None


def _export_with_playwright(
    html: str,
    size: tuple[int, int],
    output_path: Path,
) -> bool:
    """Renderiza HTML a PNG usando Chromium headless secuencial (--disable-dev-shm-usage)."""
    import os

    try:
        from playwright.sync_api import sync_playwright  # type: ignore
    except Exception:
        return False

    output_path.parent.mkdir(parents=True, exist_ok=True)
    browser = None
    exe_path = _find_chromium_executable()
    try:
        with sync_playwright() as p:
            launch_kwargs: dict[str, Any] = {
                "headless": True,
                "args": ["--disable-dev-shm-usage", "--no-sandbox"],
                "env": {**os.environ, "TMPDIR": "/tmp"},
            }
            if exe_path:
                launch_kwargs["executable_path"] = exe_path
            try:
                browser = p.chromium.launch(**launch_kwargs)
            except Exception:
                # Fallback to Playwright default path if explicit path failed.
                launch_kwargs.pop("executable_path", None)
                browser = p.chromium.launch(**launch_kwargs)
            page = browser.new_page(viewport={"width": size[0], "height": size[1]})
            page.set_content(html, wait_until="load")
            page.screenshot(path=str(output_path), full_page=False)
            browser.close()
            browser = None
        return output_path.is_file()
    except Exception:
        return False
    finally:
        if browser is not None:
            try:
                browser.close()
            except Exception:
                pass


def _save_png(img: Image.Image, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(str(output_path), format="PNG")


def export_passive_png(
    identifier: str,
    mode: str = "passive",
    style: str = "editorial",
    image_path: str | None = None,
    accent_color: str = "#FF0000",
    text: str = "",
    agent_name: str = "",
    element: str = "Eléctrico",
    specialty: str = "Aturdimiento",
    faction: str = "New Eridu",
    watermark: str = "",
    font_path: Optional[str] = None,
    offset_x: int = 0,
    offset_y: int = 0,
    width: int = 1920,
    height: int = 1080,
    out_dir: str | None = None,
    use_playwright: bool = True,
) -> dict[str, Any]:
    """Exporta una infografía de pasiva a PNG determinista (default 1920x1080)."""
    _require_nonempty_str(identifier, "identifier")
    _require_mode(mode, "mode")
    _require_mode(style, "style")

    from .template import generate_passive_card

    html = generate_passive_card(
        image_path=image_path or "assets/portrait.png",
        mode=mode,
        accent_color=accent_color,
        style=style,
        text=text,
        agent_name=agent_name or identifier,
        element=element,
        specialty=specialty,
        faction=faction,
        watermark=watermark,
        font_path=font_path,
        offset_x=offset_x,
        offset_y=offset_y,
        width=width,
        height=height,
    )
    size = (width, height)
    output_dir = Path(out_dir) if out_dir else Path(tempfile.mkdtemp(prefix="zzz-card-"))
    safe_id = "".join(c if c.isalnum() or c in "-_" else "_" for c in identifier)[:40]
    output_path = output_dir / f"{safe_id}-{mode}-{style}-passive.png"

    rendered_playwright = False
    if use_playwright:
        rendered_playwright = _export_with_playwright(html, size, output_path)
    if not rendered_playwright:
        img = _placeholder_png(size, identifier, mode, style, accent_color)
        _save_png(img, output_path)

    return {
        "path": str(output_path),
        "identifier": identifier,
        "mode": mode,
        "style": style,
        "size": size,
        "backend": "playwright" if rendered_playwright else "pillow",
    }


def export_thumbnail_png(
    identifier: str,
    mode: str = "thumbnail",
    style: str = "editorial",
    image_path: str | None = None,
    accent_color: str = "#FF0000",
    title: str = "GUÍA DEFINITIVA",
    subtitle: str = "",
    wengine_name: str = "",
    discs_name: str = "",
    mindscape_path: Optional[str] = None,
    watermark: str = "",
    font_path: Optional[str] = None,
    offset_x: int = 0,
    offset_y: int = 0,
    width: int = 1280,
    height: int = 720,
    out_dir: str | None = None,
    use_playwright: bool = True,
) -> dict[str, Any]:
    """Exporta una miniatura estilo ZZZ (Indexcast #1) a PNG determinista (default 1280x720)."""
    _require_nonempty_str(identifier, "identifier")
    _require_mode(mode, "mode")
    _require_mode(style, "style")

    from .template import generate_thumbnail_card

    html = generate_thumbnail_card(
        image_path=image_path or "assets/portrait.png",
        mode=mode,
        accent_color=accent_color,
        style=style,
        title=title,
        subtitle=subtitle,
        wengine_name=wengine_name,
        discs_name=discs_name,
        mindscape_path=mindscape_path,
        watermark=watermark,
        font_path=font_path,
        offset_x=offset_x,
        offset_y=offset_y,
        width=width,
        height=height,
    )
    size = (width, height)
    output_dir = Path(out_dir) if out_dir else Path(tempfile.mkdtemp(prefix="zzz-card-"))
    safe_id = "".join(c if c.isalnum() or c in "-_" else "_" for c in identifier)[:40]
    output_path = output_dir / f"{safe_id}-{mode}-{style}-thumbnail.png"

    rendered_playwright = False
    if use_playwright:
        rendered_playwright = _export_with_playwright(html, size, output_path)
    if not rendered_playwright:
        img = _placeholder_png(size, identifier, mode, style, accent_color)
        _save_png(img, output_path)

    return {
        "path": str(output_path),
        "identifier": identifier,
        "mode": mode,
        "style": style,
        "size": size,
        "backend": "playwright" if rendered_playwright else "pillow",
    }
