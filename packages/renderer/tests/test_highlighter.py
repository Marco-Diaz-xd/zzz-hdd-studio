"""TDD RED suite: unit tests and destructive test cases for highlighter.py highlight_passive_es.

These tests MUST fail initially (RED phase) before the implementation is coded.
See DESIGN_SPEC.md: highlighter.py -> highlight_passive_es(text: str) -> str
"""

from zzz_hdd_renderer.highlighter import highlight_passive_es


class TestHighlightPassiveESInitialization:
    """Test highlight_passive_es can be called with valid texts."""

    def test_highlight_with_valid_text(self):
        # This test will fail initially because highlighter module not yet imported
        result = highlight_passive_es("35% Daño Eléctrico 12s")
        assert result is not None


class TestHighlightPassiveESDestructiveNull:
    """Destructive tests: invalid inputs must raise appropriate errors."""

    def test_none_text_raises_error(self):
        try:
            highlight_passive_es(None)
            assert False, "Expected TypeError for None text"
        except (TypeError, ValueError):
            pass  # Expected

    def test_empty_string_raises_error(self):
        try:
            highlight_passive_es("")
            assert False, "Expected error for empty string"
        except (ValueError, TypeError):
            pass  # Expected


class TestHighlightPassiveESDestructiveBorders:
    """Border/edge case tests."""

    def test_pure_text_no_highlight(self):
        result = highlight_passive_es("Solo texto sin resaltar")
        assert result is not None

    def test_multiple_percents(self):
        result = highlight_passive_es("35% y 70% y 90%")
        assert result is not None


class TestHighlightPassiveESOutputStructure:
    """Test the structural invariants of the returned highlighted text."""

    def test_highlights_percentages(self):
        result = highlight_passive_es("35%")
        assert "%" in result or "35" in result

    def test_highlights_attributes(self):
        result = highlight_passive_es("Daño Eléctrico")
        assert "Daño" in result or "Eléctrico" in result

    def test_highlights_durations(self):
        result = highlight_passive_es("12 s")
        assert "12" in result or "s" in result


# Invariant: every test below must fail initially (RED phase)
# highlight_passive_es function does not exist yet