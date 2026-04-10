from datetime import datetime

from pydantic import BaseModel


class UploadRead(BaseModel):
    id: int
    filename: str
    status: str
    uploaded_at: datetime

    model_config = {"from_attributes": True}


class UploadIngestResponse(BaseModel):
    upload_id: int
    filename: str
    status: str
    events_ingested: int
