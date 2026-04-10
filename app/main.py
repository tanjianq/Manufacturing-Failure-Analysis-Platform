from fastapi import FastAPI

from app.api.routes_analytics import router as analytics_router
from app.api.routes_auth import router as auth_router
from app.api.routes_events import router as events_router
from app.api.routes_uploads import router as uploads_router
from app.db.base import Base
from app.db.session import engine

app = FastAPI(title="Manufacturing Failure Analysis Platform", version="0.1.0")


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)


@app.get("/health", tags=["system"])
def healthcheck():
    return {"status": "ok"}


app.include_router(auth_router)
app.include_router(uploads_router)
app.include_router(events_router)
app.include_router(analytics_router)
