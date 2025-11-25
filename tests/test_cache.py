"""Tests for the SimpleCache module."""

import time

import pytest

from src.cache import SimpleCache


class TestSimpleCache:
    """Test suite for SimpleCache class."""

    def test_cache_init_default_ttl(self):
        """Test cache initializes with default TTL of 300 seconds."""
        cache = SimpleCache()
        assert cache.default_ttl == 300

    def test_cache_init_custom_ttl(self):
        """Test cache initializes with custom TTL."""
        cache = SimpleCache(default_ttl=60)
        assert cache.default_ttl == 60

    def test_set_and_get(self):
        """Test basic set and get operations."""
        cache = SimpleCache()
        cache.set("key1", "value1")
        assert cache.get("key1") == "value1"

    def test_get_nonexistent_key(self):
        """Test getting a key that doesn't exist returns None."""
        cache = SimpleCache()
        assert cache.get("nonexistent") is None

    def test_set_overwrites_existing(self):
        """Test setting a key that already exists overwrites the value."""
        cache = SimpleCache()
        cache.set("key1", "value1")
        cache.set("key1", "value2")
        assert cache.get("key1") == "value2"

    def test_cache_various_types(self):
        """Test caching various data types."""
        cache = SimpleCache()

        # String
        cache.set("string", "hello")
        assert cache.get("string") == "hello"

        # Integer
        cache.set("int", 42)
        assert cache.get("int") == 42

        # Float
        cache.set("float", 3.14)
        assert cache.get("float") == 3.14

        # List
        cache.set("list", [1, 2, 3])
        assert cache.get("list") == [1, 2, 3]

        # Dict
        cache.set("dict", {"a": 1, "b": 2})
        assert cache.get("dict") == {"a": 1, "b": 2}

        # None value
        cache.set("none", None)
        assert cache.get("none") is None

    def test_ttl_expiration(self):
        """Test that cached items expire after TTL."""
        cache = SimpleCache(default_ttl=1)  # 1 second TTL
        cache.set("key1", "value1")

        # Should exist immediately
        assert cache.get("key1") == "value1"

        # Wait for expiration
        time.sleep(1.1)

        # Should be expired now
        assert cache.get("key1") is None

    def test_custom_ttl_per_item(self):
        """Test setting custom TTL for individual items."""
        cache = SimpleCache(default_ttl=300)
        cache.set("key1", "value1", ttl=1)

        assert cache.get("key1") == "value1"

        time.sleep(1.1)

        assert cache.get("key1") is None

    def test_delete_existing_key(self):
        """Test deleting an existing key."""
        cache = SimpleCache()
        cache.set("key1", "value1")
        assert cache.delete("key1") is True
        assert cache.get("key1") is None

    def test_delete_nonexistent_key(self):
        """Test deleting a key that doesn't exist."""
        cache = SimpleCache()
        assert cache.delete("nonexistent") is False

    def test_clear(self):
        """Test clearing all cache entries."""
        cache = SimpleCache()
        cache.set("key1", "value1")
        cache.set("key2", "value2")
        cache.set("key3", "value3")

        cache.clear()

        assert cache.get("key1") is None
        assert cache.get("key2") is None
        assert cache.get("key3") is None
        assert cache.size() == 0

    def test_size(self):
        """Test cache size reporting."""
        cache = SimpleCache()
        assert cache.size() == 0

        cache.set("key1", "value1")
        assert cache.size() == 1

        cache.set("key2", "value2")
        assert cache.size() == 2

        cache.delete("key1")
        assert cache.size() == 1

    def test_cleanup_expired(self):
        """Test cleanup of expired entries."""
        cache = SimpleCache(default_ttl=1)
        cache.set("key1", "value1")
        cache.set("key2", "value2")
        cache.set("key3", "value3", ttl=300)  # Won't expire

        assert cache.size() == 3

        time.sleep(1.1)

        removed = cache.cleanup_expired()
        assert removed == 2
        assert cache.size() == 1
        assert cache.get("key3") == "value3"

    def test_stats(self):
        """Test cache statistics."""
        cache = SimpleCache(default_ttl=300)
        cache.set("key1", "value1")
        cache.set("key2", "value2")
        cache.set("key3", "value3", ttl=0)  # Already expired

        time.sleep(0.1)  # Ensure expired entry is actually expired

        stats = cache.stats()
        assert stats["total_entries"] == 3
        assert stats["active_entries"] == 2
        assert stats["expired_entries"] == 1
        assert stats["default_ttl"] == 300

    def test_cache_hit_miss_logging(self, caplog):
        """Test that cache logs hits and misses."""
        import logging

        caplog.set_level(logging.DEBUG)

        cache = SimpleCache()

        # Miss - key not found
        cache.get("missing")
        assert "Cache MISS" in caplog.text

        caplog.clear()

        # Set and hit
        cache.set("key1", "value1")
        cache.get("key1")
        assert "Cache HIT" in caplog.text

    def test_cache_expiry_logging(self, caplog):
        """Test that cache logs when entry expires."""
        import logging

        caplog.set_level(logging.DEBUG)

        cache = SimpleCache(default_ttl=1)
        cache.set("key1", "value1")

        time.sleep(1.1)

        cache.get("key1")
        assert "expired" in caplog.text.lower()


class TestGlobalCache:
    """Test the global cache instance."""

    def test_global_cache_exists(self):
        """Test that global cache instance is available."""
        from src.cache import cache

        assert cache is not None
        assert isinstance(cache, SimpleCache)

    def test_global_cache_default_ttl(self):
        """Test that global cache has 5-minute (300s) default TTL."""
        from src.cache import cache

        assert cache.default_ttl == 300
