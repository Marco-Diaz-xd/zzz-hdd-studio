"""TDD RED suite: unit tests and destructive test cases for nanoka_client.py."""

from zzz_hdd_etl.nanoka_client import NanokaClient


class TestNanokaClientInitialization:
    """Test NanokaClient can be instantiated with valid parameters."""

    def test_client_with_valid_base_url(self):
        client = NanokaClient(base_url="https://static.nanoka.cc")
        assert client.base_url == "https://static.nanoka.cc"

    def test_client_with_version(self):
        client = NanokaClient(base_url="https://static.nanoka.cc", version="zzz")
        assert client.version == "zzz"


class TestNanokaClientDestructiveNullAndInvalid:
    """Destructive tests: invalid inputs must raise appropriate errors."""

    def test_none_base_url_raises_value_error(self):
        try:
            NanokaClient(base_url=None)
            assert False, "Expected ValueError for None base_url"
        except (ValueError, TypeError):
            pass  # Expected

    def test_empty_string_base_url_raises_value_error(self):
        try:
            NanokaClient(base_url="")
            assert False, "Expected ValueError for empty base_url"
        except (ValueError, TypeError):
            pass  # Expected

    def test_none_version_handled_gracefully(self):
        # Version is optional, None should not crash init
        client = NanokaClient(base_url="https://static.nanoka.cc", version=None)
        assert client.version is None or client.version == ""


class TestNanokaClientDestructiveBorders:
    """Border/edge case tests."""

    def test_very_long_base_url(self):
        long_url = "https://" + "a" * 1000 + ".com"
        client = NanokaClient(base_url=long_url)
        assert client.base_url == long_url

    def test_base_url_with_trailing_slash(self):
        client = NanokaClient(base_url="https://static.nanoka.cc/")
        assert client.base_url.rstrip("/") == "https://static.nanoka.cc"


class TestNanokaClientMethodStructure:
    """Test the structural invariants of NanokaClient methods."""

    def test_fetch_requires_base_url(self):
        client = NanokaClient(base_url="https://static.nanoka.cc")
        # Method should exist and be callable
        assert hasattr(client, "fetch")

    def test_cache_dir_structure(self):
        client = NanokaClient(base_url="https://static.nanoka.cc", version="zzz")
        assert hasattr(client, "cache_dir") or hasattr(client, "_cache_dir")


# Invariant: every test below must fail initially (RED phase)
# NanokaClient class and its methods do not exist yet