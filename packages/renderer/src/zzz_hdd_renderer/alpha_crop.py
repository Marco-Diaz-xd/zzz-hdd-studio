"""alpha_crop: compute_visual_anchor para autocentrar retratos ZZZ."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class VisualAnchor:
    """Ancla visual para autocentrar un retrato."""

    bbox: tuple[int, int, int, int]
    center_x: int
    center_y: int
    width: int
    height: int


def compute_visual_anchor(image) -> VisualAnchor:
    """Calcula el ancla visual de una imagen.

    - bbox: bounding box del contenido no transparente (alpha > 10).
    - center_x / center_y: centro visual ponderado hacia la parte superior
      (torso/rostro) para autocentrar retratos irregulares.

    Args:
        image: Imagen PIL (modo RGBA preferido).

    Returns:
        VisualAnchor con bbox y centro calculados.

    Raises:
        TypeError: si image es None.
        ValueError: si la imagen tiene dimensiones cero o está totalmente
            transparente (sin contenido opaco).
    """
    if image is None:
        raise TypeError("image must not be None")

    try:
        width, height = image.size
    except Exception as exc:
        raise TypeError(f"image must be a PIL Image-like object: {exc}") from exc

    if width <= 0 or height <= 0:
        raise ValueError("image dimensions must be greater than zero")

    rgba = image.convert("RGBA")
    pixels = rgba.load()

    min_x = width
    min_y = height
    max_x = -1
    max_y = -1
    top_weight_x = 0
    top_weight_y = 0
    top_weight_total = 0

    # Tercera parte superior para el centro visual ponderado (rostro/torso).
    top_third = height // 3

    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            if a > 10:
                if x < min_x:
                    min_x = x
                if x > max_x:
                    max_x = x
                if y < min_y:
                    min_y = y
                if y > max_y:
                    max_y = y
                if y < top_third:
                    top_weight_x += x
                    top_weight_y += y
                    top_weight_total += 1

    if max_x < 0 or max_y < 0:
        # Imagen totalmente transparente: ancla por defecto (cero).
        return VisualAnchor(
            bbox=(0, 0, 0, 0),
            center_x=0,
            center_y=0,
            width=0,
            height=0,
        )

    bbox = (min_x, min_y, max_x + 1, max_y + 1)
    anchor_w = max_x + 1 - min_x
    anchor_h = max_y + 1 - min_y

    if top_weight_total > 0:
        center_x = top_weight_x // top_weight_total
        center_y = top_weight_y // top_weight_total
    else:
        # Fallback: centro geometrico del bbox.
        center_x = (min_x + max_x + 1) // 2
        center_y = (min_y + max_y + 1) // 2

    return VisualAnchor(
        bbox=bbox,
        center_x=center_x,
        center_y=center_y,
        width=anchor_w,
        height=anchor_h,
    )
