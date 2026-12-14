"""TDD RED suite: unit tests and destructive test cases for alpha_crop.py compute_visual_anchor.

These tests MUST fail initially (RED phase) before the implementation is coded.
See DESIGN_SPEC.md: alpha_crop.py -> compute_visual_anchor(image) -> VisualAnchor
"""

from zzz_hdd_renderer.alpha_crop import compute_visual_anchor, VisualAnchor


class TestComputeVisualAnchorInitialization:
    """Test compute_visual_anchor can be called with valid images."""

    def test_anchor_with_valid_image(self):
        # This test will fail initially because alpha_crop module not yet imported
        from PIL import Image
        img = Image.new("RGBA", (100, 100), (255, 0, 0, 255))
        result = compute_visual_anchor(img)
        assert result is not None


class TestComputeVisualAnchorDestructiveNull:
    """Destructive tests: invalid inputs must raise appropriate errors."""

    def test_none_image_raises_error(self):
        try:
            compute_visual_anchor(None)
            assert False, "Expected TypeError for None image"
        except (TypeError, ValueError):
            pass  # Expected

    def test_empty_image_raises_error(self):
        from PIL import Image
        img = Image.new("RGBA", (0, 0), (0, 0, 0, 0))
        try:
            compute_visual_anchor(img)
            assert False, "Expected error for empty image"
        except (ValueError, TypeError):
            pass  # Expected


class TestComputeVisualAnchorDestructiveBorders:
    """Border/edge case tests."""

    def test_all_transparent_image(self):
        from PIL import Image
        img = Image.new("RGBA", (100, 100), (0, 0, 0, 0))
        result = compute_visual_anchor(img)
        # Should handle gracefully - return default/zero anchor
        assert result is not None

    def test_all_opaque_image(self):
        from PIL import Image
        img = Image.new("RGBA", (100, 100), (255, 255, 255, 255))
        result = compute_visual_anchor(img)
        assert result is not None


class TestComputeVisualAnchorOutputStructure:
    """Test the structural invariants of the returned VisualAnchor."""

    def test_result_has_bounding_box(self):
        from PIL import Image
        img = Image.new("RGBA", (100, 100), (255, 0, 0, 255))
        result = compute_visual_anchor(img)
        assert hasattr(result, "bbox") or hasattr(result, "box")

    def test_bbox_has_valid_coordinates(self):
        from PIL import Image
        img = Image.new("RGBA", (100, 100), (255, 0, 0, 255))
        result = compute_visual_anchor(img)
        bbox = getattr(result, "bbox", None)
        if bbox:
            assert len(bbox) == 4  # (x1, y1, x2, y2)


# Invariant: every test below must fail initially (RED phase)
# compute_visual_anchor function and VisualAnchor class do not exist yet