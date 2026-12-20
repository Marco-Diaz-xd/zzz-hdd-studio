"""beta_diff: BetaDiffRecord y cálculo de diffs campo por campo entre versiones de Nanoka."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, is_dataclass
from pathlib import Path
from typing import Any, Iterable


@dataclass(frozen=True)
class BetaDiffRecord:
    """Diferencia entre dos versiones de un registro."""

    id: str
    field: str
    old: Any
    new: Any
    version_from: str | None = None
    version_to: str | None = None
    entity_name: str | None = None
    severity: str = "info"


def _to_plain(value: Any) -> Any:
    """Convierte dataclasses anidadas y objetos a estructuras Python comparables."""
    if is_dataclass(value) and not isinstance(value, type):
        return {k: _to_plain(v) for k, v in asdict(value).items()}
    if isinstance(value, dict):
        return {k: _to_plain(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_to_plain(v) for v in value]
    return value


def _classify_severity(field_name: str) -> str:
    """Clasifica severidad de cambio para notificaciones Beta."""
    if field_name in ("value", "additional_ability_rules", "passive", "rarity", "rank"):
        return "breaking"
    if field_name in ("stats", "element", "specialty", "faction", "skill", "atk_base"):
        return "warning"
    return "info"


def _extract_entity_name(record_id: str, old_plain: Any, new_plain: Any) -> str:
    for candidate in (new_plain, old_plain):
        if isinstance(candidate, dict):
            name = candidate.get("name") or candidate.get("entity_name")
            if isinstance(name, str) and name.strip():
                return name.strip()
    return record_id


def compute_diff(
    old_records: dict[str, Any],
    new_records: dict[str, Any],
    version_from: str | None = None,
    version_to: str | None = None,
    per_field: bool = False,
) -> list[BetaDiffRecord]:
    """Calcula diffs entre dos diccionarios de registros claveados por ID.

    Normaliza dataclasses (``asdict``) y dicts antes de comparar para evitar
    falsos positivos entre ``dict`` cargado de JSON y ``AgentRecord`` en memoria.

    Cuando ``per_field=True`` y ambos lados son dicts, emite un ``BetaDiffRecord``
    por cada campo que haya cambiado realmente; cuando ``per_field=False``
    conserva el contrato compacto ``field="value"`` compatible con tests heredados.
    """
    diffs: list[BetaDiffRecord] = []

    for record_id, new_value in new_records.items():
        old_present = record_id in old_records
        old_value = old_records.get(record_id)
        old_plain = _to_plain(old_value) if old_present else None
        new_plain = _to_plain(new_value)

        if old_present and old_plain == new_plain:
            continue

        entity_name = _extract_entity_name(record_id, old_plain, new_plain)

        if per_field and old_present and isinstance(old_plain, dict) and isinstance(new_plain, dict):
            all_keys = sorted(set(old_plain.keys()) | set(new_plain.keys()))
            for key in all_keys:
                in_old = key in old_plain
                in_new = key in new_plain
                ov = old_plain.get(key)
                nv = new_plain.get(key)
                if in_old and in_new and ov == nv:
                    continue
                diffs.append(
                    BetaDiffRecord(
                        id=record_id,
                        field=key,
                        old=ov,
                        new=nv,
                        version_from=version_from,
                        version_to=version_to,
                        entity_name=entity_name,
                        severity=_classify_severity(key),
                    )
                )
            continue

        diffs.append(
            BetaDiffRecord(
                id=record_id,
                field="value",
                old=old_plain,
                new=new_plain,
                version_from=version_from,
                version_to=version_to,
                entity_name=entity_name,
                severity="breaking" if not old_present else "warning",
            )
        )

    for record_id, old_value in old_records.items():
        if record_id not in new_records:
            old_plain = _to_plain(old_value)
            diffs.append(
                BetaDiffRecord(
                    id=record_id,
                    field="value",
                    old=old_plain,
                    new=None,
                    version_from=version_from,
                    version_to=version_to,
                    entity_name=_extract_entity_name(record_id, old_plain, None),
                    severity="breaking",
                )
            )

    return diffs


def export_changelog(
    diffs: Iterable[BetaDiffRecord], path: str | Path
) -> None:
    """Exporta la lista de diffs a un changelog JSON."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    data = [asdict(diff) for diff in diffs]
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
