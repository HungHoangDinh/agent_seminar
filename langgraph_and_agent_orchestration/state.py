from typing import TypedDict, Optional, List, Dict

from pydantic import BaseModel, Field


class Message(TypedDict):
    role: str
    content: str


class FlightSearchState(TypedDict, total=False):
    user_input: str
    messages: Optional[List[Message]]

    origin: Optional[str]
    destination: Optional[str]
    departure_date: Optional[str]
    return_date: Optional[str]
    passengers: Optional[int]

    is_valid: bool
    missing_fields: List[str]

    need_more_info: bool

    flight_results: Optional[List[Dict]]
    best_flight: Optional[Dict]

    final_answer: Optional[str]
    is_error: bool


class ValidationResult(BaseModel):
    is_flight_related: bool


class FlightInfo(BaseModel):
    origin: str | None = Field(None, description="Điểm khởi hành (thành phố hoặc sân bay)")
    destination: str | None = Field(None, description="Điểm đến (thành phố hoặc sân bay)")
    departure_date: str | None = Field(None, description="Ngày đi (định dạng YYYY-MM-DD)")
    return_date: str | None = Field(None, description="Ngày về (định dạng YYYY-MM-DD), None nếu chỉ bay 1 chiều")
    passengers: int | None = Field(None, description="Số lượng hành khách")


class BestFlightResult(BaseModel):
    flight_id: str = Field(description="ID of the best flight")
    reason: str = Field(description="Short reason in Vietnamese why this flight was chosen")


class ResponseFormat(BaseModel):
    response: str = Field(description="Natural Vietnamese response to the user")
