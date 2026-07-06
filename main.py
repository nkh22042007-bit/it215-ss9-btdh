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

@app.post("/flights", response_model=ApiResponse, status_code=status.HTTP_201_CREATED)
def post_flights(flight_data: FlightBase) -> ApiResponse:
    # Check for duplicate flight_number
    for flight in flights_db:
        if flight["flight_number"] == flight_data.flight_number:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=_generate_api_response(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    message="Lỗi: Số hiệu chuyến bay này đã tồn tại trên hệ thống điều hành!",
                    path="/flights",
                    error="ERR-AIR-01: Flight number conflict in current active schedule database.",
                ).model_dump()
            )

    # Generate new ID
    if flights_db:
        new_id = max(f["id"] for f in flights_db) + 1
    else:
        new_id = 1

    # Set default status and created_at
    current_time = datetime.now(timezone.utc).isoformat(timespec="seconds") + "Z"

    new_flight = {
        "id": new_id,
        "flight_number": flight_data.flight_number,
        "destination": flight_data.destination,
        "available_seats": flight_data.available_seats,
        "status": "scheduled",
        "created_at": current_time,
    }

    flights_db.append(new_flight)

    return _generate_api_response(
        status_code=status.HTTP_201_CREATED,
        message="Khởi tạo chuyến bay mới thành công!",
        data=new_flight,
        path="/flights",
    )
