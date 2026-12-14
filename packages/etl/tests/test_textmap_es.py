"""Unit and destructive tests for textmap_es.py SpanishTextMap and sanitize_game_markup."""

import json
from pathlib import Path
import pytest

from zzz_hdd_etl.textmap_es import SpanishTextMap, sanitize_game_markup


@pytest.fixture()
def sample_textmaps(tmp_path: Path) -> tuple[str, str]:
    base = tmp_path / "TextMap_ESTemplateTb.json"
    over = tmp_path / "TextMap_ESOverwriteTemplateTb.json"
    base.write_text(
        json.dumps(
            {
                "K1": "Texto viejo",
                "K2": "Solo base",
                "Secilia_Desc": "Inflige <color=#2BAD00>Daño de Viento</color>.",
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    over.write_text(
        json.dumps({"K1": "Texto corregido"}, ensure_ascii=False),
        encoding="utf-8",
    )
    return str(base), str(over)


class TestSpanishTextMapInitialization:
    def test_load_template_file(self, sample_textmaps: tuple[str, str]):
        base, _ = sample_textmaps
        map_obj = SpanishTextMap(template_path=base)
        assert map_obj.get_text("K1") == "Texto viejo"

    def test_load_overwrite_file(self, sample_textmaps: tuple[str, str]):
        base, over = sample_textmaps
        map_obj = SpanishTextMap(template_path=base, overwrite_path=over)
        assert map_obj.get_text("K1") == "Texto corregido"
        assert map_obj.get_text("K2") == "Solo base"


class TestSpanishTextMapDestructiveNullAndInvalid:
    def test_none_template_path_raises_error(self):
        with pytest.raises((ValueError, TypeError)):
            SpanishTextMap(template_path=None)  # type: ignore[arg-type]

    def test_empty_string_template_path_raises_error(self):
        with pytest.raises(ValueError):
            SpanishTextMap(template_path="")

    def test_optional_overwrite_path(self, sample_textmaps: tuple[str, str]):
        base, _ = sample_textmaps
        map_obj = SpanishTextMap(template_path=base, overwrite_path=None)
        assert map_obj.overwrite is None


class TestSpanishTextMapDestructiveBorders:
    def test_missing_template_file_raises_error(self, tmp_path: Path):
        with pytest.raises(FileNotFoundError):
            SpanishTextMap(template_path=str(tmp_path / "NonExistentFile.json"))

    def test_invalid_json_template_raises_error(self, tmp_path: Path):
        bad = tmp_path / "bad.json"
        bad.write_text("not valid json {{{", encoding="utf-8")
        with pytest.raises(json.JSONDecodeError):
            SpanishTextMap(template_path=str(bad))


class TestSpanishTextMapSanitizeMarkup:
    def test_remove_color_tags(self):
        result = sanitize_game_markup(
            "Inflige <color=#ff0000>Daño Eléctrico</color> en área."
        )
        assert result == "Inflige Daño Eléctrico en área."

    def test_remove_bold_tags(self):
        result = sanitize_game_markup("<b>Pasiva</b> **negrita**")
        assert result == "Pasiva negrita"


class TestSpanishTextMapOutputStructure:
    def test_render_cleans_markup(self, sample_textmaps: tuple[str, str]):
        base, over = sample_textmaps
        map_obj = SpanishTextMap(template_path=base, overwrite_path=over)
        assert map_obj.render("Secilia_Desc") == "Inflige Daño de Viento."

    def test_glossary_fallback_for_missing_beta_key(self, sample_textmaps: tuple[str, str]):
        base, _ = sample_textmaps
        map_obj = SpanishTextMap(template_path=base)
        assert map_obj.get_text("anomalia") == "Anomalía"
        assert map_obj.get_text("UNKNOWN_KEY", default="fallback") == "fallback"
