flights_db = [
    {"id": 1, "flight_number": "VN-213", "destination": "Da Nang", "available_seats": 45, "status": "scheduled", "created_at": "2026-07-01T06:00:00Z"},
    {"id": 2, "flight_number": "VJ-122", "destination": "Phu Quoc", "available_seats": 12, "status": "scheduled", "created_at": "2026-07-01T07:30:00Z"}
]


from fastapi import FastAPI, status, HTTPException
from pydantic import BaseModel, Field
from datetime import datetime, timezone
from typing import List, Optional, Any

app = FastAPI()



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
    return ApiResponse(
        statusCode=status_code,
        message=message,
        data=data,
        error=error,
        timestamp=datetime.now(timezone.utc).isoformat(timespec="seconds") + "Z",
        path=path,
    )


@app.get("/flights", response_model=ApiResponse)
def get_flights(status: Optional[str] = None) -> ApiResponse:
    1
    if status:
        filtered_flights = [flight for flight in flights_db if flight["status"] == status]
    else:
        filtered_flights = flights_db
    
    return _generate_api_response(
        status_code=200,
        message="Lấy danh sách chuyến bay thành công!",
        data=filtered_flights,
        path="/flights",
    )

@app.post("/flights",response_model=ApiResponse )
def post_flights()