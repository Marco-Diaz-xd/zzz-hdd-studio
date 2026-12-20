"""Regression tests for v1.0 ETL fixes: beta_diff dict-vs-dataclass, per-field diffs, real Nanoka & locs ES schemas."""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from zzz_hdd_etl.beta_diff import compute_diff
from zzz_hdd_etl.builder import parse_agent, parse_wengine
from zzz_hdd_etl.textmap_es import SpanishTextMap, sanitize_game_markup


def test_compute_diff_dict_vs_dataclass_no_false_positive():
    rec = parse_agent(
        {
            "id": "1011",
            "en": "Anby",
            "rank": 3,
            "type": 2,
            "element": 203,
            "camp": 1,
        }
    )
    diffs = compute_diff({"1011": asdict(rec)}, {"1011": rec}, per_field=True)
    assert diffs == []


def test_compute_diff_per_field_reports_exact_changed_fields():
    old = {"1011": {"id": "1011", "name": "Anby", "element": "Eléctrico", "rarity": 3}}
    new = {"1011": {"id": "1011", "name": "Anby", "element": "Fuego", "rarity": 4}}
    diffs = compute_diff(old, new, version_from="3.4", version_to="3.5.3", per_field=True)
    by_field = {d.field: d for d in diffs}
    assert set(by_field.keys()) == {"element", "rarity"}
    assert by_field["element"].old == "Eléctrico"
    assert by_field["element"].new == "Fuego"
    assert by_field["element"].severity == "warning"
    assert by_field["rarity"].severity == "breaking"
    assert by_field["element"].entity_name == "Anby"


def test_parse_real_nanoka_character_list_and_new_types():
    anby = parse_agent(
        {
            "id": "1011",
            "code": "Anby",
            "rank": 3,
            "type": 2,
            "element": 203,
            "camp": 1,
            "icon": "IconRole01",
            "en": "Anby",
        }
    )
    assert anby.element == "Eléctrico"
    assert anby.specialty == "Aturdimiento"
    assert anby.faction == "Liebres Astutas"
    assert anby.rank == "A"
    assert anby.rarity == 3

    remielle = parse_agent(
        {
            "id": "1581",
            "code": "Remielle",
            "rank": 4,
            "type": 3,
            "element": 300,
            "camp": 13,
            "en": "Remielle",
        }
    )
    assert remielle.element == "Lumiflux"
    assert remielle.specialty == "Anomalía"
    assert remielle.rank == "S"

    sunbringer = parse_agent(
        {
            "id": "1601",
            "code": "Sunbringer",
            "rank": 4,
            "type": 7,
            "element": 201,
            "camp": 1,
            "en": "Sunbringer",
        }
    )
    assert sunbringer.specialty == "Armero"
    assert sunbringer.element == "Fuego"


def test_parse_real_nanoka_passive_list_and_additional_rules():
    anby = parse_agent(
        {
            "id": "1011",
            "en": "Anby",
            "rank": 3,
            "type": 2,
            "element": 203,
            "camp": 1,
            "passive": {
                "level": {
                    "1011501": {
                        "level": 1,
                        "id": 1011501,
                        "name": ["Core Passive: Voltage", "Additional Ability: Parallel"],
                        "desc": [
                            "Deal <color=#2BAD00>32%</color> extra Daze.",
                            "When another character in your squad shares the same Attribute or Faction: gain Energy.",
                        ],
                    }
                }
            },
        }
    )
    assert anby.passive == "Deal 32% extra Daze."
    assert anby.additional_ability_rules.same_faction is True
    assert "Eléctrico" in anby.additional_ability_rules.attributes


def test_parse_real_nanoka_weapon_list_schema():
    we = parse_wengine(
        {
            "id": "14124",
            "icon": "Weapon_S_1241",
            "rank": 4,
            "type": 1,
            "en": "Riot Suppressor Mark VI",
            "atk": 713,
            "sub": "CRIT DMG",
            "desc": "Potencia <color=#2BAD00>Daño Etéreo</color>.",
        }
    )
    assert we.rarity == 4
    assert we.atk_base == 713.0
    assert we.secondary_stat == "Daño CRIT"
    assert we.weapon_type["name"] == "Atacante"
    assert we.effect == "Potencia Daño Etéreo."


def test_textmap_loads_enka_locs_es(tmp_path: Path):
    locs = tmp_path / "locs.json"
    locs.write_text(
        json.dumps({"en": {"Item_Weapon_A_1011_Name": "Demara"}, "es": {"Item_Weapon_A_1011_Name": "Batería de Demara (II)"}}, ensure_ascii=False),
        encoding="utf-8",
    )
    tm = SpanishTextMap(template_path=str(locs))
    assert tm.get_text("Item_Weapon_A_1011_Name") == "Batería de Demara (II)"
    assert sanitize_game_markup("Cuna del <i>kraken</i>\u00a030%") == "Cuna del kraken 30%"


def test_enka_resolver_parses_nested_colors_and_icon(tmp_path: Path):
    from zzz_hdd_etl.enka_assets import EnkaAssetResolver

    store = tmp_path / "avatars.json"
    store.write_text(
        json.dumps(
            {
                "1011": {
                    "Name": "Avatar_Female_Size02_Anbi",
                    "Image": "/ui/zzz/IconRole01.png",
                    "Colors": {
                        "Accent": "#aece32",
                        "AccentExtra": "#dcfa22",
                        "Mindscape": "#dcfa22",
                    },
                }
            }
        ),
        encoding="utf-8",
    )
    resolver = EnkaAssetResolver(auto_load_store=False)
    assert resolver.load_avatars_store(store) is True
    assert resolver.accent["1011"] == "#aece32"
    assert resolver.mindscape["1011"] == "#dcfa22"
    assert resolver.resolve_icon("IconRole01") == "https://enka.network/ui/zzz/IconRole01.png"


def test_compute_diff_per_field_reports_added_and_removed_none_keys():
    old = {"101": {"id": "101", "element": "Fuego", "passive": "Quemar", "campo_viejo": None}}
    new = {"101": {"id": "101", "element": None, "passive": None, "campo_nuevo": None}}
    diffs = compute_diff(old, new, per_field=True)
    by_field = {d.field: d for d in diffs}
    assert set(by_field.keys()) == {"element", "passive", "campo_nuevo", "campo_viejo"}
    assert by_field["element"].old == "Fuego"
    assert by_field["element"].new is None
    assert by_field["campo_nuevo"].old is None
    assert by_field["campo_nuevo"].new is None


def test_parse_agent_and_wengine_reject_none_and_bool_ids_accept_int():
    import pytest

    for bad_id in (None, "", "   ", True, False, [], {}):
        with pytest.raises(ValueError):
            parse_agent({"id": bad_id, "name": "Test"})
        with pytest.raises(ValueError):
            parse_wengine({"id": bad_id, "name": "Test"})

    assert parse_agent({"id": 1011, "name": "Anby"}).id == "1011"
    assert parse_wengine({"id": 13101, "name": "Demara"}).id == "13101"
