"""builder: normalización de AgentRecord y WEngineRecord, parseo del esquema Nanoka.

Soporta tanto el esquema legacy/mock de tests como el esquema real de
static.nanoka.cc (character.json, weapon.json y /en/character/{id}.json),
integrando SpanishTextMap / Enka locs.json ES y EnkaAssetResolver.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Iterable, Optional

from .textmap_es import sanitize_game_markup


ELEMENT_ID_MAP: dict[int, str] = {
    200: "Físico",
    201: "Fuego",
    202: "Hielo",
    203: "Eléctrico",
    204: "Viento",
    205: "Etéreo",
    300: "Lumiflux",
}

TYPE_ID_MAP: dict[int, str] = {
    1: "Atacante",
    2: "Aturdimiento",
    3: "Anomalía",
    4: "Auxiliar",
    5: "Defensa",
    6: "Ruptura",
    7: "Armero",
}

CAMP_ID_MAP: dict[int, str] = {
    1: "Liebres Astutas",
    2: "Servicio Doméstico Victoria",
    3: "Industrias Pesadas Belobog",
    4: "Hijos de Calydon",
    5: "Fuerza de Defensa de Nueva Eridu",
    6: "Sección 6",
    7: "N.E.P.S.",
    8: "Estrellas de Lira",
    9: "Mockingbird",
    10: "Cumbre Yunkui",
    11: "Spook Shack",
    12: "Krampus",
    13: "Ángeles de la Delusión",
    15: "Phaethon",
    16: "Roscaelifer",
    17: "Covenant of Dayat",
    18: "Reino Desconocido",
    19: "Ridu Times",
}

SUB_STAT_ES_MAP: dict[str, str] = {
    "ATK": "ATQ %",
    "HP": "PV %",
    "DEF": "DEF %",
    "CRIT Rate": "Tasa CRIT",
    "CRIT DMG": "Daño CRIT",
    "Impact": "Impacto",
    "Energy Regen": "Regen. Energía",
    "Anomaly Mastery": "Maestría de Anomalía",
    "Anomaly Proficiency": "Control de Anomalía",
    "PEN Ratio": "Tasa de Perforación",
}

_ATTR_RULES_PATTERNS: tuple[tuple[str, str], ...] = (
    ("physical", "Físico"),
    ("fire", "Fuego"),
    ("ice", "Hielo"),
    ("frost", "Hielo"),
    ("electric", "Eléctrico"),
    ("wind", "Viento"),
    ("ether", "Etéreo"),
    ("lumiflux", "Lumiflux"),
)

_SPEC_RULES_PATTERNS: tuple[tuple[str, str], ...] = (
    ("attack", "Atacante"),
    ("stun", "Aturdimiento"),
    ("anomaly", "Anomalía"),
    ("support", "Auxiliar"),
    ("defense", "Defensa"),
    ("rupture", "Ruptura"),
    ("armorer", "Armero"),
)

_RANK_INT_TO_LETTER: dict[int, str] = {
    2: "B",
    3: "A",
    4: "S",
}


@dataclass(frozen=True)
class AdditionalAbilityRules:
    """Reglas de Habilidad Adicional de un agente."""

    same_faction: bool | None = None
    attributes: list[str] = field(default_factory=list)
    specialties: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class AgentRecord:
    """Agente normalizado desde el esquema real o mock de Nanoka."""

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
    """W-Engine normalizado desde el esquema real o mock de Nanoka."""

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
    if raw is None:
        raise ValueError(f"{ctx}: valor None no permitido")
    if not isinstance(raw, dict):
        raise ValueError(f"{ctx}: se esperaba dict, se recibió {type(raw).__name__}")
    return raw


def _require_str(raw: Any, ctx: str, allow_empty: bool = False) -> str:
    if raw is None:
        raise ValueError(f"{ctx}: valor None no permitido")
    if not isinstance(raw, str):
        raise ValueError(f"{ctx}: se esperaba str, se recibió {type(raw).__name__}")
    if not allow_empty and not raw.strip():
        raise ValueError(f"{ctx}: cadena vacía no permitida")
    return raw


def _require_id(raw_id: Any, ctx: str) -> str:
    if raw_id is None or isinstance(raw_id, bool):
        raise ValueError(f"{ctx}: valor inválido no permitido")
    if isinstance(raw_id, int):
        return str(raw_id)
    return _require_str(raw_id, ctx, allow_empty=False)


def _int(value: Any, default: int = 0, ctx: str = "") -> int:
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


def _localize(textmap: Optional[Any], key: str, default: str = "") -> str:
    if textmap is None:
        return default
    try:
        value = textmap.get_text(key, default)
    except Exception:
        return default
    if value is None:
        return default
    return str(value)


def _localize_optional(textmap: Optional[Any], key: str | None) -> str | None:
    if not key:
        return None
    return _localize(textmap, key, key)


def _clean_internal_avatar_name(raw_name: str, fallback: str) -> str:
    """Limpia identificadores beta como Avatar_Female_Size03_Secilia_En -> Secilia."""
    cleaned = raw_name.strip()
    if cleaned.startswith("Avatar_"):
        parts = [p for p in cleaned.split("_") if p and p not in ("Avatar", "Male", "Female", "En", "Zh", "Ja", "Ko")]
        parts = [p for p in parts if not re.fullmatch(r"Size\d+", p)]
        if parts:
            return parts[-1]
    return cleaned or fallback


def _first_dict_value(mapping: Any) -> str:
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


def _resolve_element_name(raw: dict[str, Any]) -> str:
    element_type = raw.get("element_type")
    if isinstance(element_type, dict):
        val = _first_dict_value(element_type)
        if val:
            return val
    raw_el = raw.get("element")
    if isinstance(raw_el, int) or (isinstance(raw_el, str) and raw_el.isdigit()):
        el_id = int(raw_el)
        if el_id in ELEMENT_ID_MAP:
            return ELEMENT_ID_MAP[el_id]
    if raw_el is not None:
        return str(raw_el)
    return ""


def _resolve_specialty_name(raw: dict[str, Any]) -> str | None:
    if raw.get("specialty"):
        return str(raw["specialty"])
    weapon_type = raw.get("weapon_type")
    if isinstance(weapon_type, dict):
        val = _first_dict_value(weapon_type)
        if val:
            return val
    raw_type = raw.get("type")
    if isinstance(raw_type, int) or (isinstance(raw_type, str) and raw_type.isdigit()):
        type_id = int(raw_type)
        if type_id in TYPE_ID_MAP:
            return TYPE_ID_MAP[type_id]
    return None


def _resolve_faction_name(raw: dict[str, Any]) -> str:
    camp = raw.get("camp")
    if isinstance(camp, dict):
        val = _first_dict_value(camp)
        if val:
            return val
    if isinstance(camp, int) or (isinstance(camp, str) and camp.isdigit()):
        camp_id = int(camp)
        if camp_id in CAMP_ID_MAP:
            return CAMP_ID_MAP[camp_id]
    return str(raw.get("faction", ""))


def _extract_passive_and_additional(
    raw: dict[str, Any], textmap: Optional[Any]
) -> tuple[str | None, str | None]:
    """Extrae (core_passive, additional_ability) soportando str y list[str] de Nanoka."""
    passive = raw.get("passive")
    if isinstance(passive, str):
        return _localize_optional(textmap, passive), None
    if isinstance(passive, dict):
        levels = passive.get("level")
        if isinstance(levels, dict):
            # Usar el nivel más bajo disponible para no inflar valores sin contexto.
            for lvl_key in sorted(levels.keys(), key=lambda x: int(x) if str(x).isdigit() else 999):
                entry = levels[lvl_key]
                if not isinstance(entry, dict):
                    continue
                desc = entry.get("desc")
                if isinstance(desc, list) and desc:
                    core_txt = sanitize_game_markup(_localize(textmap, str(desc[0]).strip(), str(desc[0]).strip()))
                    add_txt = (
                        sanitize_game_markup(_localize(textmap, str(desc[1]).strip(), str(desc[1]).strip()))
                        if len(desc) > 1 and desc[1]
                        else None
                    )
                    return core_txt or None, add_txt or None
                if isinstance(desc, str) and desc.strip():
                    return sanitize_game_markup(_localize(textmap, desc.strip(), desc.strip())), None
                name = entry.get("name")
                if isinstance(name, str) and name.strip():
                    return sanitize_game_markup(_localize(textmap, name.strip(), name.strip())), None
    skill = raw.get("skill")
    if isinstance(skill, dict):
        for s_key in ("core", "passive", "special", "basic"):
            s_val = skill.get(s_key)
            if isinstance(s_val, dict):
                desc = s_val.get("desc") or s_val.get("Description")
                if isinstance(desc, str) and desc.strip():
                    return sanitize_game_markup(_localize(textmap, desc.strip(), desc.strip())), None
    return None, None


def _derive_additional_rules(
    additional_text: str | None, agent_element: str
) -> AdditionalAbilityRules:
    """Deriva reglas estructuradas desde la frase oficial de Additional Ability."""
    if not additional_text:
        return AdditionalAbilityRules()
    header = additional_text.split(":", 1)[0].lower()
    same_faction = "faction" in header or "facción" in header or "faccion" in header
    attrs: list[str] = []
    if "same attribute" in header or "mismo atributo" in header:
        if agent_element:
            attrs.append(agent_element)
    else:
        for eng, es_label in _ATTR_RULES_PATTERNS:
            if eng in header or es_label.lower() in header:
                attrs.append(es_label)

    specs: list[str] = []
    for eng, es_label in _SPEC_RULES_PATTERNS:
        if re.search(rf"\b{re.escape(eng)}\b", header) or es_label.lower() in header:
            specs.append(es_label)

    return AdditionalAbilityRules(
        same_faction=same_faction if (same_faction or attrs or specs) else None,
        attributes=list(dict.fromkeys(attrs)),
        specialties=list(dict.fromkeys(specs)),
    )


def parse_agent(
    raw: dict[str, Any],
    textmap: Optional[Any] = None,
    resolver: Optional[Any] = None,
) -> AgentRecord:
    """Normaliza un diccionario crudo de Nanoka a AgentRecord."""
    _require_dict(raw, "parse_agent")

    agent_id = _require_id(raw.get("id"), "agent.id")
    name_raw = raw.get("localized_name") or raw.get("en") or raw.get("code") or raw.get("name") or agent_id
    localized_name = _localize_optional(textmap, str(name_raw)) or agent_id
    name = _clean_internal_avatar_name(localized_name, agent_id)

    element_type = raw.get("element_type")
    if not isinstance(element_type, dict):
        raw_el = raw.get("element")
        if isinstance(raw_el, int) and raw_el in ELEMENT_ID_MAP:
            element_type = {str(raw_el): ELEMENT_ID_MAP[raw_el]}
        else:
            element_type = {}
    element = _require_str(_resolve_element_name(raw), "agent.element", allow_empty=True)

    camp = raw.get("camp")
    if not isinstance(camp, dict):
        if isinstance(camp, int) and camp in CAMP_ID_MAP:
            camp_dict: dict[str, Any] = {str(camp): CAMP_ID_MAP[camp]}
        else:
            camp_dict = {}
    else:
        camp_dict = camp
    faction = _resolve_faction_name(raw)

    raw_rarity = raw.get("rarity")
    raw_rank = raw.get("rank")
    if raw_rarity is not None:
        rarity = _int(raw_rarity, ctx="agent.rarity")
    elif isinstance(raw_rank, int):
        rarity = raw_rank
    else:
        rarity = 0

    specialty = _resolve_specialty_name(raw)
    if isinstance(raw_rank, str) and raw_rank.strip():
        rank = raw_rank.strip().upper()
    elif isinstance(raw_rank, int):
        rank = _RANK_INT_TO_LETTER.get(raw_rank, "S" if raw_rank >= 4 else "A")
    elif rarity:
        rank = "S" if rarity >= 4 else "A"
    else:
        rank = None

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

    passive, additional_text = _extract_passive_and_additional(raw, textmap)
    skill_raw = raw.get("skill")
    skill = _localize_optional(textmap, skill_raw) if isinstance(skill_raw, str) else None
    fairy_raw = raw.get("fairy_recommend")
    if isinstance(fairy_raw, dict):
        fairy_recommend = json.dumps(fairy_raw, ensure_ascii=False)
    else:
        fairy_recommend = _localize_optional(textmap, fairy_raw)

    if "additionalAbilityRules" in raw:
        rules = _parse_additional_ability_rules(raw.get("additionalAbilityRules"))
    elif "additional_ability_rules" in raw:
        rules = _parse_additional_ability_rules(raw.get("additional_ability_rules"))
    else:
        rules = _derive_additional_rules(additional_text, element)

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
        element_type=element_type,
        faction=faction,
        camp=camp_dict,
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
    if raw is None:
        return AdditionalAbilityRules()
    if not isinstance(raw, dict):
        raise ValueError(
            f"additionalAbilityRules: se esperaba dict, se recibió {type(raw).__name__}"
        )

    same_faction = raw.get("sameFaction")
    if same_faction is None:
        same_faction = raw.get("same_faction")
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
    """Normaliza un diccionario crudo de Nanoka (real o legacy) a WEngineRecord."""
    _require_dict(raw, "parse_wengine")

    w_id = _require_id(raw.get("id"), "wengine.id")
    name_raw = raw.get("localized_name") or raw.get("name") or raw.get("en") or w_id
    name = sanitize_game_markup(_localize_optional(textmap, str(name_raw)) or w_id)

    weapon_type = raw.get("weapon_type")
    if not isinstance(weapon_type, dict):
        raw_type = raw.get("type")
        if isinstance(raw_type, int) and raw_type in TYPE_ID_MAP:
            weapon_type = {str(raw_type): TYPE_ID_MAP[raw_type], "name": TYPE_ID_MAP[raw_type]}
        else:
            weapon_type = {}

    if raw.get("rarity") is not None:
        rarity = _int(raw.get("rarity"), ctx="wengine.rarity")
    elif isinstance(raw.get("rank"), int):
        rarity = raw["rank"]
    else:
        rarity = 0

    atk_source = raw.get("atk_base") if raw.get("atk_base") is not None else raw.get("atk", 0.0)
    atk_base = _float(atk_source, ctx="wengine.atk_base")

    sub_raw = raw.get("secondary_stat") if raw.get("secondary_stat") is not None else raw.get("sub")
    if isinstance(sub_raw, str):
        secondary_stat = SUB_STAT_ES_MAP.get(sub_raw.strip(), sub_raw.strip())
    else:
        secondary_stat = None

    effect_raw = raw.get("effect") if raw.get("effect") is not None else raw.get("desc")
    effect = sanitize_game_markup(str(effect_raw)) if effect_raw is not None else None

    stats = raw.get("stats")
    if not isinstance(stats, dict):
        stats = {}

    return WEngineRecord(
        id=w_id,
        name=name,
        weapon_type=weapon_type,
        rarity=rarity,
        atk_base=atk_base,
        secondary_stat=secondary_stat,
        effect=effect,
        stats=stats,
    )


# --------------------------------------------------------------------------- compatibilidad


def normalize_agent(raw: dict[str, Any]) -> AgentRecord:
    return parse_agent(raw)


def normalize_wengine(raw: dict[str, Any]) -> WEngineRecord:
    return parse_wengine(raw)


def build_agents(
    source: Iterable[dict[str, Any]],
    textmap: Optional[Any] = None,
    resolver: Optional[Any] = None,
) -> list[AgentRecord]:
    return [parse_agent(item, textmap=textmap, resolver=resolver) for item in source]


def build_wengines(
    source: Iterable[dict[str, Any]], textmap: Optional[Any] = None
) -> list[WEngineRecord]:
    return [parse_wengine(item, textmap=textmap) for item in source]


def export_records(records: Iterable[Any], path: str | Path) -> None:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    data = [
        asdict(record) if hasattr(record, "__dataclass_fields__") else record
        for record in records
    ]
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
