import os
import time
from pathlib import Path

from wechat_open_source_finder.core.cache import FileCache


def test_file_cache_round_trips_text_and_json(tmp_path: Path) -> None:
    cache = FileCache(root=tmp_path)

    cache.set_text("search", "key", "hello")
    cache.set_json("pages", "key", {"a": 1})

    assert cache.get_text("search", "key") == "hello"
    assert cache.get_json("pages", "key") == {"a": 1}


def test_file_cache_returns_none_for_missing_entries(tmp_path: Path) -> None:
    cache = FileCache(root=tmp_path)

    assert cache.get_text("search", "absent") is None
    assert cache.get_json("pages", "absent") is None


def test_file_cache_expires_stale_entries(tmp_path: Path) -> None:
    cache = FileCache(root=tmp_path, ttl_seconds=60)
    cache.set_text("search", "key", "hello")

    # Fresh within the TTL window.
    assert cache.get_text("search", "key") == "hello"

    # Backdate the file so it is older than the TTL.
    path = cache._path("search", "key", "txt")
    old = time.time() - 120
    os.utime(path, (old, old))

    assert cache.get_text("search", "key") is None


def test_file_cache_without_ttl_never_expires(tmp_path: Path) -> None:
    cache = FileCache(root=tmp_path)
    cache.set_text("search", "key", "hello")

    path = cache._path("search", "key", "txt")
    old = time.time() - 10_000
    os.utime(path, (old, old))

    assert cache.get_text("search", "key") == "hello"
