# Technical Design Document: API-001 - Weather API Endpoints

**Task ID:** API-001
**Author:** Technical Lead
**Date:** 2024-11-26
**Status:** Draft

---

## 1. Problem Summary

The weather-api-service currently lacks the core API endpoints needed to serve weather data to clients. The service has the basic project structure in place but no functional endpoints. This task addresses the need to implement the foundational REST API layer that will:

- Provide current weather information by city
- Provide 5-day weather forecasts by city
- Expose a health check endpoint for service monitoring and orchestration

These endpoints are essential for the Weather Dashboard microservices architecture to function, enabling frontend clients and other services to retrieve weather data.

---

## 2. Current State

### Existing Project Structure
```
weather-api-service/
├── deliverables/           # Empty - for design documents
├── src/
│   └── __init__.py        # Package init with version "0.1.0"
├── tests/
│   ├── __init__.py        # Empty test package init
│   └── test_placeholder.py # Placeholder test (assert True)
├── pyproject.toml         # Project config with FastAPI dependencies
└── README.md              # Service documentation
```

### Existing Dependencies (pyproject.toml)
- `fastapi>=0.100.0` - Web framework
- `uvicorn>=0.23.0` - ASGI server
- `pytest>=7.0.0` (dev) - Testing framework
- `httpx>=0.24.0` (dev) - Async HTTP client for testing

### What's Missing
- `src/main.py` - FastAPI application entry point
- API route implementations
- Data models (Pydantic schemas)
- Actual endpoint tests

---

## 3. Proposed Solution

Implement a FastAPI application with three REST endpoints using mock data. The solution follows these design principles:

1. **Separation of Concerns**: Data models, mock data, and route handlers in logically organized modules
2. **Type Safety**: Pydantic models for request/response validation
3. **Testability**: Mock data layer that can be easily replaced with real API calls later
4. **RESTful Design**: Standard HTTP methods and status codes

### Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                      FastAPI Application                     │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  GET /health          ──────►  HealthResponse               │
│                                                              │
│  GET /weather/{city}  ──────►  Mock Data ──► WeatherResponse│
│                                                              │
│  GET /forecast/{city} ──────►  Mock Data ──► ForecastResponse│
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 4. Components

### 4.1 New Files to Create

| File | Purpose |
|------|---------|
| `src/main.py` | FastAPI application instance and route definitions |
| `src/models.py` | Pydantic data models for requests and responses |
| `src/mock_data.py` | Mock weather data generator |
| `tests/test_api.py` | API endpoint integration tests |

### 4.2 Module Responsibilities

#### `src/main.py`
- Create FastAPI application instance
- Define route handlers for all three endpoints
- Configure application metadata (title, version, description)

#### `src/models.py`
- `WeatherResponse` - Current weather data schema
- `ForecastDay` - Single day forecast schema
- `ForecastResponse` - 5-day forecast container
- `HealthResponse` - Health check response schema

#### `src/mock_data.py`
- `get_mock_weather(city: str)` - Generate mock current weather
- `get_mock_forecast(city: str)` - Generate mock 5-day forecast
- Mock data with realistic weather patterns

#### `tests/test_api.py`
- Test each endpoint for success cases
- Test error handling (invalid city)
- Test response schema validation

---

## 5. Data Models

### 5.1 WeatherResponse

```python
class WeatherResponse(BaseModel):
    city: str                    # City name (normalized)
    country: str                 # Country code (e.g., "US")
    temperature: float           # Temperature in Celsius
    feels_like: float            # "Feels like" temperature in Celsius
    humidity: int                # Humidity percentage (0-100)
    description: str             # Weather description (e.g., "Partly cloudy")
    wind_speed: float            # Wind speed in m/s
    timestamp: datetime          # Data timestamp (UTC)
```

### 5.2 ForecastDay

```python
class ForecastDay(BaseModel):
    date: date                   # Forecast date
    temperature_high: float      # High temperature in Celsius
    temperature_low: float       # Low temperature in Celsius
    humidity: int                # Average humidity percentage
    description: str             # Weather description
    precipitation_chance: int    # Precipitation probability (0-100)
```

### 5.3 ForecastResponse

```python
class ForecastResponse(BaseModel):
    city: str                    # City name (normalized)
    country: str                 # Country code
    forecast: List[ForecastDay]  # 5-day forecast list
```

### 5.4 HealthResponse

```python
class HealthResponse(BaseModel):
    status: str                  # "healthy" or "unhealthy"
    service: str                 # Service name
    version: str                 # Service version
    timestamp: datetime          # Health check timestamp
```

### 5.5 ErrorResponse

```python
class ErrorResponse(BaseModel):
    detail: str                  # Error message
    error_code: str              # Error code for programmatic handling
```

---

## 6. API Contracts

### 6.1 GET /health

**Description:** Returns service health status for monitoring and load balancer health checks.

**Request:**
- Method: `GET`
- Path: `/health`
- Headers: None required
- Body: None

**Response:**
- Status: `200 OK`
- Content-Type: `application/json`

```json
{
  "status": "healthy",
  "service": "weather-api-service",
  "version": "0.1.0",
  "timestamp": "2024-11-26T10:30:00Z"
}
```

---

### 6.2 GET /weather/{city}

**Description:** Returns current weather data for the specified city.

**Request:**
- Method: `GET`
- Path: `/weather/{city}`
- Path Parameters:
  - `city` (string, required): City name (e.g., "London", "New York")
- Headers: None required
- Body: None

**Success Response:**
- Status: `200 OK`
- Content-Type: `application/json`

```json
{
  "city": "London",
  "country": "GB",
  "temperature": 15.5,
  "feels_like": 14.2,
  "humidity": 72,
  "description": "Partly cloudy",
  "wind_speed": 5.2,
  "timestamp": "2024-11-26T10:30:00Z"
}
```

**Error Response (City Not Found):**
- Status: `404 Not Found`
- Content-Type: `application/json`

```json
{
  "detail": "City 'InvalidCity' not found",
  "error_code": "CITY_NOT_FOUND"
}
```

---

### 6.3 GET /forecast/{city}

**Description:** Returns a 5-day weather forecast for the specified city.

**Request:**
- Method: `GET`
- Path: `/forecast/{city}`
- Path Parameters:
  - `city` (string, required): City name
- Headers: None required
- Body: None

**Success Response:**
- Status: `200 OK`
- Content-Type: `application/json`

```json
{
  "city": "London",
  "country": "GB",
  "forecast": [
    {
      "date": "2024-11-26",
      "temperature_high": 16.0,
      "temperature_low": 10.5,
      "humidity": 68,
      "description": "Sunny",
      "precipitation_chance": 10
    },
    {
      "date": "2024-11-27",
      "temperature_high": 14.5,
      "temperature_low": 9.0,
      "humidity": 75,
      "description": "Cloudy",
      "precipitation_chance": 30
    }
    // ... 3 more days
  ]
}
```

**Error Response (City Not Found):**
- Status: `404 Not Found`
- Content-Type: `application/json`

```json
{
  "detail": "City 'InvalidCity' not found",
  "error_code": "CITY_NOT_FOUND"
}
```

---

## 7. Error Handling

### 7.1 Error Strategy

| Scenario | HTTP Status | Error Code | Message |
|----------|-------------|------------|---------|
| City not in mock data | 404 | `CITY_NOT_FOUND` | "City '{city}' not found" |
| Invalid path parameter | 422 | `VALIDATION_ERROR` | FastAPI default validation error |
| Internal server error | 500 | `INTERNAL_ERROR` | "An unexpected error occurred" |

### 7.2 Implementation Approach

1. **Custom HTTP Exception Handler**: Use FastAPI's `HTTPException` for known errors
2. **Global Exception Handler**: Catch unexpected exceptions and return 500 with generic message
3. **Logging**: Log all errors with full stack traces (not exposed to client)

### 7.3 Supported Cities (Mock Data)

For the mock implementation, the following cities will be supported:
- London, Paris, New York, Tokyo, Sydney, Berlin, Moscow, Dubai, Singapore, Toronto

Any city not in this list will return a 404 error.

---

## 8. Implementation Plan

### Phase 1: Data Models (Estimated: 15 min)

- [ ] **Step 1.1**: Create `src/models.py`
- [ ] **Step 1.2**: Implement `HealthResponse` model
- [ ] **Step 1.3**: Implement `WeatherResponse` model
- [ ] **Step 1.4**: Implement `ForecastDay` and `ForecastResponse` models
- [ ] **Step 1.5**: Implement `ErrorResponse` model

### Phase 2: Mock Data Layer (Estimated: 20 min)

- [ ] **Step 2.1**: Create `src/mock_data.py`
- [ ] **Step 2.2**: Define mock weather data dictionary for supported cities
- [ ] **Step 2.3**: Implement `get_mock_weather(city: str)` function
- [ ] **Step 2.4**: Implement `get_mock_forecast(city: str)` function
- [ ] **Step 2.5**: Add city validation logic

### Phase 3: FastAPI Application (Estimated: 25 min)

- [ ] **Step 3.1**: Create `src/main.py` with FastAPI app instance
- [ ] **Step 3.2**: Implement `GET /health` endpoint
- [ ] **Step 3.3**: Implement `GET /weather/{city}` endpoint
- [ ] **Step 3.4**: Implement `GET /forecast/{city}` endpoint
- [ ] **Step 3.5**: Add custom exception handlers
- [ ] **Step 3.6**: Configure OpenAPI documentation metadata

### Phase 4: Testing (Estimated: 20 min)

- [ ] **Step 4.1**: Create `tests/test_api.py`
- [ ] **Step 4.2**: Write health endpoint tests
- [ ] **Step 4.3**: Write weather endpoint tests (success + 404)
- [ ] **Step 4.4**: Write forecast endpoint tests (success + 404)
- [ ] **Step 4.5**: Run all tests and verify passing
- [ ] **Step 4.6**: Remove placeholder test if appropriate

### Phase 5: Verification (Estimated: 10 min)

- [ ] **Step 5.1**: Start service with `uvicorn src.main:app --reload`
- [ ] **Step 5.2**: Test endpoints manually via curl or browser
- [ ] **Step 5.3**: Verify OpenAPI documentation at `/docs`
- [ ] **Step 5.4**: Run full test suite

---

## 9. Risks & Mitigations

### 9.1 Technical Risks

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| **Mock data structure doesn't match real API** | Medium - Refactor needed when integrating real API | Medium | Design models based on common weather API patterns (OpenWeatherMap, WeatherAPI.com) |
| **City name normalization issues** | Low - User confusion | Medium | Normalize city names (lowercase, strip whitespace) and provide case-insensitive matching |
| **Test flakiness due to timestamps** | Low - CI failures | Low | Use frozen time in tests or only validate timestamp format |

### 9.2 Process Risks

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| **Scope creep** | Medium - Delays | Low | Strict adherence to mock data only; defer caching, rate limiting |
| **Dependency version conflicts** | Low - Environment issues | Low | Pin exact versions in requirements; test in clean environment |

### 9.3 Future Considerations (Out of Scope)

The following are explicitly NOT part of this task but should be considered for future work:
- Integration with real weather API providers
- Response caching
- Rate limiting
- Authentication/Authorization
- Database persistence
- Async HTTP client for external API calls

---

## 10. Success Criteria

### 10.1 Functional Requirements

- [ ] `GET /health` returns `200 OK` with valid `HealthResponse` schema
- [ ] `GET /weather/{city}` returns `200 OK` with valid `WeatherResponse` for supported cities
- [ ] `GET /weather/{city}` returns `404 Not Found` for unsupported cities
- [ ] `GET /forecast/{city}` returns `200 OK` with valid `ForecastResponse` containing 5 days
- [ ] `GET /forecast/{city}` returns `404 Not Found` for unsupported cities

### 10.2 Non-Functional Requirements

- [ ] All tests pass (`pytest tests/ -v`)
- [ ] Service starts successfully (`uvicorn src.main:app`)
- [ ] OpenAPI documentation accessible at `/docs`
- [ ] Response times < 100ms for all endpoints (mock data)

### 10.3 Code Quality

- [ ] All Pydantic models have proper type hints
- [ ] Functions have docstrings
- [ ] No linting errors
- [ ] Test coverage for all endpoints

### 10.4 Verification Commands

```bash
# Run tests
pytest tests/ -v

# Start server
uvicorn src.main:app --reload

# Test endpoints
curl http://localhost:8000/health
curl http://localhost:8000/weather/London
curl http://localhost:8000/forecast/London
curl http://localhost:8000/weather/InvalidCity  # Should return 404

# View API docs
open http://localhost:8000/docs
```

---

## Appendix A: Mock Data Sample

```python
MOCK_CITIES = {
    "london": {
        "city": "London",
        "country": "GB",
        "base_temp": 12.0,
        "humidity": 72,
        "description": "Partly cloudy",
        "wind_speed": 5.2
    },
    "paris": {
        "city": "Paris",
        "country": "FR",
        "base_temp": 14.0,
        "humidity": 65,
        "description": "Sunny",
        "wind_speed": 3.8
    },
    # ... additional cities
}
```

---

## Appendix B: File Structure After Implementation

```
weather-api-service/
├── deliverables/
│   └── API-001-DESIGN.md      # This document
├── src/
│   ├── __init__.py            # Existing
│   ├── main.py                # NEW - FastAPI application
│   ├── models.py              # NEW - Pydantic models
│   └── mock_data.py           # NEW - Mock data generator
├── tests/
│   ├── __init__.py            # Existing
│   ├── test_placeholder.py    # Existing (can be removed)
│   └── test_api.py            # NEW - API tests
├── pyproject.toml             # Existing
└── README.md                  # Existing
```

---

**Document Revision History**

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2024-11-26 | Technical Lead | Initial draft |
