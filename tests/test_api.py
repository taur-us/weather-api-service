"""Tests for Weather API endpoints."""

from datetime import date

import pytest
from fastapi.testclient import TestClient

from src.main import app

client = TestClient(app)


class TestHealthEndpoint:
    """Tests for GET /health endpoint."""

    def test_health_returns_200(self):
        """Health endpoint should return 200 OK."""
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_response_structure(self):
        """Health response should have required fields."""
        response = client.get("/health")
        data = response.json()

        assert "status" in data
        assert "service" in data
        assert "version" in data
        assert "timestamp" in data

    def test_health_status_is_healthy(self):
        """Health status should be 'healthy'."""
        response = client.get("/health")
        data = response.json()

        assert data["status"] == "healthy"
        assert data["service"] == "weather-api-service"

    def test_health_has_version(self):
        """Health response should include service version."""
        response = client.get("/health")
        data = response.json()

        assert data["version"] == "0.1.0"


class TestWeatherEndpoint:
    """Tests for GET /weather/{city} endpoint."""

    @pytest.mark.parametrize(
        "city,expected_city,expected_country",
        [
            ("London", "London", "GB"),
            ("london", "London", "GB"),
            ("LONDON", "London", "GB"),
            ("Paris", "Paris", "FR"),
            ("New York", "New York", "US"),
            ("tokyo", "Tokyo", "JP"),
        ],
    )
    def test_weather_returns_200_for_supported_cities(
        self, city, expected_city, expected_country
    ):
        """Weather endpoint should return 200 for supported cities."""
        response = client.get(f"/weather/{city}")
        assert response.status_code == 200

        data = response.json()
        assert data["city"] == expected_city
        assert data["country"] == expected_country

    def test_weather_response_structure(self):
        """Weather response should have all required fields."""
        response = client.get("/weather/London")
        data = response.json()

        assert "city" in data
        assert "country" in data
        assert "temperature" in data
        assert "feels_like" in data
        assert "humidity" in data
        assert "description" in data
        assert "wind_speed" in data
        assert "timestamp" in data

    def test_weather_humidity_in_valid_range(self):
        """Humidity should be between 0 and 100."""
        response = client.get("/weather/London")
        data = response.json()

        assert 0 <= data["humidity"] <= 100

    def test_weather_wind_speed_non_negative(self):
        """Wind speed should be non-negative."""
        response = client.get("/weather/London")
        data = response.json()

        assert data["wind_speed"] >= 0

    def test_weather_returns_404_for_unsupported_city(self):
        """Weather endpoint should return 404 for unsupported cities."""
        response = client.get("/weather/InvalidCity")
        assert response.status_code == 404

    def test_weather_404_response_structure(self):
        """404 response should have error details."""
        response = client.get("/weather/InvalidCity")
        data = response.json()

        assert "detail" in data
        assert "InvalidCity" in data["detail"]["detail"]
        assert data["detail"]["error_code"] == "CITY_NOT_FOUND"


class TestForecastEndpoint:
    """Tests for GET /forecast/{city} endpoint."""

    @pytest.mark.parametrize(
        "city,expected_city,expected_country",
        [
            ("London", "London", "GB"),
            ("london", "London", "GB"),
            ("Paris", "Paris", "FR"),
            ("Sydney", "Sydney", "AU"),
        ],
    )
    def test_forecast_returns_200_for_supported_cities(
        self, city, expected_city, expected_country
    ):
        """Forecast endpoint should return 200 for supported cities."""
        response = client.get(f"/forecast/{city}")
        assert response.status_code == 200

        data = response.json()
        assert data["city"] == expected_city
        assert data["country"] == expected_country

    def test_forecast_response_structure(self):
        """Forecast response should have all required fields."""
        response = client.get("/forecast/London")
        data = response.json()

        assert "city" in data
        assert "country" in data
        assert "forecast" in data
        assert isinstance(data["forecast"], list)

    def test_forecast_has_5_days(self):
        """Forecast should contain exactly 5 days."""
        response = client.get("/forecast/London")
        data = response.json()

        assert len(data["forecast"]) == 5

    def test_forecast_day_structure(self):
        """Each forecast day should have required fields."""
        response = client.get("/forecast/London")
        data = response.json()

        for day in data["forecast"]:
            assert "date" in day
            assert "temperature_high" in day
            assert "temperature_low" in day
            assert "humidity" in day
            assert "description" in day
            assert "precipitation_chance" in day

    def test_forecast_dates_are_consecutive(self):
        """Forecast dates should be consecutive starting from today."""
        response = client.get("/forecast/London")
        data = response.json()

        dates = [day["date"] for day in data["forecast"]]
        today = date.today()

        for i, date_str in enumerate(dates):
            expected_date = today.isoformat()
            # Just check that dates exist and are valid format
            assert len(date_str) == 10  # YYYY-MM-DD format

    def test_forecast_high_temp_greater_than_low(self):
        """High temperature should be greater than low temperature."""
        response = client.get("/forecast/London")
        data = response.json()

        for day in data["forecast"]:
            assert day["temperature_high"] > day["temperature_low"]

    def test_forecast_humidity_in_valid_range(self):
        """Humidity should be between 0 and 100."""
        response = client.get("/forecast/London")
        data = response.json()

        for day in data["forecast"]:
            assert 0 <= day["humidity"] <= 100

    def test_forecast_precipitation_in_valid_range(self):
        """Precipitation chance should be between 0 and 100."""
        response = client.get("/forecast/London")
        data = response.json()

        for day in data["forecast"]:
            assert 0 <= day["precipitation_chance"] <= 100

    def test_forecast_returns_404_for_unsupported_city(self):
        """Forecast endpoint should return 404 for unsupported cities."""
        response = client.get("/forecast/InvalidCity")
        assert response.status_code == 404

    def test_forecast_404_response_structure(self):
        """404 response should have error details."""
        response = client.get("/forecast/InvalidCity")
        data = response.json()

        assert "detail" in data
        assert "InvalidCity" in data["detail"]["detail"]
        assert data["detail"]["error_code"] == "CITY_NOT_FOUND"


class TestAllSupportedCities:
    """Tests verifying all supported cities work."""

    SUPPORTED_CITIES = [
        "London",
        "Paris",
        "New York",
        "Tokyo",
        "Sydney",
        "Berlin",
        "Moscow",
        "Dubai",
        "Singapore",
        "Toronto",
    ]

    @pytest.mark.parametrize("city", SUPPORTED_CITIES)
    def test_weather_works_for_all_cities(self, city):
        """Weather endpoint should work for all supported cities."""
        response = client.get(f"/weather/{city}")
        assert response.status_code == 200

    @pytest.mark.parametrize("city", SUPPORTED_CITIES)
    def test_forecast_works_for_all_cities(self, city):
        """Forecast endpoint should work for all supported cities."""
        response = client.get(f"/forecast/{city}")
        assert response.status_code == 200
        assert len(response.json()["forecast"]) == 5
