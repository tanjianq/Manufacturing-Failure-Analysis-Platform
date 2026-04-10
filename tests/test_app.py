from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.db.session import get_db
from app.main import app


engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def test_healthcheck():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_ingest_and_query_flow():
    xml_payload = """
    <events>
      <event serial_number='SN1001' timestamp='2026-01-01T10:00:00' station='ST01' operation='ICT' result_status='PASS' />
      <event serial_number='SN1001' timestamp='2026-01-01T10:10:00' station='ST02' operation='FCT' result_status='FAIL' error_code='E100' error_message='Voltage out of range' />
      <event serial_number='SN2002' timestamp='2026-01-01T10:20:00' station='ST02' operation='FCT' result_status='FAIL' error_code='E100' error_message='Voltage out of range' />
    </events>
    """

    response = client.post(
        "/uploads",
        files={"file": ("sample.xml", xml_payload, "application/xml")},
    )
    assert response.status_code == 201
    assert response.json()["events_ingested"] == 3

    events_response = client.get(
        "/events",
        params={"serial_number": "SN1001", "start_time": "2026-01-01T10:05:00", "end_time": "2026-01-01T11:00:00"},
    )
    assert events_response.status_code == 200
    assert len(events_response.json()) == 1

    timeline_response = client.get("/units/SN1001/timeline")
    assert timeline_response.status_code == 200
    assert len(timeline_response.json()) == 2

    top_error_response = client.get("/analytics/top-errors")
    assert top_error_response.status_code == 200
    assert top_error_response.json()[0]["error_code"] == "E100"


def test_upload_requires_events():
    xml_payload = "<events></events>"
    response = client.post(
        "/uploads",
        files={"file": ("empty.xml", xml_payload, "application/xml")},
    )
    assert response.status_code == 422
