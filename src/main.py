"""Weather API Service - FastAPI application with caching."""

import logging
from typing import Any

from fastapi import FastAPI, HTTPException

from src.cache import cache

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Weather API Service",
    description="FastAPI backend service for weather data with caching",
    version="0.1.0",
)


def _get_mock_weather_data(city: str) -> dict[str, Any]:
    """Generate mock weather data for a city.

    In a real application, this would call an external weather API.
    """
    return {
        "city": city,
        "temperature": 22.5,
        "humidity": 65,
        "description": "Partly cloudy",
        "wind_speed": 12.3,
        "unit": "celsius",
    }


def _get_mock_forecast_data(city: str) -> dict[str, Any]:
    """Generate mock 5-day forecast data for a city.

    In a real application, this would call an external weather API.
    """
    return {
        "city": city,
        "forecast": [
            {"day": 1, "temperature": 22, "description": "Sunny"},
            {"day": 2, "temperature": 24, "description": "Partly cloudy"},
            {"day": 3, "temperature": 20, "description": "Cloudy"},
            {"day": 4, "temperature": 18, "description": "Rainy"},
            {"day": 5, "temperature": 21, "description": "Sunny"},
        ],
        "unit": "celsius",
    }


@app.get("/health")
async def health_check() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "healthy"}


@app.get("/weather/{city}")
async def get_weather(city: str) -> dict[str, Any]:
    """Get current weather for a city.

    Results are cached for 5 minutes to reduce API calls.

    Args:
        city: Name of the city to get weather for.

    Returns:
        Current weather data for the city.
    """
    if not city or not city.strip():
        raise HTTPException(status_code=400, detail="City name cannot be empty")

    city_normalized = city.lower().strip()
    cache_key = f"weather:{city_normalized}"

    # Check cache first
    cached_data = cache.get(cache_key)
    if cached_data is not None:
        logger.info("Cache HIT for weather endpoint: %s", city)
        return {**cached_data, "cached": True}

    # Cache miss - fetch data
    logger.info("Cache MISS for weather endpoint: %s - fetching data", city)
    weather_data = _get_mock_weather_data(city_normalized.title())

    # Store in cache
    cache.set(cache_key, weather_data)

    return {**weather_data, "cached": False}


@app.get("/forecast/{city}")
async def get_forecast(city: str) -> dict[str, Any]:
    """Get 5-day weather forecast for a city.

    Results are cached for 5 minutes to reduce API calls.

    Args:
        city: Name of the city to get forecast for.

    Returns:
        5-day forecast data for the city.
    """
    if not city or not city.strip():
        raise HTTPException(status_code=400, detail="City name cannot be empty")

    city_normalized = city.lower().strip()
    cache_key = f"forecast:{city_normalized}"

    # Check cache first
    cached_data = cache.get(cache_key)
    if cached_data is not None:
        logger.info("Cache HIT for forecast endpoint: %s", city)
        return {**cached_data, "cached": True}

    # Cache miss - fetch data
    logger.info("Cache MISS for forecast endpoint: %s - fetching data", city)
    forecast_data = _get_mock_forecast_data(city_normalized.title())

    # Store in cache
    cache.set(cache_key, forecast_data)

    return {**forecast_data, "cached": False}


@app.get("/cache/stats")
async def cache_stats() -> dict[str, Any]:
    """Get cache statistics.

    Returns:
        Cache statistics including total entries and active entries.
    """
    return cache.stats()


@app.delete("/cache")
async def clear_cache() -> dict[str, str]:
    """Clear all cached data.

    Returns:
        Confirmation message.
    """
    cache.clear()
    logger.info("Cache cleared via API endpoint")
    return {"message": "Cache cleared successfully"}
