flights_db = [
    {"id": 1, "flight_number": "VN-213", "destination": "Da Nang", "available_seats": 45, "status": "scheduled", "created_at": "2026-07-01T06:00:00Z"},
    {"id": 2, "flight_number": "VJ-122", "destination": "Phu Quoc", "available_seats": 12, "status": "scheduled", "created_at": "2026-07-01T07:30:00Z"}
]


from fastapi import FastAPI, status, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

from datetime import datetime, timezone
from typing import List, Optional, Any


class FlightBase(BaseModel):
    flight_number: str = Field(..., min_length=5, max_length=10)
    destination: str = Field(..., min_length=1)
    available_seats: int = Field(..., ge=1)


class Flight(FlightBase):
    id: int
    status: str
    created_at: str


class ApiResponse(BaseModel):
    statusCode: int
    message: str
    data: Optional[Any] = None
    error: Optional[str] = None
    timestamp: str
    path: str


def _generate_api_response(
    status_code: int,
    message: str,
    path: str,
    data: Optional[Any] = None,
    error: Optional[str] = None,
) -> ApiResponse:
    """Helper function to generate a standardized API response."""
    return ApiResponse(
        statusCode=status_code,
        message=message,
        data=data,
        error=error,
        timestamp=datetime.now(timezone.utc).isoformat(timespec="seconds") + "Z",
        path=path,
    )

