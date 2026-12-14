"""TDD RED suite: unit tests and destructive test cases for postprocess.py.

These tests MUST fail initially (RED phase) before the implementation is coded.
See DESIGN_SPEC.md: postprocess.py procedural generation techniques.
"""

from zzz_hdd_renderer.postprocess import (
    generate_background,
    generate_halftone,
    generate_noise,
    generate_viñeta,
    generate_overlays,
)


class TestPostprocessInitialization:
    """Test postprocess functions can be called with valid parameters."""

    def test_generate_background(self):
        # This test will fail initially because postprocess module not yet imported
        result = generate_background((1920, 1080), (255, 0, 0))
        assert result is not None

    def test_generate_halftone(self):
        result = generate_halftone((1920, 1080), frequency=3, angle=45)
        assert result is not None

    def test_generate_noise(self):
        result = generate_noise((1920, 1080), intensity=4)
        assert result is not None

    def test_generate_viñeta(self):
        result = generate_viñeta((1920, 1080), inner_strength=30, outer_strength=50)
        assert result is not None

    def test_generate_overlays(self):
        result = generate_overlays((1920, 1080), color=(255, 0, 0), pattern="chips")
        assert result is not None


class TestPostprocessDestructiveNull:
    """Destructive tests: invalid inputs must raise appropriate errors."""

    def test_invalid_image_size_raises_error(self):
        try:
            generate_background((0, 0), (255, 0, 0))
            assert False, "Expected error for invalid size"
        except (ValueError, TypeError):
            pass  # Expected

    def test_negative_noise_intensity_raises_error(self):
        try:
            generate_noise((1920, 1080), intensity=-1)
            assert False, "Expected error for negative intensity"
        except (ValueError, TypeError):
            pass  # Expected

    def test_viñeta_negative_strengths_raises_error(self):
        try:
            generate_viñeta((1920, 1080), inner_strength=-1, outer_strength=50)
            assert False, "Expected error for negative inner strength"
        except (ValueError, TypeError):
            pass  # Expected


class TestPostprocessDestructiveBorders:
    """Border/edge case tests."""

    def test_zero_noise_intensity(self):
        result = generate_noise((1920, 1080), intensity=0)
        assert result is not None

    def test_max_noise_intensity(self):
        result = generate_noise((1920, 1080), intensity=10)
        assert result is not None

    def test_viñeta_zero_inner(self):
        result = generate_viñeta((1920, 1080), inner_strength=0, outer_strength=50)
        assert result is not None


class TestPostprocessOutputStructure:
    """Test the structural invariants of the returned processed images."""

    def test_background_has_correct_size(self):
        result = generate_background((1920, 1080), (255, 0, 0))
        assert result.size == (1920, 1080)

    def test_halftone_has_correct_size(self):
        result = generate_halftone((1920, 1080), frequency=3, angle=45)
        assert result.size == (1920, 1080)

    def test_noise_has_correct_size(self):
        result = generate_noise((1920, 1080), intensity=4)
        assert result.size == (1920, 1080)

    def test_viñeta_has_correct_size(self):
        result = generate_viñeta((1920, 1080), inner_strength=30, outer_strength=50)
        assert result.size == (1920, 1080)


# Invariant: every test below must fail initially (RED phase)
# postprocess.py functions do not exist yet