from fastapi import FastAPI,status,Request,HTTPException
from pydantic import BaseModel,Field
from enum import Enum
from typing import Optional,Any
from fastapi.responses import JSONResponse
from datetime import datetime

flights_db = [
    {"id": 1, "flight_number": "VN-213", "destination": "Da Nang", "available_seats": 45, "status": "scheduled", "created_at": "2026-07-01T06:00:00Z"},
    {"id": 2, "flight_number": "VJ-122", "destination": "Phu Quoc", "available_seats": 12, "status": "scheduled", "created_at": "2026-07-01T07:30:00Z"}
]


app = FastAPI()

class BaseResponse(BaseModel):
    status_code: int
    message: Optional[str]
    data: Optional[Any]
    error: Optional[Any]
    timestamp: str
    path: str

def create_response(status_code, message, data, error, timestamp, path):
    return BaseResponse(
        status_code=status_code,
        message=message,
        data=data,
        error=error,
        timestamp=timestamp,
        path=path,
    ).model_dump()

class FlightStatus(str,Enum):
    scheduled="scheduled",
    delayed="delayed",
    landed="landed"

class create_flight(BaseModel):
    flight_number:str = Field(min_length=5,max_length=10)
    available_seats:int
    status:FlightStatus
    created_at:str


@app.get("/flights")
def get_flights(request: Request, flight_status: Optional[str] = None):
    response_data = []

    if not flight_status:
        response_data = flights_db
    else:
        for flights in flights_db:
            if flights["status"] == flight_status:
                response_data.append(flights)

    response = create_response(
        status.HTTP_200_OK,
        'Lấy danh sách chuyến bay thành công!',
        response_data,
        None,
        datetime.now().isoformat(),
        request.url.path
    )

    return response

@app.post("/flights")
def add_flight(new_flight: create_flight, request: Request):
    for flight in flights_db:
        if flight["flight_number"] == new_flight.flight_number:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Lỗi: Số hiệu chuyến bay này đã tồn tại trên hệ thống điều hành!"
            )

    flight = {"id":flights_db[-1]["id"]+1,**new_flight.model_dump()}
    response = create_response(
        status.HTTP_201_CREATED,
        'Khởi tạo chuyến bay mới thành công!',
        flight,
        None,
        datetime.now().isoformat(),
        request.url.path
    )

    flights_db.append(flight)
    return response

@app.delete("/flights/{flight_id}")
def delete_flight(flight_id: int,request: Request):
    data_index = None
    for i,flight in enumerate(flights_db):
        if flight["id"] == flight_id:
            data_index = i
    
    if data_index and data_index >= 0:
        return create_response(
            status.HTTP_200_OK,
            'Hủy chuyến bay thành công!',
            None,
            None,
            datetime.now().isoformat(),
            request.url.path
        )
    else:
        raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Lỗi: Không tìm thấy mã chuyến bay yêu cầu để hủy!"
            )


@app.exception_handler(HTTPException)
def http_response(request: Request,exc: HTTPException):
    response = create_response(
        exc.status_code,
        "failed",
        None,
        exc.detail,
        datetime.now().isoformat(),
        request.url.path
    )  

    return JSONResponse(
        status_code= response["status_code"],
        content=response
    )

@app.exception_handler(Exception)
def http_response(request: Request,exc: Exception):
    response = create_response(
        status.HTTP_500_INTERNAL_SERVER_ERROR,
        None,
        None,
        str(exc),
        datetime.now().isoformat(),
        request.url.path
    )  

    return JSONResponse(
        status_code= response["status_code"],
        content=response
    )
