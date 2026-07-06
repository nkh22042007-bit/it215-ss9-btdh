from datetime import datetime, timezone
from enum import Enum
from typing import Any
from fastapi import FastAPI, HTTPException, Request, status
from pydantic import BaseModel, Field

app = FastAPI()

flights_db = [
    {
        "id": 1,
        "flight_number": "VN-213",
        "destination": "Da Nang",
        "available_seats": 45,
        "status": "scheduled",
        "created_at": "2026-07-01T06:00:00Z",
    },
    {
        "id": 2,
        "flight_number": "VJ-122",
        "destination": "Phu Quoc",
        "available_seats": 12,
        "status": "scheduled",
        "created_at": "2026-07-01T07:30:00Z",
    },
]


def responseAPI(
    statuscode: int, messenger: str, data: Any, error: Any, path: str
):
    return {
        "statusCode": statuscode,
        "message": messenger,
        "data": data,
        "error": error,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "path": path,
    }


class check_status(str, Enum):
    scheduled = "scheduled"
    delayed = "delayed"
    landed = "landed"


class inforfights(BaseModel):
    flight_number: str = Field(min_length=5, max_length=10)
    destination: str = Field(min_length=1)
    available_seats: int = Field(ge=1)


@app.get("/flights", tags=["flights"], status_code=status.HTTP_200_OK)
def get_flights(request: Request, status_flight: str = None):
    if status_flight is None:
        return responseAPI(
            statuscode=status.HTTP_200_OK,
            messenger="Lấy danh sách chuyến bay thành công!",
            data=flights_db,
            error=None,
            path=request.url.path,
        )

    flights = []

    for item in flights_db:
        if item["status"] == status_flight:
            flights.append(item)

    return responseAPI(
        statuscode=status.HTTP_200_OK,
        messenger="Lấy danh sách chuyến bay thành công!",
        data=flights,
        error=None,
        path=request.url.path,
    )


@app.post("/flights", tags=["flights"], status_code=status.HTTP_201_CREATED)
def create_flight(flight: inforfights, request: Request):
    for item in flights_db:
        if item["flight_number"] == flight.flight_number:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=responseAPI(
                    statuscode=400,
                    messenger="Lỗi: Số hiệu chuyến bay này đã tồn tại trên hệ thống điều hành!",
                    data=None,
                    error="ERR-AIR-01: Flight number conflict in current active schedule database.",
                    path=request.url.path,
                ),
            )

    new_flight = {
        "id": len(flights_db) + 1,
        "flight_number": flight.flight_number,
        "destination": flight.destination,
        "available_seats": flight.available_seats,
        "status": "scheduled",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    flights_db.append(new_flight)

    return responseAPI(
        statuscode=status.HTTP_201_CREATED,
        messenger="Khởi tạo chuyến bay mới thành công!",
        data=new_flight,
        error=None,
        path=request.url.path,
    )


@app.delete(
    "/flights/{flight_id}", tags=["flights"], status_code=status.HTTP_200_OK
)
def delete_flight(flight_id: int, request: Request):
    for item in flights_db:
        if item["id"] == flight_id:
            flights_db.remove(item)

            return responseAPI(
                statuscode=status.HTTP_200_OK,
                messenger="Hủy chuyến bay thành công!",
                data=None,
                error=None,
                path=request.url.path,
            )

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=responseAPI(
            statuscode=404,
            messenger="Lỗi: Không tìm thấy mã chuyến bay yêu cầu để hủy!",
            data=None,
            error="ERR-AIR-02: Target flight ID is missing from system scope.",
            path=request.url.path,
        ),
    )