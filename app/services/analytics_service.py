from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.models.event import Event
from app.models.station import Station
from app.models.unit import Unit


FAILURE_STATUSES = {"FAIL", "FAILED", "ERROR", "NOK"}


def get_top_errors(db: Session, limit: int = 10):
    stmt = (
        select(Event.error_code, func.count(Event.id).label("count"))
        .where(Event.error_code.is_not(None))
        .group_by(Event.error_code)
        .order_by(func.count(Event.id).desc())
        .limit(limit)
    )
    return [{"error_code": row[0], "count": row[1]} for row in db.execute(stmt).all()]


def get_failure_rate_by_station(db: Session):
    failed_case = case((func.upper(Event.result_status).in_(FAILURE_STATUSES), 1), else_=0)
    stmt = (
        select(
            Station.station_name,
            func.count(Event.id).label("total_events"),
            func.sum(failed_case).label("failed_events"),
        )
        .join(Event, Event.station_id == Station.id)
        .group_by(Station.station_name)
        .order_by(Station.station_name.asc())
    )

    output = []
    for station, total, failed in db.execute(stmt).all():
        failed = int(failed or 0)
        total = int(total)
        output.append(
            {
                "station": station,
                "total_events": total,
                "failed_events": failed,
                "failure_rate": round((failed / total) if total else 0.0, 4),
            }
        )
    return output


def get_operation_summary(db: Session):
    failed_case = case((func.upper(Event.result_status).in_(FAILURE_STATUSES), 1), else_=0)
    stmt = (
        select(
            Event.operation,
            func.count(Event.id).label("total_events"),
            func.sum(failed_case).label("failed_events"),
        )
        .where(Event.operation.is_not(None))
        .group_by(Event.operation)
        .order_by(func.count(Event.id).desc())
    )
    return [
        {
            "operation": row[0],
            "total_events": int(row[1]),
            "failed_events": int(row[2] or 0),
        }
        for row in db.execute(stmt).all()
    ]


def get_repeat_failures(db: Session, min_failures: int = 2):
    stmt = (
        select(Unit.serial_number, func.count(Event.id).label("failure_count"))
        .join(Event, Event.unit_id == Unit.id)
        .where(func.upper(Event.result_status).in_(FAILURE_STATUSES))
        .group_by(Unit.serial_number)
        .having(func.count(Event.id) >= min_failures)
        .order_by(func.count(Event.id).desc())
    )
    return [{"serial_number": row[0], "failure_count": int(row[1])} for row in db.execute(stmt).all()]
