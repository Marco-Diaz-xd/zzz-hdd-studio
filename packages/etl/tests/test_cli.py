"""Unit and destructive tests for cli.py: zzz-etl sync / inspect."""

import json
import os
import tempfile
from pathlib import Path
from unittest.mock import patch

from zzz_hdd_etl.cli import inspect, main, sync


class TestCliSyncMock:
    def test_sync_mock_sample_writes_outputs(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            code = sync(
                version="mock-1.0",
                out=str(out),
                cache_dir=str(Path(td) / "cache"),
                mock_sample=True,
            )
            assert code == 0
            assert (out / "agents.json").is_file()
            assert (out / "wengines.json").is_file()
            assert (out / "changelog.json").is_file()

            agents = json.loads((out / "agents.json").read_text(encoding="utf-8"))
            assert len(agents) == 2
            ids = {a["id"] for a in agents}
            assert ids == {"1011", "1211"}
            anby = next(a for a in agents if a["id"] == "1011")
            assert anby["element"] == "Electric"
            assert anby["faction"] == "Belobog Industries"
            assert anby["rarity"] == 4
            assert anby["hit_type"] == "Stun"
            assert anby["additional_ability_rules"]["same_faction"] is True

            wengines = json.loads((out / "wengines.json").read_text(encoding="utf-8"))
            assert len(wengines) == 1
            assert wengines[0]["id"] == "WE01"

    def test_sync_mock_sample_default_out(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        code = sync(version="mock-1.0", mock_sample=True)
        assert code == 0
        assert (tmp_path / "apps" / "web" / "public" / "data" / "agents.json").is_file()

    def test_sync_mock_sample_creates_dirs(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "a" / "b" / "out"
            code = sync(version="mock-1.0", out=str(out), mock_sample=True)
            assert code == 0
            assert out.is_dir()


class TestCliSyncArgv:
    def test_main_sync_mock_sample(self):
        with tempfile.TemporaryDirectory() as td:
            out = str(Path(td) / "out")
            code = main(["sync", "--version", "mock-1.0", "--out", out, "--mock-sample"])
            assert code == 0
            assert Path(out, "agents.json").is_file()

    def test_main_sync_defaults(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        code = main(["sync", "--mock-sample"])
        assert code == 0
        assert (tmp_path / "apps" / "web" / "public" / "data" / "agents.json").is_file()


class TestCliInspect:
    def test_inspect_existing_file(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "data.json"
            p.write_text(json.dumps([{"id": "1"}]), encoding="utf-8")
            code = inspect(p)
            assert code == 0

    def test_inspect_missing_file(self):
        code = inspect("/no/such/file.json")
        assert code == 1

    def test_inspect_dict_data(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "dict.json"
            p.write_text(json.dumps({"a": 1}), encoding="utf-8")
            code = inspect(p)
            assert code == 0


class TestCliMainDestructive:
    def test_main_unknown_command(self):
        try:
            main(["nope"])
            assert False, "Expected SystemExit for unknown command"
        except SystemExit:
            pass

    def test_main_inspect_missing_file(self):
        code = main(["inspect", "--file", "/no/such/file.json"])
        assert code == 1
