# API-002: Add Caching Layer to Weather API

## Technical Design Document

**Author:** Technical Lead
**Date:** 2024-11-26
**Status:** Draft
**Branch:** feat/20251126-083437-api-002

---

## 1. Problem Summary

The weather API currently makes direct calls to fetch weather data for every request. This leads to:

- **Increased latency**: Each request requires a full data fetch, even for repeated requests for the same location
- **Unnecessary resource consumption**: Identical requests within short time windows waste computational resources
- **Potential rate limiting issues**: External weather data sources may impose rate limits that could be exceeded without caching

Adding an in-memory caching layer will improve response times for repeated queries, reduce load on data sources, and provide a better user experience for high-traffic scenarios.

---

## 2. Current State

The weather API service is a FastAPI application with the following structure:

```
weather-api-service/
├── src/
│   └── __init__.py          # Package initialization only
├── tests/
│   ├── __init__.py
│   └── test_placeholder.py  # Placeholder test
├── pyproject.toml            # Project configuration with FastAPI, uvicorn
└── README.md                 # Documents planned endpoints
```

**Existing Components:**
- Project is set up with FastAPI >= 0.100.0 and uvicorn >= 0.23.0
- Planned endpoints documented in README:
  - `GET /weather/{city}` - Get current weather
  - `GET /forecast/{city}` - Get 5-day forecast
  - `GET /health` - Health check
- No main.py or endpoint implementations exist yet
- No caching mechanism exists

---

## 3. Proposed Solution

Implement a simple in-memory caching layer using a `SimpleCache` class with the following characteristics:

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         FastAPI App                              │
├─────────────────────────────────────────────────────────────────┤
│  /weather/{city}  │  /forecast/{city}  │  /health               │
├───────────────────┴────────────────────┴────────────────────────┤
│                      Cache Middleware                            │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │                    SimpleCache                              │ │
│  │  - In-memory dictionary storage                             │ │
│  │  - TTL-based expiration (5 minutes)                        │ │
│  │  - Cache hit/miss logging                                  │ │
│  └────────────────────────────────────────────────────────────┘ │
├─────────────────────────────────────────────────────────────────┤
│                    Weather Data Source                           │
└─────────────────────────────────────────────────────────────────┘
```

### Key Design Decisions

1. **In-Memory Storage**: Use Python dictionary for simplicity; suitable for single-instance deployments
2. **TTL-Based Expiration**: 5-minute TTL balances data freshness with caching benefits
3. **Lazy Expiration**: Entries are cleaned up on access rather than via background threads
4. **Thread Safety**: Use threading locks for safe concurrent access
5. **Logging Integration**: Use Python's logging module for cache hit/miss tracking

---

## 4. Components

### 4.1 New Files to Create

| File | Description |
|------|-------------|
| `src/cache.py` | SimpleCache class implementation |
| `src/main.py` | FastAPI application with endpoints |
| `tests/test_cache.py` | Unit tests for cache functionality |

### 4.2 Files to Modify

| File | Changes |
|------|---------|
| `src/__init__.py` | Export cache module |

### 4.3 Class/Function Definitions

#### `src/cache.py`

```python
class SimpleCache:
    """In-memory cache with TTL support."""

    def __init__(self, default_ttl: int = 300):
        """Initialize cache with default TTL in seconds."""

    def get(self, key: str) -> Optional[Any]:
        """Retrieve value from cache, returns None if expired or missing."""

    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Store value in cache with optional custom TTL."""

    def delete(self, key: str) -> bool:
        """Remove entry from cache, returns True if existed."""

    def clear(self) -> None:
        """Clear all entries from cache."""

    def cleanup_expired(self) -> int:
        """Remove all expired entries, returns count of removed items."""

    def stats(self) -> CacheStats:
        """Return cache statistics."""
```

#### `src/main.py`

```python
# Cache instance (module-level singleton)
cache = SimpleCache(default_ttl=300)

@app.get("/weather/{city}")
async def get_weather(city: str) -> WeatherResponse:
    """Get current weather with caching."""

@app.get("/forecast/{city}")
async def get_forecast(city: str) -> ForecastResponse:
    """Get weather forecast with caching."""

@app.get("/health")
async def health_check() -> HealthResponse:
    """Health check endpoint (not cached)."""
```

---

## 5. Data Models

### 5.1 Cache Entry Structure

```python
@dataclass
class CacheEntry:
    """Internal cache entry with value and expiration."""
    value: Any
    expires_at: float  # Unix timestamp
    created_at: float  # Unix timestamp
```

### 5.2 Cache Statistics

```python
@dataclass
class CacheStats:
    """Cache statistics for monitoring."""
    size: int           # Current number of entries
    hits: int           # Total cache hits
    misses: int         # Total cache misses
    hit_rate: float     # hits / (hits + misses)
```

### 5.3 Cache Key Format

Cache keys will follow a consistent naming pattern:

| Endpoint | Key Format | Example |
|----------|------------|---------|
| `/weather/{city}` | `weather:{city_normalized}` | `weather:london` |
| `/forecast/{city}` | `forecast:{city_normalized}` | `forecast:new_york` |

**City Normalization Rules:**
- Convert to lowercase
- Replace spaces with underscores
- Strip leading/trailing whitespace

---

## 6. API Contracts

### 6.1 SimpleCache Public Interface

```python
class SimpleCache:
    def __init__(self, default_ttl: int = 300) -> None: ...
    def get(self, key: str) -> Optional[Any]: ...
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None: ...
    def delete(self, key: str) -> bool: ...
    def clear(self) -> None: ...
    def cleanup_expired(self) -> int: ...
    def stats(self) -> CacheStats: ...
```

### 6.2 Cache Integration Pattern

```python
async def get_weather(city: str) -> WeatherResponse:
    cache_key = f"weather:{normalize_city(city)}"

    # Check cache first
    cached = cache.get(cache_key)
    if cached is not None:
        logger.info(f"Cache HIT for {cache_key}")
        return cached

    logger.info(f"Cache MISS for {cache_key}")

    # Fetch fresh data
    result = await fetch_weather_data(city)

    # Store in cache
    cache.set(cache_key, result)

    return result
```

---

## 7. Error Handling

### 7.1 Cache Errors

| Scenario | Behavior |
|----------|----------|
| Cache get fails | Log error, proceed without cache (fallback to fetch) |
| Cache set fails | Log error, return data anyway (cache miss is acceptable) |
| Invalid key format | Raise `ValueError` with descriptive message |
| Memory pressure | Allow natural dictionary growth (Python handles memory) |

### 7.2 Error Handling Strategy

```python
def get(self, key: str) -> Optional[Any]:
    try:
        with self._lock:
            entry = self._store.get(key)
            if entry is None:
                self._misses += 1
                return None
            if time.time() > entry.expires_at:
                del self._store[key]
                self._misses += 1
                return None
            self._hits += 1
            return entry.value
    except Exception as e:
        logger.error(f"Cache get error for key '{key}': {e}")
        self._misses += 1
        return None
```

### 7.3 Logging Format

```
# Cache hit
INFO: Cache HIT for weather:london (age: 45s, ttl_remaining: 255s)

# Cache miss
INFO: Cache MISS for weather:paris

# Cache set
DEBUG: Cache SET for forecast:tokyo (ttl: 300s)

# Cache error
ERROR: Cache get error for key 'weather:berlin': <error details>
```

---

## 8. Implementation Plan

### Phase 1: Core Cache Implementation
**Estimated Time:** 2 hours

| Step | Task | Details |
|------|------|---------|
| 1.1 | Create `src/cache.py` | Implement `CacheEntry` dataclass |
| 1.2 | Implement `SimpleCache.__init__` | Initialize store, lock, counters |
| 1.3 | Implement `SimpleCache.get` | With TTL checking and logging |
| 1.4 | Implement `SimpleCache.set` | With optional custom TTL |
| 1.5 | Implement `SimpleCache.delete` | Single key deletion |
| 1.6 | Implement `SimpleCache.clear` | Full cache clear |
| 1.7 | Implement `SimpleCache.cleanup_expired` | Bulk expired entry removal |
| 1.8 | Implement `SimpleCache.stats` | Statistics gathering |

### Phase 2: Unit Tests for Cache
**Estimated Time:** 1.5 hours

| Step | Task | Details |
|------|------|---------|
| 2.1 | Create `tests/test_cache.py` | Test file setup |
| 2.2 | Test basic get/set | Happy path testing |
| 2.3 | Test TTL expiration | Verify entries expire correctly |
| 2.4 | Test cache miss | Non-existent key behavior |
| 2.5 | Test delete operation | Single key removal |
| 2.6 | Test clear operation | Full cache clear |
| 2.7 | Test stats tracking | Hit/miss counting |
| 2.8 | Test thread safety | Concurrent access patterns |

### Phase 3: API Endpoint Integration
**Estimated Time:** 2 hours

| Step | Task | Details |
|------|------|---------|
| 3.1 | Create `src/main.py` | FastAPI app setup |
| 3.2 | Implement `/health` endpoint | Non-cached health check |
| 3.3 | Implement `/weather/{city}` | With cache integration |
| 3.4 | Implement `/forecast/{city}` | With cache integration |
| 3.5 | Add cache hit/miss logging | Structured log output |
| 3.6 | Create helper function | `normalize_city()` function |

### Phase 4: Integration Tests
**Estimated Time:** 1 hour

| Step | Task | Details |
|------|------|---------|
| 4.1 | Test cached weather endpoint | Verify caching behavior |
| 4.2 | Test cached forecast endpoint | Verify caching behavior |
| 4.3 | Test cache expiration via API | End-to-end TTL test |
| 4.4 | Verify logging output | Cache hit/miss logs present |

---

## 9. Risks & Mitigations

### 9.1 Technical Risks

| Risk | Impact | Likelihood | Mitigation |
|------|--------|------------|------------|
| Memory exhaustion from unbounded cache | High | Low | Implement optional max_size parameter; document memory considerations |
| Race conditions in concurrent access | Medium | Medium | Use threading.Lock for all store operations |
| Stale data served after source update | Low | Medium | 5-minute TTL limits staleness; document cache behavior |
| Cache key collisions | Low | Low | Use namespaced keys with clear format |

### 9.2 Operational Risks

| Risk | Impact | Likelihood | Mitigation |
|------|--------|------------|------------|
| No persistence across restarts | Medium | High | Document as expected behavior; cold start handled gracefully |
| Single-instance only solution | Medium | Medium | Document limitation; future Redis integration possible |
| Debugging cache issues | Low | Medium | Comprehensive logging; stats endpoint consideration |

### 9.3 Performance Considerations

- **Memory Usage**: Each cached response ~1-5KB; 1000 entries ≈ 1-5MB
- **Lock Contention**: Minimal for typical load; consider ReadWriteLock for high-read scenarios
- **Cleanup Overhead**: Lazy cleanup has O(1) per access; bulk cleanup is O(n)

---

## 10. Success Criteria

### 10.1 Functional Requirements

| Requirement | Verification Method |
|-------------|---------------------|
| Cache stores responses with 5-minute TTL | Unit test with time mocking |
| Cache returns `None` for expired entries | Unit test with expiration |
| `/weather/{city}` uses cache | Integration test with repeated calls |
| `/forecast/{city}` uses cache | Integration test with repeated calls |
| Cache hit logs "Cache HIT" message | Log output verification |
| Cache miss logs "Cache MISS" message | Log output verification |

### 10.2 Non-Functional Requirements

| Requirement | Verification Method |
|-------------|---------------------|
| Second identical request is faster | Response time comparison test |
| Thread-safe operations | Concurrent access unit test |
| No memory leaks | Manual testing / profiling |
| Clean code with type hints | mypy type checking |

### 10.3 Test Coverage Targets

| Component | Target Coverage |
|-----------|-----------------|
| `src/cache.py` | 95%+ |
| Cache integration in endpoints | 80%+ |
| Overall project | 85%+ |

### 10.4 Acceptance Checklist

- [ ] `SimpleCache` class implemented in `src/cache.py`
- [ ] All unit tests pass for cache module
- [ ] `/weather/{city}` endpoint caches responses
- [ ] `/forecast/{city}` endpoint caches responses
- [ ] Cache entries expire after 5 minutes
- [ ] "Cache HIT" logged on cache hits
- [ ] "Cache MISS" logged on cache misses
- [ ] No regressions in existing functionality
- [ ] Code passes linting and type checking

---

## Appendix A: Example Usage

```python
from src.cache import SimpleCache

# Initialize cache with 5-minute TTL
cache = SimpleCache(default_ttl=300)

# Store a value
cache.set("weather:london", {"temp": 15, "condition": "cloudy"})

# Retrieve value (cache hit)
data = cache.get("weather:london")  # Returns the stored dict

# Check non-existent key (cache miss)
data = cache.get("weather:paris")  # Returns None

# Get statistics
stats = cache.stats()
print(f"Hit rate: {stats.hit_rate:.2%}")

# Clear cache
cache.clear()
```

---

## Appendix B: Future Enhancements

1. **Max Size Limit**: Add LRU eviction when cache exceeds max entries
2. **Redis Backend**: Swap in-memory for Redis for multi-instance support
3. **Cache Warming**: Pre-populate cache for popular cities on startup
4. **Metrics Export**: Prometheus metrics for cache performance
5. **Cache-Control Headers**: HTTP headers for client-side caching hints
