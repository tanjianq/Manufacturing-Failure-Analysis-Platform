from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.upload import Upload
from app.schemas.upload import UploadIngestResponse, UploadRead
from app.services.ingestion_service import ingest_parsed_events
from app.services.parser_service import parse_events_from_xml

router = APIRouter(prefix="/uploads", tags=["uploads"])


@router.post("", response_model=UploadIngestResponse, status_code=status.HTTP_201_CREATED)
def upload_log(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.lower().endswith(".xml"):
        raise HTTPException(status_code=400, detail="Only XML uploads are supported")

    content = file.file.read().decode("utf-8", errors="ignore")
    try:
        rows = parse_events_from_xml(content)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Failed to parse XML: {exc}") from exc

    if not rows:
        raise HTTPException(status_code=422, detail="No <event> entries were found in the uploaded XML")

    upload, count = ingest_parsed_events(db, file.filename, rows)

    return UploadIngestResponse(
        upload_id=upload.id,
        filename=upload.filename,
        status=upload.status,
        events_ingested=count,
    )


@router.get("", response_model=list[UploadRead])
def list_uploads(db: Session = Depends(get_db)):
    stmt = select(Upload).order_by(Upload.uploaded_at.desc())
    return db.scalars(stmt).all()


@router.get("/{upload_id}", response_model=UploadRead)
def get_upload(upload_id: int, db: Session = Depends(get_db)):
    upload = db.get(Upload, upload_id)
    if not upload:
        raise HTTPException(status_code=404, detail="Upload not found")
    return upload
