"""postprocess: generación procedural de fondo, semitono, ruido, viñeta y overlays SVG."""

from __future__ import annotations

import math
from io import BytesIO

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def _require_size(size: tuple[int, int], ctx: str) -> tuple[int, int]:
    if not isinstance(size, (tuple, list)) or len(size) != 2:
        raise ValueError(f"{ctx}: size must be a (width, height) tuple")
    w, h = int(size[0]), int(size[1])
    if w <= 0 or h <= 0:
        raise ValueError(f"{ctx}: size dimensions must be greater than zero")
    return w, h


def _require_color(color: tuple[int, int, int], ctx: str) -> tuple[int, int, int]:
    if not isinstance(color, (tuple, list)) or len(color) < 3:
        raise ValueError(f"{ctx}: color must be an (r, g, b) tuple")
    return (int(color[0]), int(color[1]), int(color[2]))


def generate_background(
    size: tuple[int, int], tint: tuple[int, int, int] = (128, 128, 128)
) -> Image.Image:
    """Genera un fondo desaturado y oscurecido (B&N oscuro) con tinte de acento.

    Args:
        size: (ancho, alto) de la imagen.
        tint: Color de acento (r, g, b) aplicado en modo fusión.

    Returns:
        Imagen PIL RGBA del tamaño solicitado.

    Raises:
        ValueError: si size tiene dimensiones cero o negativas.
    """
    w, h = _require_size(size, "generate_background")
    r, g, b = _require_color(tint, "generate_background.tint")

    arr = np.full((h, w, 3), 64, dtype=np.uint8)  # B&N oscuro
    # Tinte en modo fusión suave (screen ligero).
    tint_arr = np.array([r, g, b], dtype=np.float32)
    base = arr.astype(np.float32)
    blended = base * (tint_arr / 255.0) * 0.35 + base * 0.65
    arr = np.clip(blended, 0, 255).astype(np.uint8)

    img = Image.fromarray(arr, mode="RGB").convert("RGBA")
    return img


def generate_halftone(
    size: tuple[int, int],
    frequency: int = 3,
    angle: float = 45.0,
    opacity: float = 0.04,
) -> Image.Image:
    """Genera un patrón de semitonos (halftone) sutil para estética New Eridu.

    Args:
        size: (ancho, alto) de la imagen.
        frequency: Frecuencia del patrón (pixeles por punto).
        angle: Ángulo del patrón en grados.
        opacity: Opacidad del semitono (0.0-1.0).

    Returns:
        Imagen PIL L (escala de grises) del tamaño solicitado.
    """
    w, h = _require_size(size, "generate_halftone")
    frequency = max(1, int(frequency))
    angle_rad = math.radians(float(angle))
    cx, cy = w / 2.0, h / 2.0

    xs = np.arange(w, dtype=np.float32)
    ys = np.arange(h, dtype=np.float32)
    xx, yy = np.meshgrid(xs, ys)

    xr = (xx - cx) * math.cos(angle_rad) + (yy - cy) * math.sin(angle_rad)
    yr = -(xx - cx) * math.sin(angle_rad) + (yy - cy) * math.cos(angle_rad)

    grid = np.sqrt(xr**2 + yr**2)
    pattern = (np.sin(grid * (2 * math.pi / frequency)) + 1.0) / 2.0
    pattern = (pattern * 255).astype(np.uint8)

    img = Image.fromarray(pattern, mode="L")
    if opacity < 1.0:
        alpha = (np.ones((h, w), dtype=np.uint8) * int(opacity * 255))
        img = img.convert("RGBA")
        arr = np.array(img)
        arr[:, :, 3] = alpha
        img = Image.fromarray(arr, mode="RGBA")
    else:
        img = img.convert("RGBA")
    return img


def generate_noise(
    size: tuple[int, int], intensity: float = 4.0
) -> Image.Image:
    """Genera granulado / ruido fílmico sutil.

    Args:
        size: (ancho, alto) de la imagen.
        intensity: Intensidad del ruido (0.0-10.0).

    Returns:
        Imagen PIL RGBA del tamaño solicitado.

    Raises:
        ValueError: si intensity está fuera de [0, 10].
    """
    w, h = _require_size(size, "generate_noise")
    intensity = float(intensity)
    if intensity < 0.0 or intensity > 10.0:
        raise ValueError("noise intensity must be in [0, 10]")

    noise = np.random.randint(0, 256, (h, w, 3), dtype=np.uint8)
    scale = intensity / 10.0
    arr = noise.astype(np.float32) * scale
    arr = np.clip(arr, 0, 255).astype(np.uint8)

    img = Image.fromarray(arr, mode="RGB").convert("RGBA")
    alpha = np.full((h, w), 60, dtype=np.uint8)  # baja opacidad
    arr_rgba = np.array(img)
    arr_rgba[:, :, 3] = alpha
    return Image.fromarray(arr_rgba, mode="RGBA")


def generate_viñeta(
    size: tuple[int, int],
    inner_strength: float = 30.0,
    outer_strength: float = 50.0,
) -> Image.Image:
    """Genera una viñeta radial dual (separación de fondo + contraste general).

    Args:
        size: (ancho, alto) de la imagen.
        inner_strength: Fuerza de la viñeta interior (0.0-100.0).
        outer_strength: Fuerza de la viñeta exterior (0.0-100.0).

    Returns:
        Imagen PIL L (máscara de viñeta) del tamaño solicitado.

    Raises:
        ValueError: si las fuerzas son negativas.
    """
    w, h = _require_size(size, "generate_viñeta")
    inner_strength = float(inner_strength)
    outer_strength = float(outer_strength)
    if inner_strength < 0.0 or outer_strength < 0.0:
        raise ValueError("viñeta strengths must be non-negative")

    cx, cy = w / 2.0, h / 2.0
    max_dist = math.hypot(cx, cy)

    xs = np.arange(w, dtype=np.float32)
    ys = np.arange(h, dtype=np.float32)
    xx, yy = np.meshgrid(xs, ys)
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / max_dist

    # Viñeta interior más suave, exterior más marcada.
    vignette = np.clip(
        dist * inner_strength + dist**2 * outer_strength, 0, 255
    ).astype(np.uint8)

    return Image.fromarray(vignette, mode="L")


def generate_overlays(
    size: tuple[int, int],
    color: tuple[int, int, int] = (255, 255, 255),
    pattern: str = "chips",
) -> Image.Image:
    """Genera overlays SVG procedurales (chispas/notas + patrón glitch/CRT sutil).

    Args:
        size: (ancho, alto) de la imagen.
        color: Color de los overlays (r, g, b).
        pattern: Tipo de patrón ("chips", "glitch", "crt").

    Returns:
        Imagen PIL RGBA del tamaño solicitado.
    """
    w, h = _require_size(size, "generate_overlays")
    r, g, b = _require_color(color, "generate_overlays.color")

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    if pattern == "chips":
        # Chispas/notas pequeñas del color del agente.
        for i in range(0, w, max(1, w // 40)):
            for j in range(0, h, max(1, h // 40)):
                draw.ellipse(
                    [i, j, i + 2, j + 2],
                    fill=(r, g, b, 60),
                )
    elif pattern == "glitch":
        # Líneas horizontales del patrón glitch/CRT.
        for y in range(0, h, 4):
            draw.line([(0, y), (w, y)], fill=(r, g, b, 20), width=1)
    elif pattern == "crt":
        # Escaneado CRT sutil.
        for y in range(0, h, 2):
            draw.line([(0, y), (w, y)], fill=(r, g, b, 15), width=1)
    else:
        # Default: chips.
        for i in range(0, w, max(1, w // 40)):
            for j in range(0, h, max(1, h // 40)):
                draw.ellipse(
                    [i, j, i + 2, j + 2],
                    fill=(r, g, b, 60),
                )

    return img
