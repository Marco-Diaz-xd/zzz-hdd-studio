"""cli: zzz-etl sync / inspect.

Flujo real de sincronización:
NanokaClient + EnkaNetwork (avatars/weapons/locs ES) + ZenlessData TextMap ES
+ builder + beta_diff (campo por campo, sin falsos positivos dict vs dataclass).
"""

from __future__ import annotations

import argparse
import json
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict
from pathlib import Path
from typing import Any, Optional

import httpx

from .beta_diff import compute_diff, export_changelog
from .builder import build_agents, build_wengines, export_records
from .enka_assets import EnkaAssetResolver
from .nanoka_client import NanokaClient
from .textmap_es import SpanishTextMap


ENKA_AVATARS_URL = "https://raw.githubusercontent.com/EnkaNetwork/API-docs/master/store/zzz/avatars.json"
ENKA_WEAPONS_URL = "https://raw.githubusercontent.com/EnkaNetwork/API-docs/master/store/zzz/weapons.json"
ENKA_LOCS_URL = "https://raw.githubusercontent.com/EnkaNetwork/API-docs/master/store/zzz/locs.json"
ZENLESS_TEXTMAP_ES_URL = "https://git.mero.moe/dimbreath/ZenlessData/raw/branch/master/TextMap/TextMap_ESTemplateTb.json"
ZENLESS_TEXTMAP_ES_OVERWRITE_URL = "https://git.mero.moe/dimbreath/ZenlessData/raw/branch/master/TextMap/TextMap_ESOverwriteTemplateTb.json"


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


def _mock_transport() -> httpx.MockTransport:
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


def _fetch_cached_json(url: str, dest: Path, timeout: float = 25.0) -> Optional[dict[str, Any]]:
    if dest.is_file():
        try:
            loaded = json.loads(dest.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                return loaded
        except (OSError, ValueError):
            pass
    try:
        dest.parent.mkdir(parents=True, exist_ok=True)
        with httpx.Client(timeout=timeout, follow_redirects=True) as client:
            resp = client.get(url, headers={"User-Agent": "zzz-hdd-studio/1.0"})
            resp.raise_for_status()
            data = resp.json()
        if isinstance(data, dict):
            dest.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            return data
    except Exception:
        return None
    return None


def _build_textmap(
    cache_dir: Path | None = None,
    fetch_remote: bool = False,
) -> SpanishTextMap:
    """Construye un SpanishTextMap desde cache_dir o descarga remota opcional."""
    if cache_dir is not None:
        base_file = cache_dir / "TextMap_ESTemplateTb.json"
        over_file = cache_dir / "TextMap_ESOverwriteTemplateTb.json"
        if fetch_remote and not base_file.is_file():
            _fetch_cached_json(ZENLESS_TEXTMAP_ES_URL, base_file, timeout=40.0)
        if fetch_remote and not over_file.is_file():
            _fetch_cached_json(ZENLESS_TEXTMAP_ES_OVERWRITE_URL, over_file, timeout=40.0)
        if base_file.is_file():
            return SpanishTextMap(
                template_path=str(base_file),
                overwrite_path=str(over_file) if over_file.is_file() else None,
            )
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_file = Path(tmpdir) / "empty_textmap.json"
        tmp_file.write_text(
            json.dumps({"TextMap": {"TextMap_ES": {}}}, ensure_ascii=False),
            encoding="utf-8",
        )
        return SpanishTextMap(template_path=str(tmp_file))


def _inject_ids(raw_map: Any) -> dict[str, dict[str, Any]]:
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


def _enrich_with_enka_and_details(
    agents_raw: dict[str, dict[str, Any]],
    wengines_raw: dict[str, dict[str, Any]],
    client: NanokaClient,
    resolver: EnkaAssetResolver,
    cache_path: Path,
    max_workers: int = 6,
) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    """Enriquece datos crudos de Nanoka con EnkaNetwork (colores/iconos/ES) y detalles."""
    enka_dir = cache_path / "enka"
    avatars_data = _fetch_cached_json(ENKA_AVATARS_URL, enka_dir / "avatars.json")
    weapons_data = _fetch_cached_json(ENKA_WEAPONS_URL, enka_dir / "weapons.json")
    locs_data = _fetch_cached_json(ENKA_LOCS_URL, enka_dir / "locs.json")
    es_locs = locs_data.get("es", {}) if isinstance(locs_data, dict) else {}

    if avatars_data:
        # Reiniciar fixtures mock para que prevalezcan los colores/iconos reales de Enka.
        resolver.accent.clear()
        resolver.accent_extra.clear()
        resolver.mindscape.clear()
        resolver._icon_urls.clear()
        resolver.load_avatars_store(enka_dir / "avatars.json")

    def _fetch_detail(agent_id: str) -> tuple[str, Optional[dict[str, Any]]]:
        try:
            detail = client.fetch_character_textmap(agent_id, timeout=15.0, use_cache=True)
            return agent_id, detail if isinstance(detail, dict) else None
        except Exception:
            return agent_id, None

    details: dict[str, dict[str, Any]] = {}
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = [pool.submit(_fetch_detail, aid) for aid in agents_raw.keys()]
        for fut in as_completed(futures):
            aid, det = fut.result()
            if det:
                details[aid] = det

    enriched_agents: dict[str, dict[str, Any]] = {}
    for aid, entry in agents_raw.items():
        merged = dict(entry)
        det = details.get(aid)
        if det:
            for k in ("passive", "stats", "fairy_recommend", "hit_type", "skill"):
                if det.get(k) is not None:
                    merged[k] = det[k]
            if isinstance(det.get("name"), str) and det["name"].strip():
                merged.setdefault("en", det["name"].strip())
            if isinstance(det.get("camp"), dict) and not merged.get("camp"):
                merged["camp"] = det["camp"]

        if isinstance(avatars_data, dict) and aid in avatars_data:
            av = avatars_data[aid]
            av_name_key = av.get("Name")
            if isinstance(av_name_key, str) and av_name_key in es_locs:
                merged["localized_name"] = es_locs[av_name_key]
            if not merged.get("icon") and isinstance(av.get("Image"), str):
                merged["icon"] = av["Image"]
        enriched_agents[aid] = merged

    enriched_weapons: dict[str, dict[str, Any]] = {}
    for wid, entry in wengines_raw.items():
        merged = dict(entry)
        if isinstance(weapons_data, dict) and wid in weapons_data:
            wp = weapons_data[wid]
            item_key = wp.get("ItemName")
            if isinstance(item_key, str) and item_key in es_locs:
                merged["localized_name"] = es_locs[item_key]
        enriched_weapons[wid] = merged

    return enriched_agents, enriched_weapons


def sync(
    version: str = "latest",
    out: str | Path = "apps/web/public/data",
    cache_dir: str | Path | None = None,
    mock_sample: bool = False,
    fetch_textmap: bool = False,
) -> int:
    """Ejecuta la sincronización de una versión de Nanoka."""
    out_path = Path(out)
    out_path.mkdir(parents=True, exist_ok=True)
    cache_path = Path(cache_dir) if cache_dir else Path(".cache/nanoka")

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
            cache_dir=str(cache_path),
        )
        if version in ("latest", "live"):
            manifest = probe_client.fetch_manifest(use_cache=False)
            zzz_meta = manifest.get("zzz", {}) if isinstance(manifest, dict) else {}
            resolved_version = str(zzz_meta.get(version) or zzz_meta.get("latest") or version)
            probe_client.close()
            client = NanokaClient(
                base_url="https://static.nanoka.cc",
                version=resolved_version,
                cache_dir=str(cache_path),
            )
        else:
            client = probe_client

    textmap = _build_textmap(
        cache_path if cache_dir or not mock_sample else None,
        fetch_remote=fetch_textmap and not mock_sample,
    )
    resolver = EnkaAssetResolver(auto_load_store=True)

    agents_raw: dict[str, Any] = {}
    wengines_raw: dict[str, Any] = {}

    try:
        agents_raw = _inject_ids(client.fetch_characters())
        wengines_raw = _inject_ids(client.fetch_weapons())
        if not mock_sample:
            agents_raw, wengines_raw = _enrich_with_enka_and_details(
                agents_raw=agents_raw,
                wengines_raw=wengines_raw,
                client=client,
                resolver=resolver,
                cache_path=cache_path,
            )
    finally:
        client.close()
        if http_client is not None:
            http_client.close()

    agents = build_agents(agents_raw.values(), textmap=textmap, resolver=resolver)
    wengines = build_wengines(wengines_raw.values(), textmap=textmap)

    export_records(agents, out_path / "agents.json")
    export_records(wengines, out_path / "wengines.json")

    prev_path = out_path / "agents.prev.json"
    diffs = []
    if prev_path.exists():
        try:
            prev_data = json.loads(prev_path.read_text(encoding="utf-8"))
            prev_by_id = {
                item["id"]: item for item in prev_data if isinstance(item, dict) and "id" in item
            }
            curr_by_id = {a.id: asdict(a) for a in agents}
            diffs = compute_diff(
                prev_by_id,
                curr_by_id,
                version_from="prev",
                version_to=resolved_version,
                per_field=True,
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
        f"zzz-etl sync {resolved_version} -> {out_path.resolve()} "
        f"({len(agents)} agentes, {len(wengines)} w-engines, {len(diffs)} diffs)"
    )
    return 0


def inspect(path: str | Path) -> int:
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
        "--fetch-textmap",
        action="store_true",
        help="Descarga TextMap_ESTemplateTb/Overwrite de ZenlessData si no existen en cache",
    )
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
            fetch_textmap=args.fetch_textmap,
        )

    if args.command == "inspect":
        return inspect(args.file)

    parser.error("comando desconocido")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
