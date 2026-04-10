from datetime import datetime

from pydantic import BaseModel


class EventRead(BaseModel):
    id: int
    serial_number: str
    station: str
    timestamp: datetime
    operation: str | None = None
    event_type: str | None = None
    result_status: str | None = None
    error_code: str | None = None
    error_message: str | None = None


class TimelineEvent(BaseModel):
    timestamp: datetime
    station: str
    operation: str | None = None
    result_status: str | None = None
    error_code: str | None = None
    error_message: str | None = None
