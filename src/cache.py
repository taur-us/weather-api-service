"""Simple in-memory caching layer with TTL support."""

import logging
import time
from typing import Any, Optional

logger = logging.getLogger(__name__)


class SimpleCache:
    """In-memory cache with time-to-live (TTL) expiration.

    Attributes:
        default_ttl: Default time-to-live in seconds for cached items.
    """

    def __init__(self, default_ttl: int = 300):
        """Initialize the cache.

        Args:
            default_ttl: Default TTL in seconds (default: 300 = 5 minutes).
        """
        self._cache: dict[str, tuple[Any, float]] = {}
        self.default_ttl = default_ttl

    def get(self, key: str) -> Optional[Any]:
        """Retrieve a value from the cache.

        Args:
            key: The cache key to look up.

        Returns:
            The cached value if found and not expired, None otherwise.
        """
        if key not in self._cache:
            logger.debug("Cache MISS for key: %s (not found)", key)
            return None

        value, expiry_time = self._cache[key]

        if time.time() > expiry_time:
            logger.debug("Cache MISS for key: %s (expired)", key)
            del self._cache[key]
            return None

        logger.info("Cache HIT for key: %s", key)
        return value

    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Store a value in the cache.

        Args:
            key: The cache key.
            value: The value to cache.
            ttl: Time-to-live in seconds. Uses default_ttl if not specified.
        """
        if ttl is None:
            ttl = self.default_ttl

        expiry_time = time.time() + ttl
        self._cache[key] = (value, expiry_time)
        logger.debug("Cache SET for key: %s (TTL: %d seconds)", key, ttl)

    def delete(self, key: str) -> bool:
        """Remove a key from the cache.

        Args:
            key: The cache key to remove.

        Returns:
            True if the key was found and removed, False otherwise.
        """
        if key in self._cache:
            del self._cache[key]
            logger.debug("Cache DELETE for key: %s", key)
            return True
        return False

    def clear(self) -> None:
        """Remove all items from the cache."""
        self._cache.clear()
        logger.debug("Cache CLEARED")

    def cleanup_expired(self) -> int:
        """Remove all expired entries from the cache.

        Returns:
            Number of expired entries removed.
        """
        current_time = time.time()
        expired_keys = [
            key for key, (_, expiry_time) in self._cache.items()
            if current_time > expiry_time
        ]

        for key in expired_keys:
            del self._cache[key]

        if expired_keys:
            logger.debug("Cache cleanup removed %d expired entries", len(expired_keys))

        return len(expired_keys)

    def size(self) -> int:
        """Return the number of items in the cache (including expired)."""
        return len(self._cache)

    def stats(self) -> dict[str, Any]:
        """Return cache statistics.

        Returns:
            Dictionary with cache statistics.
        """
        current_time = time.time()
        total = len(self._cache)
        expired = sum(
            1 for _, expiry_time in self._cache.values()
            if current_time > expiry_time
        )

        return {
            "total_entries": total,
            "active_entries": total - expired,
            "expired_entries": expired,
            "default_ttl": self.default_ttl,
        }


# Global cache instance with 5-minute TTL
cache = SimpleCache(default_ttl=300)
