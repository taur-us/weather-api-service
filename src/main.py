"""FastAPI application for Weather API service."""

from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException

from . import __version__
from .mock_data import get_mock_forecast, get_mock_weather
from .models import ErrorResponse, ForecastResponse, HealthResponse, WeatherResponse

app = FastAPI(
    title="Weather API Service",
    description="FastAPI backend service for weather data",
    version=__version__,
    docs_url="/docs",
    redoc_url="/redoc",
)


@app.get(
    "/health",
    response_model=HealthResponse,
    summary="Health Check",
    description="Returns service health status for monitoring and load balancer health checks.",
)
def health_check() -> HealthResponse:
    """Return service health status."""
    return HealthResponse(
        status="healthy",
        service="weather-api-service",
        version=__version__,
        timestamp=datetime.now(timezone.utc),
    )


@app.get(
    "/weather/{city}",
    response_model=WeatherResponse,
    responses={404: {"model": ErrorResponse, "description": "City not found"}},
    summary="Get Current Weather",
    description="Returns current weather data for the specified city.",
)
def get_weather(city: str) -> WeatherResponse:
    """Get current weather for a city.

    Args:
        city: City name to get weather for.

    Returns:
        Current weather data for the city.

    Raises:
        HTTPException: If city is not found.
    """
    weather = get_mock_weather(city)
    if weather is None:
        raise HTTPException(
            status_code=404,
            detail={"detail": f"City '{city}' not found", "error_code": "CITY_NOT_FOUND"},
        )
    return weather


@app.get(
    "/forecast/{city}",
    response_model=ForecastResponse,
    responses={404: {"model": ErrorResponse, "description": "City not found"}},
    summary="Get 5-Day Forecast",
    description="Returns a 5-day weather forecast for the specified city.",
)
def get_forecast(city: str) -> ForecastResponse:
    """Get 5-day forecast for a city.

    Args:
        city: City name to get forecast for.

    Returns:
        5-day weather forecast for the city.

    Raises:
        HTTPException: If city is not found.
    """
    forecast = get_mock_forecast(city)
    if forecast is None:
        raise HTTPException(
            status_code=404,
            detail={"detail": f"City '{city}' not found", "error_code": "CITY_NOT_FOUND"},
        )
    return forecast
