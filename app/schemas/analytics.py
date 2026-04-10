from pydantic import BaseModel


class TopErrorItem(BaseModel):
    error_code: str
    count: int


class StationFailureRateItem(BaseModel):
    station: str
    total_events: int
    failed_events: int
    failure_rate: float


class OperationSummaryItem(BaseModel):
    operation: str
    total_events: int
    failed_events: int


class RepeatFailureItem(BaseModel):
    serial_number: str
    failure_count: int
