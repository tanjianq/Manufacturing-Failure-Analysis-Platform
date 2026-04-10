from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.analytics import (
    OperationSummaryItem,
    RepeatFailureItem,
    StationFailureRateItem,
    TopErrorItem,
)
from app.services.analytics_service import (
    get_failure_rate_by_station,
    get_operation_summary,
    get_repeat_failures,
    get_top_errors,
)

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/top-errors", response_model=list[TopErrorItem])
def top_errors(limit: int = Query(default=10, ge=1, le=100), db: Session = Depends(get_db)):
    return get_top_errors(db, limit=limit)


@router.get("/failure-rate-by-station", response_model=list[StationFailureRateItem])
def failure_rate_by_station(db: Session = Depends(get_db)):
    return get_failure_rate_by_station(db)


@router.get("/operation-summary", response_model=list[OperationSummaryItem])
def operation_summary(db: Session = Depends(get_db)):
    return get_operation_summary(db)


@router.get("/repeat-failures", response_model=list[RepeatFailureItem])
def repeat_failures(min_failures: int = Query(default=2, ge=1, le=20), db: Session = Depends(get_db)):
    return get_repeat_failures(db, min_failures=min_failures)
