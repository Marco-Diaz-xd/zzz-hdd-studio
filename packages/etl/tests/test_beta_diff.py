"""Unit and destructive tests for beta_diff.py: BetaDiffRecord, compute_diff, export_changelog."""

import json
import os
import tempfile
from pathlib import Path

from zzz_hdd_etl.beta_diff import BetaDiffRecord, compute_diff, export_changelog


def make_diff(id="1011", field="value", old=None, new=None, vf=None, vt=None):
    return BetaDiffRecord(
        id=id, field=field, old=old, new=new,
        version_from=vf, version_to=vt,
    )


class TestBetaDiffRecord:
    def test_create_diff_record(self):
        d = make_diff()
        assert isinstance(d, BetaDiffRecord)
        assert d.id == "1011"
        assert d.field == "value"
        assert d.version_from is None
        assert d.version_to is None

    def test_record_is_frozen(self):
        d = make_diff()
        try:
            d.id = "otro"  # type: ignore[misc]
            assert False, "Expected FrozenInstanceError"
        except Exception:
            pass

    def test_record_has_required_fields(self):
        d = make_diff(old={"a": 1}, new={"a": 2}, vf="v1", vt="v2")
        assert d.id == "1011"
        assert d.field == "value"
        assert d.old == {"a": 1}
        assert d.new == {"a": 2}
        assert d.version_from == "v1"
        assert d.version_to == "v2"


class TestComputeDiff:
    def test_compute_diff_no_changes(self):
        old = {"1011": {"name": "Anby"}, "1211": {"name": "Billy"}}
        new = {"1011": {"name": "Anby"}, "1211": {"name": "Billy"}}
        diffs = compute_diff(old, new)
        assert diffs == []

    def test_compute_diff_modified(self):
        old = {"1011": {"name": "Anby"}, "1211": {"name": "Billy"}}
        new = {"1011": {"name": "Anby Modified"}, "1211": {"name": "Billy"}}
        diffs = compute_diff(old, new)
        assert len(diffs) == 1
        assert diffs[0].id == "1011"
        assert diffs[0].old == {"name": "Anby"}
        assert diffs[0].new == {"name": "Anby Modified"}

    def test_compute_diff_added(self):
        old = {"1011": {"name": "Anby"}}
        new = {"1011": {"name": "Anby"}, "1311": {"name": "March"}}
        diffs = compute_diff(old, new)
        assert len(diffs) == 1
        assert diffs[0].id == "1311"
        assert diffs[0].old is None
        assert diffs[0].new == {"name": "March"}

    def test_compute_diff_removed(self):
        old = {"1011": {"name": "Anby"}, "1311": {"name": "March"}}
        new = {"1011": {"name": "Anby"}}
        diffs = compute_diff(old, new)
        assert len(diffs) == 1
        assert diffs[0].id == "1311"
        assert diffs[0].old == {"name": "March"}
        assert diffs[0].new is None

    def test_compute_diff_with_versions(self):
        old = {"1011": {"a": 1}}
        new = {"1011": {"a": 2}}
        diffs = compute_diff(old, new, version_from="v1", version_to="v2")
        assert len(diffs) == 1
        assert diffs[0].version_from == "v1"
        assert diffs[0].version_to == "v2"

    def test_compute_diff_empty_both(self):
        diffs = compute_diff({}, {})
        assert diffs == []

    def test_compute_diff_only_old(self):
        old = {"1011": {"a": 1}}
        new = {}
        diffs = compute_diff(old, new)
        assert len(diffs) == 1
        assert diffs[0].id == "1011"
        assert diffs[0].new is None

    def test_compute_diff_only_new(self):
        old = {}
        new = {"1011": {"a": 1}}
        diffs = compute_diff(old, new)
        assert len(diffs) == 1
        assert diffs[0].id == "1011"
        assert diffs[0].old is None


class TestExportChangelog:
    def test_export_changelog_writes_file(self):
        diffs = [make_diff(old={"a": 1}, new={"a": 2})]
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "changelog.json"
            export_changelog(diffs, p)
            assert p.is_file()
            data = json.loads(p.read_text(encoding="utf-8"))
            assert len(data) == 1
            assert data[0]["id"] == "1011"
            assert data[0]["old"] == {"a": 1}
            assert data[0]["new"] == {"a": 2}

    def test_export_changelog_empty(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "changelog.json"
            export_changelog([], p)
            assert p.is_file()
            data = json.loads(p.read_text(encoding="utf-8"))
            assert data == []

    def test_export_changelog_creates_dirs(self):
        diffs = [make_diff()]
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "sub" / "deep" / "changelog.json"
            export_changelog(diffs, p)
            assert p.is_file()
            data = json.loads(p.read_text(encoding="utf-8"))
            assert len(data) == 1
