"""builder: normalización de AgentRecord y WEngineRecord, parseo del esquema Nanoka.

Parsea el esquema real de Nanoka (element_type dict, weapon_type dict, camp dict,
hit_type, stats, passive, skill, fairy_recommend, additionalAbilityRules) e lo
integra con SpanishTextMap (localización al español) y EnkaAssetResolver
(colores oficiales e iconos de EnkaNetwork).
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Iterable, Optional


@dataclass(frozen=True)
class AdditionalAbilityRules:
    """Reglas de Habilidad Adicional de un agente."""

    same_faction: bool | None = None
    attributes: list[str] = field(default_factory=list)
    specialties: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class AgentRecord:
    """Agente normalizado desde el esquema real de Nanoka."""

    id: str
    name: str
    element: str
    element_type: dict[str, Any] = field(default_factory=dict)
    faction: str = ""
    camp: dict[str, Any] = field(default_factory=dict)
    rarity: int = 0
    specialty: str | None = None
    rank: str | None = None
    hit_type: str | None = None
    stats: dict[str, Any] = field(default_factory=dict)
    passive: str | None = None
    skill: str | None = None
    fairy_recommend: str | None = None
    additional_ability_rules: AdditionalAbilityRules = field(
        default_factory=AdditionalAbilityRules
    )
    accent_color: str | None = None
    mindscape_color: str | None = None
    icon_url: str | None = None


@dataclass(frozen=True)
class WEngineRecord:
    """W-Engine normalizado desde el esquema real de Nanoka."""

    id: str
    name: str
    weapon_type: dict[str, Any] = field(default_factory=dict)
    rarity: int = 0
    atk_base: float = 0.0
    secondary_stat: str | None = None
    effect: str | None = None
    stats: dict[str, Any] = field(default_factory=dict)


# --------------------------------------------------------------------------- helpers


def _require_dict(raw: Any, ctx: str) -> dict[str, Any]:
    """Valida que ``raw`` sea un dict no nulo; lanza ValueError si no."""
    if raw is None:
        raise ValueError(f"{ctx}: valor None no permitido")
    if not isinstance(raw, dict):
        raise ValueError(f"{ctx}: se esperaba dict, se recibió {type(raw).__name__}")
    return raw


def _require_str(raw: Any, ctx: str, allow_empty: bool = False) -> str:
    """Valida que ``raw`` sea str no nulo; opcionalmente permite vacío."""
    if raw is None:
        raise ValueError(f"{ctx}: valor None no permitido")
    if not isinstance(raw, str):
        raise ValueError(f"{ctx}: se esperaba str, se recibió {type(raw).__name__}")
    if not allow_empty and not raw.strip():
        raise ValueError(f"{ctx}: cadena vacía no permitida")
    return raw


def _int(value: Any, default: int = 0, ctx: str = "") -> int:
    """Convierte a int con default y validación de tipo."""
    if value is None:
        return default
    if isinstance(value, bool):
        raise ValueError(f"{ctx}: bool no es int válido")
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        raise ValueError(f"{ctx}: '{value}' no es convertible a int")


def _float(value: Any, default: float = 0.0, ctx: str = "") -> float:
    """Convierte a float con default y validación de tipo."""
    if value is None:
        return default
    if isinstance(value, bool):
        raise ValueError(f"{ctx}: bool no es float válido")
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return float(str(value).strip())
    except (TypeError, ValueError):
        raise ValueError(f"{ctx}: '{value}' no es convertible a float")


def _localize(
    textmap: Optional[Any], key: str, default: str = ""
) -> str:
    """Localiza una clave mediante SpanishTextMap si está disponible."""
    if textmap is None:
        return default
    try:
        value = textmap.get_text(key, default)
    except Exception:
        return default
    if value is None:
        return default
    return str(value)


def _localize_optional(
    textmap: Optional[Any], key: str | None
) -> str | None:
    """Localiza una clave opcional; None si no hay clave ni textmap."""
    if not key:
        return None
    return _localize(textmap, key, key)


# --------------------------------------------------------------------------- parseo Nanoka


def _first_dict_value(mapping: Any) -> str:
    """Extract first non-empty string value from Nanoka ID->label dicts like {'204': 'Wind'}."""
    if not isinstance(mapping, dict):
        return ""
    for key in ("name", "Name", "en", "es"):
        val = mapping.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()
    for val in mapping.values():
        if isinstance(val, str) and val.strip():
            return val.strip()
    return ""


def _extract_passive_text(raw: dict[str, Any], textmap: Optional[Any]) -> str | None:
    """Extract passive/core skill text from Nanoka character detail or flat key."""
    passive = raw.get("passive")
    if isinstance(passive, str):
        return _localize_optional(textmap, passive)
    if isinstance(passive, dict):
        # Nanoka detail: passive.level['1'] -> {'name': ..., 'desc': ...} or skill['core']
        levels = passive.get("level")
        if isinstance(levels, dict):
            parts: list[str] = []
            for lvl_key in sorted(levels.keys(), key=lambda x: int(x) if str(x).isdigit() else 999):
                entry = levels[lvl_key]
                if isinstance(entry, dict):
                    desc = entry.get("desc") or entry.get("name")
                    if isinstance(desc, str) and desc.strip():
                        parts.append(_localize(textmap, desc.strip(), desc.strip()))
                        break
            if parts:
                return parts[0]
    skill = raw.get("skill")
    if isinstance(skill, dict):
        for s_key in ("core", "passive", "special", "basic"):
            s_val = skill.get(s_key)
            if isinstance(s_val, dict):
                desc = s_val.get("desc") or s_val.get("Description")
                if isinstance(desc, str) and desc.strip():
                    return _localize(textmap, desc.strip(), desc.strip())
    return None


def parse_agent(
    raw: dict[str, Any],
    textmap: Optional[Any] = None,
    resolver: Optional[Any] = None,
) -> AgentRecord:
    """Normaliza un diccionario crudo de Nanoka a AgentRecord.

    Soporta el esquema real de Nanoka:
    - element_type (dict {'204': 'Wind'} o {'name': ...})
    - weapon_type (dict {'4': 'Support'} o {'name': ...})
    - camp (dict {'13': 'Angels of Delusion'} o {'name': ...})
    - hit_type (dict {'101': 'Slash', ...} o str)
    - stats, passive, skill, fairy_recommend, additionalAbilityRules
    """
    _require_dict(raw, "parse_agent")

    agent_id = _require_str(str(raw.get("id", "")), "agent.id", allow_empty=False)
    name_raw = raw.get("en") or raw.get("code") or raw.get("name") or agent_id
    name = _localize_optional(textmap, str(name_raw)) or agent_id

    element_type = raw.get("element_type")
    element_name = _first_dict_value(element_type)
    if not element_name and raw.get("element") is not None:
        element_name = str(raw.get("element"))
    element = _require_str(element_name, "agent.element", allow_empty=True)

    camp = raw.get("camp")
    faction = _first_dict_value(camp) or str(raw.get("faction", ""))

    rarity = _int(raw.get("rarity", 0), ctx="agent.rarity")

    weapon_type = raw.get("weapon_type")
    specialty = raw.get("specialty") or (_first_dict_value(weapon_type) or None)
    rank = raw.get("rank")
    if rank is None and rarity:
        rank = "S" if rarity >= 4 else "A"

    hit_type_raw = raw.get("hit_type")
    if isinstance(hit_type_raw, dict):
        hit_type = " / ".join(str(v) for v in hit_type_raw.values() if v) or None
    elif hit_type_raw is not None:
        hit_type = str(hit_type_raw)
    else:
        hit_type = None

    stats = raw.get("stats")
    if not isinstance(stats, dict):
        stats = {}

    passive = _extract_passive_text(raw, textmap)
    skill_raw = raw.get("skill")
    skill = _localize_optional(textmap, skill_raw) if isinstance(skill_raw, str) else None
    fairy_raw = raw.get("fairy_recommend")
    if isinstance(fairy_raw, dict):
        fairy_recommend = json.dumps(fairy_raw, ensure_ascii=False)
    else:
        fairy_recommend = _localize_optional(textmap, fairy_raw)

    rules_raw = raw.get("additionalAbilityRules", {})
    rules = _parse_additional_ability_rules(rules_raw)

    accent_color = None
    mindscape_color = None
    icon_url = None
    if resolver is not None:
        char_id = str(agent_id)
        accent_color = resolver.accent.get(char_id)
        mindscape_color = resolver.mindscape.get(char_id)
        icon = raw.get("icon") or raw.get("Image") or raw.get("sideIcon")
        if isinstance(icon, str) and icon.strip():
            try:
                icon_url = resolver.resolve_icon(icon.strip())
            except KeyError:
                icon_url = None

    return AgentRecord(
        id=agent_id,
        name=name,
        element=element,
        element_type=element_type if isinstance(element_type, dict) else {},
        faction=faction,
        camp=camp if isinstance(camp, dict) else {},
        rarity=rarity,
        specialty=str(specialty) if specialty is not None else None,
        rank=str(rank) if rank is not None else None,
        hit_type=hit_type,
        stats=stats,
        passive=passive,
        skill=skill,
        fairy_recommend=fairy_recommend,
        additional_ability_rules=rules,
        accent_color=accent_color,
        mindscape_color=mindscape_color,
        icon_url=icon_url,
    )


def _parse_additional_ability_rules(raw: Any) -> AdditionalAbilityRules:
    """Parsea additionalAbilityRules = {sameFaction, attributes, specialties}."""
    if raw is None:
        return AdditionalAbilityRules()
    if not isinstance(raw, dict):
        raise ValueError(
            f"additionalAbilityRules: se esperaba dict, se recibió {type(raw).__name__}"
        )

    same_faction = raw.get("sameFaction")
    if same_faction is not None:
        same_faction = bool(same_faction)

    attributes = raw.get("attributes", [])
    if not isinstance(attributes, list):
        attributes = []
    attributes = [str(a) for a in attributes]

    specialties = raw.get("specialties", [])
    if not isinstance(specialties, list):
        specialties = []
    specialties = [str(s) for s in specialties]

    return AdditionalAbilityRules(
        same_faction=same_faction,
        attributes=attributes,
        specialties=specialties,
    )


def parse_wengine(
    raw: dict[str, Any], textmap: Optional[Any] = None
) -> WEngineRecord:
    """Normaliza un diccionario crudo de Nanoka a WEngineRecord."""
    _require_dict(raw, "parse_wengine")

    w_id = _require_str(raw.get("id", ""), "wengine.id", allow_empty=False)
    name_raw = raw.get("name", w_id)
    name = _localize_optional(textmap, str(name_raw)) or w_id

    weapon_type = raw.get("weapon_type")
    if not isinstance(weapon_type, dict):
        weapon_type = {}

    rarity = _int(raw.get("rarity", 0), ctx="wengine.rarity")
    atk_base = _float(raw.get("atk_base", 0.0), ctx="wengine.atk_base")

    secondary_stat = raw.get("secondary_stat")
    effect = raw.get("effect")

    stats = raw.get("stats")
    if not isinstance(stats, dict):
        stats = {}

    return WEngineRecord(
        id=w_id,
        name=name,
        weapon_type=weapon_type,
        rarity=rarity,
        atk_base=atk_base,
        secondary_stat=str(secondary_stat) if secondary_stat is not None else None,
        effect=str(effect) if effect is not None else None,
        stats=stats,
    )


# --------------------------------------------------------------------------- compatibilidad (normalize_* / build_*)


def normalize_agent(raw: dict[str, Any]) -> AgentRecord:
    """Normaliza un diccionario crudo de Nanoka a AgentRecord (sin textmap ni resolver)."""
    return parse_agent(raw)


def normalize_wengine(raw: dict[str, Any]) -> WEngineRecord:
    """Normaliza un diccionario crudo de Nanoka a WEngineRecord (sin textmap)."""
    return parse_wengine(raw)


def build_agents(
    source: Iterable[dict[str, Any]],
    textmap: Optional[Any] = None,
    resolver: Optional[Any] = None,
) -> list[AgentRecord]:
    """Construye la lista de AgentRecord a partir de datos crudos."""
    return [parse_agent(item, textmap=textmap, resolver=resolver) for item in source]


def build_wengines(
    source: Iterable[dict[str, Any]], textmap: Optional[Any] = None
) -> list[WEngineRecord]:
    """Construye la lista de WEngineRecord a partir de datos crudos."""
    return [parse_wengine(item, textmap=textmap) for item in source]


def export_records(records: Iterable[Any], path: str | Path) -> None:
    """Exporta una lista de registros a un archivo JSON."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    data = [
        asdict(record) if hasattr(record, "__dataclass_fields__") else record
        for record in records
    ]
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
