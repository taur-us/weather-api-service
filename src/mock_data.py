"""Mock weather data for the Weather API service."""

from datetime import date, datetime, timedelta, timezone
from typing import Optional

from .models import ForecastDay, ForecastResponse, WeatherResponse


# Mock city data with base weather patterns
MOCK_CITIES = {
    "london": {
        "city": "London",
        "country": "GB",
        "base_temp": 12.0,
        "humidity": 72,
        "description": "Partly cloudy",
        "wind_speed": 5.2,
    },
    "paris": {
        "city": "Paris",
        "country": "FR",
        "base_temp": 14.0,
        "humidity": 65,
        "description": "Sunny",
        "wind_speed": 3.8,
    },
    "new york": {
        "city": "New York",
        "country": "US",
        "base_temp": 10.0,
        "humidity": 58,
        "description": "Clear sky",
        "wind_speed": 6.1,
    },
    "tokyo": {
        "city": "Tokyo",
        "country": "JP",
        "base_temp": 18.0,
        "humidity": 70,
        "description": "Light rain",
        "wind_speed": 4.5,
    },
    "sydney": {
        "city": "Sydney",
        "country": "AU",
        "base_temp": 22.0,
        "humidity": 55,
        "description": "Sunny",
        "wind_speed": 7.2,
    },
    "berlin": {
        "city": "Berlin",
        "country": "DE",
        "base_temp": 9.0,
        "humidity": 78,
        "description": "Overcast",
        "wind_speed": 4.0,
    },
    "moscow": {
        "city": "Moscow",
        "country": "RU",
        "base_temp": 2.0,
        "humidity": 85,
        "description": "Snow",
        "wind_speed": 3.2,
    },
    "dubai": {
        "city": "Dubai",
        "country": "AE",
        "base_temp": 32.0,
        "humidity": 45,
        "description": "Sunny",
        "wind_speed": 5.8,
    },
    "singapore": {
        "city": "Singapore",
        "country": "SG",
        "base_temp": 30.0,
        "humidity": 82,
        "description": "Thunderstorm",
        "wind_speed": 4.2,
    },
    "toronto": {
        "city": "Toronto",
        "country": "CA",
        "base_temp": 5.0,
        "humidity": 62,
        "description": "Cloudy",
        "wind_speed": 5.5,
    },
}

# Weather descriptions for forecast variation
FORECAST_DESCRIPTIONS = [
    "Sunny",
    "Partly cloudy",
    "Cloudy",
    "Overcast",
    "Light rain",
    "Clear sky",
]


def normalize_city_name(city: str) -> str:
    """Normalize city name for lookup."""
    return city.lower().strip()


def get_mock_weather(city: str) -> Optional[WeatherResponse]:
    """Get mock current weather for a city.

    Args:
        city: City name to get weather for.

    Returns:
        WeatherResponse if city is found, None otherwise.
    """
    normalized = normalize_city_name(city)
    city_data = MOCK_CITIES.get(normalized)

    if city_data is None:
        return None

    return WeatherResponse(
        city=city_data["city"],
        country=city_data["country"],
        temperature=city_data["base_temp"],
        feels_like=city_data["base_temp"] - 1.3,
        humidity=city_data["humidity"],
        description=city_data["description"],
        wind_speed=city_data["wind_speed"],
        timestamp=datetime.now(timezone.utc),
    )


def get_mock_forecast(city: str) -> Optional[ForecastResponse]:
    """Get mock 5-day forecast for a city.

    Args:
        city: City name to get forecast for.

    Returns:
        ForecastResponse if city is found, None otherwise.
    """
    normalized = normalize_city_name(city)
    city_data = MOCK_CITIES.get(normalized)

    if city_data is None:
        return None

    base_temp = city_data["base_temp"]
    base_humidity = city_data["humidity"]
    today = date.today()

    forecast_days = []
    for i in range(5):
        forecast_date = today + timedelta(days=i)
        # Add some variation to make it realistic
        temp_variation = (i - 2) * 1.5
        humidity_variation = (i % 3 - 1) * 5
        precipitation = min(100, max(0, 20 + (i * 10) + humidity_variation))

        forecast_days.append(
            ForecastDay(
                date=forecast_date,
                temperature_high=base_temp + 3 + temp_variation,
                temperature_low=base_temp - 4 + temp_variation,
                humidity=min(100, max(0, base_humidity + humidity_variation)),
                description=FORECAST_DESCRIPTIONS[i % len(FORECAST_DESCRIPTIONS)],
                precipitation_chance=precipitation,
            )
        )

    return ForecastResponse(
        city=city_data["city"],
        country=city_data["country"],
        forecast=forecast_days,
    )


def is_city_supported(city: str) -> bool:
    """Check if a city is in the mock data.

    Args:
        city: City name to check.

    Returns:
        True if city is supported, False otherwise.
    """
    return normalize_city_name(city) in MOCK_CITIES
