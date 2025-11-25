# Weather API Service

FastAPI backend service for weather data. Part of the Weather Dashboard microservices architecture.

## Features

- RESTful weather endpoints
- Current weather by location
- Weather forecasts
- Caching layer

## Installation

```bash
pip install -r requirements.txt
```

## Running

```bash
uvicorn src.main:app --reload
```

## API Endpoints

- `GET /weather/{city}` - Get current weather
- `GET /forecast/{city}` - Get 5-day forecast
- `GET /health` - Health check

## Testing

```bash
pytest tests/ -v
```
