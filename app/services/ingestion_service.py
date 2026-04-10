from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.event import Event
from app.models.station import Station
from app.models.unit import Unit
from app.models.upload import Upload


def _get_or_create_station(db: Session, station_name: str) -> Station:
    station = db.scalar(select(Station).where(Station.station_name == station_name))
    if station:
        return station

    station = Station(station_name=station_name)
    db.add(station)
    db.flush()
    return station


def _get_or_create_unit(db: Session, row: dict) -> Unit:
    serial_number = row["serial_number"]
    unit = db.scalar(select(Unit).where(Unit.serial_number == serial_number))
    if unit:
        unit.product_model = row.get("product_model") or unit.product_model
        unit.software_version = row.get("software_version") or unit.software_version
        unit.firmware_version = row.get("firmware_version") or unit.firmware_version
        return unit

    unit = Unit(
        serial_number=serial_number,
        product_model=row.get("product_model"),
        software_version=row.get("software_version"),
        firmware_version=row.get("firmware_version"),
    )
    db.add(unit)
    db.flush()
    return unit


def ingest_parsed_events(db: Session, filename: str, rows: list[dict]) -> tuple[Upload, int]:
    upload = Upload(filename=filename, status="processed")
    db.add(upload)
    db.flush()

    ingested = 0
    for row in rows:
        unit = _get_or_create_unit(db, row)
        station = _get_or_create_station(db, row["station"])

        db.add(
            Event(
                unit_id=unit.id,
                upload_id=upload.id,
                station_id=station.id,
                timestamp=row["timestamp"],
                operation=row.get("operation"),
                event_type=row.get("event_type"),
                result_status=row.get("result_status"),
                error_code=row.get("error_code"),
                error_message=row.get("error_message"),
            )
        )
        ingested += 1

    db.commit()
    db.refresh(upload)
    return upload, ingested
