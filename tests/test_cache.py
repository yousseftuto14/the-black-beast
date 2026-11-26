from src.api.cache import FileCache


def test_set_get(tmp_path):
    cache = FileCache(tmp_path, ttl_seconds=60)
    cache.set("player:#A", {"name": "Youssef", "trophies": 7200})
    assert cache.get("player:#A") == {"name": "Youssef", "trophies": 7200}


def test_expired_entry_is_discarded(tmp_path):
    cache = FileCache(tmp_path, ttl_seconds=-1)
    cache.set("key", {"a": 1})
    assert cache.get("key") is None
    assert cache.stats()["entries"] == 0


def test_disabled_cache(tmp_path):
    cache = FileCache(tmp_path, ttl_seconds=60, enabled=False)
    cache.set("key", {"a": 1})
    assert cache.get("key") is None
    assert cache.stats()["entries"] == 0


def test_clear_and_corrupt_file(tmp_path):
    cache = FileCache(tmp_path, ttl_seconds=60)
    cache.set("a", 1)
    cache.set("b", 2)
    assert cache.stats()["entries"] == 2
    assert cache.clear() == 2
    assert cache.get("a") is None

    path = cache._path_for("corrupt")
    path.write_text("{not json", encoding="utf-8")
    assert cache.get("corrupt") is None


def test_ttl_boundary(tmp_path):
    cache = FileCache(tmp_path, ttl_seconds=10)
    cache.set("k", "v")
    entry = cache._path_for("k")
    payload = entry.read_text(encoding="utf-8")
    assert '"k"' in payload and "cached_at" in payload
    assert cache.get("k") == "v"
