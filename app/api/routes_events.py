from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.event import Event
from app.models.station import Station
from app.models.unit import Unit
from app.schemas.event import EventRead, TimelineEvent

router = APIRouter(tags=["events"])


def _to_event_read(row) -> EventRead:
    event, unit_serial, station_name = row
    return EventRead(
        id=event.id,
        serial_number=unit_serial,
        station=station_name,
        timestamp=event.timestamp,
        operation=event.operation,
        event_type=event.event_type,
        result_status=event.result_status,
        error_code=event.error_code,
        error_message=event.error_message,
    )


@router.get("/events", response_model=list[EventRead])
def list_events(
    serial_number: str | None = None,
    error_code: str | None = None,
    station: str | None = None,
    start_time: datetime | None = None,
    end_time: datetime | None = None,
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    stmt = (
        select(Event, Unit.serial_number, Station.station_name)
        .join(Unit, Event.unit_id == Unit.id)
        .join(Station, Event.station_id == Station.id)
        .order_by(Event.timestamp.desc())
        .limit(limit)
    )

    if serial_number:
        stmt = stmt.where(Unit.serial_number == serial_number)
    if error_code:
        stmt = stmt.where(Event.error_code == error_code)
    if station:
        stmt = stmt.where(Station.station_name == station)
    if start_time:
        stmt = stmt.where(Event.timestamp >= start_time)
    if end_time:
        stmt = stmt.where(Event.timestamp <= end_time)

    return [_to_event_read(row) for row in db.execute(stmt).all()]


@router.get("/events/{event_id}", response_model=EventRead)
def get_event(event_id: int, db: Session = Depends(get_db)):
    stmt = (
        select(Event, Unit.serial_number, Station.station_name)
        .join(Unit, Event.unit_id == Unit.id)
        .join(Station, Event.station_id == Station.id)
        .where(Event.id == event_id)
    )
    row = db.execute(stmt).first()
    if not row:
        raise HTTPException(status_code=404, detail="Event not found")
    return _to_event_read(row)


@router.get("/units/{serial_number}/timeline", response_model=list[TimelineEvent])
def unit_timeline(serial_number: str, db: Session = Depends(get_db)):
    stmt = (
        select(Event, Station.station_name)
        .join(Unit, Event.unit_id == Unit.id)
        .join(Station, Event.station_id == Station.id)
        .where(Unit.serial_number == serial_number)
        .order_by(Event.timestamp.asc())
    )
    rows = db.execute(stmt).all()
    if not rows:
        raise HTTPException(status_code=404, detail="No events found for that serial number")

    return [
        TimelineEvent(
            timestamp=event.timestamp,
            station=station_name,
            operation=event.operation,
            result_status=event.result_status,
            error_code=event.error_code,
            error_message=event.error_message,
        )
        for event, station_name in rows
    ]
