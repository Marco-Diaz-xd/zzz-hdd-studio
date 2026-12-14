"""beta_diff: BetaDiffRecord y cálculo de diffs entre versiones de Nanoka."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable


@dataclass(frozen=True)
class BetaDiffRecord:
    """Diferencia entre dos versiones de un registro de agente."""

    id: str
    field: str
    old: Any
    new: Any
    version_from: str | None = None
    version_to: str | None = None


def compute_diff(
    old_records: dict[str, Any],
    new_records: dict[str, Any],
    version_from: str | None = None,
    version_to: str | None = None,
) -> list[BetaDiffRecord]:
    """Calcula diffs entre dos diccionarios de registros claveados por ID."""
    diffs: list[BetaDiffRecord] = []

    for record_id, new_value in new_records.items():
        old_value = old_records.get(record_id)
        if old_value == new_value:
            continue
        diffs.append(
            BetaDiffRecord(
                id=record_id,
                field="value",
                old=old_value,
                new=new_value,
                version_from=version_from,
                version_to=version_to,
            )
        )

    for record_id, old_value in old_records.items():
        if record_id not in new_records:
            diffs.append(
                BetaDiffRecord(
                    id=record_id,
                    field="value",
                    old=old_value,
                    new=None,
                    version_from=version_from,
                    version_to=version_to,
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
