"""TDD RED suite: unit tests and destructive test cases for url_parser.py parse_agent_target.

These tests MUST fail initially (RED phase) before the implementation is coded.
See DESIGN_SPEC.md: url_parser.py -> parse_agent_target(raw: str) -> AgentTarget
"""

from zzz_hdd_etl.url_parser import parse_agent_target


class TestParseAgentTargetNumericId:
    """Test parsing a numeric agent ID string."""

    def test_numeric_id_returns_agent_target_with_id(self):
        result = parse_agent_target("1671")
        assert result.id == "1671"

    def test_numeric_id_is_string_not_int(self):
        result = parse_agent_target("1671")
        assert isinstance(result.id, str)


class TestParseAgentTargetName:
    """Test parsing an agent name string."""

    def test_name_returns_agent_target_with_name(self):
        result = parse_agent_target("Anby")
        assert result.name == "Anby"

    def test_name_case_preservation(self):
        result = parse_agent_target("Rena")
        assert result.name == "Rena"


class TestParseAgentTargetGachaBaseUrl:
    """Test parsing a GachaBase URL extracting the agent ID."""

    def test_gachabase_url_extracts_id(self):
        url = "https://zzz.gachabase.net/agents/1671/1671/beta?lang=en"
        result = parse_agent_target(url)
        assert result.id == "1671"

    def test_gachabase_url_returns_id_not_name(self):
        url = "https://zzz.gachabase.net/agents/1671/1671/beta?lang=en"
        result = parse_agent_target(url)
        assert not hasattr(result, "name") or result.name is None


class TestParseAgentTargetDestructiveNull:
    """Destructive tests: null and empty inputs must raise appropriate errors."""

    def test_none_raises_type_error(self):
        try:
            parse_agent_target(None)
            assert False, "Expected TypeError for None input"
        except TypeError:
            pass  # Expected

    # None is not a str, so TypeError is raised (type check first)
    # The value-error test is not applicable for None since type check happens first

    def test_empty_string_raises_value_error(self):
        try:
            parse_agent_target("")
            assert False, "Expected ValueError for empty string"
        except ValueError:
            pass  # Expected

    def test_whitespace_only_raises_value_error(self):
        try:
            parse_agent_target("   ")
            assert False, "Expected ValueError for whitespace-only string"
        except ValueError:
            pass  # Expected


class TestParseAgentTargetDestructiveInvalid:
    """Destructive tests: invalid input types and formats."""

    def test_list_input_raises_type_error(self):
        try:
            parse_agent_target(["1671"])
            assert False, "Expected TypeError for list input"
        except TypeError:
            pass  # Expected

    def test_dict_input_raises_type_error(self):
        try:
            parse_agent_target({"raw": "1671"})
            assert False, "Expected TypeError for dict input"
        except TypeError:
            pass  # Expected

    def test_unicode_agent_name_returns_name(self):
        result = parse_agent_target("«Фусс»")
        assert result.name == "«Фусс»"


class TestParseAgentTargetDestructiveBorders:
    """Border/edge case tests."""

    def test_single_digit_id(self):
        result = parse_agent_target("1")
        assert result.id == "1"

    def test_large_numeric_id(self):
        result = parse_agent_target("999999")
        assert result.id == "999999"

    def test_id_with_leading_zeros(self):
        result = parse_agent_target("001671")
        assert result.id == "001671"

    def test_gachabase_url_without_query(self):
        url = "https://zzz.gachabase.net/agents/1671/1671/"
        result = parse_agent_target(url)
        assert result.id == "1671"

    def test_gachabase_url_different_path_structure(self):
        url = "https://zzz.gachabase.net/agents/47/47/beta"
        result = parse_agent_target(url)
        assert result.id == "47"


class TestParseAgentTargetOutputStructure:
    """Test the structural invariants of the returned AgentTarget."""

    def test_result_has_id_or_name_attribute(self):
        # Numeric ID case
        result = parse_agent_target("1671")
        assert hasattr(result, "id")
        assert result.id == "1671"

        # Name case
        result = parse_agent_target("Anby")
        assert hasattr(result, "name")
        assert result.name == "Anby"

        # URL case
        url = "https://zzz.gachabase.net/agents/1671/1671/beta?lang=en"
        result = parse_agent_target(url)
        assert hasattr(result, "id")
        assert result.id == "1671"


# Invariant: every test below must fail initially (RED phase)
# The AgentTarget type should have at minimum .id or .name attribute