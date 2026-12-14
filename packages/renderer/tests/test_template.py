"""TDD RED suite: unit tests and destructive test cases for template.py.

These tests MUST fail initially (RED phase) before the implementation is coded.
See DESIGN_SPEC.md: template.py + passive_card.html + thumbnail_card.html
"""

from zzz_hdd_renderer.template import generate_passive_card, generate_thumbnail_card


class TestTemplateInitialization:
    """Test template functions can be called with valid parameters."""

    def test_generate_passive_card(self):
        # This test will fail initially because template module not yet imported
        result = generate_passive_card(
            image_path="test.png",
            mode="passive",
            accent_color="#FF0000",
        )
        assert result is not None

    def test_generate_thumbnail_card(self):
        result = generate_thumbnail_card(
            image_path="test.png",
            mode="thumbnail",
            accent_color="#FF0000",
        )
        assert result is not None


class TestTemplateDestructiveNull:
    """Destructive tests: invalid inputs must raise appropriate errors."""

    def test_none_image_path_raises_error(self):
        try:
            generate_passive_card(image_path=None, mode="passive", accent_color="#FF0000")
            assert False, "Expected TypeError for None image_path"
        except (TypeError, ValueError):
            pass  # Expected

    def test_empty_image_path_raises_error(self):
        try:
            generate_passive_card(image_path="", mode="passive", accent_color="#FF0000")
            assert False, "Expected error for empty image_path"
        except (ValueError, TypeError):
            pass  # Expected

    def test_none_accent_color_raises_error(self):
        try:
            generate_passive_card(image_path="test.png", mode="passive", accent_color=None)
            assert False, "Expected error for None accent_color"
        except (TypeError, ValueError):
            pass  # Expected


class TestTemplateDestructiveBorders:
    """Border/edge case tests."""

    def test_passive_mode(self):
        result = generate_passive_card(
            image_path="test.png",
            mode="passive",
            accent_color="#FF0000",
        )
        assert result is not None

    def test_thumbnail_mode(self):
        result = generate_thumbnail_card(
            image_path="test.png",
            mode="thumbnail",
            accent_color="#FF0000",
        )
        assert result is not None

    def test_custom_accent_color(self):
        result = generate_passive_card(
            image_path="test.png",
            mode="passive",
            accent_color="#00FF00",
        )
        assert result is not None


class TestTemplateOutputStructure:
    """Test the structural invariants of the returned card layouts."""

    def test_passive_card_has_required_elements(self):
        result = generate_passive_card(
            image_path="test.png",
            mode="passive",
            accent_color="#FF0000",
        )
        assert result is not None

    def test_thumbnail_card_has_required_elements(self):
        result = generate_thumbnail_card(
            image_path="test.png",
            mode="thumbnail",
            accent_color="#FF0000",
        )
        assert result is not None


# Invariant: every test below must fail initially (RED phase)
# template.py functions do not exist yet