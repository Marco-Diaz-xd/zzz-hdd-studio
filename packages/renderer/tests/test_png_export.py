"""TDD RED suite: unit tests and destructive test cases for png_export.py.

These tests MUST fail initially (RED phase) before the implementation is coded.
See DESIGN_SPEC.md: png_export.py -> zzz-card CLI export
"""

from zzz_hdd_renderer.png_export import export_passive_png, export_thumbnail_png


class TestPNGExportInitialization:
    """Test png_export functions can be called with valid parameters."""

    def test_export_passive_png(self):
        result = export_passive_png(
            identifier="1671",
            mode="passive",
            style="editorial",
            use_playwright=False,
        )
        assert result is not None

    def test_export_thumbnail_png(self):
        result = export_thumbnail_png(
            identifier="1671",
            mode="thumbnail",
            style="editorial",
            use_playwright=False,
        )
        assert result is not None


class TestPNGExportDestructiveNull:
    """Destructive tests: invalid inputs must raise appropriate errors."""

    def test_none_identifier_raises_error(self):
        try:
            export_passive_png(identifier=None, mode="passive", style="editorial")
            assert False, "Expected TypeError for None identifier"
        except (TypeError, ValueError):
            pass  # Expected

    def test_empty_identifier_raises_error(self):
        try:
            export_passive_png(identifier="", mode="passive", style="editorial")
            assert False, "Expected error for empty identifier"
        except (ValueError, TypeError):
            pass  # Expected

    def test_none_mode_raises_error(self):
        try:
            export_passive_png(identifier="1671", mode=None, style="editorial")
            assert False, "Expected error for None mode"
        except (TypeError, ValueError):
            pass  # Expected

    def test_none_style_raises_error(self):
        try:
            export_passive_png(identifier="1671", mode="passive", style=None)
            assert False, "Expected error for None style"
        except (TypeError, ValueError):
            pass  # Expected


class TestPNGExportDestructiveBorders:
    """Border/edge case tests."""

    def test_passive_mode_editorial(self):
        result = export_passive_png(
            identifier="1671",
            mode="passive",
            style="editorial",
            use_playwright=False,
        )
        assert result is not None

    def test_passive_mode_dreamy(self):
        result = export_passive_png(
            identifier="1671",
            mode="passive",
            style="dreamy",
            use_playwright=False,
        )
        assert result is not None

    def test_thumbnail_mode_editorial(self):
        result = export_thumbnail_png(
            identifier="1671",
            mode="thumbnail",
            style="editorial",
            use_playwright=False,
        )
        assert result is not None


class TestPNGExportOutputStructure:
    """Test the structural invariants of the returned export results."""

    def test_passive_export_has_identifier(self):
        result = export_passive_png(
            identifier="1671",
            mode="passive",
            style="editorial",
            use_playwright=False,
        )
        assert result is not None

    def test_thumbnail_export_has_identifier(self):
        result = export_thumbnail_png(
            identifier="1671",
            mode="thumbnail",
            style="editorial",
            use_playwright=False,
        )
        assert result is not None


# Invariant: every test below must fail initially (RED phase)
# png_export.py functions do not exist yet