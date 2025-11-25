"""Tests for the Weather API endpoints."""

import pytest
from fastapi.testclient import TestClient

from src.cache import cache
from src.main import app


@pytest.fixture
def client():
    """Create a test client."""
    return TestClient(app)


@pytest.fixture(autouse=True)
def clear_cache():
    """Clear cache before each test."""
    cache.clear()
    yield
    cache.clear()


class TestHealthEndpoint:
    """Tests for the /health endpoint."""

    def test_health_check(self, client):
        """Test health check returns healthy status."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}


class TestWeatherEndpoint:
    """Tests for the /weather/{city} endpoint."""

    def test_get_weather(self, client):
        """Test getting weather for a city."""
        response = client.get("/weather/London")
        assert response.status_code == 200

        data = response.json()
        assert data["city"] == "London"
        assert "temperature" in data
        assert "humidity" in data
        assert "description" in data
        assert "wind_speed" in data
        assert "unit" in data
        assert data["cached"] is False

    def test_weather_cache_hit(self, client):
        """Test that second request returns cached data."""
        # First request - cache miss
        response1 = client.get("/weather/Paris")
        assert response1.status_code == 200
        assert response1.json()["cached"] is False

        # Second request - cache hit
        response2 = client.get("/weather/Paris")
        assert response2.status_code == 200
        assert response2.json()["cached"] is True

    def test_weather_case_insensitive(self, client):
        """Test that city names are normalized (case insensitive)."""
        # First request with lowercase
        response1 = client.get("/weather/berlin")
        assert response1.status_code == 200
        assert response1.json()["cached"] is False

        # Second request with different case should hit cache
        response2 = client.get("/weather/BERLIN")
        assert response2.status_code == 200
        assert response2.json()["cached"] is True

        # Third request with mixed case should also hit cache
        response3 = client.get("/weather/Berlin")
        assert response3.status_code == 200
        assert response3.json()["cached"] is True

    def test_weather_different_cities_different_cache(self, client):
        """Test that different cities have separate cache entries."""
        response1 = client.get("/weather/Tokyo")
        assert response1.json()["cached"] is False

        response2 = client.get("/weather/Sydney")
        assert response2.json()["cached"] is False

        # Both should now be cached
        response3 = client.get("/weather/Tokyo")
        assert response3.json()["cached"] is True

        response4 = client.get("/weather/Sydney")
        assert response4.json()["cached"] is True

    def test_weather_returns_correct_city_name(self, client):
        """Test that response contains properly formatted city name."""
        response = client.get("/weather/new york")
        data = response.json()
        assert data["city"] == "New York"


class TestForecastEndpoint:
    """Tests for the /forecast/{city} endpoint."""

    def test_get_forecast(self, client):
        """Test getting forecast for a city."""
        response = client.get("/forecast/Madrid")
        assert response.status_code == 200

        data = response.json()
        assert data["city"] == "Madrid"
        assert "forecast" in data
        assert len(data["forecast"]) == 5
        assert "unit" in data
        assert data["cached"] is False

    def test_forecast_structure(self, client):
        """Test forecast data structure."""
        response = client.get("/forecast/Rome")
        data = response.json()

        for day in data["forecast"]:
            assert "day" in day
            assert "temperature" in day
            assert "description" in day

    def test_forecast_cache_hit(self, client):
        """Test that second request returns cached data."""
        # First request - cache miss
        response1 = client.get("/forecast/Amsterdam")
        assert response1.json()["cached"] is False

        # Second request - cache hit
        response2 = client.get("/forecast/Amsterdam")
        assert response2.json()["cached"] is True

    def test_forecast_case_insensitive(self, client):
        """Test that city names are normalized for forecast."""
        response1 = client.get("/forecast/vienna")
        assert response1.json()["cached"] is False

        response2 = client.get("/forecast/VIENNA")
        assert response2.json()["cached"] is True


class TestCacheEndpoints:
    """Tests for cache management endpoints."""

    def test_cache_stats(self, client):
        """Test cache statistics endpoint."""
        response = client.get("/cache/stats")
        assert response.status_code == 200

        data = response.json()
        assert "total_entries" in data
        assert "active_entries" in data
        assert "expired_entries" in data
        assert "default_ttl" in data
        assert data["default_ttl"] == 300

    def test_cache_stats_after_requests(self, client):
        """Test cache stats reflect cached data."""
        # Make some requests
        client.get("/weather/City1")
        client.get("/weather/City2")
        client.get("/forecast/City1")

        response = client.get("/cache/stats")
        data = response.json()
        assert data["total_entries"] == 3
        assert data["active_entries"] == 3

    def test_clear_cache(self, client):
        """Test cache clearing endpoint."""
        # Add some data to cache
        client.get("/weather/TestCity")
        client.get("/forecast/TestCity")

        # Verify cache has data
        stats_before = client.get("/cache/stats").json()
        assert stats_before["total_entries"] == 2

        # Clear cache
        response = client.delete("/cache")
        assert response.status_code == 200
        assert response.json()["message"] == "Cache cleared successfully"

        # Verify cache is empty
        stats_after = client.get("/cache/stats").json()
        assert stats_after["total_entries"] == 0

    def test_clear_cache_affects_weather_endpoint(self, client):
        """Test that clearing cache causes next request to be cache miss."""
        # First request - cache miss
        client.get("/weather/Munich")

        # Second request - cache hit
        response2 = client.get("/weather/Munich")
        assert response2.json()["cached"] is True

        # Clear cache
        client.delete("/cache")

        # Third request - should be cache miss again
        response3 = client.get("/weather/Munich")
        assert response3.json()["cached"] is False


class TestCacheLogging:
    """Tests for cache hit/miss logging."""

    def test_weather_logs_cache_miss(self, client, caplog):
        """Test that weather endpoint logs cache miss."""
        import logging

        caplog.set_level(logging.INFO)

        client.get("/weather/LogCity1")
        assert "Cache MISS" in caplog.text

    def test_weather_logs_cache_hit(self, client, caplog):
        """Test that weather endpoint logs cache hit."""
        import logging

        caplog.set_level(logging.INFO)

        # First request (miss)
        client.get("/weather/LogCity2")
        caplog.clear()

        # Second request (hit)
        client.get("/weather/LogCity2")
        assert "Cache HIT" in caplog.text

    def test_forecast_logs_cache_miss(self, client, caplog):
        """Test that forecast endpoint logs cache miss."""
        import logging

        caplog.set_level(logging.INFO)

        client.get("/forecast/LogCity3")
        assert "Cache MISS" in caplog.text

    def test_forecast_logs_cache_hit(self, client, caplog):
        """Test that forecast endpoint logs cache hit."""
        import logging

        caplog.set_level(logging.INFO)

        # First request (miss)
        client.get("/forecast/LogCity4")
        caplog.clear()

        # Second request (hit)
        client.get("/forecast/LogCity4")
        assert "Cache HIT" in caplog.text
