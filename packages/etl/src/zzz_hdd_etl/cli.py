"""cli: zzz-etl sync / inspect.

Flujo real de sincronización:
NanokaClient + SpanishTextMap + EnkaAssetResolver + builder + beta_diff.

Subcomandos:
- zzz-etl sync --version <ver> --out <dir> --cache-dir <dir> --mock-sample
- zzz-etl inspect --file <path>
"""

from __future__ import annotations

import argparse
import json
import tempfile
from dataclasses import asdict
from pathlib import Path
from typing import Any, Optional

import httpx

from .beta_diff import compute_diff, export_changelog
from .builder import build_agents, build_wengines, export_records
from .enka_assets import EnkaAssetResolver
from .nanoka_client import NanokaClient
from .textmap_es import SpanishTextMap


# --------------------------------------------------------------------------- datos de muestra (mock, sin red)


MOCK_MANIFEST: dict[str, Any] = {
    "version": "mock-1.0",
    "character": "/zzz/mock-1.0/character.json",
    "weapon": "/zzz/mock-1.0/weapon.json",
}

MOCK_CHARACTERS: dict[str, Any] = {
    "1011": {
        "id": "1011",
        "name": "Anby",
        "element_type": {"name": "Electric"},
        "camp": {"name": "Belobog Industries"},
        "rarity": 4,
        "hit_type": "Stun",
        "stats": {"atk": 80, "def": 40},
        "additionalAbilityRules": {
            "sameFaction": True,
            "attributes": ["Daño Eléctrico"],
            "specialties": ["Aturdimiento"],
        },
    },
    "1211": {
        "id": "1211",
        "name": "Billy Kid",
        "element_type": {"name": "Fire"},
        "camp": {"name": "Belobog Industries"},
        "rarity": 4,
        "hit_type": "Stun",
        "stats": {"atk": 90, "def": 50},
        "additionalAbilityRules": {
            "sameFaction": False,
            "attributes": ["Daño de Fuego"],
            "specialties": ["Anomalía"],
        },
    },
}

MOCK_WEAPONS: dict[str, Any] = {
    "WE01": {
        "id": "WE01",
        "name": "Test Engine",
        "weapon_type": {"name": "Cannon"},
        "rarity": 4,
        "atk_base": 45.5,
        "secondary_stat": "Penetración",
        "effect": "Efecto de prueba",
    },
}


# --------------------------------------------------------------------------- sync


def _mock_transport() -> httpx.MockTransport:
    """Devuelve un httpx.MockTransport con datos de muestra (sin red)."""

    def handler(request: httpx.Request) -> httpx.Response:
        url = str(request.url)
        if url.endswith("/manifest.json"):
            return httpx.Response(200, json=MOCK_MANIFEST)
        if "/character.json" in url:
            return httpx.Response(200, json=MOCK_CHARACTERS)
        if "/weapon.json" in url:
            return httpx.Response(200, json=MOCK_WEAPONS)
        return httpx.Response(404, json={"error": "not found"})

    return httpx.MockTransport(handler)


def _build_textmap(cache_dir: Path | None = None) -> SpanishTextMap:
    """Construye un SpanishTextMap desde cache_dir o mapa base limpio en memoria temporal."""
    if cache_dir is not None:
        base_file = cache_dir / "TextMap_ESTemplateTb.json"
        over_file = cache_dir / "TextMap_ESOverwriteTemplateTb.json"
        if base_file.is_file():
            return SpanishTextMap(
                template_path=str(base_file),
                overwrite_path=str(over_file) if over_file.is_file() else None,
            )
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_file = Path(tmpdir) / "empty_textmap.json"
        tmp_file.write_text(json.dumps({"TextMap": {"TextMap_ES": {}}}, ensure_ascii=False), encoding="utf-8")
        return SpanishTextMap(template_path=str(tmp_file))


def _inject_ids(raw_map: Any) -> dict[str, dict[str, Any]]:
    """Normaliza dict/list de Nanoka asegurando que cada entrada conserve su 'id'."""
    if isinstance(raw_map, dict):
        normalized: dict[str, dict[str, Any]] = {}
        for key, item in raw_map.items():
            if isinstance(item, dict):
                entry = dict(item)
                entry.setdefault("id", str(key))
                normalized[str(entry["id"])] = entry
        return normalized
    if isinstance(raw_map, list):
        return {
            str(item.get("id", i)): dict(item, id=str(item.get("id", i)))
            for i, item in enumerate(raw_map)
            if isinstance(item, dict)
        }
    return {}


def sync(
    version: str = "latest",
    out: str | Path = "apps/web/public/data",
    cache_dir: str | Path | None = None,
    mock_sample: bool = False,
) -> int:
    """Ejecuta la sincronización de una versión de Nanoka."""
    out_path = Path(out)
    out_path.mkdir(parents=True, exist_ok=True)
    cache_path = Path(cache_dir) if cache_dir else None

    http_client: Optional[httpx.Client] = None
    resolved_version = version
    if mock_sample:
        transport = _mock_transport()
        http_client = httpx.Client(transport=transport, timeout=30.0)
        client = NanokaClient(
            base_url="https://static.nanoka.cc",
            version=resolved_version,
            cache_dir=str(cache_dir) if cache_dir else None,
            client=http_client,
        )
    else:
        probe_client = NanokaClient(
            base_url="https://static.nanoka.cc",
            version=resolved_version,
            cache_dir=str(cache_dir) if cache_dir else None,
        )
        if version in ("latest", "live"):
            manifest = probe_client.fetch_manifest()
            zzz_meta = manifest.get("zzz", {}) if isinstance(manifest, dict) else {}
            resolved_version = str(zzz_meta.get(version) or zzz_meta.get("latest") or version)
            probe_client.close()
            client = NanokaClient(
                base_url="https://static.nanoka.cc",
                version=resolved_version,
                cache_dir=str(cache_dir) if cache_dir else None,
            )
        else:
            client = probe_client

    textmap = _build_textmap(cache_path)
    resolver = EnkaAssetResolver(auto_load_store=True)

    agents_raw: dict[str, Any] = {}
    wengines_raw: dict[str, Any] = {}

    try:
        agents_raw = _inject_ids(client.fetch_characters())
        wengines_raw = _inject_ids(client.fetch_weapons())
    finally:
        client.close()
        if http_client is not None:
            http_client.close()

    agents = build_agents(agents_raw.values(), textmap=textmap, resolver=resolver)
    wengines = build_wengines(wengines_raw.values(), textmap=textmap)

    export_records(agents, out_path / "agents.json")
    export_records(wengines, out_path / "wengines.json")

    # Changelog: comparar con versión previa si existe agents.json previo.
    prev_path = out_path / "agents.prev.json"
    diffs = []
    if prev_path.exists():
        try:
            prev_data = json.loads(prev_path.read_text(encoding="utf-8"))
            prev_by_id = {
                item["id"]: item for item in prev_data if isinstance(item, dict)
            }
            curr_by_id = {a.id: a for a in agents}
            diffs = compute_diff(
                prev_by_id, curr_by_id, version_from="prev", version_to=version
            )
        except (OSError, ValueError, KeyError):
            diffs = []
    export_changelog(diffs, out_path / "changelog.json")

    try:
        out_path.joinpath("agents.prev.json").write_text(
            json.dumps([asdict(a) for a in agents], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    except OSError:
        pass

    print(
        f"zzz-etl sync {version} -> {out_path.resolve()} "
        f"({len(agents)} agentes, {len(wengines)} w-engines, {len(diffs)} diffs)"
    )
    return 0


# --------------------------------------------------------------------------- inspect


def inspect(path: str | Path) -> int:
    """Inspecciona un archivo de datos exportado y resumen de registros."""
    p = Path(path)
    if not p.is_file():
        print(f"no se encontró el archivo: {p}")
        return 1
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"error al leer {p}: {exc}")
        return 1
    count = len(data) if isinstance(data, list) else (1 if isinstance(data, dict) else 0)
    print(f"{p}: {count} registro(s)")
    return 0


# --------------------------------------------------------------------------- main


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="zzz-etl", description="ETL de ZZZ H.D.D. Studio"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sync_p = sub.add_parser("sync", help="Sincroniza datos de una versión de Nanoka")
    sync_p.add_argument("--version", default="latest")
    sync_p.add_argument("--out", default="apps/web/public/data")
    sync_p.add_argument("--cache-dir", default=None)
    sync_p.add_argument(
        "--mock-sample",
        action="store_true",
        help="Usa datos de muestra embargados (sin red) para pruebas",
    )

    inspect_p = sub.add_parser(
        "inspect", help="Inspecciona un archivo de datos exportado"
    )
    inspect_p.add_argument("--file", required=True)

    args = parser.parse_args(argv)

    if args.command == "sync":
        return sync(
            version=args.version,
            out=args.out,
            cache_dir=args.cache_dir,
            mock_sample=args.mock_sample,
        )

    if args.command == "inspect":
        return inspect(args.file)

    parser.error("comando desconocido")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
