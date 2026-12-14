"""Unit and destructive tests for builder.py: AgentRecord, WEngineRecord, parse_agent, parse_wengine."""

from zzz_hdd_etl.builder import (
    AdditionalAbilityRules,
    AgentRecord,
    WEngineRecord,
    build_agents,
    build_wengines,
    parse_agent,
    parse_wengine,
)


def make_agent_raw(overrides=None) -> dict:
    base = {
        "id": "1011",
        "name": "Anby",
        "element_type": {"name": "Electric"},
        "camp": {"name": "Belobog Industries"},
        "rarity": 4,
        "hit_type": "Stun",
        "stats": {"atk": 80, "def": 40},
        "passive": "pasiva_test",
        "skill": "skill_test",
        "fairy_recommend": "fairy_test",
        "additionalAbilityRules": {
            "sameFaction": True,
            "attributes": ["Daño Eléctrico"],
            "specialties": ["Aturdimiento"],
        },
    }
    if overrides:
        base.update(overrides)
    return base


class TestAgentRecordParse:
    def test_parse_agent_full(self):
        r = parse_agent(make_agent_raw())
        assert isinstance(r, AgentRecord)
        assert r.id == "1011"
        assert r.name == "Anby"
        assert r.element == "Electric"
        assert r.element_type == {"name": "Electric"}
        assert r.faction == "Belobog Industries"
        assert r.camp == {"name": "Belobog Industries"}
        assert r.rarity == 4
        assert r.hit_type == "Stun"
        assert r.stats == {"atk": 80, "def": 40}
        assert r.passive == "pasiva_test"
        assert r.skill == "skill_test"
        assert r.fairy_recommend == "fairy_test"
        assert r.additional_ability_rules.same_faction is True
        assert r.additional_ability_rules.attributes == ["Daño Eléctrico"]
        assert r.additional_ability_rules.specialties == ["Aturdimiento"]

    def test_parse_agent_missing_id_raises(self):
        try:
            parse_agent({"name": "Anby"})
            assert False, "Expected ValueError for missing id"
        except ValueError:
            pass

    def test_parse_agent_empty_id_raises(self):
        try:
            parse_agent({"id": "", "name": "Anby"})
            assert False, "Expected ValueError for empty id"
        except ValueError:
            pass

    def test_parse_agent_none_input_raises(self):
        try:
            parse_agent(None)  # type: ignore[arg-type]
            assert False, "Expected ValueError for None input"
        except ValueError:
            pass

    def test_parse_agent_non_dict_raises(self):
        try:
            parse_agent("no dict")  # type: ignore[arg-type]
            assert False, "Expected ValueError for non-dict input"
        except ValueError:
            pass

    def test_parse_agent_minimal(self):
        r = parse_agent({"id": "1", "name": "Solo"})
        assert r.id == "1"
        assert r.name == "Solo"
        assert r.element == ""
        assert r.faction == ""
        assert r.rarity == 0

    def test_parse_agent_leading_zeros_id_preserved(self):
        r = parse_agent({"id": "001011", "name": "Anby"})
        assert r.id == "001011"

    def test_build_agents_list(self):
        raws = [
            make_agent_raw({"id": "1011"}),
            make_agent_raw({"id": "1211", "name": "Billy"}),
        ]
        records = build_agents(raws)
        assert len(records) == 2
        assert records[0].id == "1011"
        assert records[1].id == "1211"


class TestWEngineRecordParse:
    def test_parse_wengine_full(self):
        raw = {
            "id": "WE01",
            "name": "Test Engine",
            "weapon_type": {"name": "Cannon"},
            "rarity": 4,
            "atk_base": 45.5,
            "secondary_stat": "Penetración",
            "effect": "Efecto de prueba",
            "stats": {"crit": 0.2},
        }
        w = parse_wengine(raw)
        assert isinstance(w, WEngineRecord)
        assert w.id == "WE01"
        assert w.name == "Test Engine"
        assert w.weapon_type == {"name": "Cannon"}
        assert w.rarity == 4
        assert w.atk_base == 45.5
        assert w.secondary_stat == "Penetración"
        assert w.effect == "Efecto de prueba"
        assert w.stats == {"crit": 0.2}

    def test_parse_wengine_missing_id_raises(self):
        try:
            parse_wengine({"name": "X"})
            assert False, "Expected ValueError for missing id"
        except ValueError:
            pass

    def test_parse_wengine_none_input_raises(self):
        try:
            parse_wengine(None)  # type: ignore[arg-type]
            assert False, "Expected ValueError for None input"
        except ValueError:
            pass

    def test_parse_wengine_minimal(self):
        w = parse_wengine({"id": "W1", "name": "W"})
        assert w.id == "W1"
        assert w.rarity == 0
        assert w.atk_base == 0.0

    def test_build_wengines_list(self):
        raws = [
            {"id": "W1", "name": "A", "rarity": 3, "atk_base": 40.0},
            {"id": "W2", "name": "B", "rarity": 5, "atk_base": 50.0},
        ]
        records = build_wengines(raws)
        assert len(records) == 2
        assert records[0].atk_base == 40.0
        assert records[1].atk_base == 50.0


class TestAdditionalAbilityRules:
    def test_rules_full(self):
        raw = {"sameFaction": True, "attributes": ["A"], "specialties": ["B"]}
        r = parse_agent(make_agent_raw({"additionalAbilityRules": raw}))
        assert r.additional_ability_rules.same_faction is True
        assert r.additional_ability_rules.attributes == ["A"]
        assert r.additional_ability_rules.specialties == ["B"]

    def test_rules_none(self):
        r = parse_agent(make_agent_raw({"additionalAbilityRules": None}))
        assert r.additional_ability_rules.same_faction is None
        assert r.additional_ability_rules.attributes == []
        assert r.additional_ability_rules.specialties == []

    def test_rules_invalid_type_raises(self):
        try:
            parse_agent(make_agent_raw({"additionalAbilityRules": "no dict"}))
            assert False, "Expected ValueError for invalid rules"
        except ValueError:
            pass

    def test_rules_attributes_non_list(self):
        r = parse_agent(
            make_agent_raw({"additionalAbilityRules": {"attributes": "no list"}})
        )
        assert r.additional_ability_rules.attributes == []


class TestAgentRecordInvariants:
    def test_record_is_frozen(self):
        r = parse_agent(make_agent_raw())
        try:
            r.name = "otro"  # type: ignore[misc]
            assert False, "Expected FrozenInstanceError"
        except Exception:
            pass

    def test_record_has_required_fields(self):
        r = parse_agent(make_agent_raw())
        for field in (
            "id", "name", "element", "element_type", "faction", "camp",
            "rarity", "specialty", "rank", "hit_type", "stats", "passive",
            "skill", "fairy_recommend", "additional_ability_rules",
            "accent_color", "mindscape_color", "icon_url",
        ):
            assert hasattr(r, field), f"Falta campo {field}"


class TestWEngineRecordInvariants:
    def test_record_is_frozen(self):
        w = parse_wengine({"id": "W1", "name": "W"})
        try:
            w.name = "otro"  # type: ignore[misc]
            assert False, "Expected FrozenInstanceError"
        except Exception:
            pass

    def test_record_has_required_fields(self):
        w = parse_wengine({"id": "W1", "name": "W"})
        for field in (
            "id", "name", "weapon_type", "rarity", "atk_base",
            "secondary_stat", "effect", "stats",
        ):
            assert hasattr(w, field), f"Falta campo {field}"
