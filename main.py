flights_db = [
    {"id": 1, "flight_number": "VN-213", "destination": "Da Nang", "available_seats": 45, "status": "scheduled", "created_at": "2026-07-01T06:00:00Z"},
    {"id": 2, "flight_number": "VJ-122", "destination": "Phu Quoc", "available_seats": 12, "status": "scheduled", "created_at": "2026-07-01T07:30:00Z"}
]


from datetime import datetime, timezone
from typing import List, Optional, Any

from fastapi import FastAPI, status, HTTPException
from pydantic import BaseModel, Field

@app.get("/flights", response_model=ApiResponse, status_code=status.HTTP_200_OK)
async def get_all_flights(status_filter: Optional[str] = None):
    """
    API lấy danh sách toàn bộ chuyến bay (Có bộ lọc).
    Input (Query Parameter): status (String, Optional) dùng để lọc chuyến bay theo trạng thái.
    """
    if status_filter:
        filtered_flights = [
            flight for flight in flights_db if flight["status"] == status_filter
        ]
    else:
        filtered_flights = flights_db

    return _generate_api_response(
        status_code=status.HTTP_200_OK,
        message="Lấy danh sách chuyến bay thành công!",
        data=filtered_flights,
        path="/flights",
    )


@app.post("/flights", response_model=ApiResponse, status_code=status.HTTP_201_CREATED)
async def create_flight(flight_data: FlightBase):
    """
    API tạo mới một chuyến bay.
    Input (JSON Request Body): flight_number, destination, available_seats.
    """
    if any(f["flight_number"] == flight_data.flight_number for f in flights_db):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=_generate_api_response(
                status_code=status.HTTP_400_BAD_REQUEST,
                message="Lỗi: Số hiệu chuyến bay này đã tồn tại trên hệ thống điều hành!",
                error="ERR-AIR-01: Flight number conflict in current active schedule database.",
                path="/flights",
            ).model_dump(),
        )

    new_id = max(f["id"] for f in flights_db) + 1 if flights_db else 1
    current_time_utc = datetime.now(timezone.utc).isoformat(timespec="seconds") + "Z"

    new_flight = Flight(
        id=new_id,
        flight_number=flight_data.flight_number,
        destination=flight_data.destination,
        available_seats=flight_data.available_seats,
        status="scheduled",
        created_at=current_time_utc,
    )
    flights_db.append(new_flight.model_dump())

    return _generate_api_response(
        status_code=status.HTTP_201_CREATED,
        message="Khởi tạo chuyến bay mới thành công!",
        data=new_flight,
        path="/flights",
    )


@app.delete(
    "/flights/{flight_id}", response_model=ApiResponse, status_code=status.HTTP_200_OK
)
async def delete_flight(flight_id: int):
    """
    API hủy bỏ / Xóa một chuyến bay.
    Input: Path Parameter flight_id (Integer).
    """
    global flights_db
    initial_len = len(flights_db)
    flights_db = [flight for flight in flights_db if flight["id"] != flight_id]

    if len(flights_db) == initial_len:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=_generate_api_response(
                status_code=status.HTTP_404_NOT_FOUND,
                message="Lỗi: Không tìm thấy mã chuyến bay yêu cầu để hủy!",
                error="ERR-AIR-02: Target flight ID is missing from system scope.",
                path=f"/flights/{flight_id}",
            ).model_dump(),
        )

    return _generate_api_response(
        status_code=status.HTTP_200_OK,
        message="Hủy chuyến bay thành công!",
        path=f"/flights/{flight_id}",
    )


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

