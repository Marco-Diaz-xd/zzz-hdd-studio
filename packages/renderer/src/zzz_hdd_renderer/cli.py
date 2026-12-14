"""cli: zzz-card — exporta infografías y miniaturas ZZZ en PNG."""

from __future__ import annotations

import argparse

from .png_export import export_passive_png, export_thumbnail_png


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="zzz-card", description="Exporta PNG determinista de infografías y miniaturas ZZZ"
    )
    parser.add_argument("identifier", help="ID, nombre o URL de GachaBase del agente")
    parser.add_argument(
        "--mode",
        choices=["passive", "thumbnail"],
        default="passive",
        help="Modo de render (default: passive)",
    )
    parser.add_argument(
        "--style",
        choices=["editorial", "dreamy", "glitch"],
        default="editorial",
        help="Estilo visual (default: editorial)",
    )
    parser.add_argument("--out", default=None, help="Directorio de salida")
    parser.add_argument("--accent-color", default="#AECE32", help="Color de acento hex")
    parser.add_argument("--image-path", default=None, help="Ruta local al retrato del agente")
    parser.add_argument("--text", default="", help="Texto en español de la pasiva")
    parser.add_argument("--agent-name", default="", help="Nombre visible del agente")
    parser.add_argument("--element", default="Eléctrico", help="Atributo elemental")
    parser.add_argument("--specialty", default="Aturdimiento", help="Especialidad / Rol")
    parser.add_argument("--faction", default="New Eridu", help="Facción del agente")
    parser.add_argument("--title", default="GUÍA DEFINITIVA", help="Título miniatura")
    parser.add_argument("--subtitle", default="", help="Subtítulo miniatura")
    parser.add_argument("--wengine", default="", help="Nombre de W-Engine destacado")
    parser.add_argument("--discs", default="", help="Set de Drive Discs destacado")
    parser.add_argument("--mindscape-path", default=None, help="Arte M6/Mindscape opcional")
    parser.add_argument("--watermark", default="", help="Marca de agua opcional")
    parser.add_argument("--font-path", default=None, help="Ruta opcional a fuente .ttf local")
    parser.add_argument("--offset-x", type=int, default=0, help="Ajuste manual X en px")
    parser.add_argument("--offset-y", type=int, default=0, help="Ajuste manual Y en px")
    parser.add_argument("--width", type=int, default=0, help="Ancho opcional en px")
    parser.add_argument("--height", type=int, default=0, help="Alto opcional en px")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.mode == "passive":
        result = export_passive_png(
            identifier=args.identifier,
            mode=args.mode,
            style=args.style,
            image_path=args.image_path,
            accent_color=args.accent_color,
            text=args.text,
            agent_name=args.agent_name,
            element=args.element,
            specialty=args.specialty,
            faction=args.faction,
            watermark=args.watermark,
            font_path=args.font_path,
            offset_x=args.offset_x,
            offset_y=args.offset_y,
            width=args.width or 1920,
            height=args.height or 1080,
            out_dir=args.out,
        )
    else:
        result = export_thumbnail_png(
            identifier=args.identifier,
            mode=args.mode,
            style=args.style,
            image_path=args.image_path,
            accent_color=args.accent_color,
            title=args.title,
            subtitle=args.subtitle,
            wengine_name=args.wengine,
            discs_name=args.discs,
            mindscape_path=args.mindscape_path,
            watermark=args.watermark,
            font_path=args.font_path,
            offset_x=args.offset_x,
            offset_y=args.offset_y,
            width=args.width or 1280,
            height=args.height or 720,
            out_dir=args.out,
        )

    print(
        f"zzz-card {args.mode} ({result['backend']}) -> {result['path']} "
        f"({result['size'][0]}x{result['size'][1]})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
