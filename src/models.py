"""Pydantic models for Weather API responses."""

import datetime as dt
from typing import List

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Health check response model."""

    status: str = Field(..., description="Service health status")
    service: str = Field(..., description="Service name")
    version: str = Field(..., description="Service version")
    timestamp: dt.datetime = Field(..., description="Health check timestamp (UTC)")


class WeatherResponse(BaseModel):
    """Current weather data response model."""

    city: str = Field(..., description="City name")
    country: str = Field(..., description="Country code (e.g., 'US', 'GB')")
    temperature: float = Field(..., description="Temperature in Celsius")
    feels_like: float = Field(..., description="Feels like temperature in Celsius")
    humidity: int = Field(..., ge=0, le=100, description="Humidity percentage")
    description: str = Field(..., description="Weather description")
    wind_speed: float = Field(..., ge=0, description="Wind speed in m/s")
    timestamp: dt.datetime = Field(..., description="Data timestamp (UTC)")


class ForecastDay(BaseModel):
    """Single day forecast model."""

    date: dt.date = Field(..., description="Forecast date")
    temperature_high: float = Field(..., description="High temperature in Celsius")
    temperature_low: float = Field(..., description="Low temperature in Celsius")
    humidity: int = Field(..., ge=0, le=100, description="Average humidity percentage")
    description: str = Field(..., description="Weather description")
    precipitation_chance: int = Field(
        ..., ge=0, le=100, description="Precipitation probability percentage"
    )


class ForecastResponse(BaseModel):
    """5-day weather forecast response model."""

    city: str = Field(..., description="City name")
    country: str = Field(..., description="Country code")
    forecast: List[ForecastDay] = Field(..., description="5-day forecast list")


class ErrorResponse(BaseModel):
    """Error response model."""

    detail: str = Field(..., description="Error message")
    error_code: str = Field(..., description="Error code for programmatic handling")
