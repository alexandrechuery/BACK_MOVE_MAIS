from fastapi import FastAPI
from app.core.config import settings
from app.core.db import init_db
from app.routers import events

app = FastAPI(title=settings.APP_NAME)

@app.on_event("startup")
def startup_event():
    init_db()

@app.get("/healthz")
def health_check():
    return {"status": "ok"}

app.include_router(events.router)
